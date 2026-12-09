"""Offline coverage of multilingual prompts and observable rhetorical constraints."""
import copy
import io
import json
import unittest
from unittest.mock import patch

from evidencelab.review import LANGUAGES, build_prompt, request_review, validate_review


def fixture():
    sources = [{'id': 's1', 'file': 'paper.pdf', 'text': 'La muestra incluyó 100 participantes. Según X, el método es útil.'}]
    review = {'schema_version': 2, 'summary': 'Resumen.', 'claims': [{
        'id': 'C1', 'text': '100 participantes', 'verdict': 'Cannot be assessed',
        'rationale': 'Solo publicado.', 'citations': ['s1'],
        'evidence': [{'source_id': 's1', 'quote': 'La muestra incluyó 100 participantes.'}],
        'check_ids': [], 'evidence_scope': 'reported_only',
        'verification_plan': {'analysis': 'Comprobar conteos originales.', 'data_needed': ['Datos originales'],
                              'can_reproduce': False, 'limitations': ['Datos no suministrados.']}}],
        'reporting_gaps': {'documented': [], 'missing': []}, 'questions': [],
        'recommendation': {'decision': 'Minor revision', 'confidence': 'low',
                           'rationale': 'Alcance acotado.', 'citations': ['s1']},
        'citation_contexts': [{'source_id': 's1', 'quote': 'Según X, el método es útil.',
                              'role': 'support', 'stance': 'affirming', 'certainty': 'assertive',
                              'explanation': 'El pasaje presenta el método favorablemente.',
                              'cited_work_status': 'unresolved', 'citations': []}]}
    return sources, review


class RhetoricTests(unittest.TestCase):
    def setUp(self):
        self.sources, self.review = fixture()

    def test_valid_context(self):
        self.assertIs(validate_review(self.review, self.sources, []), self.review)

    def test_invalid_contexts(self):
        for key, value in [('source_id', 'invented'), ('quote', 'The method is useful.'),
                           ('role', 'deception'), ('stance', 'true'), ('certainty', 'certain'),
                           ('explanation', ''), ('cited_work_status', 'read'), ('citations', ['s1'])]:
            with self.subTest(key=key):
                raw = copy.deepcopy(self.review)
                raw['citation_contexts'][0][key] = value
                with self.assertRaises(ValueError):
                    validate_review(raw, self.sources, [])

    def test_provided_work_needs_resolved_reference(self):
        self.review['citation_contexts'][0]['cited_work_status'] = 'provided'
        with self.assertRaises(ValueError):
            validate_review(self.review, self.sources, [])
        self.sources.append({'id': 's2', 'file': 'prior.pdf', 'text': 'Original cited work.'})
        self.review['citation_contexts'][0]['citations'] = ['s2']
        validate_review(self.review, self.sources, [])

    def test_rhetoric_optional(self):
        del self.review['citation_contexts']
        validate_review(self.review, self.sources, [])

    def test_version_and_required_fields(self):
        for key in ('verification_plan', 'evidence_scope'):
            raw = copy.deepcopy(self.review)
            del raw['claims'][0][key]
            with self.assertRaises(ValueError):
                validate_review(raw, self.sources, [])
        del self.review['schema_version']
        with self.assertRaises(ValueError):
            validate_review(self.review, self.sources, [], require_v2=True)

    def test_plan_types(self):
        for key, value in [('analysis', ''), ('data_needed', 'data'),
                           ('can_reproduce', 'yes'), ('limitations', [None])]:
            raw = copy.deepcopy(self.review)
            raw['claims'][0]['verification_plan'][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate_review(raw, self.sources, [])

    def test_reported_text_is_not_verified(self):
        self.review['claims'][0]['verdict'] = 'Verified'
        with self.assertRaises(ValueError):
            validate_review(self.review, self.sources, [])

    def test_reproduction_needs_explicit_passed_check(self):
        claim = self.review['claims'][0]
        claim.update(evidence_scope='reproduced', check_ids=['k1'])
        for scope, status in [('Supplied CSV only; not independent raw-data reproduction.', 'passed'),
                              ('independent_reproduction', 'not_run')]:
            with self.subTest(scope=scope, status=status), self.assertRaises(ValueError):
                validate_review(self.review, self.sources, [{'id': 'k1', 'scope': scope, 'status': status}])
        validate_review(self.review, self.sources,
                        [{'id': 'k1', 'scope': 'independent_reproduction', 'status': 'passed'}])

    def test_arithmetic_needs_passed_check(self):
        self.review['claims'][0].update(evidence_scope='arithmetic', verdict='Verified')
        with self.assertRaises(ValueError):
            validate_review(self.review, self.sources, [])
        self.review['claims'][0]['check_ids'] = ['k1']
        validate_review(self.review, self.sources, [{'id': 'k1', 'status': 'passed'}])

    def test_language_names_and_safeguards(self):
        self.assertEqual(set(LANGUAGES), set('es en fr pt de it ar zh ja ko ru hi'.split()))
        for code, name in LANGUAGES.items():
            prompt = build_prompt(code)
            self.assertIn(f'Use {name} prose', prompt)
            self.assertIn('private author intentions', prompt)
            self.assertIn('translations never replace evidence', prompt)
            self.assertIn('Verified|Contradicted|Cannot be assessed', prompt)
        for invalid in ('xx', 'English', '', None, []):
            with self.assertRaises(ValueError):
                build_prompt(invalid)

    @patch('evidencelab.review.urllib.request.urlopen')
    @patch.dict('os.environ', {'OPENAI_API_KEY': 'offline-test-key'})
    def test_requests_all_languages_without_network(self, urlopen):
        inventory = {'paper_id': 'p', 'sources': self.sources, 'limitations': []}
        for code, name in LANGUAGES.items():
            response = {'choices': [{'message': {'content': json.dumps(self.review)}}],
                        'usage': {'prompt_tokens': 10, 'completion_tokens': 20}}
            urlopen.return_value = io.StringIO(json.dumps(response))
            review, meta = request_review(inventory, [], 'mock-model', 10000, 1, 2, code)
            payload = json.loads(urlopen.call_args.args[0].data)
            self.assertIn(f'Use {name} prose', payload['messages'][0]['content'])
            self.assertEqual(meta['language'], code)
            self.assertEqual(review['claims'][0]['evidence'][0]['quote'], self.review['claims'][0]['evidence'][0]['quote'])
            self.assertAlmostEqual(meta['estimated_cost_usd'], .00005)
        self.assertEqual(urlopen.call_count, 12)

    @patch('evidencelab.review.urllib.request.urlopen')
    @patch.dict('os.environ', {'OPENAI_API_KEY': 'offline-test-key'})
    def test_new_api_rejects_legacy_preserving_metering(self, urlopen):
        # A missing version flag is tolerated (we requested v2), but missing v2 fields are not.
        del self.review['schema_version']
        for claim in self.review['claims']:
            claim.pop('verification_plan', None)
        urlopen.return_value = io.StringIO(json.dumps({
            'choices': [{'message': {'content': json.dumps(self.review)}}], 'usage': {'prompt_tokens': 5}}))
        review, meta = request_review({'paper_id': 'p', 'sources': self.sources, 'limitations': []}, [], 'mock', 10000)
        self.assertEqual(review, {})
        self.assertEqual(meta['language'], 'es')
        self.assertEqual(meta['usage']['input_tokens'], 5)
        self.assertEqual(meta['usage']['raw']['prompt_tokens'], 5)
        self.assertIn('No valid claims', meta['validation_error'])


if __name__ == '__main__':
    unittest.main()
