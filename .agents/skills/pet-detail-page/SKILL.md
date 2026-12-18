---
name: pet-detail-page
description: "End-to-end Korean pet product detail page (상세페이지) production workflow for non-developer staff at a pet importer/distributor (B2B2C wholesale supply). Includes Grill-Me spec discovery interview, optional competitor/VOC lookup, dual-track Nano Banana 3 photography (fast built-in image-generator by default, optional 2K/4K Google AI Studio relighting prompts for high-res hero/package precision), mandatory 5-point AI photo visual QC, agency-grade HTML/CSS/SVG modular assembly using 20 proven cross-category Korean D2C design modules (flagship 22,000-30,000px / 5-6 mobile QA column volume standard), live local dev preview (PC 1000px / 860px / Mobile 375px), and 3x supersampled Lanczos + 4:4:4 safe-boundary image slicing."
---

# Pet Detail Page Builder (B2B2C Wholesale & D2C Standard)

Use this skill whenever the user wants to plan, design, revise, or export a long vertical Korean pet product detail page (`상세페이지`) for treats, chews, wet food, pee pads, cat litter, bowls, carriers, toilets, toys, fences, or pet beds.

> **Routing Boundary**: If the user ONLY asks for standalone Google AI Studio photo/video prompts (without building a full HTML detail page), yield to `.agents/skills/ai-studio-prompt/SKILL.md` instead.

**Reference Loading**: For a brand-new full detail page, read all five markdown references completely AND load the universal CSS recipe foundation before writing HTML/CSS (for quick copy/color edits to an existing page, read only the relevant reference):
1. [references/content-architecture.md](./references/content-architecture.md) — 6-stage content order & percentage budget, 3-tier Fact-Sourcing Protocol (Ask User vs. Safe Auto-Fill vs. Hard Ban), and the 8-point Micro-Copy & Visual Polish Gate (zero copy echo, zero Korean orphan words, Korean-first photo tags, comparison psychology safety).
2. [references/design-module-dna.md](./references/design-module-dna.md) — 20 agency-grade detail page modules (`M01`–`M20`), mobile typography floor, Z-axis depth & visual rhythm rules, and the 425-class Anti-Pattern Ban List.
3. [references/cross-category-playbook.md](./references/cross-category-playbook.md) — Quantitative Korean D2C volume benchmarks (`22,000–30,000px` flagship 5–6 col standard), 14 cross-category visual/diagram techniques (from ARRR, Pethroom, Biteme, PPPick, MillionG, Torriden, Lumena), 6-category specialized blueprints, and the Zero-Fabrication Volume Protocol.
4. [references/css-recipes.css](./references/css-recipes.css) — **Universal, Brand-Agnostic Production CSS Component Library** (override only `:root` palette/font tokens per product to guarantee consistent 95%+ visual craft across sessions with zero Chromium 3x GPU tiling).
5. [references/goodfriend-catalog.md](./references/goodfriend-catalog.md) — `(주)굿프랜드컴퍼니` B2B2C wholesale supply rules (no shipping/price/coupon/mall lock-in), 4 pet categories, legal labeling templates, and importer metadata defaults.
6. [references/ai-photo-qc.md](./references/ai-photo-qc.md) — Dual-track Nano Banana 3 photography workflow (built-in 1K fast-draft vs external 2K/4K Google AI Studio relighting prompts), English prompt templates, and the mandatory 5-Point AI Photo Visual QC Gate.

---

## Core Operating Principles (Non-Developer Turnkey Mode)

1. **All User-Facing Replies, Interviews, Preview UI & Detail Copy in Natural Korean**: Hide code, CSS, and terminal jargon. Talk like a friendly in-house senior art director helping a colleague build an agency-grade detail page.
2. **Art-Editorial Lookbook Standard (80–85% Visual / 15–20% Poetic Copy — Anti-Manual & Anti-UI Rule)**: Real top-performing Korean pet detail pages (페스룸, 바잇미, 논픽션/29CM 룩북 감성) sell with **atmosphere, tactile photography, sculptural typography, and quiet editorial confidence** — NOT explanatory manuals, stacked speech-bubble walls, rounded app-UI pills, or boxed SaaS cards. Keep storytelling headlines to 1–2 crisp lines (`<= 14 chars/line`), body captions to `<= 1` short poetic phrase (reserve dense utility clarity strictly for the bottom blueprint/lineup/Q&A/legal zone), use `1px` architectural hairlines, and reserve the brand accent color for **<= 4–5% of the canvas**.
   - **Package-Color Temperature Harmony Rule**: Even when the user explicitly rejects copying loud packaging designs (e.g., bright Hermès Orange `#F37021`), **NEVER pivot to an opposite color temperature** (e.g., cool slate blue/navy) that clashes with the real physical product/package thumbnail or logo upon delivery. Harmonize in the **same temperature family** using calm gallery-refined neutrals (`#FAF6F0` / `#EFE8DD` / `#1C1511`) plus a desaturated cousin accent (`<= 4%`, e.g., burnt terracotta `#CC5A22`) so the real package and logo belong effortlessly.
