import io
import json
import unittest
from unittest.mock import patch
from evidencelab.review import request_review, _parse_json

SOURCES = [{'id': 'src1', 'file': 'paper.pdf', 'location': 'page:1', 'paper_id': 'p', 'kind': 'pdf',
            'text': 'The sample included 100 participants.'}]
REVIEW = {'schema_version': 2, 'summary': 'Resumen.', 'claims': [{'id': 'C1', 'text': 'Muestra de 100.',
          'verdict': 'Cannot be assessed', 'rationale': 'Sin datos individuales.', 'citations': ['src1'],
          'evidence': [{'source_id': 'src1', 'quote': 'sample included 100 participants'}], 'check_ids': [],
          'evidence_scope': 'reported_only', 'verification_plan': {'analysis': 'Contar participantes', 'data_needed': ['lista'],
          'can_reproduce': False, 'limitations': ['sin datos']}}],
          'reporting_gaps': {'documented': [], 'missing': []}, 'questions': [],
          'recommendation': {'decision': 'Major revision', 'confidence': 'low', 'rationale': 'Prueba.', 'citations': ['src1']}}
INVENTORY = {'paper_id': 'p', 'sources': SOURCES, 'limitations': []}
RESPONSES = {
    'gemini': {'candidates': [{'content': {'parts': [{'text': json.dumps(REVIEW)}]}, 'finishReason': 'STOP'}],
               'usageMetadata': {'promptTokenCount': 1000, 'candidatesTokenCount': 200, 'thoughtsTokenCount': 50}, 'modelVersion': 'gemini-test'},
    'anthropic': {'content': [{'type': 'text', 'text': '```json\n' + json.dumps(REVIEW) + '\n```'}], 'stop_reason': 'end_turn',
                  'usage': {'input_tokens': 1000, 'output_tokens': 250}, 'model': 'claude-test'},
    'openai': {'choices': [{'message': {'content': json.dumps(REVIEW)}}], 'usage': {'prompt_tokens': 1000, 'completion_tokens': 250}, 'model': 'gpt-test'},
}
ENV = {'GEMINI_API_KEY': 'k-gemini', 'ANTHROPIC_API_KEY': 'k-anthropic', 'OPENAI_API_KEY': 'k-openai'}


class ProviderTests(unittest.TestCase):
    @patch.dict('os.environ', ENV)
    @patch('evidencelab.review.urllib.request.urlopen')
    def test_each_provider_offline(self, urlopen):
        hosts = {'gemini': 'generativelanguage.googleapis.com', 'anthropic': 'api.anthropic.com', 'openai': 'api.openai.com'}
        headers = {'gemini': 'X-goog-api-key', 'anthropic': 'X-api-key', 'openai': 'Authorization'}
        for provider, response in RESPONSES.items():
            urlopen.return_value = io.StringIO(json.dumps(response))
            review, meta = request_review(INVENTORY, [], 'model-x', 10000, 1, 2, 'es', provider)
            request = urlopen.call_args.args[0]
            self.assertIn(hosts[provider], request.full_url)
            self.assertNotIn('k-', request.full_url)  # key never in URL
            self.assertTrue(request.get_header(headers[provider]))
            self.assertEqual(review['claims'][0]['id'], 'C1', provider)
            self.assertEqual(meta['usage']['input_tokens'], 1000)
            self.assertEqual(meta['usage']['output_tokens'], 250)
            self.assertEqual(meta['estimated_cost_usd'], round((1000*1 + 250*2)/1e6, 6))

    @patch.dict('os.environ', ENV)
    @patch('evidencelab.review.urllib.request.urlopen')
    def test_truncated_gemini_rejected_with_metering_kept(self, urlopen):
        response = json.loads(json.dumps(RESPONSES['gemini'])); response['candidates'][0]['finishReason'] = 'MAX_TOKENS'
        urlopen.return_value = io.StringIO(json.dumps(response))
        review, meta = request_review(INVENTORY, [], 'model-x', 10000, provider='gemini')
        self.assertEqual(review, {})
        self.assertIn('MAX_TOKENS', meta['validation_error'])

    @patch.dict('os.environ', ENV)
    def test_invalid_gemini_model_id_rejected_before_network(self):
        with self.assertRaises(ValueError):
            request_review(INVENTORY, [], '../evil?x=1', 10000, provider='gemini')

    @patch.dict('os.environ', {}, clear=True)
    def test_missing_key_named(self):
        with self.assertRaisesRegex(RuntimeError, 'GEMINI_API_KEY'):
            request_review(INVENTORY, [], 'm', 10000, provider='gemini')

    def test_json_parsing_is_strict(self):
        self.assertEqual(_parse_json('```json\n{"a": 1}\n```'), {'a': 1})
        with self.assertRaises(ValueError):
            _parse_json('Here is the review: {"a": 1}')


if __name__ == '__main__':
    unittest.main()
