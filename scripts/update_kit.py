#!/usr/bin/env python3
"""
Antigravity Starter Kit — Safe Self-Updater (Zero-Git Capable)

Updates ONLY kit-owned files from the upstream GitHub repository:
  - AGENTS.md
  - .gitignore
  - .python-version
  - pyproject.toml
  - uv.lock
  - README.md
  - .agents/
  - scripts/
  - shared/

Never touches personal user folders (input/, output/, apps/, extensions/, .venv/, .local_env.json).
Works both with Git (`git pull --ff-only`) and without Git (downloads GitHub archive zip,
including cleanup of removed/renamed kit files inside .agents/, scripts/, and shared/).
"""

import argparse
import io
import json
import re
import shutil
import subprocess
import sys
import tomllib
import urllib.request
import zipfile
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent.resolve()
KIT_FILES = {
    "AGENTS.md",
    ".gitignore",
    ".python-version",
    "pyproject.toml",
    "uv.lock",
    "README.md",
}
KIT_DIRS = {".agents", "scripts", "shared"}
IGNORED_NAMES = {
    "__pycache__",
    ".DS_Store",
    "Thumbs.db",
    ".target_session",
    ".local_env.json",
    ".pytest_cache",
}


def read_kit_config() -> tuple[str, str]:
    """Read repo and branch from pyproject.toml [tool.antigravity-starter]."""
    pyproject = ROOT / "pyproject.toml"
    repo = ""
    branch = "main"
    if pyproject.exists():
        data = tomllib.loads(pyproject.read_text(encoding="utf-8"))
        cfg = data.get("tool", {}).get("antigravity-starter", {})
        repo = str(cfg.get("repo", "")).strip()
        branch = str(cfg.get("branch", "main")).strip() or "main"
    return repo, branch


