#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "playwright>=1.49.0",
#   "httpx>=0.27.0",
# ]
# ///
"""
web_ref.py — Self-contained, zero-daemon Playwright + Defuddle web reader
and 3-tier lossless raw image harvester (no Node.js required).

Subcommands:
  read <url>     Extract clean GFM Markdown + YAML frontmatter (0.1s HTTP passthrough for raw text/md/json)
  images <url>   Harvest lossless raw original images & inline SVGs with concurrent CDN master upgrades
  bundle <url>   Single-pass Markdown + local raw images rewritten inline
"""

from __future__ import annotations

import argparse
import asyncio
import base64
import hashlib
import json
import os
import re
import sys
import tempfile
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Callable
from urllib.parse import parse_qs, unquote, urlencode, urljoin, urlparse, urlunparse

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

DEFAULT_CHROME_UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)
if sys.platform == "win32":
    DEFAULT_CHROME_UA = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    )

MAX_SINGLE_WIRE_BYTES = 25 * 1024 * 1024  # 25 MB cap per single image
MAX_TOTAL_WIRE_BYTES = 150 * 1024 * 1024  # 150 MB total memory cap per page

SCRIPT_DIR = Path(__file__).resolve().parent
DEFUDDLE_BUNDLE_PATH = SCRIPT_DIR / "vendor" / "defuddle.full.js"

SIGNED_QUERY_KEYS = {
    "x-amz-signature",
    "x-amz-credential",
    "x-goog-signature",
    "signature",
    "sig",
    "token",
    "policy",
    "expires",
    "sv",
    "se",
    "sp",
}

PASSTHROUGH_CONTENT_TYPES = (
    "text/markdown",
    "text/x-markdown",
    "text/plain",
    "application/json",
    "application/ld+json",
    "application/xml",
    "text/xml",
    "application/rss+xml",
    "application/atom+xml",
)


# ---------------------------------------------------------------------------
# Pure URL / MIME / Markdown Utilities (SSOT)
# ---------------------------------------------------------------------------


def resolve_url_safe(raw_url: str, base_url: str | None = None) -> str | None:
    trimmed = (raw_url or "").strip()
    if not trimmed:
        return None
    if trimmed.startswith(("data:", "blob:")):
        return trimmed
    if trimmed.startswith(("javascript:", "about:")):
        return None
    try:
        resolved = urljoin(base_url, trimmed) if base_url else trimmed
        parsed = urlparse(resolved)
        if parsed.scheme in ("http", "https") and parsed.netloc:
            return resolved
        return None
    except Exception:
        return None


def normalize_url_key(raw_url: str, base_url: str | None = None) -> str:
    resolved = resolve_url_safe(raw_url, base_url)
    if not resolved:
        return ""
    if resolved.startswith(("data:", "blob:")):
        return resolved
    try:
        p = urlparse(resolved)
        return urlunparse((p.scheme, p.netloc, p.path, p.params, p.query, ""))
    except Exception:
        return resolved


def parse_srcset_candidates(srcset: str, base_url: str | None = None) -> list[tuple[str, float]]:
    """Parse HTML srcset preserving commas inside CDN path parameters (Cloudflare/Cloudinary)."""
    if not srcset or not srcset.strip():
        return []
    candidates: list[tuple[str, float]] = []
    pattern = re.compile(r"(\S+?)(?:\s+(\d+(?:\.\d+)?[wx]))?(?:\s*,\s+|\s*$)")
    for m in pattern.finditer(srcset.strip()):
        token = m.group(1) or ""
        desc = (m.group(2) or "").lower()
        if not desc and token.endswith(","):
            token = token[:-1]
        if not token:
            continue
        score = 1.0
        if desc.endswith("w"):
            try:
                score = float(desc[:-1]) or 1.0
            except ValueError:
                score = 1.0
        elif desc.endswith("x"):
            try:
                score = (float(desc[:-1]) or 1.0) * 1000.0
            except ValueError:
                score = 1000.0
        resolved = resolve_url_safe(token, base_url)
        if resolved:
            candidates.append((resolved, score))
    return candidates


def parse_best_srcset_candidate(srcset: str, base_url: str | None = None) -> str | None:
    candidates = parse_srcset_candidates(srcset, base_url)
    if not candidates:
        return None
    best_url, best_score = candidates[0]
    for url, score in candidates:
        if score >= best_score:
            best_url, best_score = url, score
    return best_url


def has_signed_query_params(query: str) -> bool:
    for key in parse_qs(query, keep_blank_values=True).keys():
        if key.lower() in SIGNED_QUERY_KEYS:
            return True
    return False


def unwrap_master_image_url(raw_url: str, base_url: str | None = None) -> str:
    """Unwrap 9 common CDN resize proxies & thumbnail paths to recover raw master URLs."""
    resolved = resolve_url_safe(raw_url, base_url)
    if not resolved or resolved.startswith(("data:", "blob:")):
        return resolved or raw_url

    try:
        u = urlparse(resolved)
        origin = f"{u.scheme}://{u.netloc}"
        hostname = (u.hostname or "").lower()
        qs = parse_qs(u.query, keep_blank_values=True)

        # 1. Next.js / Vercel Image Optimization: /_next/image?url=<encoded>&w=...&q=...
        if u.path.endswith("/_next/image") and qs.get("url"):
            inner = qs["url"][0]
            return urljoin(origin + "/", inner)

        # 2. Cloudflare Image Resizing: /cdn-cgi/image/<options>/<origin-url-or-path>
        cf_match = re.match(r"^/cdn-cgi/image/[^/]+/(.+)$", u.path)
        if cf_match:
            inner = cf_match.group(1)
            if inner.startswith(("https://", "http://")):
                return inner
            return urljoin(origin + "/", "/" + inner.lstrip("/"))

        # 3. Wikimedia / Wikipedia thumbnails -> raw master (including infinite-res .svg)
        if hostname.endswith("wikimedia.org") or hostname.endswith("wikipedia.org"):
            wiki_match = re.match(
                r"^(/wikipedia/[^/]+)/thumb/([0-9a-f]/[0-9a-f]{2}/[^/]+)/[^/]+$",
                u.path,
                re.IGNORECASE,
            )
            if wiki_match:
                master_host = "upload.wikimedia.org" if hostname == "thumb.wikimedia.org" else u.netloc
                return f"{u.scheme}://{master_host}{wiki_match.group(1)}/{wiki_match.group(2)}"

        # 4. Cafe24 product thumbnails: /web/product/(medium|small|tiny)/ -> /web/product/big/
        if re.search(r"/web/product/(?:medium|small|tiny)/", u.path):
            new_path = re.sub(r"/web/product/(?:medium|small|tiny)/", "/web/product/big/", u.path, count=1)
            return urlunparse((u.scheme, u.netloc, new_path, u.params, u.query, u.fragment))

        # 5. Substack CDN proxy: substackcdn.com/image/fetch/<opts>/<encoded-https-url>
        if hostname.endswith("substackcdn.com") and u.path.startswith("/image/fetch/"):
            emb = re.search(r"/(https?%3A%2F%2F.+|https?://.+)$", u.path, re.IGNORECASE)
            if emb:
                decoded = unquote(emb.group(1))
                if decoded.startswith(("http://", "https://")):
                    return decoded

        # 6. Medium / Miro image proxy
        if hostname == "miro.medium.com" and u.path.startswith("/v2/"):
            segs = [s for s in u.path.split("/") if s]
            asset_segs = [
                s
                for s in segs[1:]
                if not s.startswith(("resize:", "format:", "da:true"))
            ]
            if asset_segs and len(asset_segs) < len(segs) - 1:
                return f"{origin}/v2/{'/'.join(asset_segs)}"

        # 7. Cloudinary unsigned resize transforms
        if hostname == "res.cloudinary.com" and "/image/upload/" in u.path:
            idx = u.path.index("/image/upload/")
            prefix = u.path[: idx + len("/image/upload/")]
            rest = u.path[idx + len("/image/upload/") :].split("/")
            is_signed = any(re.match(r"^s--[A-Za-z0-9_-]+--$", seg) for seg in rest)
            if not is_signed and len(rest) >= 2:
                cleaned: list[str] = []
                stripped = False
                past_transforms = False
                for i, seg in enumerate(rest):
                    is_last = i == len(rest) - 1
                    looks_like_transform = (
                        not past_transforms
                        and not is_last
                        and not re.match(r"^v\d+$", seg)
                        and bool(re.match(r"^(?:[a-z]{1,3}_[^,/]+)(?:,[a-z]{1,3}_[^,/]+)*$", seg, re.IGNORECASE))
                    )
                    if looks_like_transform:
                        stripped = True
                        continue
                    past_transforms = True
                    cleaned.append(seg)
                if stripped and cleaned:
                    return f"{origin}{prefix}{'/'.join(cleaned)}"

        # 8. Shopify CDN resize params & legacy filename size suffixes (when unsigned)
        is_shopify = (
            hostname == "cdn.shopify.com"
            or "/cdn/shop/files/" in u.path
            or "/cdn/shop/products/" in u.path
        )
        if is_shopify and not has_signed_query_params(u.query):
            changed = False
            new_qs = dict(qs)
            for k in ("width", "height", "crop", "pad_color"):
                if k in new_qs:
                    del new_qs[k]
                    changed = True
            new_path = re.sub(
                r"_(?:pico|icon|thumb|small|compact|medium|large|grande|\d{2,4}x\d{0,4}|x\d{2,4})(?:_crop_[a-z]+)?(?=\.(?:jpe?g|png|webp|avif|gif)$)",
                "",
                u.path,
                flags=re.IGNORECASE,
            )
            if new_path != u.path:
                changed = True
            if changed:
                encoded_qs = urlencode(new_qs, doseq=True)
                return urlunparse((u.scheme, u.netloc, new_path, u.params, encoded_qs, u.fragment))

        # 9. WordPress generated thumbnails: /wp-content/uploads/.../name-300x200.jpg -> .../name.jpg
        if "/wp-content/uploads/" in u.path and not has_signed_query_params(u.query):
            wp_path = re.sub(
                r"-\d{2,4}x\d{2,4}(?=\.(?:jpe?g|png|webp|avif|gif)$)",
                "",
                u.path,
                flags=re.IGNORECASE,
            )
            if wp_path != u.path:
                return urlunparse((u.scheme, u.netloc, wp_path, u.params, u.query, u.fragment))

        return resolved
    except Exception:
        return resolved


