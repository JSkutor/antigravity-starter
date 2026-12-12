#!/usr/bin/env python3
"""Dual-build Illustrator-ready deliverables from a layered modular SVG:
  1) 01_<slug>_editable.svg (+ fonts/)   : Live <text> with exact OS font family names
  2) 02_<slug>_layers_outlined.svg       : 100% font-free <path> outlines, all Layer_* groups intact
  3) 03_<slug>_print_outlined.ai/.pdf    : Dieline stripped, mm MediaBox lock, optional CMYK + K100
  4) 04_<slug>_dieline_outlined.ai/.pdf  : Dieline retained for factory proofing
  5) ILLUSTRATOR_GUIDE.txt               : Handoff guide (scale check & 10-second Release to Layers)
"""

from __future__ import annotations

import argparse
import copy
import json
import re
import shutil
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

import pikepdf
import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from PIL import Image, ImageChops

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from _browser_util import (  # noqa: E402
    MM_TO_PT,
    PT_TO_MM,
    SVG_NS,
    parse_svg_dimensions,
    render_svg_to_pdf,
    render_svg_to_png,
)

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ET.register_namespace("", SVG_NS)

TEXT_INHERIT_ATTRS = (
    "fill", "fill-opacity", "opacity", "stroke", "stroke-width",
    "font-family", "font-size", "font-weight", "letter-spacing", "text-anchor",
)

_FONT_CACHE: dict[Path, tuple[TTFont, hb.Font, int]] = {}


class FontRegistry:
    """Resolve SVG font-family + font-weight to local static TTF/OTF files and OS family names."""

    def __init__(self, manifest_path: Path | None = None, fonts_dir: Path | None = None) -> None:
        self.entries: list[dict[str, Any]] = []
        self.used_files: set[Path] = set()

        if manifest_path and manifest_path.is_file():
            data = json.loads(manifest_path.read_text(encoding="utf-8"))
            for e in data.get("fonts", []):
                p = Path(e["path"])
                if not p.is_absolute():
                    p = (manifest_path.parent / p).resolve()
                if p.is_file():
                    e_copy = dict(e)
                    e_copy["path"] = p
                    self.entries.append(e_copy)
        elif fonts_dir and fonts_dir.is_dir():
            for ext in ("*.ttf", "*.otf"):
                for p in sorted(fonts_dir.glob(ext)):
                    self.entries.append({
                        "file": p.name,
                        "path": p.resolve(),
                        "stem": p.stem,
                        "family": p.stem,
                        "preferred_family": p.stem,
                        "postscript_name": p.stem,
                        "weight": 700 if "bold" in p.stem.lower() else 400,
                        "aliases": [p.stem],
                    })

        self.system_fallback = self._find_system_korean_font()

    @staticmethod
    def _find_system_korean_font() -> Path | None:
        cands: list[Path] = []
        if sys.platform == "darwin":
            cands.extend([
                Path("/System/Library/Fonts/Supplemental/AppleGothic.ttf"),
                Path("/System/Library/Fonts/AppleSDGothicNeo.ttc"),
                Path("/Library/Fonts/Arial Unicode.ttf"),
            ])
        elif sys.platform == "win32":
            cands.extend([
                Path(r"C:\Windows\Fonts\malgun.ttf"),
                Path(r"C:\Windows\Fonts\malgunbd.ttf"),
            ])
        else:
            cands.extend([
                Path("/usr/share/fonts/truetype/nanum/NanumGothic.ttf"),
                Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"),
            ])
        for p in cands:
            if p.is_file():
                return p
        return None

    @staticmethod
    def _parse_weight(raw: str | None) -> int:
        if not raw:
            return 400
        s = raw.strip().lower()
        mapping = {
            "thin": 100, "extralight": 200, "light": 300, "normal": 400, "regular": 400,
            "medium": 500, "semibold": 600, "bold": 700, "extrabold": 800, "black": 900,
        }
        if s in mapping:
            return mapping[s]
        try:
            return int(float(s))
        except ValueError:
            return 400

    def resolve(self, font_family_attr: str, font_weight_attr: str | None = None) -> dict[str, Any]:
        target_w = self._parse_weight(font_weight_attr)
        names = [n.strip().strip("'\"") for n in font_family_attr.split(",") if n.strip()]

        for name in names:
            nl = name.lower()
            exact_matches = [
                e for e in self.entries
                if any(a.lower() == nl for a in e.get("aliases", []))
            ]
            if exact_matches:
                best = min(exact_matches, key=lambda e: abs(int(e.get("weight", 400)) - target_w))
                self.used_files.add(Path(best["path"]))
                return best

            partial = [
                e for e in self.entries
                if nl in e.get("stem", "").lower() or nl in e.get("preferred_family", "").lower()
            ]
            if partial:
                best = min(partial, key=lambda e: abs(int(e.get("weight", 400)) - target_w))
                self.used_files.add(Path(best["path"]))
                return best

        if self.entries:
            best = min(self.entries, key=lambda e: abs(int(e.get("weight", 400)) - target_w))
            self.used_files.add(Path(best["path"]))
            return best

        if self.system_fallback:
            return {
                "path": self.system_fallback,
                "family": self.system_fallback.stem,
                "preferred_family": self.system_fallback.stem,
                "postscript_name": self.system_fallback.stem,
                "weight": target_w,
            }

        raise FileNotFoundError(
            "No font file available for outlining. Provide --fonts-manifest or --fonts-dir."
        )


