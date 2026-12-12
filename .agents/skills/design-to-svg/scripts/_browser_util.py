#!/usr/bin/env python3
"""Shared cross-platform headless browser, SVG physical dimension, and DOM geometry helpers."""

from __future__ import annotations

import json
import os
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

MM_TO_PT = 72.0 / 25.4
PT_TO_MM = 25.4 / 72.0
SVG_NS = "http://www.w3.org/2000/svg"


def find_chromium_binary() -> str:
    """Locate Chrome, Edge, or Brave on macOS, Windows, or Linux."""
    env_bin = os.environ.get("DESIGN_TO_SVG_BROWSER")
    if env_bin and Path(env_bin).is_file():
        return env_bin

    candidates: list[str] = []
    if sys.platform == "darwin":
        candidates.extend([
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
            "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
            "/Applications/Chromium.app/Contents/MacOS/Chromium",
        ])
    elif sys.platform == "win32":
        pf = Path(os.environ.get("ProgramFiles", r"C:\Program Files"))
        pf86 = Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"))
        local_app = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
        for p in [
            pf / "Google/Chrome/Application/chrome.exe",
            pf86 / "Google/Chrome/Application/chrome.exe",
            local_app / "Google/Chrome/Application/chrome.exe",
            pf86 / "Microsoft/Edge/Application/msedge.exe",
            pf / "Microsoft/Edge/Application/msedge.exe",
            pf / "BraveSoftware/Brave-Browser/Application/brave.exe",
        ]:
            candidates.append(str(p))
    else:
        for name in ("google-chrome", "chromium", "chromium-browser", "microsoft-edge", "brave-browser"):
            found = shutil.which(name)
            if found:
                candidates.append(found)

    for name in ("google-chrome", "chrome", "msedge", "chromium"):
        found = shutil.which(name)
        if found:
            candidates.append(found)

    for c in candidates:
        if c and Path(c).is_file():
            return c

    raise FileNotFoundError(
        "No Chromium-based browser (Chrome / Edge / Brave) found. "
        "Install Chrome/Edge or set DESIGN_TO_SVG_BROWSER=/path/to/chrome."
    )


def parse_length_to_mm(raw: str | None) -> float | None:
    """Convert an SVG length attribute (mm, cm, in, pt, px) to millimeters."""
    if not raw:
        return None
    m = re.match(r"^\s*([+-]?\d+(?:\.\d+)?)\s*(mm|cm|in|pt|px|)\s*$", raw.strip(), re.I)
    if not m:
        return None
    val = float(m.group(1))
    unit = m.group(2).lower()
    if unit == "mm":
        return val
    if unit == "cm":
        return val * 10.0
    if unit == "in":
        return val * 25.4
    if unit == "pt":
        return val * PT_TO_MM
    if unit in ("px", ""):
        return val * 25.4 / 96.0
    return None


def parse_svg_dimensions(svg_path: Path) -> dict[str, Any]:
    """Read width, height, physical mm sizes, and viewBox from an SVG root tag."""
    tree = ET.parse(svg_path)
    root = tree.getroot()
    raw_w = root.attrib.get("width")
    raw_h = root.attrib.get("height")
    vb_raw = root.attrib.get("viewBox")

    vb = None
    if vb_raw:
        parts = [float(x) for x in re.split(r"[\s,]+", vb_raw.strip()) if x]
        if len(parts) == 4:
            vb = tuple(parts)

    w_mm = parse_length_to_mm(raw_w)
    h_mm = parse_length_to_mm(raw_h)
    has_mm_units = bool(
        raw_w and raw_w.strip().lower().endswith("mm")
        and raw_h and raw_h.strip().lower().endswith("mm")
    )

    if w_mm is None and vb is not None:
        w_mm = vb[2]
    if h_mm is None and vb is not None:
        h_mm = vb[3]

    return {
        "raw_width": raw_w,
        "raw_height": raw_h,
        "width_mm": w_mm,
        "height_mm": h_mm,
        "viewbox": vb,
        "has_mm_units": has_mm_units,
    }


