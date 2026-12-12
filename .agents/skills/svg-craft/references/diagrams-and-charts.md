# Reference: Architecture Diagrams, Flowcharts, Schematics & Technical SVG

Read this guide when authoring system architecture diagrams, flowcharts, state machines, wireframes, annotated callouts, schematics, or custom vector data graphics.

---

## 1. Always Build Diagrams Programmatically

Never eyeball coordinates for boxes, labels, and connectors by hand. Write a short deterministic Python script (`uv run python output/svg-craft/<slug>/build.py`) that defines:

1. **Layout Grid Constants**:
   - Explicit canvas `viewBox` (e.g., `0 0 1200 720` or `0 0 960 600`), outer margin (`>= 32–48`), column X positions, row Y positions, and consistent gutters (`>= 40–64` between connected nodes so arrowheads and edge labels have breathing room).
2. **Box Objects with Named Anchor Methods**:
   - Every node exposes exact coordinates: `top()`, `bottom()`, `left()`, `right()`, `center()`, plus port offsets (`top(0.3)`, `bottom(0.7)`) when multiple arrows connect to one side.
   - Connectors ALWAYS start and end strictly at computed box-boundary anchors — never hardcoded guestimates that float or pierce into node interiors.
3. **Orthogonal or Clean Curved Routing**:
   - Use orthogonal Manhattan paths (`H`/`V` with small rounded corners via quadratic arcs `Q`) or smooth cubic Bezier curves (`C`) with tangents perpendicular to the exit/entry face.
   - Never route an arrow straight through another box or through a text label.

---

## 2. Arrowheads & Markers (Flush Alignment)

Use explicit `<defs><marker>` arrowheads tuned so the arrow tip lands **exactly flush** on the target border without sticking past it:

```xml
<defs>
  <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5"
          markerWidth="7" markerHeight="7" orient="auto-start-reverse">
    <path d="M 1 1.5 L 9 5 L 1 8.5 z" fill="#475569"/>
  </marker>
</defs>
```

- Set `refX="9"` (the tip vertex) and pull the path endpoint back by `1–2` units if the target box has a thick stroke (`>= 2px`), so the arrowhead kisses the box border cleanly.
- Verify tight arrow tips with `svg_verify.py zoom --region x,y,w,h --scale 6 --grid`.

---

## 3. Text Measurement & Anti-Overflow Rules

Text overflow and overlapping labels are the #1 failure mode in AI-authored SVG diagrams:

1. **System Sans-Serif Stack**:
   - Use clean cross-platform stacks: `font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"` (or monospace for code/endpoints).
   - For Korean labels, include `'Apple SD Gothic Neo', 'Malgun Gothic', sans-serif`.
2. **Conservative Box Width Budgeting**:
   - Estimate width conservatively before rendering: Latin ~`0.62 * fontSize` per char, CJK/Korean ~`1.05 * fontSize` per char, plus at least `24–32px` horizontal padding inside every box.
   - Wrap long labels cleanly across 2 lines using centered `<tspan x="..." dy="...">` elements rather than shrinking fonts below `11px`.
3. **Edge Labels with Background Pill**:
   - Whenever placing text on or next to a connector line, put a solid background `<rect>` (matching canvas color, `rx="4"`, padding `4px 6px`) behind the `<text>` so the line never cuts through the letters.
4. **Live `getBBox()` Verification**:
   - Run `svg_verify.py lint diagram.svg` — it measures real Chromium `<text>` bounding boxes and immediately flags overlapping `<text>` elements or text extending outside `viewBox`.

---

## 4. Visual Hierarchy & Polish

- **Background**: Use an explicit clean canvas rect (`#ffffff` or `#f8fafc` for light diagrams; `#0f172a` for dark) unless transparency was requested.
- **Restrained Semantic Palette**: 1 neutral ink (`#0f172a` / `#334155`), 1 subtle border/connector gray (`#cbd5e1` / `#64748b`), and at most 2–4 semantic accent pairs (pale tinted fill + saturated border + dark readable text, WCAG contrast `>= 4.5:1`).
- **Grouping Containers / Swimlanes**: Draw behind nodes with dashed or soft borders (`rx="12"`), top-left category pill/title, and generous inner padding (`>= 24px` around child nodes).
- **Mandatory Inspection**:
  1. Run `svg_verify.py lint` (zero text overlaps, zero viewBox overflow).
  2. Run `svg_verify.py render --dpr 2` and inspect full readability via `read_file`.
  3. Run `svg_verify.py zoom --grid` on the densest connector junction or multi-line label cluster.
