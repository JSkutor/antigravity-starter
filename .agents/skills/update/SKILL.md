---
name: update
description: "Safely updates Antigravity Starter Kit skills, rules (AGENTS.md), and maintenance scripts from the upstream GitHub repository without touching personal files in input/, output/, apps/, extensions/, or .local_env.json. Works with or without Git installed."
---

# Update: Safe Starter Kit Synchronization

Use this skill when the user asks to update the kit, check for new skills, or pull the latest fixes from the maintainer's repository.

---

## Safety Guarantee

`scripts/update_kit.py` strictly updates ONLY kit-owned paths:
- `AGENTS.md`
- `.gitignore`
- `.python-version`
- `pyproject.toml`
- `uv.lock`
- `README.md`
- `.agents/` (including pruning obsolete kit files removed upstream)
- `scripts/`
- `shared/` (read-only shared deliverables/templates from the maintainer — always copy to `output/` before editing)

It NEVER modifies or deletes user data in `input/`, `output/`, `apps/`, `extensions/`, `.venv/`, or `.local_env.json`.

---

## Procedure

### Step 1: Preview Changes (Dry Run)

Explain briefly in Korean that you are checking for updates, then run:

```bash
uv run python scripts/update_kit.py --dry-run
```

- If it reports `"Upstream repository is not configured"`, explain simply in plain Korean that automatic update settings are not connected yet, and offer to create a handoff report for Junseo via the `help` skill.
- If it reports `"Already up to date."`, let the user know in Korean that everything is already on the latest version and stop.

### Step 2: Apply Update

```bash
uv run python scripts/update_kit.py
```

### Step 3: Refresh Dependencies & Machine Profile

If `pyproject.toml`, `uv.lock`, or `.python-version` changed, sync `.venv`, and always refresh `.local_env.json` so any newly added skills are verified against this PC:

```bash
uv sync --inexact
uv run python scripts/health_check.py --write-profile
```

### Step 4: Plain-Korean Changelog Summary

Read any newly added or modified `SKILL.md` headers (frontmatter `name` and `description`) and explain to the user **in plain Korean**:
- 어떤 기능이 새로 추가되었거나 개선되었는지 일상 용어로 요약합니다.
- 개인 작업 파일(`input/`, `output/`, `apps/`, `extensions/`)은 전혀 건드리지 않았음을 안내합니다.
