# 13. Real Company Work Recipes (회사 실무 8대 시나리오 5분 완성 레시피)

Practical click-by-click playbooks for the exact Adobe Illustrator tasks office and brand-team beginners actually face every week — faster and more focused than 20-minute generic YouTube tutorials.

---

## Recipe 1: Opening a Vendor `.ai` File and Safely Editing Copy / Weights / Specs
When a factory or designer sends you an `.ai` file and you only need to fix a number (`50매` -> `100매`), ingredient line, or importer phone number:
1. **Back Up First**: `파일 > 사본 저장 (File > Save a Copy)` (`Ctrl + Alt + S`) -> save `원본백업.ai` before touching anything.
2. **Check Missing Fonts**: If a pink highlight appears behind text, check `문자 > 글꼴 찾기/바꾸기 (Type > Find/Replace Font)`. Install the missing font on Windows (`우클릭 > 모든 사용자용으로 설치`) and reopen Illustrator — OR replace cleanly with your brand font (`Pretendard`, `NanumSquareRound`).
3. **Unlock Safely**: Open `레이어 (Layers, F7)`. Click any padlock icons on the text layer so you can select text.
4. **Edit Text Without Ungrouping**: Double-click the text directly with **`T` (문자 도구)** (or double-click with `V` to enter Isolation Mode -> edit -> press `Esc` twice).
5. **If Text Is Already Outlined (Can't Type Into It)**:
   - You cannot edit outlined letters as text! Select the outlined old word with `V` (or `A` / Group Selection), delete it, press `T`, type the new text in a matching font/size (`I` Eyedropper copies color), and align it cleanly with `정렬 (Shift + F7)`.
6. **Save Both Copies**:
   - Save editable master (`_수정용.ai`, `Ctrl + S`).
   - Then `Ctrl + A` -> **`Ctrl + Shift + O`** (`문자 > 윤곽선 만들기`) -> `파일 > 다른 이름으로 저장 (Ctrl + Shift + S)` as `_인쇄용_아웃라인.ai`!

---

## Recipe 2: Turning a Flat JPG/PNG Brand Logo into a Crisp Vector + Die-Cut Sticker
When you only have a pixel JPG/PNG logo and need a razor-sharp vector logo or white-bordered die-cut sticker (`칼선 스티커`):
1. `파일 > 가져오기 (File > Place)` (`Ctrl + Shift + P`) -> select the highest-res JPG/PNG you have.
2. Open **`윈도우 > 이미지 추적 (Window > Image Trace)`**.
3. Pick `3색 / 6색 (3 or 6 Colors)` (for flat color logos) or `흑백 로고 (Black and White Logo)` (for 1-color stamps).
4. Expand **`고급 (Advanced)`** -> check **`흰색 무시 (Ignore White)`** so the white square background disappears! Adjust `패스 (Paths)` to `75%` and `노이즈 (Noise)` to `25px`.
5. Click **`확장 (Expand)`** on the top bar -> press `Ctrl + Shift + G` (`그룹 풀기`) to clean up any stray dots.
6. **Add Die-Cut White Sticker Border + Cutline (`칼선`) in 30 Seconds**:
   - Group your clean logo (`Ctrl + G`) -> copy (`Ctrl + C`) -> paste behind (`Ctrl + B`).
   - Run `패스파인더 (Shift + Ctrl + F9)` -> **`합치기 (Unite)`** so the back copy becomes one solid silhouette.
   - Run **`오브젝트 > 패스 > 패스 이동 (Object > Path > Offset Path)`** -> enter **`3mm`**, Joins: **`둥글게 (Round)`** -> fill White (`#FFFFFF`).
   - Repeat `Offset Path` (`0mm` copy pasted in front on a new top layer named `칼선`) -> Fill: None (`/`), Stroke: `100% Magenta (C0 M100 Y0 K0)` Spot Color, `0.5pt`!

---

## Recipe 3: Swapping 1 Color Across an Entire Multi-SKU Packaging Lineup (10 Seconds!)
Want to turn your Small package's ivory bottom wave into Mint Green (`#5EB37E`) or Sky Blue (`#4FA3D1`) for Medium/Large SKUs?
1. Duplicate the Artboard with artwork: press `Shift + O` -> hold **`Alt` + drag** the artboard to the right -> press `V` to exit Artboard mode.
2. Click ONE shape having the old color using **`A` (직접 선택 도구)** (works even inside groups!).
3. Run **`선택 > 동일 > 칠 색상 (Select > Same > Fill Color)`** — or just select the single wave shape if you only want that panel changed.
4. Double-click the Fill square at the bottom of the toolbar -> type the new Hex code (or CMYK values) -> click OK!
5. *(Pro habit)*: Save brand colors as **`글로벌 색상 (Global Swatch)`** in `견본 (Swatches)` so future color revisions take 1 click.

---

## Recipe 4: Replacing a Photo Inside a Rounded Card / Mockup Without Breaking Layout
When a template already has a photo inside a rounded rectangle or circle (Clipping Mask):
1. Open `레이어 (F7)` or double-click the rounded photo to enter **Isolation Mode (`격리 모드`)**.
2. Click the old photo inside -> note its approximate width/position -> press `Delete`.
3. Run `파일 > 가져오기 (Ctrl + Shift + P)` -> place the new photo inside the same clipping group -> drag corners while holding `Shift` to frame it nicely!
4. Click **`포함 (Embed)`** on the top Control Bar so the photo never disappears when emailed!
5. Press **`Esc`** twice to exit Isolation Mode.

---

## Recipe 5: Building a Clean Korean Promo Badge / Sticker / Seal in 3 Minutes
Need a crisp `"무향 안심 설계"`, `"SAP 고흡수"`, or `"국내 공식 수입"` vector badge for detail pages or packaging?
1. Press `M` (Rectangle) -> draw a pill box -> drag any **Live Corner (`◎`)** all the way inward to make a perfect pill!
2. Fill with your brand color (e.g., `#F37021`), Stroke: None (`/`).
3. Press `T` -> click once -> type your Korean label -> set white Bold font (`Pretendard` / `NanumSquareRound`).
4. **Perfect Centering Trick**: Select BOTH the pill and text (`Shift + Click`) -> click the **pill one more time without Shift** (thick blue border = Key Object!) -> open `정렬 (Shift + F7)` -> click **`가로 가운데 정렬`** + **`세로 가운데 정렬`**!
5. Optional Sticker Outline: Select text -> open `모양 (Shift + F6)` -> `새 선 추가` -> drag **`선 (Stroke)` BELOW `문자 (Characters)`**!
6. Group (`Ctrl + G`) -> export crisp transparent PNG via `파일 > 내보내기 > 화면용으로 내보내기 (Ctrl + Alt + E)` at `3x`!

---

## Recipe 6: Fixing the 4 Most Common Print Shop Rejection Messages
When a Korean print vendor emails back rejecting your file:
1. **"폰트가 깨집니다 / 서체 아웃라인 해주세요"**:
   - Unlock all layers (`F7`) -> `Ctrl + A` -> **`Ctrl + Shift + O`** -> verify empty list in `문자 > 글꼴 찾기/바꾸기`.
2. **"이미지 링크가 유실되었습니다"**:
   - Open `윈도우 > 링크 (Links)` -> select all un-embedded items -> panel menu `≡` -> **`이미지 포함 (Embed Image)`**.
3. **"도련(여분)이 부족합니다 / 칼선 밖으로 색이 모자랍니다"**:
   - Check `Ctrl + Alt + P` (`문서 설정`) -> Bleed `3mm`. Stretch background rectangles/photos out to the red bleed guide (or use **`생성형 확장 / Generative Expand`** on complex vector edges!).
4. **"검정 글자/바코드가 4도(CMYK 혼합)로 되어 있습니다"**:
   - Select the small black text or barcode -> open `윈도우 > 색상 (F6)` -> set **`C:0, M:0, Y:0, K:100`** (`먹 100%`).

---

## Recipe 7: Exporting Razor-Sharp Images for Coupang / SmartStore / KakaoTalk / PPT
Never take blurry screenshots of your Illustrator canvas!
1. Rename your artboards cleanly in `Shift + O` mode (the artboard name becomes your filename!).
2. Press **`Ctrl + Alt + E`** (`파일 > 내보내기 > 화면용으로 내보내기 / Export for Screens`).
3. Check the artboards you want -> under `형식 (Formats)`:
   - Transparent logo/badge/icon -> **`PNG`** at **`2x` or `3x`**
   - Banner/photo card -> **`JPG 100`** at **`2x`** (or set exact Width `1000w` for SmartStore!)
4. Click `대지 내보내기 (Export Artboard)` -> razor-sharp mobile-ready files in 1 second!

---

## Recipe 8: Using Illustrator's 2025–2026 Dimension Tool for Vendor Spec Confirmation
Need to send exact `mm` measurements of a box, pad, or label to an OEM factory?
1. Select **`치수 도구 (Dimension Tool)`** from the Toolbar (if hidden, click `...` at the bottom of the toolbar and drag it in).
2. Check units are `mm` (right-click Ruler `Ctrl + R` -> `밀리미터`).
3. Click any horizontal or vertical edge and drag outward -> Illustrator draws a crisp engineering dimension line (`250 mm`, `140 mm`) automatically placed on its own `Dimensions` layer.
4. Export a proof PDF (`Ctrl + Shift + S` -> PDF) with the `Dimensions` layer ON for the factory, then click the eyeball icon next to `Dimensions` to hide it before saving the clean print file!
