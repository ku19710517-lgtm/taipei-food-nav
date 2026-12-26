import json, os, html, urllib.parse, io

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")
OUT = os.path.join(BASE, "index.html")

CATS = [
    ("cafe",     "咖啡廳",   "☕", "約 18 間 · 早午餐 / 手沖 / 自家烘焙"),
    ("ramen",    "拉麵",     "🍜", "約 21 間 · 雞白湯 / 豚骨 / 沾麵 / 素食"),
    ("bbq",      "燒肉牛排", "🥩", "約 23 間 · 和牛 / 日式 / 個人燒肉 / 吃到飽"),
    ("hotpot",   "火鍋",     "🍲", "約 16 間 · 麻辣鍋 / 涮涮鍋 / 壽喜燒"),
    ("snack",    "小吃必比登","🍚","約 21 間 · 米其林必比登推薦名店"),
    ("dessert",  "甜點",     "🍰", "約 16 間 · 法式甜點 / 蛋糕 / 冰淇淋"),
    ("souvenir", "伴手禮",   "🎁", "約 15 間 · 鳳梨酥 / 牛軋餅 / 茶葉"),
]

def load(k):
    with io.open(os.path.join(DATA, k + ".json"), encoding="utf-8") as f:
        return json.load(f)

def gmaps(x):
    """產生 Google Maps 導覽連結（可導航、可評價）"""
    name = x["n"]
    if x.get("pid"):
        return "https://www.google.com/maps/search/?api=1&query=%s&query_place_id=%s" % (
            urllib.parse.quote(name), x["pid"])
    if x.get("lat") and x.get("lng"):
        return "https://www.google.com/maps/search/?api=1&query=%s&query_place_id=%s" % (
            urllib.parse.quote(name), x["pid"] if x.get("pid") else "")
    # 沒座標就用名稱 + 地址搜尋
    q = name
    if x.get("a") and "依店家公告" not in x["a"]:
        q = name + " " + x["a"]
    return "https://www.google.com/maps/search/?api=1&query=" + urllib.parse.quote(q)

def dir_link(x):
    """導航：有座標用座標，否則用店名+地址當目的地（Google 會自動解析成店並開路線）"""
    if x.get("lat") and x.get("lng"):
        return "https://www.google.com/maps/dir/?api=1&destination=%s,%s" % (x["lat"], x["lng"])
    dest = x["n"]
    if x.get("a") and "依店家公告" not in x["a"]:
        dest = dest + " " + x["a"]
    return "https://www.google.com/maps/dir/?api=1&destination=" + urllib.parse.quote(dest)

cards = {}
counts = {}
for key, label, emoji, desc in CATS:
    items = load(key)
    items.sort(key=lambda z: (-z["r"], -(z.get("c") or 0)))
    counts[key] = len(items)
    buf = []
    for x in items:
        reviews = ("%s 則評論" % format(x["c"], ",")) if x.get("c") else "評論數未標示"
        card_html = (
            '<article class="card" data-cat="%s" data-r="%.1f" data-k="%s" data-t="%s">'
            '<div class="rwrap">'
            '<a class="rtitle" href="%s" target="_blank" rel="noopener">%s</a>'
            '<span class="stars">%.1f</span>'
            '<span class="rcount">%s</span>'
            '</div>'
            '<div class="meta">%s</div>'
            '<div class="tags">%s</div>'
            '<div class="desc">%s</div>'
            '<div class="note">%s</div>'
            '<div class="acts">'
            '<a class="btn nav" href="%s" target="_blank" rel="noopener">🧭 導航</a>'
            '<a class="btn rev" href="%s" target="_blank" rel="noopener">⭐ 看評價</a>'
            '</div>'
            '</article>'
        ) % (
            key, x["r"], html.escape(x.get("k", "")), html.escape(x["n"] + " " + x.get("s", "") + " " + x.get("d", "") + " " + x.get("a", "")),
            html.escape(dir_link(x)), html.escape(x["n"]), x["r"], reviews,
            html.escape(x.get("d", "") + " ｜ " + x.get("a", "")),
            "".join('<span class="tag">%s</span>' % html.escape(t.strip()) for t in x.get("k", "").split("·")),
            html.escape(x.get("s", "")),
            html.escape(x.get("h", "") + " ｜ " + x.get("p", "")),
            html.escape(dir_link(x)), html.escape(gmaps(x))
        )
        buf.append(card_html)
    cards[key] = "".join(buf)

total = sum(counts.values())

