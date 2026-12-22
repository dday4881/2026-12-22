"""공통 원천 15개의 목록, 파일 크기, 해시를 오프라인으로 검사합니다."""
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
META = ROOT / "metadata"


def main():
    # SHA-256은 파일의 일치 여부를 확인합니다. 이용 조건은 원천별 출처 문서에서 별도로 확인합니다.
    rows = json.loads((META / "source_manifest.json").read_text(encoding="utf-8-sig"))
    with (META / "dataset_catalog.csv").open(encoding="utf-8-sig", newline="") as f:
        catalog = list(csv.DictReader(f))
    checks = (META / "checksums.sha256").read_text(encoding="utf-8-sig").splitlines()
    if len(rows) != 15 or len({r["dataset_id"] for r in rows}) != 15 or len({r["local_path"] for r in rows}) != 15:
        raise SystemExit("원천 목록에 누락되거나 중복된 항목이 있습니다. 배포본의 metadata 폴더를 확인하세요.")
    if catalog != [{k: str(v) for k, v in r.items()} for r in rows]:
        raise SystemExit("dataset_catalog.csv와 source_manifest.json의 내용이나 순서가 다릅니다.")
    if checks != [r["sha256"] + "  " + r["local_path"] for r in rows]:
        raise SystemExit("checksums.sha256과 원천 목록이 다릅니다.")
    declared = {r["local_path"] for r in rows}
    actual = {p.relative_to(ROOT).as_posix() for sub in ROOT.glob("[0-9][0-9]_*")
              for p in sub.rglob("*") if p.is_file() and p.name not in ("desktop.ini", "Thumbs.db", ".DS_Store")}
    extras = actual - declared
    if extras:
        print("목록 밖 파일", sorted(extras)[:5])
        print("이전 자료와 섞였거나 추가로 받은 파일이 있는지 확인하세요. 기본 검사는 새로 푼 배포본에서 실행하세요.")
    notices = ["TEACHING.md", "Apache-2.0.txt", "Dry_Bean.md", "README.md", "biber_copyright.txt"]
    if any(not (ROOT / "licenses" / name).is_file() for name in notices):
        raise SystemExit("출처 또는 이용 조건 문서가 빠졌습니다. 전체 ZIP을 새 폴더에 풀어 주세요.")
    passed = 0
    for row in rows:
        path = ROOT / row["local_path"]
        # 파일을 텍스트로 읽으면 줄바꿈이 바뀔 수 있어 원본 바이트로 검사합니다.
        valid = (path.is_file() and path.stat().st_size == row["bytes"]
                 and hashlib.sha256(path.read_bytes()).hexdigest() == row["sha256"])
        print("OK" if valid else "FAIL", row["dataset_id"], row["local_path"])
        passed += int(valid)
    print(f"{passed}/{len(rows)} 공통 원천 확인 · 출처와 이용 조건은 licenses 폴더를 참고하세요.")
    return int(passed != len(rows) or bool(extras))


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, TypeError, csv.Error) as exc:
        raise SystemExit(f"원천 목록 또는 파일을 확인하세요. {exc}") from None