3. **Zero Medium Clash (100% Unified Visual World)**: Maintain ONE visual medium across the entire storytelling arc. If using 50mm/85mm natural-light editorial photography, keep 100% of visual chapters photographic with consistent lens, morning sunlight direction, flooring/surface, and color temperature — NEVER insert storybook/colored-pencil illustrations or flat 2D packaging renders mid-page between photographs.
4. **Organic Cross-Seam Interlocking, Mega-Scale Anchors & Flagship Volume (`20,000–30,000px` / 5–6 QA Cols Default)**: NEVER divide sections into flat horizontal bricks with straight guillotine seams (`white -> orange -> white -> black`) or pad with redundant visual fillers that repeat a point already stated right above. Instead:
   - Engineer **physical Z-axis cross-seam intrusion** across tonal transitions (asymmetric rising plates, overhanging circular zoom loupes crossing tonal seams, dark-monolith-to-light bridging photos, tall arches rising into the upper band, diagonal overlapping magazine photo collages) — ALWAYS adding `display: flow-root;` on any lower band whose child uses negative `margin-top` so CSS margin collapse never swallows the overlap!
   - Plant **2–3 Mega-Scale Visual Anchors (Scroll-Stoppers)** to break uniform medium-block monotony: (a) wall-breaking oversized background serif numerals (`360–420px`), (b) a full-bleed `1000×920px` tactile macro texture exhibition pause room with a single floating serif line, and (c) a box-free full-bleed `1000px` architectural scale blueprint.
   - Place `data-cut-after="true"` ONLY on calm uniform-color breathing bands well clear of overlapping elements.
5. **Zero Packaging Dieline Recycling**: NEVER copy-paste raw flat print packaging SVGs (cutaway schematics, usage icons, flat print panels) as detail-page visuals.
6. **B2B2C Wholesale Default**: Assume the detail page will be distributed to multiple external resellers (`스마트스토어`, `쿠팡`, `11번가`, `자사몰`) unless the user explicitly asks for a single-mall exclusive page. NEVER embed shipping fees, delivery cutoffs, return addresses, prices, coupon badges, or `굿펫몰` storefront wording inside the main detail body.
7. **Never Fabricate, Never Over-Exaggerate & Always Reserve Real-Photo Drop-In Slots (Zero-Fabrication & Reality Calibration Protocol)**: If weight (`g`), SAP amount, ingredients, lab certificates, or OEM names are unknown, NEVER invent fake test numbers, sales figures, or reviews, AND **NEVER let AI absorption/comparison visuals exaggerate real physical performance** (e.g., showing a tiny 8cm wet spot on a thin `20g` daily pad vs. a soaked generic pad invites 1-star reviews and Korean Fair-Advertising Law `표시광고법` risk). Soften absolute claims (`원천 차단` -> `스며듦 방지`), label underside/backside shots explicitly (`뒷면 화이트 PE`), add quiet honest disclaimers (`※ 구조 이해를 돕기 위한 연출 이미지`) under simulated schematics/comparisons, and whenever real physical package/test/certificate shots will arrive later, include dedicated architectural drop-in slots (`data-real-slot="..."`) plus a plain-Korean `PHOTO-SWAP-GUIDE.txt` mapping exact drop-in filenames and aspect ratios.
8. **Dual-Track Nano Banana 3 Photography (Built-In Fast Default + Optional 2K/4K AI Studio Upgrade)**:
   - **Track A — Built-In `image-generator` (Default for Fast Turnkey Drafts & Lookbook Cuts)**: Use Antigravity's built-in `image-generator` subagent (powered by Google **Nano Banana 3**, supporting unified lighting, reference-image editing, and native transparent PNGs) directly inside the workspace to produce cohesive, **text-free** lifestyle, still-life, macro-test, and tactile cutaway visuals with zero manual copy-paste roundtrips. Note that built-in outputs default to ~1K resolution (e.g., `864×1152` portrait / `1152×864` landscape) with fixed fast reasoning.
   - **Track B — External Google AI Studio (`Nano Banana 3`, `2K`/`4K` + Thinking `medium`/`high`) (Optional Precision Upgrade)**: Offer copy-paste English **Relighting-Only** prompts (from `references/ai-photo-qc.md`) with AI Studio settings (`Nano Banana 3`, `2K` default / `4K` hero-package) whenever: (a) the user asks for external AI Studio prompts or maximum `2K`/`4K` sharpness for `2000px` retina exports, or (b) a real physical product with dense Korean packaging typography requires surgical relighting / higher thinking budget (or Pillow exact-label compositing afterward).
   - Always inspect EVERY built-in or user-supplied photo via `read_file` against the **5-Point Visual QC Gate** (`references/ai-photo-qc.md`). Clearly note any provisional AI concept photos in the handoff so real studio shots or 2K/4K AI Studio upgrades can be dropped into `assets/photos/` later with zero layout rework.
