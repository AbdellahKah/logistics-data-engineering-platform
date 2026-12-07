import unittest
from logistics.mock_api import ingest, collect_pages
from logistics.synthetic import generate
from logistics.analytics import analyze
from logistics.dashboard import render

class APITests(unittest.TestCase):
    def test_real_loopback_pagination(self):
        self.assertEqual(ingest(42,17),generate(42))
    def test_missing_page(self):
        with self.assertRaises(ValueError):
            collect_pages(lambda p,s: {'page':p,'total':3,'items':[{}], 'next_page':None}, 2)
    def test_changing_total(self):
        def fetch(p,s): return {'page':p,'total':3 if p==1 else 4,'items':[{},{}] if p==1 else [{}], 'next_page':2 if p==1 else None}
        with self.assertRaises(ValueError): collect_pages(fetch,2)
    def test_repeated_page(self):
        with self.assertRaises(ValueError):
            collect_pages(lambda p,s: {'page':1,'total':3,'items':[{},{}],'next_page':1},2)
    def test_empty_collection(self):
        self.assertEqual(collect_pages(lambda p,s:{'page':1,'total':0,'items':[],'next_page':None}),[])
    def test_dashboard(self):
        data=generate(); report=analyze(data); report['sales'][0]['team']='<script>alert(1)</script>'
        page=render(report,data['cutoff']); self.assertIn('Synthetic records only',page); self.assertNotIn('<script>',page); self.assertIn('&lt;script&gt;',page)
