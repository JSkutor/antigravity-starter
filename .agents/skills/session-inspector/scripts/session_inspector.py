#!/usr/bin/env python3
"""
Session Inspector (Cross-Platform: Windows & macOS)
Antigravity Conversation Dialogue Exporter & Session Diagnostics.
"""

import argparse
import json
import os
import re
import sqlite3
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

ANTIGRAVITY_DIR = Path.home() / ".gemini" / "antigravity"
BRAIN_DIR = ANTIGRAVITY_DIR / "brain"
SUMMARIES_DB = ANTIGRAVITY_DIR / "conversation_summaries.db"
UUID_RE = re.compile(r"([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})", re.IGNORECASE)


def open_readonly_db(db_path: Path) -> sqlite3.Connection | None:
    if not db_path.exists():
        return None
    uri = f"{db_path.resolve().as_uri()}?mode=ro"
    conn = sqlite3.connect(uri, uri=True, timeout=3.0)
    conn.row_factory = sqlite3.Row
    return conn


def resolve_conversation_path(target: str | None = None) -> tuple[str, Path]:
    """Resolve conversation UUID and transcript path."""
    if target and Path(target).is_file():
        p = Path(target).resolve()
        m = UUID_RE.search(str(p))
        conv_id = m.group(1) if m else p.parent.parent.name
        return conv_id, p

    if not target or not target.strip():
        if not BRAIN_DIR.exists():
            print(f"Error: Brain directory not found at {BRAIN_DIR}", file=sys.stderr)
            sys.exit(1)
        subdirs = [
            d
            for d in BRAIN_DIR.iterdir()
            if d.is_dir()
            and not d.name.startswith(".")
            and (
                (d / ".system_generated" / "logs" / "transcript.jsonl").exists()
                or (d / ".system_generated" / "logs" / "transcript_full.jsonl").exists()
            )
        ]
        if not subdirs:
            print("Error: No conversations with transcript logs found.", file=sys.stderr)
            sys.exit(1)
        def transcript_mtime(d: Path) -> float:
            logs = d / ".system_generated" / "logs"
            mtimes = [
                p.stat().st_mtime
                for p in (logs / "transcript_full.jsonl", logs / "transcript.jsonl")
                if p.is_file()
            ]
            return max(mtimes) if mtimes else d.stat().st_mtime

        latest_dir = max(subdirs, key=transcript_mtime)
        conv_id = latest_dir.name
    else:
        m = UUID_RE.search(target)
        conv_id = m.group(1) if m else target.strip().rstrip("/\\")

    logs_dir = BRAIN_DIR / conv_id / ".system_generated" / "logs"
    full_path = logs_dir / "transcript_full.jsonl"
    compact_path = logs_dir / "transcript.jsonl"

    if full_path.exists() and full_path.stat().st_size > 0:
        return conv_id, full_path
    if compact_path.exists():
        return conv_id, compact_path

    print(f"Error: Transcript log not found for conversation '{conv_id}' in {BRAIN_DIR}", file=sys.stderr)
    sys.exit(1)


def extract_user_text(content: str) -> str:
    match = re.search(r"<USER_REQUEST>\s*(.*?)\s*</USER_REQUEST>", content, re.DOTALL)
    return match.group(1).strip() if match else content.strip()


def get_session_metadata(conv_id: str) -> dict:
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


def export_markdown_from_fts(conv_id: str, output_path: str) -> str | None:
    conn = open_readonly_db(SUMMARIES_DB)
    if not conn:
        return None
    try:
        rows = conn.execute(
            """
            SELECT chunk_index, chunk_first_step, chunk_last_step, user_body, agent_body
            FROM conversations_fts
            WHERE conversation_id = ? AND chunk_index >= 0
            ORDER BY chunk_index
            """,
            (conv_id,),
        ).fetchall()
    except Exception:
        return None
    finally:
        conn.close()

    if not rows:
        return None

    meta = get_session_metadata(conv_id)
    title = meta.get("title") or conv_id
    to_stdout = output_path == "-"
    if not to_stdout:
        out_file = Path(output_path).resolve()
        out_file.parent.mkdir(parents=True, exist_ok=True)
        out = out_file.open("w", encoding="utf-8")
    else:
        out = sys.stdout

    try:
        out.write(f"# Conversation Transcript: {title}\n\n")
        out.write(f"> **Conversation ID**: `{conv_id}`  \n")
        out.write("> **Source**: `conversations_fts` (archived fallback)\n\n---\n\n")
        for r in rows:
            out.write(f"### Chunk {r['chunk_index']} (Steps {r['chunk_first_step']}-{r['chunk_last_step']})\n\n")
            if r["user_body"]:
                out.write(f"## User\n\n{r['user_body'].strip()}\n\n")
            if r["agent_body"]:
                out.write(f"## Agent\n\n{r['agent_body'].strip()}\n\n")
            out.write("---\n\n")
    finally:
        if not to_stdout:
            out.close()

    return "stdout" if to_stdout else str(Path(output_path).resolve())


