import json
import shutil
from pathlib import Path
import fitz  # PyMuPDF
import pytesseract
from PIL import Image
import io


def classify_pdf(doc: fitz.Document, min_text_len: int = 10) -> str:
    """
    PDF의 각 페이지를 검사하여 'vector', 'image', 'hybrid' 중 하나로 판별합니다.
    - vector: 모든 콘텐츠 페이지에 추출 가능한 텍스트가 존재하는 경우
    - image: 추출 가능한 텍스트는 없고 이미지만 존재하는 경우 (스캔 PDF 등)
    - hybrid: 텍스트 페이지와 이미지(스캔) 페이지가 섞여 있거나, 한 페이지 내 텍스트와 대면적 이미지가 혼재된 경우
    """
    has_text_page = False
    has_image_only_page = False

    for page in doc:
        text = page.get_text("text").strip()
        images = page.get_images(full=True)

        has_text = len(text) >= min_text_len
        has_image = len(images) > 0

        if has_text and not has_image:
            has_text_page = True
        elif not has_text and has_image:
            has_image_only_page = True
        elif has_text and has_image:
            # 페이지 내에 텍스트와 이미지가 모두 있는 경우 복합(hybrid)으로 간주
            return "hybrid"

    if has_text_page and has_image_only_page:
        return "hybrid"
    elif has_text_page:
        return "vector"
    elif has_image_only_page:
        return "image"
    else:
        # 빈 PDF이거나 판별 불가한 경우 안전하게 hybrid(격리) 처리
        return "hybrid"


def extract_vector_pdf(doc: fitz.Document, pdf_path: Path) -> dict:
    """벡터 PDF에서 페이지별 텍스트를 추출하여 딕셔너리로 반환합니다."""
    pages_data = []
    for page_idx, page in enumerate(doc, start=1):
        pages_data.append({
            "page": page_idx,
            "content": page.get_text("text").strip()
        })

    return {
        "file_name": pdf_path.name,
        "pdf_type": "vector",
        "total_pages": len(doc),
        "pages": pages_data
    }


def extract_image_pdf_with_ocr(doc: fitz.Document, pdf_path: Path, lang: str = "kor+eng", dpi: int = 300) -> dict:
    """이미지 PDF의 각 페이지를 렌더링한 후 Tesseract OCR로 텍스트를 추출합니다."""
    pages_data = []
    for page_idx, page in enumerate(doc, start=1):
        pix = page.get_pixmap(dpi=dpi)
        img = Image.open(io.BytesIO(pix.tobytes("png")))
        ocr_text = pytesseract.image_to_string(img, lang=lang).strip()
        pages_data.append({
            "page": page_idx,
            "content": ocr_text
        })

    return {
        "file_name": pdf_path.name,
        "pdf_type": "image",
        "ocr_lang": lang,
        "total_pages": len(doc),
        "pages": pages_data
    }


def process_pdfs():
    base_dir = Path(__file__).resolve().parent
    input_dir = base_dir / "data" / "input"
    output_dir = base_dir / "data" / "output"
    quarantine_dir = base_dir / "data" / "quarantine_hybrid"

    input_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)
    quarantine_dir.mkdir(parents=True, exist_ok=True)

    pdf_files = sorted(input_dir.glob("*.pdf"))
    if not pdf_files:
        print(f"[안내] 입력 폴더에 PDF 파일이 없습니다: {input_dir}")
        return

    summary = []

    for pdf_path in pdf_files:
        try:
            with fitz.open(pdf_path) as doc:
                pdf_type = classify_pdf(doc)

                if pdf_type == "hybrid":
                    dest_path = quarantine_dir / pdf_path.name
                    shutil.copy2(pdf_path, dest_path)
                    msg = f"[격리] {pdf_path.name} -> 하이브리드 PDF로 판별되어 격리됨 ({dest_path})"
                    print(msg)
                    summary.append({"file": pdf_path.name, "type": "hybrid", "status": "quarantined"})
                    continue

                elif pdf_type == "vector":
                    result_data = extract_vector_pdf(doc, pdf_path)

                elif pdf_type == "image":
                    result_data = extract_image_pdf_with_ocr(doc, pdf_path)

                json_path = output_dir / f"{pdf_path.stem}.json"
                with open(json_path, "w", encoding="utf-8") as f:
                    json.dump(result_data, f, ensure_ascii=False, indent=2)

                msg = f"[완료] {pdf_path.name} ({pdf_type}) -> {json_path}"
                print(msg)
                summary.append({"file": pdf_path.name, "type": pdf_type, "status": "processed", "output": str(json_path)})

        except Exception as e:
            print(f"[오류] {pdf_path.name} 처리 실패: {e}")
            summary.append({"file": pdf_path.name, "type": "error", "status": str(e)})

    report_path = output_dir / "_parsing_summary.json"
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    print(f"\n[요약 저장 완료] {report_path}")


if __name__ == "__main__":
    process_pdfs()