def sniff_image_mime_type(buf: bytes) -> str | None:
    """Detect image MIME type directly from binary magic bytes."""
    if not buf or len(buf) < 12:
        return None
    if buf.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if buf.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if buf[:6] in (b"GIF87a", b"GIF89a"):
        return "image/gif"
    if buf[:4] == b"RIFF" and buf[8:12] == b"WEBP":
        return "image/webp"
    if buf[4:8] == b"ftyp" and buf[8:12] in (b"avif", b"avis"):
        return "image/avif"
    if buf[:2] == b"BM":
        return "image/bmp"
    if buf[:4] == b"\x00\x00\x01\x00":
        return "image/x-icon"
    head_text = buf[:512].decode("utf-8", errors="ignore").lstrip("\ufeff \t\r\n")
    if re.match(r"^(?:<\?xml[\s\S]*?)?<svg[\s>]", head_text, re.IGNORECASE):
        return "image/svg+xml"
    return None


def infer_image_extension(content_type: str, url: str, fallback: str = ".bin") -> str:
    ct = (content_type or "").lower().split(";")[0].strip()
    mime_map = {
        "image/png": ".png",
        "image/jpeg": ".jpg",
        "image/jpg": ".jpg",
        "image/webp": ".webp",
        "image/avif": ".avif",
        "image/gif": ".gif",
        "image/svg+xml": ".svg",
        "image/bmp": ".bmp",
        "image/x-icon": ".ico",
        "image/vnd.microsoft.icon": ".ico",
    }
    if ct in mime_map:
        return mime_map[ct]
    try:
        pathname = urlparse(url).path.lower()
        m = re.search(r"\.(png|jpe?g|webp|avif|gif|svg|bmp|ico)$", pathname)
        if m:
            ext = m.group(1)
            return ".jpg" if ext == "jpeg" else f".{ext}"
    except Exception:
        pass
    return fallback


def resolve_reliable_image_mime(header_ct: str, url: str, buf: bytes) -> str | None:
    if not buf:
        return None
    head_probe = buf[:128].lstrip(b"\xef\xbb\xbf \t\r\n").lower()
    if head_probe.startswith((b"<!doctype html", b"<html", b"<head", b"<body")):
        return None

    ct = (header_ct or "").lower().split(";")[0].strip()
    if ct.startswith("image/"):
        return ct

    # Never accept explicit HTML/JSON/script responses even if URL ends with .svg/.png (e.g. Wikipedia /wiki/File:*.svg)
    if ct and ct not in ("application/octet-stream", "binary/octet-stream", "application/binary"):
        return None

    # For missing or generic binary Content-Type, trust actual magic bytes only
    return sniff_image_mime_type(buf)


def rewrite_markdown_image_urls(
    markdown: str,
    resolve_local_path: Callable[[str], str | None],
) -> tuple[str, int]:
    """Rewrite ![alt](url "title") links while handling balanced parentheses in URLs (e.g. Wikipedia)."""
    out: list[str] = []
    i = 0
    n = len(markdown)
    rewritten_count = 0

    while i < n:
        start = markdown.find("![", i)
        if start == -1:
            out.append(markdown[i:])
            break

        out.append(markdown[i:start])
        alt_end = start + 2
        found_alt_end = False
        while alt_end < n:
            ch = markdown[alt_end]
            if ch == "\\":
                alt_end += 2
                continue
            if ch == "]":
                found_alt_end = True
                break
            if ch == "\n":
                break
            alt_end += 1

        if not found_alt_end or alt_end + 1 >= n or markdown[alt_end + 1] != "(":
            out.append("![")
            i = start + 2
            continue

        alt = markdown[start + 2 : alt_end]
        pos = alt_end + 2
        while pos < n and markdown[pos] in (" ", "\t"):
            pos += 1

        raw_target = ""
        close_paren = -1

        if pos < n and markdown[pos] == "<":
            angle_end = markdown.find(">", pos + 1)
            if angle_end != -1:
                raw_target = markdown[pos + 1 : angle_end]
                scan = angle_end + 1
                while scan < n and markdown[scan] not in (")", "\n"):
                    scan += 1
                if scan < n and markdown[scan] == ")":
                    close_paren = scan
        else:
            url_start = pos
            depth = 0
            url_end = -1
            scan = pos
            while scan < n:
                ch = markdown[scan]
                if ch == "\n":
                    break
                if ch == "\\":
                    scan += 2
                    continue
                if ch == "(":
                    depth += 1
                elif ch == ")":
                    if depth == 0:
                        url_end = scan
                        close_paren = scan
                        break
                    depth -= 1
                elif ch in (" ", "\t") and depth == 0:
                    url_end = scan
                    t_scan = scan + 1
                    in_quote: str | None = None
                    while t_scan < n:
                        tc = markdown[t_scan]
                        if tc == "\n":
                            break
                        if tc == "\\":
                            t_scan += 2
                            continue
                        if in_quote:
                            if tc == in_quote:
                                in_quote = None
                        elif tc in ('"', "'"):
                            in_quote = tc
                        elif tc == ")":
                            close_paren = t_scan
                            break
                        t_scan += 1
                    break
                scan += 1
            if url_end != -1:
                raw_target = markdown[url_start:url_end]

        if close_paren == -1 or not raw_target:
            out.append("![")
            i = start + 2
            continue

        local_path = resolve_local_path(raw_target)
        if local_path:
            rewritten_count += 1
            out.append(f"![{alt}]({local_path})")
        else:
            out.append(markdown[start : close_paren + 1])

        i = close_paren + 1

    return "".join(out), rewritten_count


def slugify_url(raw_url: str) -> str:
    try:
        u = urlparse(raw_url)
        host = re.sub(r"^www\.", "", u.hostname or "")
        host = re.sub(r"[^a-z0-9.-]+", "-", host, flags=re.IGNORECASE)
        path_slug = re.sub(r"/+", "-", u.path)
        path_slug = re.sub(r"[^a-z0-9_-]+", "", path_slug, flags=re.IGNORECASE).strip("-")[:40]
        digest = hashlib.sha256(raw_url.encode("utf-8")).hexdigest()[:8]
        parts = [p for p in (host, path_slug, digest) if p]
        return "_".join(parts).lower()
    except Exception:
        digest = hashlib.sha256(raw_url.encode("utf-8")).hexdigest()[:10]
        return f"page_{digest}"


def sanitize_file_stem(raw: str, fallback: str = "asset") -> str:
    cleaned = (raw or "").strip().lower()
    cleaned = re.sub(r"\.[a-z0-9]{2,5}$", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"[^a-z0-9_-]+", "-", cleaned).strip("-")[:48]
    return cleaned or fallback


def detect_anti_bot_challenge(html: str, title: str = "", status: int = 200) -> str | None:
    lower_title = (title or "").lower().strip()
    head_sample = (html or "")[:16000].lower()

    is_title = (
        lower_title == "just a moment..."
        or "attention required! | cloudflare" in lower_title
        or "access to this page has been denied" in lower_title
        or lower_title == "security check"
    )
    is_body = (
        "cf-challenge-running" in head_sample
        or "challenges.cloudflare.com/turnstile" in head_sample
        or 'id="px-captcha"' in head_sample
        or (status == 403 and "verify you are human" in head_sample)
    )
    if is_title or is_body:
        suffix = f', title="{title}"' if title else ""
        return f"ANTI_BOT_CHALLENGE (HTTP {status}{suffix})"
    return None


def default_output_dir(url: str) -> Path:
    slug = slugify_url(url)
    cwd_output = Path.cwd() / "output"
    if cwd_output.is_dir():
        return (cwd_output / "web-ref" / slug).resolve()
    return (Path(tempfile.gettempdir()) / "web-ref" / slug).resolve()