def load_font_for_shaping(font_path: Path) -> tuple[TTFont, hb.Font, int]:
    if font_path not in _FONT_CACHE:
        # Handle .ttc collections by loading fontNumber=0
        if font_path.suffix.lower() == ".ttc":
            tt = TTFont(font_path, fontNumber=0)
        else:
            tt = TTFont(font_path)
        upem = int(tt["head"].unitsPerEm)
        blob = hb.Blob.from_file_path(str(font_path))
        face = hb.Face(blob, 0)
        hb_font = hb.Font(face)
        hb_font.scale = (upem, upem)
        _FONT_CACHE[font_path] = (tt, hb_font, upem)
    return _FONT_CACHE[font_path]


def parse_num(raw: str | None, default: float = 0.0) -> float:
    if not raw:
        return default
    m = re.match(r"^\s*([+-]?\d+(?:\.\d+)?)", raw.strip())
    return float(m.group(1)) if m else default


def shape_text_to_svg_path(
    text: str,
    font_path: Path,
    font_size: float,
    x: float,
    y: float,
    text_anchor: str = "start",
    letter_spacing: float = 0.0,
) -> tuple[str, float]:
    """Shape a single line with HarfBuzz and convert glyphs into SVG path 'd' + advance width."""
    tt, hb_font, upem = load_font_for_shaping(font_path)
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

    return " ".join(segments), total_w


def strip_font_face_styles(root: ET.Element) -> None:
    for defs in list(root.findall(f"{{{SVG_NS}}}defs")):
        for st in list(defs.findall(f"{{{SVG_NS}}}style")):
            if "@font-face" in (st.text or ""):
                defs.remove(st)
        if len(defs) == 0:
            root.remove(defs)


def remove_layer_by_id(root: ET.Element, layer_id: str) -> bool:
    removed = False
    for parent in root.iter():
        for child in list(parent):
            if child.attrib.get("id") == layer_id:
                parent.remove(child)
                removed = True
    return removed


