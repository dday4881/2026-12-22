"""6교시 · 검수표와 12/29의 훈련 사진을 대조합니다. 기본 ETL 폴더 바깥에 결과를 씁니다."""
import argparse, csv, hashlib, json, sys, io, os
from collections import Counter
from pathlib import Path
from urllib.parse import quote
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common.runtime import ROOT, CLASS_NAMES, context, sha256, load_stage
from common.course_checks import require_code, require_review

BASE = ROOT.parents[1] / "practice_data" / "vision"
INDEX_SHA = "0e87de00b25b300568f241e81e9e9542d0d7cc87d0b9e5fce4263871438e9131"
OUT = Path(__file__).resolve().parent / "outputs" / "vision_review"


def pick(ctx):
    # 자동 검사는 사진을 읽을 수 있는지와 출처 기록의 일치 여부만 확인합니다.
    # 동물 판정, 가림, 복수 대상, 애매한 라벨은 사람이 원본을 보고 검토합니다.
    require_code(6)
    require_review(ctx)
    files = {r["path"].name for r in ctx["sources"] if r["kind"] == "image"}
    record = load_stage(6).read_review(ROOT / "reports" / "label_review.xlsx", files)
    cat = record["chelsea.png"]
    if (cat["class_id"], cat["label"]) != (2, "Cat") or cat["review_status"] == "excluded":
        raise ValueError("공통 Chelsea의 분류 또는 제외 여부를 확인하세요.")
    level = ctx["cfg"]["level"]
    if level == "basic":
        source = next(s for s in ctx["sources"] if s["kind"] == "image" and s["provided"])
        return [(source["path"], "Cat", source["sha256"], "demo", "chelsea.png")]
    index = BASE / "sources.csv"
    if sha256(index) != INDEX_SHA:
        raise ValueError("훈련 원천 목록이 바뀌었습니다. 원본을 확인하세요.")
    with index.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    selected = []
    # 파일명으로 정렬해 컴퓨터마다 같은 표본을 관찰합니다. 클래스마다 같은 수를 뽑습니다.
    for name in CLASS_NAMES:
        group = sorted((r for r in rows if r["class"] == name), key=lambda r: r["ImageID"])
        if len(group) != 120:
            raise ValueError(f"{name} 목록 개수 확인")
        for r in group[:10 if level == "intermediate" else 120]:
            rel = f"data/train/{name}/{r['ImageID']}.jpg"
            if r["split"] != "train" or r["path"] != rel:
                raise ValueError("훈련 사진만 검수할 수 있습니다.")
            selected.append((BASE / rel, name, r["sha256"], "train", rel))
    return selected


def audit(rows, day07=None):
    seen = set()
    evidence = []
    for file, label, expected, split, rel in rows:
        data = file.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        if digest != expected or digest in seen:
            raise ValueError(f"해시 불일치 또는 파일 중복 · {rel}")
        seen.add(digest)
        with Image.open(io.BytesIO(data)) as im:
            im.load()
            size = im.size
            source_mode = im.mode
            # 흑백 사진도 원본은 유지합니다. 12/29 ImageFolder와 동일하게 메모리에서만 RGB로 변환합니다.
            mode = im.convert("RGB").mode
        if mode != "RGB" or min(size) < 1:
            raise ValueError(f"색상 또는 크기 확인 · {rel}")
        if day07 and split == "train":
            # 원래 분할은 유지합니다. 검증 또는 시험 폴더는 열지 않습니다.
            if sha256(day07 / rel) != digest:
                raise ValueError(f"12/29 훈련 원천과 불일치 · {rel}")
        evidence.append(dict(path=rel, split=split, class_id=CLASS_NAMES.index(label), label=label,
                             width=size[0], height=size[1], source_mode=source_mode, mode=mode, sha256=digest,
                             review_status="review_required", training_approved=False))
    return evidence


def main(day07):
    rows = pick(context())
    if day07 and rows[0][3] == "demo":
        raise ValueError("기본은 시연 사진입니다. 12/29 대조는 중급 또는 심화를 사용하세요.")
    reviewed = audit(rows, day07)
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "vision_manifest.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(reviewed[0]))
        w.writeheader()
        w.writerows(reviewed)
    summary = dict(count=len(rows), distribution=dict(Counter(r["label"] for r in reviewed)),
                   class_to_idx=dict(zip(CLASS_NAMES,range(10))), split=rows[0][3],
                   source_modes=dict(Counter(r["source_mode"] for r in reviewed)), matched_day07=bool(day07), exact_duplicates=0, training_approved=False)
    (OUT / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    # 상대 경로로만 연결하므로 사진을 복사하거나 원본에 덮어쓰지 않습니다.
    links = [[quote(Path(os.path.relpath(f, OUT)).as_posix()), label, CLASS_NAMES.index(label), rel] for f,label,_,_,rel in rows]
    page = (Path(__file__).parent / "review_template.html").read_text(encoding="utf8")
    (OUT / "review.html").write_text(page.replace("/*DATA*/[]", json.dumps(links)), encoding="utf8")
    print(OUT / "review.html")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--day07", type=Path, help="선택 · 12/29 Day07_data 폴더 경로")
    main(parser.parse_args().day07)
