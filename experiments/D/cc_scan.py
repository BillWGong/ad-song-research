#!/usr/bin/env python3
"""Scan Common Crawl indexes for Pangle ad-pattern resources (prefix queries)."""
import json
import os
import time
import urllib.parse
import urllib.request

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "raw", "cc_adpattern.jsonl")
LOG = os.path.join(BASE, "raw", "cc_scan.log")

colls = json.load(open(os.path.join(BASE, "raw", "cc_collinfo.json")))
wanted = [c["id"] for c in colls if c["id"] >= "CC-MAIN-2020-06"]
wanted.reverse()

prefixes = [
    "sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/",
    "sf3-ttcdn-tos.pstatp.com/obj/ad-pattern/",
    "sf1-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/",
    "sf6-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/",
]

def fetch(url, tries=2):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "ad-song-research/1.0"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as e:  # noqa
            if i == tries - 1:
                return "ERROR: %r" % (e,)
            time.sleep(2)
    return ""

def log(msg):
    with open(LOG, "a") as f:
        f.write(msg + "\n")
    print(msg, flush=True)

open(LOG, "w").close()
seen = set()
if os.path.exists(OUT):
    for line in open(OUT):
        try:
            seen.add(json.loads(line)["url"])
        except Exception:
            pass
else:
    open(OUT, "w").close()

for cid in wanted:
    for pref in prefixes:
        q = ("https://index.commoncrawl.org/%s-index?url=%s&output=json&limit=5000"
             % (cid, urllib.parse.quote(pref, safe="")))
        txt = fetch(q)
        if txt.startswith("ERROR"):
            log("%s %s %s" % (cid, pref, txt))
            continue
        n = 0
        for line in txt.splitlines():
            line = line.strip()
            if not line.startswith("{"):
                continue
            try:
                rec = json.loads(line)
            except Exception:
                continue
            if "url" not in rec or rec["url"] in seen:
                continue
            seen.add(rec["url"])
            rec["_collection"] = cid
            with open(OUT, "a") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            n += 1
        log("%s %s hits=%d" % (cid, pref, n))
        time.sleep(0.5)
log("DONE total_unique=%d" % len(seen))
