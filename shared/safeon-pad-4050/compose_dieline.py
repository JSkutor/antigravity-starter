#!/usr/bin/env python3
"""Compose the exact 760mm x 545mm factory dieline SVG (strict 3-color print palette)
and export editable vector SVG, PDF, Adobe Illustrator (.ai), and inspection PNGs.

Cross-platform (macOS / Windows / Linux) — zero hardcoded paths.

Factory spec (4050 20 2 100片包装袋尺寸图):
  Total Width:  760mm = 250mm (Front) + 130mm (Left Side) + 250mm (Back) + 130mm (Right Side)
  Total Height: 545mm = 65mm (Top Handle) + 65mm (Top Fold) + 300mm (Main Body) + 65mm (Bottom Fold) + 50mm (Bottom Seal)

Strict 3-Color Print Palette (Zero Opacity / Zero Halftones):
  1. #F37021 — Authentic Hermès Orange (Primary background & accents)
  2. #4E3629 — Deep Espresso Brown (Brand ink, logo, outlines, typography, barcode)
  3. #FFFFFF — Pure White (Headline, icons, puppy, bottom wave, SAP pill, side cards)
"""

from __future__ import annotations

import argparse
import base64
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from pypdf import PdfReader, PdfWriter
from pypdf.generic import RectangleObject

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

BASE_DIR = Path(__file__).resolve().parent
COMP_DIR = BASE_DIR / "components"
FONT_DIR = BASE_DIR / "fonts"

# Strict 3-color print palette (NO 4th color, NO tints/opacity in print artwork)
C_ORANGE = "#F37021"    # Color 1: Authentic Hermès Orange
C_ESPRESSO = "#4E3629"  # Color 2: Deep Espresso Brown
C_WHITE = "#FFFFFF"     # Color 3: Pure White
ALLOWED_PRINT_COLORS = {C_ORANGE, C_ESPRESSO, C_WHITE}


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


def load_component_inner(filename: str, prefix: str) -> tuple[str, float, float, bool]:
    """Extract inner SVG markup, viewBox (w, h), and whether root had fill='none'."""
    raw = (COMP_DIR / filename).read_text(encoding="utf-8")
    m_svg = re.search(r"<svg\b([^>]*)>", raw, flags=re.S)
    assert m_svg, f"Missing <svg> tag in {filename}"
    attrs = m_svg.group(1)

    m_vb = re.search(r'viewBox="([^"]+)"', attrs)
    assert m_vb, f"Missing viewBox in {filename}"
    parts = [float(v) for v in m_vb.group(1).split()]
    vb_w, vb_h = parts[2], parts[3]
    fill_none = 'fill="none"' in attrs

    inner = raw[m_svg.end() :]
    inner = re.sub(r"</svg>\s*$", "", inner, flags=re.S)
    inner = re.sub(r"<title>.*?</title>", "", inner, flags=re.S)
    inner = re.sub(r'\bid="([^"]+)"', lambda m: f'id="{prefix}_{m.group(1)}"', inner)
    inner = re.sub(r'url\(#([^)]+)\)', lambda m: f'url(#{prefix}_{m.group(1)})', inner)
    inner = re.sub(r'href="#([^"]+)"', lambda m: f'href="#{prefix}_{m.group(1)}"', inner)
    return inner.strip(), vb_w, vb_h, fill_none


def place_component(
    filename: str,
    prefix: str,
    x: float,
    y: float,
    target_w: float | None = None,
    target_h: float | None = None,
) -> str:
    """Embed a modular SVG component cleanly inside an Illustrator-friendly <g transform>."""
    inner, vb_w, vb_h, fill_none = load_component_inner(filename, prefix)
    if target_w is not None:
        scale = target_w / vb_w
    elif target_h is not None:
        scale = target_h / vb_h
    else:
        scale = 1.0
    fill_attr = ' fill="none"' if fill_none else ""
    return (
        f'<g id="{prefix}" transform="translate({x:.2f}, {y:.2f}) scale({scale:.6f})"{fill_attr}>\n'
        f"{inner}\n"
        f"</g>"
    )


def build_font_css(embed_base64: bool = False) -> str:
    """Return cross-platform @font-face CSS for commercial-free Korean & Latin fonts."""
    fonts = [
        ("TmoneyRoundWindExtraBold", FONT_DIR / "TmoneyRoundWindExtraBold.ttf", 800, "truetype"),
        ("NunitoBold", FONT_DIR / "Nunito-Bold.ttf", 700, "truetype"),
        ("PretendardBold", FONT_DIR / "Pretendard-Bold.otf", 700, "opentype"),
        ("PretendardSemiBold", FONT_DIR / "Pretendard-SemiBold.otf", 600, "opentype"),
        ("PretendardRegular", FONT_DIR / "Pretendard-Regular.otf", 400, "opentype"),
        ("NanumSquareRoundEB", FONT_DIR / "NanumSquareRoundEB.ttf", 800, "truetype"),
        ("NanumSquareRoundB", FONT_DIR / "NanumSquareRoundB.ttf", 700, "truetype"),
    ]
    rules = []
    for name, path, weight, fmt in fonts:
        if not path.is_file():
            continue
        if embed_base64:
            b64 = base64.b64encode(path.read_bytes()).decode("ascii")
            mime = "font/otf" if fmt == "opentype" else "font/ttf"
            src = f"url('data:{mime};base64,{b64}') format('{fmt}')"
        else:
            src = f"url('fonts/{path.name}') format('{fmt}')"
        rules.append(
            f"@font-face {{ font-family: '{name}'; src: {src}; font-weight: {weight}; font-style: normal; }}"
        )
    return "\n    ".join(rules)


