import unittest

from evidencelab.rhetoric import validate

SOURCE = {'id': 's1', 'text': 'Prior work showed a strong association [12], although replication failed (Smith 2001).'}
CLAIMS = [{'id': 'C1', 'text': 'x'}]


class RhetoricLayerTest(unittest.TestCase):
    def test_keeps_valid_items_and_drops_invented_quotes(self):
        raw = {
            'claim_strength': [
                {'claim_id': 'C1', 'certainty': 'hedged', 'overstates_evidence': False, 'note': 'ok'},
                {'claim_id': 'C9', 'certainty': 'hedged', 'overstates_evidence': False, 'note': 'unknown claim'},
            ],
            'citation_contexts': [
                {'source_id': 's1', 'quote': 'showed a strong association [12]', 'role': 'support',
                 'stance': 'affirming', 'certainty': 'assertive', 'explanation': 'cites support'},
                {'source_id': 's1', 'quote': 'proved a causal effect [12]', 'role': 'support',
                 'stance': 'affirming', 'certainty': 'assertive', 'explanation': 'invented quote'},
            ],
        }
        strengths, contexts, dropped = validate(raw, CLAIMS, {'s1': SOURCE})
        self.assertEqual(list(strengths), ['C1'])
        self.assertEqual([c['quote'] for c in contexts], ['showed a strong association [12]'])
        self.assertEqual(dropped, 2)

    def test_rejects_non_boolean_overstatement(self):
        raw = {'claim_strength': [{'claim_id': 'C1', 'certainty': 'hedged', 'overstates_evidence': 'no', 'note': 'n'}]}
        self.assertEqual(validate(raw, CLAIMS, {})[0], {})


if __name__ == '__main__':
    unittest.main()
