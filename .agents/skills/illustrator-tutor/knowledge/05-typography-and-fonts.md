# 05. Typography, Fonts, Korean Line Breaks & Retype (Illustrator 2025–2026)

## 1. Point Type vs Area Type (포인트 문자 vs 영역 문자 — 초보 필수 구분!)
Press **`T`** (`문자 도구 / Type Tool`):
- **Point Type (`포인트 문자` — Single Click)**:
  - Click once and start typing. Best for **headlines, logos, short labels, badges (`세이프온 패드`, `100매`)**.
  - Dragging the corner stretches/scales the text itself (always hold **`Shift`** so letters don't get squished!).
- **Area Type (`영역 문자` — Click & Drag a Box)**:
  - Drag a rectangular box, then type/paste body paragraphs (e.g., product ingredients, usage instructions, cautions on a side gusset).
  - Dragging the box corner **reflows lines** without stretching the font!
  - **Red Plus (`[+]`) at bottom-right of text box**: Means **Overset Text (넘친 글자)** is hidden! Drag the box taller or shrink the font size until the red `+` disappears.
- **Convert Between Point & Area Type**: Double-click the small round circle sticking out on the right side of the text bounding box (or `문자 > 영역 문자로 변환 / 포인트 문자로 변환`).

---

## 2. Type on a Path (곡선·원 따라 글자 쓰기)
1. Draw a circle or curved wave path (`L` or `P`).
2. Hold the `T` icon -> choose **`패스 상의 문자 도구 (Type on a Path Tool)`**.
3. Click directly on the path edge -> type your text!
4. **Flip text inside/outside or slide along the curve**: Switch to Selection Tool (`V`) -> drag the 3 thin vertical bracket lines (`Start`, `Center`, `End`) on the path. Drag the **Center bracket across the path line** to flip text upside-down/right-side-up cleanly.
5. Adjust alignment via `문자 > 패스 상의 문자 > 패스 상의 문자 옵션 (Type > Type on a Path > Type on a Path Options)` (set `패스에 정렬: 가운데 / Center` for balanced circular badges!).

---

## 3. Character, Paragraph & Korean Typography (2025–2026 강화)
Open `문자 (Character)` (`Ctrl + T`) and `단락 (Paragraph)` (`Ctrl + Alt + T`).
- **Font Size (`크기`)**: `Ctrl + Shift + >` (bigger) / `Ctrl + Shift + <` (smaller).
- **Leading (`행간` — line spacing)**: `Alt + Up / Down Arrow`. Good Korean body copy default: `1.4x–1.6x` font size (e.g., `10pt` text -> `15pt` leading).
- **Tracking (`자간` — overall letter spacing)**: `Alt + Left / Right Arrow`. Korean display headlines often look cleaner slightly tightened (`-20` to `-40`).
- **Kerning (`커닝` — gap between 2 specific letters)**: Click cursor between two letters -> `Alt + Left / Right Arrow` (set Kerning dropdown to `시각적 (Optical)` for clean logos).
- **Korean Typography Line Breaks (Illustrator 2025–2026 Upgrade)**:
  - Improved Korean line-breaking controls inside Area Type boxes allow cleaner word/syllable wrapping without awkward orphaned Hangul syllables at line starts/ends. Check `단락 (Paragraph)` panel menu `≡` -> `어절 줄바꿈 / Kinsoku & Mojikumi` settings for neat Korean product info cards!
- **Enhanced Font Browser (2025–2026)**:
  - Directly browse, preview, filter (Sans, Serif, Rounded, Korean), and activate **Adobe Fonts** and Creative Cloud Libraries right inside the Character font dropdown without leaving Illustrator!

---

## 4. Create Outlines (`윤곽선 만들기` — 인쇄 필수 과정!)
- **What it does**: Converts live editable text into permanent vector shapes (`<path>`). Once outlined, the text **never breaks or substitutes fonts** even on a print shop computer that does not have your font installed!
- **Menu**: `문자 > 윤곽선 만들기 (Type > Create Outlines)`
- **Shortcut**: **`Ctrl + Shift + O`** (Mac: **`Cmd + Shift + O`**)
- **GOLDEN RULE (절대 실수 방지!)**:
  1. **ALWAYS save an editable backup FIRST** (e.g., `filename_editable.ai` or duplicate your text layer and hide it) BEFORE pressing `Ctrl + Shift + O`! Once outlined and saved, you CANNOT re-type typos!
  2. To check if ANY live text remains before sending to print: `문자 > 글꼴 찾기/바꾸기 (Type > Find/Replace Font)` — if the list is empty, 100% of fonts are safely outlined!

---

## 5. Variable Fonts, Retype & Missing Fonts
- **Variable Fonts (`가변 글꼴` — `TTv` icon)**: Click the tiny slider icon next to the font style dropdown to smoothly tune **Weight (`두께`)**, **Width (`너비`)**, or **Slant (`기울기`)** continuously instead of fixed Bold/Regular steps.
- **Retype (`다시 입력` — 이미지 속 폰트 찾기 & 수정!)**:
  - Have a JPG/PNG screenshot or flattened logo whose font you don't know?
  - Select the raster image -> `문자 > 다시 입력(베타) (Type > Retype)` (or `윈도우 > 문자 > 다시 입력`).
  - Illustrator scans the text inside the image, suggests matching **Adobe Fonts** and local fonts, AND can convert the raster text into live editable text!
- **Missing Fonts Dialog (`누락된 글꼴` — 파일 열 때 핑크색 하이라이트가 뜰 때)**:
  - Pink highlight behind text means your PC lacks that font.
  - Option 1: Click **`글꼴 활성화 (Activate Fonts)`** if it is on Adobe Fonts.
  - Option 2: Install the free `.ttf`/`.otf` font on Windows (right-click `.ttf` -> `모든 사용자용으로 설치 / Install for all users`), then reopen Illustrator.
  - Option 3: Replace cleanly via `문자 > 글꼴 찾기/바꾸기 (Type > Find/Replace Font)`.
- **Korean Commercial & BI/CI Font Safety Reminder**:
  - Free for body copy does NOT always mean free for logos/packaging BI/CI! Safe commercial + BI/CI Korean fonts include **Pretendard**, **NanumSquareRound**, **Cafe24 Ssurround**, and **Gmarket Sans**. Always verify license terms before using a font in a brand trademark/logo.
