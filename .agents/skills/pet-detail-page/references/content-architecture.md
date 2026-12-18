# Content Architecture, Fact-Sourcing Protocol & Micro-Copy Hygiene (SSOT)

Before selecting colors or writing HTML/CSS, lock the **narrative sequence, content-ratio budget, fact-sourcing boundaries, and micro-copy discipline**. Even a visually stunning 26,000px layout loses conversion and feels "text-heavy" if the same benefit is echoed twice or if every card carries 4 lines of redundant explanation.

---

## 1. The 6-Stage Content Order & Percentage Budget (100% Persuasion Flow)

Every flagship detail page (`22,000–30,000px` / 5–6 mobile QA columns) follows this exact vertical narrative order and proportion:

| Stage | Share | Target Height (`1000px` W) | Content Job | Mandatory Restraint Rule |
| :--- | :---: | :---: | :--- | :--- |
| **1. Hook & Value Anchor** | `10%` | `2,000–2,400px` | 0.5-second identity: What is it, signature benefit, key spec grid (`2×3` hairline or 3-spec line) | Headline max 2 lines; zero body paragraphs in Hero. |
| **2. Empathy & Tension** | `10–12%` | `2,000–2,600px` | Trigger self-recognition (`"내 얘기네!"`) via real daily frustrations | **Pick ONE format ONLY** (Staggered Speech Bubbles OR Checklist OR 2-Cut Photo Tension). NEVER stack two empathy lists saying the same thing! |
| **3. Visual Spoiler Map** | `8%` | `1,600–2,000px` | Preview the 4 core pillars visually (`POINT 01–04` with circular macro thumbnails) | **Headline ONLY per row** (<= 14 Korean chars). Omit gray 2-line sub-descriptions so the index stays scannable in 2 seconds. |
| **4. Fractal Evidence Chapters (`POINT 01–04`)** | `42%` | `9,000–12,500px` | Deep-dive each core USP (`Cover -> Diagram/Mechanism -> Tactile Macro/Photo`), including 1 Cinematic Dark-Mode chapter + 1 Expert Pivot | **Zero Copy Echo**: NEVER state the exact same sentence in a sub-block and again in the adjacent photo card. Let photos carry 75% of the weight. |
| **5. Craft, Moments & Scale Fit** | `15%` | `3,500–4,500px` | Micro-craft finish details, 2–3 Daily Moments lifestyle cuts, 24H/Usage orbital diagram, real cm/human/pet scale blueprint | Max 1–2 crisp lines per craft/moment caption. Keep photo tags in **natural Korean** (`화이트 PE 방수막 · 물방울 차단`), not dense English. |
| **6. Decision, Objection & Legal** | `15%` | `3,500–4,500px` | `2×2` Persona Decision Guide + Full SKU Lineup + 4–5 realistic Q&As + Legal Product Disclosure + Cautions | **Zero Self-Sabotaging Charts**: Never make the active SKU look tiny/inferior in a bar chart; always highlight the active SKU's winning axis (e.g., `100매 대용량`, `1kg 가성비`). |

---

## 2. The 3-Tier Fact-Sourcing Protocol (Ask User vs. Auto-Fill Safely vs. Never Fabricate)

Never block a non-developer user with 20 questions, AND never hallucinate legal or lab specs. Classify every piece of content into one of 3 strict tiers:

### Tier 1 — MUST Request From User (Or Extract From Existing Product Page / Spec Sheet)
Always verify from the user (or an existing product URL/package image they provide) before publishing:
1. **Identity & Variants**: Exact product name, brand name, SKU lineup (`size / count / weight / flavor / color`).
2. **Physical & Nutritional Specs**: Dimensions (`cm`), net weight (`g / kg`), sheet count, SAP weight (`g`), ingredient list (`원재료명`), and Guaranteed Analysis (`등록성분량`: 조단백/조지방/조회분/조섬유/수분).
3. **Origin & Legal Importer/Manufacturer**: Country of origin (`원산지`), manufacturer (`제조원`), feed classification (`단미사료 / 보조사료`), recommended daily feeding table (`1일 권장 급여량`).
4. **Verified Evidence**: Official lab certificates (`HACCP`, `BRCGS`, `FDA`, `KOTITI`, `FITI`), real measurement comparisons, or original product/pouch photos.
- *If missing during a first draft*: Do NOT stall — insert a clean visible placeholder (`[확인 필요: 제조원 표기]`) and list missing Tier-1 items succinctly at handoff.

### Tier 2 — Safe to Auto-Fill Autonomously (Zero Fabrication Risk)
The agent SHOULD proactively write/design these to build a complete 5–6 column flagship draft without nagging the user:
1. **Universal Category Empathy**: Real, widely shared pet-owner frustrations (e.g., wet paw prints on floors, thin wrinkled pads, artificial scent aversion, stale dry 1kg treats, messy crumbs, hard-to-tear jerky for small dogs).
2. **Scientifically True Domain Explanations**: Verifiable material/nutrition mechanics (e.g., how fluff pulp disperses liquid while SAP locks gel; why chicken breast tenderloin is lean high-protein; why resealable zippers/divided inner packs preserve freshness; why fragrance-free respects canine olfaction).
3. **Lifestyle Moments & Usage Contexts**: Daily living room scenes, treat-reward / nosework / training moments, carrier/playpen use, 24-hour replacement rhythm.
4. **Realistic Buyer Q&As & Standard Cautions**: Practical pre-purchase questions (natural pulp flecks or meat color/size variation, storage after opening, tray fit, disposal, choking/swallowing precautions).

