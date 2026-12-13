#!/usr/bin/env python3
"""
Antigravity Starter Kit — Environment & Per-Skill Compatibility Doctor

Audits Python/uv toolchain, UTF-8 Korean file I/O, Korean system fonts (for charts/icons),
OneDrive path hazards, installed browsers, Antigravity session DB readability, and Windows
WebView2/Win32 readiness across all 13 starter kit skills. Optionally writes `.local_env.json`
so the agent never has to guess machine-specific paths or mutate `SKILL.md` files.
"""

import argparse
import importlib
import json
import os
import platform
import shutil
import sqlite3
import subprocess
import sys
import tomllib
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
PROFILE_PATH = ROOT / ".local_env.json"
REQUIRED_DIRS = ["input", "output", "apps", "extensions"]

CORE_PACKAGES = {
    "httpx": "HTTP client",
    "bs4": "HTML parser (beautifulsoup4)",
    "openpyxl": "Excel reader/writer",
    "pypdf": "PDF toolkit",
    "PIL": "Image processing (pillow)",
}

OPTIONAL_GROUPS = {
    "crawler": ["playwright", "lxml", "pandas"],
    "docs": ["pandas", "docx", "pptx", "pdfplumber", "matplotlib"],
    "windows-app": ["webview", "pystray", "PyInstaller", "pyperclip", "mss", "watchdog"],
    "vector": ["uharfbuzz", "fontTools", "pikepdf"],
    "media": ["imageio_ffmpeg"],
}


def find_uv_executable() -> str | None:
    """Find `uv` on PATH or in standard per-user installation locations."""
    found = shutil.which("uv")
    if found:
        return str(Path(found).resolve())

    home = Path.home()
    candidates: list[Path] = []
    if sys.platform == "win32":
        local_app = Path(os.environ.get("LOCALAPPDATA", home / "AppData" / "Local"))
        roaming_app = Path(os.environ.get("APPDATA", home / "AppData" / "Roaming"))
        candidates.extend([
            home / ".local" / "bin" / "uv.exe",
            home / ".cargo" / "bin" / "uv.exe",
            local_app / "Microsoft" / "WinGet" / "Links" / "uv.exe",
            local_app / "uv" / "uv.exe",
            roaming_app / "Python" / "Scripts" / "uv.exe",
        ])
    else:
        candidates.extend([
            home / ".local" / "bin" / "uv",
            home / ".cargo" / "bin" / "uv",
            Path("/opt/homebrew/bin/uv"),
            Path("/usr/local/bin/uv"),
        ])

    for c in candidates:
        if c.is_file():
            return str(c)
    return None


def detect_korean_font() -> dict[str, str | None]:
    """Locate an installed Korean system font so matplotlib/Pillow never render tofu boxes."""
    if sys.platform == "win32":
        win_fonts = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
        candidates = [
            (win_fonts / "malgun.ttf", "Malgun Gothic"),
            (win_fonts / "malgunbd.ttf", "Malgun Gothic"),
            (win_fonts / "NanumGothic.ttf", "NanumGothic"),
            (win_fonts / "gulim.ttc", "Gulim"),
        ]
    elif sys.platform == "darwin":
        candidates = [
            (Path("/System/Library/Fonts/AppleSDGothicNeo.ttc"), "Apple SD Gothic Neo"),
            (Path("/System/Library/Fonts/Supplemental/AppleGothic.ttf"), "AppleGothic"),
            (Path.home() / "Library/Fonts/NanumGothic.ttf", "NanumGothic"),
        ]
    else:
        candidates = [
            (Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"), "Noto Sans CJK KR"),
            (Path("/usr/share/fonts/truetype/nanum/NanumGothic.ttf"), "NanumGothic"),
        ]

    for font_path, family in candidates:
        if font_path.is_file():
            return {"path": str(font_path), "family": family}
    return {"path": None, "family": None}


def detect_desktop_dir() -> str:
    """Resolve user's actual Desktop directory (including OneDrive redirection on Windows)."""
    if sys.platform == "win32":
        try:
            import winreg

            with winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders",
            ) as k:
                raw, _ = winreg.QueryValueEx(k, "Desktop")
                expanded = os.path.expandvars(str(raw))
                if expanded and Path(expanded).exists():
                    return str(Path(expanded).resolve())
        except Exception:
            pass
    return str(Path.home() / "Desktop")


