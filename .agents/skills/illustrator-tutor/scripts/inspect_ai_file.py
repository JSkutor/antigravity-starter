#!/usr/bin/env python3
"""
inspect_ai_file.py — Beginner-Friendly Adobe Illustrator (.ai) & Vector (.svg) Inspector.

Analyzes a real .ai (PDF-compatible) or .svg file using starter-kit core packages only
(stdlib xml.etree.ElementTree + pypdf) and outputs dimensions (mm), color mode hints,
live text / embedded fonts, raster images, layer groups, and practical editing advice.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

PT_TO_MM = 25.4 / 72.0
PX96_TO_MM = 25.4 / 96.0


def parse_length_mm(val: str | None) -> float | None:
    if not val:
        return None
    m = re.match(r"^\s*([+-]?(?:\d+\.?\d*|\.\d+))\s*([a-z%]*)\s*$", val, re.IGNORECASE)
    if not m:
        return None
    num = float(m.group(1))
    unit = m.group(2).lower()
    if unit == "mm":
        return num
    if unit == "cm":
        return num * 10.0
    if unit == "in":
        return num * 25.4
    if unit == "pt":
        return num * PT_TO_MM
    if unit in {"px", ""}:
        return num * PX96_TO_MM
    return None


def inspect_svg(path: Path) -> dict[str, Any]:
    raw = path.read_text(encoding="utf-8", errors="replace")
    root = ET.fromstring(raw)
    w_attr = root.attrib.get("width")
    h_attr = root.attrib.get("height")
    vb = root.attrib.get("viewBox", "")

    w_mm = parse_length_mm(w_attr)
    h_mm = parse_length_mm(h_attr)
    if (w_mm is None or h_mm is None) and vb:
        nums = [float(x) for x in re.findall(r"[+-]?(?:\d+\.?\d*|\.\d+)", vb)]
        if len(nums) == 4:
            w_mm = w_mm if w_mm is not None else nums[2] * PX96_TO_MM
            h_mm = h_mm if h_mm is not None else nums[3] * PX96_TO_MM

    top_layers: list[str] = []
    for child in root:
        tag = child.tag.split("}")[-1]
        if tag == "g":
            gid = child.attrib.get("id") or "(unnamed group)"
            top_layers.append(gid)

    text_nodes = 0
    font_families: set[str] = set()
    image_nodes = 0
    path_nodes = 0
    for elem in root.iter():
        tag = elem.tag.split("}")[-1]
        if tag == "text":
            text_nodes += 1
        elif tag == "image":
            image_nodes += 1
        elif tag in {"path", "rect", "circle", "ellipse", "polygon", "polyline", "line"}:
            path_nodes += 1
        ff = elem.attrib.get("font-family")
        if ff:
            font_families.add(ff)

    notes: list[str] = []
    if top_layers:
        notes.append(
            f"Found {len(top_layers)} top-level SVG groups. In Illustrator, open Layers (F7) -> select Layer 1 -> "
            "panel menu -> 'Release to Layers (Sequence)' to promote them to real top-level layers."
        )
    if text_nodes > 0:
        notes.append(
            f"Contains {text_nodes} live editable <text> element(s). Install matching fonts before editing, "
            "and press Ctrl+Shift+O (Create Outlines) on a copy before sending to print."
        )
    else:
        notes.append("All typography is already outlined (0 live <text> nodes) — safe against missing fonts.")
    if image_nodes > 0:
        notes.append(f"Contains {image_nodes} embedded/linked raster <image> element(s); verify >= 300 ppi for print.")

    return {
        "file": str(path.resolve()),
        "format": "SVG",
        "size_bytes": path.stat().st_size,
        "width_attr": w_attr,
        "height_attr": h_attr,
        "viewBox": vb,
        "width_mm": round(w_mm, 2) if w_mm is not None else None,
        "height_mm": round(h_mm, 2) if h_mm is not None else None,
        "artboards_or_pages": 1,
        "top_level_layers": top_layers,
        "vector_primitives": path_nodes,
        "live_text_count": text_nodes,
        "fonts": sorted(font_families),
        "raster_images": image_nodes,
        "beginner_notes": notes,
    }


def inspect_ai_or_pdf(path: Path) -> dict[str, Any]:
    from pypdf import PdfReader

    try:
        reader = PdfReader(str(path))
    except Exception as exc:
        return {
            "file": str(path.resolve()),
            "format": path.suffix.upper().lstrip("."),
            "pdf_compatible": False,
            "error": (
                f"Could not parse PDF stream ({exc}). This .ai file was likely saved WITHOUT "
                "'Create PDF Compatible File'. Open it directly in Adobe Illustrator and re-save with "
                "'Create PDF Compatible File' checked."
            ),
        }

    artboards: list[dict[str, Any]] = []
    fonts: set[str] = set()
    color_spaces: set[str] = set()
    raster_images = 0

    for idx, page in enumerate(reader.pages, start=1):
        box = page.mediabox
        w_pt = float(box.width)
        h_pt = float(box.height)
        artboards.append({
            "page": idx,
            "width_mm": round(w_pt * PT_TO_MM, 2),
            "height_mm": round(h_pt * PT_TO_MM, 2),
            "width_pt": round(w_pt, 2),
            "height_pt": round(h_pt, 2),
        })

        res = page.get("/Resources")
        if res and hasattr(res, "get_object"):
            res = res.get_object()
        if isinstance(res, dict):
            font_dict = res.get("/Font")
            if font_dict and hasattr(font_dict, "get_object"):
                font_dict = font_dict.get_object()
            if isinstance(font_dict, dict):
                for _, fref in font_dict.items():
                    fobj = fref.get_object() if hasattr(fref, "get_object") else fref
                    if isinstance(fobj, dict) and "/BaseFont" in fobj:
                        fonts.add(str(fobj["/BaseFont"]).lstrip("/"))

            cs_dict = res.get("/ColorSpace")
            if cs_dict and hasattr(cs_dict, "get_object"):
                cs_dict = cs_dict.get_object()
            if isinstance(cs_dict, dict):
                for _, csref in cs_dict.items():
                    csobj = csref.get_object() if hasattr(csref, "get_object") else csref
                    color_spaces.add(str(csobj)[:40])

            xobj = res.get("/XObject")
            if xobj and hasattr(xobj, "get_object"):
                xobj = xobj.get_object()
            if isinstance(xobj, dict):
                for _, xref in xobj.items():
                    x = xref.get_object() if hasattr(xref, "get_object") else xref
                    if isinstance(x, dict) and str(x.get("/Subtype")) == "/Image":
                        raster_images += 1

    # Detect Optional Content Groups (PDF layers) if present
    layers: list[str] = []
    root_obj = reader.trailer.get("/Root")
    if root_obj and hasattr(root_obj, "get_object"):
        root_obj = root_obj.get_object()
    if isinstance(root_obj, dict) and "/OCProperties" in root_obj:
        ocp = root_obj["/OCProperties"].get_object()
        ocgs = ocp.get("/OCGs", [])
        if hasattr(ocgs, "get_object"):
            ocgs = ocgs.get_object()
        for ocg_ref in ocgs:
            ocg = ocg_ref.get_object() if hasattr(ocg_ref, "get_object") else ocg_ref
            if isinstance(ocg, dict) and "/Name" in ocg:
                layers.append(str(ocg["/Name"]))

    # Quick color mode heuristic from raw content stream operators
    has_cmyk = False
    has_rgb = False
    for page in reader.pages[:3]:
        try:
            data = page.get_contents()
            raw_bytes = data.get_data() if data is not None else b""
            if re.search(rb"\b(?:k|K)\b", raw_bytes) or b"DeviceCMYK" in raw_bytes:
                has_cmyk = True
            if re.search(rb"\b(?:rg|RG)\b", raw_bytes) or b"DeviceRGB" in raw_bytes:
                has_rgb = True
        except Exception:
            pass

    color_hint = "CMYK + RGB mixed" if (has_cmyk and has_rgb) else ("CMYK" if has_cmyk else ("RGB" if has_rgb else "Unknown"))

    notes: list[str] = []
    if fonts:
        notes.append(
            f"Found {len(fonts)} live embedded font(s) ({', '.join(sorted(fonts)[:5])}). "
            "Before sending to print, save an editable copy and run Ctrl+Shift+O (Type > Create Outlines)."
        )
    else:
        notes.append("Zero embedded fonts detected — all typography is safely outlined (print-ready against missing fonts).")
    if color_hint != "CMYK":
        notes.append(f"Color stream hint: {color_hint}. If this file is for print, check File > Document Color Mode > CMYK Color.")
    if raster_images > 0:
        notes.append(f"Contains {raster_images} raster image XObject(s). Check Window > Links for Effective PPI >= 300 before print.")

    return {
        "file": str(path.resolve()),
        "format": path.suffix.upper().lstrip("."),
        "pdf_compatible": True,
        "size_bytes": path.stat().st_size,
        "artboards_or_pages": len(artboards),
        "artboards": artboards,
        "color_mode_hint": color_hint,
        "top_level_layers": layers,
        "fonts": sorted(fonts),
        "raster_images": raster_images,
        "beginner_notes": notes,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Inspect an Adobe Illustrator (.ai/.pdf) or .svg file and summarize dimensions, fonts, images, and layers."
    )
    parser.add_argument("file", type=Path, help="Path to .ai, .pdf, or .svg file.")
    parser.add_argument("--json", action="store_true", help="Output structured JSON.")
    args = parser.parse_args()

    target = args.file
    if not target.is_file():
        print(f"Error: File not found: {target}", file=sys.stderr)
        sys.exit(1)

    ext = target.suffix.lower()
    if ext == ".svg":
        report = inspect_svg(target)
    elif ext in {".ai", ".pdf"}:
        report = inspect_ai_or_pdf(target)
    else:
        print(f"Error: Unsupported file extension '{ext}'. Supported: .ai, .pdf, .svg", file=sys.stderr)
        sys.exit(1)

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return

    print(f"Illustrator File Inspector — {target.name}")
    print("-" * 64)
    if report.get("error"):
        print(f"Error: {report['error']}")
        sys.exit(1)
    print(f"Format    : {report['format']} ({report['size_bytes']:,} bytes)")
    if report["format"] == "SVG":
        print(f"Size (mm) : {report['width_mm']} x {report['height_mm']} mm (viewBox: {report['viewBox']})")
        print(f"Vectors   : {report['vector_primitives']} primitive(s)")
        print(f"Live Text : {report['live_text_count']} node(s)")
    else:
        print(f"Pages     : {report['artboards_or_pages']}")
        for ab in report.get("artboards", []):
            print(f"  - Artboard {ab['page']}: {ab['width_mm']} x {ab['height_mm']} mm ({ab['width_pt']} x {ab['height_pt']} pt)")
        print(f"Color Hint: {report['color_mode_hint']}")
    print(f"Fonts     : {len(report['fonts'])} ({', '.join(report['fonts'][:6]) if report['fonts'] else 'none / all outlined'})")
    print(f"Images    : {report['raster_images']} raster image(s)")
    layers = report.get("top_level_layers", [])
    print(f"Layers    : {len(layers)} ({', '.join(layers[:8]) if layers else 'not listed in PDF/SVG root'})")
    if report.get("beginner_notes"):
        print("\nBeginner Diagnosis & Next Steps:")
        for note in report["beginner_notes"]:
            print(f"  - {note}")


if __name__ == "__main__":
    main()
