# 12. Beginner Troubleshooting FAQ (30+ Instant Fixes) & Practice Curriculum

## Part A: "Why Isn't This Working?!" — 3-Second Symptom-to-Fix Table

| # | Beginner Symptom (증상) | Instant Cause & Fix (원인 & 3초 해결법) |
| :--- | :--- | :--- |
| 1 | **갑자기 모든 색과 사진이 사라지고 흑백 선만 보여요!** | Accidental Outline View! Press **`Ctrl + Y`** (Mac: `Cmd + Y`) to restore full color immediately. |
| 2 | **클릭했는데 화면이 흐려지고 바깥 오브젝트가 선택이 안 돼요!** | Stuck in **Isolation Mode (`격리 모드`)** after double-clicking a group! Press **`Esc`** twice (or double-click empty white canvas). |
| 3 | **선택했는데 크기 조절하는 네모 점(바운딩 박스)이 안 보여요!** | Bounding Box accidentally hidden! Press **`Ctrl + Shift + B`** (Mac: `Cmd + Shift + B`) (`보기 > 테두리 상자 표시`). |
| 4 | **오브젝트를 클릭했는데 선택 파란 선 자체가 안 보여요!** | Edges accidentally hidden! Press **`Ctrl + H`** (Mac: `Cmd + H`) (`보기 > 가장자리 표시`). |
| 5 | **V, A, P, T 같은 단축키가 아예 안 먹어요!** | Windows/macOS keyboard is in **Korean input mode (`한글`)**! Press **`한/영`** to switch to English! |
| 6 | **도형이나 글자가 아예 클릭·선택이 안 돼요!** | Either (a) Object is locked -> press **`Ctrl + Alt + 2`** (`Unlock All`), OR (b) Layer has a **Padlock icon** in `레이어 (F7)` -> click the padlock to unlock. |
| 7 | **도형을 줄였는데 테두리 선이 엄청 뚱뚱해졌어요!** | Press **`Ctrl + K`** (`환경 설정 > 일반`) -> check **`획 및 효과 크기 조절 (Scale Strokes & Effects)`**! |
| 8 | **도형을 살짝 옮기려는데 뚝뚝 끊겨서 미세 조정이 안 돼요!** | Turn OFF **`보기 > 픽셀에 물리기 (View > Snap to Pixel)`** and **`격자에 물리기 (Snap to Grid)`**. |
| 9 | **색상을 골랐는데 면 색이 안 바뀌고 테두리 색만 바뀌어요!** | The **Stroke box** was active in front of the Fill box! Press **`X`** to bring Fill forward (or `Shift + X` to swap them). |
| 10 | **펜 툴로 선만 그리려는데 자꾸 안쪽에 흰색 면이 채워져요!** | Set **Fill to None (`/`)** before drawing lines with `P`! |
| 11 | **펜 툴 곡선 그린 다음 직선으로 꺾고 싶은데 계속 휘어요!** | Click **once directly on the anchor point you just placed** to snap off the outgoing handle, then click your next point. |
| 12 | **글자를 줄이려고 모서리를 당겼는데 글씨가 찌그러졌어요!** | Always hold **`Shift`** while dragging corners! (Or use `속성` panel `W`/`H` with the chain link icon locked.) |
| 13 | **글자 상자 오른쪽 아래에 빨간 `[+]` 표시가 떠요!** | **Overset text** (text doesn't fit inside the Area Type box)! Drag the box bigger or decrease font size (`Ctrl + Shift + <`). |
| 14 | **텍스트에 그라디언트를 눌렀는데 글자가 까맣게 변했어요!** | Live text ignores direct gradient swatches. Add a `New Fill` inside **`모양 (Appearance, Shift + F6)`** panel, OR outline text (`Ctrl + Shift + O`) + Compound Path (`Ctrl + 8`) first. |
| 15 | **파일 열었더니 글자 뒤에 분홍색 형광펜처럼 칠해져 있어요!** | **Missing Font (`누락된 글꼴`)**! Install the font on your PC or activate via Adobe Fonts (`문자 > 글꼴 찾기/바꾸기`). |
| 16 | **남에게 `.ai` 파일을 보냈더니 사진이 안 보인대요!** | Image was **Linked (`링크`)**, not Embedded! Open `윈도우 > 링크 (Links)` -> select images -> click **`포함 (Embed)`** and re-save. |
| 17 | **남에게 `.ai` 파일을 보냈더니 글꼴이 굴림/돋움으로 깨졌대요!** | Forgot to outline fonts! Save an editable copy first, then `Ctrl + A` -> **`Ctrl + Shift + O`** (`문자 > 윤곽선 만들기`) before sending. |
| 18 | **클리핑 마스크(`Ctrl+7`)를 눌렀는데 다 사라지거나 에러가 나요!** | The **mask shape MUST be on TOP** (`Ctrl + Shift + ]`) AND must be a single path/compound path (if masking with multiple shapes, select them and press `Ctrl + 8` first!). |
| 19 | **패스파인더로 합쳤더니 선(Stroke)들이 이상하게 날아가거나 겹쳐요!** | Convert strokes to shapes FIRST via `오브젝트 > 패스 > 윤곽선 (Object > Path > Outline Stroke)`, then run Pathfinder `합치기 (Unite)`. |
| 20 | **PNG로 내보냈는데 아트보드 바깥에 둔 잡동사니까지 같이 나왔어요!** | In `파일 > 내보내기 > 다른 이름으로 내보내기 (Export As)`, check **`대지 사용 (Use Artboards)`** (or use `화면용으로 내보내기 Ctrl + Alt + E`). |
| 21 | **인쇄했더니 색상이 화면보다 너무 탁하고 어둡게 나왔어요!** | Designed in **RGB** (bright glowing screen light) instead of **CMYK** (paper ink)! Always start print files in CMYK (`파일 > 문서 색상 모드 > CMYK`). |
| 22 | **인쇄 후 재단된 종이 가장자리에 하얀 띠가 생겼어요!** | Missing **Bleed (`도련 3mm`)**! Extend background color/images 3mm past the artboard edge to the red bleed line. |
| 23 | **인쇄한 그림자나 3D 효과가 계단처럼 깨져 보여요!** | Check `효과 > 문서 래스터 효과 설정 (Document Raster Effects Settings)` -> change from `72 ppi` to **`300 ppi`**! |
| 24 | **정렬(Align) 눌렀는데 기준 도형까지 같이 움직여 버려요!** | Select objects -> click the anchor object **one more time without Shift** (thick blue outline = **Key Object**), then click Align! |
| 25 | **우측 패널들이 다 사라졌거나 화면이 엉망이 됐어요!** | Press **`Tab`** first (in case panels were hidden), or run `윈도우 > 작업 영역 > 필수 클래식 재설정 (Reset Essentials Classic)`. |
| 26 | **이미지 추적(`Image Trace`) 했는데 배경 흰 사각형이 같이 따졌어요!** | Open `윈도우 > 이미지 추적` -> expand `고급 (Advanced)` -> check **`흰색 무시 (Ignore White)`** before clicking `확장 (Expand)`! |
| 27 | **글자 외곽선(Stroke)을 두껍게 했더니 글자 안쪽이 파먹혀요!** | Open `모양 (Appearance, Shift + F6)` -> `새 선 추가` -> drag **`선 (Stroke)` BELOW `문자 (Characters)`**! |
| 28 | **SVG 파일을 일러스트에서 열었더니 레이어가 전부 `Layer 1` 하나에 뭉쳐있어요!** | Click `Layer 1` in `레이어 (F7)` -> panel menu `≡` -> **`레이어로 릴리스(순서) (Release to Layers (Sequence))`** -> drag sublayers above `Layer 1`. |
| 29 | **확대/축소하는데 마우스 휠로 안 되고 화면이 위아래로만 스크롤돼요!** | Hold **`Alt`** (Mac: `Option`) while scrolling the mouse wheel! (Or enable `마우스 휠로 확대/축소` in `Ctrl + K > 일반`.) |
| 30 | **도형 모서리를 둥글게 만드는 동그란 점(라이브 코너)이 안 보여요!** | Turn on `보기 > 모퉁이 위젯 표시 (View > Show Corner Widget)` (note: zoom in slightly if the shape is tiny). |

---

## Part B: Goal-Based Beginner Practice Curriculums (목적별 실습 코스)

When a beginner asks *"일러스트 처음인데 어디서부터 공부해야 해?"*, ask which track fits their goal and walk them through **1 short lesson at a time**:

### Track 1: 30-Minute Survival Crash Course (오늘 당장 파일 열고 수정하기)
1. **Lesson 1 (5분)**: `필수 클래식` 작업 영역 세팅 + `Space`(이동), `Alt+휠`(확대), `Ctrl+0`(화면 맞춤), `Ctrl+Y`(응급 복구) 익히기
2. **Lesson 2 (8분)**: `V`(선택) vs `A`(직접 선택) + `Ctrl+G`(그룹) + `Esc`(격리 모드 탈출) + `F7`(레이어 눈/자물쇠)
3. **Lesson 3 (8분)**: `M`/`L` 도형 + 라이브 모퉁이 둥글리기 + `X`/`Shift+X`/`/`(면과 선) + `I`(스포이드)
4. **Lesson 4 (9분)**: `T`(글자 수정) + `파일 > 가져오기`(사진 넣기) + `Ctrl+7`(클리핑 마스크) + `Ctrl+Alt+E`(PNG 내보내기)

### Track 2: Packaging & Print File Editing Track (회사 패키지·`design-to-svg` 산출물 수정용)
1. **Lesson 1**: `02_layers_outlined.svg` 열기 → `Release to Layers (Sequence)` 10초 레이어 분리 → `.ai` 저장
2. **Lesson 2**: `Shift+O`(대지 도구)로 물리 `mm` 규격·도련 `3mm` 확인 + `치수 도구(Dimension Tool)`로 폭 검수
3. **Lesson 3**: `A` / `선택 > 동일 > 칠 색상`으로 SKU별 하단 물결 컬러 바꾸기 (글로벌 스와치 활용)
4. **Lesson 4**: 편집용 SVG에서 폰트 설치 → 오타/중량 수정 → `Ctrl+Shift+O` 윤곽선 변환 → `K100` 먹 검정 & `링크 포함(Embed)` 최종 7단계 검수

### Track 3: Logo, Badge & Banner Creation Track (로고·배지·SNS 배너 직접 만들기)
1. **Lesson 1**: 기본 도형 + `Shift+M`(도형 구성 도구) & `패스파인더`로 깔끔한 아이콘·배지 실루엣 만들기
2. **Lesson 2**: `Shift+~`(곡률 도구) & `P`(펜 툴)로 부드러운 물결선과 심플 캐릭터 곡선 따기
3. **Lesson 3**: `모양(Appearance)` 패널로 스티커 흰 테두리 글자 만들기 + `패스 이동(Offset Path)` 컷라인
4. **Lesson 4**: `이미지 추적(Image Trace)`으로 기존 로고 벡터화 + `아트웍 다시 칠하기(Recolor)` & `목업(Mockup)`으로 실물 미리보기