def export_markdown_dialogue(
    conv_id: str,
    transcript_path: Path,
    output_path: str,
    include_thinking: bool,
    include_tools: bool,
    full: bool,
) -> str:
    if full:
        include_thinking = True
        include_tools = True

    to_stdout = output_path == "-"
    if not to_stdout:
        out_file = Path(output_path).resolve()
        out_file.parent.mkdir(parents=True, exist_ok=True)
        out = out_file.open("w", encoding="utf-8")
    else:
        out = sys.stdout

    meta = get_session_metadata(conv_id)
    title = meta.get("title")
    header_title = f"{title} (`{conv_id}`)" if title else f"`{conv_id}`"

    try:
        with transcript_path.open("r", encoding="utf-8", errors="replace") as f:
            mode_label = (
                "Full (Tools & Thinking)"
                if full
                else ("With Tools" if include_tools else ("With Thinking" if include_thinking else "Clean Dialogue"))
            )
            out.write(f"# Conversation Transcript: {header_title}\n\n")
            if meta.get("last_modified_time"):
                out.write(f"> **Last Modified (UTC)**: {meta['last_modified_time']}  \n")
            out.write(f"> **Export Mode**: {mode_label}\n\n---\n\n")

            for line in f:
                if not line.strip():
                    continue
                try:
                    data = json.loads(line)
                except Exception:
                    continue

                source = data.get("source", "UNKNOWN")
                msg_type = data.get("type", "")
                content = data.get("content", "")
                step_index = data.get("step_index", "")

                if source == "USER_EXPLICIT" or msg_type == "USER_INPUT":
                    user_msg = extract_user_text(content)
                    if user_msg:
                        out.write(f"## User\n\n{user_msg}\n\n---\n\n")

                elif source == "MODEL" and msg_type == "PLANNER_RESPONSE":
                    thinking = data.get("thinking", "")
                    tool_calls = data.get("tool_calls", [])
                    agent_text = content.strip() if content else ""

                    if not include_thinking and not include_tools and not agent_text:
                        continue

                    step_str = f" (Step {step_index})" if (include_thinking or include_tools) else ""
                    out.write(f"## Agent{step_str}\n\n")

                    if include_thinking and thinking:
                        out.write(f"<details>\n<summary>Thinking</summary>\n\n{thinking}\n\n</details>\n\n")

                    if agent_text:
                        out.write(f"{agent_text}\n\n")

                    if include_tools and tool_calls:
                        out.write("### Tool Calls:\n")
                        for tc in tool_calls:
                            name = tc.get("name", "unknown_tool")
                            args = tc.get("args", {})
                            out.write(f"- `{name}`: `{json.dumps(args, ensure_ascii=False)}`\n")
                        out.write("\n")

                    out.write("---\n\n")

                elif include_tools and source == "MODEL" and msg_type != "PLANNER_RESPONSE":
                    out.write(f"### Tool Response: `{msg_type}` (Step {step_index})\n\n")
                    display_content = content[:2000] + ("\n...[Truncated]" if len(content) > 2000 else "")
                    fence = "````" if "```" in display_content else "```"
                    out.write(f"{fence}text\n{display_content}\n{fence}\n\n---\n\n")
    finally:
        if not to_stdout:
            out.close()

    return "stdout" if to_stdout else str(Path(output_path).resolve())


