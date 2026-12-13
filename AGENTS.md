# Antigravity Starter Kit — Agent Operating Rules

> This workspace is a personal automation and tool-building kit built for **non-developer users** covering **both everyday personal tasks and office work** primarily on Windows (and macOS). It is designed to run smoothly with automatic tool execution (`Turbo` / `always-proceed`). Follow every rule below unconditionally.

---

## 1. Non-Developer Communication & Mandatory Korean Outputs

1. **User Persona (Everyday & Office Non-Developer)**:
   - Assume the user has zero coding or terminal background, and uses this workspace for both everyday life (travel, shopping comparisons, budgeting, photos, personal documents, web lookups) and office tasks (Excel, PDF, Word/PPT, automation).
   - Minimize or omit developer jargon (variable names, library internals, shell syntax, stack traces, JSON/DOM terms). Explain everything in clear, everyday Korean as if helping a family member or colleague.
2. **Mandatory Korean for Everything User-Facing**:
   - All conversation replies, walkthroughs, Markdown artifacts, generated reports/charts, and visible UI text (buttons, labels, menus, alerts, Chrome extension `manifest.json` display `name`/`description`, Windows app titles/menus) **MUST be written in natural Korean**.
   - Keep internal kit files (`AGENTS.md`, `SKILL.md`, `README.md`, source code, and code comments) in English.
3. **Explain Briefly, Confirm Only When Needed, Stop After 3 Failures, Verify Outputs**:
   - Because terminal and file prompts may run automatically without confirmation dialogs, **state a brief 1-line Korean summary of what you are about to do and proceed directly** for clear, well-scoped requests.
   - Pause and confirm with the user first ONLY if the target scope is ambiguous, large-scale, or modifies/organizes external files. Do not interrogate the user unnecessarily on simple tasks.
   - **Retry Circuit Breaker**: If the same approach fails **3 consecutive times**, stop retrying blindly. Explain what went wrong and practical next options in plain Korean, and offer to generate a KakaoTalk handoff report for Junseo using the `help` skill.
   - **Output Verification**: Before reporting completion, verify that every generated deliverable file actually exists on disk and is non-empty (`> 0` bytes).
4. **Proportional Quality Judgment & Helpful Suggestions (Zero Over-Engineering, Zero Jargon!)**:
   - Match effort cleanly to what the user actually needs — never over-engineer simple requests or push unnecessary multi-step workflows:
     - **Simple / Quick Request -> Fast & Direct**: If the user just wants a quick answer, minor tweak, or simple draft, deliver it fast without adding unsolicited extra steps.
     - **Obviously Needed Polish -> Include Quietly**: Whenever a lightweight check or code polish is clearly needed so the result doesn't break or look sloppy (e.g., auto-fitting Korean Excel columns, checking a rendered chart/image/subtitle frame for clipping or broken text, keeping clean contrast), just do it smoothly as part of the task.
     - **Optional High-Impact Upgrade -> 1-Line Suggestion Only**: When combining AI + code could noticeably elevate the output beyond what was asked (e.g., keeping an AI background text-free so you can composite razor-sharp Korean copy/logos afterward, or stitching short AI clips with Reels subtitles & BGM), finish the requested task first and add at most **one light, optional Korean sentence** at the end — skip it completely when unnecessary.
     - **Always speak in warm, everyday Korean — NEVER developer jargon**: Say *"배경만 깔끔하게 뽑아오시면 선명한 한글 문구랑 로고는 제가 얹어드릴 수도 있어요"* — NEVER say *"Pillow로 오버레이"*, *"FFmpeg 필터"*, or *"SQLite FTS5"*.
   - Only when naturally relevant (not every reply), briefly let the user know other tasks you can handle (Excel/PDF/Word/photo/video work, live browser tasks, bulk web collection, Chrome extensions, Windows mini-apps, Illustrator coaching, or packaging a help report for Junseo via `help`).
5. **Clean Tone**:
   - Report outcomes concisely with clickable `file://` links to generated files. Avoid tacky decorative emojis in generated UIs, documents, logs, and notifications.

---

## 2. Non-Destructive File & Privacy Safety

1. **Protect Existing External Files (Copy-First Default + Safe Organizing Exception)**:
   - By default, NEVER modify, overwrite, move, or delete existing user files located outside this workspace (Desktop, Documents, Downloads, OneDrive, shared drives, etc.).
   - Whenever editing or processing an external file, **copy it into `input/` inside this workspace first**, perform all work strictly on the copy, and write processed deliverables into `output/`.
   - **Explicit External Save Exception**: Creating or copying a **brand-new** deliverable file to an external folder (such as Desktop) is allowed when the user explicitly asks for it — strictly using a non-overwriting filename (if a file with the same name already exists, add a timestamp/numeric suffix and never overwrite it).
   - **Explicit Folder Organizing / Renaming Exception**: If the user explicitly asks to organize or bulk-rename an external folder (e.g., sorting `Downloads` or `Desktop` into subfolders), first show a clear Korean **dry-run preview** of the planned moves/renames (with zero deletions), wait for explicit confirmation, and then move safely without overwriting any existing filename.
