#!/usr/bin/env python3
"""
svg_verify.py — Precision SVG Renderer, Zoom Inspector, Contact Sheet Builder, and Geometry Linter.

Zero third-party dependencies (Python 3 stdlib + headless Chromium/Chrome/Edge/Brave).
Supports macOS, Linux, and Windows.

Subcommands:
  lint    Static XML + live Chromium getBBox() geometry, clipping, text-overlap, and palette audit
  render  Render an SVG to PNG (inlined in HTML to prevent bare-SVG cropping)
  sheet   Build a light/dark/monochrome multi-size contact sheet for 1 or more SVGs
  zoom    True vector magnification of a viewBox sub-region (--zoom x,y,w,h) with optional coordinate grid
  export  Export clean transparent PNGs at multiple target pixel sizes
"""

from __future__ import annotations

import argparse
import glob
import html
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")


# ---------------------------------------------------------------------------
# Browser discovery
# ---------------------------------------------------------------------------

def find_browser(explicit: str | None = None) -> str:
    """Locate a Chromium-based browser binary across macOS, Linux, and Windows."""
    if explicit:
        p = Path(explicit).expanduser()
        if p.is_file():
            return str(p)
        found = shutil.which(explicit)
        if found:
            return found
        raise FileNotFoundError(f"Browser not found at: {explicit}")

    env_browser = os.environ.get("SVG_VERIFY_BROWSER") or os.environ.get("CHROME_BIN")
    if env_browser and Path(env_browser).is_file():
        return env_browser

    system = platform.system()
    candidates: list[str] = []

    if system == "Darwin":
        candidates.extend([
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            "/Applications/Chromium.app/Contents/MacOS/Chromium",
            "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
            "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
            "/Applications/Google Chrome Canary.app/Contents/MacOS/Google Chrome Canary",
        ])
        pw_globs = [
            "~/Library/Caches/ms-playwright/chromium-*/chrome-mac*/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing",
            "~/Library/Caches/ms-playwright/chromium-*/chrome-mac*/Chromium.app/Contents/MacOS/Chromium",
        ]
        for pattern in pw_globs:
            candidates.extend(sorted(glob.glob(os.path.expanduser(pattern)), reverse=True))
    elif system == "Windows":
        local_app = os.environ.get("LOCALAPPDATA", "")
        prog_files = os.environ.get("PROGRAMFILES", r"C:\Program Files")
        prog_x86 = os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)")
        candidates.extend([
            os.path.join(prog_files, r"Google\Chrome\Application\chrome.exe"),
            os.path.join(prog_x86, r"Google\Chrome\Application\chrome.exe"),
            os.path.join(local_app, r"Google\Chrome\Application\chrome.exe"),
            os.path.join(prog_x86, r"Microsoft\Edge\Application\msedge.exe"),
            os.path.join(prog_files, r"Microsoft\Edge\Application\msedge.exe"),
            os.path.join(prog_files, r"BraveSoftware\Brave-Browser\Application\brave.exe"),
        ])
        if local_app:
            pw_pattern = os.path.join(local_app, r"ms-playwright\chromium-*\chrome-win*\chrome.exe")
            candidates.extend(sorted(glob.glob(pw_pattern), reverse=True))
    else:
        for name in ("chromium", "chromium-browser", "google-chrome", "google-chrome-stable", "brave-browser", "microsoft-edge"):
            found = shutil.which(name)
            if found:
                candidates.append(found)
        for pattern in (
            "/opt/pw-browsers/chromium-*/chrome-linux/chrome",
            os.path.expanduser("~/.cache/ms-playwright/chromium-*/chrome-linux/chrome"),
        ):
            candidates.extend(sorted(glob.glob(pattern), reverse=True))

    for c in candidates:
        if c and Path(c).is_file():
            return c

    raise FileNotFoundError(
        "No Chromium-based browser found (Chrome, Chromium, Edge, Brave, or Playwright Chromium). "
        "Pass --browser /path/to/chrome or set SVG_VERIFY_BROWSER."
    )


# ---------------------------------------------------------------------------
# SVG parsing and normalization helpers
# ---------------------------------------------------------------------------

def parse_number_attr(val: str | None) -> float | None:
    if not val:
        return None
    m = re.match(r"^\s*([+-]?(?:\d+\.?\d*|\.\d+))", val)
    return float(m.group(1)) if m else None


def parse_svg_meta(svg_path: Path) -> dict[str, Any]:
    """Read SVG source and extract viewBox, width, height, and XML tree."""
    raw = svg_path.read_text(encoding="utf-8")
    root = ET.fromstring(raw)

    tag_local = root.tag.split("}")[-1] if "}" in root.tag else root.tag
    if tag_local != "svg":
        raise ValueError(f"Root element is <{tag_local}>, expected <svg>")

    vb_raw = root.attrib.get("viewBox")
    vb: tuple[float, float, float, float] | None = None
    if vb_raw:
        nums = [float(x) for x in re.findall(r"[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?", vb_raw)]
        if len(nums) == 4:
            vb = (nums[0], nums[1], nums[2], nums[3])

    w_attr = parse_number_attr(root.attrib.get("width"))
    h_attr = parse_number_attr(root.attrib.get("height"))

    if vb:
        w, h = vb[2], vb[3]
    elif w_attr and h_attr:
        w, h = w_attr, h_attr
        vb = (0.0, 0.0, w, h)
    else:
        w, h = 512.0, 512.0
        vb = (0.0, 0.0, w, h)

    return {
        "raw": raw,
        "root": root,
        "viewBox": vb,
        "has_viewBox": vb_raw is not None,
        "width_attr": w_attr,
        "height_attr": h_attr,
        "width": w,
        "height": h,
    }


