#!/usr/bin/env python3
"""
search_docs.py — Fast Local Search over illustrator-tutor Knowledge & Imported Official PDFs.

Combines SQLite FTS5 indexing with Korean/English substring & heading-boost scoring so
inflected Korean terms (e.g., "윤곽선을", "클리핑마스크") and English menus/shortcuts both
match reliably in < 0.1s without loading all 12 manuals into context.

Auto-builds or refreshes output/illustrator-tutor/docs_index.db automatically if missing
or if built-in knowledge/*.md files were updated.
"""

from __future__ import annotations

import argparse
import json
import re
import sqlite3
import sys
from pathlib import Path
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from build_docs_index import (  # noqa: E402
    DEFAULT_DB_PATH,
    DEFAULT_USER_DOCS_DIR,
    KNOWLEDGE_DIR,
    build_index,
)


def needs_rebuild(db_path: Path) -> bool:
    if not db_path.is_file():
        return True
    db_mtime = db_path.stat().st_mtime
    for base in (KNOWLEDGE_DIR, DEFAULT_USER_DOCS_DIR):
        if not base.is_dir():
            continue
        for f in base.rglob("*"):
            if f.is_file() and not f.name.startswith(".") and f.stat().st_mtime > db_mtime:
                return True
    return False


def make_snippet(body: str, terms: list[str], max_len: int = 380) -> str:
    """Return a clean excerpt centered around the first matching keyword."""
    clean = re.sub(r"\n{3,}", "\n\n", body.strip())
    if len(clean) <= max_len:
        return clean
    lower = clean.lower()
    best_pos = -1
    for t in terms:
        pos = lower.find(t.lower())
        if pos != -1 and (best_pos == -1 or pos < best_pos):
            best_pos = pos
    if best_pos == -1:
        return clean[:max_len].rstrip() + "..."
    start = max(0, best_pos - 100)
    end = min(len(clean), start + max_len)
    prefix = "..." if start > 0 else ""
    suffix = "..." if end < len(clean) else ""
    return prefix + clean[start:end].strip() + suffix


def search_index(
    queries: list[str],
    db_path: Path = DEFAULT_DB_PATH,
    limit: int = 5,
    source_filter: str = "all",
) -> list[dict[str, Any]]:
    if needs_rebuild(db_path):
        import_dirs = [DEFAULT_USER_DOCS_DIR] if DEFAULT_USER_DOCS_DIR.is_dir() else []
        build_index(db_path=db_path, include_builtin=True, import_dirs=import_dirs)

    # Expand space-separated queries into individual search terms while keeping full phrases
    terms: list[str] = []
    for q in queries:
        q = q.strip()
        if not q:
            continue
        terms.append(q)
        parts = [p for p in re.split(r"\s+", q) if len(p) >= 2]
        for p in parts:
            if p not in terms:
                terms.append(p)
    if not terms:
        return []

    conn = sqlite3.connect(f"{db_path.resolve().as_uri()}?mode=ro", uri=True, timeout=5.0)
    conn.row_factory = sqlite3.Row
    try:
        sql = "SELECT id, source_kind, source_path, source_label, doc_title, heading, page_or_lines, body FROM chunks"
        params: list[Any] = []
        if source_filter in {"builtin", "user"}:
            sql += " WHERE source_kind = ?"
            params.append(source_filter)
        rows = conn.execute(sql, params).fetchall()
    finally:
        conn.close()

    scored: list[tuple[float, dict[str, Any]]] = []
    for row in rows:
        title_l = row["doc_title"].lower()
        heading_l = row["heading"].lower()
        body_l = row["body"].lower()
        compact_heading = re.sub(r"\s+", "", heading_l)
        compact_body = re.sub(r"\s+", "", body_l)

        distinct_hits = 0
        score = 0.0
        matched_terms: list[str] = []

        for term in terms:
            tl = term.lower()
            tc = re.sub(r"\s+", "", tl)
            h_hits = heading_l.count(tl) + (1 if tc and tc in compact_heading and tl not in heading_l else 0)
            t_hits = title_l.count(tl)
            b_hits = body_l.count(tl) + (1 if tc and tc in compact_body and tl not in body_l else 0)
            if h_hits or t_hits or b_hits:
                distinct_hits += 1
                matched_terms.append(term)
                score += h_hits * 8.0 + t_hits * 4.0 + min(b_hits, 8) * 1.5

        if distinct_hits == 0:
            continue

        # Strong boost when multiple distinct query keywords overlap in the same section
        score += distinct_hits * 10.0
        scored.append((
            score,
            {
                "score": round(score, 2),
                "matched_terms": matched_terms,
                "source_kind": row["source_kind"],
                "source_label": row["source_label"],
                "source_path": row["source_path"],
                "doc_title": row["doc_title"],
                "heading": row["heading"],
                "page_or_lines": row["page_or_lines"],
                "snippet": make_snippet(row["body"], matched_terms),
                "body": row["body"],
            },
        ))

    scored.sort(key=lambda item: item[0], reverse=True)
    return [item[1] for item in scored[:limit]]


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Search the illustrator-tutor knowledge manuals and imported official PDFs."
    )
    parser.add_argument("queries", nargs="+", help="One or more Korean or English search keywords.")
    parser.add_argument("-n", "--limit", type=int, default=5, help="Max results to return (default: 5).")
    parser.add_argument(
        "--source",
        choices=["all", "builtin", "user"],
        default="all",
        help="Filter by source kind: all, builtin manuals, or user imported docs.",
    )
    parser.add_argument("--full", action="store_true", help="Print full section body instead of snippet.")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB_PATH, help="SQLite DB path.")
    parser.add_argument("--json", action="store_true", help="Output structured JSON.")
    args = parser.parse_args()

    results = search_index(
        queries=args.queries,
        db_path=args.db,
        limit=args.limit,
        source_filter=args.source,
    )

    if args.json:
        if not args.full:
            for r in results:
                r.pop("body", None)
        print(json.dumps(results, indent=2, ensure_ascii=False))
        return

    if not results:
        print(f"No matches found for: {' '.join(args.queries)}")
        print("Tip: Try shorter Korean/English keywords or run search_web on site:helpx.adobe.com/kr/illustrator.")
        sys.exit(0)

    print(f"Illustrator Knowledge Search ({len(results)} match(es) for: {' | '.join(args.queries)})")
    print("=" * 72)
    for i, r in enumerate(results, start=1):
        print(f"\n[{i}] {r['heading']}  ({r['source_label']} {r['page_or_lines']} | {r['source_kind']} | score {r['score']})")
        print(f"    Path: {r['source_path']}")
        print("-" * 72)
        print(r["body"] if args.full else r["snippet"])


if __name__ == "__main__":
    main()
