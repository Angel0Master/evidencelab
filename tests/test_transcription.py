import io
import json
import unittest
import urllib.error
from unittest.mock import patch
from evidencelab.analysis import make_check, _copied_cell
from evidencelab.review import send_with_retry

SOURCES = [
    {'id': 'p1', 'file': 'paper.pdf', 'location': 'page:6', 'kind': 'pdf', 'text': 'There were 41 cases among 605 participants.'},
    {'id': 'd1', 'file': 'data/counts.csv', 'location': 'line:2', 'kind': 'csv', 'text': 'A2=7 | B2=15 | C2=605 | D2=41'},
]
ASSETS = {'data/counts.csv': {'file': 'data/counts.csv', 'details': {'records_read': 4}}}
SPEC = {'claim': '41 cases', 'paper_source_id': 'p1', 'data_files': ['data/counts.csv'], 'reported_value': '41'}


class TranscriptionTests(unittest.TestCase):
    def test_real_case_copied_cell_is_not_reproduction(self):
        # Real output on Meigs: "Calculado: 41; reportado: 41" from reading cell D2.
        check = make_check(1, SPEC, SOURCES, ASSETS, result={'computed': 41, 'reported': 41, 'match': True, 'rows_used': 1})
        self.assertEqual(check['status'], 'info')
        self.assertEqual(check['scope'], 'transcription')
        self.assertIn('NO reproducción', check['details'])

    def test_derived_value_keeps_passed(self):
        rate = round(100 * 41 / 605, 2)  # 6.78 is not a cell value
        check = make_check(1, dict(SPEC, reported_value='6.8'), SOURCES, ASSETS,
                           result={'computed': rate, 'reported': 6.8, 'match': True, 'rows_used': 1})
        self.assertEqual(check['status'], 'passed')
        self.assertEqual(check['scope'], 'arithmetic')

    def test_real_case_summary_table_is_arithmetic_not_reproduction(self):
        # Real council objection on Meigs: percentages from a 3-row CSV transcribed from a figure.
        check = make_check(1, dict(SPEC, reported_value='255'), SOURCES, ASSETS,
                           result={'computed': 255, 'reported': 255, 'match': True, 'rows_used': 3})
        self.assertEqual((check['status'], check['scope']), ('passed', 'arithmetic'))

    def test_sample_level_table_is_reproduction(self):
        big = {'data/counts.csv': {'file': 'data/counts.csv', 'details': {'records_read': 1818}}}
        check = make_check(1, dict(SPEC, reported_value='7'), SOURCES, big,
                           result={'computed': 7, 'reported': 7, 'match': True, 'rows_used': 812})
        self.assertEqual(check['scope'], 'independent_reproduction')

    def test_rescope_existing_dossier_without_api(self):
        from evidencelab.analysis import rescope_dossier
        dossier = {'assets': [ASSETS['data/counts.csv']], 'sources': SOURCES,
                   'checks': [{'id': 'analysis-1', 'status': 'passed', 'scope': 'independent_reproduction', 'details': 'x.', 'citations': ['d1']}],
                   'claims': [{'id': 'C1', 'verdict': 'Verified', 'evidence_scope': 'reproduced', 'check_ids': ['analysis-1']}]}
        self.assertEqual(rescope_dossier(dossier), ['analysis-1'])
        self.assertEqual(dossier['checks'][0]['scope'], 'arithmetic')
        self.assertEqual(dossier['claims'][0]['evidence_scope'], 'arithmetic')

    def test_copied_cell_helper(self):
        self.assertTrue(_copied_cell(605, SOURCES, ['data/counts.csv']))
        self.assertFalse(_copied_cell(606, SOURCES, ['data/counts.csv']))
        self.assertFalse(_copied_cell(41, SOURCES, ['other.csv']))
        self.assertFalse(_copied_cell('n/a', SOURCES, ['data/counts.csv']))


def quota_error(quota_id, delay):
    body = {'error': {'code': 429, 'details': [
        {'@type': 'type.googleapis.com/google.rpc.QuotaFailure', 'violations': [{'quotaId': quota_id}]},
        {'@type': 'type.googleapis.com/google.rpc.RetryInfo', 'retryDelay': delay}]}}
    return urllib.error.HTTPError('https://x.invalid', 429, 'quota', {}, io.BytesIO(json.dumps(body).encode()))


@patch('evidencelab.review.time.sleep')
@patch('evidencelab.review.urllib.request.urlopen')
class QuotaTests(unittest.TestCase):
    def test_real_case_daily_quota_fails_fast(self, urlopen, sleep):
        # Real Gemini response: 20 requests/day free tier, retryDelay 22325s.
        urlopen.side_effect = [quota_error('GenerateRequestsPerDayPerProjectPerModel-FreeTier', '22325s')]
        with self.assertRaisesRegex(RuntimeError, 'cuota diaria'):
            send_with_retry(object())
        self.assertEqual(urlopen.call_count, 1)
        sleep.assert_not_called()

    def test_per_minute_quota_waits_requested_delay(self, urlopen, sleep):
        urlopen.side_effect = [quota_error('GenerateRequestsPerMinutePerProjectPerModel', '20s'), io.StringIO('{"ok": 1}')]
        data, attempts = send_with_retry(object())
        self.assertEqual((data, attempts), ({'ok': 1}, 2))
        sleep.assert_called_once_with(22.0)


if __name__ == '__main__':
    unittest.main()