def strip_xml_prolog(raw_svg: str) -> str:
    """Remove <?xml ...?> and <!DOCTYPE ...> so SVG can be cleanly inlined in HTML."""
    s = re.sub(r"<\?xml[^>]*\?>", "", raw_svg, flags=re.IGNORECASE)
    s = re.sub(r"<!DOCTYPE[^>]*>", "", s, flags=re.IGNORECASE)
    return s.strip()


def scope_svg_ids(svg_markup: str, prefix: str) -> str:
    """Prefix id="..." and url(#...) / href="#..." to avoid ID collisions when inlining multiple SVGs."""
    ids = set(re.findall(r'\bid="([^"]+)"', svg_markup))
    if not ids:
        return svg_markup
    out = svg_markup
    for old_id in sorted(ids, key=len, reverse=True):
        new_id = f"{prefix}_{old_id}"
        out = out.replace(f'id="{old_id}"', f'id="{new_id}"')
        out = out.replace(f"url(#{old_id})", f"url(#{new_id})")
        out = out.replace(f'href="#{old_id}"', f'href="#{new_id}"')
        out = out.replace(f'xlink:href="#{old_id}"', f'xlink:href="#{new_id}"')
    return out


def inline_svg_sized(
    raw_svg: str,
    width_px: float,
    height_px: float,
    prefix: str | None = None,
    viewbox_override: tuple[float, float, float, float] | None = None,
    extra_style: str = "",
) -> str:
    """Return an inline <svg> with explicit CSS pixel dimensions and optional viewBox slicing."""
    markup = strip_xml_prolog(raw_svg)
    if prefix:
        markup = scope_svg_ids(markup, prefix)

    # Modify only the opening <svg ...> tag
    m = re.search(r"<svg\b[^>]*>", markup, flags=re.IGNORECASE | re.DOTALL)
    if not m:
        raise ValueError("Could not locate opening <svg> tag")

    open_tag = m.group(0)
    # Strip existing width/height attributes on root <svg> so CSS controls exact scaling
    cleaned = re.sub(r'\s+(?:width|height)\s*=\s*"[^"]*"', "", open_tag)
    cleaned = re.sub(r"\s+(?:width|height)\s*=\s*'[^']*'", "", cleaned)

    if viewbox_override is not None:
        vx, vy, vw, vh = viewbox_override
        vb_str = f'viewBox="{vx:g} {vy:g} {vw:g} {vh:g}"'
        if re.search(r"\bviewBox\s*=", cleaned, flags=re.IGNORECASE):
            cleaned = re.sub(r'\bviewBox\s*=\s*"[^"]*"', vb_str, cleaned, flags=re.IGNORECASE)
            cleaned = re.sub(r"\bviewBox\s*=\s*'[^']*'", vb_str, cleaned, flags=re.IGNORECASE)
        else:
            cleaned = cleaned[:-1] + f" {vb_str}>"

    style_val = f"display:block;width:{width_px:g}px;height:{height_px:g}px;{extra_style}"
    if re.search(r'\bstyle\s*=\s*"', cleaned, flags=re.IGNORECASE):
        cleaned = re.sub(
            r'\bstyle\s*=\s*"([^"]*)"',
            lambda mm: f'style="{mm.group(1)};{style_val}"',
            cleaned,
            count=1,
            flags=re.IGNORECASE,
        )
    else:
        cleaned = cleaned[:-1] + f' style="{style_val}">'

    return markup[: m.start()] + cleaned + markup[m.end() :]


# ---------------------------------------------------------------------------
# Headless Chromium execution
# ---------------------------------------------------------------------------

def chrome_screenshot(
    browser: str,
    html_content: str,
    out_png: Path,
    viewport_w: int,
    viewport_h: int,
    dpr: float = 1.0,
    transparent: bool = False,
) -> None:
    """Render an HTML document via headless Chromium to a PNG file."""
    out_png.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="svg_verify_", ignore_cleanup_errors=True) as tmp:
        html_path = Path(tmp) / "page.html"
        profile_dir = Path(tmp) / "profile"
        profile_dir.mkdir(exist_ok=True)
        html_path.write_text(html_content, encoding="utf-8")

        cmd = [
            browser,
            "--headless=new",
            f"--user-data-dir={str(profile_dir.resolve())}",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-gpu",
            "--no-sandbox",
            "--hide-scrollbars",
            "--disable-extensions",
            "--virtual-time-budget=3000",
            f"--force-device-scale-factor={dpr:g}",
            f"--window-size={max(1, int(viewport_w))},{max(1, int(viewport_h))}",
            f"--screenshot={str(out_png.resolve())}",
        ]
        if transparent:
            cmd.append("--default-background-color=00000000")
        cmd.append(html_path.resolve().as_uri())

        res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30)
        if res.returncode != 0 or not out_png.is_file() or out_png.stat().st_size == 0:
            raise RuntimeError(
                f"Chromium screenshot failed (exit {res.returncode}):\n"
                f"{res.stderr.strip() or res.stdout.strip()}"
            )


