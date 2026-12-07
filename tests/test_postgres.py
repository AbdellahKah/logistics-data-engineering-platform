"""Opt-in integration checks; run only against a fresh disposable PostgreSQL database."""
import os
import unittest
from pathlib import Path
from logistics.analytics import analyze
from logistics.synthetic import generate
from logistics.store import publish
from logistics.bi import install, verify


@unittest.skipUnless(os.environ.get('LOGISTICS_TEST_POSTGRES'), 'disposable PostgreSQL DSN not configured')
class PostgresIntegration(unittest.TestCase):
    def test_publication_and_typed_views(self):
        import psycopg
        dsn = os.environ['LOGISTICS_TEST_POSTGRES']
        data = generate()
        reports = analyze(data)
        with psycopg.connect(dsn) as conn:
            if conn.execute("SELECT to_regclass('public.batches')").fetchone()[0] is not None:
                self.fail('Use a fresh disposable database; existing tables will not be modified')
        self.assertEqual(publish(dsn, data, reports), 'published')
        self.assertEqual(publish(dsn, data, reports), 'unchanged')
        with psycopg.connect(dsn) as conn:
            install(conn, Path(__file__).resolve().parents[1] / 'sql/bi_views.sql')
            self.assertEqual(verify(conn), {k: len(v) for k, v in reports.items()})
            self.assertEqual(conn.execute('SELECT count(*) FROM public.batches').fetchone()[0], 1)
            self.assertEqual(conn.execute('SELECT sum(mtd_pickups) FROM bi.latest_sales').fetchone()[0], sum(x['mtd_pickups'] for x in reports['sales']))
            self.assertEqual(conn.execute('SELECT sum(portfolio) FROM bi.latest_crm').fetchone()[0], sum(x['portfolio'] for x in reports['crm']))
            self.assertEqual(conn.execute('SELECT pg_typeof(cutoff)::text, pg_typeof(mtd_pickups)::text FROM bi.latest_sales LIMIT 1').fetchone(), ('timestamp with time zone', 'integer'))
            install(conn, Path(__file__).resolve().parents[1] / 'sql/bi_views.sql')
            self.assertEqual(verify(conn)['parcels'], 300)
