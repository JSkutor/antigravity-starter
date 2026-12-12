# 03. Shapes, Pen Tool, Curvature, Pathfinder & Objects on Path

## 1. Basic Shapes & Live Corners (도형 & 모서리 둥글게)
- **Rectangle (`사각형`)**: `M` | **Ellipse (`원형`)**: `L` | **Line Segment (`선분`)**: `\`
- **Polygon (`다각형`) / Star (`별`) / Rounded Rectangle**: Click and hold the `M` icon in the toolbar.
- **Precision Modifiers while dragging**:
  - Hold **`Shift`**: Perfect square or perfect circle (1:1 aspect ratio).
  - Hold **`Alt` (Mac: `Option`)**: Draw outward from the center point.
  - Hold **`Spacebar` while still holding mouse button**: Reposition the shape on the fly before releasing!
  - Press **`Up / Down Arrow`** while dragging Polygon or Star: Add/subtract sides or star points live!
  - **Exact Size Dialog**: Simply **single-click** the canvas with `M` or `L` to type exact `mm` or `px` dimensions (`250 mm × 300 mm`).
- **Live Corners (라이브 모퉁이 — 둥근 사각형 만들기)**:
  - Select a rectangle with `V` or `A` -> tiny round target widgets (`◎`) appear inside each corner -> drag inward to round all 4 corners smoothly!
  - To round **only ONE corner**: use Direct Selection (`A`), click that single corner's widget, and drag (or double-click the widget to choose chamfer/inverted corner & exact radius).
  - *If Live Corner widgets are missing*: `보기 > 모퉁이 위젯 표시 (View > Show Corner Widget)`.

---

## 2. Drawing Curves Without Pain: Curvature, Quick Pen & Pen Tool

### Option A (Easiest for Beginners): Curvature Tool (`곡률 도구` — `Shift + ~`)
- Click to drop smooth curve points automatically — **no handle dragging required!**
- **Double-click** any point to switch between a smooth curve point and a sharp corner point (`Alt + Click` while drawing also drops a sharp corner).
- Click anywhere on an existing line to insert a new bend point; select a point and press `Delete` to remove it.

### Option B (New in 2025–2026): Quick Pen Tool (`빠른 펜 도구` — Beta)
- Bridges freehand drawing and mathematical Bezier precision: draws clean straight lines, circular arcs, and tangent curves intuitively without manually wrestling direction handles. Available in Illustrator on the web and desktop beta toolbars.

### Option C (Industry Standard): Classic Pen Tool (`펜 도구` — `P`)
- **Straight Line**: Click -> move -> click (hold `Shift` for 0°/45°/90° locks).
- **Smooth Curve**: Click **and drag** to pull out direction handles (pull handles about 1/3 the length of the curve in the direction the curve is heading).
- **Sharp Turn After a Curve (초보 필수 팁!)**: After dragging a curve handle, **click once on the anchor point you just made** (or hold `Alt` and drag the outgoing handle) to break the handle so the next segment starts straight or turns sharply!
- **Finish an Open Path (끝내기)**: Press **`Esc`** or **`Enter`** (or `Ctrl + Click` empty space).
- **Close a Shape**: Hover over the very first anchor point until a tiny circle (`o`) appears next to the pen cursor, then click.
- **Convert Anchor Point (`기준점 도구`)**: `Shift + C` — click a curved anchor to make it sharp, or click-and-drag a sharp anchor to pull out smooth handles.

---

## 3. Combining & Cutting Shapes: Shape Builder vs Pathfinder

### Shape Builder Tool (`도형 구성 도구` — `Shift + M`) — #1 Beginner Favorite!
Way more intuitive than Pathfinder for merging or subtracting overlapping shapes:
1. Draw 2 or more overlapping shapes (e.g., circles forming a cloud, or a wave intersecting a package rectangle).
2. Select ALL of them with `V`.
3. Press **`Shift + M`** (`도형 구성 도구`).
4. **Merge (합치기)**: Drag straight across the regions you want to unite (cursor shows `+`).
5. **Subtract / Delete (빼기/지우기)**: Hold **`Alt` (Mac: `Option`)** (cursor shows `-`) and click or drag across unwanted overhanging pieces!
   - *Best use*: Trimming a curved bottom wave cleanly to match a rectangular packaging artboard!

### Pathfinder Panel (`패스파인더` — `윈도우 > 패스파인더` / `Shift + Ctrl + F9`)
- **모양 모드 (Shape Modes — Top Row)**:
  1. `합치기 (Unite)`: Fuses all selected shapes into one single outer silhouette.
  2. `앞면 오브젝트 제외 (Minus Front)`: Punches the top shape out of the bottom shape (e.g., punching a carry-handle hole out of a polybag!).
  3. `교차 영역 (Intersect)`: Keeps ONLY the overlapping area.
  4. `교차 영역 제외 (Exclude)`: Punches out the overlap.
- **패스파인더 (Pathfinders — Bottom Row)**:
  - `나누기 (Divide)`: Slices every overlapping line into separate pieces (result is Grouped -> press `Ctrl + Shift + G` to ungroup and delete/recolor individual pieces).
- **Non-Destructive Tip**: Hold `Alt` while clicking any Shape Mode button to create a live **Compound Shape** you can still adjust later (click `확장 / Expand` when finalized).

---

## 4. Essential Path Operations (`오브젝트 > 패스` / `Object > Path`)
- **Offset Path (`패스 이동` — `오브젝트 > 패스 > 패스 이동` / `Object > Path > Offset Path`)**:
  - Creates a perfectly parallel outer or inner contour (e.g., `+3mm` white die-cut sticker outline around a puppy illustration, or `-5mm` inner safe-zone frame!).
- **Outline Stroke (`윤곽선` — `오브젝트 > 패스 > 윤곽선` / `Object > Path > Outline Stroke`)**:
  - Converts a stroked line into a filled closed shape (essential before merging icons with Pathfinder or sending logos to print/cutters so stroke thickness never changes!).
- **Simplify (`단순화` — `오브젝트 > 패스 > 단순화` / `Object > Path > Simplify`)**:
  - Reduces messy jagged anchor points into smooth minimal curves (great after Image Trace or Pencil drawing).
- **Join (`연결` — `Ctrl + J`)**: Connects two open endpoints into one closed path.
- **Scissors (`가위 도구` — `C`)**: Click directly on a path edge to snip an open line into two parts.
- **Knife (`나이프 도구`)**: Freehand slice a closed shape into separate closed pieces (hold `Alt` for straight cuts, `Alt + Shift` for horizontal/vertical cuts).
- **Eraser (`지우개 도구` — `Shift + E`)**: Erases through selected paths while automatically keeping edges closed!

---

## 5. Objects on Path (`패스 위의 오브젝트` — Illustrator 2025–2026)
Instead of wrestling with old Blend/Scatter Brush workarounds to arrange icons, stars, beads, or text badges along a curve or circle:
1. Draw any path (circle, wave, arc) and place the objects you want to arrange.
2. Select the `패스 위의 오브젝트 도구 (Objects on Path Tool)` (nested under Rotate/Scale or via `오브젝트 > 패스 위의 오브젝트 > 첨부 / Object > Objects on Path > Attach`).
3. Click the target path — Illustrator evenly distributes all objects along the curve!
4. **Live Controls on the Path**:
   - Drag the start/end brackets to adjust span and spacing.
   - Flip orientation (inside vs outside the curve) or lock upright rotation (`Keep Upright`) in the Properties panel / Contextual Task Bar.
   - Add, swap, or drag individual items along the path dynamically without breaking alignment.
