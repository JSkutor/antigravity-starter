# 04. Color, Swatches, Strokes, Gradients & Recolor (Illustrator 2025–2026)

## 1. Fill vs Stroke Basics (면과 선 — 가장 기본이자 가장 흔한 실수)
Look at the bottom of the left Toolbar:
- **Solid Square (면 / Fill)**: Interior color of a shape or text.
- **Hollow Frame (선 / Stroke)**: Outline border color.
- **Critical Shortcuts**:
  - **`X`**: Toggle focus between Fill and Stroke (whichever box sits in front receives the color you pick!).
  - **`Shift + X`**: Swap Fill and Stroke colors instantly!
  - **`/` (Slash)**: Set active Fill or Stroke to **None (없음 / 투명)**!
  - **`D`**: Reset to Default (White Fill + 1pt Black Stroke).
- **Beginner Trap**: Clicking a swatch and wondering why the outline changed instead of the fill -> check whether the **Stroke box** was accidentally in front, then press `X`!

---

## 2. Swatches & Global Colors (견본 & 글로벌 색상 — 실무 시간 절약 치트키)
Open `윈도우 > 견본 (Window > Swatches)`.
- **Global Color (글로벌 색상 — 우측 하단에 흰 삼각형 표시)**:
  - Double-click any swatch -> check **`글로벌 (Global)`**.
  - When you later edit that single swatch (e.g., shifting `#F37021` orange or a brand brown slightly warmer), **EVERY object across ALL artboards using that swatch updates automatically in 1 click!**
- **Entering Exact Hex or CMYK**:
  - Double-click the Fill square in the Toolbar (`색상 피커 / Color Picker`) -> type Hex code (`#F37021`) at the bottom `#` field, OR open `윈도우 > 색상 (Window > Color)` (`F6`), click hamburger menu `≡` -> choose `CMYK` or `RGB` sliders.
- **Spot Color (`별색` — Pantone / 칼선 / 백판용)**:
  - Double-click a swatch -> `색상 유형 (Color Type)` -> **`별색 (Spot Color)`**. Used for printing factory die-cut lines (`칼선`), gold foil (`금박`), or white underprint plates (`백판`).
- **Eyedropper Tool (`스포이드 도구` — `I`)**:
  - Select object A -> press `I` -> click object B to copy B's Fill, Stroke, Opacity, AND even Font style!
  - **Hold `Shift` + click with `I`**: Samples ONLY the pure color from a photo or gradient without overwriting your stroke/font settings.

---

## 3. Stroke Panel & Variable Width Tool (선 패널 & 가변 폭 도구)
Open `윈도우 > 선 (Window > Stroke)` (`Ctrl + F10`). Click `≡ > 옵션 표시 (Show Options)` if collapsed!
- **Weight (`두께`)**: Standard print minimum is `0.2mm` (~`0.57pt`); never use `0.05pt` hairline strokes for print.
- **Cap (`단면`) & Corner (`모퉁이`)**: Choose **Round Cap (`둥근 단면`)** + **Round Join (`둥근 연결`)** for friendly icons/illustrations (eliminates ugly sharp spikes!).
- **Align Stroke (`선 정렬`)**:
  - `가운데 (Center)` — default (splits half inside, half outside)
  - `안쪽 (Inside)` — keeps exact outer `mm` box dimensions intact!
  - `바깥쪽 (Outside)` — expands cleanly outward without shrinking interior space.
- **Dashed Line (`점선`)**: Check `점선` -> enter Dash (`4pt`) and Gap (`3pt`) — great for stitching borders (like logo patches) or dieline fold guides!
- **Scale Strokes & Effects Gotcha (`획 및 효과 크기 조절`)**:
  - If shrinking a logo makes the lines look super thick/bloated: press `Ctrl + K` (`편집 > 환경 설정 > 일반`) -> check **`획 및 효과 크기 조절 (Scale Strokes & Effects)`**!
- **Width Tool (`폭 도구` — `Shift + W`)**:
  - Click and drag directly on any stroked path to make it thicker in the middle and tapered to razor-sharp points at the ends (great for hand-drawn cartoon eyebrows, hair strands, or dynamic curves!).

---

## 4. Gradients — Including 2025–2026 Dither & Perceptual Blending
Open `윈도우 > 그레이디언트 (Window > Gradient)` (`Ctrl + F9`) and press **`G`** for the on-canvas Gradient Tool.
- **3 Gradient Types**:
  1. `선형 (Linear)`: Straight transition across an angle.
  2. `방사형 (Radial)`: Circular glow from center outward.
  3. `자유형 (Freeform Gradient)`: Drop color pins anywhere inside a shape for organic mesh-like shading!
- **Illustrator 2025–2026 Gradient Upgrades**:
  - **Gradient Dither (`그레이디언트 디더링`)**: Eliminates ugly stepped color stripes ("banding") on smooth backgrounds and large print gradients.
  - **Perceptual Blending (`지각적 혼합` / Perceptual Interpolation)**: Transitions between complementary colors (e.g., Orange to Blue or Yellow to Purple) smoothly without turning muddy gray in the middle!
  - **Ready-Made Presets & Enhanced Color Picker**: Quickly apply curated modern gradient presets directly from the Gradient panel.
- **Tip for Text Gradients**: Live text turns black if you click a gradient swatch directly. Either (a) add a New Fill inside the `모양 (Appearance)` panel (`Shift + F6`) above `Characters`, OR (b) outline text (`Ctrl + Shift + O`) and make a Compound Path (`Ctrl + 8`) so one continuous gradient spans across all letters!

---

## 5. Recolor Artwork & Generative Recolor (아트웍 다시 칠하기)
Want to test 5 different color themes on an entire illustration or packaging mockup in 10 seconds?
1. Select the artwork group.
2. Click `편집 > 색상 편집 > 아트웍 다시 칠하기 (Edit > Edit Colors > Recolor Artwork)` (or click the color wheel icon on the top Control Bar).
3. **Manual Recolor**: Drag handles on the color wheel (lock the link icon to rotate the entire harmony together!) or click `고급 옵션 (Advanced Options)` to remap exact individual colors (e.g., swap all yellow fills to mint).
4. **Generative Recolor (`생성형 다시 칠하기`)**: Type a mood prompt (e.g., *"warm autumn terracotta cafe"*, *"fresh pastel mint and butter"*) to generate instant color variations across complex vectors without breaking any shapes!

---

## 6. Transparency & Blending Modes (`투명도` — `Shift + Ctrl + F10`)
- Adjust overall `불투명도 (Opacity)` (`0%–100%`).
- **Useful Blending Modes**:
  - `곱하기 (Multiply)`: Makes white transparent and blends dark shadows naturally onto colored surfaces (essential for soft drop shadows on packaging!).
  - `스크린 (Screen)`: Makes black transparent for light glows/highlights.
- **Print Warning**: Heavy Transparency + Spot Colors can cause unexpected white boxes at cheap print shops — export using `PDF/X-4` (or flatten transparency cleanly) when printing!
