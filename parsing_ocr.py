import json
import os
import subprocess
from pathlib import Path
from PIL import Image, ImageOps

SUPPORTED_EXTS = {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff", ".webp"}


def prepare_ocr_image(img_path: Path, temp_dir: Path) -> tuple[Path, dict]:
    """
    EXIF 회전 보정 후 표준 8비트 RGB PNG로 임시 저장합니다.
    """
    with Image.open(img_path) as raw_img:
        orig_w, orig_h = raw_img.size
        img_mode = raw_img.mode
        img_format = raw_img.format

        img = ImageOps.exif_transpose(raw_img).convert("RGB")
        if img.width < 1000 or img.height < 1000:
            img = img.resize((img.width * 2, img.height * 2), Image.Resampling.LANCZOS)

        temp_img_path = temp_dir / f"prep_{img_path.stem}.png"
        img.save(temp_img_path, format="PNG")

    meta = {
        "format": img_format,
        "mode": img_mode,
        "width": orig_w,
        "height": orig_h,
    }
    return temp_img_path, meta


def run_windows_ocr(target_img_path: Path) -> dict:
    """
    Windows 내장 OCR(Windows.Media.Ocr)을 호출하여 한글·영문 텍스트를 추출합니다.
    """
    ps_script = r"""
    $ErrorActionPreference = 'Stop'
    [Console]::OutputEncoding = [System.Text.Encoding]::UTF8

    $ImagePath = $env:OCR_IMG_PATH
    if ([string]::IsNullOrWhiteSpace($ImagePath)) {
        throw "환경변수 OCR_IMG_PATH가 비어 있습니다."
    }

    Add-Type -AssemblyName System.Runtime.WindowsRuntime
    $asTaskGeneric = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
        $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and
        $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1'
    })[0]

    function Await($WinRtTask, $ResultType) {
        $asTask = $asTaskGeneric.MakeGenericMethod($ResultType)
        $netTask = $asTask.Invoke($null, @($WinRtTask))
        try {
            $netTask.Wait(-1) | Out-Null
            return $netTask.Result
        } catch [System.AggregateException] {
            throw $_.Exception.InnerException
        }
    }

    [Windows.Storage.StorageFile, Windows.Storage, ContentType=WindowsRuntime] | Out-Null
    [Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType=WindowsRuntime] | Out-Null
    [Windows.Graphics.Imaging.BitmapDecoder, Windows.Foundation, ContentType=WindowsRuntime] | Out-Null
    [Windows.Graphics.Imaging.SoftwareBitmap, Windows.Foundation, ContentType=WindowsRuntime] | Out-Null
    [Windows.Graphics.Imaging.BitmapPixelFormat, Windows.Foundation, ContentType=WindowsRuntime] | Out-Null
    [Windows.Globalization.Language, Windows.Foundation, ContentType=WindowsRuntime] | Out-Null

    $availableLangs = @([Windows.Media.Ocr.OcrEngine]::AvailableRecognizerLanguages | ForEach-Object { $_.LanguageTag })

    $engines = @()
    $userEngine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages()
    if ($null -ne $userEngine) { $engines += $userEngine }

    foreach ($tag in @("ko-KR", "en-US")) {
        try {
            $langObj = New-Object Windows.Globalization.Language($tag)
            if ([Windows.Media.Ocr.OcrEngine]::IsLanguageSupported($langObj)) {
                $eng = [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage($langObj)
                if ($null -ne $eng) { $engines += $eng }
            }
        } catch {}
    }

    if ($engines.Count -eq 0) {
        throw "Windows OCR 언어팩이 설치되어 있지 않습니다. (AvailableRecognizerLanguages: 0개)"
    }

    $file = Await ([Windows.Storage.StorageFile]::GetFileFromPathAsync($ImagePath)) ([Windows.Storage.StorageFile])
    $stream = Await ($file.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
    $decoder = Await ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
    $rawBitmap = Await ($decoder.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
    $bitmap = [Windows.Graphics.Imaging.SoftwareBitmap]::Convert($rawBitmap, [Windows.Graphics.Imaging.BitmapPixelFormat]::Bgra8)

    $bestText = ""
    $usedLang = "none"
    foreach ($eng in $engines) {
        $res = Await ($eng.RecognizeAsync($bitmap)) ([Windows.Media.Ocr.OcrResult])
        $joined = ($res.Lines | ForEach-Object { $_.Text }) -join "`n"
        if ($joined.Length -ge $bestText.Length) {
            $bestText = $joined
            $usedLang = $eng.RecognizerLanguage.LanguageTag
        }
    }

    $stream.Dispose()
    $bitmap.Dispose()
    $rawBitmap.Dispose()

    $outObj = @{
        available_languages = $availableLangs
        used_language = $usedLang
        text = $bestText
    }
    $outObj | ConvertTo-Json -Compress
    """

    env = os.environ.copy()
    env["OCR_IMG_PATH"] = str(target_img_path.resolve())

    completed = subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps_script],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env
    )
    if completed.returncode != 0:
        raise RuntimeError(completed.stderr.strip() or "PowerShell OCR 실행 오류")

    stdout = completed.stdout.strip()
    if not stdout:
        raise RuntimeError("PowerShell OCR 출력이 비어 있습니다.")

    return json.loads(stdout)


