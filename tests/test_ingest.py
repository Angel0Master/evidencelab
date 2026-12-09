"""Synthetic ingestion tests: never read or alter collection files."""
import builtins
import hashlib
import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from evidencelab import ingest


class IngestTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "paper-01"
        self.root.mkdir()
        (self.root / "README.md").write_text("# A documented paper title\n\nContext.\n", encoding="utf-8")

    def asset(self, result, name):
        return next(item for item in result["assets"] if item["file"] == name)

    def test_contract_title_hash_and_stable_citations(self):
        path = self.root / "data.csv"
        path.write_text('label,value\n"a,b",42\n', encoding="utf-8")
        before = {item.name: item.read_bytes() for item in self.root.iterdir()}
        result = ingest.ingest_paper(self.root)
        self.assertEqual(set(result), {"paper_id", "title", "sources", "assets", "limitations"})
        self.assertEqual(result["title"], "A documented paper title")
        self.assertEqual(result["paper_id"], "paper-01")
        self.assertEqual(self.asset(result, "data.csv")["sha256"], hashlib.sha256(before["data.csv"]).hexdigest())
        sources = [s for s in result["sources"] if s["kind"] == "csv"]
        self.assertEqual(len(sources), 2)
        self.assertEqual(sources[1]["location"], "line:2; cells:A2:B2")
        self.assertIn("B2=42", sources[1]["text"])
        self.assertEqual(set(sources[0]), {"id", "paper_id", "file", "location", "text", "kind"})
        self.assertEqual(self.asset(result, "data.csv")["details"]["coverage"], "full")
        self.assertEqual(result, ingest.ingest_paper(self.root))
        relocated = Path(self.temp.name) / "elsewhere" / self.root.name
        shutil.copytree(self.root, relocated)
        self.assertEqual(result, ingest.ingest_paper(relocated))
        self.assertEqual(before, {item.name: item.read_bytes() for item in self.root.iterdir()})
        json.dumps(result)

    def test_csv_multiline_rows_are_located_and_small_tables_complete(self):
        (self.root / "data.csv").write_text('name,value\n"two\nlines",9\nlast,8\n', encoding="utf-8")
        result = ingest.ingest_paper(self.root)
        sources = [s for s in result["sources"] if s["kind"] == "csv"]
        self.assertEqual(len(sources), 3)
        self.assertEqual(sources[1]["location"], "line:2-3; cells:A2:B2")
        self.assertEqual(sources[2]["location"], "line:4; cells:A3:B3")

    def test_csv_safe_row_limit_is_explicit(self):
        (self.root / "data.csv").write_text("a,b\n1,2\n3,4\n", encoding="utf-8")
        with patch.object(ingest, "MAX_CSV_ROWS", 2):
            result = ingest.ingest_paper(self.root)
        asset = self.asset(result, "data.csv")
        self.assertEqual(asset["status"], "partial")
        self.assertEqual(asset["details"]["records_read"], 2)
        self.assertIn("quedan filas", " ".join(result["limitations"]))

    def test_text_line_numbers_and_never_execute_code(self):
        (self.root / "analysis.R").write_text("# Analysis\n\nsystem('NEVER EXECUTE')\n", encoding="utf-8")
        result = ingest.ingest_paper(self.root)
        sources = [s for s in result["sources"] if s["file"] == "analysis.R"]
        self.assertEqual([s["location"] for s in sources], ["line:1", "line:3"])
        self.assertIn("NEVER EXECUTE", sources[1]["text"])

    def test_xlsx_sample_limits_formula_warning_and_unchanged_input(self):
        try:
            from openpyxl import Workbook
        except ImportError:
            self.skipTest("openpyxl no disponible")
        book = Workbook()
        sheet = book.active
        sheet.title = "Trial's data"
        sheet.append(["id", "computed"])
        sheet.append([1, "=A2+1"])
        for number in range(3, 101):
            sheet.append([number, "AFTER_SAMPLE" if number > 40 else number])
        sheet.cell(1, 101, "OUTSIDE_COLUMNS")
        book.create_sheet("Empty")
        path = self.root / "data.xlsx"
        book.save(path)
        book.close()
        before = path.read_bytes()
        result = ingest.ingest_paper(self.root)
        sources = [s for s in result["sources"] if s["kind"] == "xlsx"]
        self.assertLessEqual(len(sources), 40)
        self.assertIn("'Trial''s data'!A2:CV2", [s["location"] for s in sources])
        self.assertIn("B2==A2+1", " ".join(s["text"] for s in sources))
        self.assertNotIn("AFTER_SAMPLE", str(sources))
        self.assertNotIn("OUTSIDE_COLUMNS", str(sources))
        asset = self.asset(result, "data.xlsx")
        self.assertEqual(asset["status"], "partial")
        self.assertEqual(asset["details"]["sheets"][0]["sample_rows"], 40)
        self.assertEqual(asset["details"]["sheets"][0]["formulas_in_sample"], 1)
        self.assertIn("NO es una revisión completa", str(result["limitations"]))
        self.assertIn("Cachés", str(result["limitations"]))
        self.assertEqual(path.read_bytes(), before)

    def test_pdf_pages_truncation_and_blank_page(self):
        class Page:
            def __init__(self, text):
                self.text = text
            def extract_text(self):
                return self.text
        class Reader:
            is_encrypted = False
            pages = [Page("A" * 14_010), Page("")]
            def __init__(self, path):
                pass
        import types
        (self.root / "paper.pdf").write_bytes(b"%PDF- synthetic mock")
        with patch.dict("sys.modules", {"pypdf": types.SimpleNamespace(PdfReader=Reader)}):
            result = ingest.ingest_paper(self.root)
        sources = [s for s in result["sources"] if s["kind"] == "pdf"]
        self.assertEqual(len(sources), 1)
        self.assertEqual(sources[0]["location"], "page:1")
        self.assertEqual(len(sources[0]["text"]), 14_000)
        self.assertIn("truncado", str(result["limitations"]))
        self.assertIn("no se realiza OCR", str(result["limitations"]))

    def test_actual_blank_pdf_when_pypdf_available(self):
        try:
            from pypdf import PdfWriter
        except ImportError:
            self.skipTest("pypdf opcional no disponible")
        writer = PdfWriter()
        writer.add_blank_page(width=100, height=100)
        with (self.root / "blank.pdf").open("wb") as stream:
            writer.write(stream)
        result = ingest.ingest_paper(self.root)
        self.assertEqual(self.asset(result, "blank.pdf")["details"]["pages"], 1)
        self.assertIn("sin texto extraíble", str(result["limitations"]))

    def test_missing_pdf_dependency_does_not_abort_paper(self):
        (self.root / "paper.pdf").write_bytes(b"%PDF- mock")
        original = builtins.__import__
        def missing(name, *args, **kwargs):
            if name == "pypdf":
                raise ModuleNotFoundError("optional", name="pypdf")
            return original(name, *args, **kwargs)
        with patch("builtins.__import__", side_effect=missing):
            result = ingest.ingest_paper(self.root)
        self.assertEqual(self.asset(result, "paper.pdf")["status"], "error")
        self.assertEqual(self.asset(result, "paper.pdf")["details"]["error"], "missing_dependency")
        self.assertEqual(result["title"], "A documented paper title")

    def test_corrupt_files_and_unsupported_assets_are_isolated(self):
        (self.root / "broken.xlsx").write_bytes(b"not a ZIP")
        (self.root / "dataset.rda").write_bytes(b"synthetic binary")
        result = ingest.ingest_paper(self.root)
        self.assertEqual(self.asset(result, "broken.xlsx")["status"], "error")
        self.assertEqual(self.asset(result, "dataset.rda")["status"], "unsupported")
        self.assertTrue(self.asset(result, "dataset.rda")["sha256"])
        self.assertEqual(result["title"], "A documented paper title")

    def test_sensitive_files_are_never_opened_even_for_hash(self):
        for name in (".env", ".env.local", "credentials.json", "private.key", "records.sqlite"):
            (self.root / name).write_text("SYNTHETIC SECRET", encoding="utf-8")
        original = Path.open
        def guarded(path, *args, **kwargs):
            if ingest._sensitive(path.relative_to(self.root)):
                self.fail("Sensitive file was opened")
            return original(path, *args, **kwargs)
        with patch.object(Path, "open", guarded):
            result = ingest.ingest_paper(self.root)
        self.assertNotIn("SYNTHETIC SECRET", str(result))
        for asset in result["assets"]:
            if asset["file"] != "README.md":
                self.assertEqual(asset["status"], "skipped")
                self.assertIsNone(asset["sha256"])

    def test_symlink_outside_root_is_never_read(self):
        external = Path(self.temp.name) / "outside.txt"
        external.write_text("SYNTHETIC OUTSIDE", encoding="utf-8")
        try:
            os.symlink(external, self.root / "link.txt")
        except (OSError, NotImplementedError):
            self.skipTest("OS no permite crear symlinks")
        result = ingest.ingest_paper(self.root)
        self.assertEqual(self.asset(result, "link.txt")["status"], "skipped")
        self.assertNotIn("SYNTHETIC OUTSIDE", str(result))

    def test_oversized_file_skipped_and_ids_change_with_content(self):
        (self.root / "large.txt").write_text("x" * 100, encoding="utf-8")
        with patch.object(ingest, "MAX_FILE_BYTES", 90):
            result = ingest.ingest_paper(self.root)
        self.assertEqual(self.asset(result, "large.txt")["status"], "skipped")
        first = ingest._source("p", "a.md", "line:1", "one", "text")
        changed = ingest._source("p", "a.md", "line:1", "two", "text")
        self.assertNotEqual(first["id"], changed["id"])


if __name__ == "__main__":
    unittest.main()
