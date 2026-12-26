"""Build the Taiwan-wide food & drink navigation single-page app.

Input:
    data/regions/*.json   -- scraped Google Maps places, one file per
                             (region, category[, centre])
    data/<cat>.json       -- hand-curated Taipei sets (legacy, optional)

Output:
    index.html            -- single self-contained page (no CDN, no build
                             step needed to open it)
"""
import html
import io
import json
import os
import urllib.parse

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")
REGIONS = os.path.join(DATA, "regions")
OUT = os.path.join(BASE, "index.html")

CATS = [
    ("cafe",     "☕", "咖啡廳"),
    ("ramen",    "🍜", "拉麵"),
    ("bbq",      "🥩", "燒肉牛排"),
    ("hotpot",   "🍲", "火鍋"),
    ("snack",    "🥢", "小吃必比登"),
    ("dessert",  "🍰", "甜點"),
    ("souvenir", "🛍️", "伴手禮"),
]

CAT_LABEL = {k: l for k, l, e in CATS}
CAT_EMOJI = {k: e for k, l, e in CATS}


def load_regions_meta():
    p = os.path.join(BASE, "scraper", "regions_meta.json")
    if os.path.exists(p):
        return json.load(io.open(p, encoding="utf-8"))
    return []


def load_all():
    """Return {cat: [place,...]} plus {region_name: {cat: [place,...]}}."""
    meta = load_regions_meta()
    order = [m["key"] for m in meta]
    names = {m["key"]: m["name"] for m in meta}

    by_cat = {k: [] for k, _, _ in CATS}
    by_region = {}

    if os.path.isdir(REGIONS):
        for fn in sorted(os.listdir(REGIONS)):
            if not fn.endswith(".json"):
                continue
            key = fn[:-5]
            try:
                items = json.load(io.open(os.path.join(REGIONS, fn),
                                          encoding="utf-8"))
            except Exception:
                continue
            # file names may contain spaces: "newtaipei__bbq 1.json"
            parts = [p.strip() for p in key.split("__")]
            if len(parts) < 2:
                continue
            rk = parts[0]
            cat = parts[1].split(" ")[0]
            if cat not in by_cat:
                continue
            rname = names.get(rk, rk)
            for it in items:
                if not it.get("name"):
                    continue
                rec = {
                    "n": it["name"],
                    "r": it.get("rating") or 0,
                    "c": it.get("reviews"),
                    "lat": it.get("lat"),
                    "lng": it.get("lng"),
                    "pid": it.get("pid") or "",
                    "hex": it.get("hex") or "",
                    "addr": it.get("addr") or "",
                    "cats": it.get("cats") or [],
                    "region": rname,
                    "cat": cat,
                }
                by_cat[cat].append(rec)
                by_region.setdefault(rname, {}).setdefault(cat, []).append(rec)

    # merge legacy hand-curated taipei sets if present.
    # The scraped data is authoritative (it has lat/lng, place_id, exact
    # review counts); the curated set only contributes editorial notes
    # (特色 / 亮點 / 價位).  We therefore use the scraped record as the base
    # and graft the curated notes on top when the name matches.
    for key, _, _ in CATS:
        legacy = os.path.join(DATA, key + ".json")
        if not os.path.exists(legacy):
            continue
        try:
            items = json.load(io.open(legacy, encoding="utf-8"))
        except Exception:
            continue
        for x in items:
            nm = x.get("n", "")
            if not nm:
                continue
            base = None
            for cand in by_cat.get(key, []):
                if cand["n"] == nm or cand["n"].replace(" ", "") == nm.replace(" ", ""):
                    base = cand
                    break
            if base is not None:
                base["spec"] = x.get("s", "")
                base["note"] = x.get("h", "")
                base["price"] = x.get("p", "")
                base["k"] = x.get("k", "")
                continue
            rec = {
                "n": nm,
                "r": x.get("r", 0),
                "c": x.get("c"),
                "lat": x.get("lat"),
                "lng": x.get("lng"),
                "pid": x.get("pid") or "",
                "addr": x.get("a", ""),
                "cats": [x.get("k", "")] if x.get("k") else [],
                "region": "台北市",
                "cat": key,
                "spec": x.get("s", ""),
                "note": x.get("h", ""),
                "price": x.get("p", ""),
            }
            by_cat[key].append(rec)
            by_region.setdefault("台北市", {}).setdefault(key, []).append(rec)

    # dedupe by (name, region) keeping the higher review count
    for cat in by_cat:
        best = {}
        for r in by_cat[cat]:
            k = (r["n"], r["region"])
            if k not in best or (r.get("c") or 0) > (best[k].get("c") or 0):
                best[k] = r
        by_cat[cat] = list(best.values())

    # sort: rating desc, then reviews desc
    for cat in by_cat:
        by_cat[cat].sort(key=lambda z: (-(z.get("r") or 0),
                                        -(z.get("c") or 0)))
    for rname, cats in by_region.items():
        for cat, lst in cats.items():
            best = {}
            for r in lst:
                k = (r["n"], r["region"])
                if k not in best or (r.get("c") or 0) > (best[k].get("c") or 0):
                    best[k] = r
            cats[cat] = list(best.values())
            cats[cat].sort(key=lambda z: (-(z.get("r") or 0),
                                         -(z.get("c") or 0)))
    return by_cat, by_region, names, order


