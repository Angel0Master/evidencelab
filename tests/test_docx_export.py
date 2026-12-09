import importlib.util
from pathlib import Path
import tempfile
import unittest
from evidencelab.academic import render_docx

@unittest.skipUnless(importlib.util.find_spec('docx'), 'optional python-docx not installed')
class DocxExportTests(unittest.TestCase):
    def test_geometry_styles_page_field_and_quotes(self):
        from docx import Document
        from docx.shared import Inches, Pt
        d={'title':'Prueba académica', 'paper_id':'synthetic', 'summary':'Resumen sintético.',
           'claims':[{'text':'Afirmación de prueba','verdict':'Cannot be assessed','rationale':'Faltan datos.',
                      'citations':['s1'],'evidence':[{'source_id':'s1','quote':'palabra '*40}]}],
           'sources':[{'id':'s1','paper_id':'synthetic','file':'paper.pdf','location':'page:2'}],
           'checks':[], 'limitations':['Solo prueba sintética.'],'recommendation':{},'reporting_gaps':{},'questions':[]}
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/'test.docx'; render_docx(d,out)
            doc=Document(out); sec=doc.sections[0]
            self.assertEqual(sec.page_width, Inches(8.5)); self.assertEqual(sec.page_height, Inches(11))
            for margin in [sec.top_margin,sec.bottom_margin,sec.left_margin,sec.right_margin]: self.assertEqual(margin, Inches(1))
            normal=doc.styles['Normal']; self.assertEqual(normal.font.name,'Arial'); self.assertEqual(normal.font.size,Pt(11))
            self.assertEqual(normal.paragraph_format.line_spacing,2)
            self.assertEqual(normal.paragraph_format.first_line_indent, Inches(.5))
            self.assertTrue(sec.header._element.xpath('.//w:fldSimple[@w:instr="PAGE"]'))
            quotes=[p for p in doc.paragraphs if p.text.startswith('palabra ')]
            self.assertEqual(len(quotes),1); self.assertEqual(quotes[0].paragraph_format.left_indent, Inches(.5))
            self.assertTrue(any('paper.pdf' in p.text and 'page:2' in p.text for p in doc.paragraphs))
            self.assertFalse(any(p.style.name.startswith('Heading') and p.text.startswith('1.') for p in doc.paragraphs))
    def test_arabic_preserved_and_direction_set(self):
        from docx import Document
        d={'title':'اختبار','paper_id':'test','summary':'ملخص','claims':[],'sources':[],'recommendation':{}}
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/'ar.docx'; render_docx(d,out,'ar'); doc=Document(out)
            self.assertTrue(doc.styles['Normal'].element.xpath('./w:pPr/w:bidi'))
            self.assertIn('اختبار',[p.text for p in doc.paragraphs])

if __name__=='__main__': unittest.main()
