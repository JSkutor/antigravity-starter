---
name: design-to-svg
description: >-
  End-to-end Concept-to-Illustrator-Ready Vector SVG & Print .ai production pipeline.
  Covers external AI concept prompt engineering, physical mm dimension & spec locking
  (Grill-Me), 10mm reference grid measurement, modular component SVG architecture,
  pixel-accurate 50% overlay verification, BI/CI-safe commercial Korean font management,
  dual Editable SVG + 100% Font-Free Outlined SVG/PDF/.ai export (with pure-Python
  pikepdf CMYK & K100 black conversion), live local dieline preview, and 8-point print
  prepress preflight auditing.
---

# Design to SVG: Concept-to-Illustrator Vector & Print `.ai` Pipeline

Turn approved visual concepts (from external AI image generators, mockups, or sketches) into **production-grade, 1:1 physical-scale, Illustrator-ready layered `.svg` and factory-ready font-free `.ai` deliverables** — verified by real browser rendering, pixel-level overlay diffs, and automated prepress preflight checks.

**Mandatory First Action**: Before prompting, interviewing, or authoring any SVG, read the relevant references completely from line 1 to EOF:
1. [references/prompt-and-spec-guide.md](./references/prompt-and-spec-guide.md) — External AI concept prompt architecture & Grill-Me physical spec lock.
2. [references/illustrator-svg-rules.md](./references/illustrator-svg-rules.md) — Adobe Illustrator SVG compatibility invariants, 72/96 DPI math, layer conventions, and `.ai` format boundaries.
3. [references/print-prepress-korea.md](./references/print-prepress-korea.md) — Print shop prepress rules (CMYK, K100, bleed, safe zones, white plate, min font/stroke), Korean recycling marks, EAN-13, and legal labeling.
4. [references/commercial-fonts-wordmark.md](./references/commercial-fonts-wordmark.md) — BI/CI-safe free Korean/Latin font whitelist (including explicit BI/CI bans), Union Outline vector craft, and parallel custom wordmark studio.

> **Skill Routing Boundaries (Do Not Hijack Neighboring Workflows)**:
> - **Standalone AI prompt only** (user wants copy-paste image/video prompts for Google AI Studio, NOT an `.svg`/`.ai` build): yield to `.agents/skills/ai-studio-prompt/SKILL.md`.
> - **Standalone web/UI SVG** (logos, icons, diagrams, schematics, illustrations with no physical `mm` print/`.ai` delivery): yield to `.agents/skills/svg-craft/SKILL.md`.
> - **Manual editing in Adobe Illustrator** (user wants to inspect an `.ai`/`.svg` and learn how to edit it themselves in Illustrator): yield to `.agents/skills/illustrator-tutor/SKILL.md`.

*(Synergy: Use the bundled sibling skill `.agents/skills/svg-craft/` — its asset-class craft references and `scripts/svg_verify.py` — whenever authoring individual icons, brand marks, diagrams, or vector illustrations inside a larger package.)*

---

## 0. Operating Modes & Honest `.ai` Format Boundaries (Edit SVG -> Export Fresh `.ai`)

**Core Rule**: Code NEVER directly mutates binary `.ai` (`AIPrivateData`) files in place. Always edit the modular **`.svg` source / `variants.json` / `compose.py`** and re-export fresh layered `.svg` + print `.ai` files! When a human wants to hand-edit in Adobe Illustrator, they load the layered `.svg` into Illustrator (`레이어로 릴리스(순서)`) and save as `.ai`.

| Mode | Strength | Description |
| :--- | :--- | :--- |
| **Mode A: Concept -> Modular SVG/AI** | Primary (100%) | Approved concept image + verified `mm` specs -> modular `components/*.svg` + layered editable `.svg` + 100% outlined `.svg`/`.ai`. |
| **Mode B: Multi-SKU Batch Variants** | Primary (100%) | Update `variants.json` (size, count, weight, flavor, barcode, band color) to regenerate 5–20 SKU `.svg`/`.ai` sets in seconds with zero drift. |
| **Mode C: Read-Only `.ai` Inspect -> Rebuild as SVG** | Partial (80%) | Read dimensions, text, and layout from a PDF-compatible `.ai` (never mutating the `.ai` in place), rebuild cleanly as modular `.svg`, and export a fresh `.ai`. |
| **Direct Binary `.ai` Editing** | Out of Scope | Adobe Illustrator's native top-level layers, live effects, meshes, and brushes live in proprietary `AIPrivateData`. Code outputs **PDF-compatible `.ai`** (single top-level layer, 100% print-ready vectors) PLUS **layered `.svg`** (`<g id="Layer_...">`) which becomes a full multi-layer native `.ai` in 10 seconds via `레이어로 릴리스(순서) (Release to Layers (Sequence))` inside Illustrator. |