9. **3-Phase Draft-to-Production Mindset (`1차 시안 → 팩트·피드백 확정 → 외부 고화질 교체`)**: Treat the initial output explicitly as a **high-craft live 1st Draft (`1차 시안`)**, NEVER as an uneditable final asset:
   - **Phase 1 (Fast Turnkey 1st Draft)**: Generate a cohesive visual draft quickly using `references/css-recipes.css` + Track A (~1K built-in Nano Banana 3) + Tier-2 safe storytelling + explicit `[확인 필요]` placeholders, and open `scripts/preview_server.py` (or export preview) so the user can react to real visuals immediately.
   - **Phase 2 (User Feedback & Fact-Lock Round)**: Always accompany the 1st draft with a concise Korean **Fact-Confirmation & Copy Revision Checklist** (listing every `[확인 필요]` placeholder and every auto-filled Tier-2 persuasion claim that the user may want to replace with verified internal facts, test reports, or brand voice).
   - **Phase 3 (Optional External 2K/4K Visual Upgrade & Final 3x Export)**: Explicitly flag the **1–3 highest-impact shots** (typically Hero/Package with dense Korean label text or key macro proofs) that benefit from external **Google AI Studio (`Nano Banana 3`, `2K`/`4K` + Thinking `medium`/`high`)** or real studio photography — offering ready-to-paste English prompts in standalone ` ```text ` blocks so higher-res replacements drop into `assets/photos/` with zero HTML/CSS rework before the final 3x export.

---

## Step 1: Spec & Asset Discovery (Full Grill-Me vs Fast-Track)

- **Fast-Track / Quick-Edit Mode (Skip Full Interview!)**:
  - If the user is revising an existing detail page (changing text, swapping a photo, tweaking colors/spacing) OR explicitly asks *"일단 빠르게 1차 시안부터 띄워줘"*, skip the 2-round interview and blueprint gate — apply the edit or build an immediate draft with `[확인 필요]` placeholders and live preview!
- **Full New Page Mode**: If the user gives a short prompt for a brand-new detail page (e.g., *"소고기츄 상세페이지 만들어줘"*), run a concise, structured Grill-Me interview in plain Korean (**maximum 4–5 bite-sized questions per round, 2 rounds max**) until you have enough verified facts:

### Round 1 (Scope, Category & Positioning)
1. **상품명 & 카테고리**: 어떤 상품인가요? (예: 강아지/고양이 간식·개껌·캔 / 배변패드·모래 / 수입 용품·식기·캐리어 / 울타리·하우스)
2. **브랜드 & 공급 용도**: 브랜드명(예: 굿프랜드, 도모다찌, 덱사스, 메이크슈어 등)과 **도매 공급용(가격·배송 문구 제외, 기본값)**으로 만들지, 자사몰 상단 배너도 따로 뽑을지 알려주세요.
3. **옵션(SKU) 구성**: 단일 상품인가요, 아니면 사이즈/맛/컬러가 여러 개인가요? (예: 8p/20p/24p, 4컬러 등)
4. **현재 보유한 사진/자료**: 지금 가지고 계신 사진(단색 배경 누끼, 패키지 파일, 공장 스펙표 등)이 있으면 채팅에 올려주시거나 파일 위치를 알려주세요.
5. **경쟁사·리뷰 조사 (선택)**: 바로 내장된 디자인 패턴으로 기획에 들어갈까요, 아니면 시작 전에 경쟁사 상품/리뷰 조사도 함께 진행할까요? *(기본: 생략하고 바로 기획)*

*(Internal agent rule: copy any external user photos into `input/<product-slug>/` per `AGENTS.md` before working — do not mention internal rule names to the user.)*

### Round 2 (Specs, Persuasion Points & Legal Details — Ask Only What Is Still Missing)
1. **핵심 강점 2~4가지**: 이 상품에서 고객에게 꼭 어필하고 싶은 포인트가 무엇인가요? (예: 대용량 소포장, 무향, 고단백, 저소음, 분리세척 등)
2. **스펙 & 법적 표시 정보**: 원산지(제조국), 제조원, 중량/사이즈(cm), 원료·등록성분량(간식) 또는 재질(용품), 급여량/사용 권장 체중. *(아직 확정 안 된 항목은 "미정"이라고 답하시면 `[확인 필요]`로 깔끔하게 자리만 잡아둡니다.)*
3. **인증서 / OEM 설비 정보 (선택)**: 상세페이지에 넣을 인증(HACCP, BRCGS, FDA, KC, 시험성적서 등)이 있나요?
4. **권장 폭 규격**: 최신 표준 `1000px`(기본)으로 만들까요, 아니면 기존 오픈마켓 호환 `860px`로 맞출까요? *(나중에 둘 다 출력 가능합니다.)*

---

## Step 2: Optional Competitor & VOC Research (Skip Unless Requested)

- **Default**: Skip this step and rely directly on the built-in 15-module Design DNA in `references/design-module-dna.md`.
- **If the user opted in during Round 1**:
  - Use Antigravity's built-in `browser` subagent to inspect 2–3 accessible competing Korean pet D2C detail pages (or user-provided links) and extract top buyer complaints (VOC) and differentiation gaps.
  - Strictly obey anti-bot / CAPTCHA circuit breakers: NEVER attempt to bypass a CAPTCHA or bot wall; if blocked, ask the user for a link or screenshot and continue cleanly.

---

## Step 3: Content Architecture, Section Blueprint & Photo Production Plan (2-Track)

Before writing a single line of HTML, establish the **Content Architecture** per `references/content-architecture.md` (separating Tier-1 user-confirmed specs, Tier-2 safe autonomous storytelling, and `[확인 필요]` placeholders) and present a clean, scannable Korean blueprint:
1. **Overall Visual Direction, Content Ratio & Volume Tier**: Propose a cohesive 4-color palette (plus 1 optional Cinematic Dark-Mode Proof accent) harmonized with the product's actual packaging, typography pairing (max 2 font families), the **6-Stage Content Ratio (`10% Hook / 10-12% Empathy / 8% Index / 42% Proofs / 15% Craft & Moments / 15% Decision & Legal`)**, and target volume tier (**Flagship Commercial Standard `22,000–30,000px` / 5–6 QA cols [Default]**, **High-Involvement `30,000–42,000px`**, or **Compact `16,000–20,000px`**).
2. **Section-by-Section Plan (12–18 Modules — Zero Copy Echo)**: Map each chapter to its DNA module ID (`M01`–`M20`), ensuring every core USP (`POINT 01`–`04`) gets its own dedicated macro-chapter (`Cover -> Sub-Proof 01 -> Sub-Proof 02`) with zero duplicated benefit copy across adjacent blocks, paired with key Korean headline drafts, diagrammatic/Z-axis moves, and continuous tonal transitions.
3. **Photo Production Plan (Track A Default vs Track B Optional Upgrade)**:
   - Clearly separate **White-Background Cutouts Used As-Is** (size ruler `M10`, anatomy callout `M09`, SKU cards `M11`) from the **2–6 Studio / Lifestyle Scenes**.
   - **Track A (Default — Built-In `image-generator`)**: Plan to generate all needed text-free studio, macro, tactile cutaway, and lifestyle scenes directly via Antigravity's built-in Nano Banana 3 subagent (~1K fast turnaround, zero external tool switching).
   - **Track B (Optional — External Google AI Studio `2K`/`4K`)**: If the product has dense Korean packaging logos requiring strict real-photo relighting, or if the user prefers `2K`/`4K` ultra-sharp hero/package cuts (with configurable Thinking `medium`/`high`), output ready-to-paste **English Relighting-Only prompts** (from `references/ai-photo-qc.md`) inside standalone fenced ` ```text ` code blocks with exact settings (`Nano Banana 3`, `2K`/`4K`, aspect ratio `3:4`/`4:5`, reference image order, target filename).
   - **Do NOT push unsolicited smartphone re-shooting instructions** — only share practical shooting tips if the user asks how to take better source photos.