def detect_browsers() -> dict[str, str | None]:
    """Detect installed Chromium-based browsers (Chrome / Edge) for unpacked extension loading."""
    chrome_path: str | None = shutil.which("google-chrome") or shutil.which("chrome")
    edge_path: str | None = shutil.which("msedge") or shutil.which("microsoft-edge")

    if sys.platform == "win32":
        pf = Path(os.environ.get("ProgramFiles", r"C:\Program Files"))
        pf86 = Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"))
        local_app = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
        for p in [
            pf / "Google/Chrome/Application/chrome.exe",
            pf86 / "Google/Chrome/Application/chrome.exe",
            local_app / "Google/Chrome/Application/chrome.exe",
        ]:
            if not chrome_path and p.is_file():
                chrome_path = str(p)
        for p in [
            pf86 / "Microsoft/Edge/Application/msedge.exe",
            pf / "Microsoft/Edge/Application/msedge.exe",
        ]:
            if not edge_path and p.is_file():
                edge_path = str(p)
    elif sys.platform == "darwin":
        mac_chrome = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
        mac_edge = Path("/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge")
        if not chrome_path and mac_chrome.is_file():
            chrome_path = str(mac_chrome)
        if not edge_path and mac_edge.is_file():
            edge_path = str(mac_edge)

    return {"chrome": chrome_path, "edge": edge_path}


def check_edge_webview2() -> dict[str, Any]:
    """Check Microsoft Edge WebView2 Evergreen Runtime on Windows."""
    if sys.platform != "win32":
        return {"applicable": False, "installed": None, "version": None}
    try:
        import winreg

        guid = "{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}"
        keys = [
            (winreg.HKEY_LOCAL_MACHINE, rf"SOFTWARE\WOW6432Node\Microsoft\EdgeUpdate\Clients\{guid}"),
            (winreg.HKEY_LOCAL_MACHINE, rf"SOFTWARE\Microsoft\EdgeUpdate\Clients\{guid}"),
            (winreg.HKEY_CURRENT_USER, rf"Software\Microsoft\EdgeUpdate\Clients\{guid}"),
        ]
        for hive, subkey in keys:
            try:
                with winreg.OpenKey(hive, subkey) as k:
                    pv, _ = winreg.QueryValueEx(k, "pv")
                    if pv and pv != "0.0.0.0":
                        return {"applicable": True, "installed": True, "version": str(pv)}
            except OSError:
                continue
        return {"applicable": True, "installed": False, "version": None}
    except Exception as exc:
        return {"applicable": True, "installed": None, "version": None, "error": str(exc)}


def detect_powershell_info() -> dict[str, str | None]:
    """Detect PowerShell availability on Windows."""
    if sys.platform != "win32":
        return {"pwsh7": shutil.which("pwsh"), "win_powershell": None}
    return {
        "pwsh7": shutil.which("pwsh"),
        "win_powershell": shutil.which("powershell"),
    }


def check_utf8_roundtrip(target_dir: Path) -> bool:
    """Verify creating, reading, and unlinking a UTF-8 Korean filename."""
    probe = target_dir / ".health_check_한글_probe.tmp"
    sample = "Antigravity Starter Kit UTF-8 check: 한글 정상 작동"
    try:
        probe.write_text(sample, encoding="utf-8")
        return probe.read_text(encoding="utf-8") == sample
    except Exception:
        return False
    finally:
        try:
            probe.unlink(missing_ok=True)
        except OSError:
            pass


def check_session_db() -> dict[str, Any]:
    """Verify read-only access to ~/.gemini/antigravity/conversation_summaries.db."""
    agy_dir = Path.home() / ".gemini" / "antigravity"
    db_path = agy_dir / "conversation_summaries.db"
    if not db_path.exists():
        return {
            "status": "NO_DB_YET",
            "db_path": str(db_path),
            "detail": "Summaries DB not created yet (normal on a fresh Antigravity install).",
        }
    try:
        uri = f"{db_path.resolve().as_uri()}?mode=ro"
        conn = sqlite3.connect(uri, uri=True, timeout=3.0)
        try:
            cnt = conn.execute("SELECT count(*) FROM conversation_summaries").fetchone()[0]
        finally:
            conn.close()
        return {
            "status": "READY",
            "db_path": str(db_path),
            "indexed_sessions": int(cnt),
        }
    except Exception as exc:
        return {
            "status": "BLOCKED",
            "db_path": str(db_path),
            "detail": f"Read-only SQLite probe failed: {exc}",
        }