def detect_git_remote_repo() -> str | None:
    """Extract 'owner/repo' from git origin URL if .git exists."""
    if not (ROOT / ".git").exists() or not shutil.which("git"):
        return None
    try:
        res = subprocess.run(
            ["git", "remote", "get-url", "origin"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=5,
        )
        if res.returncode != 0:
            return None
        url = res.stdout.strip()
        m = re.search(r"github\.com[:/]([^/\s]+/[^/\s]+?)(?:\.git)?/?$", url)
        return m.group(1) if m else None
    except Exception:
        return None


def git_has_commits() -> bool:
    """Return True if .git exists and HEAD points to a valid commit."""
    if not (ROOT / ".git").exists() or not shutil.which("git"):
        return False
    res = subprocess.run(
        ["git", "rev-parse", "--verify", "HEAD"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return res.returncode == 0


def is_ignored_part(part: str) -> bool:
    return part in IGNORED_NAMES or part.endswith((".pyc", ".pyo", ".pyd"))


def is_kit_path(rel_posix: str) -> bool:
    """Return True if a relative POSIX path belongs to the kit allowlist."""
    parts = [p for p in rel_posix.split("/") if p]
    if not parts or ".." in parts:
        return False
    if any(is_ignored_part(p) for p in parts):
        return False
    if len(parts) == 1 and parts[0] in KIT_FILES:
        return True
    if parts[0] in KIT_DIRS:
        return True
    return False


def run_git(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    res = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        detail = (res.stderr or res.stdout or "").strip()
        raise RuntimeError(f"`{' '.join(cmd)}` failed: {detail}")
    return res


def update_via_git(branch: str, dry_run: bool) -> dict:
    """Update using captured git fetch + fast-forward pull (auto-healing local uv.lock drift)."""
    run_git(["git", "fetch", "origin", branch])
    if dry_run:
        diff = run_git(["git", "diff", "--name-status", f"HEAD..origin/{branch}"])
        changes = [line for line in diff.stdout.splitlines() if line.strip()]
        return {
            "method": "git",
            "dry_run": True,
            "changes": changes,
            "pyproject_changed": any("pyproject.toml" in c or "uv.lock" in c for c in changes),
        }

    before = run_git(["git", "rev-parse", "HEAD"]).stdout.strip()

    # If on-demand `uv sync --group ...` dirtied only uv.lock, reset uv.lock before ff-only pull
    dirty = subprocess.run(
        ["git", "status", "--porcelain", "--", "uv.lock"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if dirty.returncode == 0 and dirty.stdout.strip():
        subprocess.run(
            ["git", "checkout", "--", "uv.lock"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

    run_git(["git", "pull", "--ff-only", "origin", branch])
    after = run_git(["git", "rev-parse", "HEAD"]).stdout.strip()

    changes: list[str] = []
    if before != after:
        diff = run_git(["git", "diff", "--name-status", f"{before}..{after}"])
        changes = [line for line in diff.stdout.splitlines() if line.strip()]
    return {
        "method": "git",
        "dry_run": False,
        "before_commit": before[:8],
        "after_commit": after[:8],
        "changes": changes,
        "pyproject_changed": any("pyproject.toml" in c or "uv.lock" in c for c in changes),
    }


def prune_empty_dirs(base_dir: Path) -> None:
    """Remove empty subdirectories bottom-up inside a kit directory."""
    if not base_dir.is_dir():
        return
    for d in sorted((p for p in base_dir.rglob("*") if p.is_dir()), reverse=True):
        try:
            if not any(d.iterdir()):
                d.rmdir()
        except OSError:
            pass


def update_via_zip(repo: str, branch: str, dry_run: bool) -> dict:
    """Download GitHub branch zip, overlay kit-owned files, and prune removed kit files."""
    if not repo or repo.startswith("OWNER/"):
        raise ValueError(
            "Upstream repository is not configured. Set [tool.antigravity-starter].repo in pyproject.toml "
            "or pass --repo owner/repo."
        )

    zip_url = f"https://github.com/{repo}/archive/refs/heads/{branch}.zip"
    req = urllib.request.Request(zip_url, headers={"User-Agent": "antigravity-starter-updater/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        raw_zip = resp.read()

    updated: list[str] = []
    added: list[str] = []
    removed: list[str] = []
    unchanged: list[str] = []
    remote_kit_files: set[str] = set()

    with zipfile.ZipFile(io.BytesIO(raw_zip)) as zf:
        for info in zf.infolist():
            if info.is_dir():
                continue
            parts = info.filename.split("/", 1)
            if len(parts) < 2 or not parts[1]:
                continue
            rel_posix = parts[1]
            if not is_kit_path(rel_posix):
                continue

            dest = (ROOT / Path(*rel_posix.split("/"))).resolve()
            if not dest.is_relative_to(ROOT):
                raise RuntimeError(f"Unsafe archive path rejected: {rel_posix}")

            remote_kit_files.add(rel_posix)
            new_bytes = zf.read(info)

            if dest.exists():
                old_bytes = dest.read_bytes()
                is_text = dest.suffix.lower() in {".md", ".py", ".toml", ".txt", ".json", ".svg", ".html", ".css", ".js", ".lock", ""}
                same = (
                    old_bytes.replace(b"\r\n", b"\n") == new_bytes.replace(b"\r\n", b"\n")
                    if is_text
                    else old_bytes == new_bytes
                )
                if same:
                    unchanged.append(rel_posix)
                    continue
                updated.append(rel_posix)
            else:
                added.append(rel_posix)

            if not dry_run:
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(new_bytes)

    # Sanity check before pruning stale files inside .agents/ and scripts/
    if "AGENTS.md" in remote_kit_files and len(remote_kit_files) >= 5:
        for kit_dir_name in KIT_DIRS:
            kit_dir = ROOT / kit_dir_name
            if not kit_dir.is_dir():
                continue
            for local_file in kit_dir.rglob("*"):
                if not local_file.is_file():
                    continue
                rel_parts = local_file.relative_to(ROOT).parts
                if any(is_ignored_part(p) for p in rel_parts):
                    continue
                rel_posix = "/".join(rel_parts)
                if rel_posix not in remote_kit_files:
                    removed.append(rel_posix)
                    if not dry_run:
                        local_file.unlink(missing_ok=True)
            if not dry_run:
                prune_empty_dirs(kit_dir)

    return {
        "method": "zip",
        "repo": repo,
        "branch": branch,
        "dry_run": dry_run,
        "added": sorted(added),
        "updated": sorted(updated),
        "removed": sorted(removed),
        "unchanged_count": len(unchanged),
        "pyproject_changed": any(
            f in added or f in updated for f in ("pyproject.toml", "uv.lock", ".python-version")
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Safely update Antigravity Starter Kit files without touching user folders."
    )
    parser.add_argument("--repo", default=None, help="GitHub repo in 'owner/repo' format (overrides pyproject.toml)")
    parser.add_argument("--branch", default=None, help="Upstream branch name (default: from pyproject.toml or main)")
    parser.add_argument("--method", choices=["auto", "git", "zip"], default="auto", help="Update transport (default: auto)")
    parser.add_argument("--dry-run", action="store_true", help="Preview changes without modifying files")
    parser.add_argument("--json", action="store_true", help="Print structured JSON output")
    args = parser.parse_args()

    cfg_repo, cfg_branch = read_kit_config()
    branch = args.branch or cfg_branch
    repo = args.repo or detect_git_remote_repo() or cfg_repo

    use_git = False
    if args.method == "git":
        use_git = True
    elif args.method == "auto":
        use_git = git_has_commits() and bool(detect_git_remote_repo())

    try:
        result = update_via_git(branch, args.dry_run) if use_git else update_via_zip(repo, branch, args.dry_run)
    except Exception as exc:
        print(f"Update failed: {exc}", file=sys.stderr)
        sys.exit(1)

    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return

    print(f"Starter Kit Update ({result['method'].upper()}{' - DRY RUN' if result['dry_run'] else ''})")
    print("-" * 60)
    if result["method"] == "git":
        changes = result["changes"]
        if not changes:
            print("Already up to date.")
        else:
            for line in changes:
                print(f"  {line}")
    else:
        print(f"Source : https://github.com/{result['repo']} ({result['branch']})")
        if not result["added"] and not result["updated"] and not result["removed"]:
            print("Already up to date.")
        else:
            for p in result["added"]:
                print(f"  [ADDED]   {p}")
            for p in result["updated"]:
                print(f"  [UPDATED] {p}")
            for p in result["removed"]:
                print(f"  [REMOVED] {p}")
    if result.get("pyproject_changed"):
        print("\nNote: Dependencies changed. Run `uv sync` and refresh `.local_env.json`.")


if __name__ == "__main__":
    main()