def build_editable_svg(src_svg: Path, dst_svg: Path, registry: FontRegistry) -> None:
    """Emit Illustrator-ready editable SVG with OS-matched font-family names and zero @font-face hacks."""
    tree = ET.parse(src_svg)
    root = tree.getroot()
    strip_font_face_styles(root)

    def walk(elem: ET.Element, inherited: dict[str, str]) -> None:
        cur = dict(inherited)
        for attr in ("font-family", "font-weight"):
            if attr in elem.attrib:
                cur[attr] = elem.attrib[attr]
        tag = elem.tag.split("}")[-1]
        if tag in ("text", "tspan") or "font-family" in elem.attrib:
            if "font-family" in cur:
                matched = registry.resolve(cur["font-family"], cur.get("font-weight"))
                os_family = matched.get("preferred_family") or matched.get("family") or cur["font-family"]
                if "font-family" in elem.attrib or tag == "text":
                    elem.set("font-family", os_family)
                if "font-weight" not in elem.attrib and tag == "text" and matched.get("weight"):
                    elem.set("font-weight", str(matched["weight"]))
        for child in list(elem):
            walk(child, cur)

    walk(root, {})
    dst_svg.parent.mkdir(parents=True, exist_ok=True)
    tree.write(dst_svg, encoding="utf-8", xml_declaration=True)


