import copy
import unittest
from evidencelab.review import validate_review, quoted_in

SOURCES = [{'id': 'src1', 'file': 'paper.pdf', 'location': 'page:1', 'paper_id': 'p', 'kind': 'pdf',
            'text': 'The sex-adjusted\nodds ratio for diabetes was 1.12 per risk allele.'}]
PLAN = {'analysis': 'Refit model', 'data_needed': ['individual data'], 'can_reproduce': False, 'limitations': ['controlled access']}


def claim(cid, quote):
    return {'id': cid, 'text': 'OR 1.12', 'verdict': 'Cannot be assessed', 'rationale': 'No individual data.',
            'citations': ['src1'], 'evidence': [{'source_id': 'src1', 'quote': quote}], 'check_ids': [],
            'evidence_scope': 'reported_only', 'verification_plan': dict(PLAN)}


BASE = {'summary': 'Resumen.', 'claims': [claim('C1', 'odds ratio for diabetes was 1.12'), claim('C2', 'odds ratio was 9.99 invented')],
        'reporting_gaps': {'documented': [], 'missing': [{'text': 'Sin datos', 'citations': ['invented-id']}]}, 'questions': [],
        'recommendation': {'decision': 'Major revision', 'confidence': 'low', 'rationale': 'x', 'citations': ['src1', 'ghost']}}


class SalvageTests(unittest.TestCase):
    def test_strict_mode_rejects_everything(self):
        with self.assertRaises(ValueError):
            validate_review(copy.deepcopy(BASE), SOURCES, [])

    def test_salvage_keeps_valid_drops_and_records_invalid(self):
        r = validate_review(copy.deepcopy(BASE), SOURCES, [], require_v2=True, salvage=True)
        self.assertEqual([c['id'] for c in r['claims']], ['C1'])
        self.assertEqual(r['reporting_gaps']['missing'], [])
        self.assertEqual(r['recommendation']['citations'], ['src1'])
        sections = {d['section'] for d in r['validation_dropped']}
        self.assertEqual(sections, {'claims', 'reporting_gaps.missing', 'recommendation.citations'})
        self.assertEqual(r['schema_version'], 2)

    def test_no_valid_claim_still_fails(self):
        bad = copy.deepcopy(BASE); bad['claims'] = [claim('C2', 'odds ratio was 9.99 invented')]
        with self.assertRaisesRegex(ValueError, 'No valid claims'):
            validate_review(bad, SOURCES, [], require_v2=True, salvage=True)

    def test_v2_fields_still_required_without_version_flag(self):
        bad = copy.deepcopy(BASE); bad['claims'] = [claim('C1', 'odds ratio for diabetes was 1.12')]
        del bad['claims'][0]['verification_plan']
        with self.assertRaises(ValueError):
            validate_review(bad, SOURCES, [], require_v2=True, salvage=True)

    def test_quote_match_ignores_only_whitespace(self):
        text = SOURCES[0]['text']
        self.assertTrue(quoted_in('The sex-adjusted odds ratio', text))      # line break normalised
        self.assertFalse(quoted_in('The sex adjusted odds ratio', text))     # punctuation must match
        self.assertFalse(quoted_in('odds ratio for diabetes was 1.13', text))  # digits must match
        hyphenated = 'the genotype score ap -\npropriately reclassified 4.1%'
        self.assertTrue(quoted_in('genotype score appropriately reclassified 4.1%', hyphenated))
        self.assertTrue(quoted_in('genotype score ap - propriately reclassified', hyphenated))
        self.assertFalse(quoted_in('genotype score appropriately reclassified 5.1%', hyphenated))

    def test_real_case_ocr_without_spaces(self):
        ocr = 'Proc.Natl.Acad.Sci.USA\nApolipoproteinE:High-aviditybindingto,B-amyloidandincreased\nfrequencyoftype4allele'
        self.assertTrue(quoted_in('Apolipoprotein E: High-avidity binding to', ocr))
        self.assertTrue(quoted_in('increased frequency of type 4 allele', ocr))
        self.assertFalse(quoted_in('increased frequency of type 3 allele', ocr))   # digits still exact
        self.assertFalse(quoted_in('Apolipoprotein E; High-avidity binding', ocr))  # punctuation still exact
        self.assertTrue(quoted_in('The membranes were removed from', 'Themembraneswerere-\nmovedfrom'))
        self.assertFalse(quoted_in('the membranes were removed from', 'Themembraneswerere-\nmovedfrom'))  # case is exact


if __name__ == '__main__':
    unittest.main()
