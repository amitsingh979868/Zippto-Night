"""Phase 2: run sql/answers.sql. Uses DuckDB if installed, otherwise SQLite (same SQL runs on both).
Run from the repo root: python src/run_sql.py"""
import re, sys, pandas as pd
TABLES = [('orders_raw','data/raw/orders.csv'),('orders_clean','data/clean/orders_clean.csv'),('stores','data/raw/stores.csv'),
          ('experiment_assignment','data/raw/experiment_assignment.csv'),('cost_rider_by_hour','data/raw/cost_rider_by_hour.csv')]

def connect():
    try:
        import duckdb
        con = duckdb.connect()
        for t, f in TABLES:
            types = "types={'order_ts_ist':'VARCHAR'}" if t == 'orders_clean' else "types={'created_at':'VARCHAR'}" if t == 'orders_raw' else ''
            con.execute(f"CREATE TABLE {t} AS SELECT * FROM read_csv('{f}', auto_detect=true{', ' + types if types else ''})")
        return 'duckdb', lambda q: con.execute(q).df()
    except Exception as e:
        print(f'(DuckDB unavailable: {e}; using SQLite)')
        import sqlite3
        db = sqlite3.connect(':memory:')
        for t, f in TABLES: pd.read_csv(f).to_sql(t, db, index=False)
        return 'sqlite', lambda q: pd.read_sql_query(q, db)

def run(print_out=True):
    engine, q = connect()
    results = {}
    sql = open('sql/answers.sql').read()
    for blk in re.split(r'\n(?=-- Q\d+)', sql)[1:]:
        title = blk.splitlines()[0]; key = title.split(':')[0].replace('-- ', '').strip()
        body = '\n'.join(l for l in blk.splitlines() if not l.startswith('--'))
        dfs = [q(x) for x in body.split(';') if x.strip()]
        results[key] = dfs
        if print_out:
            print(title)
            for d in dfs: print(d.to_string(index=False))
            print()
    return engine, results

if __name__ == '__main__':
    eng, _ = run(); print('engine:', eng)
