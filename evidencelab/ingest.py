"""Read-only, bounded evidence ingestion. Never execute submitted code or formulas."""
from __future__ import annotations

import csv
import hashlib
import io
import json
import os
import re
from pathlib import Path
from typing import Any

PDF_PAGE_CHARS = 14_000
MAX_PDF_PAGES = 500
XLSX_SAMPLE_ROWS = 40
XLSX_SAMPLE_COLUMNS = 100
MAX_XLSX_SHEETS = 64
MAX_CSV_ROWS = 2_000
MAX_CSV_COLUMNS = 200
MAX_TEXT_LINES = 5_000
MAX_TEXT_BYTES = 2 * 1024 * 1024
MAX_CSV_BYTES = 4 * 1024 * 1024
MAX_FILE_BYTES = 128 * 1024 * 1024
MAX_FILES = 512
TEXT_EXTENSIONS = {".md", ".txt", ".r", ".rd", ".rmd", ".py", ".json", ".yaml", ".yml", ".tex", ".bib", ".rst", ".tsv"}
SKIP_DIRS = {".git", "node_modules", "venv", ".venv", "__pycache__", "dist", "builds", "output", "logs"}
SECRET_EXTENSIONS = {".pem", ".key", ".p12", ".pfx", ".keystore", ".sqlite", ".sqlite3", ".db"}


def _sensitive(path: Path) -> bool:
    for part in path.parts:
        name = part.lower()
        if (name.startswith(".env") or name in {".ssh", ".aws", ".azure", ".gnupg"}
                or re.search(r"(?:^|[_.-])(secrets?|credentials?|passwords?|tokens?|api[_-]?keys?)(?:[_.-]|$)", name)):
            return True
    return path.suffix.lower() in SECRET_EXTENSIONS


def _linked(path: Path) -> bool:
    return path.is_symlink() or (hasattr(path, "is_junction") and path.is_junction())


def _column(index: int) -> str:
    result = ""
    while index:
        index, rem = divmod(index - 1, 26)
        result = chr(65 + rem) + result
    return result


def _source(paper_id: str, file: str, location: str, text: str, kind: str) -> dict:
    payload = json.dumps([paper_id, file, location, text], ensure_ascii=False, separators=(",", ":"))
    return {"id": "src_" + hashlib.sha256(payload.encode("utf-8")).hexdigest(),
            "paper_id": paper_id, "file": file, "location": location, "text": text, "kind": kind}


def _decode(raw: bytes, notes: list[str]) -> str:
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        notes.append("Texto no UTF-8: caracteres inválidos sustituidos; revisar el original.")
        return raw.decode("utf-8-sig", errors="replace")


def _text(path: Path, emit, notes: list[str]) -> dict:
    with path.open("rb") as stream:
        raw = stream.read(MAX_TEXT_BYTES + 1)
    truncated = len(raw) > MAX_TEXT_BYTES
    if truncated:
        notes.append(f"Texto truncado a {MAX_TEXT_BYTES} bytes; cobertura parcial.")
    lines = _decode(raw[:MAX_TEXT_BYTES], notes).splitlines()
    if len(lines) > MAX_TEXT_LINES:
        truncated = True
        notes.append(f"Texto limitado a las primeras {MAX_TEXT_LINES} líneas.")
    long_lines = 0
    for number, line in enumerate(lines[:MAX_TEXT_LINES], 1):
        if len(line) > PDF_PAGE_CHARS:
            long_lines += 1
        if line.strip():
            emit(f"line:{number}", line[:PDF_PAGE_CHARS], "text")
    if long_lines:
        notes.append(f"{long_lines} líneas truncadas a {PDF_PAGE_CHARS} caracteres.")
    return {"lines_read": min(len(lines), MAX_TEXT_LINES), "coverage": "partial" if truncated or long_lines else "full"}


