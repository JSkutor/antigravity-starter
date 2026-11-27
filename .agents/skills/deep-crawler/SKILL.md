---
name: deep-crawler
description: "Production-grade web crawling and structured data extraction workflow. Uses a tiered escalation strategy (hidden JSON/API discovery -> static httpx/BeautifulSoup -> dynamic Playwright with XHR interception), polite rate limiting, checkpointed resume, strict CAPTCHA/anti-bot compliance, and clean Excel/CSV delivery."
---

# Deep Crawler: Tiered Web Data Collection & Export

Use this skill whenever the user wants to collect structured data from websites (product listings, tables, job boards, directories, paginated feeds, dynamic SPAs) and export clean Excel/CSV/JSON files.

---

## Mandatory Policy & Compliance Circuit Breaker

Before writing or running any crawler:
1. **Never Bypass Access Controls or Bot Challenges**:
   - NEVER attempt to solve, click through, wait out, or bypass CAPTCHAs, Cloudflare Turnstile, reCAPTCHA, hCaptcha, proof-of-work challenges, login paywalls, or anti-bot walls.
   - If a target URL returns `403`/`429` anti-bot blocks, a CAPTCHA page, or requires authentication the user has not provided, **stop immediately** and inform the user clearly.
2. **Respectful Throttling**:
   - Always apply polite jittered delays (`0.8s` to `2.0s`) between requests, cap concurrency (default `1` to `3`), and use bounded exponential backoff on transient `5xx` errors.
3. **Confirm Large Runs First**:
   - If a crawl exceeds ~50 pages or ~500 items, test on 1–2 pages first, show the user a sample of 3 extracted rows, and confirm before running the full job.

---

## Tiered Escalation Strategy (Always Start Low, Escalate Only When Needed)

Never jump straight to fragile browser scraping when structured data is already available.

### Tier 0: Reconnaissance (Fastest, Cleanest)
Inspect a single page first using `httpx` to check for structured data already embedded in the response:
- JSON-LD blocks (`<script type="application/ld+json">`)
- Next.js / Nuxt / SPA hydration payloads (`<script id="__NEXT_DATA__">`, `window.__INITIAL_STATE__`, `window.__NUXT__`)
- Public feeds (`sitemap.xml`, RSS/Atom feeds)

### Tier 1: Direct JSON / REST / GraphQL Endpoint Replay
If the site loads data via a clean public JSON endpoint (discovered via HTML inspection or a single Playwright reconnaissance load):
- Replay the JSON endpoint directly with `httpx.Client(follow_redirects=True, timeout=20.0)`.
- Loop cleanly through pagination parameters (`page`, `offset`, `cursor`) until empty or target limit is reached.
- Benefits: 10x–50x faster than a browser, immune to CSS/layout changes, minimal memory.

### Tier 2: Static HTML Parsing (`httpx` + `BeautifulSoup` / `lxml`)
When data is server-rendered HTML:
- Use semantic and structural selectors (`table tr`, `article`, `data-*` attributes, ARIA labels, URL patterns like `a[href*="/product/"]`) rather than brittle auto-generated utility/hash class names (e.g., avoid `.css-1x9k2a`).
- Always normalize whitespace, strip currency symbols into separate numeric columns when helpful, and preserve the original source URL on every row.

### Tier 3: Dynamic SPA / Infinite Scroll / XHR Interception (Playwright)
Only escalate here when content is rendered client-side or requires scrolling/clicking pagination.

1. **Install crawler dependencies on demand (first time only)**:
   ```bash
   uv sync --group crawler
   uv run playwright install chromium
   ```
2. **Prefer XHR/Fetch Response Interception Over DOM Scraping**:
   Attach `page.on("response", handler)` to capture JSON API payloads as the page loads or scrolls. Fall back to DOM extraction only if no JSON payload exists.
3. **Mandatory Browser Cleanup**:
   Always wrap Playwright execution in `try ... finally` so Chromium never leaks background processes:
   ```python
   with sync_playwright() as p:
       browser = p.chromium.launch(headless=True)
       try:
           context = browser.new_context(locale="ko-KR")
           page = context.new_page()
           # ... crawl logic ...
       finally:
           browser.close()
   ```
4. **Infinite Scroll Stability Guard**:
   Stop scrolling when item count stops growing for 3 consecutive scroll attempts OR when the configured `max_items` limit is reached. Never write unbounded `while True` loops.

---

## Checkpointing & Resume Pattern (For Jobs > 30 Items)

Write every extracted record immediately to an append-only checkpoint file (`output/<task_slug>/checkpoint.jsonl`) keyed by a unique ID or URL:
- On restart, load already-seen keys from `checkpoint.jsonl` and skip them.
- Deduplicate cleanly before generating final deliverables.

---

## Clean Deliverable Output Standard

Save all outputs inside `output/<task_slug>_<YYYYMMDD>/` (use natural Korean column headers and Korean summary reporting per `AGENTS.md`):
1. **`data.xlsx`** (via `openpyxl`):
   - Bold header row with freeze panes (`ws.freeze_panes = "A2"`).
   - Auto-fitted column widths (clamped to max 60 chars) with text wrap where needed.
   - Clean types (keep numbers as `int`/`float`, dates normalized as `YYYY-MM-DD`, URLs clickable).
2. **`data.csv`**:
   - Always save with `encoding="utf-8-sig"` (UTF-8 with BOM) so Microsoft Excel on Windows opens Korean and non-ASCII characters without garbling.
3. **`scraper.py`**:
   - Save the reusable crawler script in the task folder (with `--limit` and `--resume` CLI flags) so the user can re-run it anytime later.

Conclude by reporting total items collected, any skipped/blocked pages, a 3–5 row preview table, and clickable links to the saved Excel/CSV files.
