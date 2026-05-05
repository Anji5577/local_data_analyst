"""
╔══════════════════════════════════════════════════════════════╗
║   FILE UPLOAD HANDLER — All Formats Support                  ║
║   Save as:  backend/file_processor.py                        ║
╚══════════════════════════════════════════════════════════════╝

INSTALL DEPENDENCIES:
    pip install python-docx openpyxl pandas pypdf2 pillow \
                python-pptx xmltodict striprtf fastapi python-multipart

WIRE INTO YOUR SERVER:
    In backend/server.py, add:
        from backend.file_processor import router as upload_router
        app.include_router(upload_router)
"""

import os
import io
import json
import shutil
import tempfile
from pathlib import Path
from typing import List

from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse

# ── optional imports (graceful fallback if not installed) ──
try:
    import pandas as pd
    HAS_PANDAS = True
except ImportError:
    HAS_PANDAS = False

try:
    from pypdf2 import PdfReader
    HAS_PDF = True
except ImportError:
    try:
        import PyPDF2
        PdfReader = PyPDF2.PdfReader
        HAS_PDF = True
    except ImportError:
        HAS_PDF = False

try:
    from docx import Document as DocxDocument
    HAS_DOCX = True
except ImportError:
    HAS_DOCX = False

try:
    import openpyxl
    HAS_XLSX = True
except ImportError:
    HAS_XLSX = False

try:
    from pptx import Presentation
    HAS_PPTX = True
except ImportError:
    HAS_PPTX = False

try:
    import xmltodict
    HAS_XML = True
except ImportError:
    HAS_XML = False

try:
    from striprtf.striprtf import rtf_to_text
    HAS_RTF = True
except ImportError:
    HAS_RTF = False

# ── Config ──
DOCS_DIR = Path("./my-docs")
DOCS_DIR.mkdir(exist_ok=True)

router = APIRouter()

SUPPORTED = {
    # Text
    ".txt": "text", ".md": "text", ".csv": "text",
    ".log": "text", ".tsv": "text",
    # Documents
    ".pdf": "pdf",
    ".docx": "docx", ".doc": "docx",
    ".rtf": "rtf",
    # Spreadsheets
    ".xlsx": "excel", ".xls": "excel", ".ods": "excel",
    # Code & Data
    ".json": "json",
    ".xml": "xml",
    ".yaml": "text", ".yml": "text",
    ".py": "text", ".sql": "text",
    # Presentations
    ".pptx": "pptx",
    # Images (OCR description)
    ".png": "image", ".jpg": "image", ".jpeg": "image",
    ".gif": "image", ".webp": "image", ".bmp": "image",
}


