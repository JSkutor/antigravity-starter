# External AI Concept Prompting & Physical Spec Lock Guide

Use this reference during **Phase 1 (Concept Prompting)** and **Phase 2 (Spec & Dimension Lock)**.

---

## 1. External AI Concept Prompt Architecture (English)

Always author prompts in **precise, structured English** inside a standalone fenced ` ```text ` block so the user can copy-paste directly into Gemini / Nano Banana / GPT Image.

### Mandatory Prompt Blocks (6-Part Template)
1. **Deliverable Format & Viewpoint**:
   - Specify whether you want a **single front-elevation concept** (highest detail & Hangul clarity for initial direction lock) OR a **flat orthographic packaging blueprint sheet** (Front + Back + Left/Right Gussets + 4-color swatch chips + compact 3D mini-preview).
   - For high-text Korean packaging, lock the **Front Hero first** (1-panel high-res), then expand to full 4-panel sheet.
2. **Anti-Category Guardrails (Prevent Archetype Confusion)**:
   - State explicitly what the package MUST look like and MUST NOT look like.
   - Example (Dog Pee Pad): *"Wide, boxy, plump rectangular brick-shaped LDPE carry-handle polybag packed tightly with flat folded pads — NEVER a tall narrow stand-up dog food / kibble pouch."*
   - Example (Pet Treat Pouch): *"Matte stand-up zip-lock gusset pouch with realistic roasted jerky product window — NEVER a human cooking dish with garlic, chili, onion, or culinary herbs."*
3. **Strict Brand Logo Preservation or Harmonization**:
   - If preserving verbatim: specify exact visual landmarks of the uploaded logo (colors, dashed stitch border, animal faces, pill badge) and forbid redrawing.
   - If harmonizing to a new palette: explicitly give the target tone-matched hex (e.g., `#A6502A` warm terracotta instead of harsh near-black `#4E3629` on `#F37021` orange).
4. **Strict Print-Plate Color Budget (3–4 Colors Max)**:
   - Gravure vinyl printing charges per ink cylinder (`동판비`). Lock the entire artwork to **3–4 named Hex colors** with percentage allocation (e.g., Primary 60%, Brand Ink 18%, Secondary Surface 14%, Highlight/Knockout 8%).
5. **Style & Vectorizability Discipline**:
   - Specify **pure 2D flat SVG vector illustration style** (uniform rounded-cap dark outlines, flat solid fills, ZERO 3D shading, ZERO painterly fur, ZERO noisy gradients) whenever the artwork will be faithfully reconstructed in SVG.
6. **Exact Korean & English Copy Hierarchy**:
   - Quote every Korean string verbatim (`"세이프온 패드"`, `"소형 40×50cm"`, `"100매"`), forbid legacy/wrong terms explicitly (e.g., `NEVER write "TRAINING PAD"`), and assign clear spatial zones (Top / Upper-Middle / Mid-Left / Mid-Right / Bottom Wave).

### Prompt Iteration Rules
- When refining an already-good generated concept, attach the **generated concept as Image 1** (layout/style anchor) and the **original logo as Image 2** (logo fidelity anchor), and list ONLY surgical deltas (`MOVE`, `REPLACE`, `KEEP 100% IDENTICAL`).
- Never attach an old cluttered draft sheet once a clean direction is approved; old drafts leak visual noise back into generations.

---

## 2. Phase 2: Mandatory Grill-Me Spec & Dimension Lock Checklist

Before writing any SVG coordinates, audit every category below. Ask only what is still missing (**max 4–5 concise questions per round**):

### A. Physical Dimensions & Structural Dieline (`mm`)
- [ ] **Total flat layout size (`W × H mm`)** or factory dieline image/PDF (e.g., `760.00mm × 545.00mm`).
- [ ] **Panel breakdown (`mm`)**: Front, Left Gusset/Side, Back, Right Gusset/Side, Top/Bottom Flaps, Glue Tab.
- [ ] **Non-printable / Danger zones (`mm`)**: Carry-handle die-cut hole coordinates, top/bottom heat-seal bands, gusset fold creases, zipper strip, transparent window cutout, eye-mark (`아일마크`) position.
- [ ] **Bleed (`도련`)**: Standard `3mm` (boxes/labels) or `3–5mm` / full-bleed into sealing band (polybags/pouches).

### B. Print Production Specs
- [ ] **Print method**: Rotogravure vinyl (`그라비아 비닐`), Offset folding carton (`옵셋 단상자`), or Digital label/sticker.
- [ ] **Artwork mode**:
  - `pure-vector` (`raster_xobjects = 0` enforced — pee pads, minimalist boxes, stickers)
  - `hybrid` (vector layout + embedded `>= 300 DPI` product photography — snack pouches)
- [ ] **Color specification**: Brand Hex swatches + target Pantone C / CMYK equivalents (if known) + whether **White Underprint Plate (`백판`)** is required on transparent/matte film.

### C. Exact Copy, Barcode & Korean Legal Compliance
- [ ] **Confirmed front/back/side copy**: Product name, English tagline, exact size/weight/sheet-count specs, feature bullets, usage steps, cautions.
- [ ] **Legal mandatory block**:
  - Pet food/treats (`사료관리법`): Product name, feed type/form, ingredients, guaranteed analysis (`조단백/조지방/조섬유/조회분/칼슘/인/수분`), net weight, expiration/mfg date location, manufacturer & importer, cautions.
  - Pet hygiene/supplies (`품질표시`): Product name, purpose, dimensions/count, materials, country of origin, manufacturer/importer, usage & cautions.
- [ ] **Real GS1 EAN-13 barcode**: Exact 12 or 13 digits. If not issued yet, explicitly flag `is_sample_barcode = true` so the preflight gate prints a visible pre-order warning.
- [ ] **Packaging material for Korean recycling mark**: Single `LDPE` film vs multi-layer `OTHER` laminated pouch vs `PET`/`PP`/`Paper`/`Can` (`>= 8mm × 8mm` symbol body).

### D. Pixel-Exact Focus Confirmation
- [ ] Confirm which elements from the approved concept require **1:1 pixel-overlay tracing** (e.g., mascot character, signature wave curve, custom logo) vs standard clean vector styling (icons, spec tables, diagrams).
- [ ] Confirm whether multiple SKU variants (`variants.json` — e.g., Small/Medium/Large/XL) should be parameterized from the start.

### Zero-Fabrication Invariant
If the user does not yet have a number (weight, SAP grams, registration number, real barcode, importer address), **NEVER invent plausible numbers**. Insert visible `[확인 필요: 항목명]` placeholders and list them cleanly in the final preflight summary.
