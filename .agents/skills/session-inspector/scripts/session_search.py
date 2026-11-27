#!/usr/bin/env python3
"""
Antigravity Session Search Engine (Cross-Platform: Windows & macOS)

Fast read-only search across Antigravity conversation history using
conversation_summaries.db (metadata + FTS5 body chunks) with brain/ fallback.
"""

import argparse
import json
import re
import sqlite3
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from urllib.parse import unquote

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

ANTIGRAVITY_DIR = Path.home() / ".gemini" / "antigravity"
SUMMARIES_DB = ANTIGRAVITY_DIR / "conversation_summaries.db"
BRAIN_DIR = ANTIGRAVITY_DIR / "brain"


def parse_iso_utc(ts: str | None) -> datetime | None:
    if not ts:
        return None
    s = ts.strip()
    if not s:
        return None
    try:
        s = s.replace("Z", "+00:00")
        dt = datetime.fromisoformat(s)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc)
    except ValueError:
        return None


def parse_date_bound(date_str: str, end_of_day: bool = False) -> datetime:
    """Parse YYYY-MM-DD or ISO datetime in local timezone, returning UTC datetime."""
    local_tz = datetime.now().astimezone().tzinfo or timezone.utc
    s = date_str.strip()
    if len(s) == 10:
        dt = datetime.strptime(s, "%Y-%m-%d").replace(tzinfo=local_tz)
        if end_of_day:
            dt = dt + timedelta(days=1) - timedelta(microseconds=1)
        return dt.astimezone(timezone.utc)
    dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=local_tz)
    return dt.astimezone(timezone.utc)


def format_local_time(ts: str | None) -> str:
    dt = parse_iso_utc(ts)
    if not dt:
        return "unknown"
    return dt.astimezone().strftime("%Y-%m-%d %H:%M")


def normalize_file_uri(raw_uri: str) -> str:
    """Decode percent-encoded file:// URIs cleanly on both Windows and POSIX."""
    s = unquote(str(raw_uri).strip())
    if s.startswith("file:///"):
        body = s[len("file:///") :]
        # Windows drive URI: file:///c:/Users/... -> c:/Users/...
        if len(body) >= 2 and body[1] == ":":
            return body
        return "/" + body
    if s.startswith("file://"):
        return s[len("file://") :]
    return s


def parse_workspaces(ws_raw: str | None) -> list[str]:
    if not ws_raw:
        return []
    try:
        arr = json.loads(ws_raw)
        if isinstance(arr, list):
            return [normalize_file_uri(str(x)) for x in arr]
    except Exception:
        pass
    return [normalize_file_uri(ws_raw)]


def short_workspace(ws_list: list[str]) -> str:
    if not ws_list:
        return "-"
    names = [Path(w.rstrip("/\\")).name or w for w in ws_list]
    return ", ".join(dict.fromkeys(names))


def compile_patterns(keywords: list[str], use_regex: bool) -> list[tuple[str, re.Pattern]]:
    compiled = []
    for kw in keywords:
        pat_str = kw if use_regex else re.escape(kw)
        compiled.append((kw, re.compile(pat_str, re.IGNORECASE)))
    return compiled


def load_brain_dialogue_chunks(conv_id: str) -> list[dict[str, Any]]:
    """Fallback loader reading brain/<uuid>/.system_generated/logs/transcript.jsonl."""
    base = BRAIN_DIR / conv_id / ".system_generated" / "logs"
    path = base / "transcript_full.jsonl"
    if not (path.exists() and path.stat().st_size > 0):
        path = base / "transcript.jsonl"
    if not path.exists():
        return []

    user_parts: list[str] = []
    agent_parts: list[str] = []
    first_step = None
    last_step = 0

    try:
        with path.open("r", encoding="utf-8", errors="replace") as f:
            for line in f:
                if not line.strip():
                    continue
                try:
                    d = json.loads(line)
                except Exception:
                    continue
                step = d.get("step_index", 0)
                if first_step is None:
                    first_step = step
                last_step = step
                stype = d.get("type", "")
                source = d.get("source", "")
                content = d.get("content", "") or ""
                if stype == "USER_INPUT" or source == "USER_EXPLICIT":
                    m = re.search(r"<USER_REQUEST>\s*(.*?)\s*</USER_REQUEST>", content, re.DOTALL)
                    text = m.group(1).strip() if m else content.strip()
                    if text:
                        user_parts.append(text)
                elif stype == "PLANNER_RESPONSE" and source == "MODEL":
                    text = content.strip()
                    if text:
                        agent_parts.append(text)
    except OSError:
        return []

    if not user_parts and not agent_parts:
        return []
    return [{
        "chunk_index": 0,
        "first_step": first_step or 0,
        "last_step": last_step,
        "user_body": "\n".join(user_parts),
        "agent_body": "\n".join(agent_parts),
    }]