def build_wide_face_panel(panel_id: str, x_offset: float) -> str:
    """Build one 250mm wide face (identical for Front x=0 and Back x=380)."""
    p = panel_id.lower()
    wave_svg = place_component("bottom-double-wave.svg", f"{p}_bottom_wave", x=0.0, y=365.0, target_w=250.0)
    logo_svg = place_component("logo-goodfriend.svg", f"{p}_logo", x=97.0, y=145.5, target_w=56.0)
    puppy_svg = place_component("hero-puppy-pad.svg", f"{p}_puppy", x=101.5, y=271.0, target_w=137.0)
    icon_frag = place_component("icon-fragrance-free.svg", f"{p}_ico_frag", x=25.0, y=325.0, target_w=18.5)
    icon_pulp = place_component("icon-white-pulp.svg", f"{p}_ico_pulp", x=52.5, y=325.0, target_w=18.5)
    icon_wp = place_component("icon-waterproof.svg", f"{p}_ico_wp", x=80.0, y=325.0, target_w=18.5)

    return f'''  <g id="{panel_id}" transform="translate({x_offset:.2f}, 0)">
    <!-- Base Hermès Orange full vertical bleed (0..545mm) -->
    <rect x="0" y="0" width="250" height="545" fill="{C_ORANGE}"/>

    <!-- Top fold face (y=65..130mm) overhead quick-ID line (0 extra color plates) -->
    <g id="{p}_top_fold_label">
      <text x="125" y="100.5" text-anchor="middle" fill="{C_WHITE}" font-family="'TmoneyRoundWindExtraBold', 'NanumSquareRoundEB', sans-serif" font-size="8.0" font-weight="800" letter-spacing="0.2">굿데이 패드  ·  소형 40×50cm  ·  100매</text>
    </g>

    <!-- Clean single Pure White bottom wave (strict 3-color palette) -->
    {wave_svg}

    <!-- Top-center brand logo (Deep Espresso Brown + Pure White, 56mm wide) -->
    {logo_svg}

    <!-- Bold, generous hero typography (TmoneyRoundWindEB + Nunito) -->
    <text x="125" y="208.5" text-anchor="middle" fill="{C_WHITE}" font-family="'NunitoBold', 'PretendardBold', sans-serif" font-size="11.2" font-weight="700" letter-spacing="0.2">goodday · daily pee pad</text>
    <text x="125" y="244.0" text-anchor="middle" fill="{C_WHITE}" font-family="'TmoneyRoundWindExtraBold', 'NanumSquareRoundEB', sans-serif" font-size="33.5" font-weight="800" letter-spacing="-0.6">굿데이 패드</text>
    <text x="125" y="264.5" text-anchor="middle" fill="{C_WHITE}" font-family="'NunitoBold', 'PretendardBold', sans-serif" font-size="10.0" font-weight="700" letter-spacing="0.05">good care, comfort every day</text>

    <!-- Mid-left SAP pill + 3 optically balanced white benefit icons (unified 2-line labels) -->
    <g id="{p}_sap_badge">
      <rect x="20" y="281.5" width="84" height="37" rx="18.5" fill="{C_WHITE}"/>
      <text x="62" y="299.5" text-anchor="middle" fill="{C_ESPRESSO}" font-family="'TmoneyRoundWindExtraBold', 'NanumSquareRoundEB', sans-serif" font-size="14.0" font-weight="800" letter-spacing="-0.2">SAP 함유</text>
      <text x="62" y="311.8" text-anchor="middle" fill="{C_ESPRESSO}" font-family="'PretendardBold', 'NanumSquareRoundB', sans-serif" font-size="7.2" font-weight="700">고흡수성 수지</text>
    </g>

    <g id="{p}_benefit_icons">
      {icon_frag}
      <text x="34.25" y="351.5" text-anchor="middle" fill="{C_WHITE}" font-family="'PretendardBold', 'NanumSquareRoundB', sans-serif" font-size="5.6" font-weight="700">무향</text>
      <text x="34.25" y="358.5" text-anchor="middle" fill="{C_WHITE}" font-family="'PretendardBold', 'NanumSquareRoundB', sans-serif" font-size="5.6" font-weight="700">안심</text>

      {icon_pulp}
      <text x="61.75" y="351.5" text-anchor="middle" fill="{C_WHITE}" font-family="'PretendardBold', 'NanumSquareRoundB', sans-serif" font-size="5.6" font-weight="700">백색</text>
      <text x="61.75" y="358.5" text-anchor="middle" fill="{C_WHITE}" font-family="'PretendardBold', 'NanumSquareRoundB', sans-serif" font-size="5.6" font-weight="700">펄프</text>

      {icon_wp}
      <text x="89.25" y="351.5" text-anchor="middle" fill="{C_WHITE}" font-family="'PretendardBold', 'NanumSquareRoundB', sans-serif" font-size="5.4" font-weight="700">화이트 PE</text>
      <text x="89.25" y="358.5" text-anchor="middle" fill="{C_WHITE}" font-family="'PretendardBold', 'NanumSquareRoundB', sans-serif" font-size="5.4" font-weight="700">방수막</text>
    </g>

    <!-- Mid-right flat SVG puppy resting happily on crisp white quilted pee pad -->
    {puppy_svg}

    <!-- Clean bottom spec typography: full-width left/right grid split aligned with x=20..230 -->
    <g id="{p}_bottom_specs">
      <text x="22" y="408.0" text-anchor="start" fill="{C_ESPRESSO}" font-family="'TmoneyRoundWindExtraBold', 'NanumSquareRoundEB', sans-serif" font-size="14.8" font-weight="800" letter-spacing="-0.25">소형 40×50cm</text>
      <text x="22" y="418.2" text-anchor="start" fill="{C_ESPRESSO}" font-family="'PretendardSemiBold', 'NanumSquareRoundB', sans-serif" font-size="6.0" font-weight="600">20g · SAP 2g · 무향</text>

      <text x="228" y="415.0" text-anchor="end" fill="{C_ESPRESSO}" font-family="'TmoneyRoundWindExtraBold', 'NanumSquareRoundEB', sans-serif" font-size="22.0" font-weight="800" letter-spacing="-0.4">100매</text>
    </g>
  </g>'''


