#!/usr/bin/env python3
"""Batch-run match_audio.analyze over a directory of media files.

Usage:
  python3 batch_match.py --target target_8k.wav --dir raw/bili --out results/expF/bili_match.jsonl
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import match_audio as M  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", required=True)
    ap.add_argument("--dir", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--rates", default="0.98,1.0,1.02")
    ap.add_argument("--ext", default=".m4a,.mp4,.wav,.mp3,.flac,.webm")
    args = ap.parse_args()
    rates = tuple(float(x) for x in args.rates.split(","))
    t, sr = M.read_wav(args.target)
    if sr != M.SR:
        t = M.resample_linear(t, sr, M.SR)
    exts = tuple(args.ext.split(","))
    done = set()
    if os.path.exists(args.out):
        for l in open(args.out, encoding="utf-8"):
            try:
                m = json.loads(l)
                if m.get("wave_max") is not None:
                    done.add(m["file"])
            except Exception:
                pass
    files = sorted(f for f in os.listdir(args.dir) if f.endswith(exts))
    with open(args.out, "a", encoding="utf-8") as out:
        for i, fn in enumerate(files):
            if fn in done:
                continue
            path = os.path.join(args.dir, fn)
            try:
                c = M.decode(path)
                res = M.analyze(t, c, topn=3, rates=rates)
                res["file"] = fn
                out.write(json.dumps(res, ensure_ascii=False) + "\n")
                out.flush()
                print(f"[{i+1}/{len(files)}] {fn} wave={res['wave_max']} chroma={res['chroma_max']}", flush=True)
            except Exception as e:
                print(f"[{i+1}/{len(files)}] {fn} ERROR {e}", flush=True)
                out.write(json.dumps({"file": fn, "error": str(e)}, ensure_ascii=False) + "\n")
                out.flush()


if __name__ == "__main__":
    main()
