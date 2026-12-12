---
name: svg-craft
description: >-
  Precision SVG authoring and visual verification engine for exact, hand-authored or
  programmatically constructed vector graphics: logos, brand marks, favicons, UI icon sets,
  architecture/technical diagrams, schematics, and vector illustrations. Uses programmatic
  coordinate math, live Chromium getBBox() geometry linting, multi-size light/dark/monochrome
  contact sheets, and true vector coordinate-grid zoom inspection so nothing ships unseen.
  Always defers physical mm packaging and print .ai work to the sibling design-to-svg skill.
---

# SVG Craft: Precision Vector Authoring & Verification Engine

Author exact, production-grade SVG assets that match the user's specification down to pixel alignment, text fit, contact points, and multi-size readability — verified by real Chromium rendering and pixel inspection on every job.

---

## 0. Scope & Synergy with `design-to-svg`

Before creating or editing any SVG, check which workspace skill matches best:

1. **Physical print packaging, `mm` dielines, CMYK/K100, or Illustrator `.ai` deliverables**: defer to the sibling skill `.agents/skills/design-to-svg/SKILL.md` as the primary pipeline (it may still call this skill's asset-class references and `svg_verify.py` for individual icons/illustrations).
2. **Standalone vector assets** (logos, brand marks, favicons, UI icon sets, diagrams, flowcharts, schematics, custom charts, spot illustrations, mascots): use this skill (`svg-craft`) directly, writing outputs to `output/svg-craft/<task-slug>/`.
3. **Plain-Korean Non-Developer Communication**: Hide internal tool jargon (`viewBox`, `getBBox()`, `lint`, `dpr`, generator scripts) when replying to the user. Present clickable `file://` links to the final `.svg` (and optional `.png` preview) in clear, friendly Korean.

---

## 1. Exact-SVG Commitment

When the user asks for an SVG (logo, icon, diagram, schematic, UI graphic, or vector illustration):
- **Author genuine, clean SVG markup** — never embed raster `<image>` tags inside an SVG as a shortcut.
- If the user wants a photographic, painterly, or heavily textured raster image instead of clean vectors, suggest using `ai-studio-prompt` to generate it cleanly in Google AI Studio.

---

## 2. Route by Asset Class (Read Only the Matching Reference)

Internally identify the asset class, then read **only the single matching reference** below before authoring:

| Asset Class | Examples | Reference to Read |
| :--- | :--- | :--- |
| **Logo, Mark & UI Icon** | Brand logo, wordmark, favicon, monochrome symbol, 24px UI icon set | [references/logo-and-icons.md](./references/logo-and-icons.md) |
| **Diagram, Flowchart & Schematic** | System architecture, sequence/flow diagram, technical blueprint, annotated UI diagram, custom chart | [references/diagrams-and-charts.md](./references/diagrams-and-charts.md) |
| **Vector Illustration** | Spot illustration, mascot/character, editorial/geometric/outlined scene, sticker | [references/illustration-craft.md](./references/illustration-craft.md) |

Keep user questions minimal: infer sensible defaults from the prompt and project context, and ask only for genuinely ambiguous constraints (exact text labels, required dimensions, brand hex colors, or explicit style constraints).

---

## 3. Programmatic Precision Over Blind Coordinate Guessing

LLMs drift when writing long raw Bezier paths blind. Follow these universal construction invariants:

1. **Compute Coordinates Mathematically**:
   - For trivial marks (< 8 primitives on a clean grid), author SVG directly with exact grid coordinates.
   - For diagrams, multi-part icons, or illustrations, write a small deterministic **Python** generator script (`uv run python output/svg-craft/<slug>/build.py`) that calculates bounding boxes, centers, intersections, anchor points, symmetry, and margins mathematically, then emits the `.svg`.
2. **Clean SVG Hygiene**:
   - Always include `xmlns="http://www.w3.org/2000/svg"` and an explicit `viewBox="0 0 W H"`.
   - Organize elements into semantic `<g id="...">` layers back-to-front.
   - Round coordinates cleanly (1–2 decimal places); never emit `NaN`, `Infinity`, duplicate `id` attributes, or `<foreignObject>`.
   - Never apply non-uniform `scale(sx, sy)` to stroked shapes without `vector-effect="non-scaling-stroke"`, and divide stroke widths whenever scaling a group so visual weights remain exact.

---

## 4. Mandatory Render, Lint & Pixel Inspection Loop

**Never deliver an SVG without rendering it and visually inspecting the rendered PNG with `read_file`.**

Use the bundled zero-dependency CLI (Python 3 stdlib + headless Chrome/Chromium/Edge/Brave):

```text
uv run python .agents/skills/svg-craft/scripts/svg_verify.py <subcommand> ...
```

### Step 1: Live Geometry & XML Lint (`lint`)

Runs static XML checks plus **live Chromium DOM `getBBox()` measurements** (exact content bbox, margins, fill %, viewBox overflow/clipping, overlapping `<text>` labels, zero-size elements, stroke scale drift, and palette extraction):

```bash
uv run python .agents/skills/svg-craft/scripts/svg_verify.py lint output/svg-craft/<slug>/asset.svg
# Optional strict palette check:
uv run python .agents/skills/svg-craft/scripts/svg_verify.py lint output/svg-craft/<slug>/asset.svg --palette "#111111,#ffffff,#2563eb"
```

Fix every `ERROR` (and unintended clipping/overlap `WARNING`) immediately.

### Step 2: Render Pixels (`render`, `sheet`, `zoom`)

Pick the views that expose failure modes for the asset class (write preview PNGs under `output/svg-craft/<slug>/preview/` so Windows and macOS paths both work cleanly):

```bash
# 1. Full render (2x crisp inspection, prevents bare-SVG cropping)
uv run python .agents/skills/svg-craft/scripts/svg_verify.py render output/svg-craft/<slug>/asset.svg output/svg-craft/<slug>/preview/preview.png --bg light --dpr 2

# 2. Multi-size Light / Dark / Monochrome contact sheet (mandatory for logos, icons, and sets)
uv run python .agents/skills/svg-craft/scripts/svg_verify.py sheet output/svg-craft/<slug>/asset.svg -o output/svg-craft/<slug>/preview/sheet.png --sizes 16,24,32,48,128,256 --mono

# 3. True vector zoom + SVG coordinate grid (mandatory for tight joints, arrow tips, text margins, small curves)
uv run python .agents/skills/svg-craft/scripts/svg_verify.py zoom output/svg-craft/<slug>/asset.svg output/svg-craft/<slug>/preview/zoom.png --region 120,80,140,140 --scale 6 --grid
```

*(Need PNG deliverables alongside the SVG? Use `export asset.svg --out-dir <dir> --sizes 16,32,48,128,256,512`.)*

### Step 3: Visually Inspect & Fix Root Geometry (Max 4 Rounds)

1. Call `read_file` on every rendered PNG (`preview.png`, `sheet.png`, `zoom.png`).
2. Compare the actual pixels strictly against every detail the user asked for.
3. Name **the single worst defect first** (e.g., *"arrow tip stops 6 units short of box left edge"*, *"label 'Authentication' crowds right border"*, *"inner cutout collapses at 16px"*).
4. Read exact `(x, y)` coordinates off the `--grid` zoom image when needed, fix the underlying geometry/generator math, and re-run `lint` + render.
5. **Hard Cap (4 Rounds)**: If a round produces zero measurable improvement, rethink the underlying geometric construction rather than tweaking blindly.

---

## 5. Pre-Delivery Verification Checklist

- [ ] Verified this task is standalone SVG (not physical `mm` packaging / `.ai` print work belonging to `design-to-svg`).
- [ ] `svg_verify.py lint` passed with zero errors, zero text overlaps, and zero unintended `viewBox` clipping.
- [ ] Rendered PNG(s) inspected directly via `read_file` (including `sheet --mono` for marks/icons and `zoom --grid` for tight joints/arrows/details).
- [ ] Every requirement from the user's prompt (subject, labels, alignment, colors, proportions, transparency) is visibly satisfied in the final rendered image.
- [ ] Final `.svg` file is clean, self-contained, and free of temporary inspection artifacts in the repository.