def maps_search(rec):
    """Google Maps search link -- prefer place_id, fall back to name."""
    name = rec["n"]
    if rec.get("pid"):
        return ("https://www.google.com/maps/search/?api=1&query="
                + urllib.parse.quote(name)
                + "&query_place_id=" + rec["pid"])
    q = name
    if rec.get("region"):
        q = name + " " + rec["region"]
    return "https://www.google.com/maps/search/?api=1&query=" + urllib.parse.quote(q)


def maps_dir(rec):
    """Google Maps directions link.  With coordinates we point straight at the
    lat/lng; without them we fall back to a name+region directions URL
    (Google resolves it to the same place)."""
    if rec.get("lat") is not None and rec.get("lng") is not None:
        return ("https://www.google.com/maps/dir/?api=1&destination=%s,%s"
                % (rec["lat"], rec["lng"]))
    dest = rec["n"]
    if rec.get("region"):
        dest = dest + " " + rec["region"]
    return ("https://www.google.com/maps/dir/?api=1&destination="
            + urllib.parse.quote(dest))


def card_html(rec):
    rev = ("%s 則評論" % format(rec["c"], ",")) if rec.get("c") else "評論數未知"
    tags = rec.get("cats") or []
    if rec.get("k"):
        tags = [rec["k"]] + tags
    tag_html = "".join('<span class="tag">%s</span>' % html.escape(t)
                        for t in tags[:3] if t)
    addr = rec.get("addr") or ""
    # strip the noisy "407台灣..." prefix google prepends
    if addr.startswith("407"):
        addr = addr[3:]
    meta = html.escape("%s ｜ %s" % (rec.get("region", ""), addr.strip()))
    spec = rec.get("spec") or ""
    note = rec.get("note") or ""
    price = rec.get("price") or ""
    extra = html.escape(" ｜ ".join([z for z in (spec, note, price) if z]))
    search_txt = " ".join([rec["n"], rec.get("region", ""), addr] + tags)
    lat = rec.get("lat")
    lng = rec.get("lng")
    latlng = ' data-lat="%s" data-lng="%s"' % (lat, lng) if (lat is not None and lng is not None) else ''
    return (
        '<article class="card" data-cat="%s" data-r="%.1f" data-region="%s" '
        'data-t="%s"%s>'
        '<div class="rwrap">'
        '<a class="rtitle" href="%s" target="_blank" rel="noopener">%s</a>'
        '<span class="stars">%.1f</span>'
        '<span class="rcount">%s</span>'
        '</div>'
        '<div class="meta">%s</div>'
        '<div class="tags">%s</div>'
        '%s'
        '<div class="acts">'
        '<a class="btn nav" href="%s" target="_blank" rel="noopener">🧭 導航</a>'
        '<a class="btn rev" href="%s" target="_blank" rel="noopener">⭐ 看評價</a>'
        '</div>'
        '</article>'
    ) % (rec["cat"], rec["r"], html.escape(rec.get("region", "")),
         html.escape(search_txt), latlng,
         html.escape(maps_search(rec)), html.escape(rec["n"]), rec["r"],
         rev, meta, tag_html,
         ('<div class="desc">%s</div>' % extra) if extra else "",
         html.escape(maps_dir(rec)), html.escape(maps_search(rec)))