def extract_snippet(text: str, patterns: list[tuple[str, re.Pattern]], window: int = 90) -> tuple[int, str] | None:
    if not text:
        return None
    matches: list[tuple[int, int, str]] = []
    for kw, pat in patterns:
        for idx, m in enumerate(pat.finditer(text)):
            matches.append((m.start(), m.end(), kw))
            if idx >= 20:
                break
    if not matches:
        return None

    matches.sort(key=lambda x: x[0])
    best_score = -1
    best_center = matches[0][0]
    span = window * 2

    left = 0
    for right in range(len(matches)):
        while matches[right][0] - matches[left][0] > span:
            left += 1
        distinct = len({matches[i][2] for i in range(left, right + 1)})
        score = distinct * 100 + (right - left + 1)
        if score > best_score:
            best_score = score
            best_center = (matches[left][0] + matches[right][1]) // 2

    start = max(0, best_center - window)
    end = min(len(text), best_center + window)
    raw = text[start:end].replace("\n", " ").replace("\r", " ")
    raw = re.sub(r"\s+", " ", raw).strip()
    prefix = "..." if start > 0 else ""
    suffix = "..." if end < len(text) else ""
    distinct_in_best = best_score // 100
    return distinct_in_best, f"{prefix}{raw}{suffix}"


def open_readonly_db(db_path: Path) -> sqlite3.Connection:
    if not db_path.exists():
        print(f"Error: Antigravity summaries DB not found at {db_path}", file=sys.stderr)
        sys.exit(1)
    uri = f"{db_path.resolve().as_uri()}?mode=ro"
    conn = sqlite3.connect(uri, uri=True, timeout=5.0)
    conn.row_factory = sqlite3.Row
    return conn


