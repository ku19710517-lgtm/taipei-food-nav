"""Generate scraper/plan.json: every Taiwan county/city x every category.

Large municipalities get several search centres so the whole area is covered
instead of just downtown.
"""
import io
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# key, display name, [(lat, lng, zoom), ...]
REGIONS = [
    ("taipei",   "台北市", [(25.0330, 121.5654, 14), (25.0700, 121.5900, 14),
                           (25.1400, 121.5250, 13), (25.0300, 121.5000, 14)]),
    ("newtaipei", "新北市", [(25.0130, 121.4650, 13), (25.0330, 121.4150, 13),
                             (25.1650, 121.4050, 13), (25.0700, 121.6550, 13),
                             (25.0900, 121.3500, 13)]),
    ("taoyuan",  "桃園市", [(24.9930, 121.3000, 13), (24.9550, 121.2700, 13),
                            (24.8650, 121.2900, 13), (24.9950, 121.3450, 13)]),
    ("taichung", "台中市", [(24.1450, 120.6750, 14), (24.1350, 120.6500, 13),
                            (24.1750, 120.6850, 13), (24.1550, 120.7500, 13)]),
    ("tainan",   "台南市", [(23.0000, 120.2050, 14), (22.9950, 120.1650, 13),
                            (23.0350, 120.2750, 13)]),
    ("kaohsiung", "高雄市", [(22.6200, 120.2850, 14), (22.6100, 120.3150, 13),
                             (22.5850, 120.2850, 13), (22.6350, 120.3600, 13)]),
    ("keelung",  "基隆市", [(25.1315, 121.7419, 14)]),
    ("hsinchu_c", "新竹市", [(24.8138, 120.9675, 14)]),
    ("hsinchu_co", "新竹縣", [(24.8387, 121.0177, 13)]),
    ("miaoli",   "苗栗縣", [(24.5602, 120.8214, 13)]),
    ("changhua", "彰化縣", [(24.0518, 120.5161, 13), (24.0700, 120.4300, 13)]),
    ("nantou",   "南投縣", [(23.9609, 120.9719, 12), (23.9150, 120.6870, 13)]),
    ("yunlin",   "雲林縣", [(23.7092, 120.4313, 12), (23.8000, 120.2000, 13)]),
    ("chiayi_c", "嘉義市", [(23.4801, 120.4491, 14)]),
    ("chiayi_co", "嘉義縣", [(23.4518, 120.2555, 12), (23.5000, 120.3000, 13)]),
    ("pingtung", "屏東縣", [(22.6828, 120.4879, 12), (22.9000, 120.4900, 13),
                            (22.5700, 120.4800, 13)]),
    ("yilan",    "宜蘭縣", [(24.7021, 121.7378, 12), (24.7600, 121.7200, 13)]),
    ("hualien",  "花蓮縣", [(23.9769, 121.6044, 12)]),
    ("taitung",  "台東縣", [(22.7583, 121.1444, 12)]),
    ("penghu",   "澎湖縣", [(23.5711, 119.5793, 12), (23.7000, 119.4500, 13)]),
    ("kinmen",   "金門縣", [(24.4321, 118.3186, 13), (24.4800, 118.4000, 13)]),
    ("lienchiang", "連江縣", [(26.1608, 119.9497, 13)]),
]

# key, display, google query suffix
CATS = [
    ("cafe",     "咖啡廳",     "咖啡"),
    ("ramen",    "拉麵",       "拉麵"),
    ("bbq",      "燒肉牛排",   "燒肉"),
    ("hotpot",   "火鍋",       "火鍋"),
    ("snack",    "小吃必比登", "小吃"),
    ("dessert",  "甜點",       "甜點"),
    ("souvenir", "伴手禮",     "伴手禮"),
]


def main():
    plan = []
    for rk, rname, centres in REGIONS:
        for ck, cname, qword in CATS:
            for idx, (lat, lng, zoom) in enumerate(centres):
                suffix = "" if len(centres) == 1 else " %s" % (idx + 1)
                plan.append({
                    "key": "%s__%s%s" % (rk, ck, suffix),
                    "query": "%s %s" % (qword, rname),
                    "lat": lat,
                    "lng": lng,
                    "zoom": zoom,
                    "want": 20,
                    "region": rname,
                    "region_key": rk,
                    "cat": ck,
                })
    out = os.path.join(BASE, "scraper", "plan.json")
    json.dump(plan, io.open(out, "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("plan.json written: %d jobs (%d regions x %d cats)"
          % (len(plan), len(REGIONS), len(CATS)))
    meta = [{"key": rk, "name": rname} for rk, rname, _ in REGIONS]
    json.dump(meta, io.open(os.path.join(BASE, "scraper", "regions_meta.json"),
                            "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
