#!/usr/bin/env python3
"""
build_docs_index.py — Local SQLite FTS5 Knowledge Indexer for illustrator-tutor.

Indexes:
  1. Built-in curated Illustrator 2025-2026 manuals (.agents/skills/illustrator-tutor/knowledge/*.md)
  2. Optional user-supplied official PDF manuals (e.g., illustrator_reference.pdf),
     Markdown notes, TXT files, or saved HTML study guides in input/illustrator/.

Output database is written to git-ignored output/illustrator-tutor/docs_index.db.
Zero extra dependencies beyond starter-kit core packages (stdlib sqlite3 + pypdf + bs4).
"""

from __future__ import annotations

import argparse
import json
import re
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_DIR = SCRIPT_DIR.parent
KNOWLEDGE_DIR = SKILL_DIR / "knowledge"
WORKSPACE_ROOT = SKILL_DIR.parent.parent.parent
DEFAULT_DB_PATH = WORKSPACE_ROOT / "output" / "illustrator-tutor" / "docs_index.db"
DEFAULT_USER_DOCS_DIR = WORKSPACE_ROOT / "input" / "illustrator"


def chunk_markdown(path: Path, source_kind: str) -> list[dict[str, Any]]:
    """Split a Markdown file into logical heading-based chunks with exact line ranges."""
    raw = path.read_text(encoding="utf-8", errors="replace")
    lines = raw.splitlines()
    if not lines:
        return []

    doc_title = path.stem
    for line in lines[:10]:
        if line.startswith("# "):
            doc_title = line[2:].strip()
            break

    chunks: list[dict[str, Any]] = []
    current_heading = doc_title
    current_start = 1
    buf: list[str] = []

    def flush(end_line: int) -> None:
        body = "\n".join(buf).strip()
        if not body:
            return
        chunks.append({
            "source_kind": source_kind,
            "source_path": str(path.resolve()),
            "source_label": path.name,
            "doc_title": doc_title,
            "heading": current_heading,
            "page_or_lines": f"L{current_start}-L{end_line}",
            "body": body,
        })

    for idx, line in enumerate(lines, start=1):
        if re.match(r"^#{2,3}\s+", line):
            flush(idx - 1)
            current_heading = re.sub(r"^#{2,3}\s+", "", line).strip()
            current_start = idx
            buf = [line]
        else:
            buf.append(line)
    flush(len(lines))
    return chunks


def chunk_text_file(path: Path, source_kind: str, max_chars: int = 2400) -> list[dict[str, Any]]:
    """Split plain text files into paragraph-aligned chunks."""
    raw = path.read_text(encoding="utf-8", errors="replace").strip()
    if not raw:
        return []
    paragraphs = re.split(r"\n\s*\n", raw)
    chunks: list[dict[str, Any]] = []
    buf: list[str] = []
    buf_len = 0
    part = 1
    for p in paragraphs:
        p = p.strip()
        if not p:
            continue
        if buf and buf_len + len(p) > max_chars:
            chunks.append({
                "source_kind": source_kind,
                "source_path": str(path.resolve()),
                "source_label": path.name,
                "doc_title": path.stem,
                "heading": f"{path.stem} (Part {part})",
                "page_or_lines": f"part-{part}",
                "body": "\n\n".join(buf),
            })
            buf = []
            buf_len = 0
            part += 1
        buf.append(p)
        buf_len += len(p)
    if buf:
        chunks.append({
            "source_kind": source_kind,
            "source_path": str(path.resolve()),
            "source_label": path.name,
            "doc_title": path.stem,
            "heading": f"{path.stem} (Part {part})",
            "page_or_lines": f"part-{part}",
            "body": "\n\n".join(buf),
        })
    return chunks