def format_markdown_with_frontmatter(
    title: str,
    author: str,
    site: str,
    published: str,
    source_url: str,
    extractor_type: str,
    word_count: int,
    body_markdown: str,
    include_frontmatter: bool = True,
) -> str:
    if not include_frontmatter:
        return body_markdown
    lines = [
        "---",
        f"title: {json.dumps(title or '', ensure_ascii=False)}",
        f"author: {json.dumps(author or '', ensure_ascii=False)}",
        f"site: {json.dumps(site or '', ensure_ascii=False)}",
        f"published: {json.dumps(published or '', ensure_ascii=False)}",
        f"source: {json.dumps(source_url, ensure_ascii=False)}",
        f"extractor: {json.dumps(extractor_type or 'generic', ensure_ascii=False)}",
        f"word_count: {word_count}",
        "---",
        "",
    ]
    return "\n".join(lines) + body_markdown


# ---------------------------------------------------------------------------
# Data Models
# ---------------------------------------------------------------------------


@dataclass
class WebReadResult:
    url: str
    final_url: str
    status: int
    transport_used: str
    blocked: str | None
    title: str
    author: str
    site: str
    published: str
    extractor_type: str
    word_count: int
    markdown: str
    saved_path: str | None
    elapsed_ms: int


@dataclass
class HarvestedImageItem:
    index: int
    file_name: str
    local_path: str
    source_type: str
    capture_method: str
    original_dom_url: str
    resolved_url: str
    mime_type: str
    bytes: int
    rendered_width: int
    rendered_height: int
    natural_width: int
    natural_height: int
    alt: str


@dataclass
class WebImagesResult:
    url: str
    final_url: str
    status: int
    blocked: str | None
    output_dir: str
    manifest_path: str | None
    intercepted_network_count: int
    images: list[HarvestedImageItem]
    elapsed_ms: int


@dataclass
class WebBundleResult:
    read: WebReadResult
    images: WebImagesResult
    rewritten_image_count: int


# ---------------------------------------------------------------------------
# Browser Scripts (Shadow DOM <slot> + <picture> media + Scroll + SVG)
# ---------------------------------------------------------------------------

STABILIZE_PAGE_JS = """
async ({ steps, delay, expand }) => {
  for (const img of Array.from(document.querySelectorAll('img'))) {
    if (img.loading === 'lazy') img.loading = 'eager';
  }

  if (expand) {
    for (const det of Array.from(document.querySelectorAll('details:not([open])'))) {
      det.setAttribute('open', '');
    }

    const CHROME_EXCLUDE =
      'nav, header, footer, aside, [role="navigation"], [role="menubar"], [role="menu"], [role="toolbar"], [role="dialog"], [aria-modal="true"]';

    function isSafeContentButton(btn) {
      if (btn.disabled) return false;
      if (btn.closest(CHROME_EXCLUDE)) return false;
      if (btn.getAttribute('aria-haspopup')) return false;
      const cs = window.getComputedStyle(btn);
      if (cs.display === 'none' || cs.visibility === 'hidden' || Number.parseFloat(cs.opacity) <= 0.01) {
        return false;
      }
      return true;
    }

    function normalizedBtnText(btn) {
      return (btn.textContent || '').trim().replace(/\\s+/g, ' ');
    }

    // Phase 1: Click safe progressive-disclosure "Show more / N more sections / 더보기" buttons
    const showMoreRe =
      /^(?:show more|read more|see more|load more|\\d+\\s+more\\s+[a-z가-힣]+|더\\s*보기|더보기|전체\\s*보기|모두\\s*보기|펼쳐\\s*보기)$/i;
    let expandedAny = false;
    for (let round = 0; round < 2; round++) {
      let roundClicked = 0;
      const allBtns = Array.from(document.querySelectorAll('button'));
      for (const btn of allBtns) {
        if (roundClicked >= 10) break;
        if (!isSafeContentButton(btn)) continue;
        const txt = normalizedBtnText(btn);
        const purpose = (btn.getAttribute('data-purpose') || '').toLowerCase();
        if (purpose === 'show-more' || showMoreRe.test(txt)) {
          try {
            btn.click();
            roundClicked += 1;
            expandedAny = true;
          } catch {}
        }
      }
      if (roundClicked > 0) {
        await new Promise((r) => setTimeout(r, 300));
      } else {
        break;
      }
    }

    // Phase 2: Click bulk "Expand all sections / 모두 펼치기" toggles first (avoids 30+ individual clicks)
    const expandAllRe =
      /^(?:expand all(?:\\s+[a-z]+)?|open all(?:\\s+[a-z]+)?|모두\\s*펼치기|전체\\s*펼치기|모두\\s*열기)$/i;
    let bulkClicked = 0;
    for (const btn of Array.from(document.querySelectorAll('button'))) {
      if (bulkClicked >= 5) break;
      if (!isSafeContentButton(btn)) continue;
      const txt = normalizedBtnText(btn);
      const purpose = (btn.getAttribute('data-purpose') || '').toLowerCase();
      if (purpose === 'expand-toggle' || expandAllRe.test(txt)) {
        try {
          btn.click();
          bulkClicked += 1;
          expandedAny = true;
        } catch {}
      }
    }
    if (bulkClicked > 0) {
      await new Promise((r) => setTimeout(r, 350));
    }

    // Phase 3: Click remaining collapsed content accordion buttons (works even when page omits <main>/<section>)
    const accordionTriggers = Array.from(document.querySelectorAll('button[aria-expanded="false"]')).filter(
      (btn) => isSafeContentButton(btn) && normalizedBtnText(btn).length >= 2
    );
    let clicked = 0;
    for (const btn of accordionTriggers) {
      if (clicked >= 60) break;
      try {
        btn.click();
        clicked += 1;
        expandedAny = true;
      } catch {}
    }
    if (clicked > 0) {
      await new Promise((r) => setTimeout(r, 300));
    } else if (expandedAny) {
      await new Promise((r) => setTimeout(r, 150));
    }
  }

  let innerScroller = null;
  let maxOverflow = 0;
  for (const el of Array.from(document.querySelectorAll('main, [role="main"], div'))) {
    const sh = el.scrollHeight;
    const ch = el.clientHeight;
    if (sh - ch > maxOverflow && ch >= 300) {
      const oy = window.getComputedStyle(el).overflowY;
      if (oy === 'auto' || oy === 'scroll') {
        maxOverflow = sh - ch;
        innerScroller = el;
      }
    }
  }

  for (let i = 0; i < steps; i++) {
    window.scrollBy(0, 900);
    if (innerScroller) innerScroller.scrollBy(0, 900);
    await new Promise((r) => setTimeout(r, delay));
    for (const img of Array.from(document.querySelectorAll('img[loading="lazy"]'))) {
      img.loading = 'eager';
    }
    const winAtBottom =
      window.innerHeight + window.scrollY >= (document.documentElement?.scrollHeight || document.body.scrollHeight);
    const innerAtBottom =
      !innerScroller || innerScroller.clientHeight + innerScroller.scrollTop >= innerScroller.scrollHeight;
    if (winAtBottom && innerAtBottom) break;
  }
}
"""

EXTRACT_PRECLEANED_DOM_JS = """
() => {
  function cloneNodeClean(node, insideDetails, slottedNodes) {
    if (node.nodeType === Node.TEXT_NODE) {
      return document.createTextNode(node.nodeValue || '');
    }
    if (node.nodeType !== Node.ELEMENT_NODE) {
      return null;
    }

    const el = node;
    const tag = el.tagName.toLowerCase();
    if (tag === 'script' || tag === 'noscript' || tag === 'template') {
      return null;
    }

    const inHead = Boolean(el.closest('head')) || tag === 'head';
    if (tag === 'style' && !inHead) {
      return null;
    }

    if (tag === 'slot') {
      const assigned = typeof el.assignedNodes === 'function' ? el.assignedNodes({ flatten: true }) : [];
      const frag = document.createDocumentFragment();
      const sources = assigned.length > 0 ? assigned : Array.from(el.childNodes);
      for (const sNode of sources) {
        if (assigned.length > 0 && slottedNodes) slottedNodes.add(sNode);
        const c = cloneNodeClean(sNode, insideDetails, slottedNodes);
        if (c) frag.appendChild(c);
      }
      return frag;
    }

    const nextInsideDetails = insideDetails || tag === 'details';

    if (!inHead && tag !== 'html' && tag !== 'body') {
      const cs = window.getComputedStyle(el);
      const isModalOverlay =
        el.getAttribute('aria-modal') === 'true' &&
        (cs.position === 'fixed' || cs.position === 'sticky');
      if (isModalOverlay) return null;
      if (!nextInsideDetails && (cs.display === 'none' || cs.visibility === 'hidden')) {
        return null;
      }
    }

    const clone = el.cloneNode(false);

    if (tag === 'img') {
      if (el.currentSrc) {
        clone.setAttribute('data-webref-current-src', el.currentSrc);
      }
      const picture = el.closest('picture');
      if (picture) {
        const matchedSrcsets = [];
        for (const srcEl of Array.from(picture.querySelectorAll('source[srcset]'))) {
          const media = (srcEl.getAttribute('media') || '').trim();
          if (media) {
            try {
              if (!window.matchMedia(media).matches) continue;
            } catch {}
          }
          const ss = (srcEl.getAttribute('srcset') || '').trim();
          if (ss) matchedSrcsets.push(ss);
        }
        if (matchedSrcsets.length > 0) {
          clone.setAttribute('data-webref-picture-srcset', matchedSrcsets.join(', '));
        }
      }
    }

    const sr = el.shadowRoot;
    if (sr) {
      const hostSlotted = new Set();
      const hasSlot = Boolean(sr.querySelector('slot'));
      for (const srChild of Array.from(sr.childNodes)) {
        if (srChild.nodeType === Node.ELEMENT_NODE && srChild.tagName.toLowerCase() === 'style') {
          continue;
        }
        const c = cloneNodeClean(srChild, nextInsideDetails, hostSlotted);
        if (c) clone.appendChild(c);
      }
      if (!hasSlot) {
        for (const child of Array.from(el.childNodes)) {
          if (hostSlotted.has(child)) continue;
          const c = cloneNodeClean(child, nextInsideDetails, slottedNodes);
          if (c) clone.appendChild(c);
        }
      }
      return clone;
    }

    for (const child of Array.from(el.childNodes)) {
      const c = cloneNodeClean(child, nextInsideDetails, slottedNodes);
      if (c) clone.appendChild(c);
    }

    return clone;
  }

  const rootClone = cloneNodeClean(document.documentElement, false, undefined);
  return '<!DOCTYPE html>\\n' + (rootClone ? rootClone.outerHTML : document.documentElement.outerHTML);
}
"""

