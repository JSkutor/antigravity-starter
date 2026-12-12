#!/usr/bin/env python3
"""Generate a scan-valid GS1 EAN-13 barcode SVG sized in physical mm with K100 black and quiet zones."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

L_CODES = {
    "0": "0001101", "1": "0011001", "2": "0010011", "3": "0111101", "4": "0100011",
    "5": "0110001", "6": "0101111", "7": "0111011", "8": "0110111", "9": "0001011",
}
G_CODES = {
    "0": "0100111", "1": "0110011", "2": "0011011", "3": "0100001", "4": "0011101",
    "5": "0111001", "6": "0000101", "7": "0010001", "8": "0001001", "9": "0010111",
}
R_CODES = {
    "0": "1110010", "1": "1100110", "2": "1101100", "3": "1000010", "4": "1011100",
    "5": "1001110", "6": "1010000", "7": "1000100", "8": "1001000", "9": "1110100",
}
PARITY = {
    "0": "LLLLLL", "1": "LLGLGG", "2": "LLGGLG", "3": "LLGGGL", "4": "LGLLGG",
    "5": "LGGLLG", "6": "LGGGLL", "7": "LGLGLG", "8": "LGLGGL", "9": "LGGLGL",
}
KNOWN_SAMPLE_PREFIXES = ("880970123456", "000000000000", "123456789012", "880000000000")


def compute_ean13_check_digit(first12: str) -> str:
    if len(first12) != 12 or not first12.isdigit():
        raise ValueError(f"Expected 12 numeric digits, got: {first12!r}")
    total = sum(int(d) * (1 if i % 2 == 0 else 3) for i, d in enumerate(first12))
    return str((10 - (total % 10)) % 10)


def build_ean13_svg(
    code: str,
    width_mm: float = 37.29,
    height_mm: float = 22.0,
    color: str = "#000000",
    font_family: str = "Pretendard",
    is_sample: bool = False,
) -> tuple[str, str]:
    digits = "".join(ch for ch in code if ch.isdigit())
    if len(digits) == 12:
        full = digits + compute_ean13_check_digit(digits)
    elif len(digits) == 13:
        expected = compute_ean13_check_digit(digits[:12])
        if digits[12] != expected:
            raise ValueError(
                f"Invalid EAN-13 check digit for {digits}: expected final digit '{expected}', got '{digits[12]}'"
            )
        full = digits
    else:
        raise ValueError(f"EAN-13 requires 12 or 13 digits, got {len(digits)} ({code!r})")

    first, left, right = full[0], full[1:7], full[7:13]
    bits = ["101"]
    for digit, p in zip(left, PARITY[first]):
        bits.append(L_CODES[digit] if p == "L" else G_CODES[digit])
    bits.append("01010")
    for digit in right:
        bits.append(R_CODES[digit])
    bits.append("101")
    pattern = "".join(bits)
    assert len(pattern) == 95

    # GS1 standard horizontal module layout: 11 left quiet + 95 bars + 7 right quiet = 113 modules
    left_quiet = 11.0
    total_modules = 113.0
    mod_w = width_mm / total_modules
    pad_top = height_mm * 0.08
    bar_h_normal = height_mm * 0.67
    bar_h_guard = height_mm * 0.75
    text_y = height_mm * 0.94
    font_size = max(2.2, height_mm * 0.145)

    guard_indices = set(range(0, 3)) | set(range(45, 50)) | set(range(92, 95))
    rects: list[str] = []
    i = 0
    while i < len(pattern):
        if pattern[i] == "1":
            is_guard = i in guard_indices
            j = i
            while j < len(pattern) and pattern[j] == "1" and (j in guard_indices) == is_guard:
                j += 1
            x = (left_quiet + i) * mod_w
            w = (j - i) * mod_w
            h = bar_h_guard if is_guard else bar_h_normal
            rects.append(f'    <rect x="{x:.3f}" y="{pad_top:.3f}" width="{w:.3f}" height="{h:.3f}" fill="{color}"/>')
            i = j
        else:
            i += 1

    sample_flag = is_sample or any(full.startswith(p) for p in KNOWN_SAMPLE_PREFIXES)
    sample_attr = ' data-sample-barcode="true"' if sample_flag else ""
    bars_xml = "\n".join(rects)

    x_first = left_quiet * 0.50 * mod_w
    x_left = (left_quiet + 24.0) * mod_w
    x_right = (left_quiet + 71.0) * mod_w

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width_mm:.2f}mm" height="{height_mm:.2f}mm" viewBox="0 0 {width_mm:.2f} {height_mm:.2f}">
  <g id="ean13_barcode" data-ean13="{full}"{sample_attr}>
    <rect x="0" y="0" width="{width_mm:.2f}" height="{height_mm:.2f}" fill="#FFFFFF"/>
{bars_xml}
    <g fill="{color}" font-family="{font_family}" font-size="{font_size:.2f}" font-weight="700" text-anchor="middle">
      <text x="{x_first:.2f}" y="{text_y:.2f}">{first}</text>
      <text x="{x_left:.2f}" y="{text_y:.2f}" letter-spacing="{mod_w * 0.55:.2f}">{left}</text>
      <text x="{x_right:.2f}" y="{text_y:.2f}" letter-spacing="{mod_w * 0.55:.2f}">{right}</text>
    </g>
  </g>
</svg>
'''
    return svg, full


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a scan-valid GS1 EAN-13 SVG component sized in mm.")
    parser.add_argument("code", help="12-digit base or full 13-digit EAN-13 number (hyphens/spaces allowed).")
    parser.add_argument("--out", type=Path, required=True, help="Output SVG path.")
    parser.add_argument("--width-mm", type=float, default=37.29, help="Physical width in mm (100%% GS1 = 37.29mm; min 80%% = 29.83mm).")
    parser.add_argument("--height-mm", type=float, default=22.0, help="Physical height in mm (default: 22.0mm).")
    parser.add_argument("--color", default="#000000", help="Bar color hex (default: #000000 for K100).")
    parser.add_argument("--font-family", default="Pretendard", help="Digit font family (default: Pretendard).")
    parser.add_argument("--sample", action="store_true", help="Explicitly flag this barcode as a temporary sample.")
    args = parser.parse_args()

    if args.width_mm < 29.83:
        print(f"WARNING: Barcode width {args.width_mm:.2f}mm is below GS1 80% minimum (29.83mm).")

    svg_text, full_code = build_ean13_svg(
        code=args.code,
        width_mm=args.width_mm,
        height_mm=args.height_mm,
        color=args.color,
        font_family=args.font_family,
        is_sample=args.sample,
    )
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(svg_text, encoding="utf-8")
    print(f"Generated valid EAN-13 ({full_code}, {args.width_mm:.2f}x{args.height_mm:.2f}mm) -> {args.out}")


if __name__ == "__main__":
    main()
