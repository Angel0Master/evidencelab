import copy
import io
import json
import unittest
from unittest.mock import patch
from evidencelab.council import _validate, adjudicate, run_council
from evidencelab.cli import collection_summary

SOURCES = [{'id': 'p1', 'file': 'paper.pdf', 'location': 'page:2', 'paper_id': 'p', 'kind': 'pdf',
            'text': 'Participants were recruited from a single hospital and followed for 2 years.'}]
BY_ID = {s['id']: s for s in SOURCES}


def claim(cid, verdict, check_ids=()):
    return {'id': cid, 'text': 't', 'verdict': verdict, 'rationale': 'r.', 'check_ids': list(check_ids), 'citations': ['p1']}


def objection(cid, severity='major', proposed='Cannot be assessed', quote='recruited from a single hospital'):
    return {'claim_id': cid, 'perspective': 'methods', 'severity': severity, 'objection': 'Single-site sample.',
            'evidence': [{'source_id': 'p1', 'quote': quote}], 'proposed_verdict': proposed,
            'question_for_authors': 'How generalisable is the sample?'}


class CouncilTests(unittest.TestCase):
    def test_objection_without_literal_quote_dropped(self):
        valid, dropped = _validate([objection('C1', quote='recruited from five hospitals')], [claim('C1', 'Verified')], BY_ID)
        self.assertEqual(valid, [])
        self.assertIn('cita literal', dropped[0]['reason'])

    def test_unknown_claim_and_bad_enum_dropped(self):
        bad = dict(objection('C1'), perspective='astrology')
        valid, dropped = _validate([objection('C9'), bad], [claim('C1', 'Verified')], BY_ID)
        self.assertEqual(len(valid), 0)
        self.assertEqual(len(dropped), 2)

    def test_major_objection_downgrades_unbacked_verified(self):
        review = {'claims': [claim('C1', 'Verified')]}
        changes = adjudicate(review, [objection('C1')], [])
        self.assertEqual(review['claims'][0]['verdict'], 'Cannot be assessed')
        self.assertEqual(changes[0]['from'], 'Verified')
        self.assertIn('Consejo crítico', review['claims'][0]['rationale'])

    def test_reproduced_number_stays_verified(self):
        review = {'claims': [claim('C1', 'Verified', ['analysis-1'])]}
        checks = [{'id': 'analysis-1', 'status': 'passed', 'scope': 'independent_reproduction'}]
        self.assertEqual(adjudicate(review, [objection('C1')], checks), [])
        self.assertEqual(review['claims'][0]['verdict'], 'Verified')
        self.assertIn('no resuelta', review['claims'][0]['rationale'])

    def test_minor_never_changes_and_criticism_never_upgrades(self):
        review = {'claims': [claim('C1', 'Verified'), claim('C2', 'Cannot be assessed')]}
        adjudicate(review, [objection('C1', severity='minor'), objection('C2', proposed='Verified')], [])
        self.assertEqual([c['verdict'] for c in review['claims']], ['Verified', 'Cannot be assessed'])

    def test_readjudication_replaces_previous_note(self):
        review = {'claims': [claim('C1', 'Verified', ['analysis-1'])]}
        checks = [{'id': 'analysis-1', 'status': 'passed', 'scope': 'independent_reproduction'}]
        adjudicate(review, [objection('C1')], checks)          # kept, "no resuelta"
        checks[0]['scope'] = 'arithmetic'                       # rescoped later
        adjudicate(review, [objection('C1')], checks)          # now downgraded
        self.assertEqual(review['claims'][0]['rationale'].count('[Consejo crítico'), 1)
        self.assertIn('rebajado', review['claims'][0]['rationale'])

    def test_disputed_contradiction_becomes_uncertain(self):
        review = {'claims': [claim('C1', 'Contradicted')]}
        adjudicate(review, [objection('C1')], [])
        self.assertEqual(review['claims'][0]['verdict'], 'Cannot be assessed')

    @patch.dict('os.environ', {'GEMINI_API_KEY': 'k'})
    @patch('evidencelab.review.urllib.request.urlopen')
    def test_run_council_offline_adds_questions_and_recalibrates(self, urlopen):
        response = {'candidates': [{'content': {'parts': [{'text': json.dumps({'objections': [objection('C1')]})}]},
                                    'finishReason': 'STOP'}], 'usageMetadata': {'promptTokenCount': 10, 'candidatesTokenCount': 5}}
        urlopen.return_value = io.StringIO(json.dumps(response))
        review = {'claims': [claim('C1', 'Verified')], 'questions': [], 'reporting_gaps': {'documented': [], 'missing': []},
                  'recommendation': {'decision': 'Accept', 'confidence': 'high', 'rationale': 'x', 'citations': ['p1']}}
        council, meta = run_council({'paper_id': 'p', 'sources': SOURCES}, [], review, 'gemini', 'm')
        self.assertEqual(len(council['changes']), 1)
        self.assertEqual(review['recommendation']['confidence'], 'low')  # 0% assessed after downgrade
        self.assertTrue(review['questions'][0]['text'].startswith('[methods]'))
        self.assertEqual(meta['usage']['input_tokens'], 10)


class UpgradeAttemptTests(unittest.TestCase):
    @patch.dict('os.environ', {'GEMINI_API_KEY': 'k'})
    @patch('evidencelab.review.urllib.request.urlopen')
    def test_real_case_upgrade_attempt_not_copied_into_dossier(self, urlopen):
        # Real gemini-3-flash-preview output: major objection "reported explicitly, so Verified".
        bad = objection('C1', proposed='Verified')
        response = {'candidates': [{'content': {'parts': [{'text': json.dumps({'objections': [bad]})}]}, 'finishReason': 'STOP'}],
                    'usageMetadata': {'promptTokenCount': 1, 'candidatesTokenCount': 1}}
        urlopen.return_value = io.StringIO(json.dumps(response))
        review = {'claims': [claim('C1', 'Cannot be assessed')], 'questions': [], 'reporting_gaps': {'documented': [], 'missing': []},
                  'recommendation': {'decision': 'Accept', 'confidence': 'low', 'rationale': 'x', 'citations': ['p1']}}
        council, _ = run_council({'paper_id': 'p', 'sources': SOURCES}, [], review, 'gemini', 'm')
        self.assertEqual(review['claims'][0]['verdict'], 'Cannot be assessed')
        self.assertEqual(review['questions'], [])
        self.assertEqual(review['reporting_gaps']['documented'], [])
        self.assertTrue(council['objections'][0]['rejected_upgrade'])


class SummaryTests(unittest.TestCase):
    def test_shared_cohort_and_resource_detected(self):
        def paper(pid, text, ident):
            return {'paper_id': pid, 'assets': [], 'checks': [], 'claims': [], 'recommendation': {},
                    'sources': [{'id': pid + 's', 'file': 'paper.pdf', 'location': 'page:1', 'kind': 'pdf', 'text': text}],
                    'external_resources': [{'type': 'dataset', 'identifier': ident, 'file': 'paper.pdf', 'location': 'page:1'}]}
        summary = collection_summary([paper('A', 'Framingham Offspring cohort', 'phs000007'),
                                      paper('B', 'data from the Framingham Heart Study', 'phs000007')])
        self.assertEqual(summary['shared_cohorts'][0]['cohort'], 'Framingham')
        self.assertEqual(summary['shared_resources'][0]['identifier'], 'phs000007')


if __name__ == '__main__':
    unittest.main()