def query_sessions(args: argparse.Namespace) -> dict[str, Any]:
    conn = open_readonly_db(SUMMARIES_DB)
    try:
        where_clauses = []
        params: list[Any] = []

        if not args.include_subagents:
            where_clauses.append("nesting_depth = 0")

        now_utc = datetime.now(timezone.utc)
        since_dt: datetime | None = None
        until_dt: datetime | None = None

        if args.days is not None:
            since_dt = now_utc - timedelta(days=args.days)
        if args.since:
            since_dt = parse_date_bound(args.since, end_of_day=False)
        if args.until:
            until_dt = parse_date_bound(args.until, end_of_day=True)

        if since_dt is not None:
            where_clauses.append("last_modified_time >= ?")
            params.append(since_dt.strftime("%Y-%m-%d %H:%M:%S"))
        if until_dt is not None:
            where_clauses.append("last_modified_time <= ?")
            params.append(until_dt.strftime("%Y-%m-%d %H:%M:%S"))

        where_sql = ("WHERE " + " AND ".join(where_clauses)) if where_clauses else ""

        meta_sql = f"""
            SELECT conversation_id, title, preview, step_count,
                   last_modified_time, last_user_input_time,
                   workspace_uris, nesting_depth, parent_conversation_id, status
            FROM conversation_summaries
            {where_sql}
            ORDER BY last_modified_time DESC
        """
        raw_meta_rows = conn.execute(meta_sql, params).fetchall()

        # Filter workspace in Python after percent-decoding so Korean/space folder names match reliably
        if args.workspace:
            ws_needle = args.workspace.lower()
            meta_rows = [
                r
                for r in raw_meta_rows
                if ws_needle in (r["workspace_uris"] or "").lower()
                or any(ws_needle in w.lower() for w in parse_workspaces(r["workspace_uris"]))
            ]
        else:
            meta_rows = raw_meta_rows

        if not args.keywords:
            results = []
            for r in meta_rows[: args.limit]:
                ws_list = parse_workspaces(r["workspace_uris"])
                results.append({
                    "conversation_id": r["conversation_id"],
                    "title": r["title"] or "(untitled)",
                    "last_modified": format_local_time(r["last_modified_time"]),
                    "last_modified_iso": r["last_modified_time"],
                    "step_count": r["step_count"],
                    "workspace": short_workspace(ws_list),
                    "workspace_uris": ws_list,
                    "nesting_depth": r["nesting_depth"],
                })
            return {
                "mode": "list",
                "total_candidates": len(meta_rows),
                "shown": len(results),
                "results": results,
            }

        patterns = compile_patterns(args.keywords, args.regex)
        exclude_patterns = compile_patterns(args.exclude, args.regex) if args.exclude else []
        meta_map = {r["conversation_id"]: r for r in meta_rows}
        candidate_ids = list(meta_map.keys())

        chunks_by_conv: dict[str, list[dict[str, Any]]] = {}
        if args.scope != "title" and candidate_ids:
            batch_size = 500
            for i in range(0, len(candidate_ids), batch_size):
                batch = candidate_ids[i : i + batch_size]
                placeholders = ",".join("?" for _ in batch)
                fts_sql = f"""
                    SELECT conversation_id, chunk_index, chunk_first_step, chunk_last_step,
                           user_body, agent_body
                    FROM conversations_fts
                    WHERE chunk_index >= 0 AND conversation_id IN ({placeholders})
                    ORDER BY conversation_id, chunk_index
                """
                for fr in conn.execute(fts_sql, batch):
                    chunks_by_conv.setdefault(fr["conversation_id"], []).append({
                        "chunk_index": fr["chunk_index"],
                        "first_step": fr["chunk_first_step"],
                        "last_step": fr["chunk_last_step"],
                        "user_body": fr["user_body"] or "",
                        "agent_body": fr["agent_body"] or "",
                    })

        use_brain_fallback = args.brain_fallback or (args.days is not None and args.days <= 14)
        if use_brain_fallback and args.scope != "title":
            for cid in candidate_ids:
                if cid not in chunks_by_conv:
                    fallback_chunks = load_brain_dialogue_chunks(cid)
                    if fallback_chunks:
                        chunks_by_conv[cid] = fallback_chunks

        min_match = len(patterns) if args.all else max(1, args.min_match)
        kw_session_counts: Counter[str] = Counter()
        kw_total_hits: Counter[str] = Counter()
        pair_overlap_counts: Counter[tuple[str, str]] = Counter()
        hits: list[dict[str, Any]] = []

        for cid in candidate_ids:
            meta = meta_map[cid]
            title = meta["title"] or ""
            preview = meta["preview"] or ""
            chunks = chunks_by_conv.get(cid, [])

            if exclude_patterns:
                combined_check = title + "\n" + "\n".join(
                    (c["user_body"] + "\n" + c["agent_body"]) for c in chunks
                )
                if any(ep.search(combined_check) for _, ep in exclude_patterns):
                    continue

            kw_counts: Counter[str] = Counter()
            title_hits: list[str] = []
            cooccur_chunks = 0
            best_snippets: list[tuple[int, str, str]] = []

            if args.scope in ("all", "title"):
                for kw, pat in patterns:
                    t_cnt = len(pat.findall(title))
                    if t_cnt > 0:
                        kw_counts[kw] += t_cnt
                        title_hits.append(kw)
                    if args.scope == "title" and preview:
                        p_cnt = len(pat.findall(preview))
                        if p_cnt > 0:
                            kw_counts[kw] += p_cnt

            if args.scope != "title":
                for ch in chunks:
                    chunk_matched_kws = set()
                    texts_to_scan: list[tuple[str, str]] = []
                    if args.scope in ("all", "user") and ch["user_body"]:
                        texts_to_scan.append(("user", ch["user_body"]))
                    if args.scope in ("all", "agent") and ch["agent_body"]:
                        texts_to_scan.append(("agent", ch["agent_body"]))

                    for role, body in texts_to_scan:
                        role_matched = False
                        for kw, pat in patterns:
                            c = len(pat.findall(body))
                            if c > 0:
                                kw_counts[kw] += c
                                chunk_matched_kws.add(kw)
                                role_matched = True
                        if role_matched and args.snippets > 0:
                            snip = extract_snippet(body, patterns)
                            if snip:
                                dist_cnt, snip_txt = snip
                                step_range = f"steps {ch['first_step']}-{ch['last_step']}"
                                best_snippets.append((dist_cnt, f"{role}, {step_range}", snip_txt))

                    if len(chunk_matched_kws) >= 2:
                        cooccur_chunks += 1

            matched_kws = [kw for kw, _ in patterns if kw_counts[kw] > 0]
            matched_distinct = len(matched_kws)
            if matched_distinct < min_match:
                continue
            if args.cooccur and len(patterns) >= 2 and cooccur_chunks == 0:
                continue

            total_hits = sum(kw_counts.values())
            for kw in matched_kws:
                kw_session_counts[kw] += 1
                kw_total_hits[kw] += kw_counts[kw]

            if len(matched_kws) >= 2:
                for i in range(len(matched_kws)):
                    for j in range(i + 1, len(matched_kws)):
                        pair_overlap_counts[(matched_kws[i], matched_kws[j])] += 1

            best_snippets.sort(key=lambda x: x[0], reverse=True)
            top_snips = [
                {"source": src, "overlap_keywords": ov, "text": txt}
                for ov, src, txt in best_snippets[: args.snippets]
            ]

            ws_list = parse_workspaces(meta["workspace_uris"])
            weighted_score = (
                matched_distinct * 1000
                + cooccur_chunks * 120
                + len(title_hits) * 80
                + min(total_hits, 200)
            )

            hits.append({
                "conversation_id": cid,
                "title": title or "(untitled)",
                "last_modified": format_local_time(meta["last_modified_time"]),
                "last_modified_iso": meta["last_modified_time"],
                "step_count": meta["step_count"],
                "workspace": short_workspace(ws_list),
                "workspace_uris": ws_list,
                "matched_distinct": matched_distinct,
                "total_keywords": len(patterns),
                "total_hits": total_hits,
                "keyword_counts": {kw: kw_counts[kw] for kw, _ in patterns if kw_counts[kw] > 0},
                "title_hits": title_hits,
                "cooccur_chunks": cooccur_chunks,
                "score": weighted_score,
                "snippets": top_snips,
            })

        if args.sort == "recent":
            hits.sort(key=lambda x: x["last_modified_iso"], reverse=True)
        elif args.sort == "freq":
            hits.sort(key=lambda x: (x["total_hits"], x["matched_distinct"], x["last_modified_iso"]), reverse=True)
        else:
            hits.sort(
                key=lambda x: (
                    x["matched_distinct"],
                    x["cooccur_chunks"],
                    len(x["title_hits"]),
                    x["total_hits"],
                    x["last_modified_iso"],
                ),
                reverse=True,
            )

        all_overlap_count = sum(1 for h in hits if h["matched_distinct"] == len(patterns))
        return {
            "mode": "search",
            "keywords": args.keywords,
            "scope": args.scope,
            "total_candidates": len(candidate_ids),
            "matched_sessions": len(hits),
            "all_keywords_overlap_sessions": all_overlap_count,
            "keyword_summary": {
                kw: {"sessions": kw_session_counts[kw], "total_hits": kw_total_hits[kw]}
                for kw, _ in patterns
            },
            "pair_overlaps": [
                {"pair": [a, b], "sessions": cnt}
                for (a, b), cnt in pair_overlap_counts.most_common(10)
            ],
            "results": hits[: args.limit],
        }
    finally:
        conn.close()


