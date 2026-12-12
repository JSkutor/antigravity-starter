# Reference: Logos, Brand Marks, Favicons & UI Icon Sets

Read this guide when authoring scalable marks, favicons, brand logos, wordmarks, or UI icon systems.

---

## 1. Core Geometric Discipline

1. **Predictable Square `viewBox`**:
   - Brand marks / logos / favicons: `viewBox="0 0 512 512"` (or `0 0 128 128`) with clean integer/half-integer coordinates.
   - UI icon sets: `viewBox="0 0 24 24"` (or `0 0 20 20` / `0 0 16 16`) with a **2px live-area padding** (keep content inside `x: 2..22, y: 2..22`).
2. **Low Node Count & Clean Primitives**:
   - Prefer geometric primitives (`<circle>`, `<rect>`, `<polygon>`, exact circular arcs `A`, minimal cubic Beziers `C`) over noisy high-node paths.
   - A 400-node silhouette turns into gray mush at 16px; 3 to 15 clean geometric shapes stay razor-sharp from 16px to billboard scale.
3. **Minimum Stroke & Negative-Space Thresholds**:
   - Logos/favicons: avoid strokes or negative-space gaps thinner than **2.5% to 4% of the `viewBox`** (at `512`, keep minimum strokes/gaps `>= 14..20` units so they survive 16px downscaling).
   - 24px UI icons: lock a single stroke weight across the entire set (typically `1.75` or `2.0`), with uniform `stroke-linecap="round"` and `stroke-linejoin="round"`.
4. **Optical Centering & Keyline Balancing**:
   - Asymmetric shapes look off-center when mathematically centered: shift right-pointing triangles/play icons right by ~5%–8% of width; shift circular icons slightly larger than square icons on a 24px keyline (square `18x18`, circle diameter `20`, portrait `16x20`, landscape `20x16`) so perceived visual weight matches across a set.
5. **Flat Vector First**:
   - Avoid gradients, blur filters, drop shadows, or opacity hacks in a v1 mark unless the user explicitly requested them. A real mark must read unmistakably in a single flat ink color.
   - Never rely on tiny `<text>` inside an icon that must work at 16px–32px; if text is required in a wordmark, use clean typography or geometric letterforms sized for the target minimum width.

---

## 2. Multi-Concept Exploration vs Exact Execution

- **When exploring a new logo/brand mark** (open-ended brief):
  - Author **3 structurally distinct SVG concepts** (distinct silhouettes and metaphors, NOT 3 recolors of one shape).
  - Render all concepts together in a single contact sheet:
    ```bash
    uv run python .agents/skills/svg-craft/scripts/svg_verify.py sheet a.svg b.svg c.svg -o output/svg-craft/concepts.png --sizes 16,24,32,48,128,256 --mono
    ```
- **When executing a specific user spec** (exact symbol, icon, or modification):
  - Build the exact requested geometry directly, then inspect via `sheet --mono` and `zoom --grid`.

---

## 3. Mandatory Inspection Criteria (Open `sheet.png` via `read_file`)

1. **16px / Smallest-Size Test**: Is the core silhouette immediately recognizable at the smallest use size, or do thin strokes/gaps collapse into a smudge?
2. **Light & Dark Contrast**: Does the mark remain legible on both `#ffffff` and `#111318` backgrounds (or do dark strokes vanish on dark mode)?
3. **Monochrome Survival**: In the `MONO` strip, does the mark still read clearly without color separation?
4. **Set Consistency (for icon sets)**: Do all icons share identical stroke weight, corner radius, optical size, and cap/join style when viewed side-by-side on one sheet?
5. **Clean Margins & Alignment**: Check `svg_verify.py lint` margins (`left/right/top/bottom` balanced; no clipping past `viewBox`).
