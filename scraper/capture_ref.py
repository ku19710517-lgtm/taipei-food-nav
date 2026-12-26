"""Capture a reference tbm=map pb payload from a real browser session and
store it (decoded) as scraper/ref_pb.txt."""
import io
import os
import urllib.parse

from playwright.sync_api import sync_playwright

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "scraper", "ref_pb.txt")

url = ("https://www.google.com/maps/search/"
       + urllib.parse.quote("拉麵 台北")
       + "/@25.0330,121.5654,13z?hl=zh-TW")

found = {}
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, args=["--lang=zh-TW"])
    ctx = browser.new_context(locale="zh-TW", timezone_id="Asia/Taipei",
                              viewport={"width": 1440, "height": 1000})
    page = ctx.new_page()

    def on_response(resp):
        if "tbm=map" in resp.url and resp.status == 200 and "url" not in found:
            found["url"] = resp.url
    page.on("response", on_response)
    page.goto(url, timeout=60000, wait_until="domcontentloaded")
    page.wait_for_timeout(5000)
    browser.close()

if "url" not in found:
    raise SystemExit("no tbm=map request captured")

pb_enc = found["url"].split("&pb=")[-1]
pb_raw = urllib.parse.unquote(pb_enc)
io.open(OUT, "w", encoding="utf-8").write(pb_raw)
print("saved ref_pb.txt (%d chars)" % len(pb_raw))
print("head:", pb_raw[:90])
