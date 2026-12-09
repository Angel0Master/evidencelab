import json
from pathlib import Path
import tempfile
import unittest
from evidencelab.cli import main, discover

class CliTests(unittest.TestCase):
    def test_failed_pdf_still_produces_dossier(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); paper=root/'input'/'study'; paper.mkdir(parents=True)
            (paper/'paper.pdf').write_bytes(b'not a valid PDF')
            (paper/'README.md').write_text('# Synthetic paper\n',encoding='utf-8')
            output=root/'reports'
            self.assertEqual(main([str(root/'input'),'--output',str(output)]),0)
            dossier=json.loads((output/'study'/'dossier.json').read_text(encoding='utf-8'))
            self.assertEqual(dossier['claims'],[])
            self.assertIsNone(dossier['recommendation']['decision'])
            self.assertTrue(any(a['status']=='error' for a in dossier['assets']))
            self.assertTrue((output/'index.html').is_file())
            self.assertEqual(dossier['run']['estimated_cost_usd'],0)
    def test_refuse_output_in_paper(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); (root/'paper.pdf').write_bytes(b'bad')
            with self.assertRaises(SystemExit): main([str(root),'--output',str(root/'reports')])
    def test_requires_explicit_model(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(SystemExit): main([tmp,'--mode','ai'])

if __name__=='__main__': unittest.main()