def parse_summary(transcript_path: Path) -> dict:
    steps = 0
    checkpoints = 0
    start_time = None
    last_time = None
    user_requests: list[str] = []
    tool_counts: Counter[str] = Counter()
    failed_commands = 0

    with transcript_path.open("r", encoding="utf-8", errors="replace") as f:
        for line in f:
            if not line.strip():
                continue
            try:
                d = json.loads(line)
            except Exception:
                continue
            steps += 1
            created = d.get("created_at")
            if created:
                start_time = start_time or created
                last_time = created
            stype = d.get("type", "")
            if stype == "CHECKPOINT":
                checkpoints += 1
            elif stype == "USER_INPUT" or d.get("source") == "USER_EXPLICIT":
                cleaned = extract_user_text(d.get("content", ""))
                if cleaned:
                    user_requests.append(cleaned)
            elif stype == "PLANNER_RESPONSE":
                for call in d.get("tool_calls", []):
                    tool_counts[call.get("name", "unknown")] += 1
            elif stype == "GENERIC":
                c_text = str(d.get("content", ""))
                if re.search(r"exited with code ([1-9]\d*)", c_text):
                    failed_commands += 1

    elapsed = 0
    if start_time and last_time:
        try:
            t0 = datetime.fromisoformat(start_time.replace("Z", "+00:00"))
            t1 = datetime.fromisoformat(last_time.replace("Z", "+00:00"))
            elapsed = max(0, int((t1 - t0).total_seconds()))
        except Exception:
            elapsed = 0

    return {
        "steps": steps,
        "checkpoints": checkpoints,
        "elapsed_seconds": elapsed,
        "user_prompts": len(user_requests),
        "last_user_request": user_requests[-1][:180] if user_requests else "",
        "failed_commands": failed_commands,
        "top_tools": dict(tool_counts.most_common(8)),
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Export clean Markdown dialogue or summarize an Antigravity conversation."
    )
    parser.add_argument("conversation_id", nargs="?", default=None, help="Conversation UUID or path (omit for latest)")
    parser.add_argument("-e", "--export", nargs="?", const="default", default=None, help="Export dialogue as Markdown ('-' for stdout)")
    parser.add_argument("--thinking", action="store_true", help="Include thinking blocks in export")
    parser.add_argument("--tools", action="store_true", help="Include tool calls and outputs in export")
    parser.add_argument("--full", action="store_true", help="Include both thinking and tool calls in export")
    parser.add_argument("-j", "--json", action="store_true", help="Output summary as JSON")
    args = parser.parse_args()

    if args.export:
        try:
            conv_id, transcript_path = resolve_conversation_path(args.conversation_id)
        except SystemExit:
            m = UUID_RE.search(args.conversation_id or "")
            if not m:
                raise
            cid = m.group(1)
            out_path = "-" if args.export == "-" else (
                str(Path.cwd() / "output" / f"session_{cid}.md") if args.export == "default" else args.export
            )
            saved = export_markdown_from_fts(cid, out_path)
            if not saved:
                raise
            if saved != "stdout":
                print(f"Exported archived transcript (FTS fallback) to: {saved}")
            return

        out_path = "-" if args.export == "-" else (
            str(Path.cwd() / "output" / f"session_{conv_id}.md") if args.export == "default" else args.export
        )
        saved = export_markdown_dialogue(
            conv_id=conv_id,
            transcript_path=transcript_path,
            output_path=out_path,
            include_thinking=args.thinking,
            include_tools=args.tools,
            full=args.full,
        )
        if saved != "stdout":
            print(f"Exported transcript to: {saved}")
        return

    conv_id, transcript_path = resolve_conversation_path(args.conversation_id)
    summary = parse_summary(transcript_path)
    meta = get_session_metadata(conv_id)
    summary["conversation_id"] = conv_id
    summary["title"] = meta.get("title") or "(untitled)"

    if args.json:
        print(json.dumps(summary, indent=2, ensure_ascii=False))
        return

    print(f"Session Summary: {summary['title']} ({conv_id})")
    print("-" * 72)
    print(f"  Steps          : {summary['steps']} (Checkpoints: {summary['checkpoints']})")
    print(f"  Elapsed        : {summary['elapsed_seconds']}s")
    print(f"  User Prompts   : {summary['user_prompts']}")
    print(f"  Failed Commands: {summary['failed_commands']}")
    if summary["top_tools"]:
        tools_str = ", ".join(f"{k}({v})" for k, v in summary["top_tools"].items())
        print(f"  Top Tools      : {tools_str}")
    if summary["last_user_request"]:
        print(f"  Latest Prompt  : {summary['last_user_request']}")


if __name__ == "__main__":
    main()
