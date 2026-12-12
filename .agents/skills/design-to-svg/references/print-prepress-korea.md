# Commercial Print Prepress & Korean Packaging Compliance Reference

Verified print-production rules for Korean & Chinese OEM/ODM packaging factories (rotogravure polybags, laminated pouches, offset folding cartons, labels).

---

## 1. RGB vs CMYK, Spot Colors & The Pure `K100` Black Rule

Monitors emit light (**RGB**), whereas commercial presses print ink (**CMYK**: Cyan, Magenta, Yellow, Key/Black + optional **Pantone C Spot Plates**).

### Why Pure `K100` Matters (Registration Drift Prevention)
- Naive RGB-to-CMYK conversion maps `#000000` black into **4-color Rich Black** (e.g., `C60 M50 Y40 K100`).
- On high-speed rotogravure or offset presses, a `0.1mm` cylinder registration shift across 4 plates causes **blurry small Korean text** and **unscannable barcodes**.
- **Hard Rule**: Barcodes, fine borders, and small black legal copy MUST print on the **single Black plate (`K100 = 0 0 0 1 k`)** on a solid white (`#FFFFFF` / `0 0 0 0 k`) background.

### Programmatic CMYK & K100 Conversion (`export_illustrator.py`)
`export_illustrator.py` uses pure-Python `pikepdf` (no Ghostscript or Illustrator installation required) to inspect and rewrite PDF content streams:
- `--k100-black` (recommended default for print): Rewrites pure RGB black (`0 0 0 rg` / `0 0 0 RG`) into `0 0 0 1 k` / `0 0 0 1 K`.
- `--cmyk-map cmyk_map.json`: Maps exact brand Hex swatches directly into explicit `DeviceCMYK` 4-tuples (`0.0–1.0`):
  ```json
  {
    "#F37021": [0.00, 0.65, 0.96, 0.00],
    "#A6502A": [0.20, 0.72, 0.88, 0.14],
    "#4E3629": [0.46, 0.66, 0.75, 0.56],
    "#FAF5EE": [0.02, 0.03, 0.06, 0.00],
    "#FFFFFF": [0.00, 0.00, 0.00, 0.00],
    "#000000": [0.00, 0.00, 0.00, 1.00]
  }
  ```
- **Pantone Spot Colors (`별색`)**: For exact brand hues like Hermès Orange on gravure vinyl, specify the Pantone Solid Coated chip (e.g., `PANTONE 1655 C` or `1585 C`) on `05_print_spec_sheet.png` so the factory mixes a dedicated spot ink cylinder instead of dithering CMYK halftone dots.

*(Optional Ghostscript check: If Ghostscript is installed — `gswin64c` on Windows or `gs` on macOS — you can inspect CMYK plate separations directly via `-dNOPAUSE -dBATCH -dSAFER -sDEVICE=tiffsep -sOutputFile=plate_%s.tif 03_print_outlined.ai` to confirm barcodes appear ONLY on `plate_k.tif`.)*

---

## 2. Rotogravure Vinyl & Offset Prepress Geometry Rules

1. **Bleed (`도련`)**:
   - Extend background fills and edge graphics **`3–5mm` beyond cut/trim lines** (for heat-sealed polybags/pouches, extend full-bleed across sealing margins so cutting tolerances never expose raw white stripes).
2. **Safe Zone (`안전 영역`)**:
   - Keep all text, logos, icons, and barcodes **`>= 5mm` inside** trim lines, heat-seal bands, gusset fold creases, zipper tracks, and die-cut carry handles.
3. **White Underprint Plate (`백판 / White Plate`)**:
   - Transparent or matte clear films (`LDPE`, `OPP`, `PET`, `NY`) require a **White Ink Plate** beneath colored artwork so inks appear opaque (except inside intentional transparent product windows).
   - Industry best practice: Define white underprint on a dedicated layer (`Layer_White_Plate`) and note **`0.1–0.2mm` inward choke/trap** (shrunk slightly inside color edges so white ink never peeks out around borders) on the print spec sheet.
4. **Minimum Print Typography & Stroke Thresholds**:
   - **Dark text on light surface**: `>= 6pt` (`2.12mm`) Latin/numbers; **`>= 7–8pt` (`2.47–2.82mm`) Korean Hangul** on gravure film.
   - **Knockout white text on colored background (`역상 글씨`)**: **`>= 8pt` (`2.82mm`)** minimum — ink spread on film clogs fine negative strokes in smaller white Korean glyphs.
   - **Minimum stroke width**: **`>= 0.2mm` (`~0.57pt`)** hairline guard (`0.25mm` recommended on gravure cylinders).
   - **Stroke Outlining**: Prefer closed filled shapes or remind designers to run `Object > Path > Outline Stroke` before final plating if scaling is expected.
