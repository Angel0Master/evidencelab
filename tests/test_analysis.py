import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from evidencelab import analysis
from evidencelab.analysis import (child_env, make_check, reproduce_analyses, run_code, validate_code,
                                  validate_spec)

try:
    import pandas  # noqa: F401
    HAS_PANDAS = True
except ImportError:
    HAS_PANDAS = False

PDF = {'id': 'src_pdf', 'file': 'paper.pdf', 'location': 'page:1', 'kind': 'pdf', 'paper_id': 'p',
       'text': 'The mean age of the 3 participants was 30.0 years.'}
ROWS = [{'id': f'src_csv{i}', 'file': 'data/ages.csv', 'location': f'line:{i}', 'kind': 'csv', 'paper_id': 'p',
         'text': text} for i, text in enumerate(['A1=age', 'A2=20', 'A3=30', 'A4=40'], 1)]
INVENTORY = {'paper_id': 'p', 'sources': [PDF] + ROWS, 'limitations': [],
             'assets': [{'file': 'paper.pdf', 'status': 'ok', 'details': {}},
                        {'file': 'data/ages.csv', 'status': 'ok', 'details': {'records_read': 4, 'coverage': 'full'}}]}
ASSETS = analysis.data_assets(INVENTORY)
CODE = ("import json\nimport pandas as pd\ndf = pd.read_csv('data/ages.csv')\nm = float(df['age'].mean())\n"
        "print(json.dumps({'computed': m, 'reported': 30.0, 'match': abs(m - 30.0) < 0.05, 'rows_used': int(len(df)), "
        "'explanation': 'Media de edad.'}))")
SPEC = {'claim': 'Edad media 30 años', 'paper_source_id': 'src_pdf', 'paper_quote': 'mean age of the 3 participants was 30.0',
        'data_files': ['data/ages.csv'], 'code': CODE, 'reported_value': '30.0', 'tolerance_note': '±0.05'}
ENV = {'GEMINI_API_KEY': 'k-gemini', 'OPENAI_API_KEY': 'k-openai', 'ANTHROPIC_API_KEY': 'k-anthropic'}


def gemini(payload):
    return io.StringIO(json.dumps({'candidates': [{'content': {'parts': [{'text': json.dumps(payload)}]}, 'finishReason': 'STOP'}],
                                   'usageMetadata': {'promptTokenCount': 10, 'candidatesTokenCount': 5}, 'modelVersion': 'g'}))


def paper_folder():
    tmp = tempfile.TemporaryDirectory()
    Path(tmp.name, 'data').mkdir()
    Path(tmp.name, 'data', 'ages.csv').write_text('age\n20\n30\n40\n', encoding='utf-8')
    return tmp


class AstTests(unittest.TestCase):
    def test_rejects_dangerous_code(self):
        files = ['data/ages.csv']
        for code in ['import os', 'import sys', 'from subprocess import run', "open('x')", "eval('1')",
                     "import pandas as pd\npd.read_csv('data/ages.csv').to_csv('out.csv')", 'x = (1).__class__',
                     "getattr(1, 'real')", "import pandas as pd\npd.read_csv('/etc/passwd')",
                     "import pandas as pd\np = 'data/ages.csv'\npd.read_csv(p)", "import pandas as pd\nr = pd.read_csv",
                     "import pandas as pd\npd.read_pickle('data/ages.csv')", "'{0.real}'.format(1)",
                     "import numpy as np\nnp.load('data/ages.csv')", 'class A: pass', 'import pandas as pd\npd.eval("1")']:
            self.assertIsNotNone(validate_code(code, files), code)

    def test_accepts_simple_pandas(self):
        self.assertIsNone(validate_code(CODE, ['data/ages.csv']))
        self.assertIsNone(validate_code("import pandas as pd\ndf = pd.read_excel('t.xlsx', sheet_name='S1')\n"
                                        "print(df.to_dict())", ['t.xlsx']))


