#!/usr/bin/env python3
"""Convert ALL <text> elements in the composed SafeOn SVG into 100% pure vector <path> outlines
using HarfBuzz + fontTools (macOS / Windows / Linux cross-platform).

Produces zero-font-dependency SVG, PDF, and Adobe Illustrator (.ai) files that open identically
on any factory computer (including packaging plants without Korean fonts installed).
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from PIL import Image, ImageChops, ImageDraw
from pypdf import PdfReader, PdfWriter
from pypdf.generic import RectangleObject

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

SVG_NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG_NS)

BASE_DIR = Path(__file__).resolve().parent
FONT_DIR = BASE_DIR / "fonts"
ALLOWED_PRINT_COLORS = {"#F37021", "#4E3629", "#FFFFFF"}

FONT_MAP = {
    "TmoneyRoundWindExtraBold": FONT_DIR / "TmoneyRoundWindExtraBold.ttf",
    "NunitoBold": FONT_DIR / "Nunito-Bold.ttf",
    "PretendardBold": FONT_DIR / "Pretendard-Bold.otf",
    "PretendardSemiBold": FONT_DIR / "Pretendard-SemiBold.otf",
    "PretendardRegular": FONT_DIR / "Pretendard-Regular.otf",
    "NanumSquareRoundEB": FONT_DIR / "NanumSquareRoundEB.ttf",
    "NanumSquareRoundB": FONT_DIR / "NanumSquareRoundB.ttf",
}

_FONT_CACHE: dict[Path, tuple[TTFont, hb.Font, int]] = {}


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
        "Install Chrome or Edge, or set DESIGN_TO_SVG_BROWSER."
    )


def load_font(font_path: Path) -> tuple[TTFont, hb.Font, int]:
    if font_path not in _FONT_CACHE:
        tt = TTFont(font_path)
        upem = tt["head"].unitsPerEm
        blob = hb.Blob.from_file_path(str(font_path))
        face = hb.Face(blob)
        hb_font = hb.Font(face)
        hb_font.scale = (upem, upem)
        _FONT_CACHE[font_path] = (tt, hb_font, upem)
    return _FONT_CACHE[font_path]


def resolve_font_path(font_family_attr: str) -> Path:
    for raw in font_family_attr.split(","):
        name = raw.strip().strip("'\"")
        if name in FONT_MAP and FONT_MAP[name].is_file():
            return FONT_MAP[name]
    return FONT_MAP["PretendardBold"]


def shape_text_to_svg_path(
    text: str,
    font_path: Path,
    font_size: float,
    x: float,
    y: float,
    text_anchor: str = "start",
    letter_spacing: float = 0.0,
) -> str:
    """Shape text with HarfBuzz (kerning, ligatures, Korean/Latin metrics) and emit single SVG path 'd'."""
    tt, hb_font, upem = load_font(font_path)
    glyph_set = tt.getGlyphSet()
    glyph_order = tt.getGlyphOrder()

    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(hb_font, buf)

    infos = buf.glyph_infos
    positions = buf.glyph_positions
    scale = font_size / float(upem)

    total_w = 0.0
    for idx, pos in enumerate(positions):
        total_w += pos.x_advance * scale
        if idx < len(positions) - 1:
            total_w += letter_spacing

    if text_anchor == "middle":
        cursor_x = x - total_w / 2.0
    elif text_anchor == "end":
        cursor_x = x - total_w
    else:
        cursor_x = x

    segments: list[str] = []
    for idx, (info, pos) in enumerate(zip(infos, positions)):
        gname = glyph_order[info.codepoint]
        gx = cursor_x + pos.x_offset * scale
        gy = y - pos.y_offset * scale
        if gname in glyph_set:
            svg_pen = SVGPathPen(glyph_set)
            t_pen = TransformPen(svg_pen, (scale, 0.0, 0.0, -scale, gx, gy))
            glyph_set[gname].draw(t_pen)
            d = svg_pen.getCommands()
            if d:
                segments.append(d)
        cursor_x += pos.x_advance * scale + (letter_spacing if idx < len(positions) - 1 else 0.0)

    return " ".join(segments)


def convert_svg_text_to_outlines(src_svg: Path, dst_svg: Path) -> int:
    tree = ET.parse(src_svg)
    root = tree.getroot()

    for defs in list(root.findall(f"{{{SVG_NS}}}defs")):
        for st in list(defs.findall(f"{{{SVG_NS}}}style")):
            defs.remove(st)
        if len(defs) == 0:
            root.remove(defs)

    converted_count = 0

    def walk(elem: ET.Element, inherited: dict[str, str]) -> None:
        nonlocal converted_count
        cur = dict(inherited)
        for attr in ("fill", "font-family", "font-size", "letter-spacing", "text-anchor", "font-weight", "opacity", "fill-opacity"):
            if attr in elem.attrib:
                cur[attr] = elem.attrib[attr]

        children = list(elem)
        for child in children:
            tag = child.tag.split("}")[-1]
            if tag == "text":
                text_str = "".join(child.itertext())
                if not text_str.strip():
                    elem.remove(child)
                    continue
                t_style = dict(cur)
                for attr in ("fill", "font-family", "font-size", "letter-spacing", "text-anchor", "font-weight", "opacity", "fill-opacity"):
                    if attr in child.attrib:
                        t_style[attr] = child.attrib[attr]

                font_path = resolve_font_path(t_style.get("font-family", "PretendardBold"))
                font_size = float(t_style.get("font-size", "10").replace("px", "").replace("mm", ""))
                letter_spacing = float(t_style.get("letter-spacing", "0").replace("px", "").replace("mm", ""))
                text_anchor = t_style.get("text-anchor", "start")
                x = float(child.attrib.get("x", "0"))
                y = float(child.attrib.get("y", "0"))
                fill = t_style.get("fill", "#4E3629")

                d = shape_text_to_svg_path(
                    text=text_str,
                    font_path=font_path,
                    font_size=font_size,
                    x=x,
                    y=y,
                    text_anchor=text_anchor,
                    letter_spacing=letter_spacing,
                )
                path_el = ET.Element(f"{{{SVG_NS}}}path")
                path_el.set("d", d)
                path_el.set("fill", fill)
                if "fill-opacity" in t_style:
                    path_el.set("fill-opacity", t_style["fill-opacity"])
                if "opacity" in t_style:
                    path_el.set("opacity", t_style["opacity"])
                if "transform" in child.attrib:
                    path_el.set("transform", child.attrib["transform"])

                pos_in_parent = list(elem).index(child)
                elem.remove(child)
                elem.insert(pos_in_parent, path_el)
                converted_count += 1
            else:
                walk(child, cur)

        if elem.tag.split("}")[-1] == "g":
            for attr in ("font-family", "font-size", "font-weight", "text-anchor", "letter-spacing"):
                elem.attrib.pop(attr, None)

    walk(root, {})
    tree.write(dst_svg, encoding="utf-8", xml_declaration=True)
    return converted_count


def export_vector_pdf_and_ai(svg_path: Path, pdf_path: Path, ai_path: Path, browser_bin: str) -> None:
    svg_text = svg_path.read_text(encoding="utf-8")
    if svg_text.startswith("<?xml"):
        svg_text = svg_text.split("?>", 1)[1].lstrip()
    html = f'''<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <style>
    @page {{ size: 760mm 545mm; margin: 0; }}
    html, body {{ margin: 0; padding: 0; width: 760mm; height: 545mm; overflow: hidden; background: #FFFFFF; }}
    svg {{ display: block; width: 760mm; height: 545mm; }}
  </style>
</head>
<body>{svg_text}</body>
</html>'''
    with tempfile.TemporaryDirectory(prefix="safeon_outpdf_", ignore_cleanup_errors=True) as td:
        tmp_html = Path(td) / "page.html"
        profile_dir = Path(td) / "profile"
        profile_dir.mkdir(exist_ok=True)
        tmp_html.write_text(html, encoding="utf-8")
        cmd = [
            browser_bin,
            "--headless=new",
            f"--user-data-dir={profile_dir.resolve()}",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-gpu",
            "--no-sandbox",
            "--virtual-time-budget=4000",
            "--no-pdf-header-footer",
            f"--print-to-pdf={pdf_path.resolve()}",
            tmp_html.resolve().as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if res.returncode != 0 or not pdf_path.is_file():
            cmd[1] = "--headless"
            subprocess.run(cmd, check=True, capture_output=True, text=True, encoding="utf-8", errors="replace")

    reader = PdfReader(str(pdf_path))
    writer = PdfWriter()
    page = reader.pages[0]
    rect = RectangleObject([0.0, 0.0, 760.0 * 72.0 / 25.4, 545.0 * 72.0 / 25.4])
    page.mediabox = rect
    page.cropbox = rect
    writer.add_page(page)
    with pdf_path.open("wb") as f:
        writer.write(f)

    shutil.copyfile(pdf_path, ai_path)

    r2 = PdfReader(str(ai_path))
    p0 = r2.pages[0]
    box = p0.mediabox
    w_mm = float(box.width) * 25.4 / 72.0
    h_mm = float(box.height) * 25.4 / 72.0
    res_dict = p0.get("/Resources", {})
    fonts = list(res_dict.get("/Font", {}).keys()) if "/Font" in res_dict else []
    xobjs = list(res_dict.get("/XObject", {}).keys()) if "/XObject" in res_dict else []
    print(
        f"Verified OUTLINED {ai_path.name}: {w_mm:.2f}mm x {h_mm:.2f}mm | "
        f"embedded_fonts={len(fonts)} | raster_xobjects={len(xobjs)}"
    )


def render_png(svg_path: Path, png_path: Path, vb: str, w: int, h: int, browser_bin: str) -> None:
    svg_text = svg_path.read_text(encoding="utf-8")
    svg_inline = re.sub(r"^<\?xml[^>]*\?>\s*", "", svg_text)
    svg_inline = re.sub(
        r"<svg\b[^>]*>",
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" style="width:{w}px;height:{h}px;display:block;">',
        svg_inline,
        count=1,
        flags=re.S,
    )
    html = f'<!doctype html><html><head><meta charset="utf-8"><style>html,body{{margin:0;padding:0;overflow:hidden;}}</style></head><body>{svg_inline}</body></html>'
    with tempfile.TemporaryDirectory(prefix="safeon_outpng_", ignore_cleanup_errors=True) as td:
        tmp_html = Path(td) / "page.html"
        profile_dir = Path(td) / "profile"
        profile_dir.mkdir(exist_ok=True)
        tmp_html.write_text(html, encoding="utf-8")
        cmd = [
            browser_bin,
            "--headless=new",
            f"--user-data-dir={profile_dir.resolve()}",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-gpu",
            "--no-sandbox",
            "--hide-scrollbars",
            "--force-device-scale-factor=1",
            "--virtual-time-budget=4000",
            f"--screenshot={png_path.resolve()}",
            f"--window-size={w},{h}",
            tmp_html.resolve().as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if res.returncode != 0 or not png_path.is_file():
            cmd[1] = "--headless"
            subprocess.run(cmd, check=True, capture_output=True, text=True, encoding="utf-8", errors="replace")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Convert all <text> in SafeOn SVGs into 100% font-free outlines and export PDF/.ai (macOS/Windows)."
    )
    parser.add_argument(
        "--skip-previews",
        action="store_true",
        help="Skip rendering PNG preview comparisons.",
    )
    args = parser.parse_args()

    browser_bin = find_chromium_binary()
    pairs = [
        ("safeon-pad-4050-100p-print.svg", "safeon-pad-4050-100p-print-outlined"),
        ("safeon-pad-4050-100p-with-dieline.svg", "safeon-pad-4050-100p-with-dieline-outlined"),
    ]
    for src_name, out_stem in pairs:
        src = BASE_DIR / src_name
        out_svg = BASE_DIR / f"{out_stem}.svg"
        out_pdf = BASE_DIR / f"{out_stem}.pdf"
        out_ai = BASE_DIR / f"{out_stem}.ai"
        n = convert_svg_text_to_outlines(src, out_svg)
        out_text = out_svg.read_text(encoding="utf-8")
        remaining = out_text.count("<text")
        print(f"Outlined {n} <text> nodes -> {out_svg.name} (remaining <text> tags: {remaining})")
        assert remaining == 0, f"Found {remaining} unconverted <text> elements!"
        if "with-dieline" not in out_stem:
            stripped = re.sub(r"<!--.*?-->", "", out_text, flags=re.S)
            found = {m.upper() for m in re.findall(r"#[0-9a-fA-F]{3,6}\b", stripped)}
            extra = found - ALLOWED_PRINT_COLORS
            assert not extra, f"Outlined print SVG contains unauthorized colors: {sorted(extra)}"
            print(f"[PASS] Outlined strict 3-color gate ({out_svg.name}): {sorted(found)}")
        export_vector_pdf_and_ai(out_svg, out_pdf, out_ai, browser_bin)

    if not args.skip_previews:
        outlined_print_svg = BASE_DIR / "safeon-pad-4050-100p-print-outlined.svg"
        outlined_dieline_svg = BASE_DIR / "safeon-pad-4050-100p-with-dieline-outlined.svg"

        render_png(outlined_dieline_svg, BASE_DIR / "_preview_outlined_full_dieline.png", "0 0 760 545", 1520, 1090, browser_bin)
        render_png(outlined_print_svg, BASE_DIR / "_preview_outlined_front.png", "0 130 250 300", 1000, 1200, browser_bin)
        render_png(outlined_print_svg, BASE_DIR / "_preview_outlined_left.png", "250 132 130 295", 780, 1770, browser_bin)
        render_png(outlined_print_svg, BASE_DIR / "_preview_outlined_right.png", "630 132 130 295", 780, 1770, browser_bin)

        ed_front = BASE_DIR / "_preview_zoom_front.png"
        out_front = BASE_DIR / "_preview_outlined_front.png"
        if ed_front.exists() and out_front.exists():
            with Image.open(ed_front) as e_im, Image.open(out_front) as o_im:
                im_ed = e_im.convert("RGB").resize((500, 600), Image.Resampling.LANCZOS)
                im_out = o_im.convert("RGB").resize((500, 600), Image.Resampling.LANCZOS)
            diff = ImageChops.difference(im_ed, im_out)
            pixels = list(diff.get_flattened_data()) if hasattr(diff, "get_flattened_data") else list(diff.getdata())
            mae = sum(sum(p) / 3.0 for p in pixels) / len(pixels)
            print(f"Editable vs Outlined front pixel MAE: {mae:.3f} / 255 (near-0 = pixel-identical!)")

            ref_face = BASE_DIR / "_ref_front_face_250x300.png"
            if ref_face.exists():
                with Image.open(ref_face) as r_im:
                    im_ref = r_im.convert("RGB").resize((500, 600), Image.Resampling.LANCZOS)
                im_ovl = Image.blend(im_ref, im_out, alpha=0.52)
                sheet = Image.new("RGB", (2100, 680), (30, 27, 25))
                draw = ImageDraw.Draw(sheet)
                sheet.paste(im_ref, (20, 56))
                sheet.paste(im_ed, (540, 56))
                sheet.paste(im_out, (1060, 56))
                sheet.paste(im_ovl, (1580, 56))
                draw.text((20, 22), "1. Original Reference", fill=(255, 255, 255))
                draw.text((540, 22), "2. 3-Color Editable SVG", fill=(255, 255, 255))
                draw.text((1060, 22), "3. 3-Color Outlined SVG (0 Fonts)", fill=(255, 255, 255))
                draw.text((1580, 22), "4. 52% Overlay (Ref vs Outlined)", fill=(255, 255, 255))
                sheet.save(BASE_DIR / "_verify_outlined_vs_editable.png")


if __name__ == "__main__":
    main()
