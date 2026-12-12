---
name: deep-crawler
description: "Bulk public web crawling and structured data extraction workflow (hidden JSON/API discovery -> static httpx/BeautifulSoup -> dynamic Playwright with XHR interception) with Excel/CSV delivery. Also defines when to use Antigravity's built-in interactive browser instead of scripted crawling (logged-in sites, UI workflows, small live lookups)."
---

# Deep Crawler: Tiered Web Data Collection & Export

Use this skill when the user wants structured data from websites exported into clean Excel/CSV/JSON files. Before writing any scraper script, always check **Step 0** to decide whether Antigravity's built-in browser is a better fit than scripted crawling.

---

## Step 0: Built-in Browser (`browser` Subagent) vs Scripted Crawler

Antigravity includes a live interactive built-in browser (`browser` subagent) that shares persistent user login state and interacts directly with rendered web UIs. **Do NOT default to writing Python crawlers when the built-in browser is cleaner and more reliable:**

1. **Use the Built-in Browser (`browser` subagent) INSTEAD of scripted crawling when**:
   - **Login / Authentication Is Required**: Intranets, seller/admin centers, Naver Cafe, Notion, webmail, or SaaS dashboards. Delegate to the `browser` subagent; if the user is not signed in yet, pause and ask them in plain Korean to log in directly inside the Antigravity browser pane, then resume in that same tab.
   - **Interactive Web Actions & Native Export Buttons**: Clicking menus, filling/submitting forms, applying UI filters, or clicking a site's own "엑셀 다운로드 / Export CSV" button (then clean/save the downloaded file into `output/` with Python).
   - **Quick Single-Page / Visual Lookups**: Checking a single complex JS dashboard, reservation/seat status, or < ~20 items where reading the live rendered tab is faster than building a custom Playwright script.
2. **Use `deep-crawler` (Tiers 0–3 Python scripts below) when**:
   - Collecting **bulk structured data from public pages** (dozens to thousands of items across paginated listings, sitemaps, JSON APIs, or infinite-scroll feeds) where speed, polite throttling, checkpoint resume, and repeatable scripts matter.

---

## Mandatory Policy & Compliance Circuit Breaker

Before running any crawler:
1. **Never Bypass Access Controls or Bot Challenges**:
   - **CAPTCHA / Anti-Bot Gates (`403` / Turnstile / reCAPTCHA)**: NEVER attempt to solve, click through, wait out, or bypass CAPTCHAs, proof-of-work challenges, or `403` anti-bot walls (neither in scripts nor in the browser). Stop immediately, explain clearly in plain Korean that the site blocks automated collection, and offer practical alternatives (e.g., opening the page in the built-in browser or saving the webpage/Excel file manually into `input/` for local cleanup).
   - **Login Walls (User's Own Account)**: Never attempt to bypass authentication or scrape credentials in scripts. Instead, switch to the **built-in browser (`browser` subagent)** workflow above so the user can sign in normally in the browser pane and let you continue safely.
2. **Respectful Throttling**:
   - Always apply polite jittered delays (`0.8s` to `2.0s`) between requests, cap concurrency (default `1` to `3`), and use bounded exponential backoff on transient `429`/`5xx` rate-limit errors (if `429` persists after 3 polite backoffs, pause and explain cleanly in Korean).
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
   uv sync --inexact --group crawler
   ```
   - **Prefer Already-Installed Chrome/Edge First** (check `.local_env.json` `browsers` — saves ~300MB download and avoids corporate firewall blocks): launch Playwright with `channel="chrome"` or `channel="msedge"`. Run `uv run playwright install chromium` ONLY if neither Chrome nor Edge is installed.
2. **Prefer XHR/Fetch Response Interception Over DOM Scraping**:
   Attach `page.on("response", handler)` to capture JSON API payloads as the page loads or scrolls. Fall back to DOM extraction only if no JSON payload exists.
3. **Mandatory Browser Cleanup & Windows UTF-8 Safety**:
   Always reconfigure stdout/stderr to UTF-8 at the top of `scraper.py` (`sys.stdout.reconfigure(encoding="utf-8", errors="replace")`) and wrap Playwright execution in `try ... finally` so Chromium never leaks background processes:
   ```python
   with sync_playwright() as p:
       browser = p.chromium.launch(headless=True, channel="msedge")  # or channel="chrome", fallback to default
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

Write every extracted record immediately to an append-only checkpoint file (`output/<task_slug>/checkpoint.jsonl`, always opened with explicit `encoding="utf-8"`) keyed by a unique ID or URL:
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
   - Save the reusable crawler script in the task folder (with UTF-8 stdout reconfigure and `--limit` / `--resume` flags for the **agent** to re-run whenever the user asks in plain Korean — never tell a non-developer user to type CLI flags manually).

Conclude by reporting total items collected, any skipped/blocked pages, a 3–5 row preview table, and clickable links to the saved Excel/CSV files.
