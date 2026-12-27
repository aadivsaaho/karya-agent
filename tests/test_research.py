import io,json,unittest
from unittest.mock import patch
import research

class ResearchTests(unittest.TestCase):
    def test_lookup_background_fixed_host_and_bounded(self):
        data={'query':{'search':[{'pageid':123,'title':'Srinivasa Ramanujan','snippet':'A <span>mathematician</span>'}]}}
        with patch('research.urlopen') as opener:
            rows=research.lookup('Srinivasa Ramanujan','background',lambda req,timeout:io.BytesIO(json.dumps(data).encode()))
        self.assertEqual(rows[0]['url'],'https://en.wikipedia.org/?curid=123')
        self.assertEqual(rows[0]['summary'],'A mathematician')
    def test_citation_uses_real_doi_only(self):
        data={'message':{'items':[{'DOI':'10.1000/test.1','title':['Example publication'],'container-title':['Example Journal']},{'DOI':'https://evil.example','title':['Other']}]}}
        rows=research.lookup('example paper','papers',lambda req,timeout:io.BytesIO(json.dumps(data).encode()))
        self.assertEqual(len(rows),1);self.assertEqual(rows[0]['url'],'https://doi.org/10.1000/test.1')
    def test_private_details_or_url_never_sent(self):
        for query in ['person@example.com','phone 1234567890','https://evil.example']:
            with self.assertRaises(ValueError):research.lookup(query,'background',lambda *a,**k:self.fail('external call should not happen'))
    def test_zero_results_fail_closed(self):
        with self.assertRaises(ValueError):research.lookup('public topic','background',lambda req,timeout:io.BytesIO(b'{"query":{"search":[]}}'))
