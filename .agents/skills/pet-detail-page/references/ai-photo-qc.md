# Dual-Track Nano Banana 3 Photography Prompts & 5-Point Visual QC Gate

This skill supports a **2-Track Nano Banana 3 Photography Workflow**, both sharing the exact same **Relighting-Only Golden Law**, structured English prompt templates, and mandatory **5-Point Visual QC Gate**:

| Track | Engine & Typical Output | Speed & Reasoning | Best Used For |
| :--- | :--- | :--- | :--- |
| **Track A: Built-In `image-generator` (Default)** | Antigravity built-in Nano Banana 3 subagent (~1K output, e.g. `864×1152` portrait / `1152×864` landscape; supports reference editing & native transparent PNGs) | Fast, zero tool switching, fixed internal reasoning budget | Rapid 1st-draft lookbooks, lifestyle pet cuts, macro material tests, tactile cutaways, and turnkey non-developer delivery |
| **Track B: External Google AI Studio (Optional Precision Upgrade)** | `aistudio.google.com` -> **Nano Banana 3** with explicit **`2K` / `4K`** resolution and configurable Thinking (**`medium`** default / **`high`** for intricate relighting) | Slower per image due to higher pixel density and deeper reasoning, but sharper at `1000px`/`2000px` retina and tighter on complex constraints | Final production Hero cuts, dense Korean-label real package relighting, ultra-crisp `2000px` retina close-ups, or when the user explicitly requests copy-paste prompts |

> **Practical Rule**: Default to **Track A** so non-developer users get a complete, cohesive lookbook page in one smooth pass. Proactively offer **Track B** copy-paste prompts (or Pillow exact-label compositing) for specific Hero/package shots whenever `2K`/`4K` retina sharpness or dense Korean package typography fidelity is critical.

---

## 1. The Golden Law of AI Product Photography (Proven Rule)

> **NEVER ask AI to invent, multiply, or redraw physical food/treats from scratch.**  
> **Use AI strictly for Relighting, Background Replacement, and Grounded Contact Shadows around real photographed products.**

