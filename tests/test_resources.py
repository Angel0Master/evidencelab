import unittest
from evidencelab.resources import discover_resources, resource_check


def inv(text, kind='pdf', file='paper.pdf'):
    return {'sources': [{'id': 's1', 'file': file, 'location': 'page:3', 'kind': kind, 'text': text}]}


class ResourceTests(unittest.TestCase):
    def test_accessions_code_and_location(self):
        text = ('Data are deposited in GEO under GSE123456 and dbGaP phs000007.v36.p17. '
                'Code is available at https://github.com/lab/tool. Trial NCT01234567.')
        found = {r['identifier']: r for r in discover_resources(inv(text))}
        self.assertEqual(found['GSE123456']['type'], 'dataset')
        self.assertEqual(found['phs000007.v36.p17']['type'], 'dataset')
        self.assertEqual(found['https://github.com/lab/tool']['type'], 'code')
        self.assertEqual(found['NCT01234567']['type'], 'registry')
        self.assertEqual(found['GSE123456']['location'], 'page:3')
        self.assertTrue(found['GSE123456']['availability_statement'])
        self.assertTrue(all(r['status'] == 'discovered_not_fetched' for r in found.values()))

    def test_third_party_evaluation_flagged_never_fetchable(self):
        found = discover_resources(inv('Comments: https://pubpeer.com/publications/ABC123'))
        self.assertEqual(found[0]['type'], 'prohibited')
        self.assertEqual(found[0]['status'], 'prohibited_not_fetched')
        self.assertIn('regla 5b', resource_check(found)['details'])

    def test_pdf_line_break_truncation_marked(self):
        found = discover_resources(inv('see https://github.com/user/Multicore- TSNE and doi 10.1038/s41586-'))
        self.assertTrue(all(r['type'] == 'incomplete' for r in found), found)

    def test_paper_copy_not_counted_as_dataset(self):
        found = discover_resources(inv('Full text https://pmc.ncbi.nlm.nih.gov/articles/PMC123/'))
        self.assertEqual(found[0]['type'], 'paper_copy')

    def test_spreadsheet_cells_ignored_and_dedup(self):
        self.assertEqual(discover_resources(inv('GSE123456', kind='xlsx')), [])
        found = discover_resources({'sources': [
            {'id': 'a', 'file': 'paper.pdf', 'location': 'page:1', 'kind': 'pdf', 'text': 'GSE123456'},
            {'id': 'b', 'file': 'paper.pdf', 'location': 'page:9', 'kind': 'pdf', 'text': 'GSE123456 again'}]})
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]['occurrences'], ['a', 'b'])

    def test_empty_is_not_proof_of_absence(self):
        check = resource_check([])
        self.assertIn('no prueba', check['details'])


if __name__ == '__main__':
    unittest.main()
