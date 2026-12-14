from pathlib import Path
import sqlite3
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
TABLES=['dim_date','dim_channel','dim_campaign','dim_user','fact_ads_daily','fact_events','fact_subscriptions','fact_transactions']
VIEWS=['v_user_milestones','v_retention','v_funnel','v_daily_activity','v_daily_commerce','v_daily_mrr','v_acquisition']
REPORTS=['funnel_by_channel','retention_by_channel','cohort_retention','acquisition_scorecard','daily_trend','revenue_mix','renewal']
def build():
    con=sqlite3.connect(':memory:')
    con.executescript((ROOT/'sql/local/01_schema.sql').read_text())
    for t in TABLES:
        d=pd.read_csv(ROOT/f'data/raw/{t}.csv')
        con.executemany(f"INSERT INTO {t} VALUES ({','.join('?' for _ in d.columns)})",d.itertuples(index=False,name=None))
    con.executescript((ROOT/'sql/local/02_views.sql').read_text()); con.commit()
    return con
def export(con):
    for v in VIEWS: pd.read_sql_query(f'SELECT * FROM {v}',con).to_csv(ROOT/f'data/processed/{v[2:]}.csv',index=False)
    queries=[q.strip() for q in (ROOT/'sql/local/03_analysis.sql').read_text().split(';') if q.strip()]
    assert len(queries)==len(REPORTS)
    for name,q in zip(REPORTS,queries): pd.read_sql_query(q,con).to_csv(ROOT/f'reports/{name}.csv',index=False)
if __name__=='__main__':
    with build() as con: export(con)
