# 01. Workspace, New Documents, Navigation & Artboards (Illustrator 2025–2026)

## 1. Creating a New Document (새 문서 만들기)
- **Menu**: `파일 > 새로 만들기 (File > New)`
- **Shortcut**: `Ctrl + N` (Mac: `Cmd + N`)

### Critical Settings Beginners Must Choose Right
1. **Color Mode & Resolution (색상 모드 & 래스터 효과)**:
   - **Web / Detail Page / SNS / Banner (웹·상세페이지·SNS)**:
     - Profile: `웹 (Web)` or `모바일 (Mobile)`
     - Units: `픽셀 (Pixels / px)`
     - Color Mode: `RGB 색상 (RGB Color)`
     - Raster Effects: `화면 72 ppi (Screen 72 ppi)`
   - **Print / Packaging / Business Card / Sticker / Poster (인쇄·패키지·스티커)**:
     - Profile: `인쇄 (Print)`
     - Units: `밀리미터 (Millimeters / mm)`
     - Color Mode: `CMYK 색상 (CMYK Color)`
     - Raster Effects: `고해상도 300 ppi (High 300 ppi)`
     - **Bleed (도련)**: Set `상/하/좌/우 모두 3mm` (red outer line outside the artboard; extend background colors/images out to the red line so white edges never appear after paper cutting).
2. **Changing Color Mode Later**:
   - `파일 > 문서 색상 모드 > CMYK 색상 / RGB 색상 (File > Document Color Mode > CMYK / RGB Color)`.
   - Warning: Converting RGB to CMYK dulls neon blues, bright greens, and vivid pinks slightly — always design print work in CMYK from the start.

---

## 2. Recommended Beginner Workspace Setup (작업 영역 세팅)
- **Menu**: `윈도우 > 작업 영역 > 필수 클래식 (Window > Workspace > Essentials Classic)`
- **Why Essentials Classic instead of Essentials (`필수`)?**
  - `필수 클래식 (Essentials Classic)` shows the **Top Control Bar (상단 컨트롤 막대)** directly below the menu bar, giving instant 1-click access to Fill/Stroke colors, Stroke weight, Font, Alignment, Opacity, and Width/Height (`W`/`H`) without hunting through side panels.
- **If panels disappear or get messy**:
  - `윈도우 > 작업 영역 > 필수 클래식 재설정 (Window > Workspace > Reset Essentials Classic)` instantly restores everything to factory layout.
- **Essential Panels to Keep Open (`윈도우 / Window`)**:
  - `속성 (Properties)` — context-aware controls for whatever is selected
  - `레이어 (Layers)` (`F7`) — object stack, locking, visibility
  - `정렬 (Align)` (`Shift + F7`) — crisp centering & spacing
  - `패스파인더 (Pathfinder)` (`Shift + Ctrl + F9`) — combine/cut shapes
  - `견본 (Swatches)` & `선 (Stroke)` (`Ctrl + F10`)
- **Contextual Task Bar (상황별 작업 표시줄 — 2024–2026)**:
  - Floating mini-bar that appears below your selected object with 1-click buttons (`Generative Shape Fill`, `Mockup`, `Image Trace`, `Expand`, `Recolor`, `Lock`, `Group`).
  - Toggle on/off via `윈도우 > 상황별 작업 표시줄 (Window > Contextual Task Bar)`. Pin its position using the `...` menu on the bar if it gets in your way.

---

## 3. Navigation: Pan, Zoom & View Modes (화면 이동·확대·보기)
- **Pan (화면 이동 — 손 도구)**: Hold `Spacebar` + drag with mouse (works temporarily inside almost any tool — except while typing text, where `Alt + Space` works).
- **Zoom In / Out (확대/축소)**:
  - `Alt + 마우스 휠 위/아래` (Mac: `Option + 스크롤`) — fastest method!
  - `Ctrl + +` / `Ctrl + -` (Mac: `Cmd + +` / `Cmd + -`)
  - `Z` tool: drag right to zoom in smoothly (Animated Zoom), drag left to zoom out.
