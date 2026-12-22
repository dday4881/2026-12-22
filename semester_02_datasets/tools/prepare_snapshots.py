"""강사 PC에서 실제 API 응답을 확보합니다. 가짜 응답을 만들지 않습니다."""
from pathlib import Path
from datetime import datetime, timezone
import argparse, hashlib, json, uuid, time
import requests
from api_specs import SPECS, TIMEOUT, headers_for
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'02_semi_structured/api_snapshots'

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--confirm-reviewed',action='store_true')
    parser.add_argument('--sources',nargs='+',choices=['weather','usgs','geo','soda'],default=['weather','usgs'])
    args=parser.parse_args()
    if not args.confirm_reviewed: parser.error('이용조건 검토 후 --confirm-reviewed 를 지정하세요.')
    BASE.mkdir(parents=True,exist_ok=True)
    summary=[]
    for name in args.sources:
        spec=SPECS[name]; stamp=datetime.now(timezone.utc).isoformat(); folder=BASE/name/uuid.uuid4().hex[:12];folder.mkdir(parents=True)
        meta={'source':name,'source_url':spec['url'],'params':spec['params'],'started_at':stamp,'status':'failed','source_mode':'live','license':spec['license']}
        try:
            r=requests.get(spec['url'],params=spec['params'],headers=headers_for(name),timeout=TIMEOUT,allow_redirects=False)
            meta['http_status']=r.status_code;r.raise_for_status();meta['content_type']=r.headers.get('Content-Type','')
            if r.status_code==204 and name=='usgs': meta.update(status='empty',count=0,acquired_at=datetime.now(timezone.utc).isoformat())
            elif r.status_code==200 and 'json' in meta['content_type'].lower():
                raw=r.content
                (folder/spec['file']).write_bytes(raw)
                meta.update(raw_file=spec['file'],sha256=hashlib.sha256(raw).hexdigest(),acquired_at=datetime.now(timezone.utc).isoformat())
                data=json.loads(raw)
                if name=='weather':
                    a=data['hourly'];count=len(a['time']);assert all(isinstance(a[k],list) and len(a[k])==count for k in ['time','temperature_2m','precipitation'])
                elif name=='usgs': assert isinstance(data['features'],list);count=len(data['features'])
                elif name=='geo': assert isinstance(data.get('results',[]),list);count=len(data.get('results',[]))
                else: assert isinstance(data,list);count=len(data)
                meta.update(status='success' if count else 'empty',count=count)
            else: raise ValueError('Unexpected HTTP status or media')
        except (requests.RequestException, OSError, ValueError, KeyError,TypeError,AssertionError) as e:meta['error_type']=type(e).__name__
        meta['finished_at']=datetime.now(timezone.utc).isoformat();(folder/'snapshot.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
        if meta['status'] in ('success','empty'):
            (BASE/name/'latest.json').write_text(json.dumps({'folder':folder.name}),encoding='utf-8')
        summary.append(meta);print(name,meta['status'],meta.get('count'),folder)
        time.sleep(1)
    (BASE/'last_capture_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
    return 0 if all(m['status'] in ('success','empty') for m in summary) else 1
if __name__=='__main__':raise SystemExit(main())
