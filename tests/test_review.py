import copy
import unittest
from evidencelab.review import validate_review, select_sources


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.sources = [{'id':'src1','file':'paper.pdf','location':'page 1','paper_id':'p','kind':'pdf','text':'The sample included 100 participants.'}]
        self.review = {'summary':'Resumen breve.', 'claims':[{'id':'C1','text':'100 participantes',
            'verdict':'Cannot be assessed','rationale':'Solo texto publicado.', 'citations':['src1'],
            'evidence':[{'source_id':'src1','quote':'sample included 100 participants'}], 'check_ids':[]}],
            'reporting_gaps':{'documented':[],'missing':[]}, 'questions':[],
            'recommendation':{'decision':'Major revision','confidence':'low','rationale':'Ejemplo sintético.', 'citations':['src1']}}
    def test_valid(self):
        self.assertEqual(validate_review(self.review,self.sources,[])['claims'][0]['id'],'C1')
    def test_invented_citation_rejected(self):
        self.review['claims'][0]['citations']=['invented']
        with self.assertRaises(ValueError): validate_review(self.review,self.sources,[])
    def test_invented_quote_rejected(self):
        self.review['claims'][0]['evidence'][0]['quote']='sample included 999 participants'
        with self.assertRaises(ValueError): validate_review(self.review,self.sources,[])
    def test_wrong_verdict_rejected(self):
        self.review['claims'][0]['verdict']='Supported'
        with self.assertRaises(ValueError): validate_review(self.review,self.sources,[])
    def test_unsupported_computation_rejected(self):
        self.review['claims'][0]['check_ids']=['made-up']
        with self.assertRaises(ValueError): validate_review(self.review,self.sources,[])
    def test_summary_limit(self):
        self.review['summary']='word '*151
        with self.assertRaises(ValueError): validate_review(self.review,self.sources,[])
    def test_unsegmented_summary_cannot_bypass_limit(self):
        self.review['summary']='研究'*151
        with self.assertRaises(ValueError): validate_review(self.review,self.sources,[])
    def test_short_cjk_summary_is_preserved(self):
        self.review['summary']='研究概要。'
        self.assertEqual(validate_review(self.review,self.sources,[])['summary'],'研究概要。')
    def test_bounded_source_packet(self):
        sources=[dict(self.sources[0],id=str(i),text='x'*8000) for i in range(10)]
        packet, coverage=select_sources(sources,10000)
        self.assertLess(coverage['selected_sources'],coverage['total_sources'])
        self.assertLessEqual(coverage['source_packet_chars'],10000)
        self.assertTrue(packet[0]['excerpt_truncated'])
    def test_semantic_limitation_is_explicit(self):
        # Known failure: mechanical citation validation cannot detect semantic contradiction.
        self.review['claims'][0]['text']='El estudio incluyó 999 participantes.'
        result=validate_review(self.review,self.sources,[])
        self.assertIn('999',result['claims'][0]['text'])

if __name__ == '__main__': unittest.main()