- **Fit Artboard to Screen (대지 화면에 맞추기)**: `Ctrl + 0` (Mac: `Cmd + 0`)
- **Fit ALL Artboards in Window (모든 대지 한눈에 보기)**: `Ctrl + Alt + 0` (Mac: `Cmd + Option + 0`)
- **Actual 100% Size (100% 실제 크기)**: `Ctrl + 1` (Mac: `Cmd + 1`)
- **Outline View vs GPU Preview (윤곽선 보기 토글)**:
  - `Ctrl + Y` (Mac: `Cmd + Y`) toggles between normal colored preview and bare wireframe outlines (`윤곽선`).
  - **#1 Beginner Panic**: Pressing `Ctrl + Y` by accident makes all colors and images vanish into thin black lines. Press `Ctrl + Y` once more to restore colors immediately!
- **Trim View (트림 보기 — 인쇄 재단 후 미리보기)**:
  - `보기 > 트림 보기 (View > Trim View)` hides everything extending outside the artboard (including bleed) so you see the clean final trimmed piece.

---

## 4. Rulers, Guides, Grids & Snapping (눈금자·안내선·스마트 가이드)
- **Show/Hide Rulers (눈금자)**: `Ctrl + R` (Mac: `Cmd + R`). Right-click directly on the ruler to switch units (`mm`, `cm`, `px`, `pt`) instantly!
- **Create a Guide (안내선 꺼내기)**: Drag out from the top ruler (horizontal guide) or left ruler (vertical guide) onto the canvas.
- **Turn Any Shape into a Guide**: Select shape -> `보기 > 안내선 > 안내선 만들기 (View > Guides > Make Guides)` (`Ctrl + 5`).
- **Lock / Unlock Guides (안내선 잠금/해제)**: `Ctrl + Alt + ;` (Mac: `Cmd + Option + ;`)
- **Show / Hide Guides (안내선 숨기기/보이기)**: `Ctrl + ;` (Mac: `Cmd + ;`)
- **Smart Guides (스마트 가이드 — 핑크색 자동 정렬선)**: `Ctrl + U` (Mac: `Cmd + U`). **ALWAYS keep Smart Guides ON** for beginners — it snaps centers, edges, tangent points, and perpendicular angles (enhanced in 2025–2026) automatically.
- **Snap to Grid / Snap to Pixel Gotcha**:
  - If an object jumps awkwardly in rigid steps when you try to nudge it slightly, check `보기 > 픽셀에 물리기 (View > Snap to Pixel)` or `격자에 물리기 (Snap to Grid)` and **turn them OFF**!

---

## 5. Artboards — Multiple Pages in One File (대지 관리 — 2025–2026 강화)
An **Artboard (대지)** is a single printable/exportable page (e.g., Front, Back, Banner 1:1, Banner 9:16 all inside one `.ai` file).
- **Artboard Tool (대지 도구)**: `Shift + O`
- **Core Actions in `Shift + O` mode**:
  - **Resize**: Drag corner handles or type exact `W` and `H` in the top Control Bar / Properties panel.
  - **Duplicate Artboard WITH artwork**: Hold `Alt` (Mac: `Option`) and drag the artboard! (Check top bar icon `대지와 함께 아트워크 이동/복사 (Move/Copy Artwork with Artboard)` is toggled ON.)
  - **Delete Artboard**: Click artboard -> press `Delete` (or trash icon in `윈도우 > 대지 (Window > Artboards)` panel).
  - **Exit Artboard Tool**: Press `V` (Selection Tool) or `Esc`.
- **Illustrator 2025–2026 Artboard Upgrades**:
  - **Artboard Background Color**: Assign a visual background color per artboard directly in the Artboard Options / Properties panel (great for previewing white logos on dark backgrounds without creating dummy background rectangles!).
  - **Artboard Lock**: Lock an artboard directly in the Artboards panel so you never accidentally shift its boundaries while selecting artwork.
  - **On-Canvas Rename**: Double-click an artboard's name tag directly on the canvas in `Shift + O` mode to rename it cleanly (the name becomes the exported filename in `Export for Screens`!).
  - **Rearrange All Artboards**: Click `모두 재정렬 (Rearrange All)` inside the Artboards panel to snap messy pages into a neat grid with exact spacing (`20mm` or `100px`).