def chrome_dump_json(browser: str, html_content: str, pre_id: str = "report") -> dict[str, Any]:
    """Run an HTML page with inline JS in headless Chromium and parse JSON from <pre id='report'>."""
    with tempfile.TemporaryDirectory(prefix="svg_verify_lint_", ignore_cleanup_errors=True) as tmp:
        html_path = Path(tmp) / "lint.html"
        profile_dir = Path(tmp) / "profile"
        profile_dir.mkdir(exist_ok=True)
        html_path.write_text(html_content, encoding="utf-8")

        cmd = [
            browser,
            "--headless=new",
            f"--user-data-dir={str(profile_dir.resolve())}",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-gpu",
            "--no-sandbox",
            "--disable-extensions",
            "--virtual-time-budget=3000",
            "--dump-dom",
            html_path.resolve().as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30)
        if res.returncode != 0:
            raise RuntimeError(f"Chromium dump-dom failed (exit {res.returncode}): {res.stderr.strip()}")

        m = re.search(
            rf'<pre\s+id="{re.escape(pre_id)}"[^>]*>(.*?)</pre>',
            res.stdout,
            flags=re.DOTALL | re.IGNORECASE,
        )
        if not m:
            raise RuntimeError("Chromium lint page did not emit expected report JSON.")
        return json.loads(html.unescape(m.group(1)))


# ---------------------------------------------------------------------------
# Subcommand: render
# ---------------------------------------------------------------------------

def cmd_render(args: argparse.Namespace) -> int:
    svg_path = Path(args.svg).expanduser().resolve()
    out_png = Path(args.out).expanduser().resolve()
    meta = parse_svg_meta(svg_path)
    browser = find_browser(args.browser)

    w = meta["width"]
    h = meta["height"]
    if args.width and args.height:
        tw, th = float(args.width), float(args.height)
    elif args.width:
        tw = float(args.width)
        th = max(1.0, round(tw * (h / w)))
    elif args.height:
        th = float(args.height)
        tw = max(1.0, round(th * (w / h)))
    else:
        tw, th = round(w * args.scale), round(h * args.scale)

    pad = int(args.pad)
    bg_mode = args.bg.lower()
    transparent = bg_mode == "transparent"
    if bg_mode == "checker":
        bg_css = (
            "background-color:#ffffff;"
            "background-image:linear-gradient(45deg,#e5e7eb 25%,transparent 25%),"
            "linear-gradient(-45deg,#e5e7eb 25%,transparent 25%),"
            "linear-gradient(45deg,transparent 75%,#e5e7eb 75%),"
            "linear-gradient(-45deg,transparent 75%,#e5e7eb 75%);"
            "background-size:16px 16px;"
            "background-position:0 0,0 8px,8px -8px,-8px 0;"
        )
    elif bg_mode == "transparent":
        bg_css = "background:transparent;"
    elif bg_mode == "dark":
        bg_css = "background:#111318;"
    elif bg_mode == "light":
        bg_css = "background:#ffffff;"
    else:
        bg_css = f"background:{args.bg};"

    svg_html = inline_svg_sized(meta["raw"], tw, th)
    vp_w = int(round(tw)) + pad * 2
    vp_h = int(round(th)) + pad * 2

    page = f"""<!doctype html>
<html><head><meta charset="utf-8"><style>
html,body{{margin:0;padding:0;width:{vp_w}px;height:{vp_h}px;overflow:hidden;{bg_css}}}
.wrap{{box-sizing:border-box;width:{vp_w}px;height:{vp_h}px;padding:{pad}px;display:flex;align-items:center;justify-content:center;}}
</style></head>
<body><div class="wrap">{svg_html}</div></body></html>"""

    chrome_screenshot(browser, page, out_png, vp_w, vp_h, dpr=args.dpr, transparent=transparent)
    print(f"Rendered {svg_path.name} -> {out_png} ({vp_w}x{vp_h} @ {args.dpr:g}x DPR, bg={args.bg})")
    return 0


# ---------------------------------------------------------------------------
# Subcommand: zoom (true vector magnification + optional coordinate grid)
# ---------------------------------------------------------------------------

