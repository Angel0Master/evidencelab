import tempfile
import unittest
from pathlib import Path
from evidencelab.academic import LANGUAGES, labels, sections, render_academic_html

class AcademicTests(unittest.TestCase):
    def dossier(self):
        return {'title':'Unsafe <script>alert(1)</script>', 'paper_id':'demo','summary':'Inventario', 'claims':[], 'checks':[], 'sources':[], 'limitations':[], 'recommendation':{},'reporting_gaps':{},'questions':[]}
    def test_labels_all_languages(self):
        for language in LANGUAGES:
            self.assertEqual(len(labels(language)),16)
    def test_safe_html_and_rtl(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/'a.html'
            render_academic_html(self.dossier(),out,'ar')
            html=out.read_text(encoding='utf-8')
            self.assertIn('dir="rtl"',html)
            self.assertNotIn('<script>alert(1)',html)
            self.assertIn('size:letter',html)
            self.assertIn('margin:1in',html)
    def test_quote_boundary_and_provenance(self):
        d=self.dossier(); d['sources']=[{'id':'s','paper_id':'demo','file':'paper.pdf','location':'page:1'}]
        d['claims']=[{'text':'Example','verdict':'Cannot be assessed','rationale':'Missing data', 'citations':['s'],'evidence':[{'source_id':'s','quote':'word '*40}]}]
        blocks=sections(d)
        self.assertTrue(any(k=='quote_block' for k,t in blocks))
        self.assertTrue(any('paper.pdf' in t and 'page:1' in t for k,t in blocks))
        self.assertFalse(any(k=='h1' and t.startswith('1.') for k,t in blocks))

if __name__=='__main__': unittest.main()
