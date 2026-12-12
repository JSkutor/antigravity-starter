# Google AI Studio Image Prompt Playbook (Nano Banana & Imagen)

Use this guide whenever writing or refining **image generation, relighting, lifestyle, packaging, or conversational edit prompts** for Google AI Studio (`aistudio.google.com`).

---

## 1. The 7-Part Creative Director Anatomy

Google's **Nano Banana (Gemini Image)** and **Imagen** models perform best with clear, physically grounded English sentences ordered from macro intent to micro detail:

1. **Deliverable & Style Anchor**: Commercial medium + aesthetic register (`Commercial Korean D2C studio product photography`, `Warm Korean apartment lifestyle editorial photo`, `Flat 2D vector packaging presentation sheet`).
2. **Primary Subject & Reference Lock**: Exact product/subject description. If a reference photo is attached, lock it explicitly (`Strictly preserve 100% of the exact physical product from Image 1 — exact silhouette, proportions, matte finish, colors, logo, and Korean label text`).
3. **Action, Pose & Scale**: Realistic posture and true-to-life scale relative to pets, hands, bowls, or furniture (e.g., *"a 4kg fluffy white Maltese sitting calmly beside the 40x50cm pee pad"* — specifying weight/scale stops giant-product or tiny-dog hallucinations).
4. **Environment & Tactile Surfaces**: Ground the product on real micro-textured materials (`warm beige travertine stone with fine natural pores`, `pale matte Korean oak wood flooring`, `soft unbleached cream linen cloth`, `warm off-white plaster wall`).
5. **Camera Optics & Framing**: Shot type, angle, lens, depth of field, and negative space (`Shot eye-level on a 50mm lens at f/2.8, subtle natural depth of field, centered lower-middle framing leaving the upper 38% clean and uncluttered for marketing headline overlay`).
6. **Lighting Physics & Contact Shadows**: Direction, softness, color temperature, and grounded shadows (`Soft diffused morning sunlight entering from an upper-left window casting gentle diagonal venetian-blind shadows across the wall, with crisp authentic ambient-occlusion contact shadows directly beneath the product base so it sits firmly with real weight`).
7. **Explicit Exclusions (Natural-Language Negative)**: Never use `--no`. State concrete bans in plain English matching the task (e.g., `Strictly NO watermarks, NO glossy CGI sheen` — and for pet-food/treat shots specifically, add `NO invented food pieces, NO garlic, NO onion, NO chili, NO herbs`).

---

## 2. The Golden Law of Product Photos: Relighting-Only Preservation

Whenever the user uploads a **real photographed product** (snack pouch, kibble bag, pee pad pack, shampoo bottle, carrier, toy):

- **NEVER ask the AI to redraw, multiply, or invent extra unwrapped treats/kibble from scratch.** Invented food pieces introduce wrong shapes (destroying customer trust) and uncanny wet/glossy "AI food sheen".
- **Use Relighting-Only**: Lock 100% of the uploaded product pixels/structure and change ONLY:
  1. Tabletop / floor / backdrop surface
  2. Natural daylight or softbox lighting direction and color temperature
  3. Grounded contact shadows and soft specular falloff on plastic/matte film
  4. Subtle, safe lifestyle context (linen cloth, ceramic bowl, sunlit room, calm pet model)

> **When the user wants both the pouch AND real treats in one cut**: Recommend taking a quick smartphone photo with the real pouch standing next to 2–3 real treats on a plain plate, then running a Relighting-Only prompt on that phone photo. The result looks indistinguishable from a studio shoot.

---

## 3. Anti-AI-Slop Realism Dictionary

Replace hollow buzzwords with concrete physical optics and surface cues:

| Avoid (Hollow Buzzwords) | Use Instead (Physical Camera & Material Cues) |
| :--- | :--- |
| `photorealistic, hyperrealistic, 8k, ultra detailed` | `Natural editorial commercial photography shot on a 50mm lens, authentic micro-surface texture, natural dynamic range, subtle lens falloff` |
| `nice lighting, studio lighting` | `Soft diffused morning window light from upper left (5200K), gentle softbox fill on right, crisp grounded contact shadows under the base` |
| `cute dog` | `A relaxed 4kg fluffy white Maltese with bright natural dark eyes, distinct individual fur strands, soft natural ears, true-to-life scale` |
| `clean background` | `Matte warm off-white limewash plaster backdrop with subtle natural grain and soft diagonal daylight falloff` |
| `looks delicious` *(causes wet AI sheen!)* | `Authentic dry fibrous matte roasted-meat texture with natural irregular edges, strictly non-glossy, zero artificial glaze` |

---

## 4. Korean Text, Logos & Multi-Image Anchoring

Google AI Studio's Nano Banana models handle multi-image references and Korean text remarkably well when instructions are unambiguous:

1. **Assign Explicit Image Roles**:
   - `Image 1`: Layout / composition / product anchor
   - `Image 2`: Exact verbatim brand logo or secondary product angle
   - Never attach an old messy draft once a clean draft exists — old layouts bleed visual noise back into generations.
2. **Quote Every Korean String Verbatim**:
   - Put exact strings in double quotes: `"세이프온 패드"`, `"소형 40×50cm"`, `"100매"`.
   - Explicitly ban legacy or mistranslated strings (`NEVER write "TRAINING PAD"`).
3. **Know When to Keep Text OUT vs IN**:
   - For **detail-page hero banners, Coupang/Naver thumbnails, and ad backgrounds** where copy will be overlaid later in HTML/Illustrator/Canva, keep the image text-free (except the real printed label on the physical package) and leave `35%–40%` clean negative space.
   - When the user explicitly wants text inside the image (packaging mockups, greeting cards, posters, quick prototypes), honor their exact quoted text cleanly!
4. **Logo Color Harmonization vs Verbatim Preservation**:
   - Verbatim: *"Place Image 2 verbatim, unedited, undistorted at top-center; do NOT redraw or simplify."*
   - Harmonized: *"Preserve Image 2's exact shapes, lettering, and stitch border, shifting ONLY its background fill to muted warm terracotta (#A6502A) so it blends harmoniously onto the Hermès Orange (#F37021) pack."*

---

## 5. Multi-Turn Surgical Edit Patterns (Inside the Same AI Studio Chat)

Nano Banana excels at conversational iteration. When 80%+ of a generated image is great, **do NOT regenerate from scratch**. Instruct the user to reply in the SAME Google AI Studio thread using a surgical delta prompt:

- **Lock + Delta Structure**:
  ```text
  Keep 100% of the exact composition, product geometry, label text, puppy illustration, and lighting from the previous image completely unchanged. Modify ONLY the following details:
  1. [Exact change #1 with hex code / spatial position]
  2. [Exact change #2]
  Do NOT alter any other area of the image.
  ```
- **Common Quick Fixes**:
  - *Too glossy / AI-looking*: `"Reduce all plastic and food specular shine to an authentic dry matte finish; soften highlight glare while keeping natural paper/film texture."`
  - *Floating product*: `"Add a darker, tighter ambient-occlusion contact shadow directly along the bottom seam where the package touches the stone tabletop so it rests with real physical weight."`
  - *Unbalanced color-coding*: `"Keep the upper orange body identical; recolor ONLY the lower curved wave band to Warm Honey Yellow (#F6D576) with Deep Espresso Brown (#4E3629) text."`
  - *Crowded headline space*: `"Gently extend the clean sunlit plaster wall above the product upward so the upper 38% of the frame is completely empty, softly lit negative space."`
