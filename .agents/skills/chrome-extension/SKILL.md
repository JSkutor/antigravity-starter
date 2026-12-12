---
name: chrome-extension
description: "Build zero-build Manifest V3 Chrome & Edge Extensions using pure HTML/CSS/JS (no Node.js, npm, or bundler required). Enforces MV3 CSP security, zero-innerHTML DOM construction, Shadow DOM style isolation, Korean UI localization, auto-generated PNG icons via Pillow, and Korean chrome://extensions installation guidance."
---

# Chrome Extension Builder (Zero-Build Manifest V3)

Use this skill whenever the user wants a custom Chrome (or Edge) browser extension — for example, hiding distracting UI elements on a website, adding quick action/extraction buttons to web pages, saving snippets/bookmarks, or automating browser workflows.

---

## Core Design Principle: Zero-Build Simplicity & Korean UI

Non-developers on Windows should NOT have to install Node.js, npm, Vite, or debug bundler configs just to load a personal extension.
- Author every extension in **pure modern ES6+ JavaScript, HTML, and CSS** directly inside `extensions/<extension-slug>/`.
- The folder must be **immediately loadable** in Chrome (`chrome://extensions`) or Edge (`edge://extensions`) with zero compilation steps.
- Per `AGENTS.md`, write the extension's display `name`, `description`, `action.default_title`, and all visible popup/widget UI labels **in natural Korean** (keep folder slugs, filenames, and JS identifiers in clean ASCII/English).

---

## Standard Folder Structure

```text
extensions/<extension-slug>/
├── manifest.json               # Manifest V3 configuration (UTF-8)
├── icons/
│   ├── icon16.png              # Generated cleanly via Python Pillow
│   ├── icon48.png
│   └── icon128.png
├── popup/                      # Include if extension has a toolbar popup
│   ├── popup.html
│   ├── popup.css
│   └── popup.js
├── content/                    # Include if extension interacts with web pages
│   └── content.js
└── background/                 # Include if extension needs alarms/menus/messaging
    └── service_worker.js
```

---

## Mandatory Manifest V3 & Security Invariants

1. **Manifest Version 3 Only**:
   - Always set `"manifest_version": 3`.
   - Request the **minimum required `permissions` and `host_permissions`**. Never request `<all_urls>` when specific domains (e.g., `https://*.naver.com/*` or `https://*.youtube.com/*`) suffice.
2. **Strict MV3 CSP Compliance**:
   - NEVER put inline `<script>...</script>` blocks or inline event attributes (`onclick="..."`) in HTML files. Load external `.js` files via `<script src="popup.js" defer></script>`.
   - Always include `<meta charset="utf-8">` in `popup.html` so Korean UI labels never garble.
   - NEVER use `eval()` or `new Function()`.
   - NEVER load remote CDN scripts or remote CSS files.
3. **Zero-`innerHTML` DOM Safety**:
   - NEVER assign dynamic data or template interpolations to `innerHTML`, `outerHTML`, or `document.write`.
   - Build all DOM elements using `document.createElement()`, `textContent`, `setAttribute()`, and `append()`.
4. **Shadow DOM Isolation for Page Injections**:
   - Any floating widget, toolbar, modal, or badge injected into a host website MUST be mounted inside an isolated Shadow DOM host (`host.attachShadow({ mode: "open" })`) with self-contained CSS so host page styles never break the extension UI and vice versa.
5. **SPA-Resilient Content Scripts**:
   - Modern sites navigate without full page reloads.
   - Debounce `MutationObserver` callbacks (`150ms–250ms`) and guard against duplicate element injection with a unique `id` or `data-*` marker.
6. **Stateless Service Workers**:
   - MV3 background service workers sleep after ~30 seconds of inactivity. Persist all state in `chrome.storage.local` and schedule periodic tasks with `chrome.alarms` (never `setInterval`).

---

## Generating Crisp Extension Icons (No Placeholder Icons)

Always generate crisp 16px, 48px, and 128px PNG icons inside `extensions/<extension-slug>/icons/` using a temporary Python script placed under `output/` (never leave `.py` helper scripts inside the unpacked `extensions/<extension-slug>/` folder!), using `Pillow` (already installed by `init`):
- Draw clean geometric shapes/symbols at **4x resolution** (`512x512`) with rounded corners and high-contrast colors, then downsample via `Image.Resampling.LANCZOS` to `128x128`, `48x48`, and `16x16`.
- Prefer clean geometric icons over text; if rendering any Korean glyph on an icon, load the verified Korean TTF path from `.local_env.json` (`korean_font_path`) — never `ImageFont.load_default()`.

---

## Verification Checklist Before Finishing

Before handing the extension to the user, verify via a short validation check:
1. Validate `manifest.json` is valid UTF-8 JSON and confirm every path referenced in `manifest.json` (`icons`, `default_popup`, `service_worker`, `content_scripts`) exists on disk.
2. Confirm no `innerHTML`, `eval(`, inline `<script>`, or remote script URLs appear anywhere in the extension files.

---

## Korean User Installation Walkthrough (Always Include in Reply)

Check `.local_env.json` `browsers` so you lead with the browser actually installed on the user's PC (Chrome vs Edge — fresh Windows PCs always have Edge!), and always show the **full absolute Windows folder path** inside a standalone copyable ` ```text ` block so the user can paste it straight into the Windows folder dialog:
1. 브라우저 주소창에 `chrome://extensions` (엣지 사용 시 `edge://extensions`)를 입력해 이동합니다.
2. 우측 상단의 **`개발자 모드`** 스위치를 켭니다.
3. 좌측 상단의 **`압축해제된 확장 프로그램을 로드합니다`** (엣지는 **`압축 풀린 파일 로드`**) 버튼을 누르고, 아래 경로를 주소창에 붙여넣어 폴더를 선택합니다:
   ```text
   <full absolute path, e.g. C:\antigravity-starter\extensions\<extension-slug>>
   ```
4. 브라우저 우측 상단 퍼즐 아이콘에서 방금 추가한 확장프로그램 옆 **고정(핀)** 아이콘을 누르면 바로 쓸 수 있습니다.
5. 나중에 기능을 수정했을 때는 확장프로그램 카드의 **`새로고침`** 아이콘만 한 번 누르면 즉시 반영됩니다.
