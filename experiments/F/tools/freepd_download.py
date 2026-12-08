#!/usr/bin/env python3
"""Download selected FreePD tracks from the public 0lhi/FreePD mirror."""
import hashlib, json, os, time, urllib.parse, urllib.request
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120 Safari/537.36"
OUT = "experiments/F/raw/freepd"
def main():
    os.makedirs(OUT, exist_ok=True)
    sel = json.load(open("results/expF/freepd_selection.json"))
    meta = os.path.join(OUT, "meta.jsonl")
    done = set()
    if os.path.exists(meta):
        for l in open(meta):
            try:
                m = json.loads(l)
                if m.get("ok"): done.add(m["path"])
            except Exception: pass
    for i, p in enumerate(sel):
        name = p.replace("/", "__")
        dest = os.path.join(OUT, name)
        if p in done and os.path.exists(dest): continue
        url = "https://raw.githubusercontent.com/0lhi/FreePD/stream/" + urllib.parse.quote(p)
        rec = {"path": p}
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=90) as r, open(dest, "wb") as f:
                data = r.read(); f.write(data)
            rec.update(ok=True, bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
        except Exception as e:
            rec.update(ok=False, error=str(e))
        with open(meta, "a") as f: f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(f"[{i+1}/{len(sel)}] {p} ok={rec.get('ok')}", flush=True)
        time.sleep(0.2)
if __name__ == "__main__": main()