Ask the user: *"이 기획안대로 내장 이미지 생성까지 한 번에 뽑아서 1차 웹 시안을 바로 띄워드릴까요? 아니면 메인·패키지 컷은 2K/4K 고화질로 Google AI Studio에서 직접 뽑아오신 뒤 검수하고 합칠까요?"* (If they want to see layout/copy first, build immediately with clean labeled visual placeholders or Track A visuals so 2K/4K or real studio photos drop in seamlessly later.)

---

## Step 4: Mandatory 5-Point AI Photo Visual QC Gate

Whenever generating images via built-in `image-generator` OR receiving user-supplied AI Studio / original photos:
1. Copy any external user files cleanly into `input/<product-slug>/` (never modify/delete originals) and save approved working images into `output/detail-pages/<product-slug>/assets/photos/` (or `assets/`).
2. **Inspect EVERY generated or uploaded photo with `read_file`** against all 5 criteria in `references/ai-photo-qc.md`:
   - Product fidelity (zero invented/mutated treat shapes or missing hardware details)
   - Anti-AI realism (no glossy wet "AI food sheen" on dry treats, no plastic CGI walls)
   - Korean label & logo legibility (zero garbled Hangul)
   - Pet safety & prop hygiene (zero garlic, onion, chili, grapes, culinary herbs)
   - Grounded contact shadows, top `35%` copy negative space, and source width `>= 800px` (noting when a ~1K built-in hero/package cut would benefit from a `2K`/`4K` AI Studio upgrade for `2000px` retina delivery)
