#!/usr/bin/env python3
"""Collect Bilibili search results for a keyword (public web API).

Usage:
  python3 bili_search.py --keyword '这些手机广告离谱' --pages 50 --out results/expF/bili_series.jsonl
"""
import argparse
import json
import time
import urllib.parse
import urllib.request

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0 Safari/537.36")


def get(url):
    req = urllib.request.Request(url, headers={
        "User-Agent": UA,
        "Referer": "https://search.bilibili.com/",
        "Accept": "application/json, text/plain, */*",
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8", "ignore"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--keyword", required=True)
    ap.add_argument("--pages", type=int, default=50)
    ap.add_argument("--out", required=True)
    ap.add_argument("--order", default="pubdate")
    ap.add_argument("--begin", type=int, default=None)
    ap.add_argument("--end", type=int, default=None)
    args = ap.parse_args()

    seen = set()
    rows = []
    with open(args.out, "w", encoding="utf-8") as f:
        for page in range(1, args.pages + 1):
            q = urllib.parse.quote(args.keyword)
            url = (f"https://api.bilibili.com/x/web-interface/search/type?"
                   f"search_type=video&keyword={q}&page={page}&order={args.order}")
            if args.begin:
                url += f"&pubtime_begin_s={args.begin}"
            if args.end:
                url += f"&pubtime_end_s={args.end}"
            d = None
            for attempt in range(4):
                try:
                    d = get(url)
                    if d.get("code") == 0:
                        break
                    print(f"page {page} code {d.get('code')} {d.get('message')}", flush=True)
                except Exception as e:
                    print(f"page {page} error {e}", flush=True)
                time.sleep(8 + 4 * attempt)
            if d is None or d.get("code") != 0:
                continue
            data = d.get("data") or {}
            result = data.get("result") or []
            if not result:
                break
            for v in result:
                bv = v.get("bvid")
                if not bv or bv in seen:
                    continue
                seen.add(bv)
                row = {
                    "bvid": bv,
                    "aid": v.get("aid"),
                    "title": v.get("title", "").replace('<em class="keyword">', "").replace("</em>", ""),
                    "author": v.get("author"),
                    "mid": v.get("mid"),
                    "pubdate": v.get("pubdate"),
                    "duration": v.get("duration"),
                    "play": v.get("play"),
                    "description": v.get("description", "")[:300],
                    "tag": v.get("tag", "")[:200],
                }
                rows.append(row)
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
            print(f"page {page}: {len(result)} results, total {len(rows)}", flush=True)
            if page >= (data.get("numPages") or 1):
                break
            time.sleep(3.0)


if __name__ == "__main__":
    main()
