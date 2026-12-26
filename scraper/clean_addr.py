"""Clean scraped addresses.

Google returns addresses like:
    "893金門縣金城鎮南門里民權路88號CAFE!N 硬咖啡 金門金城門市"

We want the human-readable street part, without the postal prefix and
without the trailing store name that Google appends.
"""
import io
import json
import os
import re

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REGIONS = os.path.join(BASE, "data", "regions")

# county/city names as they appear inside the address string
ADMIN = [
    "金門縣", "連江縣", "澎湖縣", "臺北市", "台北市", "新北市", "桃園市",
    "台中市", "臺中市", "臺南市", "台南市", "高雄市", "基隆市", "新竹市",
    "新竹縣", "苗栗縣", "彰化縣", "南投縣", "雲林縣", "嘉義市", "嘉義縣",
    "屏東縣", "宜蘭縣", "花蓮縣", "台東縣", "臺東縣",
]

DIST = [
    "中正區", "中山區", "大同區", "松山區", "大安區", "萬華區", "信義區",
    "文山區", "內湖區", "南港區", "北投區", "士林區", "北投區",
    "板橋區", "三重區", "中和區", "永和區", "新莊區", "新店區", "樹林區",
    "鶯歌區", "三峽區", "淡水區", "汐止區", "瑞芳區", "土城區", "蘆洲區",
    "五股區", "泰山區", "林口區", "深坑區", "石碇區", "坪林區", "平溪區",
    "雙溪區", "烏來區", "龜山區", "大園區", "蘆竹區", "中壢區", "平鎮區",
    "龍潭區", "楊梅區", "新屋區", "觀音區", "大里區", "太平區", "霧峰區",
    "烏日區", "豐原區", "石岡區", "后里區", "東勢區", "沙鹿區", "梧棲區",
    "清水區", "大甲區", "外埔區", "大安區",
    "中西區", "東區", "南區", "北區", "安平區", "安南區", "永康區",
    "歸仁區", "新化區", "左鎮區", "玉井區", "楠西區", "南化區", "仁德區",
    "關廟區", "龍崎區", "官田區", "麻豆區", "佳里區", "西港區", "七股區",
    "將軍區", "學甲區", "新營區", "後壁區", "白河區", "東山區", "六甲區",
    "下營區", "柳營區", "鹽水區", "善化區", "大內區", "山上有仁",
    "苓雅區", "鼓山區", "三民區", "鹽埕區", "前金區", "新興區",
    "前鎮區", "小港區", "楠梓區", "左營區", "右昌區", "燕巢區", "田寮區",
    "阿蓮區", "路竹區", "岡山區", "橋頭區", "梓官區", "彌陀區", "永安區",
    "燕巢區", "大樹區", "田寮區", "內門區", "杉林區", "甲仙區",
    "桃源區", "那瑪夏區", "大安區", "中寮區",
    "潮州鎮", "東港鎮", "恆春鎮", "枋寮鄉", "枋山鄉", "三地門鄉",
    "霧台鄉", "瑪家鄉", "琉球鄉", "車城鄉", "滿州鄉", "墾丁",
    "東勢鄉", "和平區", "新社區", "石岡區", "外埔區",
    "竹南鎮", "頭份市", "竹東鎮", "新埔鎮", "關西鎮", "湖口鄉", "新豐鄉",
    "峨眉鄉", "寶山鄉", "芎林鄉",
    "苗栗市", "頭份市", "竹南鎮", "後龍鎮", "通霄鎮", "苑裡鎮",
    "卓蘭鎮", "造橋鄉", "西湖鄉", "頭屋鄉", "公館鄉", "銅鑼鄉",
    "三義鄉", "大湖鄉", "獅潭鄉", "泰安鄉",
    "彰化市", "員林鎮", "和美鎮", "鹿港鎮", "二林鎮", "田中鎮",
    "北斗鎮", "花壇鄉", "芬園鄉", "大村鄉", "永靖鄉", "溪湖鄉",
    "田尾鄉", "埤頭鄉", "溪州鄉", "竹塘鄉", "社頭鄉", "二水鄉",
    "田尾鄉", "社頭鄉",
    "南投市", "埔里鎮", "草屯鎮", "竹山鎮", "集集鎮", "名間鄉",
    "鹿谷鄉", "中寮鄉", "魚池鄉", "國姓鄉", "水里鄉",
    "斗六市", "斗南鎮", "虎尾鎮", "西螺鎮", "土庫鎮", "北港鎮",
    "莿桐鄉", "林內鄉", "古坑鄉", "大埤鄉", "崙背鄉", "二崙鄉",
    "麥寮鄉", "台西鄉", "東勢鄉", "褒忠鄉", "四湖鄉", "口湖鄉",
    "水林鄉", "元長鄉",
    "東石鄉", "布袋鎮", "大林鎮", "民雄鄉", "溪口鄉", "新港鄉",
    "六腳鄉", "東山鄉", "義竹鄉", "鹿草鄉", "水上鄉", "中埔鄉",
    "竹崎鄉", "梅山鄉", "番路鄉", "阿里山鄉", "中埔鄉",
    "屏東市", "潮州鎮", "東港鎮", "恆春鎮",
    "宜蘭市", "羅東鎮", "蘇澳鎮", "頭城鎮", "礁溪鄉", "壯圍鄉",
    "員山鄉", "冬山鄉", "五結鄉", "三星鄉", "大同鄉", "南澳鄉",
    "花蓮市", "鳳林鎮", "玉里鎮", "新城鄉", "吉安鄉", "壽豐鄉",
    "光復鄉", "豐濱鄉", "瑞穗鄉", "富里鄉", "秀林鄉", "萬榮鄉",
    "卓溪鄉", "長濱鄉",
    "台東市", "成功鎮", "關山鎮", "卑南鄉", "鹿野鄉", "池上鄉",
    "東河鄉", "長濱鄉", "太麻里鄉", "大武鄉", "綠島鄉", "蘭嶼鄉",
    "海端鄉", "達仁鄉", "金峰鄉",
]