def extract_text(file_path: Path) -> str:
    """Extract text content from any supported file type."""
    ext = file_path.suffix.lower()
    file_type = SUPPORTED.get(ext, "unknown")

    if file_type == "text":
        try:
            return file_path.read_text(encoding="utf-8", errors="replace")
        except Exception as e:
            return f"[Error reading text file: {e}]"

    elif file_type == "pdf":
        if not HAS_PDF:
            return "[PDF support not installed. Run: pip install pypdf2]"
        try:
            reader = PdfReader(str(file_path))
            pages = [p.extract_text() or "" for p in reader.pages]
            return f"[PDF: {len(pages)} pages]\n\n" + "\n\n---PAGE BREAK---\n\n".join(pages)
        except Exception as e:
            return f"[PDF extraction error: {e}]"

    elif file_type == "docx":
        if not HAS_DOCX:
            return "[DOCX support not installed. Run: pip install python-docx]"
        try:
            doc = DocxDocument(str(file_path))
            paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
            # Also extract tables
            tables_text = []
            for table in doc.tables:
                rows = []
                for row in table.rows:
                    rows.append(" | ".join(c.text.strip() for c in row.cells))
                tables_text.append("\n".join(rows))
            content = "\n\n".join(paragraphs)
            if tables_text:
                content += "\n\n[TABLES]\n" + "\n\n".join(tables_text)
            return content
        except Exception as e:
            return f"[DOCX extraction error: {e}]"

    elif file_type == "excel":
        if HAS_PANDAS:
            try:
                dfs = pd.read_excel(str(file_path), sheet_name=None)
                parts = []
                for sheet, df in dfs.items():
                    parts.append(f"[Sheet: {sheet}]\n{df.to_string()}")
                return "\n\n".join(parts)
            except Exception:
                pass
        if HAS_XLSX:
            try:
                wb = openpyxl.load_workbook(str(file_path), data_only=True)
                parts = []
                for sheet in wb.worksheets:
                    rows = []
                    for row in sheet.iter_rows(values_only=True):
                        rows.append(" | ".join(str(c) if c is not None else "" for c in row))
                    parts.append(f"[Sheet: {sheet.title}]\n" + "\n".join(rows))
                return "\n\n".join(parts)
            except Exception as e:
                return f"[Excel extraction error: {e}]"
        return "[Excel support not installed. Run: pip install openpyxl pandas]"

    elif file_type == "json":
        try:
            data = json.loads(file_path.read_text(encoding="utf-8"))
            return json.dumps(data, indent=2, ensure_ascii=False)
        except Exception as e:
            return f"[JSON parse error: {e}]"

    elif file_type == "xml":
        if not HAS_XML:
            return file_path.read_text(encoding="utf-8", errors="replace")
        try:
            raw = file_path.read_text(encoding="utf-8")
            data = xmltodict.parse(raw)
            return json.dumps(data, indent=2, ensure_ascii=False)
        except Exception as e:
            return f"[XML parse error: {e}]"

    elif file_type == "rtf":
        if not HAS_RTF:
            return file_path.read_text(encoding="utf-8", errors="replace")
        try:
            raw = file_path.read_text(encoding="utf-8")
            return rtf_to_text(raw)
        except Exception as e:
            return f"[RTF extraction error: {e}]"

    elif file_type == "pptx":
        if not HAS_PPTX:
            return "[PPTX support not installed. Run: pip install python-pptx]"
        try:
            prs = Presentation(str(file_path))
            slides = []
            for i, slide in enumerate(prs.slides, 1):
                texts = [shape.text for shape in slide.shapes if hasattr(shape, "text")]
                slides.append(f"[Slide {i}]\n" + "\n".join(t for t in texts if t.strip()))
            return "\n\n".join(slides)
        except Exception as e:
            return f"[PPTX extraction error: {e}]"

    elif file_type == "image":
        return f"[Image file: {file_path.name}. Image analysis requires a vision-capable model.]"

    return f"[Unsupported file type: {ext}]"


@router.post("/upload")
async def upload_documents(files: List[UploadFile] = File(...)):
    """
    Upload one or more documents to the local docs folder.
    Supports: PDF, DOCX, XLSX, CSV, JSON, XML, TXT, PPTX, RTF, images, and more.
    """
    results = []

    for file in files:
        ext = Path(file.filename).suffix.lower()
        if ext not in SUPPORTED:
            results.append({
                "filename": file.filename,
                "status": "rejected",
                "reason": f"Unsupported file type '{ext}'",
            })
            continue

        dest = DOCS_DIR / file.filename
        try:
            # Save the file
            content = await file.read()
            dest.write_bytes(content)

            # Extract text preview
            text = extract_text(dest)
            preview = text[:500].strip() + ("..." if len(text) > 500 else "")

            results.append({
                "filename": file.filename,
                "status": "success",
                "size_kb": round(len(content) / 1024, 2),
                "chars_extracted": len(text),
                "preview": preview,
                "saved_to": str(dest),
            })
        except Exception as e:
            results.append({
                "filename": file.filename,
                "status": "error",
                "reason": str(e),
            })

    return JSONResponse(content={"uploads": results, "doc_path": str(DOCS_DIR)})


@router.get("/documents")
async def list_documents():
    """List all uploaded documents."""
    docs = []
    for f in sorted(DOCS_DIR.iterdir()):
        if f.is_file() and f.suffix.lower() in SUPPORTED:
            docs.append({
                "name": f.name,
                "type": SUPPORTED.get(f.suffix.lower(), "unknown"),
                "size_kb": round(f.stat().st_size / 1024, 2),
            })
    return JSONResponse(content={"documents": docs, "total": len(docs)})


@router.delete("/documents/{filename}")
async def delete_document(filename: str):
    """Delete a specific document."""
    target = DOCS_DIR / filename
    if not target.exists():
        raise HTTPException(status_code=404, detail="File not found")
    target.unlink()
    return JSONResponse(content={"deleted": filename})
