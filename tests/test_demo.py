import copy
import sqlite3
from contextlib import closing
import tempfile
import unittest
from pathlib import Path
from logistics.synthetic import generate
from logistics.analytics import analyze, unique
from logistics.store import publish

class DemoTests(unittest.TestCase):
    def setUp(self): self.data=generate(); self.reports=analyze(self.data)
    def test_reconciliation(self):
        self.assertEqual(sum(x['portfolio'] for x in self.reports['crm']),len(self.data['leads']))
        self.assertEqual(sum(x['mtd_pickups'] for x in self.reports['sales']),len(self.data['orders']))
        self.assertEqual(len(self.reports['parcels']),len(self.data['orders']))
    def test_duplicates(self):
        self.assertEqual(len(unique([{'id':1},{'id':1}], 'id')),1)
        with self.assertRaises(ValueError): unique([{'id':1,'x':1},{'id':1,'x':2}],'id')
    def test_unknown_owner(self):
        self.data['orders'][0]['owner_id']='UNKNOWN'
        with self.assertRaises(ValueError): analyze(self.data)
    def test_orphan_scan(self):
        self.data['scans'][0]['parcel_id']='UNKNOWN'
        with self.assertRaises(ValueError): analyze(self.data)
    def test_terminal_never_inactive(self):
        for p in self.reports['parcels']:
            if p['status'] in {'DELIVERED','RETURNED','DAMAGED','LOST'}: self.assertNotEqual(p['exception'],'INACTIVE')
    def test_threshold(self):
        for p in self.reports['parcels']:
            if p['exception']=='INACTIVE': self.assertGreaterEqual(p['inactive_hours'],48)
    def test_atomic_and_rerun(self):
        with tempfile.TemporaryDirectory() as t:
            db=str(Path(t)/'demo.db')
            self.assertEqual(publish(db,self.data,self.reports),'published')
            self.assertEqual(publish(db,self.data,self.reports),'unchanged')
            changed=copy.deepcopy(self.data); changed['owners'][0]['target']+=1
            with self.assertRaises(ValueError): publish(db,changed,analyze(changed))
            with closing(sqlite3.connect(db)) as conn: self.assertEqual(conn.execute('SELECT COUNT(*) FROM batches').fetchone()[0],1)
    def test_transaction_rollback(self):
        with tempfile.TemporaryDirectory() as t:
            db=str(Path(t)/'demo.db')
            with self.assertRaises(ValueError): publish(db,self.data,{'crm':self.reports['crm'],'invalid':[]})
            with closing(sqlite3.connect(db)) as c: self.assertEqual(c.execute('SELECT COUNT(*) FROM batches').fetchone()[0],0)

if __name__=='__main__': unittest.main()