def build_font_face_css(fonts_manifest: Path | None = None, fonts_dir: Path | None = None) -> str:
    """Build @font-face CSS declarations so headless Chromium renders local fonts identically."""
    rules: list[str] = []
    if fonts_manifest and fonts_manifest.is_file():
        data = json.loads(fonts_manifest.read_text(encoding="utf-8"))
        for entry in data.get("fonts", []):
            fpath = Path(entry["path"])
            if not fpath.is_absolute():
                fpath = (fonts_manifest.parent / fpath).resolve()
            if not fpath.is_file():
                continue
            url = fpath.as_uri()
            weight = entry.get("weight", 400)
            aliases = set(entry.get("aliases", []))
            for key in ("family", "preferred_family", "postscript_name", "full_name", "stem"):
                val = entry.get(key)
                if val:
                    aliases.add(val)
            for alias in sorted(aliases):
                safe = alias.replace("'", "\\'")
                rules.append(
                    f"@font-face {{ font-family: '{safe}'; src: url('{url}'); font-weight: {weight}; font-style: normal; }}"
                )
    elif fonts_dir and fonts_dir.is_dir():
        for ext in ("*.ttf", "*.otf", "*.woff2", "*.woff"):
            for fpath in sorted(fonts_dir.glob(ext)):
                safe = fpath.stem.replace("'", "\\'")
                rules.append(
                    f"@font-face {{ font-family: '{safe}'; src: url('{fpath.resolve().as_uri()}'); }}"
                )
    return "\n".join(rules)


def strip_xml_decl(svg_text: str) -> str:
    return re.sub(r"^\s*<\?xml[^>]*\?>\s*", "", svg_text, count=1)


def render_svg_to_png(
    svg_path: Path,
    png_path: Path,
    width_px: int,
    height_px: int,
    viewbox: str | None = None,
    bg: str = "#FFFFFF",
    fonts_manifest: Path | None = None,
    fonts_dir: Path | None = None,
    browser_bin: str | None = None,
) -> Path:
    """Render an SVG file to an exact-size PNG via headless Chromium."""
    chrome = browser_bin or find_chromium_binary()
    svg_inline = strip_xml_decl(svg_path.read_text(encoding="utf-8"))
    if viewbox:
        svg_inline = re.sub(
            r"<svg\b[^>]*>",
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{viewbox}" style="width:{width_px}px;height:{height_px}px;display:block;">',
            svg_inline,
            count=1,
            flags=re.S,
        )
    else:
        svg_inline = re.sub(
            r"<svg\b([^>]*)>",
            lambda m: (
                f'<svg {re.sub(r"""\\s*(width|height|style)=["\'][^"\']*["\']""", "", m.group(1))} '
                f'style="width:{width_px}px;height:{height_px}px;display:block;">'
            ),
            svg_inline,
            count=1,
            flags=re.S,
        )

    font_css = build_font_face_css(fonts_manifest=fonts_manifest, fonts_dir=fonts_dir)
    bg_css = "transparent" if bg.lower() == "transparent" else bg
    html = (
        "<!doctype html><html><head><meta charset='utf-8'>"
        f"<style>{font_css}\n"
        f"html,body{{margin:0;padding:0;width:{width_px}px;height:{height_px}px;overflow:hidden;background:{bg_css};}}"
        "</style></head>"
        f"<body>{svg_inline}</body></html>"
    )

    png_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="d2svg_png_", ignore_cleanup_errors=True) as td:
        tmp_html = Path(td) / "page.html"
        profile_dir = Path(td) / "profile"
        profile_dir.mkdir(exist_ok=True)
        tmp_html.write_text(html, encoding="utf-8")

        cmd = [
            chrome,
            "--headless=new",
            f"--user-data-dir={profile_dir.resolve()}",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-gpu",
            "--no-sandbox",
            "--hide-scrollbars",
            "--force-device-scale-factor=1",
            "--virtual-time-budget=4000",
            f"--window-size={width_px},{height_px}",
            f"--screenshot={png_path.resolve()}",
            tmp_html.resolve().as_uri(),
        ]
        if bg.lower() == "transparent":
            cmd.insert(-1, "--default-background-color=00000000")
        res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if res.returncode != 0 or not png_path.is_file():
            # Fallback for older Chromium flags (--headless instead of --headless=new)
            cmd[1] = "--headless"
            subprocess.run(cmd, check=True, capture_output=True, text=True, encoding="utf-8", errors="replace")

    return png_path