def main():
    by_cat, by_region, names, order = load_all()
    total = sum(len(v) for v in by_cat.values())

    # ---------- header stats ----------
    stat_regions = len(by_region)

    # ---------- region jump grid ----------
    nav = []
    for rname in sorted(by_region.keys(),
                         key=lambda x: (order.index(
                             next((k for k, v in names.items() if v == x), x))
                             if x in names.values() else 99)):
        cnt = sum(len(v) for v in by_region[rname].values())
        nav.append('<a class="jump" href="#reg-%s">'
                   '<span class="je">📍</span><span class="jt">%s</span>'
                   '<span class="jc">%d 家</span></a>'
                   % (urllib.parse.quote(rname), html.escape(rname), cnt))

    # ---------- category tabs ----------
    tab_btns = ['<button class="tab on" data-cat="all">全部 <b>%d</b></button>'
                % total]
    for key, emoji, label in CATS:
        tab_btns.append('<button class="tab" data-cat="%s">%s %s <b>%d</b></button>'
                        % (key, emoji, label, len(by_cat[key])))

    # ---------- region filter chips ----------
    reg_btns = []
    for rname in sorted(by_region.keys()):
        cnt = sum(len(v) for v in by_region[rname].values())
        reg_btns.append('<button class="rtab" data-region="%s">%s <b>%d</b></button>'
                        % (html.escape(rname), html.escape(rname), cnt))

    # ---------- sections: per region, per category ----------
    sections = []
    for rname in sorted(by_region.keys()):
        cats = by_region[rname]
        rtot = sum(len(v) for v in cats.values())
        blocks = []
        for key, emoji, label in CATS:
            lst = cats.get(key) or []
            if not lst:
                continue
            blocks.append(
                '<div class="sec sub" id="cat-%s-%s"><h3>%s %s</h3>'
                '<span class="cnt">%d 家</span></div><div class="grid">%s</div>'
                % (key, urllib.parse.quote(rname), emoji, label, len(lst),
                   "".join(card_html(r) for r in lst)))
        sections.append(
            '<div class="sec" id="reg-%s"><h2>📍 %s</h2>'
            '<span class="cnt">%d 家店家</span></div>%s'
            % (urllib.parse.quote(rname), html.escape(rname), rtot,
               "".join(blocks)))

    HTML = HTML_TMPL
    out = HTML
    out = out.replace("{{TOTAL}}", str(total))
    out = out.replace("{{NCATS}}", str(len(CATS)))
    out = out.replace("{{NREG}}", str(stat_regions))
    out = out.replace("{{TABS}}", "".join(tab_btns))
    out = out.replace("{{REGTABS}}", "".join(reg_btns))
    out = out.replace("{{NAV}}", "".join(nav))
    out = out.replace("{{SECTIONS}}", "".join(sections))
    out = out.replace("{{DATE}}", "2026-12-26")
    with io.open(OUT, "w", encoding="utf-8") as f:
        f.write(out)
    print("BUILD OK ->", OUT)
    print("total: %d places | %d regions | %d categories"
          % (total, stat_regions, len(CATS)))
    for key, emoji, label in CATS:
        print("  %-9s %-10s %4d" % (key, label, len(by_cat[key])))