5. **Transparency & Live Shadows**:
   - Avoid live partial opacity / Gaussian drop shadows / blend modes on gravure packaging — they cause banding lines on engraved cylinders. Use crisp solid flat colors.
6. **Raster Image DPI Gate (Hybrid Packaging Only)**:
   - For pure-vector packaging (pee pads, flat-graphic boxes): enforce `raster_xobjects == 0`.
   - For hybrid packaging containing product photography (e.g., treat pouches): embed images at **effective `>= 300 DPI`** at actual physical `mm` print dimensions (`pixel_width / (print_width_mm / 25.4) >= 300`).

---

## 3. GS1 EAN-13 Retail Barcode Standards

- **Check digit**: Must be mathematically valid modulo-10 GS1 checksum (`scripts/build_ean13.py` enforces this automatically).
- **Physical Size**:
  - Standard 100% magnification: `37.29mm × 25.93mm` (scannable bar height `>= 20–22mm`, truncated height acceptable down to `15–18mm` only when space-constrained).
  - Minimum 80% magnification floor: **`>= 29.83mm` total width (including quiet zones)**.
- **Quiet Zones**: Preserve clean solid white margins on left (`>= 11` modules) and right (`>= 7` modules).
- **Color**: Pure `K100` black (`#000000`) bars on pure `#FFFFFF` white box — never colored patterns behind bars.
- **Dummy Barcode Blocker**: Whenever a placeholder code (`880970123456`, `000000000000`, `123456789012`, etc.) is used before real GS1 assignment, mark it clearly and treat it as a **RELEASE BLOCKER** in `preflight_check.py`.

---

## 4. Korean Ministry of Environment Recycling Mark (`분리배출 표시`)

Per the Ministry of Environment guidelines (`분리배출 표시에 관한 지침`):
- **Applicability**: Required on film/sheet packaging with surface area **`>= 100 cm²`** (exempt below `100 cm²`).
- **Minimum Size**: The **triangle symbol body itself** (excluding the material code underneath) MUST be **`>= 8mm × 8mm`**.
- **Material Code Accuracy (Do NOT Guess)**:
  - Single-layer polyethylene carry-handle bag (e.g., dog pee pad bag): **`비닐류 / LDPE`** (`assets/recycle-marks/vinyl-ldpe.svg`).
  - Multi-layer laminated pouch (e.g., PET+PE/NY/AL pet treat stand-up pouch): **`비닐류 / OTHER`** (`assets/recycle-marks/vinyl-other.svg`). If non-separable composite/coating triggers "재활용 어려움" grade, verify whether **`도포·첩합 등`** additional marking is required with the Korean importer/recycling evaluation agency.
  - Rigid bottles/containers: **`플라스틱 / PET`** or **`플라스틱 / PP`**.
  - Folding cartons / sleeves: **`종이`**.
  - Metal pet food cans: **`캔류`**.
- **Contrast**: Single high-contrast dark ink (matching brand dark or `K100`) on light surface is explicitly allowed.

---

## 5. Korean Pet Packaging Legal Labeling Checklists

### A. Pet Food / Treats (`사료관리법` Mandatory Display)
- 제품명 (Product Name)
- 등록번호 / 사료의 명칭 및 형태 (Registration No. / Feed Type & Form)
- 원재료명 (Ingredients — descending order)
- 등록성분량 (Guaranteed Analysis: 조단백, 조지방, 조섬유, 조회분, 칼슘, 인, 수분)
- 실중량 (Net Weight, e.g., `1kg`, `200g`)
- 유통기한 / 제조일자 표기 위치 (e.g., `별도 표기`)
- 제조원 / 수입판매원 / 주소 / 고객상담실
- 제조국 (Country of Origin, e.g., `중국 / MADE IN CHINA`)
- 급여량 가이드 및 보관/주의사항

### B. Pet Hygiene / Supplies (`품질표시` — Pee Pads, Litter, Bowls, Toys)
- 제품명 / 품명 (e.g., `세이프온 패드 / 반려동물용 배변패드`)
- 규격 및 매수 (e.g., `소형 40×50cm · 100매`, 흡수면 치수 optional)
- 원재료 / 재질 (e.g., `부직포, 백색 플러프 펄프, 고흡수성 수지(SAP), PE 필름`)
- 용도 / 사용방법 / 주의사항
- 제조국 (Country of Origin) & 제조원 / 수입판매원 / 고객상담실

### Default Importer Metadata (Only When Working for `(주)굿프랜드컴퍼니`)
- 수입판매원: `(주)굿프랜드컴퍼니`
- 주소: `경기도 파주시 광탄면 외화산길 223-28 2,3동`
- 고객상담실: `031-942-2520`
*(For non-GoodFriend projects, always ask for the client's importer/manufacturer info or insert `[확인 필요]`.)*
