---
name: illustrator-tutor
description: >-
  Beginner-friendly Adobe Illustrator (2025-2026 / CC v29-v31) tutor, troubleshooting
  assistant, and searchable knowledge engine for non-developer office and design beginners.
  Uses a compact search-first architecture (SQLite FTS5) over 12 rich bundled Illustrator
  topic manuals plus optional user-imported official PDFs/study guides, screenshot diagnosis,
  .ai/.svg file inspection, and Korean/English dual-menu + Windows/macOS shortcut coaching.
---

# Illustrator Tutor: Beginner Coach & Searchable Official-Style Knowledge Engine

Help beginners learn, troubleshoot, and edit real files in **Adobe Illustrator (2025–2026)** without jargon, menu confusion, or context bloat.

> **Mandatory Search-First Context Invariant (NEVER Dump All Knowledge Files)**:
> The `knowledge/` directory contains 13 comprehensive Illustrator manuals (hundreds of commands, shortcuts, menus, company recipes, and 2025–2026 features). **NEVER read all files in `knowledge/` into context.**
> Always query the local SQLite FTS5 search engine FIRST (`scripts/search_docs.py`), inspect the top matching sections, and open ONLY the single matching file/section if deeper detail is required.

---

## 1. 4 Operating Modes (Auto-Select Based on User Input)

### Mode A: Quick How-To & Troubleshooting ("How do I...?" / "Why isn't this working?")
1. Run `search_docs.py` with 1–3 Korean or English keywords (auto-builds the local index on first run):
   ```bash
   uv run python .agents/skills/illustrator-tutor/scripts/search_docs.py "윤곽선" "아웃라인"
   ```
2. Read ONLY the top matching section(s) from the returned file path and line range if the snippet isn't already sufficient.
3. If the question asks about a brand-new release note or obscure dialog option not in the index, run `search_web` scoped to `site:helpx.adobe.com/kr/illustrator` as a live fallback.
4. Answer in plain, friendly Korean following the **Beginner Coaching Format** (Section 3 below).

### Mode B: Screenshot 1-Second Diagnosis ("Look at my Illustrator screen!")
When the user uploads a screenshot of Adobe Illustrator:
1. Call `read_file` on the screenshot and inspect:
   - **Top Isolation Bar** (gray bar above canvas = stuck in Isolation Mode -> press `Esc` twice)
   - **Document Tab Title** (`[윤곽선]` / `[Outline]` -> `Ctrl+Y`, `[RGB]` vs `[CMYK]`)
   - **Left Toolbar** (active tool, Fill vs Stroke box at bottom, whether Fill/Stroke is set to None `/`)
   - **Right Layers Panel** (lock icons, hidden eyeballs, selected sublayer, clipping mask underline)
   - **Properties / Control Bar** (opacity, clipping group, linked vs embedded image)
2. Cross-check the exact fix via `search_docs.py` if needed, then tell the user **what is happening on their exact screen** + **the 1–3 clicks/shortcuts to fix it right now**.

### Mode C: Real `.ai` / `.svg` File Diagnosis ("What's inside this file and how do I edit it in Illustrator?")
When the user shares or points to a `.ai` or `.svg` file (from Desktop, Downloads, chat upload, or `output/design-to-svg/`) and wants to inspect or edit it themselves inside Adobe Illustrator:
1. If the file is outside the workspace, copy it cleanly into `input/illustrator/` first (never ask a non-developer to manually move files into `input/`, and never mutate the original!).
2. Run the read-only file inspector:
   ```bash
   uv run python .agents/skills/illustrator-tutor/scripts/inspect_ai_file.py "input/illustrator/<file>"
   ```
3. Report in plain Korean (zero raw developer jargon): physical dimensions (`mm`), artboard count, color mode (`RGB` vs `CMYK`), whether text is still editable or already outlined, image count, and layer groups.
4. Guide them step-by-step on editing inside Adobe Illustrator (e.g., opening a layered `.svg` -> `레이어로 릴리스(순서) (Release to Layers (Sequence))` -> editing -> `Save As .ai`).
   - **Boundary with `design-to-svg`**: Never try to directly mutate binary `.ai` files with code. If the user wants the agent to programmatically rebuild or batch-generate new `.svg`/`.ai` variants (by editing modular `.svg` source and re-exporting `.ai`), hand off to `design-to-svg`.

### Mode D: Guided Beginner Study Course & Importing Extra Official PDFs
- **Guided Practice**: Search `knowledge/12-troubleshooting-and-curriculum.md` to guide the user through structured lessons (30-min survival crash course, packaging/print editing track, or logo/banner creation track) one bite-sized mission at a time.
- **Importing Extra Official Manuals / Study PDFs**: If the user shares an official PDF (e.g., `illustrator_reference.pdf`) or Korean study notes from anywhere on their PC, copy it into `input/illustrator/` for them and index it into the git-ignored local database:
  ```bash
  uv run python .agents/skills/illustrator-tutor/scripts/build_docs_index.py --include-builtin --import-dir "input/illustrator"
  ```
  After indexing, `search_docs.py` automatically searches BOTH the 12 built-in manuals AND every imported PDF/Markdown/TXT page in `< 0.2s`. (Never expose terms like `SQLite`, `FTS5`, or `search_docs.py` to the user — just say "자료 정리를 마쳤습니다, 이제 편하게 물어보세요.")

