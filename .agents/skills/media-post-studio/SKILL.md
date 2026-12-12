---
name: media-post-studio
description: >-
  Agency-grade pixel photo and .mp4 video post-production studio for non-developer Windows
  and macOS users. Adds crisp Korean subtitles, logo watermarks, BGM mixing, multi-clip
  transitions, and GIF/WebP export onto .mp4 videos (using bundled imageio-ffmpeg — zero
  manual FFmpeg install), and performs sharp Korean copy/badge/logo overlays, exact label
  compositing, color grading, comparison grids, and 1-click multi-channel resizing
  (Coupang/SmartStore/Reels/Shorts/YouTube) on AI-generated or camera photos.
---

# Media Post Studio: Photo & Video (`.mp4`) Post-Production Engine

Turn raw **Google AI Studio outputs (Nano Banana / Imagen / Veo)** OR **ordinary smartphone/camera photos and `.mp4` videos** into polished, channel-ready marketing deliverables — with zero manual FFmpeg setup on Windows and mandatory visual QA before delivery.

---

## 0. Scope & Synergy with Sibling Skills

- Use **`media-post-studio`** whenever the user wants to **post-process existing photos or `.mp4` videos**:
  - **Video (`.mp4`)**: Burn in crisp Korean subtitles (Reels/Shorts safe-zone aware), stitch multiple 5–8s AI clips with fades, add BGM & volume balance, add brand logos/end-cards, convert aspect ratios (`16:9` <-> `9:16` <-> `1:1`), or export crisp lightweight `.gif`/`.webp` loops for detail pages.
  - **Photo (`.jpg`/`.png`)**: Overlay sharp Korean headlines/badges/logos onto clean text-free AI photos, composite an exact crisp original product label onto a relit AI shot, batch-resize 1 image into all SNS/e-commerce channel sizes, build Before/After or SKU option grids, adjust brightness/warmth/sharpness, or remove backgrounds.
- **Standalone prompt authoring only**: use `.agents/skills/ai-studio-prompt/SKILL.md`.
- **Full 15-module vertical HTML detail page**: use `.agents/skills/pet-detail-page/SKILL.md`.
- **Physical `mm` packaging dielines & `.ai` print files**: use `.agents/skills/design-to-svg/SKILL.md`.

---

## 1. Zero-Manual-Install Windows-First Setup

1. **Images (`image_post.py`)**: Works immediately using core `Pillow` (already installed by `init`).
2. **Videos (`video_post.py`)**: Uses `imageio-ffmpeg` (bundles a self-contained static `ffmpeg.exe` on Windows / `ffmpeg` on macOS — zero admin rights or manual PATH setup!). Install on first video task via:
   ```bash
   uv sync --inexact --group media
   ```
   *(Or invoke directly on the fly via `uv run --with imageio-ffmpeg python ...`.)*
3. **Optional Background Removal (`누끼 따기`)**: Only if explicitly requested, run via `uv run --with rembg --with onnxruntime python ...`.
4. **Input File Safety**: If the user points to photos or videos outside the workspace (Desktop, Downloads), copy them into `input/<task-slug>/` first and write all processed outputs to `output/media-post/<task-slug>/`. Never overwrite originals.

---

## 2. Reference Guide (Read Before Complex Styling)

Read [references/recipes-and-safe-zones.md](./references/recipes-and-safe-zones.md) for:
- Exact 9:16 Reels / Shorts / TikTok UI safe-zone coordinates (so buttons never cover subtitles)
- Korean subtitle visual styles (`clean-pill`, `bold-outline`, `brand-bar`, `minimal-caption`)
- E-commerce & SNS channel resolution presets (Coupang, SmartStore, Instagram, Reels/Shorts, YouTube)
- Complete JSON schemas for `video_post.py subtitle` and `image_post.py overlay`

---

## 3. Video Post-Production Workflow (`scripts/video_post.py`)

Always use **single-line Windows PowerShell-safe commands**:

1. **Inspect Source Video First (`probe`)**:
   ```bash
   uv run --with imageio-ffmpeg python .agents/skills/media-post-studio/scripts/video_post.py probe "input/<slug>/clip.mp4"
   ```
2. **Add Styled Korean Subtitles, Top Title Bar & Logo Watermark (`subtitle`)**:
   Write a UTF-8 JSON plan (`output/media-post/<slug>/subs.json`) with timed subtitle entries (`start`, `end`, `text`, optional `highlight`, `style`, `position`, `logo_path`, `top_badge`), then run:
   ```bash
   uv run --with imageio-ffmpeg python .agents/skills/media-post-studio/scripts/video_post.py subtitle "input/<slug>/clip.mp4" --plan "output/media-post/<slug>/subs.json" --out "output/media-post/<slug>/final_subtitled.mp4"
   ```
   - Renders crisp anti-aliased Korean subtitle PNG cards using installed Korean TrueType fonts (`.local_env.json` -> Windows `Malgun Gothic` / `Pretendard` / `NanumSquareRound` / macOS `Apple SD Gothic Neo`) and composites them cleanly via FFmpeg timed overlays (100% immune to Windows `drawtext`/`libass` font-path bugs!).
   - Automatically enforces **9:16 Reels/Shorts Safe Zones** on vertical videos so Korean captions never collide with Instagram/YouTube/TikTok UI chrome.