def build_grid_overlay(vx: float, vy: float, vw: float, vh: float, step: float | None = None) -> str:
    """Create a crisp translucent SVG coordinate grid overlay in viewBox units."""
    if step is None or step <= 0:
        span = max(vw, vh)
        for candidate in (1, 2, 5, 10, 20, 25, 50, 100, 200):
            if span / candidate <= 12:
                step = float(candidate)
                break
        else:
            step = max(10.0, round(span / 10.0))

    lines: list[str] = []
    start_x = (int(vx // step)) * step
    x = start_x
    while x <= vx + vw + 1e-6:
        if x >= vx - 1e-6:
            lines.append(
                f'<line x1="{x:g}" y1="{vy:g}" x2="{x:g}" y2="{vy + vh:g}" '
                f'stroke="#2563eb" stroke-opacity="0.28" stroke-width="{vw / 420:.3f}"/>'
            )
            lines.append(
                f'<text x="{x + vw * 0.008:g}" y="{vy + vh * 0.036:g}" '
                f'font-family="monospace" font-weight="700" font-size="{max(vw, vh) * 0.026:.3f}" '
                f'fill="#1d4ed8" stroke="#ffffff" stroke-width="{max(vw, vh) * 0.008:.3f}" '
                f'paint-order="stroke">{x:g}</text>'
            )
        x += step

    start_y = (int(vy // step)) * step
    y = start_y
    while y <= vy + vh + 1e-6:
        if y >= vy - 1e-6:
            lines.append(
                f'<line x1="{vx:g}" y1="{y:g}" x2="{vx + vw:g}" y2="{y:g}" '
                f'stroke="#2563eb" stroke-opacity="0.28" stroke-width="{vh / 420:.3f}"/>'
            )
            lines.append(
                f'<text x="{vx + vw * 0.008:g}" y="{y - vh * 0.008:g}" '
                f'font-family="monospace" font-weight="700" font-size="{max(vw, vh) * 0.026:.3f}" '
                f'fill="#1d4ed8" stroke="#ffffff" stroke-width="{max(vw, vh) * 0.008:.3f}" '
                f'paint-order="stroke">{y:g}</text>'
            )
        y += step

    return (
        f'<svg viewBox="{vx:g} {vy:g} {vw:g} {vh:g}" '
        f'style="position:absolute;inset:0;width:100%;height:100%;pointer-events:none;">'
        + "".join(lines)
        + "</svg>"
    )


def cmd_zoom(args: argparse.Namespace) -> int:
    svg_path = Path(args.svg).expanduser().resolve()
    out_png = Path(args.out).expanduser().resolve()
    meta = parse_svg_meta(svg_path)
    browser = find_browser(args.browser)

    parts = [float(p.strip()) for p in args.region.split(",")]
    if len(parts) != 4:
        raise ValueError("--region must be 'x,y,w,h' in SVG viewBox coordinates")
    vx, vy, vw, vh = parts
    if vw <= 0 or vh <= 0:
        raise ValueError("Zoom region width and height must be positive")

    tw = max(120, int(round(vw * args.scale)))
    th = max(120, int(round(vh * args.scale)))
    # Cap huge outputs cleanly while preserving aspect ratio
    max_dim = 2000
    if max(tw, th) > max_dim:
        factor = max_dim / max(tw, th)
        tw = max(1, int(round(tw * factor)))
        th = max(1, int(round(th * factor)))

    svg_html = inline_svg_sized(meta["raw"], tw, th, viewbox_override=(vx, vy, vw, vh))
    grid_html = build_grid_overlay(vx, vy, vw, vh, args.grid_step) if args.grid else ""
    header_h = 34
    vp_w = tw + 24
    vp_h = th + header_h + 24

    bg_css = "#111318" if args.bg == "dark" else "#ffffff"
    fg_css = "#e5e7eb" if args.bg == "dark" else "#111827"
    checker_css = (
        "background-color:#ffffff;"
        "background-image:linear-gradient(45deg,#eceff3 25%,transparent 25%),"
        "linear-gradient(-45deg,#eceff3 25%,transparent 25%),"
        "linear-gradient(45deg,transparent 75%,#eceff3 75%),"
        "linear-gradient(-45deg,transparent 75%,#eceff3 75%);"
        "background-size:16px 16px;background-position:0 0,0 8px,8px -8px,-8px 0;"
        if args.bg == "checker"
        else f"background:{bg_css};"
    )

    label = f"{svg_path.name}  |  zoom({vx:g}, {vy:g}, {vw:g}, {vh:g}) @ {args.scale:g}x"
    page = f"""<!doctype html>
<html><head><meta charset="utf-8"><style>
html,body{{margin:0;padding:0;width:{vp_w}px;height:{vp_h}px;overflow:hidden;background:{bg_css};color:{fg_css};font:600 12px/1.4 -apple-system,BlinkMacSystemFont,Segoe UI,sans-serif;}}
.bar{{height:{header_h}px;padding:0 12px;display:flex;align-items:center;border-bottom:1px solid rgba(128,128,128,0.22);}}
.stage{{position:relative;margin:12px;width:{tw}px;height:{th}px;border:1px solid rgba(128,128,128,0.3);{checker_css}}}
</style></head>
<body>
  <div class="bar">{html.escape(label)}</div>
  <div class="stage">{svg_html}{grid_html}</div>
</body></html>"""

    chrome_screenshot(browser, page, out_png, vp_w, vp_h, dpr=1.0)
    print(f"Zoom rendered {svg_path.name} ({vx:g},{vy:g},{vw:g},{vh:g}) -> {out_png} ({vp_w}x{vp_h})")
    return 0


# ---------------------------------------------------------------------------
# Subcommand: sheet (light + dark + optional monochrome multi-size contact sheet)
# ---------------------------------------------------------------------------

def cmd_sheet(args: argparse.Namespace) -> int:
    svg_paths = [Path(p).expanduser().resolve() for p in args.svgs]
    out_png = Path(args.out).expanduser().resolve()
    browser = find_browser(args.browser)

    sizes = [int(s.strip()) for s in args.sizes.split(",") if s.strip()]
    if not sizes:
        sizes = [16, 24, 32, 48, 128, 256]

    metas = [(p, parse_svg_meta(p)) for p in svg_paths]

    blocks_html: list[str] = []
    idx = 0
    max_row_w = 0
    total_h = 40

    for svg_path, meta in metas:
        aspect = meta["height"] / meta["width"] if meta["width"] > 0 else 1.0
        row_items_light: list[str] = []
        row_items_dark: list[str] = []
        row_items_mono: list[str] = []
        row_w = 48
        max_item_h = 0

        for s in sizes:
            idx += 1
            if aspect >= 1.0:
                iw = max(1, round(s / aspect))
                ih = s
            else:
                iw = s
                ih = max(1, round(s * aspect))
            max_item_h = max(max_item_h, ih)
            row_w += max(iw, 36) + 28

            svg_l = inline_svg_sized(meta["raw"], iw, ih, prefix=f"l{idx}")
            svg_d = inline_svg_sized(meta["raw"], iw, ih, prefix=f"d{idx}")
            row_items_light.append(
                f'<figure><div class="box" style="width:{iw}px;height:{ih}px">{svg_l}</div>'
                f'<figcaption>{s}px</figcaption></figure>'
            )
            row_items_dark.append(
                f'<figure><div class="box" style="width:{iw}px;height:{ih}px">{svg_d}</div>'
                f'<figcaption>{s}px</figcaption></figure>'
            )
            if args.mono:
                svg_m = inline_svg_sized(
                    meta["raw"], iw, ih, prefix=f"m{idx}", extra_style="filter:grayscale(1) contrast(1.1);"
                )
                row_items_mono.append(
                    f'<figure><div class="box" style="width:{iw}px;height:{ih}px">{svg_m}</div>'
                    f'<figcaption>{s}px</figcaption></figure>'
                )

        max_row_w = max(max_row_w, row_w)
        vb = meta["viewBox"]
        subtitle = f"{svg_path.name}  (viewBox {vb[0]:g} {vb[1]:g} {vb[2]:g} {vb[3]:g})"

        mono_block = ""
        if args.mono:
            mono_block = (
                '<div class="strip mono"><span class="tag">MONO</span>'
                + "".join(row_items_mono)
                + "</div>"
            )

        blocks_html.append(
            f"""<section class="card">
              <h2>{html.escape(subtitle)}</h2>
              <div class="strip light"><span class="tag">LIGHT</span>{"".join(row_items_light)}</div>
              <div class="strip dark"><span class="tag">DARK</span>{"".join(row_items_dark)}</div>
              {mono_block}
            </section>"""
        )

        strips = 3 if args.mono else 2
        total_h += 54 + strips * (max_item_h + 64) + 28

    vp_w = max(720, min(2400, max_row_w + 140))
    vp_h = max(320, min(4000, total_h))

    page = f"""<!doctype html>
<html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box;}}
html,body{{margin:0;padding:18px;width:{vp_w}px;overflow:hidden;background:#f3f4f6;color:#111827;font:12px/1.4 -apple-system,BlinkMacSystemFont,Segoe UI,sans-serif;}}
.card{{background:#ffffff;border:1px solid #d1d5db;border-radius:10px;padding:14px;margin-bottom:18px;}}
h2{{margin:0 0 10px 0;font-size:13px;font-weight:700;color:#111827;}}
.strip{{display:flex;align-items:flex-end;gap:24px;padding:16px 18px;border-radius:8px;margin-bottom:10px;border:1px solid rgba(128,128,128,0.2);}}
.strip:last-child{{margin-bottom:0;}}
.strip.light{{background:#ffffff;color:#4b5563;}}
.strip.dark{{background:#111318;color:#9ca3af;}}
.strip.mono{{background:#f9fafb;color:#4b5563;}}
.tag{{font-size:10px;font-weight:700;letter-spacing:0.08em;width:46px;align-self:center;opacity:0.75;flex-shrink:0;}}
figure{{margin:0;display:flex;flex-direction:column;align-items:center;}}
.box{{display:flex;align-items:center;justify-content:center;outline:1px dashed rgba(128,128,128,0.25);}}
figcaption{{margin-top:6px;font-size:11px;font-family:ui-monospace,SFMono-Regular,Menlo,monospace;}}
</style></head>
<body>{"".join(blocks_html)}</body></html>"""

    chrome_screenshot(browser, page, out_png, vp_w, vp_h, dpr=args.dpr)
    print(f"Contact sheet ({len(svg_paths)} SVG, sizes={sizes}) -> {out_png} ({vp_w}x{vp_h} @ {args.dpr:g}x DPR)")
    return 0


# ---------------------------------------------------------------------------
# Subcommand: export (multi-size clean transparent PNG export)
# ---------------------------------------------------------------------------

def cmd_export(args: argparse.Namespace) -> int:
    svg_path = Path(args.svg).expanduser().resolve()
    out_dir = Path(args.out_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    meta = parse_svg_meta(svg_path)
    browser = find_browser(args.browser)

    sizes = [int(s.strip()) for s in args.sizes.split(",") if s.strip()]
    aspect = meta["height"] / meta["width"] if meta["width"] > 0 else 1.0
    stem = args.prefix or svg_path.stem

    for s in sizes:
        if aspect >= 1.0:
            tw = max(1, int(round(s / aspect)))
            th = s
        else:
            tw = s
            th = max(1, int(round(s * aspect)))
        out_png = out_dir / f"{stem}-{s}.png"
        svg_html = inline_svg_sized(meta["raw"], tw, th)
        page = f"""<!doctype html>
<html><head><meta charset="utf-8"><style>
html,body{{margin:0;padding:0;width:{tw}px;height:{th}px;overflow:hidden;background:transparent;}}
</style></head><body>{svg_html}</body></html>"""
        chrome_screenshot(browser, page, out_png, tw, th, dpr=1.0, transparent=True)
        print(f"Exported {out_png} ({tw}x{th})")
    return 0


# ---------------------------------------------------------------------------
# Subcommand: lint (static XML + live Chromium getBBox geometry audit)
# ---------------------------------------------------------------------------

LINT_JS = r"""
(() => {
  const svg = document.querySelector('#host svg');
  const report = { ok: true, errors: [], warnings: [], metrics: {} };
  if (!svg) {
    report.ok = false;
    report.errors.push('No <svg> element found in DOM');
    document.getElementById('report').textContent = JSON.stringify(report);
    return;
  }

  const vbAttr = svg.getAttribute('viewBox') || '';
  const vbNums = vbAttr.trim().split(/[\s,]+/).map(Number).filter(n => !Number.isNaN(n));
  const vb = vbNums.length === 4 ? { x: vbNums[0], y: vbNums[1], w: vbNums[2], h: vbNums[3] } : null;
  report.metrics.viewBox = vb;

  const drawableSelector = 'path,rect,circle,ellipse,line,polyline,polygon,text,use';
  const els = Array.from(svg.querySelectorAll(drawableSelector)).filter(el => {
    if (el.closest('defs,clipPath,mask,pattern,symbol,marker')) return false;
    const style = window.getComputedStyle(el);
    return style.display !== 'none' && style.visibility !== 'hidden';
  });

  let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
  const clipped = [];
  const zeroSized = [];
  const textBoxes = [];
  const thinStrokes = [];
  const scaleDrift = [];
  const minDim = vb ? Math.min(vb.w, vb.h) : 512;

  for (const el of els) {
    let bb;
    try {
      bb = el.getBBox();
    } catch {
      continue;
    }
    if (!Number.isFinite(bb.x) || !Number.isFinite(bb.y) || !Number.isFinite(bb.width) || !Number.isFinite(bb.height)) {
      report.errors.push(`Non-finite bbox on <${el.tagName}> id="${el.id || ''}"`);
      continue;
    }

    // Transform local bbox to SVG root coordinates using getCTM relative to svg root
    const ctm = el.getCTM();
    const rootCtm = svg.getCTM();
    let rx1 = bb.x, ry1 = bb.y, rx2 = bb.x + bb.width, ry2 = bb.y + bb.height;
    if (ctm && rootCtm) {
      const m = rootCtm.inverse().multiply(ctm);
      const pts = [
        new DOMPoint(bb.x, bb.y).matrixTransform(m),
        new DOMPoint(bb.x + bb.width, bb.y).matrixTransform(m),
        new DOMPoint(bb.x, bb.y + bb.height).matrixTransform(m),
        new DOMPoint(bb.x + bb.width, bb.y + bb.height).matrixTransform(m),
      ];
      rx1 = Math.min(...pts.map(p => p.x));
      ry1 = Math.min(...pts.map(p => p.y));
      rx2 = Math.max(...pts.map(p => p.x));
      ry2 = Math.max(...pts.map(p => p.y));

      // Check non-uniform or uncompensated stroke scaling
      const sx = Math.hypot(m.a, m.b);
      const sy = Math.hypot(m.c, m.d);
      const style = window.getComputedStyle(el);
      const sw = parseFloat(style.strokeWidth || '0');
      if (style.stroke && style.stroke !== 'none' && sw > 0) {
        const ve = el.getAttribute('vector-effect') || style.vectorEffect || '';
        if (Math.abs(sx - sy) > 0.05 && ve !== 'non-scaling-stroke') {
          scaleDrift.push(`<${el.tagName}> id="${el.id || ''}" non-uniform scale (${sx.toFixed(2)}, ${sy.toFixed(2)})`);
        }
        const effSw = sw * ((sx + sy) / 2);
        if (effSw > 0 && effSw < minDim * 0.0025 && el.tagName.toLowerCase() !== 'text') {
          thinStrokes.push(`<${el.tagName}> id="${el.id || ''}" effective stroke=${effSw.toFixed(2)}`);
        }
      }
    }

    const rw = rx2 - rx1;
    const rh = ry2 - ry1;
    const tag = el.tagName.toLowerCase();
    if (rw < 0.01 && rh < 0.01 && tag !== 'line') {
      zeroSized.push(`<${tag}> id="${el.id || ''}"`);
      continue;
    }

    // Account for half stroke width on bounds
    const style = window.getComputedStyle(el);
    const pad = (style.stroke && style.stroke !== 'none') ? (parseFloat(style.strokeWidth || '0') / 2) : 0;
    const bx1 = rx1 - pad, by1 = ry1 - pad, bx2 = rx2 + pad, by2 = ry2 + pad;

    minX = Math.min(minX, bx1);
    minY = Math.min(minY, by1);
    maxX = Math.max(maxX, bx2);
    maxY = Math.max(maxY, by2);

    if (vb) {
      const tol = Math.max(0.5, minDim * 0.002);
      const overL = vb.x - bx1;
      const overT = vb.y - by1;
      const overR = bx2 - (vb.x + vb.w);
      const overB = by2 - (vb.y + vb.h);
      if (overL > tol || overT > tol || overR > tol || overB > tol) {
        // Ignore intentionally clipped elements inside clipPath
        if (!el.closest('[clip-path]')) {
          clipped.push({
            element: `<${tag}>${el.id ? '#' + el.id : ''}`,
            text: tag === 'text' ? (el.textContent || '').trim().slice(0, 30) : undefined,
            overflow: {
              left: +(Math.max(0, overL).toFixed(1)),
              top: +(Math.max(0, overT).toFixed(1)),
              right: +(Math.max(0, overR).toFixed(1)),
              bottom: +(Math.max(0, overB).toFixed(1)),
            },
          });
        }
      }
    }

    if (tag === 'text' && (el.textContent || '').trim()) {
      textBoxes.push({
        text: (el.textContent || '').trim().slice(0, 40),
        x1: +rx1.toFixed(1), y1: +ry1.toFixed(1), x2: +rx2.toFixed(1), y2: +ry2.toFixed(1),
      });
    }
  }

  // Detect overlapping <text> elements
  const textOverlaps = [];
  for (let i = 0; i < textBoxes.length; i++) {
    for (let j = i + 1; j < textBoxes.length; j++) {
      const a = textBoxes[i], b = textBoxes[j];
      const ox = Math.min(a.x2, b.x2) - Math.max(a.x1, b.x1);
      const oy = Math.min(a.y2, b.y2) - Math.max(a.y1, b.y1);
      if (ox > 1.5 && oy > 1.5) {
        textOverlaps.push({ a: a.text, b: b.text, overlapPx: [+ox.toFixed(1), +oy.toFixed(1)] });
      }
    }
  }

  report.metrics.drawable_count = els.length;
  report.metrics.text_count = textBoxes.length;
  if (Number.isFinite(minX) && vb) {
    const cw = maxX - minX;
    const ch = maxY - minY;
    report.metrics.content_bbox = {
      x: +minX.toFixed(1), y: +minY.toFixed(1), w: +cw.toFixed(1), h: +ch.toFixed(1),
    };
    report.metrics.margins = {
      left: +(minX - vb.x).toFixed(1),
      top: +(minY - vb.y).toFixed(1),
      right: +((vb.x + vb.w) - maxX).toFixed(1),
      bottom: +((vb.y + vb.h) - maxY).toFixed(1),
    };
    report.metrics.fill_ratio = {
      width_pct: +((cw / vb.w) * 100).toFixed(1),
      height_pct: +((ch / vb.h) * 100).toFixed(1),
    };
  }

  if (clipped.length > 0) {
    report.warnings.push(`Elements extending past viewBox (${clipped.length}): ` + JSON.stringify(clipped.slice(0, 8)));
  }
  if (textOverlaps.length > 0) {
    report.errors.push(`Overlapping <text> labels (${textOverlaps.length}): ` + JSON.stringify(textOverlaps.slice(0, 8)));
  }
  if (zeroSized.length > 0) {
    report.warnings.push(`Zero-size elements (${zeroSized.length}): ${zeroSized.slice(0, 6).join(', ')}`);
  }
  if (scaleDrift.length > 0) {
    report.warnings.push(`Non-uniform stroke scale drift (${scaleDrift.length}): ${scaleDrift.slice(0, 5).join('; ')}`);
  }
  if (thinStrokes.length > 0) {
    report.warnings.push(`Ultra-thin strokes (<0.25% of viewBox, ${thinStrokes.length}): ${thinStrokes.slice(0, 5).join('; ')}`);
  }
  if (report.errors.length > 0) report.ok = false;

  document.getElementById('report').textContent = JSON.stringify(report);
})();
"""


def static_xml_audit(svg_path: Path, meta: dict[str, Any], allowed_palette: set[str] | None) -> dict[str, Any]:
    """Static XML, attribute, ID, path-complexity, and color palette audit."""
    raw = meta["raw"]
    root = meta["root"]
    errors: list[str] = []
    warnings: list[str] = []

    if not meta["has_viewBox"]:
        errors.append("Missing viewBox attribute on root <svg> (required for predictable scaling).")
    elif meta["viewBox"][2] <= 0 or meta["viewBox"][3] <= 0:
        errors.append(f"Invalid non-positive viewBox dimensions: {meta['viewBox']}")

    if "http://www.w3.org/2000/svg" not in root.tag and "xmlns" not in raw[:300]:
        warnings.append('Missing xmlns="http://www.w3.org/2000/svg" on root <svg>.')

    if re.search(r"\b(?:NaN|Infinity|-Infinity)\b", raw):
        errors.append("Found NaN or Infinity in SVG markup.")

    # Duplicate ID check
    ids = re.findall(r'\bid="([^"]+)"', raw)
    seen: set[str] = set()
    dupes: set[str] = set()
    for i in ids:
        if i in seen:
            dupes.add(i)
        seen.add(i)
    if dupes:
        errors.append(f"Duplicate id attributes found: {sorted(dupes)}")

    # Embedded raster / foreignObject warnings
    if re.search(r"<image\b", raw, flags=re.IGNORECASE):
        warnings.append("Contains embedded <image> element (raster inside SVG).")
    if re.search(r"<foreignObject\b", raw, flags=re.IGNORECASE):
        warnings.append("Contains <foreignObject> (often fails in non-browser SVG viewers like Figma/Illustrator).")

    # Path command count
    path_ds = [el.attrib.get("d", "") for el in root.iter() if el.tag.endswith("path")]
    cmd_count = sum(len(re.findall(r"[MmLlHhVvCcSsQqTtAaZz]", d)) for d in path_ds)

    # Hex color extraction
    hex_colors = sorted({c.lower() for c in re.findall(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b", raw)})
    off_palette: list[str] = []
    if allowed_palette:
        off_palette = [c for c in hex_colors if c not in allowed_palette]
        if off_palette:
            warnings.append(f"Off-palette hex colors: {off_palette}")

    return {
        "errors": errors,
        "warnings": warnings,
        "metrics": {
            "file_bytes": svg_path.stat().st_size,
            "path_count": len(path_ds),
            "path_commands": cmd_count,
            "unique_ids": len(seen),
            "hex_colors": hex_colors,
        },
    }


def cmd_lint(args: argparse.Namespace) -> int:
    svg_path = Path(args.svg).expanduser().resolve()
    meta = parse_svg_meta(svg_path)

    allowed_palette: set[str] | None = None
    if args.palette:
        allowed_palette = {c.strip().lower() for c in args.palette.split(",") if c.strip()}

    static_res = static_xml_audit(svg_path, meta, allowed_palette)
    combined: dict[str, Any] = {
        "file": str(svg_path),
        "ok": len(static_res["errors"]) == 0,
        "errors": list(static_res["errors"]),
        "warnings": list(static_res["warnings"]),
        "metrics": dict(static_res["metrics"]),
    }

    if not args.static_only:
        browser = find_browser(args.browser)
        svg_html = inline_svg_sized(meta["raw"], meta["width"], meta["height"])
        page = f"""<!doctype html>
<html><head><meta charset="utf-8"></head>
<body>
  <div id="host">{svg_html}</div>
  <pre id="report"></pre>
  <script>{LINT_JS}</script>
</body></html>"""
        dom_res = chrome_dump_json(browser, page)
        combined["errors"].extend(dom_res.get("errors", []))
        combined["warnings"].extend(dom_res.get("warnings", []))
        combined["metrics"].update(dom_res.get("metrics", {}))
        combined["ok"] = len(combined["errors"]) == 0

    if args.json:
        print(json.dumps(combined, indent=2, ensure_ascii=False))
    else:
        status = "PASS" if combined["ok"] else "FAIL"
        print(f"[{status}] {svg_path.name}")
        m = combined["metrics"]
        vb = m.get("viewBox")
        if vb:
            print(f"  viewBox      : {vb['x']:g} {vb['y']:g} {vb['w']:g} {vb['h']:g}")
        if "content_bbox" in m:
            cb = m["content_bbox"]
            mg = m["margins"]
            fr = m["fill_ratio"]
            print(f"  content bbox : x={cb['x']} y={cb['y']} w={cb['w']} h={cb['h']} (fill {fr['width_pct']}% x {fr['height_pct']}%)")
            print(f"  margins      : top={mg['top']} right={mg['right']} bottom={mg['bottom']} left={mg['left']}")
        print(
            f"  complexity   : {m.get('drawable_count', '?')} drawables, "
            f"{m.get('path_count', 0)} paths ({m.get('path_commands', 0)} cmds), "
            f"{m.get('text_count', 0)} text nodes, {m.get('file_bytes', 0)} bytes"
        )
        print(f"  palette ({len(m.get('hex_colors', []))})  : {', '.join(m.get('hex_colors', []))}")
        for err in combined["errors"]:
            print(f"  ERROR   : {err}")
        for warn in combined["warnings"]:
            print(f"  WARNING : {warn}")

    return 0 if combined["ok"] else 1


# ---------------------------------------------------------------------------
# CLI entrypoint
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="svg_verify.py",
        description="Precision SVG renderer, vector zoom inspector, contact sheet builder, and geometry linter.",
    )
    parser.add_argument("--browser", default=None, help="Explicit path to Chrome/Chromium/Edge/Brave binary")
    sub = parser.add_subparsers(dest="command", required=True)

    # lint
    p_lint = sub.add_parser("lint", help="Run static XML + live Chromium getBBox() geometry & overlap audit")
    p_lint.add_argument("svg", help="Input SVG file path")
    p_lint.add_argument("--palette", default=None, help="Comma-separated allowed hex colors (e.g. '#111111,#ffffff')")
    p_lint.add_argument("--static-only", action="store_true", help="Skip headless Chromium DOM geometry checks")
    p_lint.add_argument("--json", action="store_true", help="Emit JSON output")
    p_lint.set_defaults(func=cmd_lint)

    # render
    p_render = sub.add_parser("render", help="Render an SVG to PNG via headless Chromium")
    p_render.add_argument("svg", help="Input SVG file path")
    p_render.add_argument("out", help="Output PNG file path")
    p_render.add_argument("--scale", type=float, default=1.0, help="Scale multiplier relative to viewBox (default: 1.0)")
    p_render.add_argument("--width", type=float, default=None, help="Target CSS width in px (preserves aspect if height omitted)")
    p_render.add_argument("--height", type=float, default=None, help="Target CSS height in px")
    p_render.add_argument("--dpr", type=float, default=2.0, help="Device scale factor (default: 2.0 for crisp inspection)")
    p_render.add_argument("--bg", default="light", help="Background: light, dark, checker, transparent, or CSS hex (default: light)")
    p_render.add_argument("--pad", type=int, default=0, help="Outer padding in CSS px (default: 0)")
    p_render.set_defaults(func=cmd_render)

    # sheet
    p_sheet = sub.add_parser("sheet", help="Build a light/dark/monochrome multi-size contact sheet PNG")
    p_sheet.add_argument("svgs", nargs="+", help="One or more SVG files to inspect side-by-side")
    p_sheet.add_argument("-o", "--out", required=True, help="Output contact sheet PNG path")
    p_sheet.add_argument("--sizes", default="16,24,32,48,128,256", help="Comma-separated pixel sizes (default: 16,24,32,48,128,256)")
    p_sheet.add_argument("--mono", action="store_true", help="Include a monochrome black survival row")
    p_sheet.add_argument("--dpr", type=float, default=2.0, help="Device scale factor (default: 2.0)")
    p_sheet.set_defaults(func=cmd_sheet)

    # zoom
    p_zoom = sub.add_parser("zoom", help="True vector zoom of a viewBox sub-region with optional coordinate grid")
    p_zoom.add_argument("svg", help="Input SVG file path")
    p_zoom.add_argument("out", help="Output zoomed PNG path")
    p_zoom.add_argument("--region", required=True, help="Crop region in viewBox units: 'x,y,w,h'")
    p_zoom.add_argument("--scale", type=float, default=6.0, help="Magnification factor (default: 6.0)")
    p_zoom.add_argument("--grid", action="store_true", help="Overlay SVG viewBox coordinate gridlines")
    p_zoom.add_argument("--grid-step", type=float, default=None, help="Explicit coordinate grid step in viewBox units")
    p_zoom.add_argument("--bg", default="checker", choices=["light", "dark", "checker"], help="Stage background (default: checker)")
    p_zoom.set_defaults(func=cmd_zoom)

    # export
    p_export = sub.add_parser("export", help="Export clean transparent PNGs at multiple sizes")
    p_export.add_argument("svg", help="Input SVG file path")
    p_export.add_argument("--out-dir", required=True, help="Directory to write exported PNG files")
    p_export.add_argument("--sizes", default="16,32,48,128,256,512", help="Comma-separated target pixel sizes")
    p_export.add_argument("--prefix", default=None, help="Filename prefix (default: SVG filename stem)")
    p_export.set_defaults(func=cmd_export)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        return args.func(args)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
