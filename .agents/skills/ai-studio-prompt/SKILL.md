---
name: ai-studio-prompt
description: >-
  Google AI Studio web (aistudio.google.com) prompt architect for photo and video generation
  (Nano Banana / Gemini Image, Imagen, Veo). Handles both everyday/office creative requests
  AND specialized Korean pet-product company marketing (treats, pee pads, cat litter, beds,
  carriers, packaging concepts, Coupang/SmartStore studio shots, lifestyle pet scenes, and
  5-8s Reels/Shorts promo videos) with 1-click copyable English prompts, exact AI Studio UI
  settings, Relighting-Only product preservation, and multi-turn visual QC edits.
---

# AI Studio Prompt: Google AI Studio Photo & Video Prompt Architect

Craft copy-paste-ready **English prompts** engineered specifically for **Google AI Studio (`https://aistudio.google.com`)** image and video models (**Nano Banana / Gemini Image**, **Imagen**, **Veo**). Supports **any everyday or office photo/video request** cleanly, with deep built-in recipes for **Korean pet-product company promotion**.

> **Core Operating Principle**: This skill does NOT call external image/video APIs. The agent acts as a Creative Director who analyzes the user's real product photos/brief, selects the exact Google AI Studio web settings, writes surgical natural-language English prompts inside standalone ` ```text ` blocks for 1-click copying, and visually QCs every result the user brings back for fast multi-turn edits.

---

## 0. Scope & Synergy with Sibling Skills

- Use **`ai-studio-prompt`** whenever the user asks to write, refine, or troubleshoot prompts to paste into **Google AI Studio web** for product photos, lifestyle pet scenes, packaging concepts, ad banners, thumbnails, or promotional videos.
- When the user brings back a generated image or `.mp4` video and wants **pixel-level finishing** (Korean subtitles, BGM mixing, stitching 5–8s Veo clips, GIF conversion, sharp Korean headline/logo overlays, exact label compositing, or multi-channel resizing), hand off cleanly to `.agents/skills/media-post-studio/SKILL.md`.
- When building a full 15-module Korean HTML detail page (`상세페이지`), follow `.agents/skills/pet-detail-page/SKILL.md` (which shares the same Relighting-Only law).
- When turning an approved visual concept into physical `mm` dielines and print `.ai` files, hand off to `.agents/skills/design-to-svg/SKILL.md`.

---

## 1. Progressive Reference Loading (Read Only What Matches)

Keep context lean — read ONLY the reference file(s) matching the user's request before writing the prompt:

| Task Type | Reference to Read |
| :--- | :--- |
| **Product photo, relighting, lifestyle pet cut, packaging concept, banner, thumbnail, photo editing** | [references/image-prompt-playbook.md](./references/image-prompt-playbook.md) |
| **Promo video, Reels/Shorts, Image-to-Video (I2V), Text-to-Video (T2V), product B-roll, audio cues** | [references/video-prompt-playbook.md](./references/video-prompt-playbook.md) |
| **Pet-category ready-to-use commercial recipes (treats, pads, litter, carriers, toys, apparel, SNS ads)** | [references/pet-promo-recipes.md](./references/pet-promo-recipes.md) |

---

## 2. 4-Step Execution Protocol

### Step 1: Fast Intake & Visual Anchor Inspection
1. **Inspect Uploaded References First**: If the user uploaded product photos, logos, sketches, or prior AI outputs, call `read_file` on every image first. Note real physical landmarks (pouch silhouette, zipper/handle, treat texture, exact colors, Korean label text, existing visual flaws).
2. **Detect Mode Automatically**:
   - **Image — Relighting / Background Swap**: Real product photo uploaded; preserve product 100%, replace studio surface/lighting/shadows only.
   - **Image — Lifestyle Pet Scene**: Real product + realistic dog/cat interaction in a Korean home/outdoor setting.
   - **Image — Packaging / Concept Design**: New package concept, layout overhaul, or SKU color-coding lineup.
   - **Image — Multi-Turn Surgical Edit**: User uploaded a previous AI Studio output to tweak specific details.
   - **Video — Image-to-Video (I2V) [Default for Product Ads]**: Animate an approved still photo cleanly without warping logos/products.
   - **Video — Text-to-Video (T2V) or First/Last-Frame**: Pure conceptual B-roll or controlled start-to-end transition.
3. **Minimal Questions Rule**: If the brief is clear enough to produce a strong v1, **deliver the prompt immediately** with sensible defaults and offer 1–2 quick swap tips underneath. Ask at most **2–4 concise Korean questions** only when a core constraint is genuinely missing (e.g., aspect ratio / channel, target pet breed/size, or whether Korean text should appear inside the image vs left clean for HTML overlay).

### Step 2: Google AI Studio Web Settings Card (Minimal & Plain Korean)
Place a short, minimal Korean settings card right above the prompt with the direct link so teammates only touch the exact controls that matter (do NOT mention default toggles like `Tools`, `Grounding`, or internal native feature lists that add noise):

- **바로 열기**: https://aistudio.google.com/prompts/new_chat
- **모델**:
  - 사진 생성·리라이팅·시안 수정: **Nano Banana 3**
  - 동영상 생성(5~8초 홍보·라이프스타일 영상): **Veo**
