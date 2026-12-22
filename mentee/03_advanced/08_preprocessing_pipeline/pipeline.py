"""8교시: 1~7교시에서 완성한 동일 함수를 통합합니다. 별도 정답 구현 없음."""
from pathlib import Path
import sys, shutil
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common.runtime import *
from common.plotting import plt,save_plot

EXPORT={2:['extracted_tables.csv','text_blocks.json'],3:['excel_records.jsonl','sheet_profile.json'],5:['images','image_manifest.json'],6:['labels.csv','label_manifest.json'],7:['documents.jsonl','chunks.jsonl','quality_report.json','validation_results.csv']}

def export_results(previous,out):
    for n,names in EXPORT.items():
        for name in names:
            src=previous[n]/name
            if not src.exists() and name=='images':(out/name).mkdir(exist_ok=True);continue
            # TODO 20261222-A-08-01 · 최종 파일과 이미지 폴더 내보내기 [필수]
            # [입력] src는 이번 실행의 단계별 결과이고 name은 내보낼 상대 이름, out은 새 통합
            #    폴더입니다.
            # [할 일] src가 디렉터리이면 하위 트리까지, 일반 파일이면 파일 한 개를 복사하세요. 둘 다 out
            #    아래에서 name을 유지하세요. 원본은 남겨 두세요.
            # [확인] 최종 폴더에 images/chelsea.png와 documents.jsonl이 모두 있고
            #    stages에도 대응 파일이 남아야 합니다.
            raise NotImplementedError("20261222-A-08-01: TODO 완성 후 다시 실행")
            # END TODO 20261222-A-08-01

def run_pipeline(root=ROOT,output_root=None):
    root=Path(root).resolve();parent=Path(output_root or root/FOLDERS[7]/'outputs');parent.mkdir(parents=True,exist_ok=True)
    out=Path(tempfile.mkdtemp(prefix='preprocess_',dir=parent));m={'status':'failed','started_at':now(),'stages':{},'errors':[],'training_approved':False}
    # 성공 결과만 latest에 등록. 실패한 실행 폴더는 증빙용이며 사용 금지.
    (parent/'latest.json').unlink(missing_ok=True)
    try:
        from common.course_checks import require_code, require_review, code_signature
        require_code(root=root)
        m["practice_code_sha256"] = code_signature(root)
        ctx=context(root);m['fingerprint']=ctx['fingerprint'];m['sources']=source_records(ctx);m['label_review_sha256']=label_hash(ctx);m['config']=ctx['cfg'];previous={}
        require_review(ctx)
        print('=== Multi-format Data Preprocessing Pipeline ===')
        for n in range(1,8):
            stage_out=out/'stages'/FOLDERS[n-1]
            print(f'[{n:02}] {FOLDERS[n-1]}',flush=True)
            # TODO 20261222-A-08-02 · 앞 교시 함수를 같은 조건으로 다시 실행하기 [필수]
            # [입력] 반복문의 n은 1~7교시 번호입니다. ctx에는 설정과 원천이 있고 stage_out은 현재
            #    출력 경로, previous는 완료된 번호별 경로입니다.
            # [할 일] 공통 execute_stage에 ctx, n, stage_out, previous를 이
            #    순서로 전달해 반환값을 result에 담으세요. 현재 경로 등록은 아래 코드가 처리합니다.
            # [확인] 새 통합 폴더의 stages에 7개 폴더가 있고 각 stage_manifest.json의
            #    status가 completed인지 보세요.
            raise NotImplementedError("20261222-A-08-02: TODO 완성 후 다시 실행")
            # END TODO 20261222-A-08-02
            previous[n]=stage_out
            m['stages'][str(n)]={'folder':stage_out.relative_to(out).as_posix(),'status':'completed','manifest_sha256':sha256(stage_out/'stage_manifest.json')}
        result=read_json(previous[7]/'quality_report.json')
        # TODO 20261222-A-08-03 · 품질 조건을 만족할 때만 내보내기 [필수]
        # [입력] result는 7교시의 quality_report.json을 읽은 사전입니다. 지금은 파일을
        #    내보내기 전입니다.
        # [할 일] status가 review_required이고 errors가 빈 목록인 경우에만 계속하세요.
        #    다른 상태이거나 오류가 있으면 내보내기 전에 ValueError로 중단하세요.
        # [확인] 허용되지 않은 상태와 오류가 있는 경우 모두 최종 복사가 시작되지 않아야 합니다. 정상
        #    결과에서도 training_approved는 거짓입니다.
        raise NotImplementedError("20261222-A-08-03: TODO 완성 후 다시 실행")
        # END TODO 20261222-A-08-03
        if code_signature(root) != m["practice_code_sha256"]:
            raise ValueError("실행 중 과제 코드 변경 · 8교시 재실행 필요")
        assert_raw(ctx)
        if label_hash(ctx)!=m['label_review_sha256']:raise ValueError('검수표 변경 감지')
        export_results(previous,out)
        fig,ax=plt.subplots(figsize=(9,3.7));ax.bar(['PDF pages','HTML docs','Excel records','Image files','Chunks'],[result[k] for k in ['pdf_pages','html_documents','excel_rows','images','chunks']]);ax.set(ylabel='Count (different units)',title='Day03 pipeline outputs');ax.bar_label(ax.containers[0]);save_plot(fig,out/'figures/pipeline_counts.png')
        shutil.copy2(previous[7]/'figures/chunk_lengths.png',out/'figures/chunk_lengths.png')
        # TODO 20261222-A-08-04 · 최종 산출물만 해시 목록에 기록하기 [필수]
        # [입력] out 아래에 내보낸 파일과 그림이 있으며 각 단계의 증빙은 이미 별도로 기록했습니다. m은
        #    최종 실행 기록입니다.
        # [할 일] file_hashes로 out 기준 상대 경로와 SHA-256을 구하세요. stages/로
        #    시작하는 항목은 제외하고 나머지 사전을 m의 outputs에 담으세요. 최종 기록 파일은
        #    아래에서 나중에 씁니다.
        # [확인] main.py 실행 후 verify_outputs.py까지 실행해
        #    verified_review_required가 표시되는지 확인하세요.
        raise NotImplementedError("20261222-A-08-04: TODO 완성 후 다시 실행")
        # END TODO 20261222-A-08-04
        m.update(status=result['status'],quality=result,export_policy='review candidates only; not approved for training or production')
        print('[08] validation & export');print(json.dumps(result,ensure_ascii=False,indent=2));print('OUTPUT:',out)
    except Exception as e:
        m['errors'].append(f'{type(e).__name__}: {e}');print('FAILED:',out,file=sys.stderr);raise
    finally:
        m['finished_at']=now();write_json(out/'preprocessing_manifest.json',m)
    write_json(parent/'latest.json',{'run':out.name});return out,result