def build_left_side_gusset(x_offset: float = 250.0) -> str:
    """Build Left Side Gusset (130mm wide): 특징 · 용도 · 사용방법 · 주의사항."""
    usage_svg = place_component("usage-steps.svg", "left_usage_steps", x=17.0, y=262.0, target_w=96.0)
    return f'''  <g id="Layer_Left_Side_130mm" transform="translate({x_offset:.2f}, 0)">
    <!-- Solid Hermès Orange gusset background (0..545mm) -->
    <rect x="0" y="0" width="130" height="545" fill="{C_ORANGE}"/>

    <!-- Rounded Pure White information card inside main 300mm body (y=142..418) -->
    <rect x="9" y="142" width="112" height="276" rx="9" fill="{C_WHITE}"/>

    <!-- Card header -->
    <text x="65" y="154.5" text-anchor="middle" fill="{C_ORANGE}" font-family="'TmoneyRoundWindExtraBold', 'PretendardBold', sans-serif" font-size="5.4" font-weight="800" letter-spacing="0.2">goodday · 굿데이 패드</text>
    <line x1="17" y1="159.5" x2="113" y2="159.5" stroke="{C_ESPRESSO}" stroke-width="0.28" stroke-dasharray="1.0 1.6"/>

    <!-- Section 1: 특징 -->
    <rect x="17" y="165" width="22" height="8.5" rx="4.25" fill="{C_ORANGE}"/>
    <text x="28" y="170.9" text-anchor="middle" fill="{C_WHITE}" font-family="'PretendardBold', sans-serif" font-size="4.6" font-weight="700">특징</text>
    <g fill="{C_ESPRESSO}" font-family="'PretendardSemiBold', sans-serif" font-size="4.35" font-weight="600">
      <text x="18" y="182.0">• 고흡수성 수지(SAP)로 빠르고 강력한 순간 흡수</text>
      <text x="18" y="190.2">• 부드러운 부직포와 백색 플러프 펄프 적용</text>
      <text x="18" y="198.4">• 후각 자극 없는 깔끔한 무향 안심 설계</text>
      <text x="18" y="206.6">• 바닥 샘을 막아주는 화이트 PE 방수 필름</text>
    </g>

    <line x1="17" y1="213.5" x2="113" y2="213.5" stroke="{C_ESPRESSO}" stroke-width="0.28" stroke-dasharray="1.0 1.6"/>

    <!-- Section 2: 용도 -->
    <rect x="17" y="219" width="22" height="8.5" rx="4.25" fill="{C_ORANGE}"/>
    <text x="28" y="224.9" text-anchor="middle" fill="{C_WHITE}" font-family="'PretendardBold', sans-serif" font-size="4.6" font-weight="700">용도</text>
    <text x="43" y="224.9" fill="{C_ESPRESSO}" font-family="'PretendardBold', sans-serif" font-size="4.5" font-weight="700">반려동물용 배변패드 (소형)</text>
    <text x="18" y="235.5" fill="{C_ESPRESSO}" font-family="'PretendardRegular', sans-serif" font-size="3.95">일상 배변 및 실내 위생 관리용 데일리 배변패드</text>

    <line x1="17" y1="242.0" x2="113" y2="242.0" stroke="{C_ESPRESSO}" stroke-width="0.28" stroke-dasharray="1.0 1.6"/>

    <!-- Section 3: 사용방법 (3-step SVG icons) -->
    <rect x="17" y="247.5" width="28" height="8.5" rx="4.25" fill="{C_ORANGE}"/>
    <text x="31" y="253.4" text-anchor="middle" fill="{C_WHITE}" font-family="'PretendardBold', sans-serif" font-size="4.6" font-weight="700">사용방법</text>

    {usage_svg}

    <g fill="{C_ESPRESSO}" font-family="'PretendardSemiBold', sans-serif" font-size="3.85" font-weight="600" text-anchor="middle">
      <text x="33" y="297.0">① 패드를 평평한</text>
      <text x="33" y="302.5">곳에 깔아주세요</text>
      <text x="65" y="297.0">② 반려동물이</text>
      <text x="65" y="302.5">사용하게 해주세요</text>
      <text x="97" y="297.0">③ 사용 후 접어서</text>
      <text x="97" y="302.5">봉투에 버려주세요</text>
    </g>

    <line x1="17" y1="309.5" x2="113" y2="309.5" stroke="{C_ESPRESSO}" stroke-width="0.28" stroke-dasharray="1.0 1.6"/>

    <!-- Section 4: 주의사항 -->
    <rect x="17" y="315" width="28" height="8.5" rx="4.25" fill="{C_ESPRESSO}"/>
    <text x="31" y="320.9" text-anchor="middle" fill="{C_WHITE}" font-family="'PretendardBold', sans-serif" font-size="4.6" font-weight="700">주의사항</text>
    <g fill="{C_ESPRESSO}" font-family="'PretendardRegular', sans-serif" font-size="3.95">
      <text x="18" y="332.0">• 반려동물 배변 용도 외에는 사용하지 마십시오.</text>
      <text x="18" y="339.5">• 화기 및 직사광선, 습기를 피해 보관하십시오.</text>
      <text x="18" y="347.0">• 반려동물이 패드를 뜯거나 삼키지 않도록</text>
      <text x="21" y="352.5">주의하십시오.</text>
      <text x="18" y="360.0">• 물에 녹지 않으므로 변기에 버리지 마십시오.</text>
      <text x="18" y="367.5">• 영유아 및 어린이의 손이 닿지 않는 곳에</text>
      <text x="21" y="373.0">보관하십시오.</text>
    </g>

    <!-- Warm footer inside card -->
    <line x1="17" y1="386" x2="113" y2="386" stroke="{C_ESPRESSO}" stroke-width="0.28" stroke-dasharray="1.0 1.6"/>
    <text x="65" y="397.5" text-anchor="middle" fill="{C_ORANGE}" font-family="'NunitoBold', sans-serif" font-size="4.5" font-weight="700">good care, comfort every day</text>
    <text x="65" y="406.0" text-anchor="middle" fill="{C_ESPRESSO}" font-family="'PretendardBold', sans-serif" font-size="4.0" font-weight="700">GOOD FRIEND · 굿프랜드</text>
  </g>'''