def _csv(path: Path, emit, notes: list[str]) -> dict:
    with path.open("rb") as stream:
        raw = stream.read(MAX_CSV_BYTES + 1)
    byte_limited = len(raw) > MAX_CSV_BYTES
    text = _decode(raw[:MAX_CSV_BYTES], notes)
    if byte_limited:
        # Drop the incomplete physical line, never label it a complete record.
        text = text.rsplit("\n", 1)[0] if "\n" in text else ""
        notes.append(f"CSV limitado a {MAX_CSV_BYTES} bytes; último registro puede estar incompleto.")
    try:
        dialect = csv.Sniffer().sniff(text[:8192], delimiters=",;\t|")
    except csv.Error:
        dialect = csv.excel_tab if path.suffix.lower() == ".tsv" else csv.excel
    reader = csv.reader(io.StringIO(text, newline=""), dialect=dialect, strict=True)
    rows = 0
    partial = byte_limited
    for record, values in enumerate(reader, 1):
        if record > MAX_CSV_ROWS:
            partial = True
            notes.append(f"CSV limitado a {MAX_CSV_ROWS} registros (incluye encabezado); quedan filas sin leer.")
            break
        start = rows_line + 1 if record > 1 else 1
        rows_line = reader.line_num
        rows += 1
        if len(values) > MAX_CSV_COLUMNS:
            partial = True
            notes.append(f"Registro {record}: columnas truncadas a {MAX_CSV_COLUMNS}.")
        cells = [f"{_column(col)}{record}={value}" for col, value in enumerate(values[:MAX_CSV_COLUMNS], 1)]
        content = " | ".join(cells)
        if len(content) > PDF_PAGE_CHARS:
            partial = True
            notes.append(f"Registro {record}: texto truncado a {PDF_PAGE_CHARS} caracteres.")
        line = str(start) if start == rows_line else f"{start}-{rows_line}"
        if content:
            emit(f"line:{line}; cells:A{record}:{_column(max(1, min(len(values), MAX_CSV_COLUMNS)))}{record}", content[:PDF_PAGE_CHARS], "csv")
    return {"records_read": rows, "coverage": "partial" if partial else "full", "includes_header": True}


def _xlsx(path: Path, emit, notes: list[str]) -> dict:
    from openpyxl import load_workbook
    from zipfile import ZipFile

    # Guard ZIP expansion before openpyxl loads shared strings and metadata.
    with ZipFile(path) as archive:
        if sum(item.file_size for item in archive.infolist()) > 512 * 1024 * 1024:
            raise ValueError("XLSX supera límite seguro de 512 MiB descomprimidos")
    workbook = load_workbook(path, read_only=True, data_only=False, keep_links=False)
    sheets = []
    notes.append(f"XLSX: muestra inicial de hasta {XLSX_SAMPLE_ROWS} filas y {XLSX_SAMPLE_COLUMNS} columnas por hoja; NO es una revisión completa ni una muestra representativa. Dimensiones declaradas por el archivo, no verificadas.")
    notes.append("XLSX: fórmulas se conservan como texto, nunca se ejecutan ni recalculan. Cachés de resultados no consultadas ni validadas; pueden faltar o estar obsoletas. No se inspeccionan estilos, gráficos, comentarios ni contenido fuera de la muestra.")
    try:
        if len(workbook.worksheets) > MAX_XLSX_SHEETS:
            notes.append(f"XLSX limitado a las primeras {MAX_XLSX_SHEETS} hojas.")
        for sheet in workbook.worksheets[:MAX_XLSX_SHEETS]:
            rows_declared, cols_declared = sheet.max_row, sheet.max_column
            # Ignore possibly wrong dimensions without calculating them (which scans all rows).
            sheet.reset_dimensions()
            rows_read = formulas = 0
            truncated_cells = 0
            for number, row in enumerate(sheet.iter_rows(min_row=1, max_row=XLSX_SAMPLE_ROWS, min_col=1, max_col=XLSX_SAMPLE_COLUMNS), 1):
                rows_read = number
                cells = []
                for col, cell in enumerate(row, 1):
                    if cell.value is None:
                        continue
                    formulas += cell.data_type == "f"
                    value = str(cell.value)
                    if len(value) > 1000:
                        truncated_cells += 1
                    cells.append(f"{_column(col)}{number}={value[:1000]}")
                content = " | ".join(cells)
                if content:
                    escaped = sheet.title.replace("'", "''")
                    emit(f"'{escaped}'!A{number}:{_column(XLSX_SAMPLE_COLUMNS)}{number}", content[:PDF_PAGE_CHARS], "xlsx")
                    if len(content) > PDF_PAGE_CHARS:
                        notes.append(f"Hoja {sheet.title}, fila {number}: texto truncado a {PDF_PAGE_CHARS} caracteres.")
            if truncated_cells:
                notes.append(f"Hoja {sheet.title}: {truncated_cells} celdas truncadas a 1000 caracteres.")
            if formulas:
                notes.append(f"Hoja {sheet.title}: {formulas} fórmulas en la muestra, sin resultados calculados verificados.")
            sheets.append({"sheet": sheet.title, "declared_rows": rows_declared, "declared_columns": cols_declared,
                           "sample_rows": rows_read, "sample_columns_limit": XLSX_SAMPLE_COLUMNS,
                           "formulas_in_sample": formulas, "coverage": "limited_sample"})
    finally:
        workbook.close()
    return {"coverage": "limited_sample", "sheets": sheets}