POSTAL = re.compile(r"^\s*\d{3,6}\s*")
# street address core: starts with a road/street keyword
STREET = re.compile(
    r"^([0-9A-Za-z\-之巷弄號樓\-\s]*?"
    r"(?:路|街|大道|道|巷|弄|市場|廣場|碼頭|車站|機場|老街|夜市|溫泉|"
    r"步道|公園|山莊|碼頭|漁港|港邊|廟|宮|寺|館|園|場|區|號地|段))"
)


def clean_addr(addr, name=""):
    if not addr:
        return ""
    s = POSTAL.sub("", addr).strip()
    # strip the trailing repetition of the store name
    if name:
        s = s.replace(name, "")
    # drop trailing separators / junk
    s = re.sub(r"[\s,，、·\-–—|]+$", "", s)
    s = s.strip()
    if not s:
        return ""
    # prefer the part starting from the street-ish token
    m = STREET.match(s)
    if m and m.start() > 0:
        tail = s[m.start():]
        # keep it if it looks like an address (has a number)
        if re.search(r"\d", tail):
            s = tail
    return s.strip()


def main():
    changed = 0
    total = 0
    for fn in sorted(os.listdir(REGIONS)):
        if not fn.endswith(".json"):
            continue
        p = os.path.join(REGIONS, fn)
        items = json.load(io.open(p, encoding="utf-8"))
        dirty = False
        for it in items:
            total += 1
            new = clean_addr(it.get("addr", ""), it.get("name", ""))
            if new != it.get("addr"):
                it["addr"] = new
                changed += 1
                dirty = True
        if dirty:
            json.dump(items, io.open(p, "w", encoding="utf-8"),
                      ensure_ascii=False, indent=1)
    print("cleaned %d / %d addresses" % (changed, total))

    # show samples
    print("\nsamples:")
    for fn in sorted(os.listdir(REGIONS))[:400]:
        if not fn.endswith(".json"):
            continue
        items = json.load(io.open(os.path.join(REGIONS, fn), encoding="utf-8"))
        for it in items[:1]:
            print("  %-26s | %s" % (it["name"][:26], it.get("addr", "")[:60]))


if __name__ == "__main__":
    main()
