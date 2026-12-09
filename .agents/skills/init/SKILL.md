---
name: init
description: "First-time setup and full environment/skill compatibility check for the Antigravity Starter Kit on Windows or macOS. Installs uv if missing, syncs an isolated Python 3.13 virtual environment (.venv), audits readiness across all 7 skills without mutating SKILL.md files, writes .local_env.json, and creates standard folders."
---

# Init: One-Step Workspace Setup & Skill Compatibility Audit

Use this skill when the user sets up this workspace for the first time, asks to initialize or verify their environment, or encounters missing `uv` / Python dependencies.

---

## Step 1: Locate `uv` (PATH & Per-User Install Locations)

Check whether `uv` is already installed on `PATH` or in standard user directories:

- **Windows (PowerShell)**:
  ```powershell
  if (Get-Command uv -ErrorAction SilentlyContinue) { (Get-Command uv).Source }
  elseif (Test-Path "$env:USERPROFILE\.local\bin\uv.exe") { "$env:USERPROFILE\.local\bin\uv.exe" }
  elseif (Test-Path "$env:LOCALAPPDATA\Microsoft\WinGet\Links\uv.exe") { "$env:LOCALAPPDATA\Microsoft\WinGet\Links\uv.exe" }
  else { "MISSING" }
  ```
- **macOS / Linux**:
  ```bash
  command -v uv || ls ~/.local/bin/uv /opt/homebrew/bin/uv 2>/dev/null | head -n 1 || echo "MISSING"
  ```

If `uv` is found, skip directly to **Step 3**.

---

## Step 2: Install `uv` (Only If Missing)

Explain briefly in plain Korean before running the installer:
- 프로젝트 폴더 내부에만 독립된 작업 환경을 세팅하기 위해 경량 도구(`uv`)를 설치하며, 기존 PC 설정은 건드리지 않는다고 안내합니다.
- 만약 Windows 허용 확인 창이 뜨면 **예(Yes)** 를 눌러달라고 미리 알려줍니다.

Run the official installer for the active OS:

- **Windows (PowerShell)**:
  Prefer `winget` when available; otherwise run Astral's installer with `-ExecutionPolicy ByPass` so default Windows PowerShell `Restricted` policy never blocks installation:
  ```powershell
  if (Get-Command winget -ErrorAction SilentlyContinue) {
    winget install --id=astral-sh.uv -e --accept-source-agreements --accept-package-agreements
  } else {
    powershell -NoProfile -ExecutionPolicy ByPass -Command "irm https://astral.sh/uv/install.ps1 | iex"
  }
  ```
- **macOS / Linux**:
  ```bash
  curl -LsSf https://astral.sh/uv/install.sh | sh
  ```

> **Critical Fresh-Install PATH Rule**: Each Antigravity `run_command` call starts a fresh shell inheriting Antigravity's startup `PATH`. If `uv` was just installed in Step 2, bare `uv` may not be on `PATH` until Antigravity restarts. In Step 3, invoke `uv` via its resolved full path (`& "$env:USERPROFILE\.local\bin\uv.exe"` or `& "$env:LOCALAPPDATA\Microsoft\WinGet\Links\uv.exe"` on Windows, `~/.local/bin/uv` on macOS) or prepend `[Environment]::GetEnvironmentVariable("Path", "User")` at the start of the command.

---

## Step 3: Sync Isolated `.venv` & Audit All 7 Skills

Run dependency sync and the full environment + skill compatibility doctor:

```bash
uv sync
uv run python scripts/health_check.py --create-dirs --write-profile
```

*(If `uv` was freshly installed in Step 2, replace `uv` above with the resolved full binary path.)*

This creates `input/`, `output/`, `apps/`, `extensions/`, verifies UTF-8 Korean filename I/O, detects Korean system fonts, checks installed browsers, probes read-only access to Antigravity's session database, checks Windows Edge WebView2, evaluates readiness for all 7 skills, and saves `.local_env.json`.

---

## Step 4: Remediate Any Environment Warnings (Never Edit `SKILL.md`!)

Inspect the **Skill Readiness Matrix** and **Warnings** printed by `health_check.py`:

1. **NEVER Modify `.agents/skills/*/SKILL.md` Locally**:
   - Do NOT edit `SKILL.md` files to hardcode machine-specific paths, fonts, or OS workarounds. Editing kit files breaks clean updates via `update`. All machine-specific details live strictly in git-ignored `.local_env.json`.
2. **Handle Specific Warnings Cleanly**:
   - **Missing Edge WebView2 on Windows** (`windows-app` warning): Explain briefly in Korean and install via `winget install --id=Microsoft.EdgeWebView2Runtime -e --accept-source-agreements --accept-package-agreements`, then re-run `health_check.py --write-profile`.
   - **OneDrive Workspace Warning** (`is_onedrive: true`): Warn the user clearly in plain Korean that keeping this folder inside `OneDrive` (such as `OneDrive\바탕 화면`) can slow down or lock files during syncing, and recommend moving the folder to `C:\antigravity-starter`.
   - **Corporate Firewall / Restricted PC**: If downloads fail due to company security policies, stop cleanly and explain the restriction in plain Korean.

---

## Step 5: Friendly Korean Completion Summary

Once `health_check.py` exits with code `0`, reply **in natural Korean** (without developer jargon):
- 초기 설정과 7개 전체 기능 호환성 점검이 모두 정상 완료되었음을 알립니다.
- 작업 폴더 구조(`input/`, `output/`, `extensions/`, `apps/`)와 원본 파일 안전 원칙(외부 원본 파일은 절대 수정·삭제하지 않고 복사본으로만 작업)을 짧게 안내합니다.
- 바로 시켜볼 수 있는 대표 작업 5가지를 쉬운 예시와 함께 안내합니다:
  1. 일상·업무 파일 자동화: 엑셀 합치기·정리, PDF 추출/병합, 워드/PPT/차트 작성, 사진 일괄 변환, 여행·쇼핑 비교 정리
  2. 웹사이트 상품·게시글·표 데이터 자동 수집 후 엑셀 저장 (`deep-crawler`) 또는 로그인 사이트 브라우저 작업
  3. 나만의 크롬/엣지 확장프로그램 즉시 제작 (`chrome-extension`)
  4. 전역 단축키·트레이 상주형 윈도우 전용 미니 프로그램(`.exe`) 제작 (`windows-app`)
  5. 예전 대화 검색(`session-inspector`), 최신 기능 업데이트(`update`), 막히거나 새 기능이 필요할 때 준서에게 카톡으로 보낼 정리 파일 생성(`help`)