def _pdf(path: Path, emit, notes: list[str]) -> dict:
    from pypdf import PdfReader

    reader = PdfReader(str(path))
    try:
        if reader.is_encrypted:
            raise ValueError("PDF cifrado: no se intentan contraseñas")
        total = len(reader.pages)
        if total > MAX_PDF_PAGES:
            notes.append(f"PDF limitado a {MAX_PDF_PAGES} de {total} páginas.")
        partial = total > MAX_PDF_PAGES
        for number in range(min(total, MAX_PDF_PAGES)):
            try:
                text = reader.pages[number].extract_text() or ""
            except Exception as exc:
                partial = True
                notes.append(f"Página {number + 1}: extracción fallida ({type(exc).__name__}); revisar original.")
                continue
            if not text.strip():
                partial = True
                notes.append(f"Página {number + 1}: sin texto extraíble; no se realiza OCR ni análisis visual.")
            elif len(text) > PDF_PAGE_CHARS:
                partial = True
                notes.append(f"Página {number + 1}: texto truncado de {len(text)} a {PDF_PAGE_CHARS} caracteres.")
            if text.strip():
                emit(f"page:{number + 1}", text[:PDF_PAGE_CHARS], "pdf")
                if len(text) > 500 and text.count(' ') / len(text) < 0.03:
                    # Observed on a 1993 scanned paper: OCR layer without spaces between words.
                    notes.append(f"Página {number + 1}: capa de texto OCR sin espacios entre palabras; "
                                 "las citas se comparan ignorando espacios y la extracción puede contener errores de OCR.")
        notes.append("PDF: extracción textual únicamente; figuras, imágenes y estructura de tablas no verificadas visualmente.")
        return {"pages": total, "pages_attempted": min(total, MAX_PDF_PAGES), "coverage": "partial" if partial else "text_only"}
    finally:
        close = getattr(reader, "close", None)
        if close:
            close()


