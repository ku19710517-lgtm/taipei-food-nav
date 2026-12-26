# 台北高評分商家導航

手機友善的台北美食／景點／伴手禮導航，7 大類共 **130 間** Google 高評分店家。

🔗 **線上版本**：https://ku19710517-lgtm.github.io/taipei-food-nav/

## 類別

| 類別 | 說明 |
|------|------|
| ☕ 咖啡 | 18 家・早午餐・甜點・不限時 |
| 🍜 拉麵 | 21 家・湯頭・沾麵・麻油雞・豚骨 |
| 🥩 燒烤 | 23 家・韓式・燒肉・串燒・鐵板燒 |
| 🍲 麻辣鍋 | 16 家・鴛鴦鍋・蒙古麻辣鍋・藥膳 |
| 🥢 小吃 | 21 家・雞排・臭豆腐・牛肉麵・刈包 |
| 🍰 甜點 | 16 家・咖啡廳・手作・冰品 |
| 🛍️ 伴手禮 | 15 家・鳳梨酥・百年老店・伴手禮 |

## 功能

- 依**評分**排序，顯示星等與評論數
- 每張卡片有「導航」（Google Maps 路線規劃）與「搜尋」兩個按鈕
- 類別篩選 + 關鍵字搜尋（即時過濾）
- 離線友好：單一自含 `index.html`，無 CDN／無外部依賴、無需 build 即可開啟

## 檔案結構

```
taipei-food-nav/
├── index.html      # 產出的單頁網站（自含，可直接開啟）
├── build.py        # 由 data/*.json 產生 index.html
├── verify.py       # 驗證產出檔案完整性
├── data/           # 各類別店家資料（JSON）
│   ├── cafe.json
│   ├── ramen.json
│   ├── bbq.json
│   ├── hotpot.json
│   ├── snack.json
│   ├── dessert.json
│   └── souvenir.json
└── .gitignore
```

## 重新產生網站

```bash
python build.py     # 產生 index.html
python verify.py    # 驗證：卡片數、連結數、佔位符、utf8
```

## 資料來源

店家評分與評論數來自 Google Maps；連結皆指向 Google Maps（導航／搜尋）。
