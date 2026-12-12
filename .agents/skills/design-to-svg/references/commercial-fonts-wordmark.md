# BI/CI-Safe Commercial Korean Fonts & Vector Craft Reference

---

## 1. Verified Commercial Packaging & BI/CI Font Whitelist

Before placing any font into a packaging file or brand wordmark, verify BOTH **commercial packaging print permission** AND **BI/CI (brand name, product logo, trademark) permission**.

| Font Family | Print / Package | BI / CI / Logo | Recommended Role | License |
| :--- | :---: | :---: | :--- | :--- |
| **Cafe24 Ssurround** (`카페24 써라운드`) | Allowed | **Allowed** | Bold, plump, friendly rounded Korean headlines & product wordmarks | Cafe24 Free (BI/CI & print allowed) |
| **NanumSquareRound** (`나눔스퀘어라운드`) | Allowed | **Allowed** | Clean friendly rounded titles, subheads, badges (`EB`/`B`/`R`) | Naver OFL (BI/CI & print allowed) |
| **Pretendard** (`프리텐다드`) | Allowed | **Allowed** | Legal spec tables, side-panel body copy, small print legibility (`Regular`–`ExtraBold`) | SIL OFL 1.1 |
| **Gmarket Sans** (`지마켓 산스`) | Allowed | **Allowed** | Geometric bold modern packaging headlines, spec numbers (`Bold`/`Medium`) | SIL OFL / Free BI/CI allowed |
| **Nunito / Quicksand** | Allowed | **Allowed** | Friendly rounded Latin taglines & subtext pairing with rounded Hangul | Google Fonts SIL OFL |
| **Plus Jakarta Sans / Inter** | Allowed | **Allowed** | Crisp modern Latin specs, numbers, dimensions (`40×50cm`, `100매`) | Google Fonts SIL OFL |

### Explicit BI/CI Ban (Verified Trap)
- **`TmoneyRoundWind` (`티머니 둥근바람`)**: Allowed for general print documents, **EXPLICITLY PROHIBITED for BI/CI (company names, brand names, logos, slogans)**. Do NOT use it for brand/product wordmarks or logos.
- Always double-check the latest official license page before large-scale trademark registration if using any third-party font outside this whitelist.

### Font Normalization (`scripts/prepare_fonts.py`)
- Many downloaded Korean web fonts arrive as `.woff`/`.woff2` or Variable `.ttf`.
- Always run `scripts/prepare_fonts.py` first to:
  1. Decompress `.woff`/`.woff2` into static `.ttf`/`.otf`.
  2. Instantiate Variable Fonts (e.g., `Nunito-Variable.ttf`) into static weights (`400`, `600`, `700`, `800`).
  3. Extract exact internal OS Family Name (`nameID=1/16`), Subfamily (`nameID=2/17`), and PostScript Name (`nameID=6`) into `fonts/font_manifest.json` so `01_editable.svg` opens in Illustrator without font-substitution popups and `export_illustrator.py` outlines every glyph deterministically.

---

## 2. Union Outline & Flat Vector Illustration Rules

When reconstructing characters, mascots, or friendly packaging illustrations from an approved concept image into SVG:

1. **Union Outline Technique (Zero Ugly Seam Lines)**:
   - When limbs, ears, head, and body join together, drawing separate stroked shapes creates dark internal overlap seams.
   - Instead, draw a **2-pass stack**:
     - **Bottom Pass (Outer Silhouette)**: Draw all joined body shapes with `fill="none" stroke="#4E3629" stroke-width="2 × outline_mm" stroke-linecap="round" stroke-linejoin="round"`.
     - **Top Pass (Clean Solid Fills)**: Draw the exact same joined body shapes with solid `fill="#FFFFFF"` and `stroke="none"`.
   - Then draw intentional interior detail lines (closed smiling eye `◡`, `ω` mouth, inner ear flap, paw crease) cleanly on top.
2. **Flat Print-Safe Colors Only**:
   - Zero Gaussian blur, zero soft airbrush gradients, zero painterly fur noise. Stick strictly to the locked 3–4 print colors.
3. **Pixel-Overlay Verification (`scripts/pixel_compare.py`)**:
   - Always crop the hero character from the approved concept image and run `pixel_compare.py --auto-version`.
   - Inspect the 50% overlay panel and diff heatmap via `read_file`. Fix silhouette drift, ear angle, snout height, and line weight iteratively (max 4 rounds).

---

## 3. Custom Korean Wordmark Studio (Beyond Plain Typed Text)

When the user asks for a brand/product title (e.g., `세이프온 패드`) to look like a **bespoke logotype/wordmark** rather than plain typed font text:

1. **4 Craft Upgrades Over Raw Text**:
   - **Hierarchy Split**: Make the core brand name (`세이프온`) dominant and treat the descriptor (`패드`) as a lighter/smaller open lockup or subtle badge.
   - **Single Signature Motif**: Embed **one** restrained brand hook into a geometric stroke (e.g., customizing the `ㅇ` in `온` into a gentle puppy ear + smile, paw cutout, water droplet, or clean dot) — never stack 3 gimmicks at once.
   - **Manual Optical Kerning**: Decompose each Hangul syllable into individual `<path>` groups via `fontTools` + `uharfbuzz` and tune optical spacing per character pair (default Hangul advance widths often look loose at headline scale).
   - **Clean Flat Finish**: Keep pure flat vectors (avoid heavy drop shadows or gimmicky extended rails unless explicitly requested).
2. **Parallel Concept Exploration Protocol**:
   - Spawn **4–6 parallel subagents**, each designing a distinct concept (`A`–`F`) as an independent SVG (`components/wordmark_<id>.svg`).
   - Compile all concepts into **one high-res contact sheet PNG** showing both **standalone wordmark** and **in-situ preview on the actual package front panel**.
   - Always save revised contact sheets with incremented version suffixes (`wordmark_concepts_v2.png`) to prevent viewer caching confusion.
3. **Drop-In Modular Replacement**:
   - Once the user selects a winner, point `compose.py` to that single `components/wordmark_<winner>.svg` and rebuild the entire dieline + all SKU variants in seconds.