COLLECT_DOM_MEDIA_JS = """
({ minRaster, minSvg, wantSvg }) => {
  const results = [];

  function isHiddenElement(el) {
    const cs = window.getComputedStyle(el);
    return cs.display === 'none' || cs.visibility === 'hidden' || Number.parseFloat(cs.opacity) <= 0.01;
  }

  function serializePreparedSvg(svg, rect) {
    const clone = svg.cloneNode(true);
    if (!clone.getAttribute('xmlns')) clone.setAttribute('xmlns', 'http://www.w3.org/2000/svg');
    const w = Math.round(rect.width) || Number.parseFloat(svg.getAttribute('width') || '0') || 256;
    const h = Math.round(rect.height) || Number.parseFloat(svg.getAttribute('height') || '0') || 256;
    if (!clone.getAttribute('viewBox')) clone.setAttribute('viewBox', `0 0 ${w} ${h}`);
    clone.setAttribute('width', String(w));
    clone.setAttribute('height', String(h));

    const computedColor = window.getComputedStyle(svg).color;
    if (computedColor) {
      clone.setAttribute('style', `color: ${computedColor}; ${clone.getAttribute('style') || ''}`);
    }

    const uses = Array.from(clone.querySelectorAll('use'));
    if (uses.length > 0) {
      let defs = clone.querySelector('defs');
      for (const useEl of uses) {
        const href = useEl.getAttribute('href') || useEl.getAttribute('xlink:href') || '';
        if (href.startsWith('#') && href.length > 1) {
          const targetId = href.slice(1);
          if (!clone.querySelector(`#${CSS.escape(targetId)}`)) {
            const docTarget = document.getElementById(targetId);
            if (docTarget) {
              if (!defs) {
                defs = document.createElementNS('http://www.w3.org/2000/svg', 'defs');
                clone.insertBefore(defs, clone.firstChild);
              }
              defs.appendChild(docTarget.cloneNode(true));
            }
          }
        }
      }
    }
    return clone.outerHTML;
  }

  function findParentMediaHref(el) {
    const anchor = el.closest('a[href]');
    if (!anchor) return '';
    const href = anchor.href || '';
    if (/\\/(?:wiki\\/)?(?:File|Image|Media):/i.test(href)) return '';
    if (/\\.(?:svg|png|jpe?g|webp|avif|gif)(?:\\?|$)/i.test(href)) return href;
    return '';
  }

  function walkRoot(root) {
    const elements = Array.from(root.querySelectorAll('*'));
    for (const el of elements) {
      if (el.shadowRoot) walkRoot(el.shadowRoot);
      const tag = el.tagName.toLowerCase();

      if (tag === 'img') {
        if (isHiddenElement(el)) continue;
        const rect = el.getBoundingClientRect();
        const rw = Math.round(rect.width);
        const rh = Math.round(rect.height);
        const nw = el.naturalWidth || 0;
        const nh = el.naturalHeight || 0;

        if (nw > 0 && nh > 0 && nw <= 4 && nh <= 4 && rw <= 8 && rh <= 8) continue;
        if (Math.max(rw, nw) < minRaster || Math.max(rh, nh) < minRaster) continue;

        const picture = el.closest('picture');
        let pictureSrcset = '';
        if (picture) {
          const matched = [];
          for (const s of Array.from(picture.querySelectorAll('source[srcset]'))) {
            const media = (s.getAttribute('media') || '').trim();
            if (media) {
              try {
                if (!window.matchMedia(media).matches) continue;
              } catch {}
            }
            const ss = (s.getAttribute('srcset') || '').trim();
            if (ss) matched.push(ss);
          }
          pictureSrcset = matched.join(', ');
        }

        const captionEl = el.closest('figure')?.querySelector('figcaption');
        const alt =
          (el.getAttribute('alt') || '').trim() ||
          (el.getAttribute('aria-label') || '').trim() ||
          (captionEl?.textContent || '').trim().slice(0, 120);

        results.push({
          sourceType: picture ? 'picture' : 'img',
          currentSrc: el.currentSrc || '',
          rawSrc: el.getAttribute('src') || '',
          srcset: el.getAttribute('srcset') || el.getAttribute('data-srcset') || '',
          pictureSrcset,
          lazySrc:
            el.getAttribute('data-orig-file') ||
            el.getAttribute('data-original') ||
            el.getAttribute('data-src') ||
            el.getAttribute('data-lazy-src') ||
            el.getAttribute('data-actualsrc') ||
            '',
          parentLinkMediaUrl: findParentMediaHref(el),
          svgMarkup: '',
          alt,
          renderedWidth: rw,
          renderedHeight: rh,
          naturalWidth: nw,
          naturalHeight: nh,
        });
        continue;
      }

      if (wantSvg && tag === 'svg') {
        if (el.parentElement?.closest('svg')) continue;
        if (isHiddenElement(el)) continue;
        const rect = el.getBoundingClientRect();
        const rw = Math.round(rect.width);
        const rh = Math.round(rect.height);
        if (rw < minSvg || rh < minSvg) continue;

        const titleText = (el.querySelector('title')?.textContent || '').trim();
        const ariaLabel = (el.getAttribute('aria-label') || '').trim();
        results.push({
          sourceType: 'inline-svg',
          currentSrc: '',
          rawSrc: '',
          srcset: '',
          pictureSrcset: '',
          lazySrc: '',
          parentLinkMediaUrl: '',
          svgMarkup: serializePreparedSvg(el, rect),
          alt: ariaLabel || titleText || 'inline-svg-diagram',
          renderedWidth: rw,
          renderedHeight: rh,
          naturalWidth: rw,
          naturalHeight: rh,
        });
        continue;
      }

      if (!isHiddenElement(el)) {
        const cs = window.getComputedStyle(el);
        const bg = cs.backgroundImage || '';
        if (bg && bg !== 'none' && bg.includes('url(')) {
          const rect = el.getBoundingClientRect();
          const rw = Math.round(rect.width);
          const rh = Math.round(rect.height);
          if (rw >= minRaster && rh >= minRaster) {
            const m = bg.match(/url\\(["']?([^"')]+)["']?\\)/i);
            const bgUrl = m?.[1]?.trim() || '';
            if (bgUrl && !bgUrl.startsWith('data:image/gif')) {
              results.push({
                sourceType: 'background',
                currentSrc: bgUrl,
                rawSrc: bgUrl,
                srcset: '',
                pictureSrcset: '',
                lazySrc: '',
                parentLinkMediaUrl: '',
                svgMarkup: '',
                alt: (el.getAttribute('aria-label') || '').trim() || 'background-image',
                renderedWidth: rw,
                renderedHeight: rh,
                naturalWidth: rw,
                naturalHeight: rh,
              });
            }
          }
        }
      }
    }
  }

  if (document.body) walkRoot(document.body);
  return results;
}
"""


# ---------------------------------------------------------------------------
# Fast HTTP Passthrough for Plain Text / Markdown / JSON / llms.txt
# ---------------------------------------------------------------------------


