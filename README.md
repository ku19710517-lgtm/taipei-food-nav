# 全台灣高評分商家導航

手機友善的**全台灣 22 縣市**美食／甜點／伴手禮導航，**4,260 間** Google 高評分店家，含外島（金門、澎湖、連江）。

🔗 **線上版本**：https://ku19710517-lgtm.github.io/taipei-food-nav/

## 涵蓋範圍

| 區域 | 店家數 | 區域 | 店家數 |
|------|--------|------|--------|
| 台北市 | 519 | 嘉義市 | 136 |
| 新北市 | 362 | 嘉義縣 | 162 |
| 桃園市 | 256 | 屏東縣 | 246 |
| 台中市 | 208 | 雲林縣 | 221 |
| 台南市 | 167 | 彰化縣 | 202 |
| 高雄市 | 188 | 南投縣 | 236 |
| 基隆市 | 128 | 苗栗縣 | 126 |
| 新竹市 | 134 | 新竹縣 | 136 |
| 花蓮縣 | 129 | 台東縣 | 129 |
| 宜蘭縣 | 173 | **金門縣** | 138 |
| 澎湖縣 | 154 | **連江縣** | 110 |

## 類別（7 類）

☕ 咖啡廳 648｜🍜 拉麵 562｜🥩 燒肉牛排 567｜🍲 火鍋 638｜🥢 小吃必比登 666｜🍰 甜點 588｜🛍️ 伴手禮 592

## 功能

- **雙維度篩選**：上方類別頁籤（全部／7 類）＋ 縣市頁籤（全台灣／22 縣市）
- **關鍵字搜尋**：即時過濾店名、縣市、菜色
- **每張卡片**：Google 評分、評論數、地址、類別標籤
- **雙連結**：「🧭 導航」帶經緯度直接開路線規劃｜「⭐ 看評價」跳 Google 商家頁
- **離線友好**：單一自含 `index.html`（~5 MB），無 CDN／無外部依賴

## 檔案結構

```
taipei-food-nav/
├── index.html              # 產出的單頁網站（自含）
├── build.py                # 由 data/ 產生 index.html
├── qa.py                   # 品質驗收（連結完整性、縣市覆蓋、編碼）
├── verify.py               # 輕量驗證
├── progress.json           # 建置進度
├── data/
│   ├── regions/            # 抓取結果：<region>__<category>[ N].json
│   ├── cafe.json … souvenir.json   # 人工精選資料（台北，含特色描述）
│   └── ...
└── scraper/
    ├── capture_ref.py      # 從瀏覽器擷取 Google Maps API 參考 payload
    ├── make_plan.py        # 產生 343 個抓取工作（22 縣市 × 7 類別 × 搜尋中心）
    ├── scrape.py           # 批次抓取（requests 直連 Google Maps 內部端點）
    ├── clean_addr.py       # 清洗地址（去郵碼／去重複店名）
    ├── quality.py          # 抓取結果統計
    └── ref_pb.txt          # API 參考 payload
```

## 重新產生網站

```bash
python build.py     # 產生 index.html
python qa.py        # 品質驗收
```

## 重新抓取資料

```bash
cd scraper
python capture_ref.py    # 1. 擷取 API 參考 payload（需瀏覽器）
python make_plan.py      # 2. 產生抓取計畫
python scrape.py         # 3. 批次抓取（約 20 分鐘）
python clean_addr.py     # 4. 清洗地址
cd .. && python build.py # 5. 重建網站
```

### 抓取原理

Google Maps 搜尋結果透過內部端點取得：

```
GET https://www.google.com/search?tbm=map&hl=zh-TW&gl=tw&q=<query>&pb=<payload>
```

`pb` 參數攜帶地圖中心座標與縮放層級，逐一改寫中心點即可掃過全台。回應的店家紀錄位於 `payload[64][i][1]`，欄位如下：

| 索引 | 內容 |
|------|------|
| `rec[4][7]` | 評分（float） |
| `rec[9][2:4]` | 緯度、經度 |
| `rec[11]` | 店名 |
| `rec[13]` | 類別陣列 |
| `rec[18]` | 地址 |
| `rec[37][1]` | 評論數 |
| `rec[78]` | place_id（`ChIJ...`） |

## 資料來源

各店家評分、評論數、地址、座標皆來自 Google Maps 商家資訊。
評分與評論數會隨時間變動；出發前請確認店家營業時間與公休。