def build_right_side_gusset(x_offset: float = 630.0) -> str:
    """Build Right Side Gusset (130mm wide): 4단 구조 · 사이즈 · 품질표시(7행) · 재활용 마크 · 바코드(중앙 접힘 회피)."""
    cutaway_svg = place_component("pad-cutaway-4layer.svg", "right_cutaway", x=15.5, y=174.0, target_w=50.0)
    size_svg = place_component("pad-size-diagram.svg", "right_size_diag", x=15.5, y=214.0, target_w=39.5)
    # Keep BOTH recycle mark (x=23.5..50.0) and EAN-13 barcode (x=67.0..113.0, GS1 >100%) strictly clear of x=65mm center gusset crease
    recycle_svg = place_component("recycle-mark-kr.svg", "right_recycle", x=23.5, y=359.0, target_w=26.5)
    barcode_svg = place_component("barcode-ean13.svg", "right_barcode", x=67.0, y=362.5, target_w=46.0)

    return f'''  <g id="Layer_Right_Side_130mm" transform="translate({x_offset:.2f}, 0)">
    <!-- Solid Hermès Orange gusset background (0..545mm) -->
    <rect x="0" y="0" width="130" height="545" fill="{C_ORANGE}"/>

    <!-- Rounded Pure White information card inside main 300mm body (y=142..418) -->
    <rect x="9" y="142" width="112" height="276" rx="9" fill="{C_WHITE}"/>

    <!-- Card header -->
    <text x="65" y="153.5" text-anchor="middle" fill="{C_ORANGE}" font-family="'TmoneyRoundWindExtraBold', 'PretendardBold', sans-serif" font-size="5.4" font-weight="800" letter-spacing="0.2">goodday · 굿데이 패드</text>
    <line x1="17" y1="158.0" x2="113" y2="158.0" stroke="{C_ESPRESSO}" stroke-width="0.28" stroke-dasharray="1.0 1.6"/>

    <!-- Section 1: 핵심 장점 (4단 안심 구조) -->
    <rect x="17" y="162.5" width="46" height="8.0" rx="4.0" fill="{C_ORANGE}"/>
    <text x="40" y="168.1" text-anchor="middle" fill="{C_WHITE}" font-family="'PretendardBold', sans-serif" font-size="4.5" font-weight="700">장점 · 4단 안심 구조</text>

    {cutaway_svg}

    <g fill="{C_ESPRESSO}" font-family="'PretendardSemiBold', sans-serif" font-size="3.9" font-weight="600">
      <text x="69" y="181.0">① 부드러운 부직포</text>
      <text x="69" y="188.5">② 백색 플러프 펄프</text>
      <text x="69" y="196.0">③ 고흡수성 수지(SAP)</text>
      <text x="69" y="203.5">④ 화이트 PE 방수막</text>
    </g>

    <line x1="17" y1="210.0" x2="113" y2="210.0" stroke="{C_ESPRESSO}" stroke-width="0.28" stroke-dasharray="1.0 1.6"/>

    <!-- Section 2: 패드 사이즈 & 핵심 스펙 -->
    {size_svg}

    <g id="right_spec_summary">
      <rect x="60" y="219.0" width="53" height="35.0" rx="5" fill="{C_WHITE}" stroke="{C_ESPRESSO}" stroke-width="0.4"/>
      <text x="86.5" y="228.5" text-anchor="middle" fill="{C_ORANGE}" font-family="'TmoneyRoundWindExtraBold', sans-serif" font-size="4.8" font-weight="800">소형 · 100매</text>
      <text x="86.5" y="237.0" text-anchor="middle" fill="{C_ESPRESSO}" font-family="'TmoneyRoundWindExtraBold', sans-serif" font-size="6.1" font-weight="800">40×50cm</text>
      <text x="86.5" y="244.5" text-anchor="middle" fill="{C_ESPRESSO}" font-family="'PretendardRegular', sans-serif" font-size="3.9">흡수면 34×43cm</text>
      <text x="86.5" y="250.8" text-anchor="middle" fill="{C_ORANGE}" font-family="'PretendardBold', sans-serif" font-size="4.0" font-weight="700">20g · SAP 2g · 무향</text>
    </g>

    <line x1="17" y1="264.0" x2="113" y2="264.0" stroke="{C_ESPRESSO}" stroke-width="0.28" stroke-dasharray="1.0 1.6"/>

    <!-- Section 3: 품질표시 (유통 필수 7행 완비) -->
    <rect x="17" y="268.0" width="28" height="8.0" rx="4.0" fill="{C_ESPRESSO}"/>
    <text x="31" y="273.6" text-anchor="middle" fill="{C_WHITE}" font-family="'PretendardBold', sans-serif" font-size="4.5" font-weight="700">품질표시</text>

    <g id="right_quality_table">
      <rect x="17" y="279.5" width="96" height="71.0" rx="4" fill="{C_WHITE}" stroke="{C_ESPRESSO}" stroke-width="0.4"/>
      <!-- Soft dotted row dividers (strict 3-color lightweight hairline) -->
      <line x1="17" y1="288.5" x2="113" y2="288.5" stroke="{C_ESPRESSO}" stroke-width="0.26" stroke-dasharray="1.0 1.4"/>
      <line x1="17" y1="297.5" x2="113" y2="297.5" stroke="{C_ESPRESSO}" stroke-width="0.26" stroke-dasharray="1.0 1.4"/>
      <line x1="17" y1="306.5" x2="113" y2="306.5" stroke="{C_ESPRESSO}" stroke-width="0.26" stroke-dasharray="1.0 1.4"/>
      <line x1="17" y1="320.5" x2="113" y2="320.5" stroke="{C_ESPRESSO}" stroke-width="0.26" stroke-dasharray="1.0 1.4"/>
      <line x1="17" y1="329.5" x2="113" y2="329.5" stroke="{C_ESPRESSO}" stroke-width="0.26" stroke-dasharray="1.0 1.4"/>
      <line x1="17" y1="338.5" x2="113" y2="338.5" stroke="{C_ESPRESSO}" stroke-width="0.26" stroke-dasharray="1.0 1.4"/>
      <!-- Column divider -->
      <line x1="40.5" y1="279.5" x2="40.5" y2="350.5" stroke="{C_ESPRESSO}" stroke-width="0.26" stroke-dasharray="1.0 1.4"/>

      <!-- Row labels (strict 3-color dark ink Bold for crisp legal readability) -->
      <g fill="{C_ESPRESSO}" font-family="'PretendardBold', sans-serif" font-size="3.7" font-weight="700">
        <text x="19.5" y="285.3">제품명</text>
        <text x="19.5" y="294.3">품목/용도</text>
        <text x="19.5" y="303.3">규격/매수</text>
        <text x="19.5" y="314.8">원재료</text>
        <text x="19.5" y="326.3">제조국</text>
        <text x="19.5" y="335.3">제조연월일</text>
        <text x="19.5" y="345.8">수입·판매원</text>
      </g>
      <!-- Row values (Regular weight for clean hierarchy against Bold labels) -->
      <g fill="{C_ESPRESSO}" font-family="'PretendardRegular', sans-serif" font-size="3.7" font-weight="400">
        <text x="43.0" y="285.3">굿데이 패드 (소형)</text>
        <text x="43.0" y="294.3">반려동물용 배변패드 (무향)</text>
        <text x="43.0" y="303.3">40×50cm (흡수면 34×43cm) · 100매</text>
        <text x="43.0" y="312.3">부직포, 백색 플러프 펄프,</text>
        <text x="43.0" y="317.8">고흡수성 수지(SAP), PE 필름</text>
        <text x="43.0" y="326.3">중국 (MADE IN CHINA)</text>
        <text x="43.0" y="335.3">포장재 별도 표기</text>
        <text x="43.0" y="343.6">굿프랜드 (GOOD FRIEND)</text>
        <text x="43.0" y="348.4">주소 · 고객센터 별도 표기</text>
      </g>
    </g>

    <!-- Section 4: Recycling Logo (Left half) + Retail EAN-13 Barcode (Right half, clear of x=65mm crease) -->
    {recycle_svg}
    {barcode_svg}

    <text x="65" y="399.5" text-anchor="middle" fill="{C_ESPRESSO}" font-family="'PretendardRegular', sans-serif" font-size="3.45">포장재질 : 폴리에틸렌(PE) · 본 제품은 소비자분쟁해결기준에 의거</text>
    <text x="65" y="405.0" text-anchor="middle" fill="{C_ESPRESSO}" font-family="'PretendardRegular', sans-serif" font-size="3.45">교환 또는 보상받을 수 있습니다.</text>
  </g>'''


