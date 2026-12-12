#!/usr/bin/env python3
"""8-Point Automated Illustrator Compatibility & Print Prepress Preflight Gate + Spec Sheet Generator."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

import pikepdf
from PIL import Image, ImageDraw, ImageFont

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from _browser_util import (  # noqa: E402
    PT_TO_MM,
    inspect_svg_dom_geometry,
    parse_svg_dimensions,
)

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

DUMMY_BARCODES = ("880970123456", "000000000000", "123456789012", "880000000000")
PLACEHOLDER_PATTERNS = ("[확인 필요]", "[확인필요]", "TODO", "TBD", "DUMMY")
HEX_RE = re.compile(r"#[0-9a-fA-F]{6}\b")


def parse_num(raw: str | None) -> float | None:
    if not raw:
        return None
    m = re.match(r"^\s*([+-]?\d+(?:\.\d+)?)", raw.strip())
    return float(m.group(1)) if m else None


def is_light_color(hex_color: str) -> bool:
    h = hex_color.lstrip("#")
    if len(h) != 6:
        return False
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return (0.299 * r + 0.587 * g + 0.114 * b) >= 210


def inspect_ai_pdf(ai_path: Path) -> dict[str, Any]:
    with pikepdf.open(ai_path) as pdf:
        page = pdf.pages[0]
        mb = [float(v) for v in page.MediaBox]
        w_mm = (mb[2] - mb[0]) * PT_TO_MM
        h_mm = (mb[3] - mb[1]) * PT_TO_MM

        fonts = 0
        rasters: list[dict[str, Any]] = []
        visited: set[tuple[int, int]] = set()
        cmyk_ops = 0
        rgb_ops = 0

        def count_ops(stream_owner: Any) -> None:
            nonlocal cmyk_ops, rgb_ops
            try:
                for _, op in pikepdf.parse_content_stream(stream_owner):
                    s = str(op)
                    if s in ("k", "K"):
                        cmyk_ops += 1
                    elif s in ("rg", "RG"):
                        rgb_ops += 1
            except Exception:
                pass

        def walk_res(res: Any) -> None:
            nonlocal fonts
            if not res:
                return
            if "/Font" in res:
                fonts += len(res["/Font"].keys())
            if "/XObject" in res:
                for k in list(res["/XObject"].keys()):
                    xo = res["/XObject"][k]
                    st = str(xo.get("/Subtype", ""))
                    if st == "/Image":
                        rasters.append({
                            "name": str(k),
                            "width_px": int(xo.get("/Width", 0)),
                            "height_px": int(xo.get("/Height", 0)),
                        })
                    elif st == "/Form":
                        if xo.objgen not in visited:
                            visited.add(xo.objgen)
                            count_ops(xo)
                            walk_res(xo.get("/Resources"))

        count_ops(page)
        walk_res(page.get("/Resources"))

        return {
            "width_mm": round(w_mm, 3),
            "height_mm": round(h_mm, 3),
            "embedded_fonts": fonts,
            "raster_xobjects": rasters,
            "cmyk_ops": cmyk_ops,
            "rgb_ops": rgb_ops,
        }


def load_korean_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """Load an installed Korean TrueType font (Windows Malgun Gothic / macOS Apple SD Gothic Neo)."""
    candidates: list[Path] = []
    local_env = SCRIPT_DIR.parent.parent.parent.parent / ".local_env.json"
    if local_env.is_file():
        try:
            prof = json.loads(local_env.read_text(encoding="utf-8"))
            if prof.get("korean_font_path"):
                candidates.append(Path(prof["korean_font_path"]))
        except Exception:
            pass
    if sys.platform == "win32":
        win_fonts = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
        candidates.extend([win_fonts / "malgun.ttf", win_fonts / "malgunbd.ttf", win_fonts / "NanumGothic.ttf"])
    elif sys.platform == "darwin":
        candidates.extend([
            Path("/System/Library/Fonts/AppleSDGothicNeo.ttc"),
            Path("/System/Library/Fonts/Supplemental/AppleGothic.ttf"),
        ])
    else:
        candidates.extend([
            Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"),
            Path("/usr/share/fonts/truetype/nanum/NanumGothic.ttf"),
        ])
    for fp in candidates:
        if fp.is_file():
            try:
                return ImageFont.truetype(str(fp), size=size)
            except Exception:
                continue
    return ImageFont.load_default()


def render_spec_sheet(
    out_png: Path,
    title: str,
    width_mm: float,
    height_mm: float,
    palette: list[str],
    cmyk_map: dict[str, list[float]] | None,
    blockers: list[str],
    warnings: list[str],
    passed: list[str],
) -> None:
    w = 1280
    swatch_rows = max(1, (len(palette) + 5) // 6)
    h = 360 + swatch_rows * 114 + (len(blockers) + len(warnings) + len(passed)) * 30 + 80
    img = Image.new("RGB", (w, max(640, h)), (248, 248, 250))
    draw = ImageDraw.Draw(img)

    font_title = load_korean_font(20)
    font_sub = load_korean_font(14)
    font_sec = load_korean_font(16)
    font_body = load_korean_font(13)

    # Header bar (plain Korean + clear status badge)
    status_color = (185, 28, 28) if blockers else ((180, 105, 10) if warnings else (22, 128, 60))
    status_text = "출고 전 확인 필요" if blockers else ("주의 항목 확인" if warnings else "인쇄 검수 통과")
    draw.rectangle([0, 0, w, 90], fill=(24, 24, 28))
    draw.text((32, 18), f"인쇄 사양서 및 최종 검수표  |  {title}", fill=(255, 255, 255), font=font_title)
    draw.text((32, 52), f"실물 크기: {width_mm:.2f}mm x {height_mm:.2f}mm   |   사용 색상 수: {len(palette)}색", fill=(195, 200, 210), font=font_sub)
    draw.rectangle([w - 230, 22, w - 32, 66], fill=status_color)
    draw.text((w - 210, 35), status_text, fill=(255, 255, 255), font=font_sec)

    y = 114
    draw.text((32, y), "1. 사용 색상표 (Hex / 인쇄용 CMYK)", fill=(30, 30, 36), font=font_sec)
    y += 32
    for idx, hx in enumerate(palette[:18]):
        col = idx % 6
        row = idx // 6
        sx = 32 + col * 204
        sy = y + row * 106
        rgb = (int(hx[1:3], 16), int(hx[3:5], 16), int(hx[5:7], 16))
        draw.rectangle([sx, sy, sx + 188, sy + 52], fill=rgb, outline=(180, 180, 185), width=1)
        draw.text((sx + 2, sy + 58), hx.upper(), fill=(25, 25, 30), font=font_body)
        if cmyk_map and hx.upper() in {k.upper(): v for k, v in cmyk_map.items()}:
            cm = {k.upper(): v for k, v in cmyk_map.items()}[hx.upper()]
            vals = [int(round(v * 100)) if max(cm) <= 1.0 else int(round(v)) for v in cm]
            cmyk_str = f"C{vals[0]} M{vals[1]} Y{vals[2]} K{vals[3]}"
        else:
            cmyk_str = "인쇄소/일러스트 CMYK 확인"
        draw.text((sx + 2, sy + 78), cmyk_str, fill=(95, 100, 110), font=font_body)

    y += swatch_rows * 106 + 26
    draw.text((32, y), "2. 8단계 인쇄 사전 점검 결과", fill=(30, 30, 36), font=font_sec)
    y += 32

    for b in blockers:
        draw.rectangle([32, y - 3, w - 32, y + 23], fill=(254, 226, 226))
        draw.text((40, y + 2), f"[필수 수정] {b}", fill=(153, 27, 27), font=font_body)
        y += 30
    for wn in warnings:
        draw.rectangle([32, y - 3, w - 32, y + 23], fill=(254, 243, 199))
        draw.text((40, y + 2), f"[주의 확인] {wn}", fill=(146, 64, 14), font=font_body)
        y += 30
    for ok in passed:
        draw.text((40, y + 2), f"[통과]      {ok}", fill=(22, 101, 52), font=font_body)
        y += 26

    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run 8-point Illustrator & Print Prepress Preflight audit.")
    parser.add_argument("--editable-svg", type=Path, required=True, help="Path to 01_*_editable.svg.")
    parser.add_argument("--outlined-svg", type=Path, required=True, help="Path to 02_*_layers_outlined.svg.")
    parser.add_argument("--ai", type=Path, default=None, help="Optional path to 03_*_print_outlined.ai (or .pdf).")
    parser.add_argument("--mode", choices=("pure-vector", "hybrid"), default="pure-vector", help="Artwork mode (default: pure-vector).")
    parser.add_argument("--fonts-manifest", type=Path, default=None, help="Optional font_manifest.json for live DOM getBBox check.")
    parser.add_argument("--cmyk-map", type=Path, default=None, help="Optional cmyk_map.json for print spec sheet.")
    parser.add_argument("--zones", type=Path, default=None, help="Optional JSON of danger zones [{name,x,y,w,h,buffer_mm}].")
    parser.add_argument("--spec-sheet", type=Path, default=None, help="Optional output PNG for 05_print_spec_sheet.png.")
    parser.add_argument("--simple", action="store_true", help="Lightweight mode for stickers/badges/drafts (downgrades factory-only checks to soft notes).")
    parser.add_argument("--json", action="store_true", help="Print JSON report.")
    args = parser.parse_args()

    blockers: list[str] = []
    warnings: list[str] = []
    passed: list[str] = []

    ed_text = args.editable_svg.read_text(encoding="utf-8")
    out_text = args.outlined_svg.read_text(encoding="utf-8")
    ed_dims = parse_svg_dimensions(args.editable_svg)
    out_dims = parse_svg_dimensions(args.outlined_svg)
    w_mm = out_dims["width_mm"] or 0.0
    h_mm = out_dims["height_mm"] or 0.0

    # Gate 1: Physical mm dimensions
    if not out_dims["has_mm_units"]:
        warnings.append("Outlined SVG root width/height does not explicitly use 'mm' units (72/96 DPI risk in Illustrator).")
    else:
        passed.append(f"SVG declares explicit physical mm dimensions ({w_mm:.2f}mm x {h_mm:.2f}mm).")

    ai_meta: dict[str, Any] | None = None
    if args.ai and args.ai.is_file():
        ai_meta = inspect_ai_pdf(args.ai)
        dw = abs(ai_meta["width_mm"] - w_mm)
        dh = abs(ai_meta["height_mm"] - h_mm)
        if dw > 0.05 or dh > 0.05:
            blockers.append(
                f"Physical mm mismatch: SVG={w_mm:.2f}x{h_mm:.2f}mm vs .ai={ai_meta['width_mm']:.2f}x{ai_meta['height_mm']:.2f}mm"
            )
        else:
            passed.append(f"Physical .ai MediaBox locked to {ai_meta['width_mm']:.2f}mm x {ai_meta['height_mm']:.2f}mm (delta <= 0.05mm).")

    # Gate 2: Zero fonts on outlined deliverables
    rem_text = out_text.count("<text")
    if rem_text > 0:
        blockers.append(f"Outlined SVG still contains {rem_text} live <text> tag(s).")
    else:
        passed.append("Outlined SVG contains 0 live <text> tags (100% vector paths).")

    if ai_meta is not None:
        if ai_meta["embedded_fonts"] > 0:
            blockers.append(f".ai file still embeds {ai_meta['embedded_fonts']} font resource(s) (Missing Font risk at factory).")
        else:
            passed.append(".ai file verified with embedded_fonts = 0.")

    # Gate 3: Illustrator-hostile syntax + live Chromium DOM getBBox check
    hostile_hits: list[str] = []
    for pat, label in (
        ("<foreignObject", "<foreignObject>"),
        ("var(--", "CSS var(--...)"),
        ("rgba(", "rgba(...)"),
        ("<filter", "SVG <filter>"),
        ("drop-shadow(", "CSS drop-shadow()"),
        ("<script", "<script>"),
    ):
        if pat in out_text or pat in ed_text:
            hostile_hits.append(label)
    if hostile_hits:
        warnings.append(f"Illustrator-hostile SVG patterns detected: {', '.join(hostile_hits)}.")
    else:
        passed.append("Zero Illustrator-hostile syntax (<foreignObject>, var(), rgba(), filter, script).")

    dom_info = inspect_svg_dom_geometry(args.editable_svg, fonts_manifest=args.fonts_manifest)
    if dom_info.get("ok"):
        if dom_info.get("overflow"):
            warnings.append(f"{len(dom_info['overflow'])} text box(es) extend outside viewBox.")
        if dom_info.get("textOverlaps"):
            warnings.append(f"{len(dom_info['textOverlaps'])} overlapping <text> pair(s) detected by live getBBox().")
        if not dom_info.get("overflow") and not dom_info.get("textOverlaps"):
            passed.append("Live Chromium getBBox() verified zero viewBox text overflow and zero text overlaps.")

    # Gate 4: Raster / DPI gate
    if ai_meta is not None:
        rasters = ai_meta["raster_xobjects"]
        if args.mode == "pure-vector":
            if rasters:
                blockers.append(f"Pure-vector mode violated: {len(rasters)} raster image(s) embedded in .ai.")
            else:
                passed.append("Pure-vector mode verified: raster_xobjects = 0.")
        else:
            if rasters:
                passed.append(f"Hybrid mode: {len(rasters)} embedded image(s) present (verify >= 300 DPI at physical print size).")
            else:
                passed.append("Hybrid mode: 0 raster images embedded.")

    # Gate 5: Min print typography & stroke width
    ed_tree = ET.parse(args.editable_svg)
    ed_root = ed_tree.getroot()
    small_dark = 0
    small_knockout = 0
    thin_strokes = 0
    for el in ed_root.iter():
        tag = el.tag.split("}")[-1]
        if tag == "text":
            fs_mm = parse_num(el.attrib.get("font-size"))
            if fs_mm is not None:
                fs_pt = fs_mm * 72.0 / 25.4
                fill = el.attrib.get("fill", "#000000")
                if is_light_color(fill) and fs_pt < 7.8:
                    small_knockout += 1
                elif fs_pt < 5.8:
                    small_dark += 1
        sw = parse_num(el.attrib.get("stroke-width"))
        if sw is not None and 0 < sw < 0.2:
            thin_strokes += 1

    if small_dark:
        warnings.append(f"{small_dark} dark <text> element(s) below 6pt print floor.")
    if small_knockout:
        warnings.append(f"{small_knockout} light/white knockout <text> element(s) below 8pt gravure floor.")
    if thin_strokes:
        warnings.append(f"{thin_strokes} stroked element(s) thinner than 0.20mm hairline floor.")
    if not (small_dark or small_knockout or thin_strokes):
        passed.append("Typography (>=6pt dark / >=8pt knockout) and stroke widths (>=0.20mm) meet print floors.")

    # Gate 6: Optional danger zones clearance
    if args.zones and args.zones.is_file() and dom_info.get("ok"):
        zones = json.loads(args.zones.read_text(encoding="utf-8"))
        zone_hits: list[str] = []
        for z in zones:
            buf = float(z.get("buffer_mm", 5.0))
            zx0, zy0 = float(z["x"]) - buf, float(z["y"]) - buf
            zx1, zy1 = float(z["x"]) + float(z["w"]) + buf, float(z["y"]) + float(z["h"]) + buf
            for tb in dom_info.get("textBoxes", []):
                if tb["x"] < zx1 and tb["x"] + tb["w"] > zx0 and tb["y"] < zy1 and tb["y"] + tb["h"] > zy0:
                    zone_hits.append(f"'{tb['text']}' near {z['name']}")
        if zone_hits:
            warnings.append(f"Danger-zone clearance hits ({len(zone_hits)}): {', '.join(zone_hits[:4])}.")
        else:
            passed.append(f"All text boxes clear of {len(zones)} configured fold/seal/handle danger zone(s).")

    # Gate 7: Unresolved placeholders & dummy barcodes (softened in --simple draft/sticker mode)
    for pat in PLACEHOLDER_PATTERNS:
        if pat in ed_text:
            target_list = warnings if args.simple else blockers
            target_list.append(f"Unresolved placeholder '{pat}' still exists in editable SVG copy.")
    if 'data-sample-barcode="true"' in ed_text or any(bc in ed_text for bc in DUMMY_BARCODES):
        target_list = warnings if args.simple else blockers
        target_list.append("Temporary/sample EAN-13 barcode detected — replace with real GS1 barcode if retail scanning is needed.")
    else:
        passed.append("Zero unresolved placeholders and zero sample/dummy barcodes detected.")

    # Gate 8: Palette extraction & CMYK check
    palette = sorted({h.upper() for h in HEX_RE.findall(out_text)})
    if ai_meta is not None:
        if ai_meta["cmyk_ops"] > 0 and ai_meta["rgb_ops"] == 0:
            passed.append(f"100% DeviceCMYK PDF color stream ({ai_meta['cmyk_ops']} CMYK ops, 0 RGB ops).")
        elif ai_meta["cmyk_ops"] > 0:
            warnings.append(
                f"Mixed color spaces in .ai ({ai_meta['cmyk_ops']} CMYK ops, {ai_meta['rgb_ops']} RGB ops). "
                "Add unmapped swatches to cmyk_map.json or convert in Illustrator."
            )
        else:
            warnings.append("PDF/.ai uses DeviceRGB color space (convert to CMYK/Pantone spot colors at factory/Illustrator).")

    cmyk_map = json.loads(args.cmyk_map.read_text(encoding="utf-8")) if args.cmyk_map and args.cmyk_map.is_file() else None
    if args.spec_sheet:
        render_spec_sheet(
            out_png=args.spec_sheet,
            title=args.outlined_svg.stem,
            width_mm=w_mm,
            height_mm=h_mm,
            palette=palette,
            cmyk_map=cmyk_map,
            blockers=blockers,
            warnings=warnings,
            passed=passed,
        )

    report = {
        "status": "BLOCKED" if blockers else ("WARN" if warnings else "PASS"),
        "physical_mm": [round(w_mm, 3), round(h_mm, 3)],
        "palette": palette,
        "ai_meta": ai_meta,
        "blockers": blockers,
        "warnings": warnings,
        "passed": passed,
        "spec_sheet": str(args.spec_sheet) if args.spec_sheet else None,
    }
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(f"Preflight Status: {report['status']} | {w_mm:.2f}x{h_mm:.2f}mm | {len(palette)} colors")
        for b in blockers:
            print(f"  [BLOCKER] {b}")
        for wn in warnings:
            print(f"  [WARN]    {wn}")
        for ok in passed:
            print(f"  [PASS]    {ok}")
        if args.spec_sheet:
            print(f"Saved Print Spec Sheet -> {args.spec_sheet}")

    sys.exit(2 if blockers else 0)


if __name__ == "__main__":
    main()
