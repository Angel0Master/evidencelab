import io
import json
import unittest
import urllib.error
from unittest.mock import patch
from test_providers import INVENTORY, RESPONSES  # run with: python -m unittest discover -s tests
from evidencelab.review import request_review


def http_error(code):
    return urllib.error.HTTPError('https://example.invalid', code, 'error', {}, io.BytesIO(b''))


@patch.dict('os.environ', {'GEMINI_API_KEY': 'k-test'})
@patch('evidencelab.review.time.sleep')
@patch('evidencelab.review.urllib.request.urlopen')
class RetryTests(unittest.TestCase):
    def test_503_then_success(self, urlopen, sleep):
        urlopen.side_effect = [http_error(503), http_error(503), io.StringIO(json.dumps(RESPONSES['gemini']))]
        review, meta = request_review(INVENTORY, [], 'm', 10000, provider='gemini')
        self.assertEqual(review['claims'][0]['id'], 'C1')
        self.assertEqual(meta['api_attempts'], 3)
        self.assertEqual([c.args[0] for c in sleep.call_args_list], [10, 30])

    def test_bounded_retries(self, urlopen, sleep):
        urlopen.side_effect = [http_error(503)] * 10
        with self.assertRaisesRegex(RuntimeError, '503 tras 4'):
            request_review(INVENTORY, [], 'm', 10000, provider='gemini')
        self.assertEqual(urlopen.call_count, 4)

    def test_client_error_not_retried(self, urlopen, sleep):
        urlopen.side_effect = [http_error(400)]
        with self.assertRaisesRegex(RuntimeError, '400'):
            request_review(INVENTORY, [], 'm', 10000, provider='gemini')
        self.assertEqual(urlopen.call_count, 1)
        sleep.assert_not_called()


if __name__ == '__main__':
    unittest.main()
