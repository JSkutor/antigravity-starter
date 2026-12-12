#!/usr/bin/env python3
"""
image_post.py — Agency-Grade Photo Pixel Post-Production CLI (Windows & macOS).

Uses core Pillow only (zero extra dependencies) with installed Korean TrueType fonts:
  multi-resize  Export 1 image into Coupang/SmartStore/Instagram/Reels/YouTube channel sizes
  overlay       Composite crisp Korean headlines, badges, scrim gradients, and logo watermarks
  grade         Adjust brightness, contrast, saturation, sharpness, and warm/cool tone
  grid          Create clean Before/After or multi-SKU option comparison sheets with captions
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

SCRIPT_DIR = Path(__file__).resolve().parent
WORKSPACE_ROOT = SCRIPT_DIR.parent.parent.parent.parent

CHANNEL_PRESETS: dict[str, tuple[int, int, str]] = {
    "1:1": (1000, 1000, "1x1_thumbnail"),
    "3:4": (1000, 1333, "3x4_detail"),
    "4:5": (1080, 1350, "4x5_insta"),
    "9:16": (1080, 1920, "9x16_reels"),
    "16:9": (1920, 1080, "16x9_banner"),
}


def parse_hex_rgb(hex_color: str, fallback: tuple[int, int, int] = (250, 245, 238)) -> tuple[int, int, int]:
    h = (hex_color or "").strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6:
        return fallback
    try:
        return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    except ValueError:
        return fallback


def load_korean_font(size: int, explicit_path: str | None = None, bold: bool = True) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates: list[tuple[Path, int]] = []
    if explicit_path:
        candidates.append((Path(explicit_path).expanduser(), 0))

    local_env = WORKSPACE_ROOT / ".local_env.json"
    if local_env.is_file():
        try:
            prof = json.loads(local_env.read_text(encoding="utf-8"))
            if prof.get("korean_font_path"):
                fp = Path(prof["korean_font_path"])
                if bold and sys.platform == "win32" and fp.name.lower() == "malgun.ttf":
                    bd = fp.with_name("malgunbd.ttf")
                    if bd.is_file():
                        candidates.append((bd, 0))
                if bold and sys.platform == "darwin" and fp.name.lower() == "applesdgothicneo.ttc":
                    candidates.append((fp, 6))
                candidates.append((fp, 0))
        except Exception:
            pass

    if sys.platform == "win32":
        wf = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
        order = ["malgunbd.ttf", "malgun.ttf", "NanumGothicBold.ttf", "NanumGothic.ttf"] if bold else ["malgun.ttf", "malgunbd.ttf"]
        for name in order:
            candidates.append((wf / name, 0))
    elif sys.platform == "darwin":
        ttc = Path("/System/Library/Fonts/AppleSDGothicNeo.ttc")
        candidates.append((ttc, 6 if bold else 0))
        candidates.append((ttc, 0))
        candidates.append((Path("/System/Library/Fonts/Supplemental/AppleGothic.ttf"), 0))
    else:
        candidates.append((Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"), 0))
        candidates.append((Path("/usr/share/fonts/truetype/nanum/NanumGothicBold.ttf"), 0))

    for fp, face_idx in candidates:
        if fp.is_file():
            try:
                return ImageFont.truetype(str(fp), size=size, index=face_idx)
            except Exception:
                try:
                    return ImageFont.truetype(str(fp), size=size)
                except Exception:
                    continue
    return ImageFont.load_default()


def save_crisp(img: Image.Image, out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    ext = out_path.suffix.lower()
    if ext in {".jpg", ".jpeg"}:
        img.convert("RGB").save(out_path, format="JPEG", quality=94, subsampling=0, optimize=True)
    elif ext == ".webp":
        img.convert("RGBA").save(out_path, format="WEBP", quality=92, method=6)
    else:
        img.save(out_path, format="PNG", optimize=True)


def fit_to_size(src: Image.Image, tw: int, th: int, mode: str, bg_rgb: tuple[int, int, int]) -> Image.Image:
    if mode == "fit-blur":
        bg = ImageOps.fit(src.convert("RGB"), (tw, th), method=Image.Resampling.LANCZOS)
        bg = bg.filter(ImageFilter.GaussianBlur(radius=max(16, int(min(tw, th) * 0.035))))
        fg = ImageOps.contain(src.convert("RGBA"), (tw, th), method=Image.Resampling.LANCZOS)
        canvas = bg.convert("RGBA")
        canvas.alpha_composite(fg, ((tw - fg.width) // 2, (th - fg.height) // 2))
        return canvas.convert("RGB")
    if mode == "fit-color":
        canvas = Image.new("RGBA", (tw, th), (*bg_rgb, 255))
        fg = ImageOps.contain(src.convert("RGBA"), (tw, th), method=Image.Resampling.LANCZOS)
        canvas.alpha_composite(fg, ((tw - fg.width) // 2, (th - fg.height) // 2))
        return canvas.convert("RGB")
    # Default: smart-crop (slightly top-weighted so subjects/heads/tops stay cleanly framed)
    return ImageOps.fit(src.convert("RGB"), (tw, th), method=Image.Resampling.LANCZOS, centering=(0.5, 0.45))


def cmd_multi_resize(args: argparse.Namespace) -> int:
    with Image.open(args.image) as raw:
        src = ImageOps.exif_transpose(raw).convert("RGBA")

    bg_rgb = parse_hex_rgb(args.bg, (250, 245, 238))
    ext = ".png" if args.format == "png" else ".jpg"
    stem = args.image.stem
    args.out_dir.mkdir(parents=True, exist_ok=True)

    saved: list[str] = []
    for raw_key in [k.strip() for k in args.presets.split(",") if k.strip()]:
        if raw_key in CHANNEL_PRESETS:
            tw, th, tag = CHANNEL_PRESETS[raw_key]
        elif "x" in raw_key.lower():
            p = raw_key.lower().split("x")
            tw, th = int(p[0]), int(p[1])
            tag = f"{tw}x{th}"
        else:
            raise ValueError(f"Unknown preset '{raw_key}'. Use 1:1,3:4,4:5,9:16,16:9 or WxH.")
        out_img = fit_to_size(src, tw, th, args.mode, bg_rgb)
        out_file = args.out_dir / f"{stem}_{tag}{ext}"
        save_crisp(out_img, out_file)
        saved.append(f"{out_file} ({tw}x{th})")

    print(f"Exported {len(saved)} channel image(s):")
    for s in saved:
        print(f"  - {s}")
    return 0


def cmd_overlay(args: argparse.Namespace) -> int:
    with Image.open(args.image) as raw:
        canvas = ImageOps.exif_transpose(raw).convert("RGBA")

    w, h = canvas.size
    plan = json.loads(args.plan.read_text(encoding="utf-8"))
    font_path = plan.get("font_path")

    # 1. Optional directional readability gradient scrim
    scrim = plan.get("scrim")
    if scrim:
        pos = str(scrim.get("position", "top")).lower()
        hr = float(scrim.get("height_ratio", 0.40))
        max_op = float(scrim.get("max_opacity", 0.50))
        rgb = parse_hex_rgb(str(scrim.get("color", "#1E1916")), (30, 25, 22))
        band_h = max(1, int(h * hr))
        grad = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        gdraw = ImageDraw.Draw(grad)
        for i in range(band_h):
            t = 1.0 - (i / float(band_h))
            alpha = int((t ** 1.4) * max_op * 255)
            y = i if pos == "top" else (h - 1 - i)
            gdraw.line([(0, y), (w, y)], fill=(*rgb, alpha))
        canvas = Image.alpha_composite(canvas, grad)

    draw = ImageDraw.Draw(canvas)

    # 2. Optional rounded pill badges
    for b in plan.get("badges") or []:
        txt = str(b.get("text", "")).strip()
        if not txt:
            continue
        fsize = max(14, int(round(w * float(b.get("font_scale", 0.028)))))
        font = load_korean_font(fsize, explicit_path=font_path, bold=True)
        bb = draw.textbbox((0, 0), txt, font=font)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        px, py = int(fsize * 0.85), int(fsize * 0.42)
        cx = int(w * float(b.get("x_ratio", 0.5)))
        cy = int(h * float(b.get("y_ratio", 0.08)))
        bg_rgb = parse_hex_rgb(str(b.get("bg_color", "#F37021")), (243, 112, 33))
        tx_rgb = parse_hex_rgb(str(b.get("text_color", "#FFFFFF")), (255, 255, 255))
        draw.rounded_rectangle(
            [cx - tw // 2 - px, cy - th // 2 - py, cx + tw // 2 + px, cy + th // 2 + py],
            radius=(th + py * 2) // 2,
            fill=(*bg_rgb, 245),
        )
        draw.text((cx - tw // 2 - bb[0], cy - th // 2 - bb[1]), txt, font=font, fill=(*tx_rgb, 255))

    # 3. Headlines & body texts (with soft blurred drop shadow for agency readability)
    shadow_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow_layer)
    text_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    tdraw = ImageDraw.Draw(text_layer)
    has_shadow = False

    for t in plan.get("texts") or []:
        raw_txt = str(t.get("text", "")).strip()
        if not raw_txt:
            continue
        fsize = max(16, int(round(w * float(t.get("font_scale", 0.055)))))
        font = load_korean_font(fsize, explicit_path=t.get("font_path", font_path), bold=bool(t.get("bold", True)))
        color = parse_hex_rgb(str(t.get("color", "#FFFFFF")), (255, 255, 255))
        align = str(t.get("align", "center")).lower()
        shadow = bool(t.get("shadow", True))
        anchor_x = int(w * float(t.get("x_ratio", 0.5)))
        cur_y = int(h * float(t.get("y_ratio", 0.16)))
        line_gap = int(fsize * 0.38)

        for ln in raw_txt.splitlines():
            ln = ln.strip()
            if not ln:
                cur_y += int(fsize * 0.5)
                continue
            bb = tdraw.textbbox((0, 0), ln, font=font)
            lw, lh = bb[2] - bb[0], max(bb[3] - bb[1], int(fsize * 0.90))
            if align == "left":
                lx = anchor_x - bb[0]
            elif align == "right":
                lx = anchor_x - lw - bb[0]
            else:
                lx = anchor_x - lw // 2 - bb[0]
            ly = cur_y - bb[1]
            if shadow:
                has_shadow = True
                sdraw.text((lx, ly + max(3, fsize // 18)), ln, font=font, fill=(0, 0, 0, 125))
            tdraw.text((lx, ly), ln, font=font, fill=(*color, 255))
            cur_y += lh + line_gap

    if has_shadow:
        shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(radius=6))
        canvas = Image.alpha_composite(canvas, shadow_layer)
    canvas = Image.alpha_composite(canvas, text_layer)

    # 4. Optional logo watermark
    logo = plan.get("logo")
    if logo and logo.get("path"):
        lp = Path(str(logo["path"])).expanduser()
        if lp.is_file():
            with Image.open(lp) as raw_logo:
                lg = raw_logo.convert("RGBA")
                tw = max(32, int(round(w * float(logo.get("width_ratio", 0.18)))))
                th = max(16, int(round(lg.height * (tw / max(1, lg.width)))))
                lg = lg.resize((tw, th), Image.Resampling.LANCZOS)
                op = float(logo.get("opacity", 0.95))
                if op < 1.0:
                    lg.putalpha(lg.getchannel("A").point(lambda v: int(v * op)))
                margin = int(w * 0.045)
                corner = str(logo.get("corner", "bottom-right")).lower()
                if corner == "top-left":
                    lx, ly = margin, margin
                elif corner == "top-right":
                    lx, ly = w - margin - tw, margin
                elif corner == "bottom-left":
                    lx, ly = margin, h - margin - th
                else:
                    lx, ly = w - margin - tw, h - margin - th
                canvas.alpha_composite(lg, (lx, ly))

    save_crisp(canvas, args.out)
    print(f"Saved overlay image -> {args.out} ({w}x{h}, {args.out.stat().st_size:,} bytes)")
    return 0


def cmd_grade(args: argparse.Namespace) -> int:
    with Image.open(args.image) as raw:
        img = ImageOps.exif_transpose(raw).convert("RGB")

    if args.brightness != 1.0:
        img = ImageEnhance.Brightness(img).enhance(args.brightness)
    if args.contrast != 1.0:
        img = ImageEnhance.Contrast(img).enhance(args.contrast)
    if args.saturation != 1.0:
        img = ImageEnhance.Color(img).enhance(args.saturation)
    if args.warmth != 0.0:
        r, g, b = img.split()
        shift = max(-0.25, min(0.25, args.warmth))
        r = r.point(lambda v: max(0, min(255, int(v * (1.0 + shift)))))
        b = b.point(lambda v: max(0, min(255, int(v * (1.0 - shift)))))
        img = Image.merge("RGB", (r, g, b))
    if args.sharpness != 1.0:
        img = ImageEnhance.Sharpness(img).enhance(args.sharpness)

    save_crisp(img, args.out)
    print(f"Saved graded image -> {args.out} ({img.size[0]}x{img.size[1]}, {args.out.stat().st_size:,} bytes)")
    return 0


def cmd_grid(args: argparse.Namespace) -> int:
    paths = [Path(p) for p in args.images]
    labels = [s.strip() for s in args.labels.split(",")] if args.labels else []
    cols = max(1, min(len(paths), int(args.cols)))
    rows = (len(paths) + cols - 1) // cols

    cell_w = int(args.cell_size)
    cell_h = int(args.cell_size)
    pad = 24
    cap_h = 54 if labels else 0
    bg_rgb = parse_hex_rgb(args.bg, (250, 245, 238))
    ink_rgb = parse_hex_rgb(args.text_color, (54, 36, 25))

    total_w = pad * (cols + 1) + cols * cell_w
    total_h = pad * (rows + 1) + rows * (cell_h + cap_h)
    sheet = Image.new("RGB", (total_w, total_h), bg_rgb)
    draw = ImageDraw.Draw(sheet)
    font = load_korean_font(22, bold=True)

    for idx, p in enumerate(paths):
        r, c = divmod(idx, cols)
        x = pad + c * (cell_w + pad)
        y = pad + r * (cell_h + cap_h + pad)
        with Image.open(p) as raw:
            tile = ImageOps.fit(ImageOps.exif_transpose(raw).convert("RGB"), (cell_w, cell_h), method=Image.Resampling.LANCZOS)
        sheet.paste(tile, (x, y))
        if idx < len(labels) and labels[idx]:
            bb = draw.textbbox((0, 0), labels[idx], font=font)
            tw = bb[2] - bb[0]
            draw.text((x + (cell_w - tw) // 2 - bb[0], y + cell_h + 14 - bb[1]), labels[idx], font=font, fill=ink_rgb)

    save_crisp(sheet, args.out)
    print(f"Saved comparison grid -> {args.out} ({total_w}x{total_h}, {len(paths)} tiles)")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Agency-grade photo pixel post-production CLI (multi-resize, Korean overlay, grade, SKU grid)."
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_mr = sub.add_parser("multi-resize", help="Resize 1 photo into multiple SNS/e-commerce channel presets.")
    p_mr.add_argument("image", type=Path, help="Input photo path.")
    p_mr.add_argument("--out-dir", type=Path, required=True, help="Output directory.")
    p_mr.add_argument("--presets", default="1:1,3:4,4:5,9:16,16:9", help="Comma-separated presets or WxH.")
    p_mr.add_argument("--mode", choices=["smart-crop", "fit-blur", "fit-color"], default="smart-crop")
    p_mr.add_argument("--bg", default="#FAF5EE", help="Background hex for fit-color mode.")
    p_mr.add_argument("--format", choices=["jpg", "png"], default="jpg")
    p_mr.set_defaults(func=cmd_multi_resize)

    p_ov = sub.add_parser("overlay", help="Composite Korean headlines, badges, scrim, and logo onto a photo.")
    p_ov.add_argument("image", type=Path, help="Input photo path.")
    p_ov.add_argument("--plan", type=Path, required=True, help="UTF-8 JSON overlay plan.")
    p_ov.add_argument("--out", type=Path, required=True, help="Output image path (.jpg/.png/.webp).")
    p_ov.set_defaults(func=cmd_overlay)

    p_gr = sub.add_parser("grade", help="Adjust exposure, contrast, saturation, warmth, and sharpness.")
    p_gr.add_argument("image", type=Path, help="Input photo path.")
    p_gr.add_argument("--out", type=Path, required=True, help="Output image path.")
    p_gr.add_argument("--brightness", type=float, default=1.0)
    p_gr.add_argument("--contrast", type=float, default=1.0)
    p_gr.add_argument("--saturation", type=float, default=1.0)
    p_gr.add_argument("--sharpness", type=float, default=1.0)
    p_gr.add_argument("--warmth", type=float, default=0.0, help="Warm (+0.03..+0.12) or cool (-0.03..-0.12).")
    p_gr.set_defaults(func=cmd_grade)

    p_gd = sub.add_parser("grid", help="Combine multiple images into a clean labeled grid/comparison card.")
    p_gd.add_argument("images", nargs="+", help="Ordered input images.")
    p_gd.add_argument("--out", type=Path, required=True, help="Output grid image path.")
    p_gd.add_argument("--cols", type=int, default=2, help="Number of columns (default: 2).")
    p_gd.add_argument("--cell-size", type=int, default=540, help="Square cell pixel size (default: 540).")
    p_gd.add_argument("--labels", default="", help="Comma-separated Korean captions per tile.")
    p_gd.add_argument("--bg", default="#FAF5EE", help="Canvas background hex.")
    p_gd.add_argument("--text-color", default="#362419", help="Caption ink hex.")
    p_gd.set_defaults(func=cmd_grid)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
