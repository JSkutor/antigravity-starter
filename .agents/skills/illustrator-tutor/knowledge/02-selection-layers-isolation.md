# 02. Selection, Groups, Layers & Isolation Mode

## 1. The 4 Selection Tools (선택 도구 4총사)
Mastering the difference between **V (Black Arrow)** and **A (White Arrow)** solves 50% of beginner frustration.

| Tool | Shortcut | What It Selects | Typical Use |
| :--- | :--- | :--- | :--- |
| **선택 도구 (Selection Tool)** — Black Arrow | `V` | Entire object or entire Group | Move, scale, rotate whole logo, box, or text block |
| **직접 선택 도구 (Direct Selection Tool)** — White Arrow | `A` | Individual anchor points, line segments, or 1 single object inside a Group | Pull one corner of a rectangle, round one corner, edit one path inside a group without ungrouping |
| **그룹 선택 도구 (Group Selection Tool)** — White Arrow+ | Hold `A` tool icon | Click 1x = single object; Click 2x = parent group; Click 3x = outer group | Step cleanly up nested groups inside complex vendor `.ai` / `.svg` files |
| **자동 선택 도구 (Magic Wand Tool)** | `Y` | All objects with similar Fill color (or Stroke) | Select all `#F37021` orange shapes at once (double-click `Y` icon to adjust Tolerance) |
| **올가미 도구 (Lasso Tool)** | `Q` | Freehand selection of scattered anchor points | Grab many uneven anchor points inside a detailed vector illustration |

### Power Selection Commands (실무 최강 선택 기능)
- **Select Same Color / Appearance (`선택 > 동일 > ...` / `Select > Same > ...`)**:
  - Click 1 object -> `선택 > 동일 > 칠 색상 (Select > Same > Fill Color)` or `선 두께 (Stroke Weight)` or `모양 (Appearance)`.
  - Best way to recolor 50 tiny icons or lines in 2 seconds!
- **Select All on Active Artboard**: `Ctrl + Alt + A` (Mac: `Cmd + Option + A`) — selects ONLY objects on the current page (unlike `Ctrl + A` which selects across all artboards).
- **Deselect Everything**: `Ctrl + Shift + A` (or click empty white space with `V`).
- **Select Object Hidden Underneath**: Hold `Ctrl` (Mac: `Cmd`) and click repeatedly to cycle through stacked objects underneath!

---

## 2. Groups & Isolation Mode (그룹 & 격리 모드)

### Grouping Basics
- **Group (그룹화)**: `Ctrl + G` (Mac: `Cmd + G`)
- **Ungroup (그룹 해제)**: `Ctrl + Shift + G` (Mac: `Cmd + Shift + G`) — repeat if nested groups exist!
- **Stacking Order (앞/뒤 순서 변경)**:
  - Bring to Front (맨 앞으로): `Ctrl + Shift + ]`
  - Bring Forward (한 단계 앞으로): `Ctrl + ]`
  - Send Backward (한 단계 뒤로): `Ctrl + [`
  - Send to Back (맨 뒤로): `Ctrl + Shift + [`

### Isolation Mode (격리 모드 — 초보자가 가장 자주 당황하는 기능!)
- **What happens**: Double-clicking a Group or Clipping Mask fades the rest of the canvas gray and shows a gray breadcrumb bar at the top (e.g., `Layer 1 > <Group>`). Everything outside becomes unclickable!
- **Why it is useful**: Lets you edit 1 item inside a group WITHOUT ungrouping and losing the group structure.
- **How to EXIT Isolation Mode**:
  1. Press **`Esc`** once or twice, OR
  2. Double-click empty white canvas outside the group, OR
  3. Click the left-pointing back arrow `←` at the far left of the top gray bar.
- **How to prevent accidental Isolation Mode**: `편집 > 환경 설정 > 일반 (Edit > Preferences > General)` (`Ctrl + K`) -> uncheck `두 번 클릭하여 격리 (Double Click to Isolate)`.

---

## 3. Layers Panel Mastery (레이어 패널 완벽 이해)
Open via `윈도우 > 레이어 (Window > Layers)` or press **`F7`**.

### Anatomy of a Layer Row
From left to right on each row in the Layers panel:
1. **Eyeball Icon (눈 모양)**: Toggle visibility on/off (`Alt + Click` eyeball = Solo only this layer, hide all others!).
2. **Blank Box (잠금 칸)**: Click to show a **Padlock (자물쇠)** — locked layers cannot be selected or moved.
3. **Disclosure Triangle (`>` / `v`)**: Expand to see every sub-group, path, and text inside the layer.
4. **Layer Name & Color Bar**: Double-click name to rename cleanly (e.g., `Layer_Background`, `Layer_Text`, `Layer_Dieline`).
5. **Target Circle (`○` / `◎`)**: Clicking the circle targets the layer/object for effects or appearance; **the small colored square to the far right** shows what is currently selected!
   - **Pro Move**: Drag that tiny colored selection square up or down to another layer to move selected objects between layers instantly!

### Converting Stacked SVG Groups into Top-Level Illustrator Layers (10-Second Trick!)
When you open a layered `.svg` (like one created by `design-to-svg`), Illustrator places all `<g id="Layer_...">` groups as sub-groups inside a single `Layer 1`. To turn them into real top-level layers:
1. Open `윈도우 > 레이어 (Window > Layers)` (`F7`).
2. Click the top `Layer 1` row to highlight it.
3. Click the **hamburger menu (`≡`)** at the top-right corner of the Layers panel.
4. Click **`레이어로 릴리스(순서) (Release to Layers (Sequence))`**.
5. Select all the newly released sublayers (`Shift + Click`), drag them slightly **above** `Layer 1`, and delete the empty `Layer 1`. Done!

---

## 4. Lock & Hide Shortcuts (잠금 & 숨기기)
- **Lock Selected Object**: `Ctrl + 2` (Mac: `Cmd + 2`)
- **Unlock ALL Locked Objects**: `Ctrl + Alt + 2` (Mac: `Cmd + Option + 2`)
  - *Note*: `Ctrl + Alt + 2` unlocks objects, NOT locked Layers (click the padlock icon in the Layers panel to unlock a Layer).
- **Hide Selected Object**: `Ctrl + 3` (Mac: `Cmd + 3`)
- **Show ALL Hidden Objects**: `Ctrl + Alt + 3` (Mac: `Cmd + Option + 3`)

---

## 5. Alignment & Distribution (정렬 & 균등 배분)
Open via `윈도우 > 정렬 (Window > Align)` (`Shift + F7`).

### The Hidden Setting That Makes Align Work Properly: "Align To" (`정렬 대상`)
Look at the bottom-right icon of the Align panel before clicking align buttons:
1. **선택 항목에 정렬 (`Align to Selection`)**: Aligns selected objects relative to each other's outer bounds.
2. **키 오브젝트에 정렬 (`Align to Key Object`)** — **Most Important Trick!**
   - Select 2 or more objects (`Shift + Click`), then **click ONE of the already-selected objects one more time** (without holding Shift). Its outline turns **thick blue**! That object is now anchored (won't move), and all other objects snap to it — AND you can type an exact gap (`10mm` or `20px`) under `간격 분산 (Distribute Spacing)`!
3. **대지에 정렬 (`Align to Artboard`)**: Snaps object(s) dead-center to the page (`가로 가운데 정렬` + `세로 가운데 정렬`).