3. Report a candid Korean verdict (**통과 / 조건부 통과 / 재생성 권장**) with exact observations. If a built-in photo fails, regenerate immediately with a targeted fix (or switch that specific hero/package cut to a Track B `2K`/`4K` AI Studio prompt). If only the front package label softened slightly on an otherwise perfect straight-on shot, offer to cleanly composite the crisp original front label using Pillow.

---

## Step 5: HTML/CSS/SVG Modular Assembly & Live Dev Preview

Create the working project inside `output/detail-pages/<product-slug>/`:

```text
output/detail-pages/<product-slug>/
├── index.html            # Semantic single-column detail page (<main class="dp-canvas">)
├── styles.css            # Cohesive 4-color tokens, mobile-first typography, subtle textures
├── assets/               # Approved studio scenes, white-bg cutouts, brand logos, custom SVGs
├── listing-copy.txt      # Reseller-ready #hashtags, 1-line summary, and bulleted specs
└── PHOTO-SWAP-GUIDE.txt  # (When real package/test/cert shots are pending) 1:1 drop-in filename & ratio map
```

### Mandatory Coding & Craft Rules
1. **Start From Universal `references/css-recipes.css` (Consistent 95%+ Craft Floor)**: Base `styles.css` directly on the verified tokens and component patterns in `references/css-recipes.css` — customize ONLY the `:root` palette/font tokens and product-specific layout tweaks rather than improvising raw CSS from scratch. Keep the single root `<main class="dp-canvas">` with `width: var(--canvas-w, 1000px);`, keep internal Z-axis overlap seams `overflow: visible`, and place `data-cut-after="true"` ONLY at calm uniform-color transition boundaries — NEVER on a gradient fade, photo edge, or overhanging badge.
2. **Typography & Local/Web Fonts**:
   - Load `Pretendard` (and optionally `NanumSquareRound` for warm display accents) via clean `@font-face` or CDN `<link>` with full Korean system fallbacks (`"Malgun Gothic"`, `"Apple SD Gothic Neo"`, `sans-serif`).
   - Enforce the mobile-first typography floor from `references/design-module-dna.md` (`body >= 30px`, `tables/legal >= 24px`, `disclaimers >= 20px` on `1000px` canvas) AND the **Copy Brevity Ceiling** (no 3–4 line paragraphs inside storytelling sections).
3. **Chromium 3x Rendering Hygiene**: Avoid CSS `filter: drop-shadow(...)` and `filter: blur(...)` inside high-DPI (`scale=3`) Playwright capture zones (which can trigger macOS/Skia raster tile glitches); use clean `box-shadow`, CSS `radial-gradient`, or pre-baked transparent PNG shadows instead.
4. **Zero 425-Class & Anti-SaaS Defects**:
   - Zero repetitive SaaS bordered card grids (`border: 2px solid; border-radius: 24px`) stacked section after section.
   - Zero raw packaging dieline SVG recycling as main detail visuals.
   - Zero abrupt solid-color horizontal guillotine cuts between sections.
   - Zero floating cutouts with fake elliptical CSS drop shadows.
   - Zero abrupt multi-template color clashes (keep OEM/certification blocks in the SAME brand palette!).
   - Zero slash-mashed cautions or >2-line prose walls in visual sections.
   - Zero decorative emojis (`⚡`, `🚀`, `✨`, `✅`, `❌`) — use clean inline SVGs or editorial illustrations.
   - Zero Korean typos/spacing errors or spec contradictions across sections.
