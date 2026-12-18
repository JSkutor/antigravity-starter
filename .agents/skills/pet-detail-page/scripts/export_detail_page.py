#!/usr/bin/env python3
"""
Pet Detail Page — 3x Supersampled High-DPI Renderer & Safe-Boundary Auto-Slicer

Captures an HTML/CSS/SVG detail page via headless Playwright Chromium at 3x (or 2x–4x)
deviceScaleFactor in GPU-safe vertical chunks (avoiding Chromium's tall-canvas blanking
limit), then slices cleanly along `[data-cut-after]` section boundaries (with automatic
blank-row fallback for oversized sections) and exports:
  - Marketplace-safe slices (1000px or 860px wide, Lanczos downsampled from 3x)
    using 4:4:4 chroma subsampling (`subsampling=0`) JPG q94 and/or lossless PNG
  - Optional 2x Retina ultra-HD slices (2000px or 1720px wide)
  - Optional single stitched full-master image
  - Automatic 375px mobile legibility QA contact sheet for visual verification
"""

import argparse
import io
import json
import socket
import sys
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from PIL import Image

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

# Keep each Playwright capture chunk well below Chromium's ~16,384px texture ceiling
MAX_CAPTURE_CHUNK_DEVICE_PX = 10800


def start_static_server(project_dir: Path) -> tuple[ThreadingHTTPServer, int]:
    """Start a quiet localhost HTTP server serving project_dir on an ephemeral port."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        port = int(s.getsockname()[1])

    class QuietHandler(SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(project_dir), **kwargs)

        def log_message(self, format: str, *args) -> None:
            pass

    server = ThreadingHTTPServer(("127.0.0.1", port), QuietHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, port


def find_safe_blank_row(img: Image.Image, target_y: int, search_radius: int) -> int:
    """Find the most uniform horizontal pixel row near target_y to avoid cutting through text/photos."""
    rgb = img.convert("RGB")
    w, h = rgb.size
    lo = max(16, target_y - search_radius)
    hi = min(h - 16, target_y + search_radius)
    if lo >= hi:
        return max(1, min(h - 1, target_y))

    pixels = rgb.load()
    step_x = max(1, w // 120)
    best_y = target_y
    best_score = float("inf")

    for y in range(lo, hi, 2):
        r0, g0, b0 = pixels[0, y]
        diff_sum = 0.0
        samples = 0
        for x in range(0, w, step_x):
            r, g, b = pixels[x, y]
            diff_sum += abs(r - r0) + abs(g - g0) + abs(b - b0)
            samples += 1
        uniformity = diff_sum / max(1, samples)
        # Prefer uniform rows closer to target_y
        distance_penalty = abs(y - target_y) * 0.015
        score = uniformity + distance_penalty
        if score < best_score:
            best_score = score
            best_y = y
            if uniformity < 1.5 and abs(y - target_y) < 40:
                break
    return best_y


def plan_css_slices(boundaries: list[int], total_h: int, max_slice_h: int) -> list[tuple[int, int]]:
    """Group consecutive section boundaries into slices <= max_slice_h whenever possible."""
    clean_bounds = sorted({b for b in boundaries if 0 < b < total_h})
    clean_bounds.append(total_h)

    slices: list[tuple[int, int]] = []
    start = 0
    for idx, b in enumerate(clean_bounds):
        next_b = clean_bounds[idx + 1] if idx + 1 < len(clean_bounds) else None
        cur_len = b - start
        if cur_len >= max_slice_h:
            slices.append((start, b))
            start = b
        elif next_b is not None and (next_b - start) > max_slice_h:
            slices.append((start, b))
            start = b
    if start < total_h:
        slices.append((start, total_h))
    return slices


def capture_canvas_band(page, width: int, y_start: int, height: int, scale: int) -> Image.Image:
    """Capture a vertical band [y_start, y_start + height) at `scale` DPI without exceeding GPU limits."""
    max_chunk_css = max(600, MAX_CAPTURE_CHUNK_DEVICE_PX // scale)
    chunks: list[Image.Image] = []
    cursor = y_start
    end_y = y_start + height

    while cursor < end_y:
        chunk_h = min(max_chunk_css, end_y - cursor)
        page.set_viewport_size({"width": width, "height": chunk_h})
        page.evaluate(f"window.scrollTo(0, {cursor})")
        page.wait_for_timeout(120)
        actual_scroll = page.evaluate("Math.round(window.scrollY)")
        offset_in_view = cursor - actual_scroll
        raw = page.screenshot(
            type="png",
            clip={"x": 0, "y": offset_in_view, "width": width, "height": chunk_h},
            animations="disabled",
        )
        chunks.append(Image.open(io.BytesIO(raw)).convert("RGB"))
        cursor += chunk_h

    if len(chunks) == 1:
        return chunks[0]

    total_px_w = chunks[0].width
    total_px_h = sum(c.height for c in chunks)
    stitched = Image.new("RGB", (total_px_w, total_px_h), (255, 255, 255))
    y_px = 0
    for c in chunks:
        stitched.paste(c, (0, y_px))
        y_px += c.height
    return stitched


def save_image_file(img: Image.Image, dest: Path, fmt: str, jpg_quality: int) -> dict[str, Any]:
    """Save image with 4:4:4 chroma subsampling for JPG or optimized lossless PNG."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    if fmt == "jpg":
        img.convert("RGB").save(
            dest,
            format="JPEG",
            quality=jpg_quality,
            subsampling=0,  # 4:4:4 full chroma prevents red/orange Hangul bleeding
            optimize=True,
        )
    else:
        img.convert("RGB").save(dest, format="PNG", optimize=True)
    return {
        "file": dest.name,
        "path": str(dest),
        "width": img.width,
        "height": img.height,
        "bytes": dest.stat().st_size,
    }