def ingest_paper(folder: Path) -> dict[str, Any]:
    """Return stable relative citations and per-asset coverage; never modify inputs.

    Asset statuses: ok, partial, unsupported, skipped, error. Hash/size are None
    for security-skipped entries; details is a JSON-compatible object.
    """
    folder = Path(folder)
    if _linked(folder):
        raise ValueError("La carpeta raíz no puede ser un enlace simbólico/junction")
    root = folder.resolve(strict=True)
    if not root.is_dir():
        raise ValueError("Se requiere una carpeta de paper")
    paper_id = root.name
    result: dict[str, Any] = {"paper_id": paper_id, "title": paper_id, "sources": [], "assets": [], "limitations": []}
    paths: list[Path] = []
    for base, directories, files in os.walk(root, followlinks=False):
        directories.sort()
        for name in list(directories):
            candidate = Path(base) / name
            relative = candidate.relative_to(root)
            if name.lower() in SKIP_DIRS or _sensitive(relative) or _linked(candidate):
                directories.remove(name)
                result["limitations"].append(f"{relative.as_posix()}/: directorio excluido por seguridad o por ser artefacto de entorno.")
        paths.extend(Path(base) / name for name in sorted(files))
    paths.sort(key=lambda item: item.relative_to(root).as_posix())
    if len(paths) > MAX_FILES:
        result["limitations"].append(f"Solo primeros {MAX_FILES} de {len(paths)} archivos; límite de seguridad.")
    for path in paths[:MAX_FILES]:
        relative = path.relative_to(root).as_posix()
        asset = {"file": relative, "sha256": None, "bytes": None, "status": "ok", "details": {}}
        result["assets"].append(asset)
        notes: list[str] = []
        before = len(result["sources"])
        try:
            if _sensitive(Path(relative)) or _linked(path) or not path.resolve().is_relative_to(root):
                asset["status"] = "skipped"
                notes.append("No leído: nombre sensible o enlace fuera de la política de seguridad.")
                continue
            asset["bytes"] = path.stat().st_size
            if asset["bytes"] > MAX_FILE_BYTES:
                asset["status"] = "skipped"
                notes.append(f"No leído: excede límite seguro de {MAX_FILE_BYTES} bytes.")
                continue
            digest = hashlib.sha256()
            with path.open("rb") as stream:
                for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                    digest.update(chunk)
            asset["sha256"] = digest.hexdigest()

            def emit(location: str, text: str, kind: str) -> None:
                result["sources"].append(_source(paper_id, relative, location, text, kind))

            suffix = path.suffix.lower()
            if suffix == ".pdf":
                details = _pdf(path, emit, notes)
            elif suffix == ".xlsx":
                details = _xlsx(path, emit, notes)
            elif suffix in {".csv", ".tsv"}:
                details = _csv(path, emit, notes)
            elif suffix in TEXT_EXTENSIONS:
                details = _text(path, emit, notes)
            else:
                asset["status"] = "unsupported"
                notes.append(f"Formato {suffix or '(sin extensión)'} no interpretado; solo inventario y SHA-256.")
                details = {"coverage": "none"}
            asset["details"].update(details)
            if details.get("coverage") in {"partial", "limited_sample"}:
                asset["status"] = "partial"
            if path.parent == root and path.name.lower() in {"readme.md", "readme.txt", "readme.rst"}:
                for source in result["sources"][before:]:
                    match = re.match(r"^\s*#{1,6}\s+(.+?)\s*#*\s*$", source["text"])
                    if match:
                        result["title"] = match.group(1)
                        break
        except ImportError as exc:
            asset["status"] = "error"
            asset["details"]["error"] = "missing_dependency"
            notes.append(f"Dependencia opcional ausente: {exc.name or 'desconocida'}; archivo no interpretado.")
        except Exception as exc:
            asset["status"] = "error"
            asset["details"]["error"] = type(exc).__name__
            notes.append(f"Error de ingesta ({type(exc).__name__}); extracción incompleta o ausente, revisar original.")
        finally:
            asset["details"]["sources_extracted"] = len(result["sources"]) - before
            asset["details"]["limitations"] = notes
            result["limitations"].extend(f"{relative}: {note}" for note in notes)
    if result["title"] == paper_id:
        result["limitations"].append("Título no encontrado en encabezado README; se usa identificador de carpeta.")
    return result
