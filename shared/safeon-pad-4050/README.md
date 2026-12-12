# 코지 패드 (cozy) 소형 40×50cm (100매) — 순수 3색 패키지 도면 번들

> **중요 (수정 전 복사 규칙)**: 이 `shared/` 폴더는 `update` 스킬로 자동 동기화되는 **읽기 전용 원본**입니다.
> 문구·색상·사이즈를 수정할 때는 **먼저 `output/safeon-pad-4050/`으로 복사한 뒤 복사본을 수정**하세요. (Antigravity에게 "코지 패드 수정해줘"라고 하면 자동으로 복사 후 작업합니다.)

---

## 1. 인쇄 규격 및 순수 3색 팔레트

- **전개도 물리 규격**: `760mm × 545mm`
  - 가로: 전면 `250mm` + 좌측면 `130mm` + 후면 `250mm` + 우측면 `130mm`
  - 세로: 손잡이 `65mm` + 상단접지 `65mm` + 본체 `300mm` + 하단접지 `65mm` + 하단실링 `50mm`
- **순수 3색 제한 (망점·투명도 0%, 자동 검증 통과)**:
  1. `#F37021` — 에르메스 오렌지 (배경·포인트)
  2. `#4E3629` — 딥 에스프레소 브라운 (로고·외곽선·본문·바코드·재활용 마크)
  3. `#FFFFFF` — 순백 화이트 (타이틀·아이콘·강아지·하단 물결·측면 카드)

---

## 2. 포함된 파일

- **바로 열어보는 완성 파일**
  - `safeon-pad-4050-100p-print.svg` — 편집용 전체 전개도 SVG (칼선 없음, 3색)
  - `safeon-pad-4050-100p-with-dieline.svg` — 편집용 전체 전개도 SVG (칼선 가이드 포함)
  - `safeon-pad-4050-100p-print-outlined.ai` / `.pdf` / `.svg` — **공장 발주용** (폰트 0개, 100% 벡터 패스, 3색)
  - `safeon-pad-4050-100p-with-dieline-outlined.ai` / `.pdf` — 공장 검수용 (칼선 포함, 폰트 0개)
  - `_preview_full_print.png`, `_preview_zoom_front.png` — 빠른 미리보기 이미지
- **모듈 소스 & 빌드 스크립트 (Windows / macOS 겸용)**
  - `components/` — 모듈 SVG 부품 12종 (로고, 코지 패드 워드마크, 강아지, 물결, 아이콘 3종, 사용방법, 4단 구조도, 사이즈 도면, 재활용 마크, 바코드)
  - `fonts/` — 사용 폰트 7종 (`TmoneyRoundWindExtraBold`, `Nunito-Bold`, `Pretendard` 3종, `NanumSquareRound` 2종)
  - `compose_dieline.py` — 11개 SVG 부품 조립 + 3색 자동 검증 + `.svg`/`.pdf`/`.ai`/미리보기 생성
  - `outline_svg.py` — 모든 한글/영문 텍스트를 폰트 없는 벡터 패스(`.svg`/`.pdf`/`.ai`)로 변환
  - `build_ean13.py` — 실제 바코드 번호 12자리로 `components/barcode-ean13.svg` 재생성

---

## 3. 수정 후 다시 빌드하는 방법 (Windows / macOS 공통)

복사한 `output/safeon-pad-4050/` 폴더에서 아래 순서로 실행하면 됩니다. (최초 1회 `uv sync --inexact --group vector` 필요)

```bash
uv run python output/safeon-pad-4050/compose_dieline.py
uv run python output/safeon-pad-4050/outline_svg.py
```

실제 바코드 번호로 교체할 때:

```bash
uv run python output/safeon-pad-4050/build_ean13.py --code 880970123456
```
