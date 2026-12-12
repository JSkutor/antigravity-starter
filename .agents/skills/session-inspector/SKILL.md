---
name: session-inspector
description: "Search past Antigravity conversations by date range, keyword frequency, and multi-keyword overlap, and export clean Markdown dialogue context (without tool/thinking noise). Works cross-platform on Windows and macOS."
---

# Session Inspector: Past Conversation Search & Clean Context Loader

Use this skill whenever the user asks to find, recall, summarize, or continue a past Antigravity conversation (for example: "find the chat from last week about Excel", "load yesterday's crawler conversation", or "list my recent chats").

---

## Read-Only Database Safety Invariant

`%USERPROFILE%\.gemini\antigravity\conversation_summaries.db` (Windows) / `~/.gemini/antigravity/conversation_summaries.db` (macOS) is a live SQLite database managed by Antigravity.
- ALWAYS access it in strictly **read-only** URI mode (`?mode=ro`).
- NEVER run `INSERT`, `UPDATE`, `DELETE`, `VACUUM`, or schema modifications against Antigravity's internal databases.

---

## Track 1: Search & Discover Past Conversations (`session_search.py`)

Script path: `.agents/skills/session-inspector/scripts/session_search.py`

### Common Commands

```bash
# 1. List recent conversations from the last 7 days
uv run python .agents/skills/session-inspector/scripts/session_search.py --days 7

# 2. Multi-keyword search ranked by keyword overlap -> co-occurrence -> frequency
uv run python .agents/skills/session-inspector/scripts/session_search.py excel invoice --days 14

# 3. Strict AND overlap (all keywords must appear in the same conversation)
uv run python .agents/skills/session-inspector/scripts/session_search.py crawler playwright --days 30 --all

# 4. Filter by exact date range or user messages only
uv run python .agents/skills/session-inspector/scripts/session_search.py "schedule" --since 2026-11-01 --until 2026-11-30 --scope user

# 5. Structured JSON output for programmatic inspection
uv run python .agents/skills/session-inspector/scripts/session_search.py extension popup --days 14 --json
```

### Key Options

| Flag | Description |
| :--- | :--- |
| `keywords...` | Zero or more case-insensitive substring terms (works with Korean and English). Empty lists recent sessions. |
| `-d, --days N` | Limit to sessions modified within the last `N` days. |
| `--since` / `--until` | Inclusive local date bounds (`YYYY-MM-DD`). |
| `-w, --workspace STR` | Filter by workspace folder name substring. |
| `--scope` | `all` (default), `user`, `agent`, or `title`. |
| `--all` (`--and`) | Require every keyword to appear in the session. |
| `--min-match K` | Require at least `K` distinct keywords to match. |
| `--cooccur` | Require 2+ keywords to co-occur in the same dialogue chunk. |
| `--exclude TERM...` | Exclude sessions containing any excluded term. |
| `--sort` | `overlap` (default), `freq`, or `recent`. |
| `-n, --limit N` | Maximum sessions to display (default: `15`). |
| `--include-subagents` | Include nested subagent conversations (excluded by default). |

---

## Track 2: Load Clean Dialogue Context (`session_inspector.py`)

Script path: `.agents/skills/session-inspector/scripts/session_inspector.py`

Always prefer this clean exporter over reading raw `transcript.jsonl` directly, because raw logs contain massive tool payloads and internal thinking blocks that clutter context.

```bash
# Export pure User + Agent Markdown directly to stdout (best for short/medium sessions)
uv run python .agents/skills/session-inspector/scripts/session_inspector.py <UUID> -e -

# Export pure User + Agent Markdown to a file (best for long sessions)
uv run python .agents/skills/session-inspector/scripts/session_inspector.py <UUID> -e output/session_<UUID>.md

# Include tool calls or thinking blocks if debugging what happened
uv run python .agents/skills/session-inspector/scripts/session_inspector.py <UUID> -e - --tools
uv run python .agents/skills/session-inspector/scripts/session_inspector.py <UUID> -e - --full

# Session health / step summary
uv run python .agents/skills/session-inspector/scripts/session_inspector.py <UUID>
```

> **Archived Fallback**: If a session's `brain/<uuid>/` transcript has been archived or removed from disk, `-e` automatically falls back to reconstructing the dialogue from `conversations_fts` inside `conversation_summaries.db`.

---

## Plain-Korean User Presentation Rule (No Raw Telemetry!)

NEVER paste raw `session_search.py` terminal output (`UUID:`, `steps`, `Match: 1/2 kw`, `co-occur chunks`, `Tip: uv run python ...`) directly to a non-developer user. Summarize matching past conversations cleanly in natural Korean:
- **날짜 · 대화 제목** + 1~2줄 핵심 내용 요약
- Ask naturally which conversation they want to bring in or continue (or load the obvious best match directly).