async def try_raw_text_passthrough(
    url: str,
    timeout_ms: int,
    output_dir: Path | None,
    t0: float,
) -> WebReadResult | None:
    """Return raw text/markdown/json endpoints directly via httpx (~0.1-0.2s) without Chrome."""
    import httpx

    parsed = urlparse(url)
    path_lower = parsed.path.lower()
    looks_raw = path_lower.endswith((".md", ".markdown", ".txt", ".json", ".xml", ".yaml", ".yml"))

    # Only probe HEAD first when URL doesn't obviously end in a raw extension so HTML pages pay minimal overhead
    timeout_s = max(3.0, min(timeout_ms / 1000.0, 10.0))
    headers = {
        "User-Agent": DEFAULT_CHROME_UA,
        "Accept": "text/markdown,text/plain,application/json,*/*;q=0.8",
    }
    try:
        async with httpx.AsyncClient(follow_redirects=True, timeout=timeout_s) as client:
            if not looks_raw:
                head = await client.head(url, headers=headers)
                ct = (head.headers.get("content-type") or "").lower().split(";")[0].strip()
                if not any(ct.startswith(p) for p in PASSTHROUGH_CONTENT_TYPES):
                    return None
            resp = await client.get(url, headers=headers)
            ct = (resp.headers.get("content-type") or "").lower().split(";")[0].strip()
            if resp.status_code >= 400 or not any(ct.startswith(p) for p in PASSTHROUGH_CONTENT_TYPES):
                return None

            text = resp.text
            final_url = str(resp.url)
            already_has_frontmatter = False
            title = Path(urlparse(final_url).path).name or urlparse(final_url).netloc
            if ct in ("application/json", "application/ld+json"):
                body_md = f"```json\n{text.strip()}\n```\n"
            else:
                body_md = text
                fm_match = re.match(r"^---\r?\n([\s\S]*?)\r?\n---\r?\n", text)
                if fm_match:
                    already_has_frontmatter = True
                    title_match = re.search(r"^title:\s*(.+)$", fm_match.group(1), re.MULTILINE)
                    if title_match:
                        title = title_match.group(1).strip().strip('"\'')

            words = len(re.findall(r"\S+", text))
            markdown = (
                body_md
                if already_has_frontmatter
                else format_markdown_with_frontmatter(
                    title=title,
                    author="",
                    site=urlparse(final_url).netloc,
                    published="",
                    source_url=final_url,
                    extractor_type=f"passthrough:{ct}",
                    word_count=words,
                    body_markdown=body_md,
                    include_frontmatter=True,
                )
            )
            saved_path: str | None = None
            if output_dir is not None:
                output_dir.mkdir(parents=True, exist_ok=True)
                md_file = output_dir / "index.md"
                md_file.write_text(markdown, encoding="utf-8")
                saved_path = str(md_file.resolve())

            return WebReadResult(
                url=url,
                final_url=final_url,
                status=resp.status_code,
                transport_used="http-passthrough",
                blocked=None,
                title=title,
                author="",
                site=urlparse(final_url).netloc,
                published="",
                extractor_type=f"passthrough:{ct}",
                word_count=words,
                markdown=markdown,
                saved_path=saved_path,
                elapsed_ms=int((time.perf_counter() - t0) * 1000),
            )
    except Exception:
        return None


# ---------------------------------------------------------------------------
# Playwright Browser & CSP-Proof Defuddle Sandbox
# ---------------------------------------------------------------------------


async def launch_local_browser(playwright: Any) -> Any:
    attempts: list[dict[str, Any]] = [
        {"channel": "chrome", "headless": True},
        {"channel": "msedge", "headless": True},
        {"headless": True},
    ]
    last_err: Exception | None = None
    for kwargs in attempts:
        try:
            return await playwright.chromium.launch(**kwargs)
        except Exception as exc:
            last_err = exc
    raise RuntimeError(f"Failed to launch local Chrome/Edge/Chromium: {last_err}")


async def create_standard_context(browser: Any) -> Any:
    return await browser.new_context(
        user_agent=DEFAULT_CHROME_UA,
        locale="ko-KR",
        viewport={"width": 1280, "height": 900},
        device_scale_factor=2,
        extra_http_headers={
            "Accept-Language": "ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7",
        },
    )


async def run_defuddle_in_sandbox(
    context: Any,
    cleaned_html: str,
    page_url: str,
    full_page: bool = False,
) -> dict[str, Any]:
    """
    Runs official defuddle.full.js inside a clean about:blank page (zero target-site CSP
    or AMD loader interference) while upgrading <img> src URLs via SSOT Python unwrappers.
    """
    if not DEFUDDLE_BUNDLE_PATH.is_file():
        raise FileNotFoundError(f"Missing bundled Defuddle script: {DEFUDDLE_BUNDLE_PATH}")

    sandbox_page = await context.new_page()
    try:
        await sandbox_page.add_script_tag(path=str(DEFUDDLE_BUNDLE_PATH))

        # Step 1: Parse cleaned HTML into a detached DOM and collect raw <img> attributes
        raw_imgs: list[dict[str, str]] = await sandbox_page.evaluate(
            """
            (html) => {
              const doc = new DOMParser().parseFromString(html, 'text/html');
              window.__webrefDoc = doc;
              const imgs = Array.from(doc.querySelectorAll('img'));
              window.__webrefImgs = imgs;
              return imgs.map((img) => ({
                pictureSrcset: img.getAttribute('data-webref-picture-srcset') || '',
                imgSrcset: img.getAttribute('srcset') || img.getAttribute('data-srcset') || '',
                lazySrc:
                  img.getAttribute('data-orig-file') ||
                  img.getAttribute('data-original') ||
                  img.getAttribute('data-src') ||
                  img.getAttribute('data-lazy-src') ||
                  img.getAttribute('data-actualsrc') ||
                  '',
                currentSrc: img.getAttribute('data-webref-current-src') || '',
                src: img.getAttribute('src') || '',
              }));
            }
            """,
            cleaned_html,
        )

        # Compute SSOT upgraded URLs in Python (single source of truth across reader & harvester)
        upgraded_srcs: list[str] = []
        for info in raw_imgs:
            combined_srcset = ", ".join(s for s in (info["pictureSrcset"], info["imgSrcset"]) if s)
            best_srcset = parse_best_srcset_candidate(combined_srcset, page_url)
            chosen = best_srcset or info["lazySrc"] or info["currentSrc"] or info["src"] or ""
            upgraded_srcs.append(unwrap_master_image_url(chosen, page_url) if chosen else "")

        # Step 2: Apply upgraded URLs and invoke Defuddle (with relaxed retry for short extractions or --full mode)
        parsed = await sandbox_page.evaluate(
            """
            ({ url, upgradedSrcs, fullPage }) => {
              const doc = window.__webrefDoc;
              const imgs = window.__webrefImgs || [];
              for (let i = 0; i < imgs.length; i++) {
                const img = imgs[i];
                img.removeAttribute('data-webref-picture-srcset');
                img.removeAttribute('data-webref-current-src');
                if (upgradedSrcs[i]) {
                  img.setAttribute('src', upgradedSrcs[i]);
                }
              }

              if (doc.head && !doc.head.querySelector('base')) {
                const base = doc.createElement('base');
                base.setAttribute('href', url);
                doc.head.prepend(base);
              }

              const DefuddleCtor = window.Defuddle?.default || window.Defuddle;
              const bodyTextLen = (doc.body?.textContent || '').trim().length;

              function runOnce(relaxed) {
                const cloneDoc = doc.cloneNode(true);
                const opts = {
                  url,
                  markdown: true,
                  includeReplies: 'extractors',
                  ...(relaxed
                    ? {
                        removeLowScoring: false,
                        removePartialSelectors: false,
                        removeContentPatterns: false,
                        removeHiddenElements: false,
                      }
                    : {}),
                };
                const res = new DefuddleCtor(cloneDoc, opts).parse();
                const md = (res.contentMarkdown ?? res.content ?? '').trim();
                return { res, md };
              }

              let attempt = runOnce(Boolean(fullPage));
              if (!fullPage && attempt.md.length < 80 && bodyTextLen > 250) {
                const relaxedAttempt = runOnce(true);
                if (relaxedAttempt.md.length > attempt.md.length) {
                  attempt = relaxedAttempt;
                }
              }

              const { res, md } = attempt;
              return {
                title: res.title || '',
                author: res.author || '',
                site: res.site || res.domain || '',
                published: res.published || '',
                extractorType: res.extractorType || 'generic',
                wordCount: res.wordCount || 0,
                bodyMarkdown: md,
              };
            }
            """,
            {"url": page_url, "upgradedSrcs": upgraded_srcs, "fullPage": full_page},
        )
        return parsed
    finally:
        await sandbox_page.close()


# ---------------------------------------------------------------------------
# Wire Image Interceptor & 3-Tier Lossless Image Harvester
# ---------------------------------------------------------------------------


@dataclass
class CapturedWireImage:
    final_url: str
    mime_type: str
    data: bytes


