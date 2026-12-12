# Good Friend Company — B2B2C Importer Catalog & Wholesale Detail-Page SSOT

This reference encodes the real business model, importer metadata, product portfolio, and mandatory B2B2C wholesale distribution rules for **(주)굿프랜드컴퍼니 (`goodpetmall.kr`)**.

---

## 1. B2B2C Wholesale Distribution Model (CRITICAL HARD RULES)

(주)굿프랜드컴퍼니 imports and distributes pet products, creating official product detail pages (`공급용 상세페이지`) that **multiple external resellers and retailers** (Naver SmartStore, Coupang, 11st, Gmarket, Auction, pet specialty malls) copy and upload directly onto their own storefronts.

Because every reseller sets its own price, shipping policy, promotions, and customer service, the main detail page body MUST follow strict B2B2C neutrality:

### STRICTLY FORBIDDEN Inside the Main Detail Page Body
1. **No Shipping / Delivery / Return / Exchange Policies**: Never include shipping fees (`3,000원`, `40,000원 이상 무료배송`), courier names (`CJ대한통운`), cutoff times (`오후 2시 당일발송`), or exchange/return addresses inside the main product detail page.
2. **No Prices, Discounts, or Coupon Badges**: Never embed prices (`5,300원`), discount percentages (`10% 쿠폰`, `49% 할인`), or seasonal event banners (`연말결산`, `특가`) in the main detail page.
3. **No Mall-Specific Branding (`굿펫몰` / `GP MALL`)**: Do not lock the main detail page to `굿펫몰` storefront wording or `굿펫몰 공식파트너` claims. Brand ownership belongs to the **product brand** (`GOOD FRIEND / 굿프랜드`, `도모다찌`, `메이크슈어`, `덱사스`, `릿첼`, `기그위`, etc.) and the legal importer field (`수입판매원: (주)굿프랜드컴퍼니`).
4. **No Fake or Mall-Specific Reviews**: Do not fabricate reviews or copy reviews from a specific mall. Only include an optional review block if the user explicitly supplies verified, distributor-cleared review quotes/photos.

> **Optional Separate Mall Header**: Only if the user explicitly asks for an additional 자사몰(`굿펫몰`) version, export the mall trust banner (`굿펫몰 본사발송 / 유통기한 책임보장`) as a **separate standalone file** (`00-mall-banner.jpg`) so the main wholesale detail page remains 100% clean for external resellers.

### MANDATORY Deliverables for Resellers
1. **Complete Legal Product Disclosure Block** (matching Korean law for feed/treats or pet supplies).
2. **Reseller Listing Copy Pack (`listing-copy.txt`)**: Alongside exported images, always generate a short plain-text file with 6–10 crisp `#해시태그` keywords, a 1-line product summary, and bulleted specs so resellers (and the internal team) can copy-paste into SmartStore/Coupang/Cafe24 listing fields.
3. **Dual-Compatible Export Sizes**:
   - Standard modern width: **`1000px`** (current 2025 Good Friend standard) or **`860px`** (legacy ESMPlus / SmartStore reseller standard).
   - Export **both** safely sliced images (`2,000–3,000px` max height per slice for Coupang/SmartStore/open-market upload limits) AND an optional single stitched master image if requested.

---

## 2. Importer Default Metadata (Only When Working for `(주)굿프랜드컴퍼니`)

Pre-fill these defaults ONLY when building a detail page for `(주)굿프랜드컴퍼니` (for any other company/brand, ask the user or insert `[확인 필요]`):

- **Importer / Distributor (`수입판매원` / `수입·판매원`)**: `(주)굿프랜드컴퍼니`
- **Address (`주소`)**: `경기도 파주시 광탄면 외화산길 223-28 2,3동`
- **Customer Service (`고객센터` / `소비자상담실`)**: `031-942-2520` (confirm whether reseller-neutral page should display importer CS number — standard Korean labeling requires importer phone)
- **Origin (`원산지` / `제조국`)**: Always ask per SKU (never guess — commonly `중국`, `태국`, `미국`, `일본`, `대한민국`, etc.)
- **Manufacturer (`제조원` / `제조업자`)**: Ask per SKU; default placeholder `[확인 필요: 제조원 또는 협력업체]` if unconfirmed.

---

## 3. Portfolio Map & Category-Specific Blueprints (4 Core Pet Categories)

Inspect which of the 4 company categories the product belongs to, and apply its tailored module sequence and mandatory specs:

### Category A: Dog & Cat Treats, Chews, Jerky & Wet Cans (`간식 / 개껌 / 사사미 / 캔`)
- **Company Lines**: `굿프랜드` (소고기츄, 치킨츄, 대용량간식 1kg, 말랑츄, 마이캣츄, 밀크껌), `도모다찌`, `러브썸(LOVESOME)`, `캣썸(CATSOME)`
- **Recommended Module Arc**:
  `M01 Hero` -> `M02 Mood Flat-Lay` -> `M03 3-USP Strip` -> `M04 WHY (Stress/Oral/Palatability)` -> `M05 Brand Promise + Lifestyle Dog/Cat` -> `M09 Texture/Structure Anatomy` -> `M10 cm Size Ruler` -> `M11 SKU/Option Selector` (if multi-option) -> `M12 Chat FAQ` -> `M14 Hygienic Manufacturing & Certifications` (only if confirmed) -> `M15 Guaranteed Analysis + Feeding Guide + 사료관리법 품질표시`
