# Antigravity Starter Kit

A plug-and-play Antigravity workspace built so non-developers (especially on Windows) can go from zero setup to running everyday personal and office automations, deep web crawlers, custom Chrome extensions, and native Windows desktop utilities.

## Quick Start

1. Place this folder outside cloud-synced directories — for example, `C:\antigravity-starter` or `C:\Users\<You>\antigravity-starter`.
   - **Avoid placing this workspace inside `OneDrive`** (including OneDrive-backed `Desktop` / `Documents`), because cloud sync engines lock `.venv` and build artifacts.
2. Open **Antigravity 2.0** and open this folder under **Projects**.
3. Type **"초기 설정해줘"** (or **"Run initial setup"**) in the chat.
   - The `init` skill installs `uv` (if needed), creates an isolated Python 3.13 environment inside `.venv`, audits system capabilities across all included skills (saving `.local_env.json`), and creates `input/`, `output/`, `apps/`, and `extensions/`.

## Included Skills

| Skill | Purpose |
| :--- | :--- |
| `init` | One-step environment setup (`uv`, `.venv`) plus full machine & per-skill compatibility diagnostics (`.local_env.json`). |
| `update` | Safely updates kit skills and rules from GitHub (with or without Git installed) without touching personal files, including stale-skill cleanup. |
| `help` | Packages a clean Korean Markdown handoff report (summary, problem/errors, sanitized PC profile, and verbatim current conversation) into `output/help/` to send via KakaoTalk. |
| `session-inspector` | Fast read-only search across past Antigravity conversations by date and keywords, plus clean Markdown dialogue loading. |
| `deep-crawler` | Tiered web data collection: hidden JSON/API discovery, static parsing, and Playwright dynamic scraping with Excel/CSV export. |
| `web-ref` | Zero-daemon web reference reader (Playwright + bundled Defuddle) and 3-tier lossless raw original image & inline SVG harvester (`output/web-ref/`). |
| `chrome-extension` | Builds zero-build Manifest V3 Chrome/Edge extensions ready to load via `chrome://extensions`. |
| `windows-app` | Builds native Windows desktop utilities (`pywebview` + Win32 `RegisterHotKey`, system tray, single-instance mutex, floating windows) and packages runnable `.exe` bundles. |
| `pet-detail-page` | Builds agency-grade Korean pet product detail pages (`상세페이지`) for B2B2C wholesale & D2C via Grill-Me spec discovery, external AI photo prompt & visual QC gate, 15-module HTML/CSS/SVG assembly, live local preview, and 3x supersampled 4:4:4 safe-boundary slicing. |
| `design-to-svg` | Converts approved visual concepts into Illustrator-ready layered `.svg` and print-ready font-free `.ai` deliverables via English AI concept prompts, physical `mm` spec lock, `10mm` grid measurement, 4-panel pixel comparison, BI/CI-safe font normalization, `HarfBuzz` outlining, `pikepdf` CMYK/`K100` export, live dieline preview, and 8-point prepress preflight auditing. |
| `svg-craft` | Authors and visually verifies precision standalone `.svg` graphics (logos, favicons, UI icon sets, diagrams, schematics, and vector illustrations) using programmatic coordinate math, live Chromium `getBBox()` geometry linting, light/dark/monochrome contact sheets, and vector coordinate-grid zoom inspection. |
| `ai-studio-prompt` | Crafts 1-click copyable English photo and video prompts (Nano Banana / Imagen / Veo) and exact UI settings for Google AI Studio web, tailored to Korean pet-product company promotion (Relighting-Only product shots, pet lifestyle scenes, packaging mockups, 5–8s Reels/Shorts videos, and multi-turn visual QC). |
| `illustrator-tutor` | Beginner-friendly Adobe Illustrator (2025–2026) coach powered by a search-first local SQLite FTS5 index over 13 curated manuals (including real company work recipes) plus optional imported official PDFs/study notes, live screenshot troubleshooting, `.ai`/`.svg` file inspection, and Korean/English dual-menu guides. |
| `media-post-studio` | Finishes AI-generated or camera photos and `.mp4` videos with zero manual FFmpeg setup: 9:16 Reels/Shorts safe-zone Korean subtitles, multi-clip transitions & BGM mixing, detail-page GIF/WebP loops, sharp Korean copy/logo overlays, color grading, comparison grids, and 1-click multi-channel resizing. |

## Folder Structure

- `input/` — Working copies of files to read or process (ignored by Git).
- `output/` — Generated spreadsheets, documents, charts, and scraped datasets (ignored by Git).
- `extensions/` — Custom Chrome/Edge extensions built in this workspace (ignored by Git).
- `apps/` — Custom Windows desktop utilities built in this workspace (ignored by Git).
- `.local_env.json` — Auto-generated local machine profile written by `init` (ignored by Git).
- `.agents/skills/` — Skill definitions managed by this kit.
- `scripts/` — Kit maintenance utilities (`health_check.py`, `update_kit.py`).
- `shared/` — Read-only shared project deliverables and templates distributed by the maintainer via `update` (copy into `output/` before editing).

## Execution & Privacy Model

- **Turbo / Streamlined Execution Friendly**: Works cleanly with `always-proceed` tool execution and `allow` (or `ask`) **Non-Workspace File Access**. Do not set Non-Workspace File Access to `deny`, as copying external user files into `input/`, reading `uv` caches, and searching past sessions (`~/.gemini/antigravity`) require read access outside the workspace folder.
- **Non-Destructive File Isolation**: `AGENTS.md` forbids modifying or deleting existing files outside the workspace, copies external inputs into `input/` before processing, and writes deliverables to `output/` (allowing explicit non-overwriting copies to external folders such as Desktop when requested).
- **Strict Allowlist `.gitignore`**: Everything in this directory is ignored by default (`*`). Only kit system files (`AGENTS.md`, `pyproject.toml`, `uv.lock`, `.python-version`, `.agents/`, `scripts/`, `shared/`) are tracked by Git.

## Maintainer Configuration

Upstream repository settings for zero-git self-updates live under `[tool.antigravity-starter]` in `pyproject.toml`:

```toml
[tool.antigravity-starter]
repo = "JSkutor/antigravity-starter"
branch = "main"
```