### Tier 3 — Strictly Forbidden to Auto-Fill (Hard Ban)
NEVER invent or extrapolate:
- Lab pass rates or unverified numbers (`99.9% 탈취`, `0.00% 먼지`, `형광증백제 불검출 시험 완료` without user proof)
- Cumulative sales / rankings (`140만개 돌파`, `1위`, `만족도 99%`)
- Fake customer reviews or star ratings
- Retail prices, discount rates, shipping fees, courier cutoffs, or single-mall (`굿펫몰`) storefront copy inside B2B2C wholesale pages.

---

## 3. Micro-Copy Hygiene, Reality Calibration & Visual-Craft Polish Gates (From 90pt to 99pt)

Run this 10-point micro-audit on EVERY exported preview before final delivery:

1. **Zero Copy Echo & Anti-Manual Brevity (Deduplication Gate)**:
   - Never use BOTH staggered speech bubbles AND a 5-row checklist saying the same worries, and never add a decorative visual filler block (e.g., a `10×10` tile grid) repeating a quantity already heroically staged right above it.
   - Never write a `SUB` caption block that says the exact same thing as the photo card 80px below it. Let photographs and sculptural typography carry 80–85% of the storytelling zone, reserving denser utility text strictly for the bottom scale/lineup/Q&A/legal blocks.
   - Remove unnecessary right-aligned `.ed-split-note` blurbs whenever the left headline already tells the full story (keep at most 1–2 per page).
2. **Zero Korean Orphan Words (`고아 단어 금지`)**:
   - Inspect every 2-line and 3-line Korean block on the rendered `1000px` PNG/JPG.
   - If a single 1–2 syllable Korean word dangles alone on the final line (e.g. `표면.`, `않습니다`, `규격.`, `패드.`, `권장합니다.`), tighten wording by 1–2 words or insert an intentional `<br>` so every line breaks with balanced editorial cadence.
3. **Korean-First Functional Photo Badges**:
   - Photo badges, loupe tags, and diagram headers that buyers read while scanning MUST be in natural Korean (`다이아몬드 퀼팅 ×5`, `뒷면 화이트 PE 방수 필름 · 바닥 스며듦 방지`, `고흡수 SAP 2g 젤`), reserving English strictly for small quiet chapter indices (`01 / ABSORPTION`).
4. **Comparison Chart Psychology Gate**:
   - Never render a proportional chart that visually dwarfs the active SKU next to a heavier sibling without showing why the active SKU wins (e.g., if showing `20g` Standard next to `40g` Premium, pair it with `100매 대용량 · 프리미엄 대비 2배 매수` so shoppers immediately see the active SKU's distinct advantage!).
5. **Continuous Background Seam & `display: flow-root` Cross-Seam Guard**:
   - Whenever an element (transparent cutout, dark-to-light photo, tall arch, or rising silk plate) physically straddles Band A -> Band B via negative `margin-top`, verify the preceding section ends in Band A AND the lower band uses `display: flow-root;` so CSS margin collapse never breaks the overlap.
6. **Dual Grounded Contact Shadow on Transparent Cutouts**:
   - Never float a faint single oval shadow 10px below a cutout's paws (looks like a sticker). Combine a tight dark contact shadow (`height: 10px`, `opacity: 0.24`, directly touching paws) + a wider soft ambient shadow (`height: 24px`, `opacity: 0.10`) and sink the cutout solidly across the tonal seam.
7. **Zero Near-Duplicate Photo Reuse & Explicit Loupe Connectors**:
   - Never display the exact same macro photo twice within 300–500px (e.g., index thumbnail + giant loupe immediately below). Whenever placing a circular zoom loupe over a product photo, anchor a crisp `1.2px` hairline + target dot pointing to the exact zoomed surface spot.
8. **Full-Bleed Dark-Mode Dissolves & Exact Ruler Calibration**:
   - In Cinematic Dark-Mode material science chapters, let the hero macro photo bleed edge-to-edge (`1000px`) with top/bottom dark gradient dissolves (matching the exact dark hex, e.g., warm espresso `#1C1511` or deep slate `#161E29`) instead of trapping it inside a rounded UI box.
   - Calibrate SVG dimension rulers (`40 cm`, `50 cm`, `A4`, etc.) accurately to the visible rectangle edges — never leave floating gaps.
9. **Reality Calibration & Fair-Advertising Guard (`표시광고법 & 악평 방지`)**:
   - Audit every AI absorption/comparison visual against real product physics (e.g., a `20g` daily pad will not stay a tiny 8cm circle on real urination). Soften absolute legal-risk wording (`원천 차단` -> `스며듦 방지`), explicitly state `뒷면` on underside waterproof water-bead photos so buyers never confuse it with the top sheet, and include a quiet disclaimer (`※ 구조 이해를 돕기 위한 연출 이미지...`) beneath simulated cutaways/comparisons until real test photos replace them.
10. **Real-Photo Drop-In Slot Readiness (`PHOTO-SWAP-GUIDE.txt`)**:
    - Whenever physical package shots, real comparison tests, or lab certificates are pending, build cleanly styled architectural drop-in slots (`data-real-slot="real-package"`, `data-real-slot="certificates"`, etc.) AND output `PHOTO-SWAP-GUIDE.txt` listing exact drop-in filenames, aspect ratios, and the 1-line re-export command.