def chunk_html_file(path: Path, source_kind: str) -> list[dict[str, Any]]:
    """Extract clean readable text from saved local HTML documentation pages."""
    from bs4 import BeautifulSoup

    raw = path.read_text(encoding="utf-8", errors="replace")
    soup = BeautifulSoup(raw, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "header", "noscript"]):
        tag.decompose()
    title = soup.title.get_text(" ", strip=True) if soup.title else path.stem
    text = re.sub(r"\n{3,}", "\n\n", soup.get_text("\n", strip=True))
    if not text:
        return []
    # Chunk large HTML pages into ~2400 char segments
    chunks: list[dict[str, Any]] = []
    step = 2400
    for i in range(0, len(text), step):
        part = (i // step) + 1
        seg = text[i : i + step].strip()
        if seg:
            chunks.append({
                "source_kind": source_kind,
                "source_path": str(path.resolve()),
                "source_label": path.name,
                "doc_title": title,
                "heading": f"{title} (Section {part})",
                "page_or_lines": f"sec-{part}",
                "body": seg,
            })
    return chunks


def chunk_pdf_file(path: Path, source_kind: str) -> list[dict[str, Any]]:
    """Extract text page-by-page from a local PDF manual (e.g., illustrator_reference.pdf)."""
    from pypdf import PdfReader

    reader = PdfReader(str(path))
    chunks: list[dict[str, Any]] = []
    doc_title = (reader.metadata.title if reader.metadata and reader.metadata.title else path.stem) or path.stem
    for page_idx, page in enumerate(reader.pages, start=1):
        try:
            text = (page.extract_text() or "").strip()
        except Exception:
            text = ""
        if not text:
            continue
        first_line = next((ln.strip() for ln in text.splitlines() if ln.strip()), f"Page {page_idx}")
        heading = first_line[:100]
        chunks.append({
            "source_kind": source_kind,
            "source_path": str(path.resolve()),
            "source_label": path.name,
            "doc_title": str(doc_title),
            "heading": heading,
            "page_or_lines": f"p.{page_idx}",
            "body": text,
        })
    return chunks


def collect_from_dir(target_dir: Path, source_kind: str) -> tuple[list[dict[str, Any]], list[str]]:
    """Recursively collect supported files (.md, .txt, .pdf, .html, .htm) from a directory."""
    chunks: list[dict[str, Any]] = []
    indexed_files: list[str] = []
    if not target_dir.is_dir():
        return chunks, indexed_files

    supported = {".md", ".markdown", ".txt", ".pdf", ".html", ".htm"}
    for f in sorted(target_dir.rglob("*")):
        if not f.is_file() or f.name.startswith("."):
            continue
        ext = f.suffix.lower()
        if ext not in supported:
            continue
        try:
            if ext in {".md", ".markdown"}:
                file_chunks = chunk_markdown(f, source_kind)
            elif ext == ".txt":
                file_chunks = chunk_text_file(f, source_kind)
            elif ext in {".html", ".htm"}:
                file_chunks = chunk_html_file(f, source_kind)
            elif ext == ".pdf":
                file_chunks = chunk_pdf_file(f, source_kind)
            else:
                file_chunks = []
            if file_chunks:
                chunks.extend(file_chunks)
                indexed_files.append(str(f))
        except Exception as exc:
            print(f"[WARN] Skipped {f.name}: {exc}", file=sys.stderr)
    return chunks, indexed_files


def build_index(
    db_path: Path = DEFAULT_DB_PATH,
    include_builtin: bool = True,
    import_dirs: list[Path] | None = None,
) -> dict[str, Any]:
    """Build or rebuild the SQLite + FTS5 searchable Illustrator knowledge database."""
    all_chunks: list[dict[str, Any]] = []
    builtin_files: list[str] = []
    user_files: list[str] = []

    if include_builtin and KNOWLEDGE_DIR.is_dir():
        c, files = collect_from_dir(KNOWLEDGE_DIR, "builtin")
        all_chunks.extend(c)
        builtin_files.extend(files)

    for d in import_dirs or []:
        if d.is_file():
            ext = d.suffix.lower()
            if ext in {".md", ".markdown"}:
                c = chunk_markdown(d, "user")
            elif ext == ".txt":
                c = chunk_text_file(d, "user")
            elif ext in {".html", ".htm"}:
                c = chunk_html_file(d, "user")
            elif ext == ".pdf":
                c = chunk_pdf_file(d, "user")
            else:
                c = []
            if c:
                all_chunks.extend(c)
                user_files.append(str(d))
        elif d.is_dir():
            c, files = collect_from_dir(d, "user")
            all_chunks.extend(c)
            user_files.extend(files)

    db_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_db = db_path.with_suffix(".db.tmp")
    if tmp_db.exists():
        tmp_db.unlink()

    conn = sqlite3.connect(str(tmp_db))
    try:
        conn.executescript(
            """
            CREATE TABLE meta (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );
            CREATE TABLE chunks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_kind TEXT NOT NULL,
                source_path TEXT NOT NULL,
                source_label TEXT NOT NULL,
                doc_title TEXT NOT NULL,
                heading TEXT NOT NULL,
                page_or_lines TEXT NOT NULL,
                body TEXT NOT NULL
            );
            CREATE VIRTUAL TABLE chunks_fts USING fts5(
                doc_title,
                heading,
                body,
                content='chunks',
                content_rowid='id',
                tokenize='unicode61 remove_diacritics 2'
            );
            """
        )

        conn.executemany(
            """
            INSERT INTO chunks (source_kind, source_path, source_label, doc_title, heading, page_or_lines, body)
            VALUES (:source_kind, :source_path, :source_label, :doc_title, :heading, :page_or_lines, :body)
            """,
            all_chunks,
        )
        conn.execute(
            """
            INSERT INTO chunks_fts (rowid, doc_title, heading, body)
            SELECT id, doc_title, heading, body FROM chunks
            """
        )

        meta_rows = [
            ("built_at_utc", datetime.now(timezone.utc).isoformat()),
            ("builtin_file_count", str(len(builtin_files))),
            ("user_file_count", str(len(user_files))),
            ("chunk_count", str(len(all_chunks))),
        ]
        conn.executemany("INSERT INTO meta (key, value) VALUES (?, ?)", meta_rows)
        conn.commit()
    finally:
        conn.close()

    tmp_db.replace(db_path)

    return {
        "db_path": str(db_path),
        "builtin_files": len(builtin_files),
        "user_files": len(user_files),
        "total_chunks": len(all_chunks),
        "user_file_list": user_files,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build or rebuild the local SQLite FTS5 index for illustrator-tutor knowledge & user PDFs."
    )
    parser.add_argument(
        "--db",
        type=Path,
        default=DEFAULT_DB_PATH,
        help=f"Output SQLite DB path (default: {DEFAULT_DB_PATH})",
    )
    parser.add_argument(
        "--include-builtin",
        action="store_true",
        default=True,
        help="Include the 12 built-in Illustrator 2025-2026 knowledge manuals (default: enabled).",
    )
    parser.add_argument(
        "--no-builtin",
        action="store_true",
        help="Exclude built-in knowledge manuals and index only user-imported files.",
    )
    parser.add_argument(
        "--import-dir",
        type=Path,
        action="append",
        default=[],
        help="Directory or file (.pdf, .md, .txt, .html) to import into the local index. Can be repeated.",
    )
    parser.add_argument("--json", action="store_true", help="Output summary as JSON.")
    args = parser.parse_args()

    import_targets = list(args.import_dir)
    if not import_targets and DEFAULT_USER_DOCS_DIR.is_dir():
        import_targets.append(DEFAULT_USER_DOCS_DIR)

    summary = build_index(
        db_path=args.db,
        include_builtin=not args.no_builtin,
        import_dirs=import_targets,
    )

    if args.json:
        print(json.dumps(summary, indent=2, ensure_ascii=False))
        return

    print("Illustrator Tutor — Local Knowledge Index Built")
    print("-" * 56)
    print(f"Database      : {summary['db_path']}")
    print(f"Built-in Docs : {summary['builtin_files']} manuals")
    print(f"User Docs     : {summary['user_files']} files")
    print(f"Total Chunks  : {summary['total_chunks']} indexed sections/pages")


if __name__ == "__main__":
    main()