def check_update_config() -> dict[str, Any]:
    """Verify pyproject.toml upstream repository config for self-updates."""
    pyproject = ROOT / "pyproject.toml"
    if not pyproject.exists():
        return {"status": "MISSING_PYPROJECT", "repo": "", "branch": "main"}
    try:
        data = tomllib.loads(pyproject.read_text(encoding="utf-8"))
        cfg = data.get("tool", {}).get("antigravity-starter", {})
        repo = str(cfg.get("repo", "")).strip()
        branch = str(cfg.get("branch", "main")).strip() or "main"
        configured = bool(repo and not repo.startswith("OWNER/"))
        return {
            "status": "READY" if configured else "PLACEHOLDER_REPO",
            "repo": repo,
            "branch": branch,
            "git_available": bool(shutil.which("git")),
        }
    except Exception as exc:
        return {"status": "INVALID_TOML", "detail": str(exc)}


def check_module_group(mods: list[str]) -> dict[str, bool]:
    out: dict[str, bool] = {}
    for m in mods:
        try:
            importlib.import_module(m)
            out[m] = True
        except Exception:
            out[m] = False
    return out


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Audit Antigravity Starter Kit environment, verify all 13 skills, and optionally save .local_env.json."
    )
    parser.add_argument(
        "--create-dirs",
        action="store_true",
        help="Create standard workspace folders (input/, output/, apps/, extensions/) if missing.",
    )
    parser.add_argument(
        "--write-profile",
        action="store_true",
        help="Write discovered local environment details to git-ignored .local_env.json.",
    )
    parser.add_argument("--json", action="store_true", help="Print structured JSON output.")
    args = parser.parse_args()

    created_dirs: list[str] = []
    if args.create_dirs:
        for dirname in REQUIRED_DIRS:
            d = ROOT / dirname
            if not d.exists():
                d.mkdir(parents=True, exist_ok=True)
                created_dirs.append(dirname)

    uv_exec = find_uv_executable()
    uv_on_path = bool(shutil.which("uv"))
    venv_python = (
        ROOT / ".venv" / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
    )
    core_status = check_module_group(list(CORE_PACKAGES.keys()))
    group_status = {
        grp: {
            "all_installed": all(res.values()),
            "modules": res,
        }
        for grp, mods in OPTIONAL_GROUPS.items()
        for res in [check_module_group(mods)]
    }

    output_dir = ROOT / "output"
    utf8_ok = check_utf8_roundtrip(output_dir if output_dir.exists() else ROOT)
    korean_font = detect_korean_font()
    browsers = detect_browsers()
    webview2 = check_edge_webview2()
    session_db = check_session_db()
    update_cfg = check_update_config()
    is_onedrive = "onedrive" in str(ROOT).lower()

    warnings: list[str] = []
    if is_onedrive:
        warnings.append(
            "Workspace is inside a OneDrive folder. Cloud sync can lock .venv and PyInstaller build files; "
            "moving this folder to C:\\antigravity-starter (outside OneDrive) is strongly recommended."
        )
    if uv_exec and not uv_on_path:
        warnings.append(
            f"uv is installed at '{uv_exec}' but not yet on the current process PATH. "
            "Use the full uv_executable path until Antigravity is restarted."
        )
    if not korean_font["path"]:
        warnings.append(
            "No standard Korean system font detected; install NanumGothic or Malgun Gothic before generating Korean charts."
        )
    if sys.platform == "win32" and webview2["installed"] is False:
        warnings.append(
            "Microsoft Edge WebView2 Runtime was not detected. Install via: "
            "winget install --id=Microsoft.EdgeWebView2Runtime -e --accept-source-agreements --accept-package-agreements"
        )
    if session_db["status"] == "BLOCKED":
        warnings.append(
            f"session-inspector cannot read {session_db['db_path']}. Ensure Non-Workspace File Access is not set to 'deny'."
        )

    all_core_ok = bool(uv_exec) and utf8_ok and all(core_status.values())

    # Per-skill compatibility readiness matrix
    skill_readiness = {
        "init": {
            "ready": all_core_ok and all((ROOT / d).is_dir() for d in REQUIRED_DIRS),
            "note": "Core .venv packages, UTF-8 Korean file I/O, and workspace folders verified."
            if all_core_ok
            else "Run `uv sync` and `uv run python scripts/health_check.py --create-dirs --write-profile`.",
        },
        "update": {
            "ready": update_cfg["status"] == "READY",
            "transport": "git" if ((ROOT / ".git").exists() and update_cfg.get("git_available")) else "https-zip",
            "repo": update_cfg.get("repo", ""),
            "note": "Upstream repo configured."
            if update_cfg["status"] == "READY"
            else "Set [tool.antigravity-starter].repo in pyproject.toml.",
        },
        "help": {
            "ready": utf8_ok and session_db["status"] in ("READY", "NO_DB_YET"),
            "note": "KakaoTalk Markdown handoff report generator ready (output/help/)."
            if (utf8_ok and session_db["status"] in ("READY", "NO_DB_YET"))
            else "Check UTF-8 I/O and Non-Workspace File Access so session logs can be exported.",
        },
        "session-inspector": {
            "ready": session_db["status"] in ("READY", "NO_DB_YET"),
            "status": session_db["status"],
            "indexed_sessions": session_db.get("indexed_sessions"),
            "note": session_db.get("detail", "Read-only SQLite access verified."),
        },
        "deep-crawler": {
            "ready": core_status.get("httpx", False) and core_status.get("bs4", False),
            "playwright_group_installed": group_status["crawler"]["all_installed"],
            "note": "Tier 0-2 (API/static) ready now; Tier 3 (Playwright) installs on demand via `uv sync --group crawler`.",
        },
        "web-ref": {
            "ready": utf8_ok and core_status.get("httpx", False) and bool(browsers["chrome"] or browsers["edge"]),
            "playwright_group_installed": group_status["crawler"]["all_installed"],
            "defuddle_bundle_exists": (
                ROOT / ".agents" / "skills" / "web-ref" / "scripts" / "vendor" / "defuddle.full.js"
            ).is_file(),
            "note": (
                "Playwright + bundled Defuddle web reader & lossless raw image harvester ready."
                if group_status["crawler"]["all_installed"]
                else "Chrome/Edge & httpx ready; installs Playwright on demand via `uv sync --inexact --group crawler`."
            ),
        },
        "chrome-extension": {
            "ready": core_status.get("PIL", False) and bool(browsers["chrome"] or browsers["edge"]),
            "browsers": browsers,
            "note": "Zero-build MV3 + Pillow icon generator ready."
            if (browsers["chrome"] or browsers["edge"])
            else "Pillow ready, but neither Chrome nor Edge was detected in standard paths.",
        },
        "windows-app": {
            "ready": (sys.platform == "win32" and webview2["installed"] is not False)
            or sys.platform == "darwin",
            "platform": sys.platform,
            "webview2": webview2,
            "group_installed": group_status["windows-app"]["all_installed"],
            "note": (
                "Windows Win32 + WebView2 verified; group installs on demand via `uv sync --group windows-app`."
                if sys.platform == "win32" and webview2["installed"] is not False
                else (
                    "Missing Edge WebView2 Runtime on Windows."
                    if sys.platform == "win32"
                    else "macOS host: pywebview Cocoa window testing works; Win32 RegisterHotKey & .exe packaging target Windows."
                )
            ),
        },
        "pet-detail-page": {
            "ready": core_status.get("PIL", False) and utf8_ok,
            "playwright_group_installed": group_status["crawler"]["all_installed"],
            "note": "Live HTML preview & Pillow ready; 3x image export uses Playwright (`uv sync --group crawler` on first export).",
        },
        "design-to-svg": {
            "ready": core_status.get("PIL", False) and utf8_ok and bool(browsers["chrome"] or browsers["edge"]),
            "vector_group_installed": group_status["vector"]["all_installed"],
            "browsers": browsers,
            "note": (
                "Headless Chromium/Edge & Pillow ready; outlining & CMYK .ai export use `uv sync --group vector` (or `uv run --with uharfbuzz --with fonttools --with pikepdf`)."
                if (browsers["chrome"] or browsers["edge"])
                else "Pillow ready, but Chrome/Edge was not detected for headless SVG rendering & PDF/.ai export."
            ),
        },
        "svg-craft": {
            "ready": utf8_ok and bool(browsers["chrome"] or browsers["edge"]),
            "browsers": browsers,
            "note": (
                "Zero-dependency headless Chromium/Edge SVG linter, contact sheet, and vector zoom inspector ready."
                if (browsers["chrome"] or browsers["edge"])
                else "No Chrome/Edge detected for headless SVG rendering and live getBBox() linting."
            ),
        },
        "ai-studio-prompt": {
            "ready": utf8_ok,
            "note": "Zero-dependency Google AI Studio photo/video prompt playbooks & pet-product promo recipes ready.",
        },
        "illustrator-tutor": {
            "ready": utf8_ok and core_status.get("pypdf", False) and core_status.get("bs4", False),
            "local_index_exists": (ROOT / "output" / "illustrator-tutor" / "docs_index.db").is_file(),
            "note": (
                "13 built-in Illustrator 2025-2026 manuals, SQLite FTS5 search, PDF importer, and .ai/.svg inspector ready."
                if (utf8_ok and core_status.get("pypdf", False) and core_status.get("bs4", False))
                else "Run `uv sync` to enable pypdf/bs4 for PDF manual indexing and .ai inspection."
            ),
        },
        "media-post-studio": {
            "ready": utf8_ok and core_status.get("PIL", False),
            "ffmpeg_group_installed": group_status["media"]["all_installed"],
            "note": (
                "Pillow photo overlays/resizing & bundled imageio-ffmpeg .mp4 subtitle/concat/GIF engine ready."
                if group_status["media"]["all_installed"]
                else "Pillow photo post-production ready now; .mp4 video editing auto-installs bundled FFmpeg via `uv sync --inexact --group media`."
            ),
        },
    }

    report = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "os": f"{platform.system()} {platform.release()} ({platform.machine()})",
        "platform": sys.platform,
        "python": sys.version.split()[0],
        "python_executable": sys.executable,
        "venv_python": str(venv_python) if venv_python.exists() else None,
        "workspace_root": str(ROOT),
        "is_onedrive": is_onedrive,
        "desktop_dir": detect_desktop_dir(),
        "uv_executable": uv_exec,
        "uv_on_path": uv_on_path,
        "powershell": detect_powershell_info(),
        "korean_font_path": korean_font["path"],
        "korean_font_name": korean_font["family"],
        "browsers": browsers,
        "utf8_io_ok": utf8_ok,
        "core_packages": core_status,
        "optional_groups": {k: v["all_installed"] for k, v in group_status.items()},
        "directories": {d: (ROOT / d).is_dir() for d in REQUIRED_DIRS},
        "created_dirs": created_dirs,
        "skill_readiness": skill_readiness,
        "warnings": warnings,
        "all_core_ok": all_core_ok,
    }

    if args.write_profile:
        PROFILE_PATH.write_text(
            json.dumps(report, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
        sys.exit(0 if all_core_ok else 1)

    print("Antigravity Starter Kit — Environment & Skill Compatibility Check")
    print("-" * 68)
    print(f"OS           : {report['os']}")
    print(f"Python       : {report['python']} ({report['python_executable']})")
    print(f"Workspace    : {report['workspace_root']}{' [WARNING: OneDrive]' if is_onedrive else ''}")
    print(f"Desktop Dir  : {report['desktop_dir']}")
    print(f"UTF-8 I/O    : {'OK' if utf8_ok else 'FAILED'}")
    uv_label = f"{uv_exec} ({'on PATH' if uv_on_path else 'use full path until restart'})" if uv_exec else "MISSING"
    print(f"uv           : {uv_label}")
    font_label = f"{korean_font['family']} ({korean_font['path']})" if korean_font["path"] else "not detected"
    print(f"Korean Font  : {font_label}")
    if webview2["applicable"]:
        wv_str = f"installed ({webview2['version']})" if webview2["installed"] else "NOT DETECTED"
        print(f"WebView2     : {wv_str}")

    print("\nCore Packages:")
    for mod, label in CORE_PACKAGES.items():
        status = "OK" if core_status[mod] else "MISSING"
        print(f"  - {mod:<10} [{status}] ({label})")

    print("\nWorkspace Folders:")
    for d in REQUIRED_DIRS:
        exists = report["directories"][d]
        tag = "OK (created)" if d in created_dirs else ("OK" if exists else "missing")
        print(f"  - {d + '/':<12} [{tag}]")

    print("\nSkill Readiness Matrix:")
    for sname, sinfo in skill_readiness.items():
        tag = "READY" if sinfo["ready"] else "CHECK"
        print(f"  - {sname:<18} [{tag:<5}] {sinfo['note']}")

    if warnings:
        print("\nWarnings:")
        for w in warnings:
            print(f"  ! {w}")

    if args.write_profile:
        print(f"\nSaved machine profile: {PROFILE_PATH}")

    print("-" * 68)
    print("Status: READY" if all_core_ok else "Status: INCOMPLETE (run `uv sync`)")
    sys.exit(0 if all_core_ok else 1)


if __name__ == "__main__":
    main()