def build_dieline_guides_layer() -> str:
    """Exact non-printing factory dieline overlay matching 4050 20 2 100片包装袋尺寸图 (760x545mm)."""
    cyan = "#00AEEF"
    red = "#E53935"
    return f'''  <g id="Layer_Dieline_Guides" fill="none">
    <!-- Outer trim boundary (760 x 545 mm) -->
    <rect x="0.3" y="0.3" width="759.4" height="544.4" stroke="{red}" stroke-width="0.7"/>

    <!-- Vertical panel fold lines (250 | 130 | 250 | 130 = 760mm) -->
    <line x1="250" y1="0" x2="250" y2="545" stroke="{cyan}" stroke-width="0.6" stroke-dasharray="4 3"/>
    <line x1="380" y1="0" x2="380" y2="545" stroke="{cyan}" stroke-width="0.6" stroke-dasharray="4 3"/>
    <line x1="630" y1="0" x2="630" y2="545" stroke="{cyan}" stroke-width="0.6" stroke-dasharray="4 3"/>

    <!-- Horizontal structural fold lines (65 | 65 | 300 | 65 | 50 = 545mm) -->
    <line x1="0" y1="65" x2="760" y2="65" stroke="{cyan}" stroke-width="0.6" stroke-dasharray="4 3"/>
    <line x1="0" y1="130" x2="760" y2="130" stroke="{cyan}" stroke-width="0.6" stroke-dasharray="4 3"/>
    <line x1="0" y1="430" x2="760" y2="430" stroke="{cyan}" stroke-width="0.6" stroke-dasharray="4 3"/>
    <line x1="0" y1="495" x2="760" y2="495" stroke="{cyan}" stroke-width="0.6" stroke-dasharray="4 3"/>

    <!-- Die-cut carry handle slot guides (Front x=125 & Back x=505, centered in top 65mm lip) -->
    <rect x="89" y="23" width="72" height="19" rx="9.5" stroke="{red}" stroke-width="0.8" stroke-dasharray="3 2"/>
    <rect x="469" y="23" width="72" height="19" rx="9.5" stroke="{red}" stroke-width="0.8" stroke-dasharray="3 2"/>

    <!-- Dimension & zone badges (non-printing technical reference) -->
    <g font-family="'NanumSquareRoundEB', sans-serif" font-size="6.2" font-weight="800" text-anchor="middle">
      <rect x="92" y="4" width="66" height="11" rx="3" fill="#FFFFFF" fill-opacity="0.88"/>
      <text x="125" y="11.8" fill="{cyan}">전면 FRONT · 250mm</text>

      <rect x="282" y="4" width="66" height="11" rx="3" fill="#FFFFFF" fill-opacity="0.88"/>
      <text x="315" y="11.8" fill="{cyan}">좌측면 SIDE · 130mm</text>

      <rect x="472" y="4" width="66" height="11" rx="3" fill="#FFFFFF" fill-opacity="0.88"/>
      <text x="505" y="11.8" fill="{cyan}">후면 BACK · 250mm</text>

      <rect x="662" y="4" width="66" height="11" rx="3" fill="#FFFFFF" fill-opacity="0.88"/>
      <text x="695" y="11.8" fill="{cyan}">우측면 SIDE · 130mm</text>
    </g>

    <!-- Vertical height band labels along left edge -->
    <g font-family="'NanumSquareRoundB', sans-serif" font-size="5.2" font-weight="700">
      <rect x="3" y="26" width="38" height="10" rx="2.5" fill="#FFFFFF" fill-opacity="0.88"/>
      <text x="22" y="33" text-anchor="middle" fill="{cyan}">손잡이 65mm</text>

      <rect x="3" y="92" width="38" height="10" rx="2.5" fill="#FFFFFF" fill-opacity="0.88"/>
      <text x="22" y="99" text-anchor="middle" fill="{cyan}">상단접지 65mm</text>

      <rect x="3" y="133" width="38" height="10" rx="2.5" fill="#FFFFFF" fill-opacity="0.88"/>
      <text x="22" y="140" text-anchor="middle" fill="{red}">본체 300mm</text>

      <rect x="3" y="457" width="38" height="10" rx="2.5" fill="#FFFFFF" fill-opacity="0.88"/>
      <text x="22" y="464" text-anchor="middle" fill="{cyan}">하단접지 65mm</text>

      <rect x="3" y="515" width="38" height="10" rx="2.5" fill="#FFFFFF" fill-opacity="0.88"/>
      <text x="22" y="522" text-anchor="middle" fill="{cyan}">실링 50mm</text>
    </g>
  </g>'''


