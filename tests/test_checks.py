from pathlib import Path
import tempfile
import unittest
from evidencelab.ingest import ingest_paper
from evidencelab.checks import run_checks

class ChecksTests(unittest.TestCase):
    def test_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/'counts.csv').write_text('participants_at_risk,incident_diabetes_cases\n100,10\n200,40\n',encoding='utf-8')
            result=run_checks(root,ingest_paper(root))
            self.assertEqual(result[0]['status'],'passed')
            self.assertIn('16.6667%',result[0]['details'])
            self.assertTrue(result[0]['citations'])
    def test_invalid_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/'counts.csv').write_text('participants_at_risk,incident_diabetes_cases\n10,11\n',encoding='utf-8')
            self.assertEqual(run_checks(root,ingest_paper(root))[0]['status'],'failed')
    def test_rounding_not_contradiction(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/'alleles.csv').write_text('allele,test_frequency\na,0.1\nb,0.73\nc,0.16\n',encoding='utf-8')
            check=run_checks(root,ingest_paper(root))[0]
            self.assertEqual(check['status'],'info')
            self.assertIn('0.9900',check['details'])

if __name__ == '__main__': unittest.main()
