# 08. Adobe Illustrator 2025–2026 (v29–v31) Latest & AI Features Guide

Adobe Illustrator received major workflow, precision, and Adobe Firefly AI upgrades across 2025 and 2026. Beginners can save hours using these tools — as long as they know how to keep the output print-safe!

---

## 1. Generative AI Vector Tools (Powered by Adobe Firefly)

### A. Text to Vector Graphic (`텍스트를 벡터 그래픽으로`)
Open via `윈도우 > 텍스트를 벡터 그래픽으로 (Window > Text to Vector Graphic)` or the Contextual Task Bar.
- **4 Generation Modes**:
  1. `피사체 (Subject)`: Isolated single object/mascot/product sketch with transparent background.
  2. `장면 (Scene)`: Full background illustration filling a rectangle.
  3. `아이콘 (Icon)`: Minimalist flat UI/packaging icons (great for matching benefit icons!).
  4. `패턴 (Pattern)` *(also accessible via `Text to Pattern`)*: Seamless repeating patterns saved directly to Swatches!
- **Pro Tip for Brand Consistency**: Use **`스타일 참조 (Style Reference)`** picker to click an existing icon or illustration on your artboard so newly generated icons match your brand's exact line weight and palette!

### B. Generative Shape Fill (`생성형 모양 채우기` — Beta / 2025–2026)
Fill ANY custom closed vector outline (e.g., a dog silhouette, a curved package wave, a badge) with scalable vector artwork that conforms to the boundary!
1. Select your closed shape -> click **`생성형 모양 채우기 (Generative Shape Fill)`** on the Contextual Task Bar or Properties panel.
2. Type a short description (e.g., *"minimalist botanical leaves and paw prints"*).
3. **Key Controls**:
   - **Shape Strength (`모양 강도`)**: `Tight` hugs your exact silhouette boundary; `Loose` lets details breathe organically.
   - **Detail (`세부 묘사`)**: Dial DOWN (`Low–Medium`) for clean packaging/print logos so anchor points stay tidy!
   - **Color & Tone (`색상 및 톤`)**: Lock your brand palette or attach a Style Reference.

### C. Generative Expand (`생성형 확장` — 인쇄 도련 3mm 자동 채우기 치트키!)
Have a vector illustration or background that stops right at the edge of the artboard, leaving NO `3mm` print bleed (`도련`)?
1. Select the artwork or expand the artboard edge.
2. Run **`생성형 확장 (Generative Expand)`** from the Contextual Task Bar / Properties panel.
3. Illustrator seamlessly extends the vector artwork outward into the empty margin/bleed area automatically!

### D. Turntable (`턴테이블` — Beta, 2025–2026)
Rotate a flat 2D vector character, mascot, or product illustration across multiple angles (up to ~74 views / ~240° horizontal rotation & vertical tilt) **without redrawing from scratch**!
1. Group your 2D vector illustration (`Ctrl + G`).
2. Go to `오브젝트 > 생성형 > 턴테이블 (Object > Generative > Turntable)` (or click `Turntable` on the Contextual Task Bar).
3. Scrub the horizontal/vertical angle sliders to inspect front, 3/4, side, and back views.
4. Click to extract the desired angle as **100% editable vector paths** on your artboard! *(Ideal for turning a front-facing mascot puppy into a 3/4 view for a side gusset or social media animation!)*

### E. AI Assistant (`AI 어시스턴트` — Beta, late 2026)
Natural-language helper panel inside Illustrator that automates repetitive multi-step tasks (organizing messy unnamed layers, batch content edits, preparing print-ready checklists) via plain prompts.

### Print Safety Warning for ALL AI-Generated Vectors
Firefly vector outputs often contain hundreds of tiny micro-shapes or RGB gradients. Before sending to a print shop:
1. Convert document to CMYK (`File > Document Color Mode > CMYK`) and check color shift.
2. Run `오브젝트 > 패스 > 단순화 (Object > Path > Simplify)` if anchor points are excessive.
3. Expand any live generative containers via `오브젝트 > 확장 (Object > Expand)` so old RIP machines at print factories render them cleanly.

---

## 2. Non-AI Precision & Workflow Upgrades (2025–2026)

### A. Dimension Tool (`치수 도구` — 패키지 도면 치수선 자동 생성!)
Finally built natively into Illustrator (no third-party CAD plugins needed!):
- Find **`치수 도구 (Dimension Tool)`** in the Toolbar (under `...` Edit Toolbar if hidden).
- Hover over any edge, width, height, radius, or angle -> click and drag outward to drop an **exact architectural dimension line** (`250 mm`, `140 mm`, `R 12 mm`, `45°`)!
- Customize units (`mm`/`cm`/`px`), decimal precision, arrow style, and font size in the `치수 도구 옵션` panel. All dimension lines auto-group into a dedicated `Dimensions` layer so you can hide them easily before final print export!

### B. Objects on Path (`패스 위의 오브젝트`)
Attach, evenly space, rotate, flip, and dynamically re-order multiple icons/badges along ANY straight, curved, or circular path via `오브젝트 > 패스 위의 오브젝트 (Object > Objects on Path)`.

### C. Quick Pen Tool (`빠른 펜 도구` — Beta)
Beginner-friendly alternative to the classic Pen Tool (`P`) that lets you draw smooth curves, circular arcs, and sharp corners intuitively without manually dragging Bezier handles.

### D. Enhanced Gradients: Gradient Dither & Perceptual Blending
- **Gradient Dither (`그레이디언트 디더링`)**: Eliminates visible stepped banding on smooth backgrounds and print gradients.
- **Perceptual Blending (`지각적 색상 블렌딩`)**: Prevents muddy gray midpoints when blending opposite colors (e.g., orange-to-blue).

### E. Artboard & Snapping Upgrades (2025–2026)
- **Artboard Background Color** (visual canvas color without dummy rectangles), **Artboard Lock**, and **On-Canvas Rename** (double-click artboard title in `Shift + O` mode).
- **Tangent & Perpendicular Smart Snapping**: Snap lines cleanly tangent or 90° perpendicular to existing curves automatically when Smart Guides (`Ctrl + U`) are enabled.

### F. Korean Typography Line Breaks & Fast Save
- **Improved Korean Line Breaking**: Cleaner Hangul word/line wrapping inside Area Type boxes for Korean packaging copy and posters.
- **Fast Save (`빠른 저장`)**: Incremental saving updates only modified parts of large/complex `.ai` files instead of rewriting the entire file, cutting save wait times dramatically.