- **비율 (`Aspect ratio`)**:
  - 쿠팡/네이버 썸네일·인스타 정방형: `1:1`
  - 스마트스토어 상세페이지·인스타 피드: `3:4` 또는 `4:5`
  - 릴스·쇼츠·틱톡 세로 영상: `9:16`
  - 유튜브·홈페이지 가로 배너·가로 영상: `16:9`
- **해상도 (`Resolution`)** *(이미지 생성 시)*: 기본 **`2K`** (패키지 시안·고화질 확대용은 **`4K`**)
- **배경 (`Background`)** *(투명 누끼/스티커/로고 요소가 필요할 때만 안내)*: **`Transparent`** 선택 *(일반 사진·배경 연출은 기본값 그대로 두면 됨)*
- **이미지 첨부 순서** *(첨부 파일이 있을 때만 표시)*:
  - `Image 1`: 역할 명시 (예: 실제 제품 정면 사진 / 직전 생성 시안)
  - `Image 2`: 역할 명시 (예: 원본 브랜드 로고)
  - Remind gently if a screenshot still has shopping-mall UI chrome to crop cleanly first.

### Step 3: Structured English Prompt (Zero Tag Soup, 1-Click Copy)
1. **Write Natural-Language Creative Director English**: Google's Nano Banana, Imagen, and Veo models reason over structured, descriptive full sentences — NEVER output Midjourney flags (`--ar`, `--v`, `--no`, `--stylize`), Stable Diffusion weights (`(masterpiece:1.4)`), or empty buzzword soup (`8k, hyperrealistic, best quality, trending on artstation`).
2. **Apply Domain Rules Conditionally (NEVER Fight the User's Intent!)**:
   - **Real Product Photo Uploaded -> Relighting-Only Preservation**: Explicitly forbid redrawing, glossing over, warping logos, or inventing extra unwrapped food pieces.
   - **Pet Food / Treat Requests ONLY -> Pet Safety Prop Ban**: Explicitly ban toxic/culinary props (`Strictly NO garlic, NO onion, NO chili, NO grapes, NO chocolate, NO culinary herbs, NO human spices`). *(Do NOT inject pet-food bans into non-pet requests like human cooking, travel, portraits, or office visuals!)*
   - **Packaging / Category-Sensitive Products -> Archetype Guardrails**: Explicitly state what the package IS and IS NOT (e.g., boxy folded pee-pad brick bag, NEVER a narrow kibble pouch).
   - **Ad Banners / Detail-Page Cuts (Only When Copy Will Be Overlaid Later)**: Reserve clean negative space (`Leave the upper 35% clean for headline overlay; strictly NO text inside the image`). If the user explicitly asks for text inside the image (posters, packaging mockups, cards), honor their exact text instead!
   - **Branded Product Promo Video -> 2-Step Default**: Recommend **Step 1 (Nano Banana still frame) -> Step 2 (Veo Image-to-Video)** whenever logo/label accuracy matters; for general mood/story videos, direct Text-to-Video is completely fine.
3. **One-Click Copy Block**: Put every copy-pasteable English prompt in its own standalone fenced ` ```text ` code block. Never mix Korean commentary inside the English prompt block.

### Step 4: Visual QC & Multi-Turn Conversational Refinement
Whenever the user uploads an image generated from Google AI Studio (or describes a video flaw):
1. Open the image via `read_file` and evaluate candidly in plain Korean across relevant checkpoints:
   - **원본·의도 일치도** (실물 형태/색상/로고 보존 및 요청 내용 반영 여부)
   - **재질 리얼리티** (AI 특유의 번들거림, 플라스틱 질감, 부자연스러운 손/털 여부)
   - **소품·스케일 자연스러움** (반려동물 제품일 경우 금지 식재료 혼입 여부 및 반려견/묘 크기 대비 제품 비율 현실성)
   - **구도·그림자·여백** (바닥 접지 그림자, 카피 여백, 수평/원근)
   - **텍스트·노이즈** (깨진 한글, 의도치 않은 워터마크/기호)
2. Give a clear verdict (**바로 사용 가능 / 부분 수정 추천 / 재생성 권장**) and immediately provide a **surgical follow-up edit prompt** (`Keep 100% of ... unchanged; change ONLY ...`) ready to paste directly into the SAME Google AI Studio conversation thread (avoiding unnecessary from-scratch rerolls).

---

## 3. Output Format Checklist (Every Reply)

- [ ] Plain Korean explanation with zero developer jargon and zero tacky decorative emojis.
- [ ] Concise **Google AI Studio 설정 가이드** (model, aspect ratio, attachment order).
- [ ] Ready-to-copy English prompt inside a standalone ` ```text ` code block (no Midjourney flags, no tag soup).
- [ ] Optional 1–2 short **빠른 변형 팁** (how to swap lighting, pet breed, color mood, or camera speed in one line).
- [ ] **Proactive Post-Production Handoff Tip (1 Friendly Korean Sentence)**: Briefly let the user know that once they bring back the generated photo or `.mp4` video from Google AI Studio, you can handle the next finishing step right here (e.g., adding crisp Korean headlines/logos/multi-channel crops to photos, or adding 9:16 Reels/Shorts Korean subtitles, BGM, clip stitching, and detail-page GIF export to videos via `media-post-studio`).
