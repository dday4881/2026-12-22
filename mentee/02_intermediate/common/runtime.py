"""공통 기반 코드: 입력 경로, 파일 저장, 실행 증빙. TODO 실습 대상 아님."""
from pathlib import Path
import os, json, csv, hashlib, tempfile, importlib
from datetime import datetime, timezone
import sys
ROOT = Path(__file__).resolve().parents[1]
FOLDERS = ['01_file_inspection','02_pdf_parsing','03_excel_html_parsing','04_ocr_processing','05_image_preprocessing','06_dataset_labeling','07_metadata_chunking','08_preprocessing_pipeline']
MODULES = ['inspect_files','parse_pdf','parse_documents','preprocess_ocr','preprocess_image','build_dataset','create_chunks','pipeline']
from dotenv import load_dotenv
# 작업 디렉터리가 달라도 현재 난이도에서만 설정을 읽습니다. 이미 지정한 셸 값을 우선합니다.
load_dotenv(ROOT / '.env', override=False, encoding='utf-8-sig', interpolate=False)
CLASS_NAMES = ['Bear', 'Bird', 'Cat', 'Dog', 'Elephant', 'Frog', 'Horse', 'Lion', 'Monkey', 'Tiger']
CLASS_BY_ID = dict(enumerate(CLASS_NAMES))
REL = {'pdf': '06_documents/pdf/biber.pdf', 'html': '02_semi_structured/html/nginx_index.html', 'excel': '01_structured/excel/iris_measurements.xlsx', 'image': '03_images/cat/chelsea.png', 'signal': '04_signals/demo/wave4.dat', 'phantom': '05_medical_images/demo/phantom.raw.gz', 'dicom': '05_medical_images/demo/phantom_sc.dcm', 'video': '07_videos/motion/motion.mp4'}
CORE = {'pdf','html','excel','image'}
ALLOWED = {'.pdf':'pdf','.html':'html','.htm':'html','.xlsx':'excel','.png':'image','.jpg':'image','.jpeg':'image'}
IRIS_FIELDS = ['sepal_length_cm','sepal_width_cm','petal_length_cm','petal_width_cm','species']
BIBER_HASH = 'c2c7761b8337424babbbdee777be8dd190ba110b2ccbe2b70f4cc5ac3d1d4b34'
CAT_HASH = '596aa1e7cb875eb79f437e310381d26b338a81c2da23439704a73c4651e8c4bb'

def now(): return datetime.now(timezone.utc).isoformat()
def sha256(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
    return h.hexdigest()
def json_default(value):
    if hasattr(value,'isoformat'): return value.isoformat()
    raise TypeError(f'JSON 변환 불가: {type(value).__name__}')
def write_json(path, value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False, default=json_default)+'\n',encoding='utf-8')
def read_json(path): return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def write_jsonl(path, rows):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',encoding='utf-8',newline='\n') as f:
        for r in rows: f.write(json.dumps(r,ensure_ascii=False,allow_nan=False,default=json_default)+'\n')
def read_jsonl(path): return [json.loads(s) for s in Path(path).read_text(encoding='utf-8').splitlines() if s.strip()]
def write_csv(path, headers, rows):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(headers);w.writerows(rows)
def read_csv(path):
    with Path(path).open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))
def file_hashes(out,exclude=()):
    return {p.relative_to(out).as_posix():sha256(p) for p in sorted(Path(out).rglob('*')) if p.is_file() and p.name not in exclude}
def safe_child(root, rel):
    root=Path(root).resolve(); p=(root/rel).resolve()
    if not p.is_relative_to(root): raise ValueError(f'허용 경로 밖: {rel}')
    return p

def datasets_root(root=ROOT):
    override=os.environ.get('DATASETS_ROOT')
    if override: return (root / Path(override).expanduser()).resolve()
    for p in [root,*root.parents]:
        if (p/'semester_02_datasets').is_dir(): return (p/'semester_02_datasets').resolve()
    raise FileNotFoundError('semester_02_datasets 폴더가 없습니다. DATASETS_ROOT를 지정하세요.')

