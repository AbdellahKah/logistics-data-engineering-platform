"""Install and verify PostgreSQL BI views for the isolated demonstration database."""
import argparse
import os
from pathlib import Path


def install(conn, sql_file):
    with conn.transaction():
        conn.execute(Path(sql_file).read_text(encoding='utf-8'))


def verify(conn):
    result = {}
    for name in ('crm', 'sales', 'parcels', 'customers'):
        # Names are fixed, never user-supplied.
        source = conn.execute(f'SELECT count(*) FROM public.report_{name} WHERE cutoff::timestamptz = (SELECT max(cutoff::timestamptz) FROM public.batches)').fetchone()[0]
        count = conn.execute(f'SELECT count(*) FROM bi.latest_{name}').fetchone()[0]
        if source != count:
            raise ValueError(f'{name}: view reconciliation failed')
        result[name] = count
    return result


def main():
    import psycopg
    import json
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sql', default='sql/bi_views.sql')
    args = parser.parse_args()
    dsn = os.environ.get('LOGISTICS_DATABASE', '')
    if not dsn.startswith(('postgresql://', 'postgres://')):
        parser.error('Set LOGISTICS_DATABASE to the isolated PostgreSQL demo DSN')
    with psycopg.connect(dsn) as conn:
        install(conn, args.sql)
        print(json.dumps(verify(conn), indent=2))


if __name__ == '__main__':
    main()
