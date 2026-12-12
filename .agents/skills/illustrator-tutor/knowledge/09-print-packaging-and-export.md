# 09. Print Prepress, Packaging Workflow, Export & Editing `design-to-svg` Files

## 1. The 7-Step Korean Print Shop Prepress Checklist (인쇄소 넘기기 전 필수 7단계)

Before sending ANY `.ai` or `.pdf` file to a print factory (단상자, 비닐 파우치, 스티커, 전단지, 명함):

1. **Color Mode = CMYK**:
   - Check document tab title shows `(CMYK/미리보기)`. If it says `RGB`, switch via `파일 > 문서 색상 모드 > CMYK 색상 (File > Document Color Mode > CMYK Color)` and inspect bright colors for dulling.
2. **Bleed (`도련`) = 3mm (or Factory Spec 3–5mm)**:
   - Check via `파일 > 문서 설정 (File > Document Setup)` (`Ctrl + Alt + P`) -> Bleed `3mm` on all 4 sides.
   - Make sure background colors and edge photos extend all the way out to the **red bleed line**, while important text/logos stay **at least 3–5mm INSIDE** the trim line (`안전 여백`).
3. **100% Text Outlined (`글자 깨기`)**:
   - Save an editable backup (`_editable.ai`) first!
   - Unlock all layers -> `Ctrl + A` -> **`Ctrl + Shift + O`** (`문자 > 윤곽선 만들기 / Type > Create Outlines`).
   - Verify via `문자 > 글꼴 찾기/바꾸기 (Type > Find/Replace Font)` that **zero fonts remain**.
4. **All Images Embedded (`이미지 포함`) & `>= 300 ppi`**:
   - Open `윈도우 > 링크 (Window > Links)` -> verify every image has the **Embedded icon** (no missing links!) and `유효 PPI >= 300`.
5. **Small Black Text & Barcodes = K100 Pure Black (`먹 100%`)**:
   - Never leave barcodes (`EAN-13`) or small `6–9pt` Korean legal text as 4-color Rich Black (`C75 M68 Y67 K90`)! Tiny misregistration on printing presses turns 4-color text blurry and makes barcodes fail scanning.
   - Set small black text & barcodes strictly to **`C:0 M:0 Y:0 K:100`**.
6. **Separate Non-Print Guides / Die-Cut Lines (`칼선 / 도면 레이어 분리`)**:
   - Put fold lines, die-cut outlines (`칼선`), and dimension lines on a dedicated top layer (`Layer_Dieline` / `칼선`) using a Spot Color (`별색`) set to **Overprint Stroke (`선 중복 인쇄`)** in `윈도우 > 특성 (Window > Attributes)`, OR clearly hide/remove guides in the print-only export.
7. **Strokes & Effects Safely Expanded (`선·효과 확장`)**:
   - Select logos/icons with strokes or effects -> `오브젝트 > 모양 확장 (Expand Appearance)` / `오브젝트 > 확장 (Expand)` so older factory RIP software never shifts stroke widths.

---

## 2. File Formats & When to Export What (저장 및 내보내기 가이드)

| Target Use | Best Format | Menu Path | Key Settings |
| :--- | :--- | :--- | :--- |
| **Master Working File (수정용 원본)** | `.ai` | `파일 > 저장 (Ctrl + S)` | Keep `PDF 호환 파일 만들기 (Create PDF Compatible File)` CHECKED! *(Required so previews, Quick Look, and `inspect_ai_file.py` work!)* |
| **Print Factory Final (`인쇄 최종본`)** | `.ai` (outlined) or `.pdf` | `파일 > 다른 이름으로 저장 (Ctrl + Shift + S)` -> `Adobe PDF` | Preset: **`PDF/X-4:2008`** (modern, keeps transparency clean) or **`PDF/X-1a:2001`** (legacy Korean print shops); check `문서 도련 설정 사용 (Use Document Bleed Settings)`. |
| **SNS / SmartStore / KakaoTalk / PPT (`웹 이미지`)** | `.png` / `.jpg` | `파일 > 내보내기 > 화면용으로 내보내기 (File > Export > Export for Screens)` (`Ctrl + Alt + E`) | Choose Artboards -> Format `PNG` (transparent/sharp text) or `JPG 100` -> Scale `2x` or `3x` for razor-sharp mobile retina screens! |
| **Exact Pixel / 300 DPI Raster Export** | `.png` / `.jpg` | `파일 > 내보내기 > 다른 이름으로 내보내기 (File > Export > Export As)` | **CRITICAL**: Check **`대지 사용 (Use Artboards)`** at the bottom of the dialog! If unchecked, Illustrator exports stray junk outside your artboard too! |
| **Web Icon / App / Editable Vector** | `.svg` | `파일 > 내보내기 > 화면용으로 내보내기` or `다른 이름으로 저장 > SVG` | Styling: `프레젠테이션 속성 (Presentation Attributes)`, Decimal: `2`, Fonts: `윤곽선으로 변환 (Convert to Outlines)` for fixed marks. |

### Legacy Print Shop CS6 Compatibility Trick
Some small Korean print shops still run older Illustrator CS6 or older versions. When saving `.ai` via `Ctrl + Shift + S`, in the Illustrator Options dialog you can change `버전 (Version)` from `Illustrator 2020/2026` to **`Illustrator CS6`** (only if the vendor explicitly requests CS6; warn that newer live effects/freeform gradients will expand).

---

## 3. Opening & Editing `design-to-svg` Deliverables in Illustrator
When this starter kit's `design-to-svg` skill creates a packaging bundle (`deliverables/`), you receive:
- `01_<slug>_editable.svg` (live Korean text + `fonts/` folder)
- `02_<slug>_layers_outlined.svg` (all text outlined, all `Layer_*` groups intact)
- `03_<slug>_print_outlined.ai` (factory print-ready, CMYK + K100, dieline stripped)
- `04_<slug>_dieline_outlined.ai` (factory proof with dieline retained)

### Routine A: Turn `02_<slug>_layers_outlined.svg` into a Full Multi-Layer Native `.ai` (10 Seconds!)
1. Double-click or drag `02_<slug>_layers_outlined.svg` into Adobe Illustrator.
2. Open `윈도우 > 레이어 (Window > Layers)` (`F7`).
3. Click `Layer 1` -> click top-right panel menu **`≡`** -> click **`레이어로 릴리스(순서) (Release to Layers (Sequence))`**.
4. Select all newly created sublayers (`Shift + Click`), drag them slightly **above `Layer 1`** so they become top-level layers, and delete empty `Layer 1`.
5. Save via `파일 > 다른 이름으로 저장 (Ctrl + Shift + S)` as **Adobe Illustrator (`.ai`)**.

### Routine B: Edit Text or Change Bottom Wave Color for Another SKU
- **To edit Korean text**: Install the `.ttf` fonts from `deliverables/fonts/` first (Windows: select `.ttf` -> right-click -> `모든 사용자용으로 설치`), then open `01_<slug>_editable.svg`, double-click any text with `T` to edit, save editable `.ai`, and finally run `Ctrl + Shift + O` to outline before printing!
- **To recolor ONLY a bottom wave or background**: Select the wave shape with `A` (Direct Selection) or `V` (after ungrouping/entering Isolation Mode) -> double-click Fill color -> enter the new Hex or CMYK values!
- **To double-check exact physical `mm` size**: Press `Shift + O` (Artboard Tool) and verify `W` and `H` in the top Control Bar match your factory dieline `mm` (`760mm × 545mm`, etc.)!
