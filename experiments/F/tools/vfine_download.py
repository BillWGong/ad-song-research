#!/usr/bin/env python3
"""Download the 109 V.Fine jazz-piano audition files (2019 Ocean Engine library)."""
import hashlib
import json
import os
import time
import urllib.request

SRC = os.path.join(os.environ.get("CODEX_WORK", ""),
                   "work/vfine/candidates/all_109.json")
OUT = "experiments/F/raw/vfine"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120 Safari/537.36"


def main():
    os.makedirs(OUT, exist_ok=True)
    items = json.load(open(SRC))
    meta_path = os.path.join(OUT, "meta.jsonl")
    done = set()
    if os.path.exists(meta_path):
        for l in open(meta_path):
            try:
                m = json.loads(l)
                if m.get("ok"):
                    done.add(m["music_id"])
            except Exception:
                pass
    for i, x in enumerate(items):
        mid = x["music_id"]
        path = os.path.join(OUT, mid + ".mp3")
        if mid in done and os.path.exists(path):
            continue
        rec = {"music_id": mid, "name": x.get("name"), "bpm": x.get("bpm"),
               "duration": x.get("duration"), "suplr_name": x.get("suplr_name"),
               "create_at": x.get("create_at")}
        try:
            req = urllib.request.Request(x["audition_url"], headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r, open(path, "wb") as f:
                data = r.read()
                f.write(data)
            rec["ok"] = True
            rec["bytes"] = len(data)
            rec["sha256"] = hashlib.sha256(data).hexdigest()
        except Exception as e:
            rec["ok"] = False
            rec["error"] = str(e)
        with open(meta_path, "a") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(f"[{i+1}/{len(items)}] {mid} ok={rec.get('ok')} {rec.get('error','')}", flush=True)
        time.sleep(0.3)


if __name__ == "__main__":
    main()
