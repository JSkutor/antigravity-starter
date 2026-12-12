#!/usr/bin/env python3
"""
video_post.py — Agency-Grade .mp4 Video Post-Production CLI (Windows & macOS).

Uses bundled static FFmpeg via `imageio-ffmpeg` (zero manual FFmpeg install) plus
2x-supersampled Pillow Korean TrueType PNG overlay cards so Korean subtitles, rounded
badges, and brand logos render identically on Windows and macOS without drawtext/libass
font-path issues.

Subcommands:
  probe     Inspect video dimensions, duration, FPS, codec, and audio stream
  subtitle  Burn styled Korean subtitles (+ optional top badge & logo) in safe zones
  concat    Normalize and join multiple clips with optional crossfade, aspect crop, and BGM
  to-gif    Export high-quality two-pass palette GIF (or animated WebP) for detail pages
  frames    Extract evenly spaced QA preview PNG frames for visual inspection
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFilter, ImageFont

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

SCRIPT_DIR = Path(__file__).resolve().parent
WORKSPACE_ROOT = SCRIPT_DIR.parent.parent.parent.parent

ASPECT_TARGETS = {
    "9:16": (1080, 1920),
    "16:9": (1920, 1080),
    "1:1": (1080, 1080),
    "4:5": (1080, 1350),
    "3:4": (1080, 1440),
}


def find_ffmpeg() -> str:
    """Locate bundled imageio-ffmpeg binary first, falling back to system PATH ffmpeg."""
    try:
        import imageio_ffmpeg  # type: ignore

        exe = imageio_ffmpeg.get_ffmpeg_exe()
        if exe and Path(exe).is_file():
            return exe
    except Exception:
        pass
    found = shutil.which("ffmpeg")
    if found:
        return found
    raise RuntimeError(
        "FFmpeg binary not found. Install the media group via `uv sync --inexact --group media` "
        "or run via `uv run --with imageio-ffmpeg python ...`."
    )


def parse_hex_rgb(hex_color: str, fallback: tuple[int, int, int] = (30, 26, 24)) -> tuple[int, int, int]:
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
    """Load an installed Korean TrueType font reliably across Windows, macOS, and Linux."""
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
        order = ["malgunbd.ttf", "malgun.ttf", "NanumGothicBold.ttf", "NanumGothic.ttf"] if bold else ["malgun.ttf", "malgunbd.ttf", "NanumGothic.ttf"]
        for name in order:
            candidates.append((wf / name, 0))
    elif sys.platform == "darwin":
        # AppleSDGothicNeo.ttc index 6 is Bold, 4 is SemiBold, 0 is Regular
        ttc = Path("/System/Library/Fonts/AppleSDGothicNeo.ttc")
        candidates.append((ttc, 6 if bold else 0))
        candidates.append((ttc, 0))
        candidates.append((Path("/System/Library/Fonts/Supplemental/AppleGothic.ttf"), 0))
    else:
        candidates.append((Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"), 0))
        candidates.append((Path("/usr/share/fonts/truetype/nanum/NanumGothicBold.ttf"), 0))
        candidates.append((Path("/usr/share/fonts/truetype/nanum/NanumGothic.ttf"), 0))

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


def probe_video(video_path: Path, ffmpeg: str | None = None) -> dict[str, Any]:
    """Extract resolution, duration, FPS, codec, and audio presence via `ffmpeg -i`."""
    ff = ffmpeg or find_ffmpeg()
    res = subprocess.run(
        [ff, "-hide_banner", "-i", str(video_path)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    info = res.stderr or ""

    dur_sec = 0.0
    m_dur = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", info)
    if m_dur:
        dur_sec = int(m_dur.group(1)) * 3600 + int(m_dur.group(2)) * 60 + float(m_dur.group(3))

    width = height = 0
    fps = 30.0
    vcodec = "unknown"
    m_vid = re.search(r"Video:\s*([a-zA-Z0-9_]+).*?,\s*(\d{2,5})x(\d{2,5})(?:\s|,|\[)", info)
    if m_vid:
        vcodec = m_vid.group(1)
        width = int(m_vid.group(2))
        height = int(m_vid.group(3))

    m_fps = re.search(r"(\d+(?:\.\d+)?)\s*fps", info)
    if m_fps:
        fps = float(m_fps.group(1))

    has_audio = bool(re.search(r"Stream #\d+:\d+.*Audio:", info))
    orientation = "vertical" if height > width else ("square" if width == height else "horizontal")

    return {
        "file": str(video_path.resolve()),
        "width": width,
        "height": height,
        "orientation": orientation,
        "fps": round(fps, 3),
        "duration_sec": round(dur_sec, 3),
        "video_codec": vcodec,
        "has_audio": has_audio,
        "size_bytes": video_path.stat().st_size,
    }


def wrap_korean_lines(draw: ImageDraw.ImageDraw, text: str, font: Any, max_w: int) -> list[str]:
    """Wrap text cleanly respecting explicit newlines and Korean/Latin character widths."""
    lines: list[str] = []
    for para in text.splitlines():
        para = para.strip()
        if not para:
            continue
        cur = ""
        for word in para.split(" "):
            cand = f"{cur} {word}".strip() if cur else word
            bbox = draw.textbbox((0, 0), cand, font=font)
            if (bbox[2] - bbox[0]) <= max_w or not cur:
                cur = cand
            else:
                lines.append(cur)
                cur = word
        if cur:
            # Character-level wrap fallback if a single long token still exceeds max_w
            bbox = draw.textbbox((0, 0), cur, font=font)
            if (bbox[2] - bbox[0]) <= max_w:
                lines.append(cur)
            else:
                chunk = ""
                for ch in cur:
                    tb = draw.textbbox((0, 0), chunk + ch, font=font)
                    if (tb[2] - tb[0]) <= max_w or not chunk:
                        chunk += ch
                    else:
                        lines.append(chunk)
                        chunk = ch
                if chunk:
                    lines.append(chunk)
    return lines or [text]


def render_subtitle_card(
    width: int,
    height: int,
    text: str,
    style: str,
    position: str,
    font_path: str | None,
    font_size: int | None,
    text_color: str,
    pill_color: str,
    pill_opacity: float,
    accent_color: str,
    out_png: Path,
) -> Path:
    """Render a 2x-supersampled transparent PNG subtitle overlay card with crisp anti-aliasing."""
    ss = 2
    cw, ch = width * ss, height * ss
    is_vertical = height > width

    base_font_px = font_size or max(28, int(round((width * 0.046) if is_vertical else (height * 0.052))))
    font = load_korean_font(base_font_px * ss, explicit_path=font_path, bold=True)

    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)

    # Safe horizontal box width (centered at 0.50 with >=14% clear margin on both sides for Reels/Shorts UI)
    max_text_w = int(cw * (0.72 if is_vertical else 0.78))
    lines = wrap_korean_lines(draw, text, font, max_text_w)

    line_boxes = [draw.textbbox((0, 0), ln, font=font) for ln in lines]
    line_widths = [b[2] - b[0] for b in line_boxes]
    line_heights = [max(b[3] - b[1], int(base_font_px * ss * 0.85)) for b in line_boxes]
    line_gap = int(base_font_px * ss * 0.42)

    block_w = max(line_widths) if line_widths else 100
    block_h = sum(line_heights) + line_gap * max(0, len(lines) - 1)

    pad_x = int(base_font_px * ss * 0.82)
    pad_y = int(base_font_px * ss * 0.54)

    # Vertical anchor respecting 9:16 Reels/Shorts safe zone (bottom 22% reserved for platform UI)
    if position == "top":
        center_y = int(ch * (0.19 if is_vertical else 0.14))
    elif position == "center":
        center_y = int(ch * 0.50)
    else:  # safe-bottom (default)
        center_y = int(ch * (0.72 if is_vertical else 0.85))

    center_x = cw // 2

    tx_rgb = parse_hex_rgb(text_color, (255, 255, 255))
    pl_rgb = parse_hex_rgb(pill_color, (30, 26, 24))
    ac_rgb = parse_hex_rgb(accent_color, (243, 112, 33))
    pl_alpha = int(max(0.0, min(1.0, pill_opacity)) * 255)

    if style == "light-pill":
        tx_rgb = (42, 31, 25)
        pl_rgb = (250, 245, 238)
        pl_alpha = int(0.92 * 255)

    box_x0 = center_x - block_w // 2 - pad_x
    box_y0 = center_y - block_h // 2 - pad_y
    box_x1 = center_x + block_w // 2 + pad_x
    box_y1 = center_y + block_h // 2 + pad_y

    if style in {"clean-pill", "light-pill"}:
        radius = int(base_font_px * ss * 0.45)
        # Soft drop shadow layer
        shadow = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(shadow)
        off = 4 * ss
        sdraw.rounded_rectangle([box_x0, box_y0 + off, box_x1, box_y1 + off], radius=radius, fill=(0, 0, 0, 85))
        shadow = shadow.filter(ImageFilter.GaussianBlur(radius=8 * ss))
        canvas = Image.alpha_composite(canvas, shadow)
        draw = ImageDraw.Draw(canvas)
        draw.rounded_rectangle([box_x0, box_y0, box_x1, box_y1], radius=radius, fill=(*pl_rgb, pl_alpha))
    elif style == "brand-bar":
        draw.rectangle([0, box_y0, cw, box_y1], fill=(*pl_rgb, pl_alpha))
        bar_h = max(4 * ss, int(base_font_px * ss * 0.12))
        draw.rectangle([0, box_y0, cw, box_y0 + bar_h], fill=(*ac_rgb, 255))

    cur_y = center_y - block_h // 2
    stroke_w = max(3 * ss, int(base_font_px * ss * 0.11)) if style == "bold-outline" else 0
    for ln, lw, lh, bb in zip(lines, line_widths, line_heights, line_boxes):
        lx = center_x - lw // 2 - bb[0]
        ly = cur_y - bb[1]
        if style == "bold-outline":
            draw.text((lx + 2 * ss, ly + 3 * ss), ln, font=font, fill=(0, 0, 0, 150))
            draw.text((lx, ly), ln, font=font, fill=(*tx_rgb, 255), stroke_width=stroke_w, stroke_fill=(20, 18, 18, 255))
        else:
            if style != "light-pill":
                draw.text((lx, ly + 2 * ss), ln, font=font, fill=(0, 0, 0, 90))
            draw.text((lx, ly), ln, font=font, fill=(*tx_rgb, 255))
        cur_y += lh + line_gap

    final = canvas.resize((width, height), Image.Resampling.LANCZOS)
    final.save(out_png)
    return out_png


def render_static_chrome_overlay(
    width: int,
    height: int,
    top_badge: dict[str, Any] | None,
    logo_cfg: dict[str, Any] | None,
    font_path: str | None,
    out_png: Path,
) -> Path | None:
    """Render optional persistent top badge and/or corner logo watermark onto a transparent PNG."""
    if not top_badge and not logo_cfg:
        return None
    ss = 2
    cw, ch = width * ss, height * ss
    is_vertical = height > width
    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)

    if top_badge and top_badge.get("text"):
        b_text = str(top_badge["text"]).strip()
        b_size = max(20, int(round(width * (0.030 if is_vertical else 0.022))))
        b_font = load_korean_font(b_size * ss, explicit_path=font_path, bold=True)
        bb = draw.textbbox((0, 0), b_text, font=b_font)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        px, py = int(b_size * ss * 0.8), int(b_size * ss * 0.42)
        cx = cw // 2
        cy = int(ch * (0.145 if is_vertical else 0.08))
        bg_rgb = parse_hex_rgb(str(top_badge.get("bg_color", "#F37021")), (243, 112, 33))
        tx_rgb = parse_hex_rgb(str(top_badge.get("text_color", "#FFFFFF")), (255, 255, 255))
        draw.rounded_rectangle(
            [cx - tw // 2 - px, cy - th // 2 - py, cx + tw // 2 + px, cy + th // 2 + py],
            radius=(th + py * 2) // 2,
            fill=(*bg_rgb, 240),
        )
        draw.text((cx - tw // 2 - bb[0], cy - th // 2 - bb[1]), b_text, font=b_font, fill=(*tx_rgb, 255))

    if logo_cfg and logo_cfg.get("path"):
        lp = Path(str(logo_cfg["path"])).expanduser()
        if lp.is_file():
            with Image.open(lp) as raw_logo:
                lg = raw_logo.convert("RGBA")
                target_w = max(40, int(round(cw * float(logo_cfg.get("width_ratio", 0.16)))))
                target_h = max(20, int(round(lg.height * (target_w / max(1, lg.width)))))
                lg = lg.resize((target_w, target_h), Image.Resampling.LANCZOS)
                op = float(logo_cfg.get("opacity", 0.92))
                if op < 1.0:
                    alpha = lg.getchannel("A").point(lambda v: int(v * op))
                    lg.putalpha(alpha)
                margin = int(cw * 0.045)
                top_safe = int(ch * (0.14 if is_vertical else 0.05))
                bot_safe = int(ch * (0.22 if is_vertical else 0.06))
                corner = str(logo_cfg.get("corner", "top-right")).lower()
                if corner == "top-left":
                    lx, ly = margin, top_safe
                elif corner == "bottom-left":
                    lx, ly = margin, ch - bot_safe - target_h
                elif corner == "bottom-right":
                    lx, ly = cw - margin - target_w, ch - bot_safe - target_h
                else:  # top-right
                    lx, ly = cw - margin - target_w, top_safe
                canvas.alpha_composite(lg, (lx, ly))

    final = canvas.resize((width, height), Image.Resampling.LANCZOS)
    final.save(out_png)
    return out_png


def cmd_probe(args: argparse.Namespace) -> int:
    meta = probe_video(args.video)
    if args.json:
        print(json.dumps(meta, indent=2, ensure_ascii=False))
    else:
        print(f"Video Probe — {args.video.name}")
        print("-" * 56)
        print(f"Resolution : {meta['width']} x {meta['height']} ({meta['orientation']})")
        print(f"Duration   : {meta['duration_sec']}s @ {meta['fps']} fps")
        print(f"Codec      : {meta['video_codec']} | Audio: {'yes' if meta['has_audio'] else 'no'}")
        print(f"File Size  : {meta['size_bytes']:,} bytes")
    return 0


def cmd_subtitle(args: argparse.Namespace) -> int:
    ff = find_ffmpeg()
    meta = probe_video(args.video, ffmpeg=ff)
    w, h = meta["width"], meta["height"]
    if not w or not h:
        raise RuntimeError(f"Could not read video dimensions from {args.video}")

    plan = json.loads(args.plan.read_text(encoding="utf-8"))
    subs = plan.get("subtitles") or []
    style = str(plan.get("style", "clean-pill"))
    position = str(plan.get("position", "safe-bottom"))
    font_path = plan.get("font_path")
    font_size = plan.get("font_size")
    text_color = str(plan.get("text_color", "#FFFFFF"))
    pill_color = str(plan.get("pill_color", "#1E1A18"))
    pill_opacity = float(plan.get("pill_opacity", 0.78))
    accent_color = str(plan.get("accent_color", "#F37021"))

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="vpost_sub_", ignore_cleanup_errors=True) as td:
        tmp = Path(td)
        cmd = [ff, "-y", "-hide_banner", "-loglevel", "error", "-i", str(args.video)]
        overlay_inputs: list[tuple[int, float | None, float | None]] = []
        inp_idx = 1

        chrome_png = render_static_chrome_overlay(
            w, h, plan.get("top_badge"), plan.get("logo"), font_path, tmp / "chrome.png"
        )
        if chrome_png:
            cmd.extend(["-i", str(chrome_png)])
            overlay_inputs.append((inp_idx, None, None))
            inp_idx += 1

        for idx, item in enumerate(subs):
            txt = str(item.get("text", "")).strip()
            if not txt:
                continue
            card_png = render_subtitle_card(
                width=w,
                height=h,
                text=txt,
                style=str(item.get("style", style)),
                position=str(item.get("position", position)),
                font_path=item.get("font_path", font_path),
                font_size=item.get("font_size", font_size),
                text_color=str(item.get("text_color", text_color)),
                pill_color=str(item.get("pill_color", pill_color)),
                pill_opacity=float(item.get("pill_opacity", pill_opacity)),
                accent_color=str(item.get("accent_color", accent_color)),
                out_png=tmp / f"sub_{idx:03d}.png",
            )
            cmd.extend(["-i", str(card_png)])
            overlay_inputs.append((inp_idx, float(item.get("start", 0.0)), float(item.get("end", meta["duration_sec"]))))
            inp_idx += 1

        if not overlay_inputs:
            shutil.copy2(args.video, args.out)
            print(f"No subtitles/overlays specified; copied original -> {args.out}")
            return 0

        filter_parts: list[str] = []
        cur = "[0:v]"
        for step_i, (oidx, st, en) in enumerate(overlay_inputs):
            nxt = f"[v{step_i}]"
            if st is None or en is None:
                filter_parts.append(f"{cur}[{oidx}:v]overlay=0:0:format=auto{nxt}")
            else:
                filter_parts.append(f"{cur}[{oidx}:v]overlay=0:0:format=auto:enable='between(t,{st:.3f},{en:.3f})'{nxt}")
            cur = nxt

        filter_str = ";\n".join(filter_parts)
        filter_script = tmp / "filter_complex.txt"
        filter_script.write_text(filter_str, encoding="utf-8")

        def build_sub_cmd(use_file_flag: bool) -> list[str]:
            c = list(cmd)
            if use_file_flag:
                c.extend(["-/filter_complex", str(filter_script)])
            else:
                c.extend(["-filter_complex", ";".join(filter_parts)])
            c.extend(["-map", cur])
            if meta["has_audio"]:
                c.extend(["-map", "0:a?", "-c:a", "aac", "-b:a", "192k"])
            c.extend([
                "-c:v", "libx264",
                "-pix_fmt", "yuv420p",
                "-crf", "18",
                "-preset", "medium",
                "-movflags", "+faststart",
                str(args.out),
            ])
            return c

        res = subprocess.run(build_sub_cmd(True), capture_output=True, text=True, encoding="utf-8", errors="replace")
        if res.returncode != 0 and "Unrecognized option" in (res.stderr or ""):
            res = subprocess.run(build_sub_cmd(False), capture_output=True, text=True, encoding="utf-8", errors="replace")
        if res.returncode != 0 or not args.out.is_file():
            raise RuntimeError(f"FFmpeg subtitle composite failed:\n{res.stderr}")

    print(f"Saved subtitled video -> {args.out} ({len(subs)} subtitle card(s), {args.out.stat().st_size:,} bytes)")
    return 0


def cmd_concat(args: argparse.Namespace) -> int:
    ff = find_ffmpeg()
    clips = [Path(c) for c in args.clips]
    if len(clips) < 1:
        raise RuntimeError("Provide at least 1 input clip.")

    metas = [probe_video(c, ffmpeg=ff) for c in clips]
    if args.aspect and args.aspect in ASPECT_TARGETS:
        tw, th = ASPECT_TARGETS[args.aspect]
    else:
        tw, th = metas[0]["width"] or 1080, metas[0]["height"] or 1920
    # Ensure even dimensions for H.264 yuv420p
    tw = tw - (tw % 2)
    th = th - (th % 2)
    fps = int(args.fps)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    cmd = [ff, "-y", "-hide_banner", "-loglevel", "error"]
    for c in clips:
        cmd.extend(["-i", str(c)])

    bgm_idx: int | None = None
    if args.bgm and Path(args.bgm).is_file():
        bgm_idx = len(clips)
        cmd.extend(["-stream_loop", "-1", "-i", str(args.bgm)])

    fparts: list[str] = []
    for i, m in enumerate(metas):
        # Scale-to-fill + center crop to exact target resolution & uniform FPS/timebase
        fparts.append(
            f"[{i}:v]scale={tw}:{th}:force_original_aspect_ratio=increase,"
            f"crop={tw}:{th},fps={fps},format=yuv420p,setsar=1[nv{i}]"
        )
        if m["has_audio"]:
            fparts.append(f"[{i}:a]aformat=sample_rates=44100:channel_layouts=stereo[na{i}]")
        else:
            dur = max(0.1, m["duration_sec"] or 5.0)
            fparts.append(f"anullsrc=channel_layout=stereo:sample_rate=44100,atrim=0:{dur:.3f}[na{i}]")

    fade = max(0.0, float(args.fade))
    if len(clips) == 1:
        v_out, a_out = "[nv0]", "[na0]"
        total_dur = metas[0]["duration_sec"] or 5.0
    elif fade > 0.0 and all((m["duration_sec"] or 0) > fade * 1.5 for m in metas):
        cur_v = "[nv0]"
        cur_a = "[na0]"
        offset = max(0.0, (metas[0]["duration_sec"] or 5.0) - fade)
        for i in range(1, len(clips)):
            nxt_v = f"[xv{i}]"
            nxt_a = f"[xa{i}]"
            fparts.append(f"{cur_v}[nv{i}]xfade=transition=fade:duration={fade:.3f}:offset={offset:.3f}{nxt_v}")
            fparts.append(f"{cur_a}[na{i}]acrossfade=d={fade:.3f}{nxt_a}")
            cur_v, cur_a = nxt_v, nxt_a
            offset += max(0.0, (metas[i]["duration_sec"] or 5.0) - fade)
        v_out, a_out = cur_v, cur_a
        total_dur = offset + fade
    else:
        pairs = "".join(f"[nv{i}][na{i}]" for i in range(len(clips)))
        fparts.append(f"{pairs}concat=n={len(clips)}:v=1:a=1[cv][ca]")
        v_out, a_out = "[cv]", "[ca]"
        total_dur = sum(m["duration_sec"] or 5.0 for m in metas)

    if bgm_idx is not None:
        fade_start = max(0.0, total_dur - 1.5)
        bgm_vol = max(0.01, min(1.0, float(args.bgm_vol)))
        fparts.append(
            f"[{bgm_idx}:a]aformat=sample_rates=44100:channel_layouts=stereo,"
            f"atrim=0:{total_dur:.3f},volume={bgm_vol:.3f},"
            f"afade=t=out:st={fade_start:.3f}:d=1.5[bgm]"
        )
        fparts.append(f"{a_out}[bgm]amix=inputs=2:duration=first:dropout_transition=2[aout]")
        a_out = "[aout]"

    with tempfile.TemporaryDirectory(prefix="vpost_cat_", ignore_cleanup_errors=True) as td:
        filter_script = Path(td) / "concat_filter.txt"
        filter_script.write_text(";\n".join(fparts), encoding="utf-8")

        def build_cat_cmd(use_file_flag: bool) -> list[str]:
            c = list(cmd)
            if use_file_flag:
                c.extend(["-/filter_complex", str(filter_script)])
            else:
                c.extend(["-filter_complex", ";".join(fparts)])
            c.extend([
                "-map", v_out,
                "-map", a_out,
                "-c:v", "libx264",
                "-pix_fmt", "yuv420p",
                "-crf", "18",
                "-preset", "medium",
                "-c:a", "aac",
                "-b:a", "192k",
                "-movflags", "+faststart",
                str(args.out),
            ])
            return c

        res = subprocess.run(build_cat_cmd(True), capture_output=True, text=True, encoding="utf-8", errors="replace")
        if res.returncode != 0 and "Unrecognized option" in (res.stderr or ""):
            res = subprocess.run(build_cat_cmd(False), capture_output=True, text=True, encoding="utf-8", errors="replace")
        if res.returncode != 0 or not args.out.is_file():
            raise RuntimeError(f"FFmpeg concat failed:\n{res.stderr}")

    print(f"Saved concatenated video -> {args.out} ({tw}x{th}, ~{total_dur:.1f}s, {args.out.stat().st_size:,} bytes)")
    return 0


def cmd_to_gif(args: argparse.Namespace) -> int:
    ff = find_ffmpeg()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    vf_base = f"fps={args.fps},scale={args.width}:-1:flags=lanczos"

    cmd = [ff, "-y", "-hide_banner", "-loglevel", "error"]
    if args.start > 0:
        cmd.extend(["-ss", f"{args.start:.3f}"])
    if args.duration and args.duration > 0:
        cmd.extend(["-t", f"{args.duration:.3f}"])
    cmd.extend(["-i", str(args.video)])

    if args.out.suffix.lower() == ".webp":
        cmd.extend([
            "-vf", vf_base,
            "-loop", "0",
            "-quality", "82",
            str(args.out),
        ])
    else:
        cmd.extend([
            "-vf", f"{vf_base},split[s0][s1];[s0]palettegen=stats_mode=diff[p];[s1][p]paletteuse=dither=sierra2_4a",
            "-loop", "0",
            str(args.out),
        ])

    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0 or not args.out.is_file():
        raise RuntimeError(f"FFmpeg GIF/WebP export failed:\n{res.stderr}")

    print(f"Saved animated loop -> {args.out} ({args.out.stat().st_size:,} bytes)")
    return 0


def cmd_frames(args: argparse.Namespace) -> int:
    ff = find_ffmpeg()
    meta = probe_video(args.video, ffmpeg=ff)
    dur = max(0.5, meta["duration_sec"] or 4.0)
    count = max(1, int(args.count))
    args.out_dir.mkdir(parents=True, exist_ok=True)

    saved: list[str] = []
    for i in range(count):
        ts = dur * ((i + 0.5) / count)
        out_png = args.out_dir / f"frame_{i + 1:02d}_{ts:.1f}s.png"
        res = subprocess.run(
            [
                ff, "-y", "-hide_banner", "-loglevel", "error",
                "-ss", f"{ts:.3f}",
                "-i", str(args.video),
                "-frames:v", "1",
                str(out_png),
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        if res.returncode == 0 and out_png.is_file():
            saved.append(str(out_png))

    print(f"Extracted {len(saved)} QA preview frame(s) into {args.out_dir}:")
    for p in saved:
        print(f"  - {p}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Agency-grade .mp4 video post-production CLI (probe, Korean subtitles, concat+BGM, GIF/WebP, QA frames)."
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_probe = sub.add_parser("probe", help="Inspect video resolution, duration, FPS, and audio.")
    p_probe.add_argument("video", type=Path, help="Input video file.")
    p_probe.add_argument("--json", action="store_true", help="Output JSON.")
    p_probe.set_defaults(func=cmd_probe)

    p_sub = sub.add_parser("subtitle", help="Burn crisp styled Korean subtitles (+ badge/logo) onto a video.")
    p_sub.add_argument("video", type=Path, help="Input .mp4 video.")
    p_sub.add_argument("--plan", type=Path, required=True, help="UTF-8 JSON subtitle/overlay plan.")
    p_sub.add_argument("--out", type=Path, required=True, help="Output .mp4 path.")
    p_sub.set_defaults(func=cmd_subtitle)

    p_cat = sub.add_parser("concat", help="Join multiple clips with uniform aspect, crossfade, and optional BGM.")
    p_cat.add_argument("clips", nargs="+", help="Ordered list of input .mp4 clip paths.")
    p_cat.add_argument("--out", type=Path, required=True, help="Output .mp4 path.")
    p_cat.add_argument("--aspect", choices=list(ASPECT_TARGETS.keys()), default=None, help="Target aspect ratio preset.")
    p_cat.add_argument("--fps", type=int, default=30, help="Output FPS (default: 30).")
    p_cat.add_argument("--fade", type=float, default=0.35, help="Crossfade duration in seconds (0 = hard cut).")
    p_cat.add_argument("--bgm", type=Path, default=None, help="Optional background music file (.mp3/.wav/.m4a).")
    p_cat.add_argument("--bgm-vol", type=float, default=0.22, help="BGM volume 0.0-1.0 (default: 0.22).")
    p_cat.set_defaults(func=cmd_concat)

    p_gif = sub.add_parser("to-gif", help="Export crisp detail-page GIF or animated WebP.")
    p_gif.add_argument("video", type=Path, help="Input .mp4 video.")
    p_gif.add_argument("--out", type=Path, required=True, help="Output .gif or .webp path.")
    p_gif.add_argument("--width", type=int, default=600, help="Target width px (default: 600).")
    p_gif.add_argument("--fps", type=int, default=12, help="Target FPS (default: 12).")
    p_gif.add_argument("--start", type=float, default=0.0, help="Start offset seconds.")
    p_gif.add_argument("--duration", type=float, default=5.0, help="Max clip duration seconds (default: 5.0).")
    p_gif.set_defaults(func=cmd_to_gif)

    p_fr = sub.add_parser("frames", help="Extract evenly spaced QA preview PNG frames.")
    p_fr.add_argument("video", type=Path, help="Input .mp4 video.")
    p_fr.add_argument("--out-dir", type=Path, required=True, help="Output folder for PNG frames.")
    p_fr.add_argument("--count", type=int, default=4, help="Number of preview frames (default: 4).")
    p_fr.set_defaults(func=cmd_frames)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