class WireImageInterceptor:
    def __init__(
        self,
        page: Any,
        max_single_bytes: int = MAX_SINGLE_WIRE_BYTES,
        max_total_bytes: int = MAX_TOTAL_WIRE_BYTES,
    ) -> None:
        self.by_url: dict[str, CapturedWireImage] = {}
        self._tasks: list[asyncio.Task[None]] = []
        self._max_single_bytes = max_single_bytes
        self._max_total_bytes = max_total_bytes
        self.raw_count = 0
        self.cached_bytes = 0
        page.on("response", self._on_response)

    def _collect_redirect_chain(self, req: Any, final_url: str) -> list[str]:
        urls: set[str] = set()
        nf = normalize_url_key(final_url)
        if nf:
            urls.add(nf)
        cur = req
        while cur is not None:
            nk = normalize_url_key(cur.url)
            if nk:
                urls.add(nk)
            cur = cur.redirected_from
        return list(urls)

    def _on_response(self, res: Any) -> None:
        status = res.status
        if status < 200 or status >= 300:
            return
        headers = res.headers or {}
        ct = (headers.get("content-type") or "").lower().split(";")[0].strip()
        rt = res.request.resource_type
        if not ct.startswith("image/") and rt != "image":
            return
        try:
            declared_len = int(headers.get("content-length") or "0")
        except ValueError:
            declared_len = 0
        if declared_len > self._max_single_bytes or (self.cached_bytes + declared_len) > self._max_total_bytes:
            return

        async def _capture() -> None:
            try:
                buf = await res.body()
            except Exception:
                return
            if not buf or len(buf) < 64 or len(buf) > self._max_single_bytes:
                return
            if (self.cached_bytes + len(buf)) > self._max_total_bytes:
                return
            mime_type = resolve_reliable_image_mime(ct, res.url, buf)
            if not mime_type:
                return
            self.raw_count += 1
            self.cached_bytes += len(buf)
            entry = CapturedWireImage(final_url=res.url, mime_type=mime_type, data=buf)
            for key in self._collect_redirect_chain(res.request, res.url):
                prev = self.by_url.get(key)
                if prev is None or len(buf) >= len(prev.data):
                    self.by_url[key] = entry

        self._tasks.append(asyncio.create_task(_capture()))

    async def flush(self) -> None:
        if not self._tasks:
            return
        try:
            await asyncio.wait_for(asyncio.gather(*self._tasks, return_exceptions=True), timeout=2.5)
        except asyncio.TimeoutError:
            pass


def decode_data_image_uri(data_uri: str) -> tuple[bytes, str] | None:
    m = re.match(r"^data:(image/[a-z0-9.+-]+)(;base64)?,([\s\S]+)$", data_uri, re.IGNORECASE)
    if not m:
        return None
    mime_type = m.group(1).lower()
    is_b64 = bool(m.group(2))
    payload = m.group(3)
    try:
        buf = base64.b64decode(payload) if is_b64 else unquote(payload).encode("utf-8")
    except Exception:
        return None
    return (buf, mime_type) if len(buf) >= 64 else None


async def fetch_blob_in_page(page: Any, blob_url: str) -> tuple[bytes, str] | None:
    try:
        res = await page.evaluate(
            """
            async (u) => {
              const r = await fetch(u);
              const ab = await r.arrayBuffer();
              return {
                mimeType: r.headers.get('content-type') || '',
                bytes: Array.from(new Uint8Array(ab)),
              };
            }
            """,
            blob_url,
        )
        if not res or len(res.get("bytes") or []) < 64:
            return None
        buf = bytes(res["bytes"])
        mime = resolve_reliable_image_mime(res.get("mimeType") or "", "", buf) or "image/png"
        return buf, mime
    except Exception:
        return None


async def try_fetch_master_in_context(
    context: Any,
    master_url: str,
    referer_url: str,
) -> tuple[bytes, str] | None:
    try:
        resp = await context.request.get(
            master_url,
            headers={
                "Referer": referer_url,
                "Accept": "image/svg+xml,image/png,image/webp,image/avif,image/*,*/*;q=0.8",
            },
            timeout=10000,
        )
        if not resp.ok:
            return None
        buf = await resp.body()
        if not buf or len(buf) < 64 or len(buf) > MAX_SINGLE_WIRE_BYTES:
            return None
        ct = (resp.headers.get("content-type") or "").lower().split(";")[0].strip()
        mime = resolve_reliable_image_mime(ct, master_url, buf)
        if not mime:
            return None
        return buf, mime
    except Exception:
        return None


async def read_from_open_page(
    context: Any,
    page: Any,
    original_url: str,
    status: int,
    output_dir: Path | None,
    t0: float,
    write_to_disk: bool = True,
    full_page: bool = False,
) -> WebReadResult:
    final_url = page.url or original_url
    try:
        raw_title = await page.title()
    except Exception:
        raw_title = ""
    try:
        raw_html_sample = await page.content()
    except Exception:
        raw_html_sample = ""

    blocked = detect_anti_bot_challenge(raw_html_sample, raw_title, status)
    if blocked:
        return WebReadResult(
            url=original_url,
            final_url=final_url,
            status=status,
            transport_used="browser",
            blocked=blocked,
            title=raw_title,
            author="",
            site="",
            published="",
            extractor_type="none",
            word_count=0,
            markdown="",
            saved_path=None,
            elapsed_ms=int((time.perf_counter() - t0) * 1000),
        )

    cleaned_html = await page.evaluate(EXTRACT_PRECLEANED_DOM_JS)
    parsed = await run_defuddle_in_sandbox(context, cleaned_html, final_url, full_page=full_page)
    markdown = format_markdown_with_frontmatter(
        title=parsed["title"] or raw_title,
        author=parsed["author"],
        site=parsed["site"],
        published=parsed["published"],
        source_url=final_url,
        extractor_type=parsed["extractorType"],
        word_count=int(parsed["wordCount"] or 0),
        body_markdown=parsed["bodyMarkdown"],
        include_frontmatter=True,
    )

    saved_path: str | None = None
    if write_to_disk and output_dir is not None:
        output_dir.mkdir(parents=True, exist_ok=True)
        md_path = output_dir / "index.md"
        md_path.write_text(markdown, encoding="utf-8")
        saved_path = str(md_path.resolve())

    return WebReadResult(
        url=original_url,
        final_url=final_url,
        status=status,
        transport_used="browser",
        blocked=None,
        title=parsed["title"] or raw_title,
        author=parsed["author"],
        site=parsed["site"],
        published=parsed["published"],
        extractor_type=parsed["extractorType"],
        word_count=int(parsed["wordCount"] or 0),
        markdown=markdown,
        saved_path=saved_path,
        elapsed_ms=int((time.perf_counter() - t0) * 1000),
    )


