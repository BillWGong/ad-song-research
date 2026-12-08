#!/usr/bin/env python3
"""Enumerate a Bilibili uploader's videos with the public WBI-signed web API."""
import hashlib
import json
import time
import urllib.parse
import urllib.request

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0 Safari/537.36")
MIXIN_KEY_ENC_TAB = [
    46, 47, 18, 2, 53, 8, 23, 32, 15, 50, 10, 31, 58, 3, 45, 35, 27, 43, 5, 49,
    33, 9, 42, 19, 29, 28, 14, 39, 12, 38, 41, 13, 37, 48, 7, 16, 24, 55, 40,
    61, 26, 17, 0, 1, 60, 51, 30, 4, 22, 25, 54, 21, 56, 59, 6, 63, 57, 62, 11,
    36, 20, 34, 44, 52,
]


def get(url, referer="https://space.bilibili.com/"):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Referer": referer})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8", "ignore"))


def mixin_key(img_key, sub_key):
    raw = img_key + sub_key
    return "".join(raw[i] for i in MIXIN_KEY_ENC_TAB)[:32]


def sign(params, key):
    params = dict(params)
    params["wts"] = int(time.time())
    items = sorted(params.items())
    query = urllib.parse.urlencode(items)
    params["w_rid"] = hashlib.md5((query + key).encode()).hexdigest()
    return urllib.parse.urlencode(sorted(params.items()))


def main():
    nav = get("https://api.bilibili.com/x/web-interface/nav")
    wbi = nav["data"]["wbi_img"]
    img_key = wbi["img_url"].rsplit("/", 1)[-1].split(".")[0]
    sub_key = wbi["sub_url"].rsplit("/", 1)[-1].split(".")[0]
    key = mixin_key(img_key, sub_key)
    mid = 1828890560
    out = []
    for pn in range(1, 12):
        q = sign({"mid": mid, "ps": 50, "pn": pn, "order": "pubdate",
                  "platform": "web", "web_location": "1550101"}, key)
        d = get(f"https://api.bilibili.com/x/space/wbi/arc/search?{q}")
        print("page", pn, d.get("code"), d.get("message"))
        if d.get("code") != 0:
            break
        vl = d["data"]["list"]["vlist"]
        if not vl:
            break
        for v in vl:
            out.append({"bvid": v["bvid"], "pubdate": v["created"], "title": v["title"],
                        "length": v["length"], "aid": v["aid"]})
        time.sleep(1.5)
    with open("results/expF/space_videos.json", "w") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print("total", len(out))
    if out:
        print("earliest", min(x["pubdate"] for x in out), "latest", max(x["pubdate"] for x in out))


if __name__ == "__main__":
    main()