Why:
- When AI preserves real photographed products (e.g., vacuum-sealed treats or a front-facing pouch) and only replaces the tabletop, studio lighting, window shadows, and contact shadows, the output is indistinguishable from a 1,000,000+ KRW studio shoot.
- When AI invents extra unwrapped food pieces on a plate, it immediately introduces **shape hallucinations** (wrong bone/wrap structure vs. what's inside the pouch) and **uncanny glossy "AI food sheen"** — destroying shopper trust on sight.

### Asset Budgeting (Minimize User Effort)
A high-converting pet detail page only needs **2 to 4 AI-enhanced studio scenes**:
1. **Hero Cut (1 image)**: Upright pouch/product on natural textured surface with top `35%–40%` clean negative space for HTML typography.
2. **Mood / Overhead Flat-Lay OR Packaging Cut (1 image)**: Warm stone/wood tabletop relighting of the real product or inner packs.
3. **Lifestyle Pet Scene (1 image, optional)**: Natural daylight room scene with a dog/cat interacting with the product (for treats, use ONLY a single unwrapped piece as reference — never a text-heavy pouch).
4. **White-Background Cutouts (Use Originals As-Is)**: Size ruler diagrams (`M10`), anatomy callouts (`M09`), and SKU lineup cards (`M11`) look cleanest with the user's original white-background photos directly. Do NOT waste AI prompts on these.

> **Important Input Reminder to Tell the User**: If the user shares a mall screenshot containing UI chrome (like `"마우스를 올려보세요"` or thumbnail strips), remind them gently to upload only the clean cropped product photo to the image model.

---

## 2. Structured English Prompt Templates (Works for Built-In `image-generator` & External AI Studio)

Always write image prompts in **English** (substantially higher fidelity for camera optics, material matte texture, lighting physics, and text suppression). When running **Track A** (built-in `image-generator`), pass the customized prompt + reference image path directly in the brief; when delivering **Track B** (external Google AI Studio), wrap each prompt in a standalone fenced ` ```text ` code block alongside recommended settings (`Nano Banana 3`, `2K` default / `4K` hero-package, aspect ratio). Customize bracketed slots `[...]` to the exact product.

### Template A: Hero Cut — Upright Pouch / Package / Product (Relighting-Only)
- **Recommended Input**: 1 clean front-facing product/pouch photo (or a phone photo where the user physically arranged the pouch + real product on a dish).
- **Recommended Aspect Ratio**: `3:4` or `4:5` (vertical).

```text
Commercial Korean D2C studio relighting and background replacement photography. Strictly preserve 100% of the exact physical product(s) from the reference image (exact pouch shape, colors, logo, Korean typography, and real product texture — DO NOT redraw, gloss over, or add invented food items). Only replace the surrounding environment and lighting: place the product naturally onto a [warm light-beige travertine stone slab with subtle natural pores / light natural oak tabletop], with a soft matte off-white plaster backdrop behind and gentle diagonal natural morning window-blind shadows falling softly across the wall and table from the upper left. Add authentic soft grounded contact shadows directly beneath the bottom edge so the product sits heavily and naturally on the surface. Keep all textures strictly authentic and matte where appropriate (never overly glossy or plastic CGI). Leave the top 38% of the frame clean, softly lit, and uncluttered as negative space for Korean headline typography overlay. 50mm commercial lens, natural editorial photography, strictly NO added text, NO new food pieces, NO herbs, NO spices, NO watermarks.
```

### Template B: Overhead Flat-Lay / Inner-Pack Studio Cut (Relighting-Only)
- **Recommended Input**: 1 clean photo of the product, inner vacuum packs, folded pad stack, or supply set.
- **Recommended Aspect Ratio**: `4:5` or `1:1`.

```text
Commercial Korean D2C pet brand studio product photography. Place the exact [product / transparent vacuum-sealed treat packs / folded pee pad stack] from the reference image onto a clean [cool light-gray matte concrete stone slab / warm beige travertine stone tabletop] next to a softly folded natural cream linen cloth. Strictly preserve 100% of the exact product shape, color, matte texture, and arrangement from the reference image, while softening any harsh white plastic glare into gentle natural studio reflections. Shot from a slight 30-degree high angle (or 90-degree flat-lay), 50mm lens, soft diffused morning daylight from the upper left casting crisp natural contact shadows grounded directly on the surface. Leave the top 35% of the frame clean, uncluttered, softly lit surface texture as negative space for headline overlay. Strictly NO text, NO logos, NO badges, NO watermarks, NO garlic, NO chili, NO onion, NO herbs, NO vegetables. Ultra-sharp, photorealistic, high-end Korean pet brand aesthetic.
```

### Template C: Natural Lifestyle Dog/Cat Interaction Cut
- **Recommended Input**: For treats, 1 single unwrapped treat cutout ONLY (avoid text-heavy pouches). For supplies/pads/beds/carriers, 1 clean product photo.
- **Recommended Aspect Ratio**: `4:5` or `3:4`.

```text
Authentic Korean lifestyle commercial photography, 50mm f/2.2 lens, bright sunlit modern Korean apartment living room with warm beige plaster walls, light oak wood flooring, and softly out-of-focus interior background. [For treats: A person's clean hand enters gently from the left holding ONE exact dog treat matching the reference image, preserving its exact real dry matte jerky texture and proportions, while an adorable fluffy white Maltese sits on the right looking up eagerly with bright sparkling eyes. / For pads/beds/carriers: Place the exact product from the reference image naturally on the light oak floor with a relaxed, happy small Maltese / Corgi / British Shorthair cat resting naturally beside or inside it, true-to-life scale.] Soft natural daylight from a nearby window, seamless unified lighting and natural contact shadows across pet, floor, and product (zero cutout or pasted look). Leave clean softly blurred negative space in the upper 35% of the frame for marketing copy. Strictly NO text, NO logos, NO watermarks, NO UI elements.
```

### Template D: Pet Supplies / Carrier / Bed / Living Interior Cut
- **Recommended Input**: 1 clean photo of the carrier, toilet, bowl, fence, or bed.
- **Recommended Aspect Ratio**: `4:5` or `1:1`.

```text
High-end Korean editorial pet-living interior photography. Strictly preserve 100% of the exact [product: pet carrier / cat litter box / collapsible bowl / wooden fence] from the reference image (exact silhouette, structural details, colors, proportions, and surface finish — DO NOT alter hinges, latches, or logos). Stage it naturally inside a bright minimalist Korean apartment interior with pale oak wood flooring, warm off-white matte wall, soft morning sunlight casting delicate window-frame shadows across the floor, and authentic grounded contact shadows under every contact point. Clean architectural composition with uncluttered upper 35% wall space for typography overlay. 50mm lens, f/4, crisp natural editorial tone, strictly NO added text, NO watermarks, NO cluttered props.
```

---

## 3. Mandatory 5-Point Visual QC Gate (ALL Built-In & Uploaded AI Photos)

Whenever generating an image with built-in `image-generator` OR receiving a user-uploaded AI Studio photo for the detail page, the agent MUST open and inspect the actual image file via `read_file` BEFORE placing it into HTML, and report a candid, friendly Korean verdict:

| Check # | Inspection Criterion | Fail Signals (Must Catch!) | Verdict & Action |
| :--- | :--- | :--- | :--- |
| **1. Product Fidelity** | Does the product match the real reference 1:1? | Invented extra food shapes (e.g., double-ended rawhide rolls when real treat has bone on one end), missing latches/handles, wrong dimensions or color cast. | **REDO**: Switch to Relighting-Only (remove invented loose pieces or ask user to stage real pieces together if possible). |
| **2. Anti-AI Material Realism** | Does texture look like a real camera photo? | Uncanny glossy/wet "AI food sheen" on dried jerky, plastic-smooth CGI walls without micro-texture, melted fur/paws, distorted human fingers. | **REDO**: Add explicit `strictly matte dry fibrous texture` + tactile surface (`travertine pores`, `diagonal window-blind shadows`). |
| **3. Label & Korean Text Integrity** | Are package logo & Korean letters crisp and faithful? | Garbled Hangul strokes, melted brand logo, hallucinated gibberish English/Korean letters anywhere in the scene. | **CONDITIONAL / REDO**: If background is 10/10 and only front label softened slightly, offer **Python/Pillow exact-label composite** from original straight-on pouch photo; otherwise reroll at straight eye-level angle. |
| **4. Pet Safety & Prop Hygiene** | Are all props safe and category-appropriate? | Garlic, onion, chili, grapes, chocolate, random culinary herbs on pet treats, or unrelated props. | **REDO**: Enforce explicit prop ban (`NO garlic, NO chili, NO herbs, NO spices`). |
| **5. Composition, Shadow & Resolution** | Is it ready for HTML typography & crisp 3x export? | Ground contact shadow missing/floating, top negative space cluttered where headline must sit, OR image width `< 800px` (will visibly blur on a `1000px` detail page). | **CONDITIONAL / REDO**: Adjust crop/scrim if minor; built-in ~1K (`864×1152`) passes standard `1000px` drafts (`>= 800px`), while noting if a main Hero/package cut would benefit from a Track B `2K`/`4K` AI Studio upgrade for `2000px` retina sharpness. |

### Verdict Format (Plain Korean to User)
- **통과 (바로 사용 가능)**: Briefly state why it looks authentic and confirm which section it is being placed into.
- **조건부 통과 (간단 보정 후 사용)**: Explain the minor flaw (e.g., tiny label softening or slightly tight top margin) and ask whether to auto-fix it (e.g., overlay original front label / extend top gradient softly) or reroll once more.
- **재생성 권장 (AI 티 / 형태 오류 감지)**: Explain clearly in 2–3 bullet points *exactly* what looks unnatural to shoppers, and immediately provide a **1-click tweaked English prompt** fixing that exact defect.
