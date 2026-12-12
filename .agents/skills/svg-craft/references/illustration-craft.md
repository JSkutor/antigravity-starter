# Reference: Vector Spot Illustrations, Characters & Editorial Scenes

Read this guide when authoring hand-crafted vector illustrations, characters, mascots, product spot illustrations (empty states, onboarding, 404, hero spots), or stylized editorial graphics.

---

## 1. Universal Craft Rules (Style-Agnostic Precision)

Apply the visual style the user requested (flat, outlined cartoon, geometric editorial, isometric, line art, sticker), while enforcing these geometry principles that separate genuine illustration from crude AI vector drafts:

1. **Intentional Line-Weight Hierarchy (When Outlined)**:
   - Never use one uniform stroke width everywhere (it reads as a flat marker drawing).
   - Establish 3 clear tiers (e.g., at `480px` width: `2.5px` outer silhouettes, `2.0px` secondary parts/hands/collars, `1.3–1.5px` inner details/eyes/panels).
   - Use warm near-black ink (e.g., `#1e1b1b` or `#18181b`) instead of harsh pure `#000000` unless pure black is requested.
   - Always use `stroke-linejoin="round" stroke-linecap="round"` for organic/cartoon styles, or explicit `miter` with `stroke-miterlimit` for crisp architectural/geometric styles.
2. **Union Outlines (Zero Join Seams)**:
   - When two adjacent shapes of the same color join (sleeve + torso, pelvis + front leg, palm + forearm, fused geometric blobs), drawing separate strokes on each creates an ugly internal seam.
   - **Technique**: Render ink-colored copies of both shapes underneath at **2x the target outline width** (`stroke-width="2*W"`), then render both unstroked flat fills cleanly on top.
3. **Tapered Slivers Instead of Blunt Interior Strokes**:
   - Interior details (clothing folds, eyebrows, eyelid creases, hair splits, finger splits, curved highlights) look amateurish as uniform round-capped strokes.
   - **Technique**: Compute a filled closed polygon/path along a centerline that swells to width `W` in the middle and tapers to `0.3–0.4px` sharp points at both ends.
4. **Prevent Scale-Induced Stroke Drift**:
   - If you compose a scene in local units and apply `transform="translate(tx, ty) scale(s)"`, divide every stroke width inside that group by `s` (or compute final coordinates in viewBox space) so rendered stroke weights stay exact.

---

## 2. Contact-First & Kinematic Construction

Never place props and limbs independently and hope they touch. Compute anchor chains in code:

1. **Establish Spatial Anchors First**:
   - Define the implicit ground baseline (all standing feet align on it; do not draw a literal line unless styled for one).
   - Define the primary hero prop/focal object and its contact points.
2. **2-Bone Reach & Joint Integrity (For Characters)**:
   - Anchor wrists within anatomical reach (`<= L1 + L2`) of shoulders first, then solve the elbow position via 2-bone circle intersection, explicitly choosing the bend side so elbows bend naturally downward/outward (never inverted).
   - Hands gripping handles/objects: decide left/right and palm/back view explicitly; keep fingers as a cohesive contoured band with short split slivers rather than detached "sausage" tubes; never draw a closed seam across a thumb's root into the palm.
   - Holding flat objects (laptops, trays, books): support from underneath with the palm and hook the thumb over the front lip — never balance flat objects on fingertips.
3. **Strict Back-to-Front Layering**:
   - Author explicit semantic `<g>` layers from farthest to nearest (e.g., `decor/backdrop` -> `far-limb` -> `legs` -> `torso` -> `head` -> `hero-prop` -> `near-limb` -> `foreground-accents`).
   - Never let a prop obscure the character's face or primary expression, and never let background accents overlap foreground contours (keep `15–30px` clearance).

---

## 3. Palette, Composition & Visual Inspection

- **Color Discipline**:
  - Pick 1 cohesive palette (1 ink, 1–2 dominant colors, 1 contrasting hero-prop color, and subtle shade variants used sparingly for folds/accents rather than giant muddy shadow blobs).
  - Keep `8%–14%` clean breathing margin around the whole scene inside `viewBox`.
- **Mandatory Zoom & Contact Verification**:
  1. Run `svg_verify.py lint scene.svg` (verify margins, fill ratio, zero clipping, exact hex palette).
  2. Run `svg_verify.py render scene.svg output/svg-craft/preview/scene.png --bg light --dpr 2` and inspect the full silhouette and readability at 1x via `read_file`.
  3. Run `svg_verify.py zoom scene.svg output/svg-craft/preview/zoom-detail.png --region x,y,w,h --scale 6 --grid` on **every critical detail** (faces, hands/grips, prop contacts, tight intersections) and inspect with `read_file`.
  4. Critique harshly — name the single worst visual flaw per round, fix the generator math, and re-render (typically 2–4 rounds).
