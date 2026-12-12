#!/usr/bin/env python3
"""
Antigravity Starter Kit — Help & KakaoTalk Handoff Report Generator

Builds a single self-contained Korean Markdown report combining:
  1. Agent-authored executive summary (goal, problem, attempts, requested action for Junseo)
  2. Verbatim failed command / error excerpts from the active Antigravity session
  3. Sanitized local PC environment snapshot from .local_env.json
  4. Safe workspace file inventory (paths & sizes only, never contents)
  5. Verbatim conversation transcript (User + Agent dialogue, with secret redaction)

Zero third-party dependencies (Python 3 stdlib only; works on Windows & macOS).
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parents[4]
PROFILE_PATH = ROOT / ".local_env.json"
ANTIGRAVITY_DIR = Path.home() / ".gemini" / "antigravity"
BRAIN_DIR = ANTIGRAVITY_DIR / "brain"
SUMMARIES_DB = ANTIGRAVITY_DIR / "conversation_summaries.db"
UUID_RE = re.compile(r"([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})", re.IGNORECASE)

# Basic secret-pattern redaction so tokens/keys never leak into shared Markdown files
SECRET_PATTERNS = [
    (re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b"), "[REDACTED_API_KEY]"),
    (re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"), "[REDACTED_GH_TOKEN]"),
    (re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b"), "[REDACTED_GH_TOKEN]"),
    (re.compile(r"\bAIza[0-9A-Za-z_-]{30,}\b"), "[REDACTED_GOOGLE_KEY]"),
    (re.compile(r"(?i)(Bearer\s+)[A-Za-z0-9._-]{20,}"), r"\1[REDACTED_TOKEN]"),
    (re.compile(r"(?i)((?:api[_-]?key|token|secret|password)\s*[:=]\s*['\"]?)([^\s'\"`]{12,})"), r"\1[REDACTED]"),
]


def redact_secrets(text: str) -> str:
    out = text
    for pat, repl in SECRET_PATTERNS:
        out = pat.sub(repl, out)
    return out


def open_readonly_db(db_path: Path) -> sqlite3.Connection | None:
    if not db_path.exists():
        return None
    try:
        uri = f"{db_path.resolve().as_uri()}?mode=ro"
        conn = sqlite3.connect(uri, uri=True, timeout=3.0)
        conn.row_factory = sqlite3.Row
        return conn
    except Exception:
        return None


def get_top_level_session_ids() -> set[str]:
    conn = open_readonly_db(SUMMARIES_DB)
    if not conn:
        return set()
    try:
        rows = conn.execute(
            "SELECT conversation_id FROM conversation_summaries WHERE nesting_depth = 0"
        ).fetchall()
        return {str(r["conversation_id"]) for r in rows}
    except Exception:
        return set()
    finally:
        conn.close()


def get_session_metadata(conv_id: str) -> dict[str, Any]:
    conn = open_readonly_db(SUMMARIES_DB)
    if not conn:
        return {}
    try:
        row = conn.execute(
            "SELECT title, last_modified_time, workspace_uris, step_count "
            "FROM conversation_summaries WHERE conversation_id = ?",
            (conv_id,),
        ).fetchone()
        return dict(row) if row else {}
    except Exception:
        return {}
    finally:
        conn.close()


def resolve_transcript(target_session: str | None) -> tuple[str | None, Path | None]:
    """Find the target or most recently updated top-level conversation transcript."""
    if target_session:
        p = Path(target_session)
        if p.is_file():
            m = UUID_RE.search(str(p))
            return (m.group(1) if m else p.parent.parent.name), p.resolve()
        m = UUID_RE.search(target_session)
        conv_id = m.group(1) if m else target_session.strip().rstrip("/\\")
        logs = BRAIN_DIR / conv_id / ".system_generated" / "logs"
        for name in ("transcript_full.jsonl", "transcript.jsonl"):
            cand = logs / name
            if cand.exists() and cand.stat().st_size > 0:
                return conv_id, cand
        return conv_id, None

    if not BRAIN_DIR.exists():
        return None, None

    top_level = get_top_level_session_ids()
    candidates: list[tuple[float, str, Path]] = []
    for d in BRAIN_DIR.iterdir():
        if not d.is_dir() or d.name.startswith("."):
            continue
        logs = d / ".system_generated" / "logs"
        full_p = logs / "transcript_full.jsonl"
        compact_p = logs / "transcript.jsonl"
        chosen = full_p if (full_p.exists() and full_p.stat().st_size > 0) else (compact_p if compact_p.exists() else None)
        if not chosen:
            continue
        mtime = max(
            p.stat().st_mtime for p in (full_p, compact_p) if p.exists()
        )
        candidates.append((mtime, d.name, chosen))

    if not candidates:
        return None, None

    # Prefer top-level user conversations over nested subagent directories
    top_candidates = [c for c in candidates if c[1] in top_level] if top_level else []
    pool = top_candidates or candidates
    pool.sort(key=lambda item: item[0], reverse=True)
    _, best_id, best_path = pool[0]
    return best_id, best_path


def extract_user_text(content: str) -> str:
    m = re.search(r"<USER_REQUEST>\s*(.*?)\s*</USER_REQUEST>", content, re.DOTALL)
    return m.group(1).strip() if m else content.strip()


def extract_transcript_and_errors(
    conv_id: str | None,
    transcript_path: Path | None,
    include_tools: bool = False,
) -> tuple[str, list[str]]:
    """Extract verbatim Markdown dialogue and any failed command/tool error snippets."""
    errors: list[str] = []

    if transcript_path and transcript_path.exists():
        lines_out: list[str] = []
        with transcript_path.open("r", encoding="utf-8", errors="replace") as f:
            for raw_line in f:
                if not raw_line.strip():
                    continue
                try:
                    data = json.loads(raw_line)
                except Exception:
                    continue

                source = data.get("source", "UNKNOWN")
                msg_type = data.get("type", "")
                content = str(data.get("content", "") or "")
                step_idx = data.get("step_index", "")

                if source == "USER_EXPLICIT" or msg_type == "USER_INPUT":
                    user_msg = extract_user_text(content)
                    if user_msg:
                        lines_out.append(f"### 사용자\n\n{redact_secrets(user_msg)}\n")
                elif source == "MODEL" and msg_type == "PLANNER_RESPONSE":
                    agent_text = content.strip()
                    tool_calls = data.get("tool_calls", [])
                    if not agent_text and not (include_tools and tool_calls):
                        continue
                    part: list[str] = [f"### 에이전트{f' (Step {step_idx})' if include_tools else ''}\n"]
                    if agent_text:
                        part.append(f"{redact_secrets(agent_text)}\n")
                    if include_tools and tool_calls:
                        part.append("**Tool Calls:**")
                        for tc in tool_calls:
                            tname = tc.get("name", "unknown")
                            targs = redact_secrets(json.dumps(tc.get("args", {}), ensure_ascii=False))
                            if len(targs) > 400:
                                targs = targs[:400] + "...[truncated]"
                            part.append(f"- `{tname}`: `{targs}`")
                        part.append("")
                    lines_out.append("\n".join(part))
                elif source == "MODEL" and msg_type != "PLANNER_RESPONSE":
                    # Capture failed commands or tracebacks into the concise error list
                    if (
                        re.search(r"exited with code [1-9]\d*", content)
                        or "Traceback (most recent call last):" in content
                        or "Error:" in content[:300]
                    ):
                        snippet = redact_secrets(content.strip())
                        if len(snippet) > 900:
                            snippet = snippet[:900] + "\n...[truncated]"
                        errors.append(f"Step {step_idx} (`{msg_type}`):\n```text\n{snippet}\n```")

                    if include_tools:
                        display = redact_secrets(content[:1500] + ("\n...[truncated]" if len(content) > 1500 else ""))
                        fence = "````" if "```" in display else "```"
                        lines_out.append(f"#### Tool Output (`{msg_type}`, Step {step_idx})\n\n{fence}text\n{display}\n{fence}\n")

        if lines_out:
            return "\n---\n\n".join(lines_out), errors[-8:]

    # Fallback: FTS index in conversation_summaries.db
    if conv_id:
        conn = open_readonly_db(SUMMARIES_DB)
        if conn:
            try:
                rows = conn.execute(
                    """
                    SELECT chunk_index, user_body, agent_body
                    FROM conversations_fts
                    WHERE conversation_id = ? AND chunk_index >= 0
                    ORDER BY chunk_index
                    """,
                    (conv_id,),
                ).fetchall()
                chunks: list[str] = []
                for r in rows:
                    if r["user_body"]:
                        chunks.append(f"### 사용자\n\n{redact_secrets(str(r['user_body']).strip())}\n")
                    if r["agent_body"]:
                        chunks.append(f"### 에이전트\n\n{redact_secrets(str(r['agent_body']).strip())}\n")
                if chunks:
                    return "\n---\n\n".join(chunks), errors
            except Exception:
                pass
            finally:
                conn.close()

    return "_대화 로그 파일을 찾지 못했습니다 (Antigravity 세션 DB 또는 brain 로그 접근 확인 필요)._", errors


def load_sanitized_env() -> dict[str, Any]:
    if not PROFILE_PATH.exists():
        return {"status": ".local_env.json 없음 (init 미실행)"}
    try:
        raw = json.loads(PROFILE_PATH.read_text(encoding="utf-8"))
    except Exception as exc:
        return {"status": f".local_env.json 읽기 실패: {exc}"}

    keep_keys = [
        "generated_at_utc",
        "os",
        "platform",
        "python",
        "is_onedrive",
        "uv_on_path",
        "korean_font_name",
        "utf8_io_ok",
        "core_packages",
        "optional_groups",
        "skill_readiness",
        "warnings",
        "all_core_ok",
    ]
    return {k: raw[k] for k in keep_keys if k in raw}


def list_workspace_files(max_per_dir: int = 20) -> list[str]:
    """List filenames and sizes inside personal folders (never reading file contents)."""
    items: list[str] = []
    for folder in ("input", "output", "apps", "extensions"):
        base = ROOT / folder
        if not base.is_dir():
            continue
        files = sorted(
            (p for p in base.rglob("*") if p.is_file() and not p.name.startswith(".") and "__pycache__" not in p.parts),
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )
        if not files:
            continue
        items.append(f"- **`{folder}/`** ({len(files)}개 파일)")
        for f in files[:max_per_dir]:
            rel = f.relative_to(ROOT).as_posix()
            size_kb = max(0.1, f.stat().st_size / 1024.0)
            items.append(f"  - `{rel}` ({size_kb:.1f} KB)")
        if len(files) > max_per_dir:
            items.append(f"  - ... 외 {len(files) - max_per_dir}개")
    return items


def sanitize_slug(raw: str) -> str:
    cleaned = re.sub(r"[^\w\-가-힣]+", "-", raw.strip(), flags=re.UNICODE).strip("-")
    return cleaned[:40] if cleaned else "request"


def safe_non_overwriting_copy(src: Path, dest_dir: Path) -> Path:
    dest_dir.mkdir(parents=True, exist_ok=True)
    target = dest_dir / src.name
    if not target.exists():
        shutil.copy2(src, target)
        return target
    stem, suffix = src.stem, src.suffix
    for i in range(2, 100):
        cand = dest_dir / f"{stem}_{i}{suffix}"
        if not cand.exists():
            shutil.copy2(src, cand)
            return cand
    raise RuntimeError(f"Could not find an unused filename in {dest_dir}")


def resolve_desktop_dir() -> Path:
    """Resolve Desktop directory via .local_env.json, Windows Registry (OneDrive-safe), or ~/Desktop."""
    if PROFILE_PATH.exists():
        try:
            prof = json.loads(PROFILE_PATH.read_text(encoding="utf-8"))
            if prof.get("desktop_dir") and Path(prof["desktop_dir"]).is_dir():
                return Path(prof["desktop_dir"])
        except Exception:
            pass
    if sys.platform == "win32":
        try:
            import winreg

            with winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders",
            ) as k:
                raw, _ = winreg.QueryValueEx(k, "Desktop")
                expanded = os.path.expandvars(str(raw))
                if expanded and Path(expanded).exists():
                    return Path(expanded).resolve()
        except Exception:
            pass
    return Path.home() / "Desktop"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate a Korean Markdown handoff report (summary + errors + env + verbatim transcript) for KakaoTalk."
    )
    parser.add_argument("--summary-file", default=None, help="Path to JSON file with summary fields")
    parser.add_argument("--session", default=None, help="Target conversation UUID (omit to auto-detect latest)")
    parser.add_argument("--slug", default=None, help="Short filename slug (or set 'slug' inside summary JSON)")
    parser.add_argument("--include-tools", action="store_true", help="Include tool calls and outputs in transcript")
    parser.add_argument("--copy-desktop", action="store_true", help="Also save a non-overwriting copy on Desktop")
    parser.add_argument("--cleanup-summary", action="store_true", help="Remove --summary-file after successful export")
    parser.add_argument("--out", default=None, help="Explicit output .md path (default: output/help/help_<ts>_<slug>.md)")
    args = parser.parse_args()

    summary: dict[str, Any] = {}
    summary_path: Path | None = None
    if args.summary_file:
        summary_path = Path(args.summary_file).expanduser().resolve()
        summary = json.loads(summary_path.read_text(encoding="utf-8"))

    conv_id, transcript_path = resolve_transcript(args.session)
    meta = get_session_metadata(conv_id) if conv_id else {}
    transcript_md, error_logs = extract_transcript_and_errors(conv_id, transcript_path, include_tools=args.include_tools)
    env_snapshot = load_sanitized_env()
    ws_files = list_workspace_files()

    now_local = datetime.now()
    ts_display = now_local.strftime("%Y-%m-%d %H:%M")
    ts_file = now_local.strftime("%Y%m%d_%H%M")
    slug = sanitize_slug(args.slug or str(summary.get("slug") or "request"))

    title = str(summary.get("title") or meta.get("title") or "도움 요청 정리").strip()
    category = str(summary.get("category") or "도움 요청").strip()
    user_goal = str(summary.get("user_goal") or "(요약 미입력)").strip()
    problem_summary = str(summary.get("problem_summary") or "(문제 내용 미입력)").strip()
    attempts = summary.get("attempts_and_errors") or []
    requested_action = str(summary.get("requested_action_for_junseo") or "(준서에게 바라는 조치 미입력)").strip()
    related_paths = summary.get("related_paths") or []

    out_path = Path(args.out).expanduser().resolve() if args.out else (ROOT / "output" / "help" / f"help_{ts_file}_{slug}.md")
    out_path.parent.mkdir(parents=True, exist_ok=True)

    sections: list[str] = [
        f"# 준서에게 도움 요청 — {title}",
        "",
        f"- **작성 시각**: {ts_display}",
        f"- **분류**: {category}",
        f"- **세션 ID**: `{conv_id or '미확인'}`",
        f"- **세션 제목**: {meta.get('title') or '(제목 없음)'}",
        "",
        "---",
        "",
        "## 1. 한눈에 보는 요약",
        "",
        f"### 원래 하려던 일",
        user_goal,
        "",
        f"### 막힌 부분 / 문제 상황",
        problem_summary,
        "",
        f"### 준서에게 부탁하고 싶은 조치",
        requested_action,
        "",
    ]

    if attempts:
        sections.append("### 시도해 본 내용 및 확인된 원인")
        for item in attempts:
            sections.append(f"- {redact_secrets(str(item))}")
        sections.append("")

    if related_paths:
        sections.append("### 관련 파일 경로 (내용 미포함)")
        for rp in related_paths:
            sections.append(f"- `{rp}`")
        sections.append("")

    if error_logs:
        sections.extend([
            "---",
            "",
            "## 2. 세션 중 발생한 실제 오류 로그 (최근 최대 8건)",
            "",
        ])
        for err in error_logs:
            sections.append(err)
            sections.append("")

    sections.extend([
        "---",
        "",
        "## 3. PC 환경 요약 (`.local_env.json` 비민감 항목)",
        "",
        "```json",
        json.dumps(env_snapshot, indent=2, ensure_ascii=False),
        "```",
        "",
    ])

    if ws_files:
        sections.extend([
            "### 워크스페이스 파일 목록 (경로·크기만)",
            *ws_files,
            "",
        ])

    sections.extend([
        "---",
        "",
        "## 4. 현재 대화 세션 원문 그대로",
        "",
        transcript_md,
        "",
    ])

    final_text = "\n".join(sections)
    out_path.write_text(final_text, encoding="utf-8")

    desktop_copy: Path | None = None
    if args.copy_desktop:
        desktop_copy = safe_non_overwriting_copy(out_path, resolve_desktop_dir())

    if args.cleanup_summary and summary_path and summary_path.is_file():
        try:
            summary_path.unlink(missing_ok=True)
        except OSError:
            pass

    result = {
        "ok": True,
        "output_path": str(out_path),
        "size_bytes": out_path.stat().st_size,
        "desktop_copy": str(desktop_copy) if desktop_copy else None,
        "session_id": conv_id,
        "error_snippets_captured": len(error_logs),
    }
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
