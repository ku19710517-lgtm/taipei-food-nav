"""Google Maps bulk scraper -- Taiwan-wide food & drink categories.

Endpoint (the one Google Maps itself calls):
    GET https://www.google.com/search?tbm=map&authuser=0&hl=zh-TW&gl=tw
        &q=<query>&pb=<payload>

The `pb` payload carries the map centre + zoom.  We capture one reference
payload from a real browser session, then rewrite its centre coordinates for
each target region.  Response place records live at payload[64][i][1].

Record fields:
    rec[4][7]   rating (float)
    rec[9][2:4] lat, lng
    rec[10]     hex place id  "0x...:0x..."
    rec[11]     name
    rec[13]     category list
    rec[18]     address
    rec[37][1]  review count
    rec[78]     place_id (ChIJ...)

Usage:
    python scrape.py                 # run whole plan
    python scrape.py ramen           # only keys starting with "ramen"
"""
import io
import json
import math
import os
import re
import sys
import time
import urllib.parse

import requests

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTDIR = os.path.join(BASE, "data", "regions")
os.makedirs(OUTDIR, exist_ok=True)

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
H = {
    "User-Agent": UA,
    "Accept-Language": "zh-TW,zh;q=0.9,en;q=0.8",
    "Referer": "https://www.google.com/maps/",
    "Accept": "*/*",
    "Accept-Encoding": "gzip, deflate",
    "Connection": "keep-alive",
}

# The !1z token is a per-request nonce; we keep the captured one and only
# rewrite the geographic part of the payload.
REF_PB_FILE = os.path.join(BASE, "scraper", "ref_pb.txt")

# scale factor between Google Maps' internal !1d value and metres/pixel.
SCALE_K = 3340.6371


def scale_for(lat, zoom=13):
    mpp = 156543.03392804097 * math.cos(math.radians(lat)) / (2 ** zoom)
    return mpp * SCALE_K


def load_ref_pb():
    if os.path.exists(REF_PB_FILE):
        return io.open(REF_PB_FILE, encoding="utf-8").read().strip()
    raise SystemExit("ref_pb.txt missing -- run capture_ref.py first")


def patch_pb(pb_raw, lat, lng, zoom=13):
    """Rewrite the map centre inside the pb payload."""
    sc = scale_for(lat, zoom)
    out = re.sub(r"!1d[\d.]+!2d-?[\d.]+!3d-?[\d.]+",
                 "!1d%.9f!2d%.7f!3d%.7f" % (sc, lng, lat), pb_raw)
    # !4f<zoom>.<zoom?>  -> keep zoom consistent
    out = re.sub(r"!4f[\d.]+", "!4f%d.1" % zoom, out)
    return out


def fetch(query, pb_raw, retries=3):
    url = ("https://www.google.com/search?tbm=map&authuser=0&hl=zh-TW&gl=tw&q="
           + urllib.parse.quote(query) + "&pb=" + pb_raw)
    for a in range(retries):
        try:
            r = requests.get(url, headers=H, timeout=30)
            if r.status_code == 200 and len(r.text) > 20000:
                return r.text
            last = "HTTP %s len %s" % (r.status_code, len(r.text))
        except Exception as e:
            last = str(e)
        time.sleep(1.2 * (a + 1))
    print("      ! fetch failed:", last)
    return None


def extract(text):
    i = text.find("[")
    if i < 0:
        return []
    try:
        payload = json.loads(text[i:])
    except Exception:
        return []
    try:
        container = payload[64]
    except Exception:
        return []
    out = []
    for item in container:
        if not isinstance(item, list) or len(item) < 2:
            continue
        rec = item[1]
        if not isinstance(rec, list) or len(rec) < 40:
            continue
        r4 = rec[4]
        if not isinstance(r4, list) or len(r4) < 8 or not isinstance(r4[7], float):
            continue
        name = rec[11]
        if not isinstance(name, str) or not name.strip():
            continue
        rev = None
        if isinstance(rec[37], list) and len(rec[37]) > 1 and \
           isinstance(rec[37][1], int):
            rev = rec[37][1]
        lat = lng = None
        if isinstance(rec[9], list) and len(rec[9]) > 3:
            lat, lng = rec[9][2], rec[9][3]
        cats = []
        if isinstance(rec[13], list):
            cats = [c for c in rec[13] if isinstance(c, str) and c]
        out.append({
            "name": name,
            "rating": r4[7],
            "reviews": rev,
            "lat": lat,
            "lng": lng,
            "hex": rec[10] if len(rec) > 10 and isinstance(rec[10], str) else "",
            "pid": rec[78] if len(rec) > 78 and isinstance(rec[78], str) else "",
            "cats": cats,
            "addr": rec[18] if len(rec) > 18 and isinstance(rec[18], str) else "",
        })
    return out


def main():
    plan = json.load(io.open(os.path.join(BASE, "scraper", "plan.json"),
                             encoding="utf-8"))
    only = sys.argv[1] if len(sys.argv) > 1 else None
    pb_ref = load_ref_pb()
    total_new = 0
    for job in plan:
        key = job["key"]
        if only and not key.startswith(only):
            continue
        outfile = os.path.join(OUTDIR, key + ".json")
        want = job.get("want", 15)
        if os.path.exists(outfile):
            try:
                prev = json.load(io.open(outfile, encoding="utf-8"))
                if len(prev) >= want:
                    print("[skip] %-28s %d" % (key, len(prev)))
                    continue
            except Exception:
                pass
        pb = patch_pb(pb_ref, job["lat"], job["lng"], job.get("zoom", 13))
        text = fetch(job["query"], pb)
        places = extract(text or "")
        print("[ok]   %-28s %2d places  (query=%s)" % (key, len(places),
                                                       job["query"]))
        if not places:
            continue
        json.dump(places, io.open(outfile, "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
        total_new += len(places)
        time.sleep(0.7)
    print("\nnew records written:", total_new)


if __name__ == "__main__":
    main()