class SpecTests(unittest.TestCase):
    def test_non_literal_quote_rejected(self):
        spec = dict(SPEC, paper_quote='mean age of the 3 participants was 31.0')
        self.assertIn('cita', validate_spec(spec, {'src_pdf': PDF}, ASSETS))

    def test_missing_data_file_rejected(self):
        spec = dict(SPEC, data_files=['data/missing.csv'])
        self.assertIn('data_files', validate_spec(spec, {'src_pdf': PDF}, ASSETS))

    def test_unknown_paper_source_rejected(self):
        self.assertIn('paper_source_id', validate_spec(dict(SPEC, paper_source_id='src_csv1'), {'src_pdf': PDF}, ASSETS))

    @patch.object(analysis, 'MIN_ROWS_INDEPENDENT', 2)  # scope logic with a tiny fixture; threshold tested separately
    def test_scope_independent_only_when_passed(self):
        ok = {'computed': 30, 'reported': 30, 'match': True, 'rows_used': 3, 'explanation': 'x'}
        passed = make_check(1, SPEC, INVENTORY['sources'], ASSETS, result=ok)
        failed = make_check(2, SPEC, INVENTORY['sources'], ASSETS, result=dict(ok, match=False))
        single = make_check(3, SPEC, INVENTORY['sources'], ASSETS, result=dict(ok, rows_used=1))
        self.assertEqual((passed['status'], passed['scope']), ('passed', 'independent_reproduction'))
        self.assertEqual((failed['status'], failed['scope']), ('failed', 'arithmetic'))
        self.assertIn('reconstrucción', failed['details'])
        # A single row is never independent reproduction; here 30 is also a literal cell, so it is a transcription check.
        self.assertNotEqual(single['scope'], 'independent_reproduction')
        self.assertEqual(single['scope'], 'transcription')
        self.assertEqual(passed['citations'][0], 'src_pdf')
        self.assertEqual(passed['code'], CODE)


class ExecutionTests(unittest.TestCase):
    @patch.dict('os.environ', ENV)
    def test_child_env_has_no_keys(self):
        env = child_env('C:/tmp')
        self.assertFalse(any('KEY' in k or k.startswith('k-') or v.startswith('k-') for k, v in env.items()))
        self.assertEqual(env['PYTHONHASHSEED'], '0')

    def test_timeout(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = run_code('while True:\n    pass', tmp, timeout=1)
        self.assertTrue(result['timed_out'])

    def test_output_bounded(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = run_code("for i in range(20000):\n    print('x' * 100)", tmp)
        self.assertLessEqual(len(result['stdout']), analysis.OUTPUT_LIMIT)

    @patch.dict('os.environ', ENV)
    @patch('evidencelab.analysis.urllib.request.urlopen')
    def test_no_data_files_no_api(self, urlopen):
        inventory = dict(INVENTORY, assets=[INVENTORY['assets'][0]])
        self.assertEqual(reproduce_analyses(Path('.'), inventory, 'gemini', 'm')[0], [])
        urlopen.assert_not_called()

    @unittest.skipUnless(HAS_PANDAS, 'pandas no instalado')
    @patch.dict('os.environ', ENV)
    @patch.object(analysis, 'MIN_ROWS_INDEPENDENT', 2)
    @patch('evidencelab.analysis.urllib.request.urlopen')
    def test_end_to_end_passed_failed_rejected_timeout(self, urlopen):
        wrong = CODE.replace("'reported': 30.0, 'match': abs(m - 30.0)", "'reported': 35.0, 'match': abs(m - 35.0)")
        specs = [SPEC, dict(SPEC, code=wrong), dict(SPEC, code='import os'), dict(SPEC, code='while True:\n    pass')]
        urlopen.return_value = gemini({'analyses': specs})
        with paper_folder() as folder, patch.object(analysis, 'RUN_TIMEOUT', 5):
            before = sorted(p.name for p in Path(folder).rglob('*'))
            checks, meta = reproduce_analyses(Path(folder), INVENTORY, 'gemini', 'm')
            self.assertEqual(before, sorted(p.name for p in Path(folder).rglob('*')))  # paper folder untouched
        self.assertEqual([c['status'] for c in checks], ['passed', 'failed', 'not_run', 'not_run'])
        self.assertEqual(checks[0]['scope'], 'independent_reproduction')
        self.assertIn('tiempo límite', checks[3]['details'])
        self.assertEqual((meta['specs_requested'], meta['accepted'], meta['executed']), (4, 3, 3))
        self.assertEqual(meta['rejected'][0]['index'], 3)
        self.assertEqual(meta['usage']['input_tokens'], 10)
        self.assertNotIn('k-gemini', urlopen.call_args.args[0].full_url)

    @patch.dict('os.environ', ENV)
    @patch('evidencelab.analysis.time.sleep')
    @patch('evidencelab.analysis.urllib.request.urlopen')
    def test_bad_json_keeps_metering(self, urlopen, sleep):
        urlopen.return_value = io.StringIO(json.dumps({'candidates': [{'content': {'parts': [{'text': 'nope'}]}, 'finishReason': 'STOP'}],
                                                       'usageMetadata': {'promptTokenCount': 7, 'candidatesTokenCount': 1}}))
        checks, meta = reproduce_analyses(Path('.'), INVENTORY, 'gemini', 'm')
        self.assertEqual(checks, [])
        self.assertIn('validation_error', meta)
        self.assertEqual(meta['usage']['input_tokens'], 7)
        sleep.assert_not_called()


if __name__ == '__main__':
    unittest.main()