async def harvest_images_from_open_page(
    context: Any,
    page: Any,
    interceptor: WireImageInterceptor,
    original_url: str,
    status: int,
    output_dir: Path,
    min_size: int,
    min_svg_size: int,
    include_svg: bool,
    max_images: int,
    concurrency: int,
    t0: float,
) -> tuple[WebImagesResult, dict[str, str]]:
    final_url = page.url or original_url
    try:
        raw_title = await page.title()
    except Exception:
        raw_title = ""
    try:
        raw_html_sample = await page.content()
    except Exception:
        raw_html_sample = ""

    blocked = detect_anti_bot_challenge(raw_html_sample, raw_title, status)
    url_to_local: dict[str, str] = {}
    if blocked:
        return (
            WebImagesResult(
                url=original_url,
                final_url=final_url,
                status=status,
                blocked=blocked,
                output_dir=str(output_dir.resolve()),
                manifest_path=None,
                intercepted_network_count=interceptor.raw_count,
                images=[],
                elapsed_ms=int((time.perf_counter() - t0) * 1000),
            ),
            url_to_local,
        )

    await interceptor.flush()

    candidates: list[dict[str, Any]] = await page.evaluate(
        COLLECT_DOM_MEDIA_JS,
        {"minRaster": min_size, "minSvg": min_svg_size, "wantSvg": include_svg},
    )
    images_dir = (output_dir / "images").resolve()
    images_dir.mkdir(parents=True, exist_ok=True)

    candidate_slice = candidates[: max(max_images * 2, max_images + 15)]
    sem = asyncio.Semaphore(max(1, concurrency))
    inflight: dict[str, asyncio.Task[tuple[bytes, str] | None]] = {}

    async def fetch_deduped(target_url: str) -> tuple[bytes, str] | None:
        task = inflight.get(target_url)
        if task is None:
            async def _run() -> tuple[bytes, str] | None:
                async with sem:
                    return await try_fetch_master_in_context(context, target_url, final_url)

            task = asyncio.create_task(_run())
            inflight[target_url] = task
        return await task

    async def resolve_candidate(cand: dict[str, Any]) -> dict[str, Any] | None:
        if cand["sourceType"] == "inline-svg":
            return {
                "cand": cand,
                "buffer": cand["svgMarkup"].encode("utf-8"),
                "mimeType": "image/svg+xml",
                "chosenUrl": "inline:<svg>",
                "captureMethod": "dom-svg",
                "aliasUrls": [],
            }

        combined_srcset = ", ".join(s for s in (cand["pictureSrcset"], cand["srcset"]) if s)
        best_srcset = parse_best_srcset_candidate(combined_srcset, final_url)
        primary_dom = cand["currentSrc"] or cand["rawSrc"] or cand["lazySrc"] or best_srcset or ""
        if not primary_dom:
            return None

        base_candidate = best_srcset or cand["lazySrc"] or cand["currentSrc"] or cand["rawSrc"]
        unwrapped_base = unwrap_master_image_url(base_candidate, final_url)
        norm_base = normalize_url_key(base_candidate, final_url)
        norm_unwrapped_base = normalize_url_key(unwrapped_base, final_url)
        # Prefer an unwrapped CDN master (e.g. Wikimedia upload.wikimedia.org) over an arbitrary parent <a> link
        if norm_unwrapped_base and norm_unwrapped_base != norm_base:
            master_url = unwrapped_base
        else:
            highest = cand["parentLinkMediaUrl"] or base_candidate
            master_url = unwrap_master_image_url(highest, final_url)
        norm_primary = normalize_url_key(primary_dom, final_url)
        norm_raw = normalize_url_key(cand["rawSrc"], final_url)
        norm_master = normalize_url_key(master_url, final_url)

        chosen_buf: bytes | None = None
        chosen_mime = ""
        chosen_url = master_url or primary_dom
        capture_method = "network-intercept"

        if primary_dom.startswith("data:image/"):
            decoded = decode_data_image_uri(primary_dom)
            if decoded:
                chosen_buf, chosen_mime = decoded
                chosen_url = "data:image"
                capture_method = "inline-data"
        elif primary_dom.startswith("blob:"):
            blob_res = await fetch_blob_in_page(page, primary_dom)
            if blob_res:
                chosen_buf, chosen_mime = blob_res
                chosen_url = primary_dom
                capture_method = "blob-eval"
        else:
            wire_master = interceptor.by_url.get(norm_master) if norm_master else None
            wire_primary = (
                (interceptor.by_url.get(norm_primary) if norm_primary else None)
                or (interceptor.by_url.get(norm_raw) if norm_raw else None)
            )
            if wire_master is not None:
                chosen_buf = wire_master.data
                chosen_mime = wire_master.mime_type
                chosen_url = norm_master
                capture_method = "master-upgrade" if norm_master != norm_primary else "network-intercept"
            elif norm_master and norm_master != norm_primary:
                upgraded = await fetch_deduped(norm_master)
                if upgraded is not None and (
                    wire_primary is None
                    or upgraded[1] == "image/svg+xml"
                    or len(upgraded[0]) >= len(wire_primary.data)
                ):
                    chosen_buf, chosen_mime = upgraded
                    chosen_url = norm_master
                    capture_method = "master-upgrade"
                elif wire_primary is not None:
                    chosen_buf = wire_primary.data
                    chosen_mime = wire_primary.mime_type
                    chosen_url = wire_primary.final_url
                    capture_method = "network-intercept"
            elif wire_primary is not None:
                chosen_buf = wire_primary.data
                chosen_mime = wire_primary.mime_type
                chosen_url = wire_primary.final_url
                capture_method = "network-intercept"
            elif norm_primary:
                fetched = await fetch_deduped(norm_primary)
                if fetched is not None:
                    chosen_buf, chosen_mime = fetched
                    chosen_url = norm_primary
                    capture_method = "network-intercept"

        if not chosen_buf:
            return None
        if cand["sourceType"] == "background" and chosen_mime == "image/gif" and len(chosen_buf) < 2048:
            return None

        aliases = [
            u
            for u in (norm_primary, norm_raw, norm_master, chosen_url, cand["rawSrc"], cand["currentSrc"])
            if u
        ]
        return {
            "cand": cand,
            "buffer": chosen_buf,
            "mimeType": chosen_mime,
            "chosenUrl": chosen_url,
            "captureMethod": capture_method,
            "aliasUrls": aliases,
        }

    resolved_list = await asyncio.gather(*(resolve_candidate(c) for c in candidate_slice))

    saved_items: list[HarvestedImageItem] = []
    sha_to_item: dict[str, HarvestedImageItem] = {}

    for resolved in resolved_list:
        if resolved is None:
            continue
        if len(saved_items) >= max_images:
            break

        cand = resolved["cand"]
        buf: bytes = resolved["buffer"]
        mime: str = resolved["mimeType"]
        chosen_url: str = resolved["chosenUrl"]
        capture_method: str = resolved["captureMethod"]
        aliases: list[str] = resolved["aliasUrls"]

        digest = hashlib.sha256(buf).hexdigest()
        existing = sha_to_item.get(digest)
        if existing is not None:
            for u in aliases:
                url_to_local[u] = existing.local_path
            continue

        idx = len(saved_items) + 1
        is_svg = cand["sourceType"] == "inline-svg"
        ext = ".svg" if is_svg else infer_image_extension(mime, chosen_url, ".png")
        url_base = ""
        if not is_svg and not chosen_url.startswith(("data:", "blob:")):
            try:
                url_base = Path(urlparse(chosen_url).path).name
            except Exception:
                url_base = ""
        stem = sanitize_file_stem(
            cand["alt"] if is_svg else (cand["alt"] or url_base),
            f"diagram-{idx}" if is_svg else f"image-{idx}",
        )
        file_name = f"{idx:02d}-{stem}{ext}"
        local_path = str((images_dir / file_name).resolve())
        Path(local_path).write_bytes(buf)

        item = HarvestedImageItem(
            index=idx,
            file_name=file_name,
            local_path=local_path,
            source_type=cand["sourceType"],
            capture_method=capture_method,
            original_dom_url="inline:<svg>" if is_svg else (aliases[0] if aliases else primary_or_raw(cand)),
            resolved_url=chosen_url,
            mime_type=mime,
            bytes=len(buf),
            rendered_width=int(cand["renderedWidth"]),
            rendered_height=int(cand["renderedHeight"]),
            natural_width=int(cand["naturalWidth"]),
            natural_height=int(cand["naturalHeight"]),
            alt=cand["alt"],
        )
        sha_to_item[digest] = item
        saved_items.append(item)
        for u in aliases:
            url_to_local[u] = local_path

    output_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = (output_dir / "images-manifest.json").resolve()
    result = WebImagesResult(
        url=original_url,
        final_url=final_url,
        status=status,
        blocked=None,
        output_dir=str(output_dir.resolve()),
        manifest_path=str(manifest_path),
        intercepted_network_count=interceptor.raw_count,
        images=saved_items,
        elapsed_ms=int((time.perf_counter() - t0) * 1000),
    )
    manifest_path.write_text(json.dumps(asdict(result), indent=2, ensure_ascii=False), encoding="utf-8")
    return result, url_to_local


def primary_or_raw(cand: dict[str, Any]) -> str:
    return str(cand.get("currentSrc") or cand.get("rawSrc") or "")


# ---------------------------------------------------------------------------
# High-Level Commands: read / images / bundle
# ---------------------------------------------------------------------------


async def read_web_page(
    url: str,
    output_dir: Path | None,
    expand_accordions: bool = True,
    full_page: bool = False,
    max_scroll_steps: int = 10,
    timeout_ms: int = 25000,
) -> WebReadResult:
    t0 = time.perf_counter()
    passthrough = await try_raw_text_passthrough(url, timeout_ms, output_dir, t0)
    if passthrough is not None:
        return passthrough

    from playwright.async_api import async_playwright

    async with async_playwright() as p:
        browser = await launch_local_browser(p)
        try:
            context = await create_standard_context(browser)
            page = await context.new_page()
            try:
                nav_resp = await page.goto(url, wait_until="domcontentloaded", timeout=timeout_ms)
                status = nav_resp.status if nav_resp else 0
                await page.wait_for_timeout(800)
                await page.evaluate(
                    STABILIZE_PAGE_JS,
                    {"steps": max_scroll_steps, "delay": 120, "expand": expand_accordions},
                )
                try:
                    await page.wait_for_load_state("networkidle", timeout=2500)
                except Exception:
                    pass
                return await read_from_open_page(
                    context, page, url, status, output_dir, t0, write_to_disk=True, full_page=full_page
                )
            finally:
                await context.close()
        finally:
            await browser.close()


async def harvest_web_images(
    url: str,
    output_dir: Path,
    min_size: int = 100,
    min_svg_size: int = 64,
    include_svg: bool = True,
    max_images: int = 50,
    concurrency: int = 5,
    max_scroll_steps: int = 12,
    timeout_ms: int = 25000,
) -> WebImagesResult:
    t0 = time.perf_counter()
    from playwright.async_api import async_playwright

    async with async_playwright() as p:
        browser = await launch_local_browser(p)
        try:
            context = await create_standard_context(browser)
            page = await context.new_page()
            interceptor = WireImageInterceptor(page)
            try:
                nav_resp = await page.goto(url, wait_until="domcontentloaded", timeout=timeout_ms)
                status = nav_resp.status if nav_resp else 0
                await page.wait_for_timeout(800)
                await page.evaluate(
                    STABILIZE_PAGE_JS,
                    {"steps": max_scroll_steps, "delay": 120, "expand": True},
                )
                try:
                    await page.wait_for_load_state("networkidle", timeout=2500)
                except Exception:
                    pass
                result, _ = await harvest_images_from_open_page(
                    context=context,
                    page=page,
                    interceptor=interceptor,
                    original_url=url,
                    status=status,
                    output_dir=output_dir,
                    min_size=min_size,
                    min_svg_size=min_svg_size,
                    include_svg=include_svg,
                    max_images=max_images,
                    concurrency=concurrency,
                    t0=t0,
                )
                return result
            finally:
                await context.close()
        finally:
            await browser.close()


