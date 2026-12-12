#!/usr/bin/env python3
"""Generate a scan-valid, Illustrator-ready EAN-13 barcode SVG component (cross-platform)."""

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


def compute_ean13_check_digit(first12: str) -> str:
    total = sum(int(d) * (1 if i % 2 == 0 else 3) for i, d in enumerate(first12))
    return str((10 - (total % 10)) % 10)


def build_ean13_svg(code12: str = "880970123456", color: str = "#4E3629") -> str:
    check = compute_ean13_check_digit(code12)
    full = code12 + check
    first = full[0]
    left = full[1:7]
    right = full[7:13]
    parity_pattern = PARITY[first]

    bits = ["101"]  # start guard (3 modules)
    for digit, p in zip(left, parity_pattern):
        bits.append(L_CODES[digit] if p == "L" else G_CODES[digit])
    bits.append("01010")  # center guard (5 modules)
    for digit in right:
        bits.append(R_CODES[digit])
    bits.append("101")  # end guard (3 modules)

    pattern = "".join(bits)
    assert len(pattern) == 95

    # ViewBox: 120 x 62 (with generous white quiet zone)
    mod_w = 1.0
    x0 = 15.0
    y0 = 6.0
    bar_h_normal = 40.0
    bar_h_guard = 45.0

    guard_indices = set(range(0, 3)) | set(range(45, 50)) | set(range(92, 95))

    rects = []
    i = 0
    while i < len(pattern):
        if pattern[i] == "1":
            is_guard = i in guard_indices
            j = i
            while j < len(pattern) and pattern[j] == "1" and (j in guard_indices) == is_guard:
                j += 1
            x = x0 + i * mod_w
            w = (j - i) * mod_w
            h = bar_h_guard if is_guard else bar_h_normal
            rects.append(f'    <rect x="{x:.2f}" y="{y0:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{color}"/>')
            i = j
        else:
            i += 1

    bars_xml = "\n".join(rects)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 62" width="120" height="62">
  <g id="ean13-barcode">
    <rect x="0" y="0" width="120" height="62" rx="4" fill="#FFFFFF"/>
{bars_xml}
    <g fill="{color}" font-family="'NanumSquareRoundB', 'Apple SD Gothic Neo', monospace" font-size="9.2" font-weight="700" text-anchor="middle">
      <text x="9.5" y="55.5">{first}</text>
      <text x="39.0" y="55.5" letter-spacing="1.6">{left}</text>
      <text x="85.5" y="55.5" letter-spacing="1.6">{right}</text>
    </g>
  </g>
</svg>
'''
    return svg, full


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a scan-valid EAN-13 barcode SVG component.")
    parser.add_argument("--code", default="880970123456", help="First 12 digits of the EAN-13 code (check digit is computed automatically).")
    parser.add_argument("--color", default="#4E3629", help="Hex ink color for bars and digits (default: #4E3629).")
    args = parser.parse_args()

    out_path = Path(__file__).resolve().parent / "components" / "barcode-ean13.svg"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    svg_text, full_code = build_ean13_svg(args.code, args.color)
    out_path.write_text(svg_text, encoding="utf-8")
    print(f"Generated valid EAN-13 ({full_code}) -> {out_path}")


if __name__ == "__main__":
    main()