---

## Phase 1: External AI Concept Prompting (Skip if Concept Is Already Approved)

External image generation is performed by the user outside this agent.
1. Gather the product category, target archetype (e.g., boxy gusseted LDPE carry-handle pad bag vs stand-up treat pouch vs folding carton vs label), brand logo file, color budget (e.g., 3–4 gravure print plates), and panel layout.
2. Output ready-to-paste **detailed English prompts** inside standalone fenced ` ```text ` code blocks (see [references/prompt-and-spec-guide.md](./references/prompt-and-spec-guide.md)).
   - Explicitly specify **anti-category guardrails** (e.g., wide boxy pee-pad brick, never a narrow kibble pouch).
   - Explicitly state **logo preservation or color harmonization** rules.
3. When the user uploads generated concepts, visually inspect via `read_file`, diagnose proportions/typography/hierarchy defects, and iterate prompts until the visual direction is approved.

---

## Phase 2: Spec & Physical Dimension Lock (Full Grill-Me vs Quick-Edit Fast Path)

- **Quick-Edit / Simple Print Asset Fast Path**: If the user is updating an existing `output/design-to-svg/<slug>/` project (e.g., swapping a color band, weight text, or SKU in `variants.json`) OR making a simple sticker/badge/card/draft without retail barcodes or recycling marks, ask ONLY the missing fields, skip irrelevant industrial packaging questions, and pass `--simple` to `preflight_check.py` so factory-only checks never nag unnecessarily!
- **Full Packaging Spec Lock**: **NEVER guess physical dimensions, dieline panel widths, barcodes, or legal text.** Before writing a single SVG coordinate for a new packaging job, check whether you have verified values for every relevant item below; if missing, ask concisely (4–5 items per round):

1. **Physical Dimensions & Dieline (`mm`)**: Exact total width × height, panel splits (e.g., Front `250mm` + Left `130mm` + Back `250mm` + Right `130mm`), vertical zones (handle, top fold, body, bottom fold, heat-seal), and bleed (`3–5mm`).
2. **Exact Verified Copy & Legal Specs**: Product name, subtitle, weight/count/size specs, ingredients/materials, origin, importer/manufacturer, cautions. Mark any undecided field visibly as `[확인 필요]` — never fabricate numbers.
3. **Barcode & Compliance *(Strictly Optional — Only If Required)***: Ask for a GS1 EAN-13 code or Korean recycling mark (`LDPE`/`OTHER`/`PET`/`PP`/`Paper`/`Can`) ONLY when the user's package actually needs retail barcodes or recycling symbols. Skip completely for simple stickers, badges, cards, or early concept drafts!
4. **Print Mode & Palette**: Pure vector (`raster_xobjects = 0`) vs Hybrid photo+vector (`>= 300 DPI` product photos), ink plate count / brand Hex + target CMYK values, and whether a White Underprint Plate (`백판`) is needed.
5. **Pixel-Exact Focus Parts**: Confirm which elements from the concept image must match **1:1 via pixel overlay** (e.g., hero character, custom wave, brand logo) vs standardized vector elements (icons, tables, barcode, legal marks).

---

## Phase 3: 10mm Measurement Grid & 3-Way Asset Triage

1. **Measure — Never Eyeball**: Run `scripts/measure_grid.py` on the approved concept image to crop the target panel and generate a `10mm` minor / `50mm` major millimeter grid overlay (always single-line for Windows PowerShell compatibility):
   ```bash
   uv run python .agents/skills/design-to-svg/scripts/measure_grid.py "input/<slug>/concept.png" --width-mm 250 --height-mm 300 --out-dir "output/design-to-svg/<slug>/ref"
   ```
   Inspect the grid PNG via `read_file` and record exact `(x, y, w, h)` in `mm` for every visual block (logo, headline, pills, hero illustration, waves, footer band).
2. **Triage Every Element into 3 Buckets**:
   - **Bucket 1 — Pure Vector Reconstruction**: Dieline, backgrounds, waves, flat illustrations, icons, logos, custom wordmarks, diagrams, recycling marks (`assets/recycle-marks/`), EAN-13 barcode (`scripts/build_ean13.py`).
   - **Bucket 2 — High-Res Photographic Layer (Hybrid Mode Only)**: Never auto-trace photorealistic food/product photography into ugly SVG polygons. Place verified `>= 300 DPI` raster assets into a dedicated `<g id="Layer_Photo_Replaceable">` layer.
   - **Bucket 3 — Verified Text & Data Injection**: Never copy garbled AI text or fake barcodes from the concept image. Inject verified user copy using BI/CI-safe commercial fonts.

---

## Phase 4: Modular SVG Architecture & Pixel-Comparison Loop

Always build inside `output/design-to-svg/<slug>/` with strict modular separation (NEVER write one monolithic unmaintainable SVG):

```text
output/design-to-svg/<slug>/
├── ref/                  # Cropped reference + 10mm measurement grid PNGs
├── fonts/                # Static TTF/OTF commercial fonts + font_manifest.json
├── components/           # Independent reusable SVGs (logo, hero, wave, wordmark, icons, barcode, recycle)
├── variants.json         # SKU/size/copy/barcode parameters for instant multi-SKU rebuilds
├── compose.py            # Deterministic mm-coordinate assembler emitting layered master SVGs
├── qa/                   # Versioned pixel-compare sheets (*_v1.png, *_v2.png) & preflight reports
└── deliverables/         # Final 5-part handoff bundle (editable SVG, layered outlined SVG, print/dieline .ai, spec sheet)
```

### Mandatory Craft & Verification Rules
1. **Illustrator-Safe SVG Hygiene**: Follow [references/illustrator-svg-rules.md](./references/illustrator-svg-rules.md) strictly — root `width="<W>mm" height="<H>mm" viewBox="0 0 <W> <H>"`, inline presentation attributes (`fill`, `stroke`, `fill-opacity`), zero `<foreignObject>`, zero CSS `var()`, zero `rgba()`, clean `<g id="Layer_...">` hierarchy.
2. **Parallel Subagents for Hero Components & Custom Wordmarks**:
   - Dispatch independent subagents to build complex hero illustrations (using Union Outline — see [references/commercial-fonts-wordmark.md](./references/commercial-fonts-wordmark.md)), variable-thickness curves, icons, and custom Korean wordmark variations (4–6 concepts in parallel compiled into one comparison contact sheet PNG).
3. **4-Panel Pixel-Comparison Loop (`scripts/pixel_compare.py`)**:
   - For every Pixel-Exact Focus Part (and the full primary panel), run:
     ```bash
     uv run python .agents/skills/design-to-svg/scripts/pixel_compare.py --ref "output/design-to-svg/<slug>/ref/front_crop.png" --svg "output/design-to-svg/<slug>/components/hero-puppy.svg" --out "output/design-to-svg/<slug>/qa/compare_hero.png" --auto-version
     ```
   - Inspect the generated 4-panel sheet (`1. Reference | 2. SVG Render | 3. 50% Overlay | 4. Amplified Diff`) via `read_file`, name the worst geometric defect first, fix the underlying coordinates/Bezier curves, and repeat up to **4 rounds max**.
   - **Cache-Busting Invariant**: Always use `--auto-version` (`_v1.png`, `_v2.png`, ...) whenever regenerating comparison sheets so image viewers never show stale cached renders.
4. **Normalize Commercial Fonts (`scripts/prepare_fonts.py`)**:
   - By default, choose BI/CI-safe free fonts from [references/commercial-fonts-wordmark.md](./references/commercial-fonts-wordmark.md) (`Cafe24 Ssurround`, `NanumSquareRound`, `Pretendard`, `Gmarket Sans`, `Nunito`, `Quicksand`) — **NEVER auto-pick `TmoneyRoundWind` for brand names, logos, or BI/CI.** If the user explicitly supplies their own licensed corporate `.ttf`/`.otf` font file, honor and normalize it cleanly via `prepare_fonts.py`.
   - Run `prepare_fonts.py` to convert `.woff`/Variable fonts into static `.ttf`/`.otf` and extract exact OS Family & PostScript names into `fonts/font_manifest.json`.
5. **Generate Scan-Valid Barcode (`scripts/build_ean13.py`)**:
   - Generate pure `#000000` (K100) EAN-13 SVG with check-digit verification and quiet zone (`--width-mm 37.29 --height-mm 22.0`).