def render_svg_to_pdf(
    svg_path: Path,
    pdf_path: Path,
    width_mm: float,
    height_mm: float,
    fonts_manifest: Path | None = None,
    fonts_dir: Path | None = None,
    browser_bin: str | None = None,
) -> Path:
    """Render an SVG to an exact physical-mm vector PDF via headless Chromium."""
    chrome = browser_bin or find_chromium_binary()
    svg_inline = strip_xml_decl(svg_path.read_text(encoding="utf-8"))
    font_css = build_font_face_css(fonts_manifest=fonts_manifest, fonts_dir=fonts_dir)

    html = (
        "<!doctype html><html><head><meta charset='utf-8'><style>"
        f"{font_css}\n"
        f"@page {{ size: {width_mm:.4f}mm {height_mm:.4f}mm; margin: 0; }}\n"
        f"html, body {{ margin: 0; padding: 0; width: {width_mm:.4f}mm; height: {height_mm:.4f}mm; overflow: hidden; background: #FFFFFF; }}\n"
        f"svg {{ display: block; width: {width_mm:.4f}mm; height: {height_mm:.4f}mm; }}\n"
        "</style></head>"
        f"<body>{svg_inline}</body></html>"
    )

    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="d2svg_pdf_", ignore_cleanup_errors=True) as td:
        tmp_html = Path(td) / "page.html"
        profile_dir = Path(td) / "profile"
        profile_dir.mkdir(exist_ok=True)
        tmp_html.write_text(html, encoding="utf-8")

        cmd = [
            chrome,
            "--headless=new",
            f"--user-data-dir={profile_dir.resolve()}",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-gpu",
            "--no-sandbox",
            "--no-pdf-header-footer",
            "--virtual-time-budget=4000",
            f"--print-to-pdf={pdf_path.resolve()}",
            tmp_html.resolve().as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if res.returncode != 0 or not pdf_path.is_file():
            cmd[1] = "--headless"
            subprocess.run(cmd, check=True, capture_output=True, text=True, encoding="utf-8", errors="replace")

    return pdf_path


def inspect_svg_dom_geometry(
    svg_path: Path,
    fonts_manifest: Path | None = None,
    browser_bin: str | None = None,
) -> dict[str, Any]:
    """Run headless Chromium --dump-dom to inspect live getBBox() overflow and text overlaps."""
    chrome = browser_bin or find_chromium_binary()
    svg_inline = strip_xml_decl(svg_path.read_text(encoding="utf-8"))
    font_css = build_font_face_css(fonts_manifest=fonts_manifest)

    js = r"""
    (function(){
      var svg = document.querySelector('svg');
      var out = { ok: true, viewBox: null, contentBBox: null, overflow: [], textOverlaps: [], textBoxes: [], zeroSizeCount: 0 };
      if (!svg) { out.ok = false; document.getElementById('out').textContent = JSON.stringify(out); return; }
      var vb = svg.viewBox && svg.viewBox.baseVal;
      if (vb && vb.width > 0 && vb.height > 0) {
        out.viewBox = { x: vb.x, y: vb.y, w: vb.width, h: vb.height };
      }
      try {
        var bb = svg.getBBox();
        out.contentBBox = { x: +bb.x.toFixed(2), y: +bb.y.toFixed(2), w: +bb.width.toFixed(2), h: +bb.height.toFixed(2) };
      } catch(e) {}

      var texts = Array.from(svg.querySelectorAll('text'));
      var tboxes = [];
      var rootInv = null;
      try { rootInv = svg.getScreenCTM().inverse(); } catch(e) {}
      function toRootBox(el, b) {
        if (!rootInv || !el.getScreenCTM) return b;
        try {
          var m = rootInv.multiply(el.getScreenCTM());
          var pts = [
            new DOMPoint(b.x, b.y).matrixTransform(m),
            new DOMPoint(b.x + b.width, b.y).matrixTransform(m),
            new DOMPoint(b.x, b.y + b.height).matrixTransform(m),
            new DOMPoint(b.x + b.width, b.y + b.height).matrixTransform(m)
          ];
          var xs = pts.map(function(p){ return p.x; });
          var ys = pts.map(function(p){ return p.y; });
          var minX = Math.min.apply(null, xs), maxX = Math.max.apply(null, xs);
          var minY = Math.min.apply(null, ys), maxY = Math.max.apply(null, ys);
          return { x: minX, y: minY, width: maxX - minX, height: maxY - minY };
        } catch(e) { return b; }
      }
      for (var i = 0; i < texts.length; i++) {
        var el = texts[i];
        try {
          var lb = el.getBBox();
          if (lb.width <= 0 || lb.height <= 0) { out.zeroSizeCount++; continue; }
          var b = toRootBox(el, lb);
          var info = { text: (el.textContent || '').trim().slice(0, 40), x: +b.x.toFixed(2), y: +b.y.toFixed(2), w: +b.width.toFixed(2), h: +b.height.toFixed(2) };
          tboxes.push(info);
          if (out.viewBox) {
            var eps = 0.5;
            if (b.x < out.viewBox.x - eps || b.y < out.viewBox.y - eps ||
                b.x + b.width > out.viewBox.x + out.viewBox.w + eps ||
                b.y + b.height > out.viewBox.y + out.viewBox.h + eps) {
              out.overflow.push(info);
            }
          }
        } catch(e) {}
      }
      out.textBoxes = tboxes;
      for (var i = 0; i < tboxes.length; i++) {
        for (var j = i + 1; j < tboxes.length; j++) {
          var a = tboxes[i], b = tboxes[j];
          var ox = Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x);
          var oy = Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y);
          if (ox > 0.6 && oy > 0.6) {
            out.textOverlaps.push({ a: a.text, b: b.text, overlap_x: +ox.toFixed(2), overlap_y: +oy.toFixed(2) });
          }
        }
      }
      document.getElementById('out').textContent = JSON.stringify(out);
    })();
    """
    html = (
        "<!doctype html><html><head><meta charset='utf-8'>"
        f"<style>{font_css}</style></head>"
        f"<body>{svg_inline}<pre id='out'></pre><script>{js}</script></body></html>"
    )

    with tempfile.TemporaryDirectory(prefix="d2svg_dom_", ignore_cleanup_errors=True) as td:
        tmp_html = Path(td) / "dom.html"
        profile_dir = Path(td) / "profile"
        profile_dir.mkdir(exist_ok=True)
        tmp_html.write_text(html, encoding="utf-8")

        cmd = [
            chrome,
            "--headless=new",
            f"--user-data-dir={profile_dir.resolve()}",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-gpu",
            "--no-sandbox",
            "--virtual-time-budget=3000",
            "--dump-dom",
            tmp_html.resolve().as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if res.returncode != 0:
            cmd[1] = "--headless"
            res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        m = re.search(r'<pre id="out">(.*?)</pre>', res.stdout, re.S)
        if m:
            import html as html_mod
            return json.loads(html_mod.unescape(m.group(1)))

    return {"ok": False, "error": "Failed to capture DOM geometry"}