tab_btns = []
nav_btns = []
for key, label, emoji, desc in CATS:
    tab_btns.append('<button class="tab" data-cat="%s">%s %s <b>%d</b></button>' % (key, emoji, label, counts[key]))
    nav_btns.append(
        '<a class="jump" href="#cat-%s"><span class="je">%s</span>'
        '<span class="jt">%s</span><span class="jc">%d 家</span></a>' % (key, emoji, label, counts[key])
    )

HTML = """<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>台北 Google 高評分商家導航</title>
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Ctext y='.9em' font-size='90'%3E%F0%9F%8D%B1%EF%B8%8F%3C/text%3E%3C/svg%3E">
<meta name="theme-color" content="#0d1117">
<meta name="description" content="台北 7 大類 130 間 Google 高評分店家導航，手機friendly，含 Google Maps 導航連結。">
<style>
*{box-sizing:border-box;margin:0;padding:0}
:root{
  --bg:#0d1117;--panel:#161b22;--panel2:#1c2330;--line:#2a3441;
  --tx:#e6edf3;--tx2:#9aa7b4;--acc:#ff8a3d;--acc2:#ffc857;--ok:#3fb950;
}
body{background:var(--bg);color:var(--tx);font-family:"Noto Sans TC","Microsoft JhengHei",system-ui,sans-serif;line-height:1.6;padding:0 0 60px}
.wrap{max-width:1180px;margin:0 auto;padding:0 16px}
header{background:linear-gradient(135deg,#1a2230,#0d1117);border-bottom:1px solid var(--line);padding:34px 0 26px;margin-bottom:22px}
h1{font-size:30px;letter-spacing:.5px}
h1 span{color:var(--acc)}
.sub{color:var(--tx2);font-size:14px;margin-top:6px}
.stats{display:flex;gap:10px;flex-wrap:wrap;margin-top:16px}
.stat{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:8px 14px;font-size:13px;color:var(--tx2)}
.stat b{color:var(--acc2);font-size:16px;margin-right:4px}
.searchbox{position:sticky;top:0;z-index:20;background:var(--bg);padding:14px 0 10px;border-bottom:1px solid var(--line)}
#q{width:100%;padding:13px 16px;font-size:16px;border-radius:10px;border:1px solid var(--line);background:var(--panel);color:var(--tx)}
#q:focus{outline:none;border-color:var(--acc)}
.tabs{display:flex;gap:8px;overflow-x:auto;padding:12px 0 4px;scrollbar-width:thin}
.tab{white-space:nowrap;padding:8px 14px;border-radius:20px;border:1px solid var(--line);background:var(--panel);color:var(--tx2);cursor:pointer;font-size:14px;font-family:inherit}
.tab b{color:var(--acc2)}
.tab.on{background:var(--acc);border-color:var(--acc);color:#1a1208;font-weight:700}
.tab.on b{color:#1a1208}
.jumpgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:12px;margin:22px 0 30px}
.jump{display:flex;align-items:center;gap:12px;background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:14px 16px;text-decoration:none;color:var(--tx);transition:.15s}
.jump:hover{border-color:var(--acc);transform:translateY(-2px);background:var(--panel2)}
.je{font-size:26px}
.jt{font-weight:700;font-size:15px;display:block}
.jc{color:var(--tx2);font-size:12px}
.sec{margin:34px 0 16px;display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.sec h2{font-size:22px}
.sec .cnt{color:var(--tx2);font-size:13px}
.sec .sd{color:var(--tx2);font-size:13px;width:100%}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(330px,1fr));gap:14px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:15px 16px;display:flex;flex-direction:column;gap:7px}
.card:hover{border-color:#3d4b5c}
.rwrap{display:flex;align-items:baseline;gap:8px;flex-wrap:wrap}
.rtitle{color:var(--tx);text-decoration:none;font-weight:700;font-size:16.5px}
.rtitle:hover{color:var(--acc);text-decoration:underline}
.stars{background:#1f2937;color:var(--acc2);font-weight:700;font-size:13px;padding:1px 8px;border-radius:10px;border:1px solid #38445a}
.rcount{color:var(--tx2);font-size:12px}
.meta{color:var(--tx2);font-size:12.5px}
.tags{display:flex;gap:6px;flex-wrap:wrap}
.tag{background:#22303f;color:#8fd0ff;font-size:11.5px;padding:2px 9px;border-radius:9px}
.desc{color:var(--tx);font-size:13.5px}
.note{color:var(--tx2);font-size:12px;border-left:2px solid var(--line);padding-left:8px}
.acts{display:flex;gap:8px;margin-top:auto;padding-top:4px}
.btn{text-decoration:none;font-size:13px;padding:8px 13px;border-radius:9px;font-weight:600;font-family:inherit}
.btn.nav{background:var(--acc);color:#1a1208}
.btn.nav:hover{background:#ff9d5c}
.btn.rev{background:var(--panel2);color:var(--tx);border:1px solid var(--line)}
.btn.rev:hover{border-color:var(--acc);color:var(--acc)}
.hidden{display:none!important}
.empty{text-align:center;color:var(--tx2);padding:50px 0;font-size:15px}
footer{color:var(--tx2);font-size:12.5px;border-top:1px solid var(--line);margin-top:40px;padding-top:20px}
@media(max-width:600px){h1{font-size:22px}.grid{grid-template-columns:1fr}}
</style>
</head>
<body>
<header><div class="wrap">
<h1>🍽 台北 <span>Google 高評分商家導航</span></h1>
<div class="sub">依 Google 商家評分與評論數整理 · 分類瀏覽 · 點「🧭 導航」直接開 Google 地圖導航路徑</div>
<div class="stats">
  <div class="stat"><b>{{TOTAL}}</b>家店家</div>
  <div class="stat"><b>7</b>大分類</div>
  <div class="stat"><b>4.0+</b>Google 評分門檻</div>
  <div class="stat">📅 資料更新 2026-12-26</div>
</div>
</div></header>

<div class="searchbox"><div class="wrap">
<input id="q" type="search" placeholder="🔍 搜尋店名、區域、菜色（如：雞白湯、甜點、西門町）…">
<div class="tabs">
<button class="tab on" data-cat="all">全部</button>
{{TABS}}
</div>
</div></div>

<div class="wrap">
<div class="jumpgrid">{{NAV}}</div>

{{SECTIONS}}

<div class="empty hidden" id="no">找不到符合的店家，換個關鍵字試試～</div>

<footer>
<b>資料來源</b>：各店家 Google 商家資訊（gofind 找地方、GoFind 排行榜、rankedfood.com、漫途旅遊誌、Marie Claire、cubeLV、beauty321 等 2026-10～12 彙整）<br>
<b>說明</b>：評分與評論數會隨時間變動；標示「依店家公告」者代表未取得精確地址，請點導航連結在 Google 地圖確認。<b>出發前務必看店家粉專的營業時間與公休</b>。價格含 10% 服務費與季節性調整，僅供參考。<br>
<b>導航</b>：點「🧭 導航」開啟 Google 地圖路線規劃；點「⭐ 看評價」直接跳該店 Google 商家頁。
</footer>
</div>

<script>
const Q=document.getElementById('q');
const tabs=[...document.querySelectorAll('.tab')];
const cards=[...document.querySelectorAll('.card')];
const secs=[...document.querySelectorAll('.sec')];
const NO=document.getElementById('no');
let cat='all';
function apply(){
  const kw=Q.value.trim().toLowerCase();
  let hit=0;
  cards.forEach(c=>{
    const okCat = cat==='all' || c.dataset.cat===cat;
    const okKw  = !kw || c.dataset.t.toLowerCase().includes(kw);
    const show  = okCat && okKw;
    c.classList.toggle('hidden',!show);
    if(show)hit++;
  });
  secs.forEach(s=>{ s.classList.toggle('hidden', hit===0); });
  NO.classList.toggle('hidden', hit>0);
}
tabs.forEach(b=>b.addEventListener('click',()=>{
  tabs.forEach(x=>x.classList.remove('on')); b.classList.add('on');
  cat=b.dataset.cat; apply();
  if(cat!=='all'){
    const t=document.getElementById('cat-'+cat);
    if(t) window.scrollTo({top:t.offsetTop-110,behavior:'smooth'});
  } else window.scrollTo({top:document.querySelector('.jumpgrid').offsetTop-110,behavior:'smooth'});
}));
Q.addEventListener('input',apply);
</script>
</body>
</html>
"""

sections = []
for key, label, emoji, desc in CATS:
    sections.append(
        '<div class="sec" id="cat-%s"><h2>%s %s</h2><span class="cnt">%d 家</span><span class="sd">%s</span></div>'
        '<div class="grid">%s</div>' % (key, emoji, label, counts[key], desc, cards[key])
    )

out = HTML
out = out.replace('{{TOTAL}}', str(total))
out = out.replace('{{TABS}}', "".join(tab_btns))
out = out.replace('{{NAV}}', "".join(nav_btns))
out = out.replace('{{SECTIONS}}', "".join(sections))
with io.open(OUT, "w", encoding="utf-8") as f:
    f.write(out)
print("BUILD OK ->", OUT)
print("total:", total)
for k, l, e, d in CATS:
    print("  %-9s %-12s %2d" % (k, l, counts[k]))