def convert_svg_text_to_outlines(
    src_svg: Path,
    dst_svg: Path,
    registry: FontRegistry,
    strip_layer_id: str | None = None,
) -> int:
    """Convert ALL <text> and <tspan> nodes into pure vector <path> outlines."""
    tree = ET.parse(src_svg)
    root = tree.getroot()
    strip_font_face_styles(root)
    if strip_layer_id:
        remove_layer_by_id(root, strip_layer_id)

    converted = 0

    def make_path_el(d: str, style: dict[str, str], transform: str | None = None) -> ET.Element:
        el = ET.Element(f"{{{SVG_NS}}}path")
        el.set("d", d)
        el.set("fill", style.get("fill", "#000000"))
        for attr in ("fill-opacity", "opacity", "stroke", "stroke-width"):
            if attr in style and style[attr] not in ("", "none"):
                el.set(attr, style[attr])
        if transform:
            el.set("transform", transform)
        return el

    def walk(elem: ET.Element, inherited: dict[str, str]) -> None:
        nonlocal converted
        cur = dict(inherited)
        for attr in TEXT_INHERIT_ATTRS:
            if attr in elem.attrib:
                cur[attr] = elem.attrib[attr]

        for child in list(elem):
            tag = child.tag.split("}")[-1]
            if tag == "text":
                t_style = dict(cur)
                for attr in TEXT_INHERIT_ATTRS:
                    if attr in child.attrib:
                        t_style[attr] = child.attrib[attr]

                base_x = parse_num(child.attrib.get("x"), 0.0)
                base_y = parse_num(child.attrib.get("y"), 0.0)
                transform = child.attrib.get("transform")
                tspans = [c for c in list(child) if c.tag.split("}")[-1] == "tspan"]

                replacement: ET.Element | None = None
                if not tspans:
                    txt = "".join(child.itertext())
                    if txt.strip():
                        font_info = registry.resolve(t_style.get("font-family", "Pretendard"), t_style.get("font-weight"))
                        d, _ = shape_text_to_svg_path(
                            text=txt,
                            font_path=Path(font_info["path"]),
                            font_size=parse_num(t_style.get("font-size"), 10.0),
                            x=base_x,
                            y=base_y,
                            text_anchor=t_style.get("text-anchor", "start"),
                            letter_spacing=parse_num(t_style.get("letter-spacing"), 0.0),
                        )
                        if d:
                            replacement = make_path_el(d, t_style, transform)
                            converted += 1
                else:
                    grp = ET.Element(f"{{{SVG_NS}}}g")
                    if "id" in child.attrib:
                        grp.set("id", child.attrib["id"])
                    if transform:
                        grp.set("transform", transform)

                    # Partition into SVG text chunks (each explicit x/y starts a new anchored chunk)
                    chunks: list[dict[str, Any]] = []
                    cur_chunk: dict[str, Any] = {
                        "x": base_x,
                        "y": base_y,
                        "anchor": t_style.get("text-anchor", "start"),
                        "runs": [],
                    }
                    if child.text and child.text.strip():
                        cur_chunk["runs"].append({"text": child.text, "dx": 0.0, "dy": 0.0, "style": dict(t_style)})

                    for sp in tspans:
                        sp_style = dict(t_style)
                        for attr in TEXT_INHERIT_ATTRS:
                            if attr in sp.attrib:
                                sp_style[attr] = sp.attrib[attr]
                        has_abs = ("x" in sp.attrib) or ("y" in sp.attrib)
                        if has_abs and cur_chunk["runs"]:
                            chunks.append(cur_chunk)
                            cur_chunk = {
                                "x": parse_num(sp.attrib.get("x"), cur_chunk["x"]),
                                "y": parse_num(sp.attrib.get("y"), cur_chunk["y"]),
                                "anchor": sp_style.get("text-anchor", "start"),
                                "runs": [],
                            }
                        elif has_abs:
                            cur_chunk["x"] = parse_num(sp.attrib.get("x"), cur_chunk["x"])
                            cur_chunk["y"] = parse_num(sp.attrib.get("y"), cur_chunk["y"])
                            cur_chunk["anchor"] = sp_style.get("text-anchor", "start")
                        sp_txt = "".join(sp.itertext())
                        if sp_txt.strip():
                            cur_chunk["runs"].append({
                                "text": sp_txt,
                                "dx": parse_num(sp.attrib.get("dx"), 0.0),
                                "dy": parse_num(sp.attrib.get("dy"), 0.0),
                                "style": sp_style,
                            })
                    if cur_chunk["runs"]:
                        chunks.append(cur_chunk)

                    for ch in chunks:
                        # Measure total chunk advance width first for accurate middle/end anchoring
                        measured: list[tuple[dict[str, Any], Path, float, float, float]] = []
                        total_w = 0.0
                        for run in ch["runs"]:
                            st = run["style"]
                            fi = registry.resolve(st.get("font-family", "Pretendard"), st.get("font-weight"))
                            fp = Path(fi["path"])
                            fs = parse_num(st.get("font-size"), 10.0)
                            ls = parse_num(st.get("letter-spacing"), 0.0)
                            _, adv = shape_text_to_svg_path(run["text"], fp, fs, 0.0, 0.0, "start", ls)
                            total_w += run["dx"] + adv
                            measured.append((run, fp, fs, ls, adv))

                        cx = ch["x"]
                        if ch["anchor"] == "middle":
                            cx -= total_w / 2.0
                        elif ch["anchor"] == "end":
                            cx -= total_w
                        cy = ch["y"]

                        for run, fp, fs, ls, adv in measured:
                            cx += run["dx"]
                            cy += run["dy"]
                            d, _ = shape_text_to_svg_path(run["text"], fp, fs, cx, cy, "start", ls)
                            if d:
                                grp.append(make_path_el(d, run["style"]))
                                converted += 1
                            cx += adv
                    if len(grp) > 0:
                        replacement = grp

                idx = list(elem).index(child)
                elem.remove(child)
                if replacement is not None:
                    elem.insert(idx, replacement)
            else:
                walk(child, cur)

        if elem.tag.split("}")[-1] == "g":
            for attr in ("font-family", "font-size", "font-weight", "text-anchor", "letter-spacing"):
                elem.attrib.pop(attr, None)

    walk(root, {})
    dst_svg.parent.mkdir(parents=True, exist_ok=True)
    tree.write(dst_svg, encoding="utf-8", xml_declaration=True)
    return converted


def parse_hex_to_rgb_float(hex_str: str) -> tuple[float, float, float]:
    h = hex_str.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6:
        raise ValueError(f"Invalid hex color: {hex_str!r}")
    return (int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0)


