#!/usr/bin/env python3
"""Render an SVG component and build a 4-panel pixel-comparison QA sheet against a reference image."""

from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from _browser_util import render_svg_to_png  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def next_versioned_path(path: Path) -> Path:
    """Prevent viewer cache collisions by auto-incrementing _v1, _v2, ... filenames."""
    stem = re.sub(r"_v\d+$", "", path.stem)
    suffix = path.suffix or ".png"
    v = 1
    while True:
        cand = path.with_name(f"{stem}_v{v}{suffix}")
        if not cand.exists():
            return cand
        v += 1


def compute_metrics(ref: Image.Image, ren: Image.Image, tol: int = 18) -> tuple[float, float, Image.Image]:
    """Compute RGB MAE (0..255), within-tolerance pixel match %, and 4x amplified diff heatmap."""
    diff = ImageChops.difference(ref, ren)
    pixels = list(diff.get_flattened_data()) if hasattr(diff, "get_flattened_data") else list(diff.getdata())
    n = max(1, len(pixels))
    total_err = 0.0
    matched = 0
    heat_data: list[tuple[int, int, int]] = []
    for r, g, b in pixels:
        e = (r + g + b) / 3.0
        total_err += e
        if e <= tol:
            matched += 1
        amp = min(255, int(e * 4.0))
        heat_data.append((amp, min(255, int(amp * 0.35)), max(0, 40 - amp // 4)))

    heat = Image.new("RGB", ref.size)
    heat.putdata(heat_data)
    return total_err / n, (matched / n) * 100.0, heat


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build a 4-panel pixel comparison sheet (Ref | SVG | 50% Overlay | 4x Diff Heatmap) with MAE."
    )
    parser.add_argument("--ref", type=Path, required=True, help="Reference concept crop image (PNG/JPG).")
    parser.add_argument("--svg", type=Path, required=True, help="SVG file to render and compare.")
    parser.add_argument("--out", type=Path, required=True, help="Output 4-panel comparison PNG path.")
    parser.add_argument("--viewbox", default=None, help="Optional SVG viewBox override 'x y w h' for sub-panel zoom.")
    parser.add_argument("--bg", default="#FFFFFF", help="Background color for SVG render (default: #FFFFFF).")
    parser.add_argument("--alpha", type=float, default=0.50, help="Overlay blend alpha (default: 0.50).")
    parser.add_argument("--max-panel-w", type=int, default=640, help="Max width per panel in sheet (default: 640).")
    parser.add_argument("--fonts-manifest", type=Path, default=None, help="Optional font_manifest.json.")
    parser.add_argument("--fonts-dir", type=Path, default=None, help="Optional local fonts directory.")
    parser.add_argument(
        "--auto-version",
        action="store_true",
        help="Auto-increment output filename (_v1, _v2, ...) to defeat image viewer caching.",
    )
    parser.add_argument("--json", action="store_true", help="Print structured JSON summary.")
    args = parser.parse_args()

    out_path = next_versioned_path(args.out) if args.auto_version else args.out
    out_path.parent.mkdir(parents=True, exist_ok=True)

    with Image.open(args.ref) as raw_ref:
        ref_raw = raw_ref.convert("RGB")
    rw, rh = ref_raw.size
    if rw > args.max_panel_w:
        scale = args.max_panel_w / float(rw)
        pw = args.max_panel_w
        ph = max(64, int(round(rh * scale)))
    else:
        pw, ph = rw, rh
    ref_img = ref_raw.resize((pw, ph), Image.Resampling.LANCZOS)

    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tf:
        tmp_png = Path(tf.name)
    try:
        render_svg_to_png(
            svg_path=args.svg,
            png_path=tmp_png,
            width_px=pw,
            height_px=ph,
            viewbox=args.viewbox,
            bg=args.bg,
            fonts_manifest=args.fonts_manifest,
            fonts_dir=args.fonts_dir,
        )
        with Image.open(tmp_png) as raw_ren:
            ren_img = raw_ren.convert("RGB").resize((pw, ph), Image.Resampling.LANCZOS)
    finally:
        tmp_png.unlink(missing_ok=True)

    overlay = Image.blend(ref_img, ren_img, alpha=args.alpha)
    mae, match_pct, heatmap = compute_metrics(ref_img, ren_img)

    pad = 16
    header_h = 44
    sheet_w = pad * 5 + pw * 4
    sheet_h = header_h + ph + pad * 2
    sheet = Image.new("RGB", (sheet_w, sheet_h), (24, 24, 28))
    draw = ImageDraw.Draw(sheet)

    panels = [
        ("1. Reference Crop", ref_img),
        ("2. SVG Render", ren_img),
        (f"3. {int(args.alpha * 100)}% Overlay", overlay),
        (f"4. Diff 4x (MAE {mae:.2f} | Match {match_pct:.1f}%)", heatmap),
    ]
    for idx, (label, panel_img) in enumerate(panels):
        x = pad + idx * (pw + pad)
        draw.text((x, 14), label, fill=(240, 240, 244))
        sheet.paste(panel_img, (x, header_h))

    sheet.save(out_path)
    result = {
        "out_path": str(out_path),
        "panel_size": [pw, ph],
        "mae": round(mae, 3),
        "match_pct_tol18": round(match_pct, 2),
    }
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(
            f"Saved 4-panel comparison -> {out_path} | "
            f"MAE={mae:.3f}/255 | Match(<=18)={match_pct:.1f}%"
        )


if __name__ == "__main__":
    main()
