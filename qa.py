"""QA for the Taiwan-wide nav: verify every region has data, every card has
valid links, and check the HTML for template leftovers."""
import io
import json
import os
import re

BASE = os.path.dirname(os.path.abspath(__file__))
HTML = io.open(os.path.join(BASE, "index.html"), encoding="utf-8").read()

ok = True


def check(label, cond, extra=""):
    global ok
    print(("  PASS  " if cond else "  FAIL  ") + label + ("  " + extra if extra else ""))
    if not cond:
        ok = False


print("=== template / encoding ===")
check("no {{placeholders}}", "{{" not in HTML)
check("has charset utf-8", 'charset="utf-8"' in HTML)
check("no \\uXXXX escapes", not re.search(r"\\u[0-9a-fA-F]{4}", HTML))
check("has favicon", 'rel="icon"' in HTML)
check("no replacement char", "\ufffd" not in HTML)

print("\n=== links ===")
n_dir = HTML.count("/maps/dir/")
n_search = HTML.count("/maps/search/")
n_cards = HTML.count('class="card"')
check("cards > 3000", n_cards > 3000, "(%d)" % n_cards)
cards = re.findall(r'<article class="card".*?</article>', HTML, re.S)
no_dir = sum(1 for c in cards if "/maps/dir/" not in c)
no_rev = sum(1 for c in cards if "maps/search/" not in c)
check("every card has nav link", no_dir == 0, "(%d missing)" % no_dir)
check("every card has review link", no_rev == 0, "(%d missing)" % no_rev)
check("dir link count", n_dir >= n_cards * 0.98,
      "(dir %d / cards %d)" % (n_dir, n_cards))
check("search links present", n_search >= n_cards, "(%d)" % n_search)
bad = re.findall(r'href="(https://www\.google\.com/maps/search/\?api=1&query=)"', HTML)
check("no empty query links", not bad, "(%d)" % len(bad))

print("\n=== regions ===")
meta = json.load(io.open(os.path.join(BASE, "scraper", "regions_meta.json"),
                         encoding="utf-8"))
rtabs = re.findall(r'<button class="rtab" data-region="([^"]+)"', HTML)
check("22 region chips", len(rtabs) == 22, "(%d)" % len(rtabs))
rtabs_all = re.findall(r'<button class="rtab[^"]*" data-region="([^"]+)"', HTML)
check("23 region chips incl 全台灣", len(rtabs_all) == 23, "(%d)" % len(rtabs_all))
missing = [m["name"] for m in meta if m["name"] not in HTML]
check("all region names present", not missing, str(missing))
for island in ["金門縣", "連江縣", "澎湖縣"]:
    check("island %s present" % island, island in HTML)

print("\n=== categories ===")
ctabs = re.findall(r'<button class="tab[^"]*" data-cat="([^"]+)"', HTML)
check("8 cat tabs (all + 7)", len(ctabs) == 8, "(%d)" % len(ctabs))
check("cat tab ids unique", len(set(ctabs)) == 8, str(ctabs))

print("\n=== per-region card counts ===")
blocks = re.split(r'<div class="sec" id="reg-', HTML)[1:]
counts = {}
for b in blocks:
    name = b.split('"')[0]
    counts[name] = b.count('class="card"')
for name, c in sorted(counts.items(), key=lambda kv: -kv[1]):
    print("   %-8s %5d" % (name, c))
zero = [n for n, c in counts.items() if c == 0]
check("no region with 0 cards", not zero, str(zero))

print("\n=== size ===")
kb = os.path.getsize(os.path.join(BASE, "index.html")) / 1024
print("   index.html = %.1f KB" % kb)
check("size < 12MB (GitHub Pages friendly)", kb < 12000)

print("\nRESULT:", "ALL PASS" if ok else "HAS FAILURES")