---

## Phase 5: Local Live Dieline Preview (`scripts/preview_svg.py`)

Before final export, serve the assembled SVG locally so the user can inspect the full dieline, toggle guides, and compare against the approved concept in real time:

```bash
uv run python .agents/skills/design-to-svg/scripts/preview_svg.py "output/design-to-svg/<slug>/master_with_dieline.svg" --ref "output/design-to-svg/<slug>/ref/front_crop.png"
```

Features built into the live preview:
- Automatic reload on file changes
- Zoom controls (`Fit`, `100%`, `200%`) + mouse-hover physical `mm` coordinate readout
- Live **`Layer_Dieline_Guides` visibility toggle**
- Live **Reference 50% Overlay slider** (when `--ref` is provided)

---

## Phase 6: Dual Build (Editable + 100% Outlined SVG/AI) & 8-Point Preflight Gate

Once the layout, copy, and pixel overlays are approved, run the export & preflight pipeline using the `vector` dependency group (`uv sync --inexact --group vector` or `uv run --with uharfbuzz --with fonttools --with pikepdf`):

### Step 1: Dual Export (`scripts/export_illustrator.py`)
```bash
uv run --with uharfbuzz --with fonttools --with pikepdf python .agents/skills/design-to-svg/scripts/export_illustrator.py "output/design-to-svg/<slug>/master_with_dieline.svg" --out-dir "output/design-to-svg/<slug>/deliverables" --slug "<slug>" --fonts-manifest "output/design-to-svg/<slug>/fonts/font_manifest.json" --dieline-layer "Layer_Dieline_Guides" --k100-black --cmyk-map "output/design-to-svg/<slug>/cmyk_map.json"
```