async def bundle_web_page(
    url: str,
    output_dir: Path,
    expand_accordions: bool = True,
    full_page: bool = False,
    min_size: int = 100,
    min_svg_size: int = 64,
    include_svg: bool = True,
    max_images: int = 50,
    concurrency: int = 5,
    max_scroll_steps: int = 12,
    timeout_ms: int = 25000,
) -> WebBundleResult:
    t0 = time.perf_counter()
    from playwright.async_api import async_playwright

    async with async_playwright() as p:
        browser = await launch_local_browser(p)
        try:
            context = await create_standard_context(browser)
            page = await context.new_page()
            interceptor = WireImageInterceptor(page)
            try:
                nav_resp = await page.goto(url, wait_until="domcontentloaded", timeout=timeout_ms)
                status = nav_resp.status if nav_resp else 0
                await page.wait_for_timeout(800)
                await page.evaluate(
                    STABILIZE_PAGE_JS,
                    {"steps": max_scroll_steps, "delay": 120, "expand": expand_accordions},
                )
                try:
                    await page.wait_for_load_state("networkidle", timeout=2500)
                except Exception:
                    pass

                read_res = await read_from_open_page(
                    context, page, url, status, output_dir=None, t0=t0, write_to_disk=False, full_page=full_page
                )
                images_res, url_to_local = await harvest_images_from_open_page(
                    context=context,
                    page=page,
                    interceptor=interceptor,
                    original_url=url,
                    status=status,
                    output_dir=output_dir,
                    min_size=min_size,
                    min_svg_size=min_svg_size,
                    include_svg=include_svg,
                    max_images=max_images,
                    concurrency=concurrency,
                    t0=t0,
                )

                base_url = read_res.final_url

                def resolve_local(raw_target: str) -> str | None:
                    if raw_target in url_to_local:
                        return url_to_local[raw_target]
                    norm = normalize_url_key(raw_target, base_url)
                    if norm and norm in url_to_local:
                        return url_to_local[norm]
                    unwrapped = unwrap_master_image_url(raw_target, base_url)
                    if unwrapped:
                        norm_u = normalize_url_key(unwrapped, base_url)
                        if norm_u in url_to_local:
                            return url_to_local[norm_u]
                    return None

                rewritten_md, rewritten_count = rewrite_markdown_image_urls(
                    read_res.markdown, resolve_local
                )

                final_md = rewritten_md
                unreferenced = [img for img in images_res.images if img.local_path not in final_md]
                if unreferenced:
                    lines = ["", "---", "", "## Harvested Original Assets (Local Files)", ""]
                    for img in unreferenced:
                        kb = max(1, round(img.bytes / 1024))
                        dim = f"{img.natural_width or img.rendered_width}x{img.natural_height or img.rendered_height}px"
                        alt_str = f" ({img.alt})" if img.alt else ""
                        file_uri = Path(img.local_path).as_uri()
                        lines.append(f"- [{img.file_name}]({file_uri}) — `{img.mime_type}`, {kb} KB, {dim}{alt_str}")
                    lines.append("")
                    final_md += "\n".join(lines)

                output_dir.mkdir(parents=True, exist_ok=True)
                md_path = (output_dir / "index.md").resolve()
                md_path.write_text(final_md, encoding="utf-8")
                read_res.markdown = final_md
                read_res.saved_path = str(md_path)

                return WebBundleResult(
                    read=read_res,
                    images=images_res,
                    rewritten_image_count=rewritten_count,
                )
            finally:
                await context.close()
        finally:
            await browser.close()


# ---------------------------------------------------------------------------
# CLI Entrypoint
# ---------------------------------------------------------------------------


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="web_ref.py",
        description="Zero-daemon Playwright + Defuddle web reader and 3-tier lossless raw image harvester.",
    )
    parser.add_argument(
        "command_or_url",
        nargs="?",
        help="Subcommand (read | images | bundle) or target URL directly (defaults to read).",
    )
    parser.add_argument("url", nargs="?", help="Target HTTP/HTTPS URL.")
    parser.add_argument("-o", "--out", dest="out_dir", default="", help="Custom output directory.")
    parser.add_argument("--stdout", action="store_true", help="Print full extracted Markdown to stdout.")
    parser.add_argument(
        "--full",
        action="store_true",
        help="Full-page preservation mode (keeps pricing cards, ratings, course curricula, and landing sections).",
    )
    parser.add_argument("--no-accordions", action="store_true", help="Do not auto-expand collapsed accordions.")
    parser.add_argument("--max-scroll", type=int, default=None, help="Maximum virtual scroll steps (default: 10 read / 12 images).")
    parser.add_argument("--timeout", type=int, default=25000, help="Navigation timeout in ms (default: 25000).")
    parser.add_argument("--concurrency", type=int, default=5, help="Concurrent master image fetch limit (default: 5).")
    parser.add_argument("--min-size", type=int, default=100, help="Minimum raster pixel width/height (default: 100).")
    parser.add_argument("--min-svg", type=int, default=64, help="Minimum inline SVG pixel width/height (default: 64).")
    parser.add_argument("--max", dest="max_images", type=int, default=50, help="Max saved images (default: 50).")
    parser.add_argument("--no-svg", action="store_true", help="Skip inline <svg> extraction.")
    parser.add_argument("--json", dest="emit_json", action="store_true", help="Emit structured JSON output.")
    return parser


async def async_main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    if not args.command_or_url:
        parser.print_help()
        return 0

    if args.command_or_url in ("read", "images", "bundle"):
        command = args.command_or_url
        target_url = args.url or ""
    else:
        command = "read"
        target_url = args.command_or_url

    if not target_url:
        print("Error: Target <url> is required.", file=sys.stderr)
        parser.print_help(sys.stderr)
        return 1

    out_dir = Path(args.out_dir).resolve() if args.out_dir else default_output_dir(target_url)

    if command == "read":
        res = await read_web_page(
            url=target_url,
            output_dir=out_dir,
            expand_accordions=not args.no_accordions,
            full_page=args.full,
            max_scroll_steps=args.max_scroll if args.max_scroll is not None else 10,
            timeout_ms=args.timeout,
        )
        if args.emit_json:
            print(json.dumps(asdict(res), indent=2, ensure_ascii=False))
            return 2 if res.blocked else 0
        if res.blocked:
            print(f"Blocked: {res.blocked}", file=sys.stderr)
            return 2
        if args.stdout:
            print(res.markdown)
            return 0
        print(f"Title     : {res.title}")
        print(
            f"Extractor : {res.extractor_type} | Transport: {res.transport_used} | Words: {res.word_count} | Elapsed: {res.elapsed_ms}ms"
        )
        print(f"Saved MD  : {res.saved_path}")
        print("--- Preview (first 30 lines) ---")
        print("\n".join(res.markdown.splitlines()[:30]))
        return 0

    if command == "images":
        res = await harvest_web_images(
            url=target_url,
            output_dir=out_dir,
            min_size=args.min_size,
            min_svg_size=args.min_svg,
            include_svg=not args.no_svg,
            max_images=args.max_images,
            concurrency=args.concurrency,
            max_scroll_steps=args.max_scroll if args.max_scroll is not None else 12,
            timeout_ms=args.timeout,
        )
        if args.emit_json:
            print(json.dumps(asdict(res), indent=2, ensure_ascii=False))
            return 2 if res.blocked else 0
        if res.blocked:
            print(f"Blocked: {res.blocked}", file=sys.stderr)
            return 2
        print(
            f"Harvested {len(res.images)} raw original assets ({res.intercepted_network_count} network image packets observed) in {res.elapsed_ms}ms"
        )
        print(f"Manifest  : {res.manifest_path}")
        for img in res.images:
            kb = max(1, round(img.bytes / 1024))
            dim = f"{img.natural_width or img.rendered_width}x{img.natural_height or img.rendered_height}px"
            alt_suffix = f' — "{img.alt}"' if img.alt else ""
            print(
                f"  [{img.index:02d}] {img.local_path} ({img.mime_type}, {kb} KB, {dim}, {img.capture_method}){alt_suffix}"
            )
        return 0

    if command == "bundle":
        res = await bundle_web_page(
            url=target_url,
            output_dir=out_dir,
            expand_accordions=not args.no_accordions,
            full_page=args.full,
            min_size=args.min_size,
            min_svg_size=args.min_svg,
            include_svg=not args.no_svg,
            max_images=args.max_images,
            concurrency=args.concurrency,
            max_scroll_steps=args.max_scroll if args.max_scroll is not None else 12,
            timeout_ms=args.timeout,
        )
        if args.emit_json:
            print(json.dumps(asdict(res), indent=2, ensure_ascii=False))
            return 2 if res.read.blocked else 0
        if res.read.blocked:
            print(f"Blocked: {res.read.blocked}", file=sys.stderr)
            return 2
        if args.stdout:
            print(res.read.markdown)
            return 0
        print(f"Title     : {res.read.title}")
        print(f"Saved MD  : {res.read.saved_path}")
        print(
            f"Images    : {len(res.images.images)} saved ({res.rewritten_image_count} inline Markdown links rewritten to local paths)"
        )
        print(f"Manifest  : {res.images.manifest_path}")
        for img in res.images.images[:15]:
            kb = max(1, round(img.bytes / 1024))
            print(f"  [{img.index:02d}] {img.local_path} ({img.mime_type}, {kb} KB)")
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(async_main()))
