#!/usr/bin/env python3
"""Download audio-only streams for a list of Bilibili videos.

Input JSONL must contain bvid, pubdate, title. Output: one m4a per BVID plus
a metadata JSONL. Uses only public web endpoints (no login, no cookies).

Usage:
  python3 bili_batch.py --in results/expF/bili_series.jsonl --outdir experiments/F/raw/bili \
      --before 1681894978 --limit 20
"""
import argparse
import http.cookiejar
import json
import os
import time
import urllib.request

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0 Safari/537.36")

JAR = http.cookiejar.CookieJar()
OPENER = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(JAR))


def warmup():
    """Obtain the anonymous buvid3 cookie; without it Bilibili returns 412."""
    try:
        OPENER.open(urllib.request.Request(
            "https://www.bilibili.com/", headers={"User-Agent": UA}), timeout=30).read()
    except Exception:
        pass


def get_json(url, referer="https://www.bilibili.com/"):
    req = urllib.request.Request(url, headers={
        "User-Agent": UA, "Referer": referer,
        "Accept": "application/json, text/plain, */*"})
    with OPENER.open(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8", "ignore"))


def fetch(url, path, referer):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Referer": referer})
    with OPENER.open(req, timeout=120) as r, open(path, "wb") as f:
        while True:
            chunk = r.read(1 << 20)
            if not chunk:
                break
            f.write(chunk)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inp", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--before", type=int, default=None)
    ap.add_argument("--after", type=int, default=None)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--meta", default=None)
    ap.add_argument("--low", action="store_true", help="pick the lowest-bitrate audio (faster)")
    args = ap.parse_args()
    warmup()
    os.makedirs(args.outdir, exist_ok=True)
    meta_path = args.meta or os.path.join(args.outdir, "meta.jsonl")

    rows = [json.loads(l) for l in open(args.inp, encoding="utf-8")]
    rows.sort(key=lambda r: r["pubdate"])
    if args.before:
        rows = [r for r in rows if r["pubdate"] < args.before]
    if args.after:
        rows = [r for r in rows if r["pubdate"] >= args.after]
    if args.limit:
        rows = rows[:args.limit]

    done = set()
    if os.path.exists(meta_path):
        for l in open(meta_path, encoding="utf-8"):
            try:
                m = json.loads(l)
                if m.get("ok"):
                    done.add(m["bvid"])
            except Exception:
                pass

    for i, row in enumerate(rows):
        bv = row["bvid"]
        out = os.path.join(args.outdir, f"{bv}.m4a")
        if bv in done and os.path.exists(out):
            continue
        referer = f"https://www.bilibili.com/video/{bv}"
        rec = {"bvid": bv, "title": row.get("title"), "pubdate": row.get("pubdate")}
        last_err = None
        for attempt in range(3):
            try:
                v = get_json(f"https://api.bilibili.com/x/web-interface/view?bvid={bv}", referer)
                if v.get("code") != 0:
                    raise RuntimeError(f"view code {v.get('code')} {v.get('message')}")
                data = v["data"]
                cid = data["cid"]
                rec["cid"] = cid
                rec["duration_s"] = data.get("duration")
                p = get_json(f"https://api.bilibili.com/x/player/playurl?bvid={bv}&cid={cid}&qn=64&fnval=16", referer)
                if p.get("code") != 0:
                    raise RuntimeError(f"playurl code {p.get('code')} {p.get('message')}")
                audios = ((p.get("data") or {}).get("dash") or {}).get("audio") or []
                if not audios:
                    raise RuntimeError("no dash audio")
                audios.sort(key=lambda a: a.get("bandwidth", 0), reverse=not args.low)
                a = audios[0]
                rec["audio_id"] = a.get("id")
                rec["audio_bandwidth"] = a.get("bandwidth")
                fetch(a["baseUrl"], out, referer)
                rec["ok"] = True
                rec["bytes"] = os.path.getsize(out)
                last_err = None
                break
            except Exception as e:
                last_err = e
                time.sleep(5 + 5 * attempt)
        if last_err is not None:
            rec["ok"] = False
            rec["error"] = str(last_err)
        with open(meta_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(f"[{i+1}/{len(rows)}] {bv} ok={rec.get('ok')} {rec.get('error','')}", flush=True)
        time.sleep(1.0)


if __name__ == "__main__":
    main()