This single command deterministically produces the **5-part handoff bundle**:
1. `01_<slug>_editable.svg` + `fonts/` — Live `<text>` preserved, OS-matched `font-family` names, full `Layer_*` groups.
2. `02_<slug>_layers_outlined.svg` — Zero `<text>` tags (100% `<path>` via HarfBuzz + fontTools), full `Layer_*` groups for 10-second `레이어로 릴리스(순서) (Release to Layers (Sequence))` inside Illustrator.
3. `03_<slug>_print_outlined.ai` (+ `.pdf`) — Dieline layer stripped, `embedded_fonts=0`, exact `mm` `MediaBox`/`CropBox`, pure-Python `pikepdf` CMYK + `K100` black conversion.
4. `04_<slug>_dieline_outlined.ai` (+ `.pdf`) — Same print-ready outlined vectors WITH dieline/fold guides retained for factory proofing.
5. `ILLUSTRATOR_GUIDE.txt` — Plain-Korean handoff instructions for non-developers (scale check, 10-second layer release, CMYK/spot plate notes).

It also renders and compares `editable.svg` vs `outlined.svg` automatically and prints the **pixel MAE** (must be near `0.0`, proving zero text drift during outlining).

### Step 2: 8-Point Prepress Preflight Gate (`scripts/preflight_check.py`)
```bash
uv run --with pikepdf python .agents/skills/design-to-svg/scripts/preflight_check.py --editable-svg "output/design-to-svg/<slug>/deliverables/01_<slug>_editable.svg" --outlined-svg "output/design-to-svg/<slug>/deliverables/02_<slug>_layers_outlined.svg" --ai "output/design-to-svg/<slug>/deliverables/03_<slug>_print_outlined.ai" --mode pure-vector --spec-sheet "output/design-to-svg/<slug>/deliverables/05_<slug>_print_spec_sheet.png"
```

Verifies all 8 gates:
1. Physical `mm` dimension lock (`SVG` vs `PDF/AI` delta `<= 0.05mm`)
2. Zero `<text>` in outlined SVG & `embedded_fonts == 0` in `.ai`
3. Illustrator-hostile syntax check (`<foreignObject>`, `rgba(`, `var(--`, CSS `filter`, `<script>`) + live Chromium `getBBox()` viewBox overflow & text overlap detection
4. Raster / Effective DPI gate (`raster_xobjects == 0` in `pure-vector`; `>= 300 DPI` at physical `mm` size in `hybrid`)
5. Minimum print typography (`>= 6pt` dark, `>= 8pt` knockout white) & minimum stroke (`>= 0.2mm`) + recycling mark `>= 8mm`
6. Danger-zone clearance against optional `zones.json` (fold lines, heat-seal bands, die-cut handles)
7. Unresolved `[확인 필요]` placeholders and dummy EAN-13 sample barcodes flagged as **RELEASE BLOCKER**
8. Emits `05_<slug>_print_spec_sheet.png` summarizing dimensions, extracted palette swatches (Hex + CMYK), plate count, and gate status.

### Step 3: Final Visual Sign-Off
Inspect `05_<slug>_print_spec_sheet.png` and final rendered PNGs via `read_file` before reporting completion. Present clickable `file://` links to all deliverables and explicitly call out any remaining `WARNING` or `BLOCKER` items (such as sample barcodes or `[확인 필요]` placeholders).