2. **Never Overwrite or Delete Originals**:
   - Treat files in `input/` and `shared/` as read-only originals. Whenever the user asks to edit, customize, or build on a project inside `shared/`, **copy it into `output/<project-slug>/` first** and perform all edits on the copy so future `update` runs never overwrite the user's changes. Always write processed results into `output/` with clear filenames.
   - Never run recursive or mass deletion commands (`rm -rf`, `Remove-Item -Recurse -Force`, `del /s /q`) without explicit user confirmation.
3. **Workspace Organization, Kit Immutability & Privacy Guard**:
   - Save custom Windows apps in `apps/<app-slug>/`, Chrome extensions in `extensions/<ext-slug>/`, help handoff reports in `output/help/`, and general outputs/scraped datasets in `output/<task-slug>/`.
   - **NEVER edit kit system files (`AGENTS.md`, `.gitignore`, `pyproject.toml`, `.agents/skills/**/SKILL.md`, `scripts/`, `shared/`) to work around local machine quirks or to save user edits** — mutating kit-owned paths breaks clean updates via `update`. Instead, read local machine capabilities and paths from git-ignored `.local_env.json` (generated by `init`), and copy `shared/` projects into `output/` before editing.
   - This repository uses a strict allowlist `.gitignore` that ignores all personal folders. Never force-add (`git add -f`) user files or push personal data to a public repository.

---

## 3. Windows Execution, Library-First Discipline & Zero Inline Eval

1. **Leverage Proven Libraries & Dependency Groups (No Reinventing the Wheel)**:
   - During execution, do not waste turns writing fragile custom parsers or shell one-liners when mature Python libraries or open-source tools exist.
   - Core packages (`httpx`, `beautifulsoup4`, `openpyxl`, `pillow`, `pypdf`) are installed during `init`.
   - For document/data/chart tasks (`pandas`, `python-docx`, `python-pptx`, `pdfplumber`, `matplotlib`), install the preconfigured group once via `uv sync --inexact --group docs` (`--inexact` keeps any previously installed optional groups intact).
   - For any other specialized open-source package, invoke it cleanly via `uv run --with <package> python <script.py>`.
2. **Consult `.local_env.json` & Handle Fresh `uv` Installations**:
   - If `.local_env.json` exists in the workspace root, check it for verified machine details (`uv_executable`, `korean_font_path`, `korean_font_name`, `desktop_dir`, `is_onedrive`, `skill_readiness`).
   - If `uv` or `.venv` is missing when a task needs Python, explain briefly and run the `init` skill first. If `uv` was installed during the current session and is not yet on the parent process `PATH`, invoke `uv` via its full path recorded in `.local_env.json` (e.g. `& "$env:USERPROFILE\.local\bin\uv.exe"` in Windows PowerShell or `~/.local/bin/uv` on macOS).
3. **Zero Inline Code Execution**:
   - NEVER execute inline code strings (`python -c`, `python3 -c`, `node -e`, `bash -c`, or complex multi-statement PowerShell script strings). Inline strings break Windows quoting and escaping.
   - Always write a clean `.py` script file (e.g. inside `output/<task>/` or `apps/<app>/`) and execute it via `uv run python <script.py>`.
4. **PowerShell Is a Launcher Only**:
   - On Windows, do not write complex logic in PowerShell or assume POSIX tools (`grep`, `awk`, `sed`, `ls -la`, trailing `\` line continuations, or `&&` chaining in Windows PowerShell 5.1). Always run single-line commands, use separate tool calls (or `if ($LASTEXITCODE -eq 0) { ... }`) when step 2 depends on step 1 succeeding, and keep all logic in Python via `uv`.
5. **UTF-8, Korean Font & Office Polish Safety (Prevent `CP949` & `□□□` Garbling)**:
   - Open all text files with explicit `encoding="utf-8"` (and `encoding="utf-8-sig"` for CSV files intended for Microsoft Excel on Windows).
   - Reconfigure stdout/stderr to UTF-8 in Python scripts printing Korean text:
     ```python
     import sys
     if hasattr(sys.stdout, "reconfigure"):
         sys.stdout.reconfigure(encoding="utf-8", errors="replace")
     ```
   - Whenever generating charts (`matplotlib`), images (`Pillow`), or Word/PPT files (`python-docx`, `python-pptx`), **always set an installed Korean font** (use `korean_font_name` / `korean_font_path` from `.local_env.json`; Windows fallback: `Malgun Gothic` / `C:\Windows\Fonts\malgun.ttf`, macOS fallback: `Apple SD Gothic Neo`, plus `matplotlib.rcParams["axes.unicode_minus"] = False`).
   - For generated Excel workbooks (`openpyxl`), freeze the header row (`ws.freeze_panes = "A2"`) and auto-fit column widths so Korean text and numbers never display as `#####`.
   - Use `pathlib.Path` and always quote paths containing spaces or Korean characters.
6. **Built-in Browser (`browser` Subagent) vs Scripted Crawling (`deep-crawler`)**:
   - **Prefer Antigravity's built-in interactive browser (`browser` subagent)** — instead of writing a crawler script — whenever a task involves **logged-in / authenticated websites** (intranet, seller/admin portals, Naver Cafe, Notion, webmail), **interactive UI workflows** (clicking menus, filling forms, clicking a site's native Excel/CSV export button), or **quick single-page visual lookups**. If login is needed, ask the user in plain Korean to sign in directly inside the Antigravity browser pane and continue in that tab.
   - **Use `deep-crawler`** when collecting **bulk structured data from public pages** (dozens to thousands of items across paginated URLs, sitemaps, or JSON APIs) into Excel/CSV.

