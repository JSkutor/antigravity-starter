---
name: web-ref
description: "Zero-memory on-demand local web reference reader and lossless raw image harvester (Python Playwright + bundled Defuddle). Extracts clean GFM Markdown (code, tables, LaTeX math, nested threads, expanded accordions) and captures raw original image binaries + inline SVGs to local disk for read_file inspection without Node.js or persistent MCP daemons."
---

# Web Ref: Zero-Daemon Local Web Reader & Raw Image Harvester

`web-ref` renders live web pages via local Chrome/Edge (Playwright), flattens Web Component Shadow DOMs with proper `<slot>` projection, prunes hidden responsive/modal noise, extracts clean GFM Markdown via bundled `Defuddle` inside a CSP-free sandbox, and intercepts raw original network image bytes (`page.on('response')` with memory caps & magic-byte MIME verification + concurrent CDN master upgrades across Next.js, Cloudflare, Wikimedia, Cafe24, Shopify, Cloudinary, Medium, Substack, WordPress + inline `<svg>` serialization) to local disk.

- **0.1s Fast Passthrough**: Direct raw text endpoints (`llms.txt`, `*.md`, `*.txt`, `*.json`, XML/RSS) bypass Chrome automatically via `httpx`.
- **Zero-Daemon On-Demand Execution**: Chrome launches only during the command and closes unconditionally in `finally` (**0 MB idle memory**).
- **Zero Node.js Dependency**: Uses `uv` + the workspace `crawler` group (`playwright`) and the bundled `scripts/vendor/defuddle.full.js`.

---

## Scope vs Sibling Skills

- **Use `web-ref`** when reading a URL as clean Markdown reference material (docs, articles, SaaS pages, product pages, forum threads) or harvesting high-resolution raw original images & inline SVGs from a page to inspect via `read_file`.
- **Use `deep-crawler`** when collecting **bulk structured datasets** across dozens/hundreds of pages into Excel/CSV.
- **Use the `browser` subagent** when logging into authenticated portals or performing multi-step interactive UI workflows.

---

## First-Time Dependency Check

`web-ref` requires `playwright` (from the `crawler` group) and `httpx` (already in core dependencies). If Playwright is not installed in `.venv` yet, install the group once without disturbing other groups:

```bash
uv sync --inexact --group crawler
```

---

## Command Selection Guide

All outputs default to `output/web-ref/<url-slug>/` (override anytime with `-o <dir>`):

| Goal | Command | Output |
| :--- | :--- | :--- |
| **Read clean Markdown from a URL** (docs, articles, product pages, threads, `llms.txt`) | `uv run --group crawler python .agents/skills/web-ref/scripts/web_ref.py read "<url>"` | Writes `output/web-ref/<slug>/index.md` (with YAML frontmatter) and prints file path + 30-line preview. Inspect full content with `read_file`. |
| **Harvest lossless raw original images & inline SVGs** | `uv run --group crawler python .agents/skills/web-ref/scripts/web_ref.py images "<url>"` | Intercepts raw `image/*` bytes + upgrades master URLs + saves inline `<svg>` diagrams under `images/`. Inspect visually with `read_file`. |
| **Single-pass Markdown + local raw images rewritten inline** | `uv run --group crawler python .agents/skills/web-ref/scripts/web_ref.py bundle "<url>"` | Writes `index.md` with `![alt](/abs/path/images/01-...)` pointing directly to the downloaded local raw files. |

---

## CLI Options Reference

```bash
# 1. Read clean Markdown (automatically uses 0.1s HTTP passthrough for .md / llms.txt / JSON)
uv run --group crawler python .agents/skills/web-ref/scripts/web_ref.py read "https://helpx.adobe.com/kr/illustrator/desktop.html"

# 2. Print full Markdown directly to stdout (for short pages)
uv run --group crawler python .agents/skills/web-ref/scripts/web_ref.py read "https://tailwindcss.com/docs/grid-template-columns" --stdout

# 3. Harvest raw original images & inline SVGs on a long scrolling page
uv run --group crawler python .agents/skills/web-ref/scripts/web_ref.py images "https://example.com/product" --min-size 120 --max-scroll 20

# 4. Full single-pass bundle (Markdown + local raw images) into a custom folder
uv run --group crawler python .agents/skills/web-ref/scripts/web_ref.py bundle "https://linear.app/features" -o output/web-ref/linear
```

Key flags:
- `-o, --out <dir>`: Custom output directory (defaults to `output/web-ref/<url-slug>`).
- `--stdout`: Print full Markdown directly to stdout.
- `--full`: Full-page preservation mode (keeps pricing cards, ratings, course curricula, and non-article landing sections).
- `--no-accordions`: Skip clicking collapsed accordion or "Show more" / "Expand all" triggers.
- `--max-scroll <n>`: Maximum virtual scroll steps for long lazy pages (default: `10` read / `12` images).
- `--timeout <ms>`: Navigation timeout in milliseconds (default: `25000`).
- `--concurrency <n>`: Concurrent master image upgrade fetches (default: `5`).
- `--min-size <px>`: Minimum raster image width/height (default: `100`).
- `--min-svg <px>`: Minimum inline SVG width/height (default: `64`).
- `--max <n>`: Maximum saved images (default: `50`).
- `--no-svg`: Skip inline `<svg>` extraction.
- `--json`: Output structured JSON metadata.