def compose_svg(include_dieline: bool, embed_fonts_b64: bool = False) -> str:
    font_css = build_font_css(embed_base64=embed_fonts_b64)
    front_xml = build_wide_face_panel("Layer_Front_250mm", 0.0)
    left_xml = build_left_side_gusset(250.0)
    back_xml = build_wide_face_panel("Layer_Back_250mm", 380.0)
    right_xml = build_right_side_gusset(630.0)
    dieline_xml = build_dieline_guides_layer() if include_dieline else ""

    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg"
     width="760mm" height="545mm"
     viewBox="0 0 760 545">
  <defs>
    <style>
    {font_css}
    </style>
  </defs>

{front_xml}

{left_xml}

{back_xml}

{right_xml}

{dieline_xml}
</svg>
'''


def verify_strict_3_colors(svg_text: str, label: str = "print SVG") -> None:
    """Hard gate: assert print SVG uses ONLY the 3 approved solid hex colors and zero opacity."""
    # Ignore XML comments when checking colors
    stripped = re.sub(r"<!--.*?-->", "", svg_text, flags=re.S)
    hex_hits = [m.upper() for m in re.findall(r"#[0-9a-fA-F]{3,6}\b", stripped)]
    unique_colors = set(hex_hits)
    extra = unique_colors - ALLOWED_PRINT_COLORS
    assert not extra, (
        f"[COLOR GATE FAILED] {label} contains unauthorized colors: {sorted(extra)}. "
        f"Allowed 3 colors: {sorted(ALLOWED_PRINT_COLORS)}"
    )
    opacity_hits = re.findall(r'\b(?:fill-|stroke-)?opacity\s*=\s*"([^"]+)"', stripped)
    non_opaque = [v for v in opacity_hits if v not in ("1", "1.0")]
    assert not non_opaque, (
        f"[OPACITY GATE FAILED] {label} contains non-solid opacity values: {non_opaque}"
    )
    counts = {c: hex_hits.count(c) for c in sorted(unique_colors)}
    print(f"[PASS] Strict 3-color gate ({label}): {len(unique_colors)} colors -> {counts} | opacity=0")


def chrome_render_pdf(svg_path: Path, pdf_path: Path, browser_bin: str) -> None:
    """Wrap exact 760x545mm SVG in zero-margin HTML and export pure vector PDF via headless Chromium."""
    svg_text = svg_path.read_text(encoding="utf-8")
    svg_inline = re.sub(r"^<\?xml[^>]*\?>\s*", "", svg_text)
    html = f'''<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <base href="{BASE_DIR.resolve().as_uri()}/">
  <style>
    @page {{ size: 760mm 545mm; margin: 0; }}
    html, body {{
      margin: 0;
      padding: 0;
      width: 760mm;
      height: 545mm;
      overflow: hidden;
      background: #FFFFFF;
    }}
    svg {{
      display: block;
      width: 760mm;
      height: 545mm;
    }}
  </style>