- **Mandatory Legal Fields (`사료관리법에 의한 품질표시`)**:
  - 제품명, 사료의 종류 (e.g. `단미사료` / `혼합성단미사료` / `보조사료`), 사료의 형태 (e.g. `육포` / `개껌` / `캔`), 사료의 용도 (e.g. `애완동물용, 생후 3개월 이상`), 사용한 원료의 명칭, 등록성분량 (`조단백질`, `조지방`, `조회분`, `조섬유`, `수분` — plus `칼슘`/`인` if listed), 실제 중량(g/kg), 제조일자/유통기한, 원산지, 제조업자, 수입판매원, 주의사항 및 보관방법, 1일 권장 급여량 (체중별 표).
- **Critical Domain Safety Checks**:
  - Never hide secondary proteins (e.g. chicken in a beef-named chew) — flag allergy-relevant ingredients transparently.
  - Never show toxic ingredients (garlic, onion, chili, grapes, chocolate) in any photo or illustration.

### Category B: Pee Pads, Diapers & Cat Litter (`배변패드 / 기저귀 / 고양이 모래`)
- **Company Lines**: `굿프랜드 애견패드` (일반형/절약형/세이프온), `굿프랜드 기저귀`, `주주모래`, `도모다찌향모래`
- **Recommended Module Arc**:
  `M01 Hero` -> `M04 Pain-Point WHY (Leaking, Thinness, Paw Prints, Odor/Dust)` -> `M03 Core Spec Strip` -> `M06 Proof 01 (Absorption/Clumping)` -> `M09 Exploded Multi-Layer / Granule Structure` -> `M08 Expert Pivot (SAP+Pulp balance or Fragrance-Free rationale)` -> `M06 Proof 02 (Leak/Non-Slip/Dust Control)` -> `M10 To-Scale Size Diagram (with A4 reference)` -> `M11 Option/Weight Cards (매수 & 장당 g)` -> `M12 Chat FAQ (Specks, Tolerance, Disposal)` -> `M15 Legal Product Info & Cautions`
- **Key Specs to Collect**:
  - Dimensions (`cm`), sheet count (`매`), weight per sheet (`g` + tolerance), SAP weight (`g`) or litter volume/weight (`L`/`kg`), layer count & exact material per layer, fragrance (`무향` vs scent), safety tests (fluorescence-free, heavy metals, dust).

### Category C: Imported Design Pet Supplies (`화장실 / 캐리어 / 식기 / 미용 / 장난감`)
- **Company Lines**: `MAKESURE (메이크슈어)`, `Dexas (덱사스)`, `GiGwi (기그위)`, `펫츠올`
- **Recommended Module Arc**:
  `M01 Hero` -> *(Optional) Imported Brand Story Strip* -> `M04 WHY / Usage Pain Point` -> `M03 4-Point Feature Grid` -> `M06 Check 01–03 (Key Functional & Material Details)` -> `M09 Exploded Feature / Material Callouts` -> `M10 Blueprint Dimensions & Pet Weight Fit Guide` -> `M11 Color/Size Option Matrix` -> `M13 How to Use & Wash/Care Guide` -> `M12 Chat FAQ` -> `M15 Legal Product Info`
- **Key Specs to Collect**:
  - Brand story (origin country & design philosophy), exact outer/inner dimensions (`W × D × H cm`), product weight (`kg`), recommended pet weight limit (`~N kg`), materials (`PP`, `ABS`, `TPE`, `실리콘`, `스테인리스` etc.), BPA-free/food-grade certifications, color options, washing/assembly instructions.

### Category D: Fences, Safety Gates, Beds & Houses (`울타리 / 안전문 / 쿠션 / 하우스`)
- **Company Lines**: `예글 (YEGLE)`, `Richell (릿첼)`
- **Recommended Module Arc**:
  `M01 Hero (Interior Living Scene)` -> `M04 WHY (Safety / Space / Interior Fit)` -> `M06 Check 01–03 (Locking Mechanism, Stability/Non-Slip, Material Safety)` -> `M09 Structural Detail Close-Ups (Latch, Bar Gap, Corner Joint)` -> `M10 Full Dimension Blueprint & Bar-Spacing Guide` -> `M13 Assembly / Installation Guide (3 Steps)` -> `M11 Size/Expansion Panel Lineup` -> `M12 Chat FAQ` -> `M15 Legal Product Info & Safety Cautions`
- **Key Specs to Collect**:
  - Width/depth/height (`cm`), adjustable extension range (for safety gates), bar spacing (`cm` — critical for small breeds/cats), material (wood/steel/fabric), removable/washable cover details, assembly difficulty/tools required.

---

## 4. Brand Visual Direction Presets (Starting Points)

Adapt colors to the actual product packaging so the detail page and package feel born from the same brand:
- **Good Friend Treats (Warm Orange/Kraft)**: Primary `#E87A1E`, Warm Ivory `#FAF5EE`, Deep Brown Ink `#362419`, Accent Green `#4E8A42` (freshness) or Soft Peach `#FDEBD8`.
- **Good Friend Pads / Hygiene (Clean Warm or Fresh Clinical)**: Match package palette (e.g. Hermes Orange `#E8702A` + Warm Brown `#4A3222` + Ivory `#FAF6F0`, OR Clean Navy `#16467A` + Ice Blue `#F2F7FC`).
- **Imported Design Goods (MAKESURE / Richell / Dexas)**: Editorial Minimal — Off-White `#F8F7F4`, Warm Stone `#EAE6DF`, Deep Charcoal `#222222`, plus 1 restrained accent pulled directly from the product's signature hue.