HTML_TMPL = """<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>全台灣 Google 高評分商家導航</title>
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Ctext y='.9em' font-size='90'%3E%F0%9F%8D%B1%EF%B8%8F%3C/text%3E%3C/svg%3E">
<meta name="theme-color" content="#0d1117">
<meta name="description" content="全台灣 22 縣市 Google 高評分店家導航，涵蓋外島（金門、澎湖、連江），7 大類別，含 Google Maps 導航連結，手機 friendly。">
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
.rtabs{display:flex;gap:7px;overflow-x:auto;padding:6px 0 2px;scrollbar-width:thin}
.rtab{white-space:nowrap;padding:6px 11px;border-radius:8px;border:1px solid #243244;background:#111823;color:#8fa3b8;cursor:pointer;font-size:12.5px;font-family:inherit}
.rtab b{color:var(--acc2);font-weight:700}
.rtab.on{background:#1f6feb;border-color:#1f6feb;color:#fff}
.rtab.on b{color:#ffe08a}
.jumpgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:10px;margin:22px 0 30px}
.jump{display:flex;align-items:center;gap:10px;background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:12px 14px;text-decoration:none;color:var(--tx);transition:.15s}
.jump:hover{border-color:var(--acc);transform:translateY(-2px);background:var(--panel2)}
.je{font-size:22px}
.jt{font-weight:700;font-size:14.5px;display:block}
.jc{color:var(--tx2);font-size:12px}
.sec{margin:38px 0 14px;display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.sec h2{font-size:22px}
.sec h3{font-size:16.5px;color:#cdd9e5;font-weight:600}
.sec.sub{margin:26px 0 10px;padding-left:12px;border-left:3px solid var(--acc)}
.sec .cnt{color:var(--tx2);font-size:13px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:13px}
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
.acts{display:flex;gap:8px;margin-top:auto;padding-top:4px}
.btn{text-decoration:none;font-size:13px;padding:8px 13px;border-radius:9px;font-weight:600;font-family:inherit}
.btn.nav{background:var(--acc);color:#1a1208}
.btn.nav:hover{background:#ff9d5c}
.btn.rev{background:var(--panel2);color:var(--tx);border:1px solid var(--line)}
.btn.rev:hover{border-color:var(--acc);color:var(--acc)}
.hidden{display:none!important}
.distBadge{font-size:11px;color:var(--acc2);font-weight:700;margin-left:6px}
.empty{text-align:center;color:var(--tx2);padding:50px 0;font-size:15px}
footer{color:var(--tx2);font-size:12.5px;border-top:1px solid var(--line);margin-top:40px;padding-top:20px}
@media(max-width:600px){h1{font-size:21px}.grid{grid-template-columns:1fr}.jumpgrid{grid-template-columns:repeat(auto-fill,minmax(130px,1fr))}}
</style>
</head>
<body>
<header><div class="wrap">
<h1>🍽 全台灣 <span>Google 高評分商家導航</span></h1>
<div class="sub">依 Google 商家評分與評論數整理 · 22 縣市含外島 · 分類瀏覽 · 點「🧭 導航」直接開 Google 地圖導航路徑</div>
<div class="stats">
  <div class="stat"><b>{{TOTAL}}</b>家店家</div>
  <div class="stat"><b>{{NREG}}</b>個縣市</div>
  <div class="stat"><b>{{NCATS}}</b>大分類</div>
  <div class="stat">📅 資料更新 {{DATE}}</div>
</div>
</div></header>

<div class="searchbox"><div class="wrap">
<div style="display:flex;gap:8px;align-items:center">
<input id="q" type="search" placeholder="🔍 搜尋店名、縣市、菜色（如：雞白湯、澎湖、伴手禮）…" style="flex:1">
<button id="geoBtn" class="tab" style="white-space:nowrap">📍 Nearby Food</button>
<span id="geoStatus" style="font-size:12px;color:var(--tx2)"></span>
</div>
<div class="tabs">
{{TABS}}
</div>
<div class="rtabs">
<button class="rtab on" data-region="all">全台灣</button>
{{REGTABS}}
</div>
</div></div>

<div class="wrap">
<div class="jumpgrid">{{NAV}}</div>

{{SECTIONS}}

<div class="empty hidden" id="no">找不到符合的店家，換個關鍵字或地區試試～</div>

<footer>
<b>涵蓋範圍</b>：台灣 22 縣市，含外島（金門縣、連江縣、澎湖縣）。<br>
<b>資料來源</b>：各店家 Google 商家資訊（評分、評論數、地址、座標）。<br>
<b>說明</b>：評分與評論數會隨時間變動；部分店家未取得完整地址，請點導航連結在 Google 地圖確認。<b>出發前務必看店家粉專的營業時間與公休</b>。<br>
<b>導航</b>：點「🧭 導航」開啟 Google 地圖路線規劃；點「⭐ 看評價」直接跳該店 Google 商家頁。
</footer>
</div>

<script>
const Q=document.getElementById('q');
const tabs=[...document.querySelectorAll('.tab')];
const rtabs=[...document.querySelectorAll('.rtab')];
const cards=[...document.querySelectorAll('.card')];
const secs=[...document.querySelectorAll('.sec')];
const NO=document.getElementById('no');
let cat='all', reg='all';
function apply(){
  const kw=Q.value.trim().toLowerCase();
  let hit=0;
  cards.forEach(c=>{
    const okCat = cat==='all' || c.dataset.cat===cat;
    const okReg = reg==='all' || c.dataset.region===reg;
    const okKw  = !kw || c.dataset.t.toLowerCase().includes(kw);
    const show  = okCat && okReg && okKw;
    c.classList.toggle('hidden',!show);
    if(show)hit++;
  });
  secs.forEach(s=>{ s.classList.toggle('hidden', hit===0); });
  NO.classList.toggle('hidden', hit>0);
}
tabs.forEach(b=>b.addEventListener('click',()=>{
  tabs.forEach(x=>x.classList.remove('on')); b.classList.add('on');
  cat=b.dataset.cat; apply();
  window.scrollTo({top:document.querySelector('.jumpgrid').offsetTop-140,behavior:'smooth'});
}));
rtabs.forEach(b=>b.addEventListener('click',()=>{
  rtabs.forEach(x=>x.classList.remove('on')); b.classList.add('on');
  reg=b.dataset.region; apply();
  window.scrollTo({top:document.querySelector('.jumpgrid').offsetTop-140,behavior:'smooth'});
}));
Q.addEventListener('input',apply);

// ---- Geolocation: sort by distance ----
let userLat=null, userLng=null, geoOn=false;
const geoBtn=document.getElementById('geoBtn');
const geoStatus=document.getElementById('geoStatus');
function haversine(lat1,lon1,lat2,lon2){
  const R=6371,d2r=Math.PI/180;
  const dLat=(lat2-lat1)*d2r,dLon=(lon2-lon1)*d2r;
  const a=Math.sin(dLat/2)**2+Math.cos(lat1*d2r)*Math.cos(lat2*d2r)*Math.sin(dLon/2)**2;
  return R*2*Math.atan2(Math.sqrt(a),Math.sqrt(1-a));
}
function applyGeo(){
  if(!geoOn||userLat===null)return;
  cards.forEach(c=>{
    const clat=parseFloat(c.dataset.lat), clng=parseFloat(c.dataset.lng);
    if(!isNaN(clat)&&!isNaN(clng)){
      c.dataset.dist=haversine(userLat,userLng,clat,clng).toFixed(1);
    } else { c.dataset.dist='9999'; }
  });
  secs.forEach(s=>{
    const grid=s.querySelector('.grid');
    if(!grid)return;
    const cs=[...grid.querySelectorAll('.card')];
    cs.sort((a,b)=>parseFloat(a.dataset.dist||9999)-parseFloat(b.dataset.dist||9999));
    cs.forEach(c=>grid.appendChild(c));
  });
  cards.forEach(c=>{
    const d=c.dataset.dist;
    let badge=c.querySelector('.distBadge');
    if(d&&d!=='9999'){
      if(!badge){badge=document.createElement('span');badge.className='distBadge';c.querySelector('.rwrap').appendChild(badge);}
      badge.textContent=d+' km';
    } else if(badge){badge.remove();}
  });
  apply();
}
if(geoBtn){
  geoBtn.addEventListener('click',()=>{
    if(!navigator.geolocation){geoStatus.textContent='Browser not supported';return;}
    geoStatus.textContent='Locating...';
    navigator.geolocation.getCurrentPosition(pos=>{
      userLat=pos.coords.latitude;userLng=pos.coords.longitude;geoOn=true;
      geoStatus.textContent='📍 '+userLat.toFixed(4)+', '+userLng.toFixed(4);
      geoBtn.textContent='🔄 Re-locate';
      applyGeo();
    },err=>{
      geoStatus.textContent='Locate failed: '+err.message;
    },{enableHighAccuracy:true,timeout:10000});
  });
}
</script>
</body>
</html>
"""


if __name__ == "__main__":
    main()