def convert_pdf_colors_cmyk(
    pdf_path: Path,
    width_mm: float,
    height_mm: float,
    cmyk_map: dict[str, list[float]] | None = None,
    k100_black: bool = False,
) -> dict[str, Any]:
    """Lock physical MediaBox/CropBox in pt and rewrite matched RGB ops into DeviceCMYK / K100 via pikepdf."""
    rules: list[tuple[tuple[float, float, float], tuple[float, float, float, float]]] = []
    if cmyk_map:
        for hex_k, cmyk in cmyk_map.items():
            rgb = parse_hex_to_rgb_float(hex_k)
            c, m, y, k = [float(v) for v in cmyk]
            if max(c, m, y, k) > 1.0:
                c, m, y, k = c / 100.0, m / 100.0, y / 100.0, k / 100.0
            rules.append((rgb, (c, m, y, k)))

    if k100_black and not any(max(rgb) < 0.01 for rgb, _ in rules):
        rules.append(((0.0, 0.0, 0.0), (0.0, 0.0, 0.0, 1.0)))

    def match_cmyk(r: float, g: float, b: float) -> tuple[float, float, float, float] | None:
        for (tr, tg, tb), cmyk in rules:
            if abs(r - tr) <= 0.012 and abs(g - tg) <= 0.012 and abs(b - tb) <= 0.012:
                return cmyk
        return None

    cmyk_rewrites = 0
    k100_rewrites = 0
    visited_streams: set[tuple[int, int]] = set()

    def rewrite_stream(stream_owner: Any) -> bytes | None:
        nonlocal cmyk_rewrites, k100_rewrites
        ops = pikepdf.parse_content_stream(stream_owner)
        changed = False
        new_ops: list[tuple[list[Any], pikepdf.Operator]] = []
        for operands, operator in ops:
            op = str(operator)
            if op in ("rg", "RG") and len(operands) == 3 and rules:
                r, g, b = float(operands[0]), float(operands[1]), float(operands[2])
                cmyk = match_cmyk(r, g, b)
                if cmyk is not None:
                    target_op = "k" if op == "rg" else "K"
                    new_ops.append(([pikepdf.Real(v) for v in cmyk], pikepdf.Operator(target_op)))
                    cmyk_rewrites += 1
                    if cmyk == (0.0, 0.0, 0.0, 1.0):
                        k100_rewrites += 1
                    changed = True
                    continue
            elif op in ("g", "G") and len(operands) == 1 and k100_black:
                gray = float(operands[0])
                if gray <= 0.012:
                    target_op = "k" if op == "g" else "K"
                    new_ops.append(
                        ([pikepdf.Real(0.0), pikepdf.Real(0.0), pikepdf.Real(0.0), pikepdf.Real(1.0)], pikepdf.Operator(target_op))
                    )
                    cmyk_rewrites += 1
                    k100_rewrites += 1
                    changed = True
                    continue
            new_ops.append((operands, operator))
        return pikepdf.unparse_content_stream(new_ops) if changed else None

    def walk_xobjects(resources: Any) -> tuple[int, int]:
        fonts = 0
        rasters = 0
        if not resources:
            return 0, 0
        if "/Font" in resources:
            fonts += len(resources["/Font"].keys())
        if "/XObject" in resources:
            xobjs = resources["/XObject"]
            for key in list(xobjs.keys()):
                xo = xobjs[key]
                subtype = str(xo.get("/Subtype", ""))
                if subtype == "/Image":
                    rasters += 1
                elif subtype == "/Form":
                    objgen = xo.objgen
                    if objgen not in visited_streams:
                        visited_streams.add(objgen)
                        if rules:
                            updated = rewrite_stream(xo)
                            if updated is not None:
                                xo.write(updated)
                        sub_f, sub_r = walk_xobjects(xo.get("/Resources"))
                        fonts += sub_f
                        rasters += sub_r
        return fonts, rasters

    with pikepdf.open(pdf_path, allow_overwriting_input=True) as pdf:
        page = pdf.pages[0]
        w_pt = width_mm * MM_TO_PT
        h_pt = height_mm * MM_TO_PT
        box = pikepdf.Array([0.0, 0.0, w_pt, h_pt])
        page.MediaBox = box
        page.CropBox = box

        if rules:
            updated_page = rewrite_stream(page)
            if updated_page is not None:
                page.Contents = pdf.make_stream(updated_page)

        font_count, raster_count = walk_xobjects(page.get("/Resources"))
        pdf.save(pdf_path)

    # Read back final verified MediaBox
    with pikepdf.open(pdf_path) as check_pdf:
        mb = [float(v) for v in check_pdf.pages[0].MediaBox]
        final_w_mm = (mb[2] - mb[0]) * PT_TO_MM
        final_h_mm = (mb[3] - mb[1]) * PT_TO_MM

    return {
        "width_mm": round(final_w_mm, 3),
        "height_mm": round(final_h_mm, 3),
        "embedded_fonts": font_count,
        "raster_xobjects": raster_count,
        "cmyk_rewrites": cmyk_rewrites,
        "k100_rewrites": k100_rewrites,
    }