def extract_image_ocr(img_path: Path, temp_dir: Path) -> dict:
    prep_path, meta = prepare_ocr_image(img_path, temp_dir)
    try:
        ocr_res = run_windows_ocr(prep_path)
    finally:
        if prep_path.exists():
            prep_path.unlink()

    raw_text = ocr_res.get("text", "")
    lines = [line.strip() for line in raw_text.splitlines() if line.strip()]

    return {
        "file_name": img_path.name,
        "format": meta["format"],
        "mode": meta["mode"],
        "width": meta["width"],
        "height": meta["height"],
        "ocr_engine": "Windows.Media.Ocr",
        "used_language": ocr_res.get("used_language", "unknown"),
        "available_languages": ocr_res.get("available_languages", []),
        "ocr_status": "extracted" if lines else "empty_text",
        "text": "\n".join(lines),
        "line_count": len(lines),
        "lines": lines
    }


def process_images():
    base_dir = Path(__file__).resolve().parent
    input_dir = base_dir / "data" / "input"
    output_dir = base_dir / "data" / "output"
    temp_dir = base_dir / "data" / "_temp_ocr"

    input_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)
    temp_dir.mkdir(parents=True, exist_ok=True)

    image_files = sorted(
        p for p in input_dir.iterdir()
        if p.is_file() and p.suffix.lower() in SUPPORTED_EXTS
    )

    if not image_files:
        print(f"[안내] 입력 폴더에 이미지 파일이 없습니다: {input_dir}")
        return

    all_results = []
    summary = []

    for img_path in image_files:
        try:
            result = extract_image_ocr(img_path, temp_dir)

            json_path = output_dir / f"{img_path.stem}_ocr.json"
            with open(json_path, "w", encoding="utf-8") as f:
                json.dump(result, f, ensure_ascii=False, indent=2)

            all_results.append(result)
            summary.append({
                "file": img_path.name,
                "status": result["ocr_status"],
                "used_language": result["used_language"],
                "available_languages": result["available_languages"],
                "line_count": result["line_count"],
                "output": str(json_path)
            })
            print(
                f"[저장 완료] {img_path.name} -> {json_path.name} "
                f"(언어: {result['used_language']}, 추출 {result['line_count']}줄, 상태: {result['ocr_status']})"
            )

        except Exception as e:
            print(f"[오류] {img_path.name} 처리 실패: {e}")
            summary.append({"file": img_path.name, "status": "error", "error": str(e)})

    if temp_dir.exists() and not any(temp_dir.iterdir()):
        temp_dir.rmdir()

    jsonl_path = output_dir / "ocr_records.jsonl"
    with open(jsonl_path, "w", encoding="utf-8") as f:
        for item in all_results:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")

    summary_path = output_dir / "_ocr_summary.json"
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    print(f"\n[전체 완료] 통합 레코드: {jsonl_path} / 요약: {summary_path}")


if __name__ == "__main__":
    process_images()