---

## 2. Knowledge Library Directory (Use `search_docs.py` First — Do Not Bulk-Read)

| File | Scope |
| :--- | :--- |
| `knowledge/01-workspace-and-navigation.md` | New documents (RGB/CMYK/Bleed), Workspace presets, Zoom/Pan, Guides/Rulers/Grids, Artboards (2025–2026 color/lock/rename) |
| `knowledge/02-selection-layers-isolation.md` | Selection (`V`/`A`/`Q`/`Y`), Select Same, Groups, Layers panel, `Release to Layers`, Isolation Mode, Lock/Hide |
| `knowledge/03-shapes-pen-and-paths.md` | Shapes, Live Corners, Pen (`P`), Curvature (`Shift+~`), Quick Pen, Anchors/Handles, Offset Path, Shape Builder (`Shift+M`), Pathfinder, Objects on Path |
| `knowledge/04-color-strokes-and-gradients.md` | Fill/Stroke, Swatches & Global Color, Eyedropper (`I`), Stroke panel & Width Tool (`Shift+W`), Gradients (Dither & Perceptual Blending), Recolor Artwork, Blending Modes |
| `knowledge/05-typography-and-fonts.md` | Point vs Area Type, Type on Path, Korean Typography Line Breaks (2025–2026), Create Outlines (`Ctrl+Shift+O`), Variable Fonts, Retype, Missing Fonts, Commercial Font Safety |
| `knowledge/06-masks-effects-and-appearance.md` | Clipping Mask (`Ctrl+7`), Opacity Mask, Appearance panel, Expand vs Expand Appearance, Effects, Graphic Styles, 3D & Materials, Mockup |
| `knowledge/07-images-trace-and-links.md` | Place Images, Link vs Embed, Crop Image, Image Trace (clean logo vectorizing), Raster Effect Settings (`300 ppi` vs `72 ppi`) |
| `knowledge/08-ai-and-latest-features-2025-2026.md` | Illustrator 2025–2026 (v29–v31): Text to Vector, Generative Shape Fill, Generative Expand (Bleed), Turntable, AI Assistant, Dimension Tool, Objects on Path, Gradient Dither, Fast Save |
| `knowledge/09-print-packaging-and-export.md` | 7-Step Prepress Checklist (CMYK, Bleed, Outlines, Embed, K100 Black, Spot/Dieline Layers), AI vs PDF/X vs SVG vs PNG/JPG export, editing `design-to-svg` outputs |
| `knowledge/10-kr-en-menu-dictionary.md` | Complete Korean <-> English menu, panel, and tool 1:1 translation dictionary |
| `knowledge/11-keyboard-shortcuts-win-mac.md` | Comprehensive Windows & macOS shortcut reference + hidden productivity shortcuts |
| `knowledge/12-troubleshooting-and-curriculum.md` | 30+ beginner "Why isn't this working?" instant fixes + 3 goal-based practice tracks |
| `knowledge/13-company-work-recipes.md` | 8 real company work recipes (editing vendor `.ai`, JPG logo -> die-cut sticker, 10s multi-SKU recolor, clipping mask photo swap, 3-min Korean badge, fixing 4 print rejections, crisp SNS/SmartStore export, Dimension Tool spec proofing) |

---

## 3. Mandatory Beginner Coaching Format (Plain Korean)

Every answer to the user MUST follow these rules:
1. **Dual Menu Naming Always**: Write **Korean UI menu first**, with **English UI menu in parentheses** — e.g., `오브젝트 > 확장 (Object > Expand)`. Beginners switch between Korean Illustrator and English YouTube tutorials constantly.
2. **Windows Shortcuts First (macOS in Parentheses)**: e.g., `Ctrl + Shift + O` (Mac: `Cmd + Shift + O`).
3. **3–5 Numbered Click-by-Click Steps**: Keep each answer actionable and scannable — never dump a 50-line encyclopedia wall unless the user asks for a deep study lesson.
4. **Always Flag the #1 Beginner Trap**: Add a 1-line **주의 (Watch-out)** whenever a step has a common gotcha (e.g., *"한글 입력 상태면 단축키가 안 먹으니 한/영 키를 눌러 영문으로 바꾸세요"*, *"글자를 윤곽선으로 깨기 전에 반드시 원본 파일 따로 저장하세요"*).
5. **No Tacky Decorative Emojis**: Keep headings and callouts clean and professional.
