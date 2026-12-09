import unittest
from evidencelab.review import calibrate_confidence


def review(verdicts, confidence):
    return {'claims': [{'verdict': v} for v in verdicts],
            'recommendation': {'decision': 'Accept', 'confidence': confidence, 'rationale': 'x'}}


class CalibrationTests(unittest.TestCase):
    def test_real_failure_accept_high_with_mostly_unassessed(self):
        # Reproduces the real Gemini output on Meigs: 3 of 4 claims Cannot be assessed, Accept/high.
        r = calibrate_confidence(review(['Cannot be assessed'] * 3 + ['Verified'], 'high'))
        self.assertEqual(r['recommendation']['confidence'], 'low')
        self.assertIn('25%', r['recommendation']['confidence_adjustment'])
        self.assertEqual(r['recommendation']['decision'], 'Accept')  # decision itself is not rewritten

    def test_medium_ceiling(self):
        r = calibrate_confidence(review(['Verified', 'Contradicted', 'Cannot be assessed', 'Cannot be assessed'], 'high'))
        self.assertEqual(r['recommendation']['confidence'], 'medium')

    def test_no_change_when_justified_or_lower(self):
        r = calibrate_confidence(review(['Verified'] * 4, 'high'))
        self.assertEqual(r['recommendation']['confidence'], 'high')
        self.assertNotIn('confidence_adjustment', r['recommendation'])
        r = calibrate_confidence(review(['Cannot be assessed'] * 4, 'low'))
        self.assertNotIn('confidence_adjustment', r['recommendation'])


if __name__ == '__main__':
    unittest.main()
