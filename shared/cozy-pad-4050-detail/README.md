# 코지 패드 (cozy) 소형 40×50cm · 100매 — 상세페이지 시안 번들 (A안 / C안)

> **중요 (수정 전 복사 규칙)**: 이 `shared/` 폴더는 `update` 스킬로 자동 동기화되는 **읽기 전용 원본**입니다.
> 문구·사진·구성을 수정하거나 최종 완성본을 뽑을 때는 **먼저 `output/` 폴더로 복사한 뒤 복사본에서 작업**하세요. (Antigravity에게 *"코지 패드 상세페이지 A안(또는 C안) 수정해서 최종본 뽑아줘"*라고 하면 자동으로 복사 후 작업합니다.)

---

## 1. 포함된 2종 시안 비교

| 구분 | A안 (`draft-a-editorial/`) | C안 (`draft-c-cozy/`) |
| :--- | :--- | :--- |
| **컨셉 무드** | **Warm Gallery Editorial** (논픽션 · 29CM · 루메나 계열 리빙 매거진) | **Warm Friendly Pet & Package-Connected** (바잇미 · 친근한 펫 D2C 감성) |
| **컬러 시스템** | Alabaster `#FAF6F0` · Sand `#EFE8DD` · Deep Espresso `#1C1511` · Terracotta `#CC5A22` (4% 이내) | Warm Cream `#FFFBF4` · Soft Apricot `#F7ECE0` · Rich Cocoa `#2C1E17` · Cozy Orange `#E86A24` |
| **타이포그래피** | `AppleMyungjo` 세리프 + `Pretendard` | `NanumSquareRound` 라운드 디스플레이 + `Pretendard` |
| **핵심 시그니처** | 경계 돌파 초대형 `100` 세리프 · 풀블리드 퀼팅 룸 · 박스 없는 `40×50` 건축 도면 | 친근한 공감 말풍선 3종 · **실사 탑뷰 말티즈 `40×50cm` 캘리브레이션 줄자 오버레이** · 라운드 필 카드 |
| **캔버스 규격** | `1000 × 21,285 px` (12슬라이스) | `1000 × 20,135 px` (12슬라이스) |
| **공통 반영** | 7종 전 라인업 비교표 · 실물 패키지/성적서 드롭인 빈자리 · 굿프랜드 웜 브라운 로고 · 표시광고 안전 문구 | 7종 전 라인업 비교표 · 실물 패키지/성적서 드롭인 빈자리 · 굿프랜드 웜 브라운 로고 · 표시광고 안전 문구 |

---

## 2. 폴더 구조

각 시안 폴더는 **단독으로 미리보기 및 최종 고화질 Export가 가능하도록 완전히 자립형**으로 정리되어 있습니다.

- `draft-a-editorial/` — A안 전체 소스 및 에셋
  - `_preview_qa_mobile_375px.png` — 모바일 375px 전체 흐름 빠른 확인 시트
  - `_preview_full_master_1000px.jpg` — 1000px 통이미지 미리보기
  - `index.html`, `styles.css` — 상세페이지 전체 마크업 및 스타일
  - `listing-copy.txt` — 스마트스토어/쿠팡 등록용 상품명·검색 키워드·요약 카피
  - `PHOTO-SWAP-GUIDE.txt` — 실물 촬영컷/성적서 1:1 교체 가이드
  - `assets/fonts/`, `assets/photos/`, `assets/svg/` — 실제 사용 폰트·사진·로고 전체
- `draft-c-cozy/` — C안 전체 소스 및 에셋 (동일 구성 + `assets/photos/topview-puppy-scale.jpg` 포함)

---

## 3. 수정 및 최종 완성본 Export 방법 (Windows / macOS 공통)

### 3-1. 작업 폴더로 복사

원하는 시안을 `output/` 아래로 복사합니다. (예: A안 기준)

- macOS / Linux:
  ```bash
  cp -R shared/cozy-pad-4050-detail/draft-a-editorial output/cozy-pad-4050-final
  ```
- Windows PowerShell:
  ```powershell
  Copy-Item -Recurse shared\cozy-pad-4050-detail\draft-a-editorial output\cozy-pad-4050-final
  ```

### 3-2. 라이브 미리보기 실행

```bash
uv run python .agents/skills/pet-detail-page/scripts/preview_server.py "output/cozy-pad-4050-final"
```

브라우저에서 `http://127.0.0.1:4173/`을 열면 `PC 1000px` / `PC 860px` / `모바일 375px 축소` / `슬라이스 경계 보기`를 실시간으로 확인할 수 있습니다.

### 3-3. 실사 사진·성적서 교체 후 최종 완성본 뽑기

`PHOTO-SWAP-GUIDE.txt` 안내에 따라 `assets/photos/`에 실물 사진 및 성적서 스캔본을 넣은 뒤, 아래 명령으로 최종 슬라이스를 출력합니다. (최초 1회 `uv sync --inexact --group crawler` 및 `uv run playwright install chromium` 필요)

- **표준 오픈마켓 업로드용 (3x 슈퍼샘플링 -> 1000px + Retina 2000px JPG 4:4:4)**
  ```bash
  uv run --with playwright python .agents/skills/pet-detail-page/scripts/export_detail_page.py "output/cozy-pad-4050-final" --width 1000 --scale 3 --format jpg --also-retina --full-image
  ```
- **최고화질 최종 마스터 (4x 슈퍼샘플링 -> 1000px + Retina 2000px 무손실 PNG)**
  ```bash
  uv run --with playwright python .agents/skills/pet-detail-page/scripts/export_detail_page.py "output/cozy-pad-4050-final" --width 1000 --scale 4 --format png --also-retina --full-image
  ```
- **네이버 스마트스토어 860px 전용 출력이 필요한 경우**
  `--width 1000`을 `--width 860`으로 변경해 실행합니다.
