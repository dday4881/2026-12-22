"""실제 공개 데이터만 확보. 다운로드는 명시적 승인 후, 작은 배치부터."""
from pathlib import Path
from datetime import datetime, timezone
import argparse, csv, hashlib, json, time, uuid, zipfile, io, re
import requests
ROOT=Path(__file__).resolve().parents[1]
META=ROOT/'metadata';FIELDS=['dataset_id','source_url','local_path','sha256','bytes','acquired_at','status','license','params','error_type']

def download(name,url,path,license,params=None,check=None):
    row={'dataset_id':name,'source_url':url,'local_path':path.relative_to(ROOT).as_posix(),'license':license,'params':params or {},'status':'failed'}
    try:
        if path.exists():raise FileExistsError('Use a new acquisition folder')
        with requests.get(url,params=params,timeout=(5,60),stream=True) as r:
            r.raise_for_status();buf=bytearray()
            for chunk in r.iter_content(65536):
                buf.extend(chunk)
                if len(buf)>32*1024*1024:raise ValueError('Individual file exceeds 32 MiB cap')
        b=bytes(buf)
        if not b:raise ValueError('Empty response')
        if check:check(b)
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('xb') as f:f.write(b)
        row.update(status='success',sha256=hashlib.sha256(b).hexdigest(),bytes=len(b),acquired_at=datetime.now(timezone.utc).isoformat())
    except (requests.RequestException,OSError,ValueError,KeyError,TypeError,AssertionError,zipfile.BadZipFile) as exc:row['error_type']=type(exc).__name__
    META.mkdir(exist_ok=True)
    with (META/'acquisition_manifest.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(row,ensure_ascii=False)+'\n')
    p=META/'downloaded_catalog.csv';new=not p.exists()
    with p.open('a',encoding='utf-8-sig' if new else 'utf-8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=FIELDS,extrasaction='ignore');
        if new:writer.writeheader()
        writer.writerow(row)
    print(name,row['status'],row.get('bytes','-'),row.get('error_type',''));time.sleep(1);return row

def check_zip(b):
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        if z.testzip() is not None:raise ValueError('Damaged ZIP')

def check_rows(b):
    rows=json.loads(b)
    if not isinstance(rows,list) or not rows or not all(isinstance(r,dict) and 'unique_key' in r for r in rows):raise ValueError('Invalid/empty NYC rows')

def main():
    p=argparse.ArgumentParser();p.add_argument('dataset',choices=['nyc','ecg','iris']);p.add_argument('--confirm-reviewed',action='store_true');p.add_argument('--limit',type=int,default=10000);p.add_argument('--records',nargs='+',default=['100','101']);p.add_argument('--all-records',action='store_true');a=p.parse_args()
    if not a.confirm_reviewed:p.error('검토 후 --confirm-reviewed 필요')
    run=uuid.uuid4().hex[:12];results=[]
    if a.dataset=='iris':results.append(download('iris_zip','https://archive.ics.uci.edu/static/public/53/iris.zip',ROOT/'01_structured/csv/iris/downloads'/run/'iris.zip','UCI CC BY 4.0',check=check_zip))
    elif a.dataset=='nyc':
        if not 1<=a.limit<=50000:p.error('limit 1..50000')
        for offset in range(0,a.limit,1000):
            params={'$select':'unique_key,created_date,closed_date,complaint_type,agency,borough,status','$where':"created_date >= '2025-01-01T00:00:00' AND created_date < '2025-02-01T00:00:00'",'$order':'created_date ASC, unique_key ASC','$limit':min(1000,a.limit-offset),'$offset':offset}
            r=download('nyc311', 'https://data.cityofnewyork.us/resource/erm2-nwe9.json', ROOT/'01_structured/csv/nyc311/raw'/run/f'page_{offset:05d}.json','NYC Open Data terms',params,check_rows);results.append(r)
            if r['status']!='success':break
            if len(json.loads((ROOT/r['local_path']).read_bytes()))<params['$limit']:break
        # 원천 페이지는 변경하지 않고 실제 수집 값만 CSV로 변환.
        seen=set();rows=[]
        for r in results:
            if r['status']!='success':continue
            for item in json.loads((ROOT/r['local_path']).read_bytes()):
                if item['unique_key'] not in seen:seen.add(item['unique_key']);rows.append(item)
        if rows:
            dest=ROOT/'01_structured/csv/nyc311/derived'/run/'nyc311.csv';dest.parent.mkdir(parents=True)
            with dest.open('x',encoding='utf-8-sig',newline='') as f:
                w=csv.DictWriter(f,fieldnames=['unique_key','created_date','closed_date','complaint_type','agency','borough','status'],extrasaction='ignore');w.writeheader();w.writerows(rows)
            provenance={'status':'derived','path':dest.relative_to(ROOT).as_posix(),'count':len(rows),'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'parents':[r['local_path'] for r in results if r['status']=='success'],'note':'입수 시점 모델 입력에서 closed_date/status 누수 방지 필요'}
            (dest.parent/'derived_manifest.json').write_text(json.dumps(provenance,ensure_ascii=False,indent=2),encoding='utf-8')
    else:
        all_records='100 101 102 103 104 105 106 107 108 109 111 112 113 114 115 116 117 118 119 121 122 123 124 200 201 202 203 205 207 208 209 210 212 213 214 215 217 219 220 221 222 223 228 230 231 232 233 234'.split()
        records=all_records if a.all_records else a.records
        if any(n not in all_records for n in records):p.error('Unknown MIT-BIH record')
        for n in records:
            for ext in ('hea','dat','atr'):
                filename=f'{n}.{ext}';r=download('mitdb_'+n,'https://physionet.org/files/mitdb/1.0.0/'+filename,ROOT/'04_signals/ecg/mitdb'/run/filename,'ODC Attribution; Moody & Mark');results.append(r)
                if r['status']!='success':break
    print('files acquired:',sum(r['status']=='success' for r in results),'/',len(results))
    return int(not results or any(r['status']!='success' for r in results))
if __name__=='__main__':raise SystemExit(main())
