# Media Post Studio — Safe Zones, Channel Presets & Plan Schemas

## 1. 9:16 Vertical Short-Form Safe Zones (Reels / Shorts / TikTok)

On `1080 x 1920` vertical videos, platform UI overlays cover the edges:
- **Top 14% (`y: 0..270px`)**: Camera icon, status bar, Reels/Shorts header — avoid placing critical text here.
- **Bottom 22% (`y: 1500..1920px`)**: Account handle, caption text, audio ticker, progress bar — **NEVER put subtitles at the very bottom edge!**
- **Right 15% (`x: 918..1080px`)**: Like, comment, share, and bookmark buttons.
- **Sweet-Spot Subtitle Zone (`default` in `video_post.py`)**:
  - Vertical (`9:16`): Centered horizontally within `x: 72..920px`, anchored around **`y = 70%–75%` from top** (cleanly above the bottom caption chrome while never blocking the central product/pet!).
  - Landscape (`16:9`) & Square (`1:1`): Anchored cleanly at **`y = 82%–88%` from top** with generous side margins.

---

## 2. Standard Korean E-Commerce & SNS Image Presets

| Preset Key | Pixels (`W x H`) | Best Channel Use |
| :--- | :--- | :--- |
| `1:1` | `1000 x 1000` | Coupang / Naver SmartStore representative thumbnail, Instagram square |
| `3:4` | `1000 x 1333` | SmartStore / Coupang detail-page section hero |
| `4:5` | `1080 x 1350` | Instagram feed portrait (maximum mobile screen height) |
| `9:16` | `1080 x 1920` | Instagram Reels / YouTube Shorts / TikTok cover & vertical video |
| `16:9` | `1920 x 1080` | YouTube thumbnail, homepage hero banner, horizontal promo video |

---

## 3. Subtitle Plan JSON Schema (`video_post.py subtitle --plan subs.json`)

```json
{
  "style": "clean-pill",
  "position": "safe-bottom",
  "font_path": null,
  "font_size": null,
  "accent_color": "#F37021",
  "text_color": "#FFFFFF",
  "pill_color": "#1E1A18",
  "pill_opacity": 0.78,
  "top_badge": {
    "text": "세이프온 데일리 패드",
    "bg_color": "#F37021",
    "text_color": "#FFFFFF"
  },
  "logo": {
    "path": "input/logo.png",
    "corner": "top-right",
    "width_ratio": 0.16,
    "opacity": 0.92
  },
  "subtitles": [
    {
      "start": 0.3,
      "end": 2.6,
      "text": "물 한 컵을 부어도\n1초 만에 뽀송하게 흡수!"
    },
    {
      "start": 2.8,
      "end": 5.2,
      "text": "무향 안심 설계 · 백색 펄프\n우리 강아지 매일 쓰는 배변패드"
    }
  ]
}
```

### Built-In Subtitle Styles
- **`clean-pill`** *(default, best for Korean D2C Reels/Shorts)*: Crisp bold Korean text centered inside a smooth rounded dark translucent pill with soft drop shadow.
- **`light-pill`**: Warm ivory/white rounded pill (`#FAF5EE`, 92% opacity) with deep espresso/charcoal text — ideal for bright sunlit Korean pet-living videos!
- **`bold-outline`**: Transparent background with thick dark outline stroke + drop shadow behind crisp white text (classic YouTube/TikTok style).
- **`brand-bar`**: Full-width sleek lower-third tinted brand strip for corporate/explainer videos.

---

## 4. Photo Overlay Plan JSON Schema (`image_post.py overlay --plan overlay.json`)

```json
{
  "font_path": null,
  "scrim": {
    "position": "top",
    "height_ratio": 0.42,
    "color": "#1E1916",
    "max_opacity": 0.52
  },
  "badges": [
    {
      "text": "SAP 고흡수 · 무향 안심 설계",
      "x_ratio": 0.5,
      "y_ratio": 0.08,
      "bg_color": "#F37021",
      "text_color": "#FFFFFF",
      "font_scale": 0.028
    }
  ],
  "texts": [
    {
      "text": "매일 쓰는 패드니까\n더 안전하게, 세이프온",
      "x_ratio": 0.5,
      "y_ratio": 0.17,
      "align": "center",
      "color": "#FFFFFF",
      "font_scale": 0.062,
      "shadow": true
    },
    {
      "text": "소형 40×50cm · 100매 대용량",
      "x_ratio": 0.5,
      "y_ratio": 0.31,
      "align": "center",
      "color": "#FAF5EE",
      "font_scale": 0.032,
      "shadow": true
    }
  ],
  "logo": {
    "path": "input/logo.png",
    "corner": "bottom-right",
    "width_ratio": 0.18,
    "opacity": 0.95
  }
}
```