3. **Stitch Multiple AI/Phone Clips + Transitions + BGM + Aspect Ratio (`concat`)**:
   ```bash
   uv run --with imageio-ffmpeg python .agents/skills/media-post-studio/scripts/video_post.py concat "input/<slug>/clip1.mp4" "input/<slug>/clip2.mp4" --out "output/media-post/<slug>/promo_15s.mp4" --aspect 9:16 --fade 0.4 --bgm "input/<slug>/bgm.mp3" --bgm-vol 0.22
   ```
   - Outputs universal H.264 (`yuv420p`) + AAC `+faststart` `.mp4` playable smoothly on Windows Media Player, KakaoTalk, Instagram Reels, YouTube Shorts, Coupang, and SmartStore.
4. **Export Detail-Page Loop GIF / WebP (`to-gif`)**:
   ```bash
   uv run --with imageio-ffmpeg python .agents/skills/media-post-studio/scripts/video_post.py to-gif "input/<slug>/clip.mp4" --out "output/media-post/<slug>/demo_loop.gif" --width 600 --fps 12 --start 0 --duration 5
   ```
5. **Mandatory Visual Frame QA (`frames`) — Never Deliver Unseen Video!**:
   ```bash
   uv run --with imageio-ffmpeg python .agents/skills/media-post-studio/scripts/video_post.py frames "output/media-post/<slug>/final_subtitled.mp4" --out-dir "output/media-post/<slug>/qa_frames" --count 4
   ```
   Call `read_file` on the extracted QA frames to verify crisp Korean rendering (zero `□□□` tofu), zero clipping/overlap with UI safe zones, balanced margins, and proper aspect ratio before delivering!

---

## 4. Photo Pixel Post-Production Workflow (`scripts/image_post.py`)

1. **Multi-Channel 1-Click Batch Resize (`multi-resize`)**:
   ```bash
   uv run python .agents/skills/media-post-studio/scripts/image_post.py multi-resize "input/<slug>/hero.jpg" --out-dir "output/media-post/<slug>/channels" --presets "1:1,3:4,4:5,9:16,16:9" --mode smart-crop
   ```
   - Modes: `smart-crop` (clean center/top-weighted fill), `fit-blur` (preserves full product with softly blurred backdrop), `fit-color` (clean solid brand background `#FAF5EE`).
2. **Korean Copy, Badges, Scrim & Brand Logo Overlay (`overlay`)**:
   Write a UTF-8 JSON plan (`output/media-post/<slug>/overlay.json`) specifying headline, subtitle, pill badges, top/bottom soft scrim, and optional PNG logo watermark, then run:
   ```bash
   uv run python .agents/skills/media-post-studio/scripts/image_post.py overlay "input/<slug>/hero.jpg" --plan "output/media-post/<slug>/overlay.json" --out "output/media-post/<slug>/banner_final.jpg"
   ```
3. **Color, Exposure, Warmth & Crispness Grading (`grade`)**:
   ```bash
   uv run python .agents/skills/media-post-studio/scripts/image_post.py grade "input/<slug>/hero.jpg" --out "output/media-post/<slug>/hero_graded.jpg" --brightness 1.04 --contrast 1.06 --saturation 1.05 --sharpness 1.15 --warmth 0.03
   ```
4. **Before/After or Multi-SKU Option Grid Card (`grid`)**:
   ```bash
   uv run python .agents/skills/media-post-studio/scripts/image_post.py grid "input/<slug>/s.jpg" "input/<slug>/m.jpg" "input/<slug>/l.jpg" --out "output/media-post/<slug>/sku_grid.jpg" --cols 3 --labels "소형 40x50,중형 45x60,대형 60x76" --bg "#FAF5EE"
   ```
5. **Mandatory Visual QA**: Always open the generated output image(s) via `read_file` before reporting completion!

---

## 5. Creative Flexibility Rule (Never Get Trapped by Preset Scripts!)

`video_post.py` and `image_post.py` cover 80% of daily marketing tasks cleanly, **but NEVER refuse or dumb down a user's creative request just because a preset flag doesn't exist!**
- If the user asks for custom effects beyond the built-in flags — such as **word-by-word highlight colors**, **patching an exact crisp original product label onto an AI-relit photo**, **custom HTML/CSS magazine-style animated title cards rendered to transparent PNGs**, **split-screen comparison videos**, or **speed ramps** — write a clean, self-contained Python script inside `output/media-post/<task-slug>/` using `Pillow`, `imageio-ffmpeg`, or headless Chrome/Edge HTML-to-PNG, run it via `uv run python`, and visually inspect the output with `read_file`!

---

## 6. Non-Developer Korean Communication Rules

- Hide all internal technical jargon (`FFmpeg`, `imageio-ffmpeg`, `yuv420p`, `Lanczos`, `Pillow`, `JSON plan`, `CLI flags`, `palettegen`).
- Explain actions in warm, everyday Korean (e.g., *"영상에 릴스 안전 구역에 맞춰 깔끔한 한글 자막을 입히고, 4개 장면 캡처로 깨짐이 없는지 확인했습니다."*).
- Always provide clickable `file://` links to final `.mp4`, `.gif`, or resized image folders, and mention 1–2 quick next options (e.g., *"자막 크기/위치 미세 조정이나 배경음악 추가가 필요하시면 바로 말씀해 주세요"*).