def render_text(payload: dict[str, Any]) -> str:
    lines: list[str] = []
    if payload["mode"] == "list":
        lines.append(f"Recent Sessions (showing {payload['shown']} of {payload['total_candidates']}):")
        lines.append("-" * 88)
        for idx, r in enumerate(payload["results"], 1):
            lines.append(
                f"{idx:>2}. [{r['last_modified']}] {r['title']} "
                f"({r['step_count']} steps | {r['workspace']})"
            )
            lines.append(f"    UUID: {r['conversation_id']}")
        return "\n".join(lines)

    kws = payload["keywords"]
    lines.append(
        f"Session Search: {', '.join(repr(k) for k in kws)} "
        f"(scope={payload['scope']}, scanned={payload['total_candidates']} sessions, "
        f"matched={payload['matched_sessions']})"
    )

    kw_parts = [
        f"{kw}: {info['sessions']} sessions ({info['total_hits']} hits)"
        for kw, info in payload["keyword_summary"].items()
    ]
    lines.append("Frequency : " + " | ".join(kw_parts))
    if len(kws) >= 2:
        lines.append(
            f"Overlap   : {payload['all_keywords_overlap_sessions']} sessions match ALL {len(kws)} keywords"
        )
        if payload["pair_overlaps"]:
            pair_str = ", ".join(
                f"({p['pair'][0]} + {p['pair'][1]}): {p['sessions']}"
                for p in payload["pair_overlaps"][:6]
            )
            lines.append(f"Pairs     : {pair_str}")
    lines.append("-" * 88)

    if not payload["results"]:
        lines.append("No matching sessions found.")
        return "\n".join(lines)

    for idx, r in enumerate(payload["results"], 1):
        freq_str = ", ".join(f"{k}:{v}" for k, v in r["keyword_counts"].items())
        overlap_tag = f"{r['matched_distinct']}/{r['total_keywords']} kw"
        co_tag = f" | co-occur chunks: {r['cooccur_chunks']}" if r["total_keywords"] >= 2 else ""
        title_tag = " | title-hit" if r["title_hits"] else ""
        lines.append(
            f"{idx:>2}. [{r['last_modified']}] {r['title']} "
            f"({r['step_count']} steps | {r['workspace']})"
        )
        lines.append(
            f"    UUID: {r['conversation_id']} | Match: {overlap_tag} | "
            f"Hits({r['total_hits']}): [{freq_str}]{co_tag}{title_tag}"
        )
        for sn in r["snippets"]:
            lines.append(f"    > ({sn['source']}) {sn['text']}")

    lines.append("-" * 88)
    lines.append(
        "Tip: Export clean dialogue via: "
        "uv run python .agents/skills/session-inspector/scripts/session_inspector.py <UUID> -e -"
    )
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Search Antigravity conversations by date range, keyword frequency, and multi-keyword overlap.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("keywords", nargs="*", help="One or more keywords to search (empty = list recent sessions)")
    parser.add_argument("-d", "--days", type=float, default=None, help="Limit to sessions modified within the last N days")
    parser.add_argument("--since", type=str, default=None, help="Start date (YYYY-MM-DD or ISO-8601)")
    parser.add_argument("--until", type=str, default=None, help="End date (YYYY-MM-DD or ISO-8601)")
    parser.add_argument("-w", "--workspace", type=str, default=None, help="Filter by workspace path substring (supports Korean folder names)")
    parser.add_argument("--scope", choices=["all", "user", "agent", "title"], default="all", help="Text scope to search (default: all)")
    parser.add_argument("--all", "--and", dest="all", action="store_true", help="Require ALL keywords to match in the same session")
    parser.add_argument("--min-match", type=int, default=1, help="Minimum distinct keywords required per session (default: 1)")
    parser.add_argument("--cooccur", action="store_true", help="Require 2+ keywords to co-occur within the same conversation chunk")
    parser.add_argument("--exclude", nargs="+", default=[], help="Exclude sessions containing any of these terms")
    parser.add_argument("--regex", action="store_true", help="Interpret keywords and --exclude as regular expressions")
    parser.add_argument("--sort", choices=["overlap", "freq", "recent"], default="overlap", help="Result sort order (default: overlap)")
    parser.add_argument("-n", "--limit", type=int, default=15, help="Maximum sessions to display (default: 15)")
    parser.add_argument("--snippets", type=int, default=2, help="Context snippets per session (default: 2, 0 to disable)")
    parser.add_argument("--include-subagents", action="store_true", help="Include subagent sessions (default: top-level only)")
    parser.add_argument("--brain-fallback", action="store_true", help="Also scan brain/ JSONL for sessions without FTS body chunks")
    parser.add_argument("--json", action="store_true", help="Output structured JSON")

    args = parser.parse_args()
    payload = query_sessions(args)
    if args.json:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        print(render_text(payload))


if __name__ == "__main__":
    main()
