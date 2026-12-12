# Adobe Illustrator SVG Compatibility & `.ai` Architecture Reference

This document codifies verified engineering rules so SVGs authored by code open cleanly in **Adobe Illustrator (Windows & macOS)** at exact physical scale with intact layers and zero broken syntax.

---

## 1. Truth About the `.ai` File Format (PDF + `AIPrivateData`)

Since Adobe Illustrator 9 (2000), a standard `.ai` file saved with *"Create PDF Compatible File"* is a **dual-stream container**:
1. **Public Stream (Standard PDF Vector Graphics)**: Every Bezier path, solid/CMYK color, physical `MediaBox`/`CropBox` (`mm`), and outlined text glyph.
2. **Proprietary Stream (`AIPrivateData`)**: Adobe-private native top-level layer panels, layer lock/color flags, live effects (drop shadows, warps, meshes), symbols, and custom brushes.

### What This Means for Code-Generated Deliverables
- **PDF-Compatible `.ai`** (generated via Headless Chrome/Edge vector PDF -> exact `MediaBox` lock -> `pikepdf` CMYK/K100 stream transform -> `.ai` copy):
  - Opens natively as **100% pure editable Bezier paths** in every version of Adobe Illustrator and commercial print RIPs.
  - Exact `0.00mm` physical artboard scale guaranteed.
  - Limitation: Everything sits inside a single top-level `Layer 1` (no `AIPrivateData` layer table).
- **Illustrator-Ready Layered `.svg`** (with `<g id="Layer_...">`):
  - Adobe Illustrator opens `.svg` natively and **preserves every `<g id="...">` group name and nested sub-group hierarchy** inside the Layers panel (`F7`).
  - Converting layered `.svg` to a true multi-layer native `.ai` takes **10 seconds inside Illustrator** (`Release to Layers (Sequence)` -> `Save As .ai`).

**Standard Dual Strategy**: Always deliver **both** layered `.svg` (editable + outlined) AND physical-mm locked `.ai` (print + dieline).

---

## 2. Physical `mm` Scale & The 72 DPI vs 96 DPI Trap

Adobe Illustrator uses PostScript points (**72 pt = 1 inch**, `1 mm = 2.83464567 pt`), while Chromium/CSS/Inkscape use **96 px = 1 inch**.
- If an SVG omits physical units (`width`/`height` in `px` or responsive `viewBox`-only), Illustrator can open it at **75%** (`72/96`) or **133.33%** (`96/72`) of the true size.

### Mandatory Root `<svg>` Contract
Always write BOTH explicit physical `mm` dimensions AND a 1:1 millimeter `viewBox`:
```xml
<svg xmlns="http://www.w3.org/2000/svg"
     width="760mm" height="545mm"
     viewBox="0 0 760 545">
```
- `1 SVG user unit = exactly 1.000 mm`.
- All coordinates, padding, margins, stroke widths, and font sizes are computed directly in `mm` (`1pt = 0.352778mm`, so `8pt = 2.822mm`).
- For `.pdf`/`.ai` exports, lock `MediaBox` and `CropBox` explicitly to `[0, 0, width_mm * 72 / 25.4, height_mm * 72 / 25.4]`.
- Always remind the user in `ILLUSTRATOR_GUIDE.txt` to glance at the Illustrator Artboard properties (`W: <W>mm, H: <H>mm`) on first open (older Illustrator builds occasionally apply a 0.75×/1.33× SVG import factor; pure vectors rescale losslessly with `Ctrl/Cmd+A` -> set `W: <W>mm`).

---

## 3. Illustrator-Safe SVG Syntax (Hard Ban List)

Chromium renders modern CSS-heavy SVG that **breaks or degrades inside Adobe Illustrator**. Enforce these rules on every generated SVG:

| Pattern | Status | Reason & Safe Alternative |
| :--- | :--- | :--- |
| `<foreignObject>` | **BANNED** | Dropped or rasterized by Illustrator. Use pure SVG `<path>`, `<rect>`, `<text>`. |
| CSS `var(--token)` | **BANNED** | Ignored by Illustrator -> turns black (`#000000`). Resolve all colors to literal `#RRGGBB`. |
| `rgba(r,g,b,a)` | **BANNED** | Unsupported in older/strict Illustrator SVG parsers. Use `fill="#RRGGBB" fill-opacity="0.5"`. |
| CSS `filter: drop-shadow(...)` / `<filter>` | **BANNED** | Rasterizes at low DPI or causes gravure print banding. Use flat offset solid vector shadows if needed. |
| Complex `<style>` class selectors | **AVOID** | Prefer explicit **inline presentation attributes** (`fill`, `stroke`, `stroke-width`, `stroke-linecap`, `stroke-linejoin`) on elements/groups. |
| Lazy nested `<clipPath>` | **AVOID** | Creates frustrating nested `<Clipping Group>` wrappers in Illustrator. Compute exact bounded `<path>` geometry instead. |
| Deep `<use href="#...">` chains | **AVOID** | Inline modular component groups directly into their target `<g id="...">` container during `compose.py`. |
| `vector-effect="non-scaling-stroke"` | **AVOID** | Often dropped on Illustrator re-save. Compute exact `stroke-width` in `mm` directly (never apply non-uniform `scale(sx, sy)` to stroked shapes). |
| Non-ASCII / spaces in `id` | **AVOID** | Use clean ASCII alphanumeric + underscore IDs (`Layer_Front_250mm`, `front_puppy`, `right_barcode`) so Illustrator displays clean layer/group names. |

---

## 4. Standard Layer & Sub-Group Hierarchy

Organize top-level `<g id="...">` elements back-to-front so both Illustrator designers and `export_illustrator.py` can target layers deterministically:

```xml
<svg xmlns="http://www.w3.org/2000/svg" width="760mm" height="545mm" viewBox="0 0 760 545">
  <g id="Layer_Background_Bleed">...</g>
  <g id="Layer_Front_250mm">
    <g id="front_bottom_wave">...</g>
    <g id="front_logo">...</g>
    <g id="front_wordmark">...</g>
    <g id="front_features">...</g>
    <g id="front_hero_illustration">...</g>
    <g id="front_spec_bar">...</g>
  </g>
  <g id="Layer_Left_Side_130mm">...</g>
  <g id="Layer_Back_250mm">...</g>
  <g id="Layer_Right_Side_130mm">
    <g id="right_cutaway_diagram">...</g>
    <g id="right_size_diagram">...</g>
    <g id="right_legal_table">...</g>
    <g id="right_recycle_mark">...</g>
    <g id="right_barcode_ean13">...</g>
  </g>
  <!-- Optional: only for transparent/matte vinyl requiring White Underprint -->
  <!-- <g id="Layer_White_Plate">...</g> -->
  <!-- Always last (topmost) so --dieline-layer strips it cleanly for print output -->
  <g id="Layer_Dieline_Guides">...</g>
</svg>
```

---

## 5. Editable `<text>` Font Matching vs 100% Outlined `<path>`

### Editable `.svg` (`01_<slug>_editable.svg`)
- Keep `<text>` elements intact (one logical line per `<text>` or clean `<tspan>`).
- **OS Font Name Matching**: Never leave arbitrary CSS `@font-face` aliases like `'PretendardBold'` in `01_editable.svg`. Use `scripts/prepare_fonts.py` to read each font's internal `name` table (`nameID=1/16` Family Name, `nameID=2/17` Subfamily, `nameID=6` PostScript Name) and write the exact OS-installed `font-family` + `font-weight` so Illustrator recognizes the font immediately after installing `fonts/`.
- Strip `<style>@font-face{src:url('file://...')}</style>` from `01_editable.svg` (Illustrator ignores local `file://` `@font-face` rules).

### Outlined `.svg` / `.ai` (`02_layers_outlined.svg`, `03_print_outlined.ai`)
- Convert 100% of `<text>` and `<tspan>` nodes into pure vector `<path>` glyphs via `uharfbuzz` + `fontTools` (`scripts/export_illustrator.py`).
- Verify `remaining <text> tags == 0` and PDF `embedded_fonts == 0`.
- Verify editable render vs outlined render pixel MAE (`near 0.0`) so kerning, alignment (`start`/`middle`/`end`), and `letter-spacing` never drift.

---

## 6. 10-Second Illustrator Native Multi-Layer `.ai` Conversion Procedure

Include these exact steps in `ILLUSTRATOR_GUIDE.txt` inside every deliverable bundle:
1. Open `02_<slug>_layers_outlined.svg` in Adobe Illustrator (`File > Open` / `파일 > 열기`).
2. Check artboard size in Properties (`W: <W>mm, H: <H>mm`).
3. Open Layers panel (`F7` / `Window > Layers` / `창 > 레이어`).
4. Click `Layer 1` -> click top-right panel menu (`≡`) -> **`Release to Layers (Sequence)`** (`레이어로 풀기(순서대로)`).
5. Select all newly created child layers (`Shift`-click), drag them **above/outside** `Layer 1`, and delete the empty `Layer 1`.
6. Lock/hide `Layer_Dieline_Guides` as needed -> `File > Save As` -> **Adobe Illustrator (`.ai`)**.