5. **Launch Live Dev Preview (Default!)**:
   - Start `scripts/preview_server.py` as a background daemon:
     ```bash
     uv run python .agents/skills/pet-detail-page/scripts/preview_server.py "output/detail-pages/<product-slug>"
     ```
   - Give the user the clickable `http://127.0.0.1:<port>/` link (or open it in the built-in browser if helpful) and briefly explain the top toolbar buttons in plain Korean:
     - **PC 1000px / PC 860px / 모바일 375px 축소**: Check desktop and real phone readability instantly.
     - **슬라이스 경계 보기**: Inspect exact red dashed cut lines before exporting.
     - **자동 새로고침**: Every copy/layout tweak they request updates live in seconds.

---

## Step 6: 3x Supersampled Export & Mobile Visual Self-Audit

When the user says they are ready to export (`내보내줘`, `이미지로 저장해줘`, `슬라이스해줘`):

1. **Ensure Playwright Is Available (Auto-Uses Installed Chrome / Edge)**:
   - `export_detail_page.py` automatically falls back to system Google Chrome or Microsoft Edge (pre-installed on Windows), so you normally do NOT need a 150MB browser download.
   - Run directly via `uv run --with playwright` (or install the group once via `uv sync --inexact --group crawler`). Only run `uv run playwright install chromium` if neither Chrome nor Edge is installed on the machine.
2. **Run 3x Supersampled Export & Safe-Boundary Slicing**:
   ```bash
   uv run --with playwright python .agents/skills/pet-detail-page/scripts/export_detail_page.py "output/detail-pages/<product-slug>" --width 1000 --scale 3 --format jpg --also-retina --full-image
   ```
   - Pass `--width 860` if the user wants legacy ESMPlus/SmartStore 860px width (or run twice for both `export_1000px/` and `export_860px/`).
   - Pass `--format png` or `--format both` if the user explicitly wants lossless PNG files alongside 4:4:4 quality-94 JPEGs.
3. **Mandatory Final Visual Audit Before Reporting Done**:
   - Inspect `export_manifest.json` (verify zero broken images, check any low-res image warnings, confirm every file is `> 0` bytes).
   - Open `qa_mobile_375px_preview.png` AND key full-width slices (`01.jpg`, mid-page proofs, legal last `.jpg`) via `read_file` to run the **8-Point Micro-Copy & Visual Polish Gate** (`references/content-architecture.md`):
     - All Korean text is crisp and readable even at 375px mobile width with **zero orphan words** (`고아 단어`) and **zero copy echo** across adjacent blocks.
     - Zero text/element slicing accidents at slice boundaries and zero orphan thin tail slices (`< 500px`).
     - Continuous background seams under cross-seam cutouts, dual contact shadows, Korean-first photo badges, non-self-sabotaging charts, and zero 425-class defects.
   - If any issue appears, fix the HTML/CSS, re-run export, and re-verify before handing off.
4. **Deliverable Summary & Draft-to-Production Handoff (Plain Korean)**:
   - Provide clickable `file://` links to:
     - Exported slice folder (`export_1000px/01.jpg` ~ `NN.jpg`) + slice count & total height
     - Optional 2x Retina ultra-HD folder (`retina_2000px/`) and single master image (`full_master_1000px.jpg`)
     - Reseller copy sheet (`listing-copy.txt` with `#해시태그` and specs)
   - **Mandatory Draft Review Handoff (When Delivering a 1st Draft)**:
     1. **팩트·문구 확정 체크리스트**: List every remaining `[확인 필요]` placeholder AND any Tier-2 provisional copy/claims so the user can confirm, correct, or swap in real factory/lab facts.
     2. **외부 2K/4K 고화질 업그레이드 권장 컷 (Track B)**: Identify the 1–3 key cuts (e.g., Hero/Package or signature macro) where upgrading from Track A (~1K) to external Google AI Studio (`2K`/`4K`) or real studio shooting will give the biggest retina sharpness boost, offering to output ready-to-paste English prompts immediately if wanted.
