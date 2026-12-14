"""Optional cloud deployment. Requires explicit --execute and fresh dataset. No cloud execution performed here."""
import argparse,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--project',required=True); p.add_argument('--dataset',required=True)
    p.add_argument('--location',default='US'); p.add_argument('--execute',action='store_true')
    a=p.parse_args()
    if not re.fullmatch(r'[a-z][a-z0-9-]{4,29}',a.project) or not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*',a.dataset): p.error('Invalid project/dataset ID')
    if not a.execute:
        print('Plan only: load 8 tables from CSV, create 8 views. Supply --execute to create a NEW dataset; cloud charges possible.'); return
    from google.cloud import bigquery
    import json
    client=bigquery.Client(project=a.project,location=a.location)
    prefix=f'{a.project}.{a.dataset}'
    ds=bigquery.Dataset(prefix); ds.location=a.location
    client.create_dataset(ds,exists_ok=False) # never replace existing user dataset
    schemas=json.loads((ROOT/'sql/bigquery/schema.json').read_text())
    for name,fields in schemas.items():
        schema=[bigquery.SchemaField(k,v,mode='REQUIRED') for k,v in fields.items()]
        cfg=bigquery.LoadJobConfig(schema=schema,source_format=bigquery.SourceFormat.CSV,skip_leading_rows=1,write_disposition=bigquery.WriteDisposition.WRITE_EMPTY)
        with (ROOT/f'data/raw/{name}.csv').open('rb') as fd:
            client.load_table_from_file(fd,f'{prefix}.{name}',job_config=cfg).result()
        print('Loaded',name)
    for statement in (ROOT/'sql/bigquery/02_views.sql').read_text().replace('__DATASET__',prefix).split(';'):
        if statement.strip(): client.query(statement,location=a.location).result()
    print('Views created. Run 03_analysis.sql after replacing __DATASET__ with '+prefix)
if __name__=='__main__': main()