</head>
<body>
{svg_inline}
</body>
</html>
'''
    with tempfile.TemporaryDirectory(prefix="safeon_pdf_", ignore_cleanup_errors=True) as td:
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


def chrome_render_png(
    svg_path: Path, png_path: Path, view_box: str, win_w: int, win_h: int, browser_bin: str
) -> None:
    """Render full or zoomed crop of the master SVG to PNG via headless Chromium."""
    svg_text = svg_path.read_text(encoding="utf-8")
    svg_inline = re.sub(r"^<\?xml[^>]*\?>\s*", "", svg_text)
    svg_inline = re.sub(
        r"<svg\b[^>]*>",
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view_box}" style="width:{win_w}px;height:{win_h}px;display:block;">',
        svg_inline,
        count=1,
        flags=re.S,
    )
    html = f'''<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <base href="{BASE_DIR.resolve().as_uri()}/">
  <style>html, body {{ margin: 0; padding: 0; background: #FFFFFF; overflow: hidden; }}</style>
</head>
<body>
{svg_inline}
</body>
</html>
'''
    with tempfile.TemporaryDirectory(prefix="safeon_png_", ignore_cleanup_errors=True) as td:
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
            f"--window-size={win_w},{win_h}",
            tmp_html.resolve().as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if res.returncode != 0 or not png_path.is_file():
            cmd[1] = "--headless"
            subprocess.run(cmd, check=True, capture_output=True, text=True, encoding="utf-8", errors="replace")


def set_exact_mm_box_and_verify(pdf_path: Path, target_w_mm: float = 760.0, target_h_mm: float = 545.0) -> None:
    """Ensure exact millimeter MediaBox/CropBox (760.00 x 545.00mm) and verify pure vector + embedded fonts."""
    reader = PdfReader(str(pdf_path))
    writer = PdfWriter()
    page = reader.pages[0]
    exact_w_pt = target_w_mm * 72.0 / 25.4
    exact_h_pt = target_h_mm * 72.0 / 25.4
    exact_rect = RectangleObject([0.0, 0.0, exact_w_pt, exact_h_pt])
    page.mediabox = exact_rect
    page.cropbox = exact_rect
    writer.add_page(page)
    with pdf_path.open("wb") as f:
        writer.write(f)

    r2 = PdfReader(str(pdf_path))
    p0 = r2.pages[0]
    box = p0.mediabox
    w_mm = float(box.width) * 25.4 / 72.0
    h_mm = float(box.height) * 25.4 / 72.0
    resources = p0.get("/Resources", {})
    fonts = list(resources.get("/Font", {}).keys()) if "/Font" in resources else []
    xobjs = list(resources.get("/XObject", {}).keys()) if "/XObject" in resources else []
    print(
        f"Verified {pdf_path.name}: {len(r2.pages)} page(s), {w_mm:.2f}mm x {h_mm:.2f}mm, "
        f"embedded_fonts={len(fonts)}, raster_xobjects={len(xobjs)}"
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Compose SafeOn Pad 760x545mm strict 3-color SVG and export PDF/.ai + PNG previews (macOS/Windows)."
    )
    parser.add_argument(
        "--skip-previews",
        action="store_true",
        help="Skip rendering PNG preview images (faster rebuild).",
    )
    args = parser.parse_args()

    browser_bin = find_chromium_binary()
    svg_print = BASE_DIR / "safeon-pad-4050-100p-print.svg"
    svg_dieline = BASE_DIR / "safeon-pad-4050-100p-with-dieline.svg"

    print_svg_text = compose_svg(include_dieline=False, embed_fonts_b64=False)
    verify_strict_3_colors(print_svg_text, label=svg_print.name)

    dieline_svg_text = compose_svg(include_dieline=True, embed_fonts_b64=False)
    svg_print.write_text(print_svg_text, encoding="utf-8")
    svg_dieline.write_text(dieline_svg_text, encoding="utf-8")
    print(f"Wrote {svg_print.name} & {svg_dieline.name}")

    pdf_print = BASE_DIR / "safeon-pad-4050-100p-print.pdf"
    pdf_dieline = BASE_DIR / "safeon-pad-4050-100p-with-dieline.pdf"
    ai_print = BASE_DIR / "safeon-pad-4050-100p-print.ai"
    ai_dieline = BASE_DIR / "safeon-pad-4050-100p-with-dieline.ai"

    chrome_render_pdf(svg_print, pdf_print, browser_bin)
    chrome_render_pdf(svg_dieline, pdf_dieline, browser_bin)
    set_exact_mm_box_and_verify(pdf_print)
    set_exact_mm_box_and_verify(pdf_dieline)
    shutil.copyfile(pdf_print, ai_print)
    shutil.copyfile(pdf_dieline, ai_dieline)
    print(f"Exported Adobe Illustrator files: {ai_print.name}, {ai_dieline.name}")

    if not args.skip_previews:
        chrome_render_png(svg_dieline, BASE_DIR / "_preview_full_with_dieline.png", "0 0 760 545", 1520, 1090, browser_bin)
        chrome_render_png(svg_print, BASE_DIR / "_preview_full_print.png", "0 0 760 545", 1520, 1090, browser_bin)
        chrome_render_png(svg_print, BASE_DIR / "_preview_zoom_front.png", "0 130 250 300", 1000, 1200, browser_bin)
        chrome_render_png(svg_print, BASE_DIR / "_preview_zoom_left_side.png", "250 132 130 295", 780, 1770, browser_bin)
        chrome_render_png(svg_print, BASE_DIR / "_preview_zoom_right_side.png", "630 132 130 295", 780, 1770, browser_bin)

        ref_face = BASE_DIR / "_ref_front_face_250x300.png"
        svg_front_png = BASE_DIR / "_preview_zoom_front.png"
        if ref_face.exists() and svg_front_png.exists():
            from PIL import Image, ImageDraw

            with Image.open(ref_face) as r_im, Image.open(svg_front_png) as s_im:
                im_ref = r_im.convert("RGBA").resize((500, 600), Image.Resampling.LANCZOS)
                im_svg = s_im.convert("RGBA").resize((500, 600), Image.Resampling.LANCZOS)
            im_ovl = Image.blend(im_ref, im_svg, alpha=0.52)
            sheet = Image.new("RGB", (1580, 680), (30, 27, 25))
            draw = ImageDraw.Draw(sheet)
            sheet.paste(im_ref.convert("RGB"), (20, 56))
            sheet.paste(im_svg.convert("RGB"), (540, 56))
            sheet.paste(im_ovl.convert("RGB"), (1060, 56))
            draw.text((20, 22), "1. Original Reference (250x300mm)", fill=(255, 255, 255))
            draw.text((540, 22), "2. Strict 3-Color SVG Front (250x300mm)", fill=(255, 255, 255))
            draw.text((1060, 22), "3. 52% Direct Alignment Overlay", fill=(255, 255, 255))
            sheet.save(BASE_DIR / "_verify_front_1to1_overlay.png")
        print("Rendered full and zoomed inspection PNGs.")


if __name__ == "__main__":
    main()