def resize_to_width(img: Image.Image, target_width: int) -> Image.Image:
    if img.width == target_width:
        return img
    ratio = target_width / img.width
    target_height = max(1, round(img.height * ratio))
    return img.resize((target_width, target_height), Image.Resampling.LANCZOS)


def build_mobile_qa_sheet(slices_1x: list[Image.Image], dest: Path) -> None:
    """Create a 375px-wide tiled mobile readability QA preview (up to 4 columns) for visual inspection."""
    mobile_w = 375
    scaled = [resize_to_width(im, mobile_w) for im in slices_1x]
    total_h = sum(im.height for im in scaled)
    strip = Image.new("RGB", (mobile_w, total_h), (255, 255, 255))
    y = 0
    for im in scaled:
        strip.paste(im, (0, y))
        y += im.height

    # Tile into columns of ~1800px height so the agent can read text legibly via read_file
    col_h = 1800
    cols = max(1, (total_h + col_h - 1) // col_h)
    pad = 16
    sheet_w = cols * mobile_w + (cols + 1) * pad
    sheet_h = min(total_h, col_h) + 2 * pad
    sheet = Image.new("RGB", (sheet_w, sheet_h), (24, 26, 30))
    for i in range(cols):
        top = i * col_h
        bottom = min(total_h, top + col_h)
        crop = strip.crop((0, top, mobile_w, bottom))
        sheet.paste(crop, (pad + i * (mobile_w + pad), pad))
    sheet.save(dest, format="PNG", optimize=True)


def launch_chromium(playwright):
    """Launch headless Chromium with deterministic CPU Skia rasterization (zero macOS 3x GPU tile wrapping)."""
    last_err = None
    safe_args = ["--disable-gpu", "--disable-gpu-compositing"]
    for kwargs in (
        {"headless": True, "args": safe_args},
        {"headless": True, "channel": "chrome", "args": safe_args},
        {"headless": True, "channel": "msedge", "args": safe_args},
    ):
        try:
            return playwright.chromium.launch(**kwargs)
        except Exception as exc:
            last_err = exc
            continue
    raise RuntimeError(
        "Could not launch Chromium, Chrome, or Edge. Run `uv run playwright install chromium`."
    ) from last_err


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Render a pet detail page HTML project at 3x supersampling and slice into crisp marketplace-ready images."
    )
    parser.add_argument("project_dir", help="Path to detail page project folder containing index.html")
    parser.add_argument("--width", type=int, default=1000, choices=[860, 1000], help="CSS canvas width (default: 1000)")
    parser.add_argument("--scale", type=int, default=3, choices=[2, 3, 4], help="Supersampling scale factor (default: 3)")
    parser.add_argument("--max-slice-height", type=int, default=2400, help="Max slice height in CSS px (default: 2400)")
    parser.add_argument("--format", choices=["jpg", "png", "both"], default="jpg", help="Export image format (default: jpg 4:4:4 q94)")
    parser.add_argument("--jpg-quality", type=int, default=94, help="JPEG quality 1-100 (default: 94)")
    parser.add_argument("--also-retina", action="store_true", help="Also export 2x Retina ultra-HD slices (2000px or 1720px)")
    parser.add_argument("--full-image", action="store_true", help="Also export a single stitched master image")
    parser.add_argument("--out-dir", default=None, help="Output folder (default: <project_dir>/export_<width>px)")
    args = parser.parse_args()

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print(
            "Playwright is not installed. Run:\n"
            "  uv sync --group crawler\n"
            "  uv run playwright install chromium",
            file=sys.stderr,
        )
        sys.exit(1)

    project_dir = Path(args.project_dir).resolve()
    if not (project_dir / "index.html").is_file():
        print(f"Error: index.html not found inside {project_dir}", file=sys.stderr)
        sys.exit(1)

    out_dir = Path(args.out_dir).resolve() if args.out_dir else (project_dir / f"export_{args.width}px")
    out_dir.mkdir(parents=True, exist_ok=True)

    server, port = start_static_server(project_dir)
    url = f"http://127.0.0.1:{port}/index.html?export=1"

    warnings: list[str] = []
    manifest_slices: list[dict[str, Any]] = []
    manifest_retina: list[dict[str, Any]] = []

    try:
        with sync_playwright() as p:
            browser = launch_chromium(p)
            try:
                context = browser.new_context(
                    viewport={"width": args.width, "height": 1200},
                    device_scale_factor=args.scale,
                    locale="ko-KR",
                )
                page = context.new_page()
                page.goto(url, wait_until="networkidle", timeout=60000)

                # Enforce target width & clean export framing
                page.evaluate(
                    f"""() => {{
                        document.documentElement.style.setProperty('--canvas-w', '{args.width}px');
                        document.documentElement.style.margin = '0';
                        document.documentElement.style.padding = '0';
                        document.body.style.margin = '0';
                        document.body.style.padding = '0';
                        document.body.style.overflowX = 'hidden';
                        const c = document.querySelector('.dp-canvas, #dp-canvas, main');
                        if (c) {{
                            c.style.width = '{args.width}px';
                            c.style.margin = '0';
                        }}
                    }}"""
                )

                # Wait for fonts and all images
                page.evaluate("() => document.fonts ? document.fonts.ready : Promise.resolve()")
                page.wait_for_timeout(200)

                audit = page.evaluate(
                    """() => {
                        const c = document.querySelector('.dp-canvas, #dp-canvas, main') || document.body;
                        const rect = c.getBoundingClientRect();
                        const totalH = Math.ceil(c.scrollHeight);
                        const nodes = c.querySelectorAll('[data-cut-after], .dp-section, section');
                        const bounds = [];
                        nodes.forEach(n => {
                            const r = n.getBoundingClientRect();
                            const b = Math.round(r.bottom - rect.top);
                            if (b > 0 && b <= totalH) bounds.push(b);
                        });
                        const lowRes = [];
                        const brokenImgs = [];
                        c.querySelectorAll('img').forEach(img => {
                            const ir = img.getBoundingClientRect();
                            if (!img.complete || img.naturalWidth === 0) {
                                brokenImgs.push(img.getAttribute('src') || '(empty src)');
                            } else if (ir.width > 120 && img.naturalWidth < ir.width * 0.85) {
                                lowRes.push({
                                    src: img.getAttribute('src'),
                                    naturalWidth: img.naturalWidth,
                                    renderedWidth: Math.round(ir.width),
                                });
                            }
                        });
                        return { totalH, bounds, lowRes, brokenImgs };
                    }"""
                )

                for src in audit["brokenImgs"]:
                    warnings.append(f"Broken image detected: {src}")
                for lr in audit["lowRes"]:
                    warnings.append(
                        f"Low-res source image ({lr['naturalWidth']}px rendered at {lr['renderedWidth']}px): {lr['src']}"
                    )

                total_h = int(audit["totalH"])
                css_bands = plan_css_slices(audit["bounds"], total_h, args.max_slice_height)

                # Capture every planned CSS band at `scale` DPI, splitting oversized bands at blank rows
                hi_res_slices: list[Image.Image] = []
                max_slice_device_h = args.max_slice_height * args.scale

                for y0, y1 in css_bands:
                    band_h = y1 - y0
                    if band_h <= 0:
                        continue
                    band_img = capture_canvas_band(page, args.width, y0, band_h, args.scale)
                    if band_img.height <= int(max_slice_device_h * 1.15):
                        hi_res_slices.append(band_img)
                    else:
                        # Sub-slice tall single section along uniform blank rows
                        sub_top = 0
                        while sub_top < band_img.height:
                            remaining = band_img.height - sub_top
                            if remaining <= int(max_slice_device_h * 1.15):
                                hi_res_slices.append(band_img.crop((0, sub_top, band_img.width, band_img.height)))
                                break
                            target = sub_top + max_slice_device_h
                            radius = min(int(max_slice_device_h * 0.25), remaining // 3)
                            cut_y = find_safe_blank_row(band_img, target, radius)
                            hi_res_slices.append(band_img.crop((0, sub_top, band_img.width, cut_y)))
                            sub_top = cut_y
            finally:
                browser.close()
    finally:
        server.shutdown()
        server.server_close()

    # Export standard marketplace-safe slices (downsampled from 3x via Lanczos)
    formats = ["jpg", "png"] if args.format == "both" else [args.format]
    slices_1x: list[Image.Image] = []
    slice_total = len(hi_res_slices)

    # Prune stale higher-numbered slices from prior longer exports (prevents duplicate tail uploads)
    stale_dirs = [out_dir]
    if args.also_retina:
        stale_dirs.append(out_dir / f"retina_{args.width * 2}px")
    for sdir in stale_dirs:
        if sdir.is_dir():
            for existing in sdir.iterdir():
                if existing.is_file() and existing.stem.isdigit() and int(existing.stem) > slice_total:
                    if existing.suffix.lower() in (".jpg", ".jpeg", ".png"):
                        existing.unlink(missing_ok=True)

    for idx, hi in enumerate(hi_res_slices, start=1):
        img_1x = resize_to_width(hi, args.width)
        slices_1x.append(img_1x)
        for fmt in formats:
            dest = out_dir / f"{idx:02d}.{fmt}"
            manifest_slices.append(save_image_file(img_1x, dest, fmt, args.jpg_quality))

        if args.also_retina:
            retina_dir = out_dir / f"retina_{args.width * 2}px"
            img_2x = resize_to_width(hi, args.width * 2)
            for fmt in formats:
                dest_2x = retina_dir / f"{idx:02d}.{fmt}"
                manifest_retina.append(save_image_file(img_2x, dest_2x, fmt, args.jpg_quality))

    # Optional single stitched master image
    full_outputs: list[dict[str, Any]] = []
    if args.full_image and slices_1x:
        full_h = sum(im.height for im in slices_1x)
        stitched = Image.new("RGB", (args.width, full_h), (255, 255, 255))
        y = 0
        for im in slices_1x:
            stitched.paste(im, (0, y))
            y += im.height
        for fmt in formats:
            dest_full = out_dir / f"full_master_{args.width}px.{fmt}"
            full_outputs.append(save_image_file(stitched, dest_full, fmt, args.jpg_quality))

    # Always generate 375px mobile readability QA sheet for visual audit
    qa_sheet_path = out_dir / "qa_mobile_375px_preview.png"
    build_mobile_qa_sheet(slices_1x, qa_sheet_path)

    manifest = {
        "project_dir": str(project_dir),
        "out_dir": str(out_dir),
        "canvas_width_px": args.width,
        "supersample_scale": args.scale,
        "total_height_px": sum(im.height for im in slices_1x),
        "slice_count": len(slices_1x),
        "slices": manifest_slices,
        "retina_slices": manifest_retina,
        "full_master": full_outputs,
        "mobile_qa_sheet": str(qa_sheet_path),
        "warnings": warnings,
    }
    manifest_path = out_dir / "export_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"Export complete: {out_dir}")
    print(f"Canvas : {args.width} x {manifest['total_height_px']} px ({args.scale}x supersampled -> Lanczos)")
    print(f"Slices : {manifest['slice_count']} files ({', '.join(formats).upper()})")
    if manifest_retina:
        print(f"Retina : {len(manifest_retina)} files at {args.width * 2}px")
    print(f"QA Sheet: {qa_sheet_path}")
    if warnings:
        print("\nWarnings:")
        for w in warnings:
            print(f"  ! {w}")


if __name__ == "__main__":
    main()
