"""Quality check on scraped region data."""
import io
import json
import os
from collections import Counter

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REGIONS = os.path.join(BASE, "data", "regions")

meta = {m["key"]: m["name"] for m in json.load(
    io.open(os.path.join(BASE, "scraper", "regions_meta.json"), encoding="utf-8"))}

rows = []
for fn in sorted(os.listdir(REGIONS)):
    if not fn.endswith(".json"):
        continue
    key = fn[:-5]
    parts = [p.strip() for p in key.split("__")]
    rk = parts[0]
    cat = parts[1].split(" ")[0] if len(parts) > 1 else "?"
    items = json.load(io.open(os.path.join(REGIONS, fn), encoding="utf-8"))
    rows.append((rk, cat, len(items)))

by_region = Counter()
by_cat = Counter()
seen = set()
for rk, cat, n in rows:
    by_region[meta.get(rk, rk)] += n
    by_cat[cat] += n

print("=== per region ===")
for r, n in by_region.most_common():
    print("  %-8s %5d" % (r, n))
print("\n=== per category ===")
for c, n in by_cat.most_common():
    print("  %-10s %5d" % (c, n))
print("\nfiles:", len(rows), "total raw:", sum(n for _, _, n in rows))

# global dedupe by place id
allids = set()
total = 0
for fn in os.listdir(REGIONS):
    if not fn.endswith(".json"):
        continue
    for it in json.load(io.open(os.path.join(REGIONS, fn), encoding="utf-8")):
        total += 1
        key = it.get("pid") or it.get("hex") or it.get("name")
        seen.add(key)
print("raw records:", total, "| unique places:", len(seen))
