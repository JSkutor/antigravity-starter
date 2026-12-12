# 06. Masks, Appearance Panel, Effects, 3D & Mockup

## 1. Clipping Mask (`클리핑 마스크` — 도형 안에 사진/패턴 깔끔하게 넣기)
Use a Clipping Mask whenever you want a photo, texture, or pattern cropped cleanly inside a circle, rounded rectangle, wave, or lettering WITHOUT permanently deleting the original photo!

### 4-Step Clipping Mask Recipe (가장 많이 쓰는 기능!)
1. Place the photo or artwork (`파일 > 가져오기 / Place`).
2. Draw the mask shape (circle `L`, rounded rectangle `M`, etc.) **ON TOP OF** the photo.
   - *Rule*: The **topmost object** is ALWAYS the cookie-cutter window! (If your shape is behind the photo, select it and press `Ctrl + Shift + ]` first.)
3. Select **BOTH** the top mask shape AND the bottom photo (`Shift + Click` or drag across both with `V`).
4. Press **`Ctrl + 7`** (Mac: **`Cmd + 7`**) — or `오브젝트 > 클리핑 마스크 > 만들기 (Object > Clipping Mask > Make)`.

### Editing & Releasing a Clipping Mask
- **Move the photo inside the mask**: Double-click the masked image to enter Isolation Mode -> drag or resize the inner photo freely -> press `Esc` to exit!
- **Or click the 2 tiny icons at the top-left Control Bar**: `클리핑 패스 편집 (Edit Clipping Path)` vs `내용 편집 (Edit Contents)`.
- **Release (해제)**: Select masked group -> **`Ctrl + Alt + 7`** (Mac: **`Cmd + Option + 7`**) or `오브젝트 > 클리핑 마스크 > 풀기 (Release)`. *(Note: releasing leaves the mask shape invisible with No Fill/No Stroke — hover to select it or press `Ctrl + Y` to see it.)*

### Opacity Mask (`불투명도 마스크` — 부드러운 페이드 아웃)
When you want a photo or reflection to fade smoothly to transparent (instead of a hard edge):
1. Place a black-to-white gradient rectangle directly over your object (White = 100% visible, Black = 100% transparent).
2. Select both -> open `윈도우 > 투명도 (Window > Transparency)` (`Shift + Ctrl + F10`) -> click **`마스크 만들기 (Make Mask)`**.

---

## 2. Appearance Panel (`모양 패널` — `Shift + F6`) — Non-Destructive Superpower
Open `윈도우 > 모양 (Window > Appearance)` (`Shift + F6`).
Why pros love it: ONE single shape or live text can hold **multiple Fills, multiple Strokes, and live Effects** stacked like mini-layers!
- **Popular Sticker / Outline Title Effect (글자 외곽선 2겹 깔끔하게 넣기)**:
  1. Type your Korean headline (`세이프온 패드`), keep it live!
  2. Open `모양 (Appearance)` (`Shift + F6`) -> click bottom-left **`새 선 추가 (Add New Stroke)`** icon.
  3. Set Stroke color to White (`#FFFFFF`), thick weight (`10pt`), Round Join (`둥근 연결`).
  4. **CRITICAL**: Drag the `선 (Stroke)` row **BELOW** the `칠 (Fill)` / `문자 (Characters)` row inside the Appearance panel! Now the thick outline sits cleanly BEHIND the letters without eating into the letter strokes!
  5. You can still fix typos in the text anytime and the thick sticker border updates automatically!

---

## 3. Expand vs Expand Appearance (`확장` vs `모양 확장`)
Beginners often wonder why an effect or stroke won't cut properly with Pathfinder or changes shape when resized.
- **`오브젝트 > 확장 (Object > Expand)`**: Converts live **Fills, Strokes, Gradients, Blends, or Text** into plain vector paths.
- **`오브젝트 > 모양 확장 (Object > Expand Appearance)`**: Bakes live **Effects** (Offset Path effect, Warp/Arc, 3D, Brushes, Appearance stacks) into permanent editable vector shapes.
- **When to Expand**:
  - Before merging shapes with Pathfinder (`합치기`/`빼기`)
  - Before sending logos, stickers, or die-cut lines to a print shop or laser/vinyl cutter
  - *Tip*: Always keep an un-expanded backup copy off to the side of the artboard (pasteboard)!

---

## 4. Essential Effects (`효과 / Effect`)
- **Top Half (`Illustrator 효과`)**: Stays crisp vector (e.g., `왜곡과 변형 > 자유 변형 / 변형 (Distort & Transform > Transform)`, `스타일화 > 모퉁이 둥글리기 (Stylize > Round Corners)`, `변형 > 호/깃발 (Warp > Arc/Flag)`).
- **Drop Shadow (`그림자`)**: `효과 > 스타일화 > 그림자 (Effect > Stylize > Drop Shadow)` — creates soft grounded shadows (rasterized at Document Raster Effects resolution -> make sure print docs are `300 ppi`!).
- **Edit or Delete an Effect Later**: NEVER go back to the `효과 (Effect)` menu (that adds a duplicate second effect!). Instead, open **`모양 (Appearance)` (`Shift + F6`)**, click the blue effect name to edit it, or drag it to the trash icon to delete it!

---

## 5. 3D & Materials (`3D 및 재질`) & Mockup (`목업`)
### 3D & Materials (`윈도우 > 3D 및 재질 / Window > 3D and Materials`)
- **Extrude (`돌출`)**: Gives flat text/logos instant 3D depth.
- **Inflate (`팽창`)**: Turns flat shapes/text into trendy puffy glossy/matte 3D balloon icons!
- **Revolve (`회전`)**: Spins a half-profile curve 360° into bottles, bowls, or cups.
- Apply **Materials** (clay, matte plastic, metal) and adjustable studio **Lighting** directly inside Illustrator.

### Mockup (`오브젝트 > 목업 > 만들기` / `Object > Mockup > Make`)
Preview your flat 2D logo or label wrapped naturally onto realistic 3D packaging, pouches, mugs, tote bags, or T-shirts!
1. Place a photo of a blank pouch/bag/box (or choose from Illustrator's built-in Adobe Stock Mockup library in `윈도우 > 목업 / Window > Mockup`).
2. Place your flat vector logo/artwork on top of the photo.
3. Select BOTH -> `오브젝트 > 목업 > 만들기 (Object > Mockup > Make)`.
4. Illustrator automatically detects the 3D surface curvature and wraps your vector artwork naturally onto folds and curves — AND your vector remains **100% live and editable** (move, rotate, scale, or change colors directly on the 3D object!).