def context(root=ROOT):
    root=Path(root).resolve(); cfg=read_json(root/'project.json')
    if type(cfg['chunk_size']) is not int or type(cfg['overlap']) is not int or not 1<=cfg['chunk_size']<=10000 or not 0<=cfg['overlap']<cfg['chunk_size']: raise ValueError('1 <= chunk_size <= 10000, 0 <= overlap < chunk_size')
    if type(cfg['image_size']) is not int or not 16<=cfg['image_size']<=2048 or cfg['image_mode'] not in ('pad','resize','crop'): raise ValueError('image_size 16~2048 및 image_mode 확인')
    if cfg['level'] not in ('basic','intermediate','advanced') or cfg['ocr_mode'] not in ('auto','off'): raise ValueError('level / ocr_mode 설정 오류')
    data_root=datasets_root(root); catalog={r['local_path']:r for r in read_csv(data_root/'metadata/dataset_catalog.csv')}
    sources=[]
    for kind, rel in REL.items():
        if kind in CORE and not cfg.get('include_defaults',True): continue
        p=data_root/rel
        if not p.is_file():
            if kind in CORE: raise FileNotFoundError(f'필수 원천 누락: {p}')
            continue
        actual=sha256(p); meta=catalog.get(rel,{})
        if actual!=meta.get('sha256'): raise ValueError(f'공통 원천 해시 불일치: {rel}')
        sources.append({'id':kind,'kind':kind,'path':p,'sha256':actual,'source_url':meta.get('source_url',''),'license':meta.get('license',''),'usage_review':meta.get('status','review_required'),'required':kind in CORE,'provided':True,'sheet':'Iris' if kind=='excel' else None,'header_row':1,'headers':IRIS_FIELDS if kind=='excel' else None})
    for i, x in enumerate(cfg.get('extra_sources',[]),1):
        p=safe_child(root/'data/raw/own',x['path'])
        kind=ALLOWED.get(p.suffix.lower())
        if kind is None: raise ValueError('자율 원천 지원: PDF, HTML, XLSX, PNG, JPG')
        if not x.get('source_url') or not x.get('usage_review') or x['usage_review'] not in ('education_allowed','review_required') or not x.get('license'): raise ValueError('자율 원천의 출처/이용조건/검토 상태를 기입하세요.')
        if not p.is_file(): raise FileNotFoundError(p)
        if kind=='image' and p.name.casefold()=='chelsea.png' and sha256(p)!=CAT_HASH:raise ValueError('다른 자율 이미지에는 chelsea.png 외의 고유 이름을 사용하세요.')
        if kind=='excel' and (not x.get('sheet') or not x.get('headers') or type(x.get('header_row',1)) is not int or x.get('header_row',1)<1): raise ValueError('자율 XLSX: sheet, headers, header_row를 지정하세요.')
        sources.append({'id':f'own_{i:03d}','kind':kind,'path':p,'sha256':sha256(p),'source_url':x['source_url'],'license':x['license'],'usage_review':x['usage_review'],'required':True,'provided':False,'sheet':x.get('sheet'),'header_row':x.get('header_row',1),'headers':x.get('headers')})
    core=[s for s in sources if s['required']]
    if not core: raise ValueError('처리 대상이 없습니다.')
    if len({s['sha256'] for s in core})!=len(core) or len({s['path'].name.casefold() for s in core})!=len(core): raise ValueError('동일 원천 해시 또는 같은 파일명 중복. 파일별 고유 이름 사용')
    payload={'config':cfg,'sources':source_records(dict(root=root, data_root=data_root, sources=sources))}
    fingerprint=hashlib.sha256(json.dumps(payload,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
    return {'root':root,'data_root':data_root,'cfg':cfg,'sources':sources,'fingerprint':fingerprint}
def sources_of(ctx,kind): return [s for s in ctx['sources'] if s['kind']==kind and s['required']]
def assert_raw(ctx):
    for s in ctx['sources']:
        if sha256(s['path'])!=s['sha256']: raise ValueError(f'원천 변경 감지: {s["path"].name}')
def source_records(ctx):
    return [{**{k:v for k,v in s.items() if k!='path'},'path':s['path'].relative_to(ctx['data_root'] if s['provided'] else ctx['root']).as_posix()} for s in ctx['sources']]
def label_hash(ctx): return sha256(ctx['root']/'reports/label_review.xlsx')
def load_stage(n): return importlib.import_module(f'{FOLDERS[n-1]}.{MODULES[n-1]}')
# 7교시는 앞서 만든 문서·이미지·라벨 산출물을 읽습니다.
DEPS={1:(),2:(1,),3:(1,),4:(1,),5:(1,),6:(5,),7:(2,3,4,5,6)}
def manifest_ok(out,ctx,n):
    m=read_json(out/'stage_manifest.json')
    if m['status']!='completed' or m['fingerprint']!=ctx['fingerprint'] or m['stage']!=n: raise ValueError(f'{n}교시 결과가 현재 원천/설정과 다릅니다. 다시 실행하세요.')
    if n in (6,7) and m.get('label_review_sha256')!=label_hash(ctx): raise ValueError(f'{n}교시 이후 라벨 검수표가 변경되었습니다. 6교시부터 재실행하세요.')
    if file_hashes(out,('stage_manifest.json',))!=m['outputs']: raise ValueError(f'{n}교시 결과 파일 변경/누락. 다시 실행하세요.')
    return m

def latest(ctx,n,seen=None):
    parent=ctx['root']/FOLDERS[n-1]/'outputs'
    ptr=read_json(parent/'latest.json'); out=safe_child(parent,ptr['run'])
    m=manifest_ok(out,ctx,n)
    for k,digest in m['dependencies'].items():
        dep=latest(ctx,int(k));
        if sha256(dep/'stage_manifest.json')!=digest: raise ValueError(f'{n}교시 선행 결과가 변경되었습니다. 해당 교시 재실행 필요')
    return out

def execute_stage(ctx,n,out,previous):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    dep={k:previous[k] for k in DEPS[n]}
    m={'stage':n,'status':'failed','fingerprint':ctx['fingerprint'],'started_at':now(),'dependencies':{},'errors':[]}
    if n in (6,7):m['label_review_sha256']=label_hash(ctx)
    try:
        for k,p in dep.items(): manifest_ok(p,ctx,k);m['dependencies'][str(k)]=sha256(p/'stage_manifest.json')
        result=load_stage(n).run(ctx,out,dep)
        assert_raw(ctx)
        if n in (6,7) and m['label_review_sha256']!=label_hash(ctx): raise ValueError('실행 중 검수표가 변경됨')
        m.update(status='completed',result=result,outputs=file_hashes(out,('stage_manifest.json',)))
        return result
    except Exception as e:
        m['errors'].append(f'{type(e).__name__}: {e}');raise
    finally:
        m['finished_at']=now();write_json(out/'stage_manifest.json',m)

def standalone(n):
    parent=ROOT/FOLDERS[n-1]/'outputs';parent.mkdir(parents=True,exist_ok=True)
    ptr=parent/'latest.json';ptr.unlink(missing_ok=True)
    try:
        from common.course_checks import require_code
        require_code(n)
        ctx=context()
        dep={k:latest(ctx,k) for k in DEPS[n]}
        out=Path(tempfile.mkdtemp(prefix='run_',dir=parent)); result=execute_stage(ctx,n,out,dep)
        write_json(ptr,{'run':out.name});print(json.dumps(result,ensure_ascii=False,indent=2));print('OUTPUT:',out)
    except FileNotFoundError as e:
        print('선행 교시 실행 또는 입력 파일 확인:',e,file=sys.stderr);raise SystemExit(1)
    except Exception as e:
        print(f'실습 중단: {type(e).__name__}: {e}',file=sys.stderr);raise SystemExit(1)
