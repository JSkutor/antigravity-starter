---
name: help
description: >-
  Generates a clean, ready-to-share Korean Markdown handoff report (summary, problem diagnosis,
  failed command logs, sanitized PC environment snapshot, and verbatim current conversation transcript)
  saved to output/help/ (and optionally copied to Desktop) so the user can send it directly to Junseo
  via KakaoTalk whenever stuck, hitting errors, or requesting a new feature/skill.
---

# Help: KakaoTalk Handoff Report Builder (for Junseo)

Use this skill whenever the user says they want to send a problem, request, or conversation to Junseo (e.g., "준서한테 보낼 내용 정리해줘", "이거 안 되는데 준서한테 물어보게 파일 만들어줘", "도움 요청 정리해줘"), or when a task hits a persistent blocker after 3 retries.

This skill NEVER pushes personal data to GitHub. Instead, it builds a single self-contained `.md` file that the user can drop straight into KakaoTalk.

---

## Script Path

```text
.agents/skills/help/scripts/export_help_report.py
```

---

## Procedure

### Step 1: Write a Structured Korean Summary JSON

Write a clean JSON summary file into `output/help/_summary_tmp.json` (never pass multiline Korean text inline on the Windows command line) with these fields:

```json
{
  "slug": "short-ascii-slug (optional, e.g. smartstore-excel)",
  "title": "짧고 명확한 요청 제목 (예: 네이버 스마트스토어 정산 엑셀 자동 정리 요청)",
  "category": "오류 해결 | 새 기능/스킬 요청 | 환경/설정 문제 | 사용법 문의",
  "user_goal": "사용자가 원래 하려고 했던 일을 쉬운 한국어 1~3문장으로 요약",
  "problem_summary": "어디서 막혔는지, 어떤 점이 안 되거나 불편했는지 명확히 정리",
  "attempts_and_errors": [
    "시도한 방법 1과 결과 (개발자가 바로 이해할 핵심 원인/에러 포함)",
    "시도한 방법 2와 결과"
  ],
  "requested_action_for_junseo": "준서에게 바라는 조치 (예: 새 스킬 추가, 기존 스킬 수정, 특정 라이브러리/권한 세팅 안내 등)",
  "related_paths": [
    "output/some-task/example.xlsx"
  ]
}
```

**Privacy Rule**:
- NEVER copy personal secrets, passwords, resident registration numbers, bank/card numbers, API keys, or raw contents of private documents into the JSON summary. Reference file paths only if relevant.

### Step 2: Build the Complete Handoff Markdown File

Run `export_help_report.py` via `uv run python` as a **single-line command** (passing the current conversation UUID if known, or omitting `--session` to auto-detect the active conversation; pass `--cleanup-summary` so Python unlinks `_summary_tmp.json` safely on Windows without needing shell delete commands):

```bash
uv run python .agents/skills/help/scripts/export_help_report.py --summary-file output/help/_summary_tmp.json --slug "<short-ascii-slug>" --cleanup-summary
```

Useful flags:
- `--session <uuid>`: Explicitly target a specific conversation UUID (recommended when you know the active conversation ID).
- `--include-tools`: Also include full tool-call arguments and truncated outputs inside the transcript section (useful when debugging complex script/environment failures; by default, clean User + Agent dialogue plus a compact "Failed Commands & Errors" section are included so the file stays readable on mobile KakaoTalk).
- `--copy-desktop`: Also copy the generated `.md` file to the user's Desktop (resolving Windows OneDrive Desktop redirection automatically and using a non-overwriting filename) if the user asks to put it on the Desktop for easy KakaoTalk drag-and-drop.
- `--cleanup-summary`: Automatically deletes the temporary `output/help/_summary_tmp.json` file once the report is safely written.

The script automatically:
1. Embeds your Korean executive summary at the top.
2. Appends a compact **Failed Commands / Error Log** extracted verbatim from the session transcript (if any errors occurred).
3. Appends a sanitized **PC Environment Snapshot** from `.local_env.json` (OS, Python/`uv`, OneDrive status, Korean font, browsers, skill readiness).
4. Appends a safe **Workspace File List** (filenames & sizes only, zero file content).
5. Appends the **Verbatim Current Conversation Transcript** (`User` + `Agent` turns, with automatic secret-pattern redaction).
6. Saves the file to `output/help/help_YYYYMMDD_HHMM_<slug>.md`.

### Step 3: Present Plain-Korean Delivery Instructions + Copyable KakaoTalk Intro

Reply in friendly, plain Korean with:
1. Clickable `file://` link to the generated `.md` file (and Desktop copy path if created).
2. A short **3~4 line KakaoTalk message** inside a fenced ````text` block that the user can copy-paste right alongside the `.md` file attachment.
3. A simple 1-line note explaining that they can drag the `.md` file straight into Junseo's KakaoTalk chat window (and remind them to glance over the file if the conversation contained sensitive personal text before sending).
