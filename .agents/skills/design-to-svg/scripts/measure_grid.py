#!/usr/bin/env python3
"""Crop a reference concept image to exact physical mm proportions and overlay a 10mm/50mm measurement grid."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def auto_detect_subject_bbox(img: Image.Image, white_threshold: int = 242) -> tuple[int, int, int, int]:
    """Find tight bounding box of non-white artwork."""
    rgb = img.convert("RGB")
    w, h = rgb.size
    px = rgb.load()
    xs: list[int] = []
    ys: list[int] = []
    step_x = max(1, w // 400)
    step_y = max(1, h // 400)
    for y in range(0, h, step_y):
        for x in range(0, w, step_x):
            r, g, b = px[x, y]
            if not (r >= white_threshold and g >= white_threshold and b >= white_threshold):
                xs.append(x)
                ys.append(y)
    if not xs or not ys:
        return (0, 0, w, h)
    return (max(0, min(xs) - 2), max(0, min(ys) - 2), min(w, max(xs) + 3), min(h, max(ys) + 3))


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate a cropped reference PNG and a 10mm/50mm physical coordinate measurement grid PNG."
    )
    parser.add_argument("image", type=Path, help="Input concept/reference image (PNG/JPG/WEBP).")
    parser.add_argument("--width-mm", type=float, required=True, help="Physical width of the target panel in mm.")
    parser.add_argument("--height-mm", type=float, required=True, help="Physical height of the target panel in mm.")
    parser.add_argument("--out-dir", type=Path, required=True, help="Output directory for crop + grid PNGs.")
    parser.add_argument("--prefix", default="ref", help="Output filename prefix (default: ref).")
    parser.add_argument(
        "--crop",
        default=None,
        help="Optional explicit pixel crop 'x0,y0,x1,y1'. If omitted and --auto-crop is set, trims white margins.",
    )
    parser.add_argument("--auto-crop", action="store_true", help="Auto-trim white border margins before scaling.")
    parser.add_argument("--origin-x-mm", type=float, default=0.0, help="X-axis mm label offset on full dieline.")
    parser.add_argument("--origin-y-mm", type=float, default=0.0, help="Y-axis mm label offset on full dieline.")
    parser.add_argument("--px-per-mm", type=float, default=4.0, help="Output resolution in pixels per mm (default: 4.0).")
    parser.add_argument("--minor-mm", type=float, default=10.0, help="Minor grid spacing in mm (default: 10).")
    parser.add_argument("--major-mm", type=float, default=50.0, help="Major grid spacing in mm (default: 50).")
    args = parser.parse_args()

    img = Image.open(args.image).convert("RGB")
    if args.crop:
        x0, y0, x1, y1 = [int(v.strip()) for v in args.crop.split(",")]
        cropped = img.crop((x0, y0, x1, y1))
    elif args.auto_crop:
        box = auto_detect_subject_bbox(img)
        cropped = img.crop(box)
        print(f"Auto-cropped white margins -> pixel box {box}")
    else:
        cropped = img

    out_w = max(100, int(round(args.width_mm * args.px_per_mm)))
    out_h = max(100, int(round(args.height_mm * args.px_per_mm)))
    norm = cropped.resize((out_w, out_h), Image.Resampling.LANCZOS)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    crop_path = args.out_dir / f"{args.prefix}_crop_{int(args.width_mm)}x{int(args.height_mm)}mm.png"
    grid_path = args.out_dir / f"{args.prefix}_grid_{int(args.width_mm)}x{int(args.height_mm)}mm.png"
    norm.save(crop_path)

    grid_img = norm.copy()
    draw = ImageDraw.Draw(grid_img)

    # Vertical mm grid lines
    mm = 0.0
    while mm <= args.width_mm + 0.01:
        x = int(round(mm * args.px_per_mm))
        is_major = abs(mm % args.major_mm) < 0.01 or abs(args.major_mm - (mm % args.major_mm)) < 0.01
        color = (230, 0, 75) if is_major else (0, 175, 225)
        width = 2 if is_major else 1
        draw.line([(x, 0), (x, out_h)], fill=color, width=width)
        if is_major or int(round(mm)) % int(max(1, args.minor_mm * 2)) == 0:
            label = f"{int(round(args.origin_x_mm + mm))}"
            draw.rectangle([x + 2, 2, x + 32, 16], fill=(255, 255, 255))
            draw.text((x + 4, 3), label, fill=(20, 40, 110))
        mm += args.minor_mm

    # Horizontal mm grid lines
    mm = 0.0
    while mm <= args.height_mm + 0.01:
        y = int(round(mm * args.px_per_mm))
        is_major = abs(mm % args.major_mm) < 0.01 or abs(args.major_mm - (mm % args.major_mm)) < 0.01
        color = (230, 0, 75) if is_major else (0, 175, 225)
        width = 2 if is_major else 1
        draw.line([(0, y), (out_w, y)], fill=color, width=width)
        if is_major or int(round(mm)) % int(max(1, args.minor_mm * 2)) == 0:
            label = f"{int(round(args.origin_y_mm + mm))}"
            draw.rectangle([2, y + 2, 34, y + 16], fill=(255, 255, 255))
            draw.text((4, y + 3), label, fill=(20, 40, 110))
        mm += args.minor_mm

    grid_img.save(grid_path)
    print(f"Normalized crop ({out_w}x{out_h}px, {args.width_mm}x{args.height_mm}mm) -> {crop_path}")
    print(f"Measurement grid (minor={args.minor_mm}mm, major={args.major_mm}mm) -> {grid_path}")


if __name__ == "__main__":
    main()
