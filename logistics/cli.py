import argparse
import csv
import json
import os
import shutil
import tempfile
from pathlib import Path
from .synthetic import generate
from .analytics import analyze
from .store import publish
from .mock_api import ingest
from .dashboard import render


def main():
    p=argparse.ArgumentParser(description='Run an independent synthetic logistics demo')
    p.add_argument('--output',default='output/demo')
    p.add_argument('--database',default=os.environ.get('LOGISTICS_DATABASE','output/demo.db'))
    p.add_argument('--seed',type=int,default=42)
    p.add_argument('--excel',action='store_true')
    p.add_argument('--source',choices=['local','mock-api'],default='local')
    p.add_argument('--page-size',type=int,default=25)
    a=p.parse_args()
    out=Path(a.output)
    out.parent.mkdir(parents=True,exist_ok=True)
    if not a.database.startswith(('postgresql://','postgres://')):
        Path(a.database).parent.mkdir(parents=True,exist_ok=True)
    data=ingest(a.seed,a.page_size) if a.source=='mock-api' else generate(a.seed)
    reports=analyze(data)
    if out.exists():
        raise SystemExit('Output exists. Choose a new directory; existing reports are never overwritten.')
    stage=Path(tempfile.mkdtemp(prefix='.staging-',dir=out.parent))
    try:
        for name,rows in reports.items():
            with (stage/f'{name}.csv').open('w',newline='',encoding='utf-8') as f:
                if rows:
                    writer=csv.DictWriter(f,fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
        if a.excel:
            from openpyxl import Workbook
            from openpyxl.styles import Font, PatternFill
            wb=Workbook(); wb.remove(wb.active)
            for name,rows in reports.items():
                ws=wb.create_sheet(name)
                if rows:
                    ws.append(list(rows[0])); [ws.append(list(r.values())) for r in rows]
                    for c in ws[1]: c.font=Font(bold=True,color='FFFFFF'); c.fill=PatternFill('solid',fgColor='264B63')
                    ws.freeze_panes='A2'; ws.auto_filter.ref=ws.dimensions
            wb.save(stage/'reports.xlsx')
        (stage/'dashboard.html').write_text(render(reports,data['cutoff']),encoding='utf-8')
        (stage/'metadata.json').write_text(json.dumps({'synthetic':True,'source':a.source,'cutoff':data['cutoff'],'seed':a.seed,'row_counts':{k:len(v) for k,v in reports.items()}},indent=2))
        state=publish(a.database,data,reports)
        # Directory rename publishes a complete bundle; DB and filesystem are separate transactions.
        stage.rename(out)
    finally:
        if stage.exists(): shutil.rmtree(stage)
    print(json.dumps({'database':state,'output':str(out),'row_counts':{k:len(v) for k,v in reports.items()}},indent=2))

if __name__=='__main__': main()