def verify_editable_vs_outlined_mae(
    editable_svg: Path,
    outlined_svg: Path,
    width_mm: float,
    height_mm: float,
    fonts_manifest: Path | None,
    fonts_dir: Path | None,
) -> float:
    """Render both editable and outlined SVGs and compute RGB MAE (near 0 proves zero text shift)."""
    render_w = 1200
    render_h = max(120, int(round(render_w * (height_mm / width_mm))))
    with tempfile.TemporaryDirectory() as td:
        p1 = Path(td) / "ed.png"
        p2 = Path(td) / "out.png"
        render_svg_to_png(editable_svg, p1, render_w, render_h, fonts_manifest=fonts_manifest, fonts_dir=fonts_dir)
        render_svg_to_png(outlined_svg, p2, render_w, render_h)
        im1 = Image.open(p1).convert("RGB")
        im2 = Image.open(p2).convert("RGB")
        diff = ImageChops.difference(im1, im2)
        px = list(diff.get_flattened_data()) if hasattr(diff, "get_flattened_data") else list(diff.getdata())
        return sum((r + g + b) / 3.0 for r, g, b in px) / max(1, len(px))


def write_illustrator_guide(
    out_dir: Path,
    slug: str,
    width_mm: float,
    height_mm: float,
    dieline_layer: str,
    cmyk_used: bool,
) -> Path:
    guide = f"""====================================================================
Adobe Illustrator & Print Factory Handoff Guide ({slug})
====================================================================

1. Deliverables Summary
   - 01_{slug}_editable.svg (+ fonts/)
       Live <text> preserved with OS-matched font names.
       Install fonts inside fonts/ before opening in Illustrator to edit text.
   - 02_{slug}_layers_outlined.svg
       100% font-free vector paths (<text> = 0) with all Layer_* groups intact.
       Best file for opening in Illustrator and converting to multi-layer native .ai.
   - 03_{slug}_print_outlined.ai  (and .pdf)
       Factory print-ready file: '{dieline_layer}' stripped, 0 embedded fonts,
       exact physical size {width_mm:.2f}mm x {height_mm:.2f}mm locked.
   - 04_{slug}_dieline_outlined.ai (and .pdf)
       Same print-ready outlined vector file WITH dieline/fold guides retained.

2. Convert Layered SVG to Native Multi-Layer .ai in Illustrator (10 Seconds)
   1) Open 02_{slug}_layers_outlined.svg in Adobe Illustrator (File > Open).
   2) Verify Artboard size in Properties panel: W = {width_mm:.2f}mm, H = {height_mm:.2f}mm.
      (If an older Illustrator version scales SVG by 72/96 DPI, press Ctrl/Cmd+A and set W = {width_mm:.2f}mm.)
   3) Open Layers panel (F7 / Window > Layers).
   4) Select 'Layer 1' -> top-right menu (≡) -> 'Release to Layers (Sequence)' (레이어로 풀기 - 순서대로).
   5) Select the newly released sub-layers, drag them outside/above Layer 1, and delete empty Layer 1.
   6) File > Save As -> Adobe Illustrator (.ai).

3. Print Prepress Checklist Before Factory Release
   - Color Mode : {"DeviceCMYK + K100 black conversion applied via pikepdf." if cmyk_used else "RGB vector PDF-compatible .ai. Convert to CMYK or assign Pantone Solid Coated spot colors inside Illustrator/factory RIP."}
   - Barcode    : Verify real GS1 EAN-13 code (replace any sample barcode before mass print) and confirm K100 pure black on white box.
   - White Plate: For transparent/matte film (LDPE/OPP/PET/NY), confirm White Underprint Plate (0.1-0.2mm inward trap) with factory.
   - Bleed      : Confirm 3-5mm bleed & hidden '{dieline_layer}' on final plate output.
"""
    path = out_dir / "ILLUSTRATOR_GUIDE.txt"
    path.write_text(guide, encoding="utf-8")
    return path


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build dual Editable SVG + 100% Font-Free Outlined SVG/PDF/.ai deliverables with mm lock and optional CMYK/K100."
    )
    parser.add_argument("svg", type=Path, help="Input layered master SVG (with width/height in mm).")
    parser.add_argument("--out-dir", type=Path, required=True, help="Output deliverables directory.")
    parser.add_argument("--slug", required=True, help="Clean filename slug (e.g., safeon-pad-4050-100p).")
    parser.add_argument("--fonts-manifest", type=Path, default=None, help="Path to font_manifest.json from prepare_fonts.py.")
    parser.add_argument("--fonts-dir", type=Path, default=None, help="Fallback fonts directory if no manifest.")
    parser.add_argument("--dieline-layer", default="Layer_Dieline_Guides", help="Layer ID to strip for print-only .ai (default: Layer_Dieline_Guides).")
    parser.add_argument("--cmyk-map", type=Path, default=None, help="Optional JSON mapping '#RRGGBB': [C, M, Y, K] (0-1 or 0-100).")
    parser.add_argument("--k100-black", action="store_true", help="Force #000000 black fills/strokes to pure DeviceCMYK K100 (0 0 0 1).")
    parser.add_argument("--no-ai", action="store_true", help="Skip PDF/.ai export and emit only editable + outlined SVGs.")
    parser.add_argument("--skip-mae", action="store_true", help="Skip editable-vs-outlined pixel MAE render check.")
    parser.add_argument("--json", action="store_true", help="Print JSON summary.")
    args = parser.parse_args()

    dims = parse_svg_dimensions(args.svg)
    w_mm = dims["width_mm"]
    h_mm = dims["height_mm"]
    if not w_mm or not h_mm:
        raise SystemExit("SVG root must define physical width/height (mm) or viewBox.")

    args.out_dir.mkdir(parents=True, exist_ok=True)
    registry = FontRegistry(manifest_path=args.fonts_manifest, fonts_dir=args.fonts_dir)

    editable_svg = args.out_dir / f"01_{args.slug}_editable.svg"
    outlined_layers_svg = args.out_dir / f"02_{args.slug}_layers_outlined.svg"
    print_outlined_svg = args.out_dir / f"_tmp_{args.slug}_print_outlined.svg"
    print_pdf = args.out_dir / f"03_{args.slug}_print_outlined.pdf"
    print_ai = args.out_dir / f"03_{args.slug}_print_outlined.ai"
    dieline_pdf = args.out_dir / f"04_{args.slug}_dieline_outlined.pdf"
    dieline_ai = args.out_dir / f"04_{args.slug}_dieline_outlined.ai"

    # 1. Editable SVG (live <text> with exact OS font family names)
    build_editable_svg(args.svg, editable_svg, registry)

    # 2. Outlined layered SVG (100% <path>, zero <text>, full Layer_* groups)
    n_outlined = convert_svg_text_to_outlines(args.svg, outlined_layers_svg, registry, strip_layer_id=None)
    rem_text = outlined_layers_svg.read_text(encoding="utf-8").count("<text")
    if rem_text != 0:
        raise RuntimeError(f"Expected 0 <text> tags after outlining, found {rem_text}")

    # Copy used fonts alongside 01_editable.svg for zero-friction Illustrator editing
    copied_fonts: list[str] = []
    if registry.used_files:
        out_fonts = args.out_dir / "fonts"
        out_fonts.mkdir(parents=True, exist_ok=True)
        for fp in sorted(registry.used_files):
            if fp.is_file():
                dst_f = out_fonts / fp.name
                if not dst_f.exists():
                    shutil.copyfile(fp, dst_f)
                copied_fonts.append(fp.name)

    cmyk_map = json.loads(args.cmyk_map.read_text(encoding="utf-8")) if args.cmyk_map else None
    print_meta: dict[str, Any] | None = None
    dieline_meta: dict[str, Any] | None = None

    # 3 & 4. Print-only and Dieline PDF/.ai exports
    if not args.no_ai:
        convert_svg_text_to_outlines(args.svg, print_outlined_svg, registry, strip_layer_id=args.dieline_layer)
        try:
            render_svg_to_pdf(print_outlined_svg, print_pdf, w_mm, h_mm)
            print_meta = convert_pdf_colors_cmyk(print_pdf, w_mm, h_mm, cmyk_map=cmyk_map, k100_black=args.k100_black)
            shutil.copyfile(print_pdf, print_ai)

            render_svg_to_pdf(outlined_layers_svg, dieline_pdf, w_mm, h_mm)
            dieline_meta = convert_pdf_colors_cmyk(dieline_pdf, w_mm, h_mm, cmyk_map=cmyk_map, k100_black=args.k100_black)
            shutil.copyfile(dieline_pdf, dieline_ai)
        finally:
            print_outlined_svg.unlink(missing_ok=True)

    mae: float | None = None
    if not args.skip_mae:
        mae = round(
            verify_editable_vs_outlined_mae(
                editable_svg, outlined_layers_svg, w_mm, h_mm, args.fonts_manifest, args.fonts_dir
            ),
            4,
        )

    guide_path = write_illustrator_guide(
        args.out_dir, args.slug, w_mm, h_mm, args.dieline_layer, bool(cmyk_map or args.k100_black)
    )

    summary = {
        "slug": args.slug,
        "physical_mm": [round(w_mm, 3), round(h_mm, 3)],
        "outlined_text_nodes": n_outlined,
        "remaining_text_tags": rem_text,
        "editable_vs_outlined_mae": mae,
        "bundled_fonts": copied_fonts,
        "files": {
            "editable_svg": str(editable_svg),
            "layers_outlined_svg": str(outlined_layers_svg),
            "print_outlined_ai": str(print_ai) if not args.no_ai else None,
            "dieline_outlined_ai": str(dieline_ai) if not args.no_ai else None,
            "guide": str(guide_path),
        },
        "print_ai_meta": print_meta,
        "dieline_ai_meta": dieline_meta,
    }
    if args.json:
        print(json.dumps(summary, indent=2, ensure_ascii=False))
    else:
        print(f"Exported {args.slug} ({w_mm:.2f}mm x {h_mm:.2f}mm) | outlined={n_outlined} <text> -> <path> (remaining=0)")
        if mae is not None:
            print(f"Editable vs Outlined pixel MAE: {mae:.4f} / 255")
        if print_meta:
            print(
                f"Print .ai: {print_meta['width_mm']:.2f}x{print_meta['height_mm']:.2f}mm | "
                f"fonts={print_meta['embedded_fonts']} | rasters={print_meta['raster_xobjects']} | "
                f"cmyk_ops={print_meta['cmyk_rewrites']} (k100={print_meta['k100_rewrites']})"
            )
        print(f"Deliverables folder: {args.out_dir}")


if __name__ == "__main__":
    main()
