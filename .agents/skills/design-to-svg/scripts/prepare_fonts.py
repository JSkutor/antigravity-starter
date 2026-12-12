#!/usr/bin/env python3
"""Normalize commercial fonts (.woff/.woff2/Variable -> static TTF/OTF) and extract exact OS/PostScript names."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# Known fonts with explicit BI/CI / logo prohibition in Korean commercial licenses
BICI_BANNED_KEYWORDS = ("tmoney", "티머니")


def get_name_record(tt: TTFont, name_id: int) -> str | None:
    name_table = tt["name"]
    # Prefer Windows Unicode BMP (3, 1, 0x0409) then Mac/Unicode
    for pid, eid, lid in ((3, 1, 0x0409), (3, 1, 0x0412), (0, 3, 0), (1, 0, 0)):
        rec = name_table.getName(name_id, pid, eid, lid)
        if rec:
            try:
                return rec.toUnicode().strip()
            except Exception:
                pass
    for rec in name_table.names:
        if rec.nameID == name_id:
            try:
                return rec.toUnicode().strip()
            except Exception:
                continue
    return None


def inspect_font(font_path: Path) -> dict[str, Any]:
    tt = TTFont(font_path)
    family = get_name_record(tt, 1) or font_path.stem
    subfamily = get_name_record(tt, 2) or "Regular"
    full_name = get_name_record(tt, 4) or f"{family} {subfamily}".strip()
    ps_name = get_name_record(tt, 6) or font_path.stem
    pref_family = get_name_record(tt, 16) or family
    weight = int(tt["OS/2"].usWeightClass) if "OS/2" in tt else 400
    is_var = "fvar" in tt

    lower_blob = f"{font_path.stem} {family} {pref_family} {ps_name}".lower()
    bici_warning = any(k in lower_blob for k in BICI_BANNED_KEYWORDS)

    aliases = sorted({
        a for a in (font_path.stem, family, pref_family, ps_name, full_name, ps_name.replace("-", "")) if a
    })

    return {
        "file": font_path.name,
        "path": str(font_path.resolve()),
        "stem": font_path.stem,
        "family": family,
        "preferred_family": pref_family,
        "subfamily": subfamily,
        "full_name": full_name,
        "postscript_name": ps_name,
        "weight": weight,
        "is_variable": is_var,
        "bici_warning": bici_warning,
        "aliases": aliases,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Convert WOFF/Variable fonts to static TTF/OTF and write font_manifest.json with OS/PostScript names."
    )
    parser.add_argument("fonts_dir", type=Path, help="Directory containing font files (.ttf/.otf/.woff/.woff2).")
    parser.add_argument(
        "--weights",
        default="400,600,700,800",
        help="Comma-separated weights to instantiate if Variable Fonts are present (default: 400,600,700,800).",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=None,
        help="Output manifest JSON path (default: <fonts_dir>/font_manifest.json).",
    )
    args = parser.parse_args()

    fonts_dir = args.fonts_dir.resolve()
    if not fonts_dir.is_dir():
        raise SystemExit(f"Fonts directory not found: {fonts_dir}")

    weights = [int(w.strip()) for w in args.weights.split(",") if w.strip()]
    weight_labels = {300: "Light", 400: "Regular", 500: "Medium", 600: "SemiBold", 700: "Bold", 800: "ExtraBold", 900: "Black"}

    # Step 1: Decompress .woff / .woff2 into static .ttf / .otf
    for ext in ("*.woff", "*.woff2"):
        for src in sorted(fonts_dir.glob(ext)):
            tt = TTFont(src)
            out_ext = ".otf" if tt.sfntVersion == "OTTO" else ".ttf"
            dst = fonts_dir / f"{src.stem}{out_ext}"
            if not dst.exists():
                tt.flavor = None
                tt.save(dst)
                print(f"Decompressed {src.name} -> {dst.name}")

    # Step 2: Instantiate variable TTF/OTF files into static weights
    for ext in ("*.ttf", "*.otf"):
        for src in sorted(fonts_dir.glob(ext)):
            tt = TTFont(src)
            if "fvar" not in tt:
                continue
            axes = {a.axisTag: (a.minValue, a.maxValue) for a in tt["fvar"].axes}
            if "wght" not in axes:
                continue
            lo, hi = axes["wght"]
            base_stem = src.stem.replace("-Variable", "").replace("_Variable", "").replace("Variable", "")
            for w in weights:
                if lo <= w <= hi:
                    label = weight_labels.get(w, f"W{w}")
                    dst = fonts_dir / f"{base_stem}-{label}{src.suffix}"
                    if not dst.exists():
                        inst = instantiateVariableFont(TTFont(src), {"wght": w}, inplace=False)
                        inst.save(dst)
                        print(f"Instantiated variable {src.name} (wght={w}) -> {dst.name}")

    # Step 3: Build manifest of all static TTF/OTF fonts
    entries: list[dict[str, Any]] = []
    warnings: list[str] = []
    for ext in ("*.ttf", "*.otf"):
        for fp in sorted(fonts_dir.glob(ext)):
            info = inspect_font(fp)
            if info["is_variable"]:
                continue
            entries.append(info)
            if info["bici_warning"]:
                msg = (
                    f"LICENSE WARNING: '{info['file']}' ({info['family']}) restricts BI/CI/logo usage. "
                    "Replace with Cafe24 Ssurround, NanumSquareRound, Pretendard, or Gmarket Sans for brand/product logos."
                )
                warnings.append(msg)
                print(msg)

    out_path = args.out or (fonts_dir / "font_manifest.json")
    manifest = {
        "fonts_dir": str(fonts_dir),
        "font_count": len(entries),
        "warnings": warnings,
        "fonts": entries,
    }
    out_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {out_path} ({len(entries)} static fonts indexed).")


if __name__ == "__main__":
    main()