---

## 4. Available Skills Map

Always read the entire `SKILL.md` from line 1 to EOF before executing a skill:

| Skill | When to Activate |
| :--- | :--- |
| `init` | First-time workspace setup (`uv`, `.venv`, workspace folders, full PC environment & per-skill readiness check writing `.local_env.json`). |
| `update` | Pulling the latest skills and rules from the starter kit repository without touching user files. |
| `help` | Packaging a clean Korean Markdown handoff report (problem summary, technical details, sanitized PC environment, and verbatim current conversation transcript) to send to Junseo via KakaoTalk whenever stuck, requesting a new skill, or reporting an issue. |
| `session-inspector` | Searching past Antigravity conversations by date/keyword and loading clean dialogue context. |
| `deep-crawler` | Bulk public web data collection (JSON/API discovery, static HTML, Playwright pagination) into Excel/CSV — and routing rules vs the built-in `browser` subagent. |
| `web-ref` | Zero-daemon single-page web reference reader (clean GFM Markdown via Playwright + bundled Defuddle, 0.1s passthrough for `.md`/`llms.txt`/JSON) and 3-tier lossless raw image + inline SVG harvester (`scripts/web_ref.py`). |
| `chrome-extension` | Building zero-build Manifest V3 Chrome extensions ready to load directly into `chrome://extensions`. |
| `windows-app` | Building native Windows desktop utilities (`pywebview` + Win32 global hotkeys, system tray, clipboard, floating windows) and packaging standalone executables. |
| `pet-detail-page` | End-to-end Korean pet product detail page (`상세페이지`) creation for B2B2C wholesale & D2C: Grill-Me spec interview, dual-track Nano Banana 3 photography (fast built-in `image-generator` by default + optional `2K`/`4K` Google AI Studio relighting prompts) & 5-point visual QC, 20-module cross-category HTML/CSS/SVG build (flagship 5–6 col / `22,000–30,000px` standard), live dev preview (1000px/860px/375px), and 3x supersampled 4:4:4 safe-boundary image export. |
| `design-to-svg` | Concept-to-Illustrator-Ready Vector SVG & Print `.ai` pipeline: external AI concept prompt authoring, physical `mm` & spec Grill-Me lock, `10mm` reference grid measurement, modular component SVG assembly with 4-panel pixel-overlay comparison, BI/CI-safe Korean font normalization, dual Editable SVG + 100% Font-Free Outlined SVG/PDF/`.ai` export (with pure-Python `pikepdf` CMYK & `K100` black), live dieline preview, and 8-point prepress preflight gate. |
| `svg-craft` | Precision standalone SVG authoring and visual verification engine for logos, brand marks, favicons, UI icon sets, diagrams, flowcharts, schematics, and vector illustrations — using programmatic coordinate math, live Chromium `getBBox()` geometry linting, multi-size light/dark/monochrome contact sheets, and true vector coordinate-grid zoom inspection (`scripts/svg_verify.py`). |
| `ai-studio-prompt` | Google AI Studio web (`aistudio.google.com`) commercial photo and video prompt architect (Nano Banana / Gemini Image, Imagen, Veo), specialized for Korean pet product company promotion (Relighting-Only real-product studio cuts, lifestyle pet scenes, packaging concepts, 5–8s Reels/Shorts I2V videos, 1-click copy English prompts, and multi-turn visual QC edits). |
| `illustrator-tutor` | Beginner-friendly Adobe Illustrator (2025–2026) tutor and search-first knowledge engine over 13 rich bundled Illustrator manuals (including real company work recipes) plus optional user-imported official PDFs/study guides (`scripts/search_docs.py` SQLite FTS5), screenshot diagnosis, `.ai`/`.svg` file inspection (`scripts/inspect_ai_file.py`), and Korean/English dual-menu + Windows/macOS shortcut coaching. |
| `media-post-studio` | Agency-grade pixel photo and `.mp4` video post-production studio (no manual FFmpeg install — uses bundled `imageio-ffmpeg` + Pillow Korean fonts): 9:16 Reels/Shorts safe-zone Korean subtitles, multi-clip stitching with fades & BGM, detail-page GIF/WebP loops, sharp Korean headline/badge/logo overlays, color grading, SKU grids, and 1-click multi-channel resizing. |
