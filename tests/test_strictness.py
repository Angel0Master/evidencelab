import copy
import unittest
from evidencelab.analysis import make_check, rounding_consistent
from evidencelab.review import _parse_json, validate_review

SOURCES = [{'id': 'p1', 'file': 'paper.pdf', 'location': 'page:3', 'kind': 'pdf', 'text': '95% of DEGs were downregulated'},
           {'id': 'd1', 'file': 'data/deg.xlsx', 'location': "'S2'!A2:CV2", 'kind': 'xlsx', 'text': 'A2=GENE1 | B2=-0.4'}]
ASSETS = {'data/deg.xlsx': {'file': 'data/deg.xlsx', 'details': {'sheets': [{'declared_rows': 500}]}}}


class RoundingTests(unittest.TestCase):
    def test_real_case_mathys_94_44_is_not_95(self):
        self.assertFalse(rounding_consistent(94.44, '95'))
        spec = {'claim': '95% downregulated', 'paper_source_id': 'p1', 'data_files': ['data/deg.xlsx'], 'reported_value': '95%'}
        check = make_check(1, spec, SOURCES, ASSETS, result={'computed': 94.44, 'reported': 95, 'match': True, 'rows_used': 90})
        self.assertEqual(check['status'], 'failed')
        self.assertIn('NO coincide', check['details'])
        self.assertNotEqual(check['scope'], 'independent_reproduction')

    def test_rounding_rules(self):
        self.assertTrue(rounding_consistent(74.74, '75'))
        self.assertTrue(rounding_consistent(94.5, '95'))          # half up, not banker's rounding
        self.assertTrue(rounding_consistent(0.5341, '0.534'))
        self.assertFalse(rounding_consistent(0.5346, '0.534'))
        self.assertTrue(rounding_consistent(1031, '1,031'))
        self.assertIsNone(rounding_consistent(0.4, '<1%'))        # not a plain number: model tolerance stands
        self.assertIsNone(rounding_consistent('n/a', '95'))

    def test_failed_stays_failed(self):
        spec = {'claim': 'x', 'paper_source_id': 'p1', 'data_files': ['data/deg.xlsx'], 'reported_value': '95'}
        check = make_check(1, spec, SOURCES, ASSETS, result={'computed': 95, 'reported': 95, 'match': False, 'rows_used': 90})
        self.assertEqual(check['status'], 'failed')


class ParseTests(unittest.TestCase):
    def test_real_case_extra_data_after_object(self):
        self.assertEqual(_parse_json('{"a": 1}\n}'), {'a': 1})
        self.assertEqual(_parse_json('{"a": 1} trailing note'), {'a': 1})

    def test_prose_before_json_rejected(self):
        with self.assertRaises(ValueError):
            _parse_json('Sure! {"a": 1}')
        with self.assertRaises(ValueError):
            _parse_json('[1, 2]')


class CitationSalvageTests(unittest.TestCase):
    def test_real_case_unquoted_secondary_citation_dropped_not_claim(self):
        sources = [{'id': 'p1', 'file': 'paper.pdf', 'location': 'page:1', 'kind': 'pdf', 'text': 'The E4 allele frequency was 0.52 in patients.'},
                   {'id': 'd1', 'file': 'data/t1.csv', 'location': 'line:4', 'kind': 'csv', 'text': 'A4=E4 | B4=0.52'}]
        claim = {'id': 'C1', 'text': 'E4 0.52', 'verdict': 'Cannot be assessed', 'rationale': 'r', 'citations': ['p1', 'd1'],
                 'evidence': [{'source_id': 'p1', 'quote': 'E4 allele frequency was 0.52'}], 'check_ids': [],
                 'evidence_scope': 'reported_only',
                 'verification_plan': {'analysis': 'a', 'data_needed': ['x'], 'can_reproduce': False, 'limitations': ['l']}}
        raw = {'summary': 's', 'claims': [claim], 'reporting_gaps': {'documented': [], 'missing': []}, 'questions': [],
               'recommendation': {'decision': 'Minor revision', 'confidence': 'low', 'rationale': 'r', 'citations': ['p1']}}
        with self.assertRaises(ValueError):
            validate_review(copy.deepcopy(raw), sources, [])
        result = validate_review(copy.deepcopy(raw), sources, [], require_v2=True, salvage=True)
        self.assertEqual(result['claims'][0]['citations'], ['p1'])
        self.assertEqual(result['validation_dropped'][0]['section'], 'claims.citations')


if __name__ == '__main__':
    unittest.main()
