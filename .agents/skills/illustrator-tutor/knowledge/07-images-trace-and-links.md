# 07. Placing Images, Link vs Embed, Cropping & Image Trace

## 1. Placing Photos into Illustrator (`가져오기`)
- **Menu**: `파일 > 가져오기 (File > Place)` (`Ctrl + Shift + P` / Mac: `Cmd + Shift + P`).
- **Click & Drag** to draw the exact size you want immediately (avoiding giant 4000px photos exploding across your artboard!).
- **Never Copy-Paste Screenshots Blindly for Print**: Always use `Place` with original high-resolution files (`>= 300 DPI` at final print `mm` size).

---

## 2. Link vs Embed (`링크` vs `포함` — 남에게 파일 보낼 때 사진 사라지는 원인 1위!)
Open **`윈도우 > 링크 (Window > Links)`** to inspect every image inside your `.ai` document.

| Status | Visual Cue | Meaning | When to Use |
| :--- | :--- | :--- | :--- |
| **Linked (`링크됨`)** | Big blue **`X`** across selected image; no icon in Links panel | Illustrator only remembers the file path on YOUR PC. **If you email/KakaoTalk just the `.ai` file, the recipient sees "Missing Link" blank boxes!** | Working locally on huge multi-photo layouts to keep `.ai` file size small. |
| **Embedded (`포함됨`)** | No `X`; tiny square-with-triangle icon in Links panel | Image pixels are saved **inside** the `.ai` file itself. Safe to send as a standalone file! | **Always Embed before sending `.ai` to printers, clients, or coworkers** (or use `파일 > 패키지 / File > Package` to bundle all links + fonts into one zip folder). |

### How to Embed All Images in 3 Seconds
1. Open `윈도우 > 링크 (Window > Links)`.
2. Select all un-embedded images (`Shift + Click`).
3. Click the Links panel hamburger menu `≡` -> **`이미지 포함 (Embed Image(s))`** (or click the **`포함 (Embed)`** button in the top Control Bar / Properties panel).

### Check Real Print Resolution (`유효 PPI` — 흐릿한 인쇄 방지!)
Click any image in the Links panel -> expand `링크 정보 (Link Info)` -> check **`유효 PPI (Effective PPI)`**:
- **Print (`인쇄`)**: Must be **`>= 300 ppi`** (250–300 ppi acceptable; `< 150 ppi` will print blurry/pixelated!).
- **Web (`웹/상세페이지`)**: `72–150 ppi` is fine.

---

## 3. Cropping Images (`이미지 자르기`)
You don't need Photoshop just to trim excess margins off a placed photo!
1. Select the placed photo with `V`.
2. Click **`이미지 자르기 (Crop Image)`** on the top Control Bar or Properties panel (or `오브젝트 > 이미지 자르기 / Object > Crop Image`).
3. Drag the crop handles to frame the area you want -> click **`적용 (Apply)`** (or press `Enter`).
- *Note*: `Crop Image` permanently discards cropped pixels (great for shrinking file size). If you want non-destructive adjustable cropping, use a **Clipping Mask (`Ctrl + 7`)** instead!

---

## 4. Image Trace (`이미지 추적` — JPG/PNG 로고·스케치를 깔끔한 벡터로 따기)
Have a raster JPG/PNG brand logo (like a flat badge or black-and-white stamp) and need crisp infinitely scalable vectors?

### Step-by-Step Clean Vector Trace
1. Place the highest-resolution JPG/PNG logo you have (`File > Place`).
2. Select the image -> open **`윈도우 > 이미지 추적 (Window > Image Trace)`** (do NOT just click the default button blindly — open the panel to control quality!).
3. Choose the matching **Preset (`사전 설정`)**:
   - **2–6 color flat brand logo**: `3색 / 6색 (3 Colors / 6 Colors)` or `제한된 색상 (Limited Color)`
   - **Black & white stamp / line art / barcode**: `흑백 로고 (Black and White Logo)` or `선화 (Line Art)`
   - **Colorful cartoon illustration**: `16색 (16 Colors)`
4. **CRITICAL Cleanliness Tweaks (expand `고급 / Advanced` inside Image Trace)**:
   - Check **`흰색 무시 (Ignore Color: White)`** (or in 2025–2026: click the `투명도 / Ignore Color` eyedropper) so the white square background is NOT traced as an annoying white rectangle!
   - Increase **`패스 (Paths)`** (`60%–85%`) for tighter fidelity, adjust **`노이즈 (Noise)`** (`15–40 px`) to delete tiny stray speckles, and turn **`곡선 맞춤 / 모퉁이 (Corners)`** up for sharp logo typography.
   - *(2025–2026 Improvement)*: Enhanced Image Trace preserves gradients and transparency cleanly when enabled!
5. **Finalize into Editable Vectors**:
   - Click **`확장 (Expand)`** on the top Control Bar / Properties panel!
   - Now press `Ctrl + Shift + G` (`그룹 해제 / Ungroup`) to select and recolor/delete individual shapes!
- **Honest Limit**: Image Trace works great on **flat logos, icons, and crisp sketches**, but NEVER looks good on **photorealistic photos (dogs, treats, people)** — keep photos as high-res `>= 300 ppi` raster images instead.

---

## 5. Document Raster Effects Settings (`문서 래스터 효과 설정`)
Whenever you use Drop Shadows, Blurs, Outer Glows, or 3D effects inside Illustrator, Illustrator renders those effects as pixels behind the scenes.
- Check via **`효과 > 문서 래스터 효과 설정 (Effect > Document Raster Effects Settings)`**:
  - Print files: **`고해상도 (300 ppi)`** + Background: **`투명 (Transparent)`**
  - Web files: **`화면 (72 ppi)`** or `중간 (150 ppi)`
- If a printed drop shadow looks blocky/pixelated, this setting was accidentally left at `72 ppi`!
