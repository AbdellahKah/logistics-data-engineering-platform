"""Transactional analytical snapshots; SQLite by default, optional PostgreSQL."""
import hashlib
import json
import sqlite3
from pathlib import Path


def connect(database):
    if database.startswith(('postgresql://','postgres://')):
        import psycopg
        return psycopg.connect(database), '%s'
    return sqlite3.connect(Path(database)), '?'


def publish(database, data, reports):
    digest = hashlib.sha256(json.dumps(data, sort_keys=True, separators=(',',':')).encode()).hexdigest()
    conn, param = connect(database)
    try:
        with conn:
            cur = conn.cursor()
            cur.execute('CREATE TABLE IF NOT EXISTS batches (cutoff TEXT PRIMARY KEY, digest TEXT NOT NULL)')
            existing = cur.execute(f'SELECT digest FROM batches WHERE cutoff={param}', (data['cutoff'],)).fetchone()
            if existing:
                if existing[0] != digest:
                    raise ValueError('same cutoff has a different input digest; explicit migration required')
                return 'unchanged'
            cur.execute(f'INSERT INTO batches VALUES ({param},{param})', (data['cutoff'],digest))
            for name, rows in reports.items():
                if name not in {'crm','sales','parcels','customers'}:
                    raise ValueError('unknown report')
                # Fixed report names; generic row payload retains source-derived types.
                cur.execute(f'CREATE TABLE IF NOT EXISTS report_{name} (cutoff TEXT NOT NULL, row_id INTEGER NOT NULL, payload TEXT NOT NULL, PRIMARY KEY(cutoff,row_id))')
                cur.executemany(f'INSERT INTO report_{name} VALUES ({param},{param},{param})', [(data['cutoff'],i,json.dumps(row,sort_keys=True)) for i,row in enumerate(rows)])
        return 'published'
    finally:
        conn.close()
