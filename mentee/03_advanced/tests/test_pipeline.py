"""TODO 완료 후 실행하는 계약 테스트. 가상/오류 파일은 테스트 전용."""
import unittest,tempfile,copy,os,sys
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common.runtime import *
from common.course_checks import require_code, require_review
import cv2,numpy as np,pymupdf
from openpyxl import load_workbook
class ContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        require_code()
        cls.ctx=context();cls.paths={s['kind']:s['path'] for s in cls.ctx['sources']};cls.pdf=load_stage(2);cls.formats=load_stage(3);cls.ocr=load_stage(4);cls.image=load_stage(5);cls.labels=load_stage(6);cls.chunk=load_stage(7)
        cls.docs=cls.pdf.pdf_pages(cls.paths['pdf'])+[cls.formats.parse_html(cls.paths['html'])];cls.chunks=[c for r in cls.docs for c in cls.chunk.chunk_text(r)]
    def test_01_source_count(self):self.assertEqual(len(self.ctx['sources']),8)
    def test_02_pdf_pages(self):self.assertEqual(len(self.docs),59);self.assertEqual(self.docs[0]['page_number'],1)
    def test_03_table(self):self.assertEqual(len(self.pdf.version_table(self.paths['pdf']))-1,41)
    def test_04_page_range(self):
        with self.assertRaises(ValueError):self.pdf.pdf_blocks(self.paths['pdf'],0)
    def test_05_wrong_table_source(self):
        with self.assertRaises(ValueError):self.pdf.version_table(self.paths['html'])
    def test_06_bad_pdf(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'bad.pdf';p.write_bytes(b'not a pdf')
            with self.assertRaises(Exception):self.pdf.pdf_pages(p)
    def test_07_encrypted_pdf(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'locked.pdf'
            with pymupdf.open() as d:d.new_page().insert_text((50,50),'test fixture');d.save(p,encryption=pymupdf.PDF_ENCRYPT_AES_256,owner_pw='owner123',user_pw='user123')
            with self.assertRaises(ValueError):self.pdf.pdf_pages(p)
    def test_08_html(self):self.assertIn('Welcome to nginx!',self.docs[-1]['text']);self.assertNotIn('color-scheme',self.docs[-1]['text'])
    def test_09_excel(self):self.assertEqual(len(self.formats.excel_records(sources_of(self.ctx,'excel')[0])),150)
    def test_10_invalid_header(self):
        with self.assertRaises(ValueError):self.formats.excel_records(dict(sources_of(self.ctx,'excel')[0],headers=['bad']))
    def test_11_missing_sheet(self):
        with self.assertRaises(ValueError):self.formats.excel_records(dict(sources_of(self.ctx,'excel')[0],sheet='missing'))
    def test_12_image_shape(self):
        a=self.image.read_rgb(self.paths['image']);self.assertEqual(a.shape,(300,451,3))
        for mode in ('pad','resize','crop'):self.assertEqual(self.image.image_transform(a,224,mode).shape,(224,224,3))
    def test_13_png_round_trip_korean(self):
        with tempfile.TemporaryDirectory(prefix='한글 공백 ') as t:
            p=Path(t)/'고양이.png';a=self.image.image_transform(self.image.read_rgb(self.paths['image']));self.image.save_rgb(p,a);self.assertTrue(np.array_equal(a,self.image.read_rgb(p)))
    def test_14_bad_image(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'broken.png';p.write_bytes(b'bad data')
            with self.assertRaises(ValueError):self.image.read_rgb(p)
    def test_15_ocr_threshold(self):
        ref,rgb,gray,v,b=self.ocr.prepare(self.paths['pdf']);self.assertTrue(ref);self.assertEqual(set(np.unique(b)),{0,255});self.assertEqual(gray.shape,b.shape)
    def test_16_ocr_missing_engine(self):
        with patch.dict(os.environ,{'TESSERACT_CMD':str(Path(tempfile.gettempdir())/'missing_tesseract_binary_123')}):self.assertFalse(self.ocr.check_tesseract()['available'])
        try:
            import pytesseract
            pytesseract.pytesseract.tesseract_cmd=os.environ.get('TESSERACT_CMD','tesseract')
        except ImportError:pass
    def test_17_ocr_recognize_mock(self):
        from types import SimpleNamespace
        fake=SimpleNamespace(image_to_string=lambda *args,**kwargs:'same text\n')
        with patch.dict(sys.modules,{'pytesseract':fake}):r=self.ocr.recognize('same text',np.zeros((2,2),np.uint8),'gray')
        self.assertEqual(r['cer'],0);self.assertEqual(r['wer'],0)
    def test_18_chunk_count(self):self.assertEqual(len(self.chunks),427);self.assertEqual(self.chunk.validate_chunks(self.docs,self.chunks),[])
    def test_19_invalid_overlap(self):
        for a,b in [(0,0),(5,5),(4,-1)]:
            with self.assertRaises(ValueError):self.chunk.chunk_text(self.docs[0],a,b)
    def test_20_trace_corruption(self):
        c=copy.deepcopy(self.chunks);c[0]['text']='tampered';self.assertTrue(self.chunk.validate_chunks(self.docs,c))
    def test_21_duplicate_id(self):self.assertTrue(self.chunk.validate_chunks(self.docs,self.chunks+[self.chunks[0]]))
    def test_22_coverage(self):self.assertTrue(self.chunk.validate_chunks(self.docs,self.chunks[1:]))
    def test_23_metadata(self):
        c=copy.deepcopy(self.chunks);c[0]['parser']='bad';self.assertTrue(self.chunk.validate_chunks(self.docs,c))
    def _label_fixture(self,pair,state):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'review.xlsx';w=load_workbook(ROOT/'reports/label_review.xlsx');s=w.active;s['B8']=pair;s['D8']=state;w.save(p);w.close();return self.labels.read_review(p,{'chelsea.png'})
    def test_24_label_invalid(self):
        with self.assertRaises(ValueError):self._label_fixture('2 / Dog','review_required')
    # 행 파싱 함수는 미검수 입력을 구분한다. 공통 실습 실행은 별도로 B8~D8을 필수 검사한다.
    def test_25_label_pending(self):self.assertEqual(self._label_fixture('[작성]','[작성]')['chelsea.png']['review_status'],'not_reviewed')
    def test_26_label_excluded(self):self.assertEqual(self._label_fixture(None,'excluded')['chelsea.png']['review_status'],'excluded')
    def test_27_raw_unchanged(self):assert_raw(self.ctx)
    def test_28_duplicate_document(self):self.assertTrue(self.chunk.validate_chunks(self.docs+[self.docs[0]],self.chunks))

    def test_29_no_missing_exercises(self):
        require_code()

    def test_30_source_inventory(self):
        module = load_stage(1)
        for item in self.ctx["sources"]:
            row = module.inspect_one(item)
            self.assertEqual(row["bytes"], len(item["path"].read_bytes()))
            self.assertEqual(row["sha256"], item["sha256"])
            if item["kind"] == "excel":
                self.assertEqual(row["detail"]["sheets"], [{"name":"Iris", "rows":151, "columns":5}])
        with self.assertRaises(ValueError):
            module.inspect_one(dict(self.ctx["sources"][0], sha256="bad"))

    def test_31_blocks_on_page_five(self):
        blocks = self.pdf.pdf_blocks(self.paths["pdf"], 5)
        self.assertTrue(blocks)
        for block in blocks:
            self.assertEqual(len(block["bbox"]), 4)
            self.assertTrue(all(round(x, 2) == x for x in block["bbox"]))
            self.assertIsInstance(block["block_index"], int)
            self.assertIsInstance(block["text"], str)

    def test_32_sheet_profile(self):
        profile = self.formats.inspect_excel(self.paths["excel"])
        self.assertEqual(profile[0], dict(sheet="Iris", rows=151, columns=5, merged=[]))
        layout = self.formats.inspect_excel(ROOT / "data/examples/report_layout.xlsx")
        self.assertTrue(any(s["merged"] for s in layout))

    def test_33_missing_title(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "sample.html"
            p.write_text("<body><p> left </p><p> right </p></body>", encoding="utf8")
            doc = self.formats.parse_html(p)
            self.assertEqual(doc["title"], "")
            self.assertEqual(doc["text"], "left\nright")

    def test_34_ocr_options_and_rates(self):
        from types import SimpleNamespace
        from unittest.mock import Mock
        fn = Mock(return_value=" a    c\n")
        with patch.dict(sys.modules, {"pytesseract": SimpleNamespace(image_to_string=fn)}):
            a = np.zeros((10, 10), np.uint8)
            row = self.ocr.recognize("a b", a, "gray")
            self.assertEqual(row["text"], "a c")
            self.assertAlmostEqual(row["cer"], 1 / 3)
            self.assertAlmostEqual(row["wer"], 0.5)
            self.assertEqual(fn.call_args.kwargs["lang"], "eng")
            self.assertIn("--psm 6", fn.call_args.kwargs["config"])
            self.assertEqual(fn.call_args.kwargs["timeout"], 30)
            empty = self.ocr.recognize("", a, "gray")
            self.assertIsNone(empty["cer"])
            self.assertIsNone(empty["wer"])

    def test_35_ocr_status(self):
        from common.course_checks import check_ocr
        check_ocr({"status": "not_run"})
        for status in ("failed", "empty_result"):
            with self.assertRaises(ValueError):
                check_ocr({"status": status})

    def test_36_one_bad_pixel(self):
        from unittest.mock import patch
        original = self.image.read_rgb
        def alter(path):
            rgb = original(path)
            if Path(path).parent.name == "images":
                rgb[0, 0, 0] ^= 1
            return rgb
        with tempfile.TemporaryDirectory() as t, patch.object(self.image, "read_rgb", alter):
            with self.assertRaises(ValueError):
                self.image.run(self.ctx, Path(t), {})

    def test_37_review_contract(self):
        from common.course_checks import require_review
        with tempfile.TemporaryDirectory() as t:
            folder = Path(t) / "reports"
            folder.mkdir()
            target = folder / "label_review.xlsx"
            wb = load_workbook(ROOT / "reports/label_review.xlsx")
            try:
                sheet = wb.active
                for key in ("B8", "C8", "D8"):
                    sheet["B8"], sheet["C8"], sheet["D8"] = "2 / Cat", "test", "review_required"
                    sheet[key] = "  "
                    wb.save(target)
                    with self.assertRaisesRegex(ValueError, key):
                        require_review(dict(self.ctx, root=Path(t)))
            finally:
                wb.close()

    def test_38_label_pairs(self):
        self.assertEqual(self._label_fixture(" 2 / Cat ", "review_required")["chelsea.png"]["label"], "Cat")
        for bad in ("2 / Dog", "99 / Cat", "0", "2 / Cat / Dog"):
            with self.assertRaises(ValueError):
                self._label_fixture(bad, "review_required")

    def test_39_labels_and_hashes(self):
        with tempfile.TemporaryDirectory() as t:
            parent = Path(t)
            path = parent / "copy.png"
            path.write_bytes(self.paths["image"].read_bytes())
            entry = dict(path=path.name, source_file="chelsea.png", output_sha256=sha256(path),
                         source_sha256=sha256(path))
            copied = dict(entry, source_file="copy.png")
            write_json(parent / "image_manifest.json", [entry, copied])
            with patch.object(self.labels, "read_review", return_value={
                "copy.png": dict(class_id=2, label="Cat", review_status="reviewed", reason="test")
            }):
                self.labels.run(self.ctx, parent, {5: parent})
            rows = read_json(parent / "label_manifest.json")
            self.assertEqual(rows[1]["review_status"], "review_required")
            path.write_bytes(b"changed")
            with self.assertRaises(ValueError):
                self.labels.run(self.ctx, parent, {5: parent})

    def test_40_boundaries(self):
        record = dict(self.docs[0], text="  a   b  ")
        pieces = self.chunk.chunk_text(record, 4, 1)
        self.assertEqual([(v["start_char"], v["end_char"]) for v in pieces], [(0,4), (3,7), (6,9)])
        self.assertEqual(pieces[0]["text"], "  a ")
        self.assertEqual(self.chunk.chunk_text(dict(record, text="\t \n")), [])
        self.assertTrue(self.chunk.validate_chunks([record], [dict(pieces[0], end_char=12)], 4, 1))
        self.assertTrue(self.chunk.validate_chunks([record], [dict(pieces[0], text="    ")], 4, 1))

    def test_41_integration_and_tamper(self):
        # 기본 데이터의 모든 교시를 별도 임시 폴더에서 다시 실행한다.
        # 교실에서 작성한 outputs와 latest.json은 건드리지 않는다.
        verifier = importlib.import_module(FOLDERS[7] + ".verify_outputs")
        with tempfile.TemporaryDirectory() as t:
            out, summary = load_stage(8).run_pipeline(output_root=t)
            self.assertEqual(summary["status"], "review_required")
            self.assertFalse(summary["training_approved"])
            self.assertEqual(verifier.verify(out)["chunks"], 427)
            self.assertEqual(len(read_jsonl(out / "documents.jsonl")), 59)
            self.assertEqual(len(read_jsonl(out / "excel_records.jsonl")), 150)
            self.assertTrue((out / "images/chelsea.png").is_file())
            self.assertEqual(len(read_json(out / "preprocessing_manifest.json")["stages"]), 7)
            (out / "chunks.jsonl").write_bytes(b"altered")
            with self.assertRaises(ValueError):
                verifier.verify(out)

    def test_42_reject_bad_quality(self):
        pipeline = load_stage(8)
        for status, errors in (("unknown", []), ("review_required", ["broken"])):
            with self.subTest(status=status), tempfile.TemporaryDirectory() as t:
                def mocked(ctx, n, folder, prev):
                    write_json(folder / "stage_manifest.json", {})
                with patch.object(pipeline, "execute_stage", mocked), \
                     patch.object(pipeline, "read_json", return_value={"status":status, "errors":errors}), \
                     patch.object(pipeline, "export_results") as export:
                    with patch("builtins.print"), self.assertRaises(ValueError):
                        pipeline.run_pipeline(output_root=t)
                    export.assert_not_called()
                    self.assertFalse((Path(t) / "latest.json").exists())


    def test_43_template_validation(self):
        from check_submission import check_excel
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "review.xlsx"
            book = load_workbook(ROOT / "reports/label_review.xlsx")
            try:
                book.active["B3"] = "[작성]"
                book.active["C8"] = " "
                book.save(path)
            finally:
                book.close()
            issues = check_excel(path, "BCD", 8)
            self.assertIn("B3", issues)
            self.assertIn("C8", issues)

    def test_44_repeated_filename(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "labels.xlsx"
            book = load_workbook(ROOT / "reports/label_review.xlsx")
            try:
                for col in "ABCD":
                    book.active[col + "9"] = book.active[col + "8"].value
                book.save(path)
            finally:
                book.close()
            with self.assertRaises(ValueError):
                self.labels.read_review(path, {"chelsea.png"})


if __name__ == "__main__":
    try:
        require_code()
        require_review(context())
    except (OSError, ValueError, NotImplementedError) as exc:
        sys.exit(str(exc))
    unittest.main(verbosity=2)
