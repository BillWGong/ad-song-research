#!/usr/bin/env python3
"""Search corpora for the target's short audio logo/sting.

The 2023-04-19 ad uses only ~1.0 s of the target (target offset 0.00 s,
video offset 79.97 s, NCC 0.995).  A full 18 s matcher cannot see this.
This tool scans a short query (default 1.0 s from target start) across each
candidate with 10 ms hop NCC and reports the best few hits.

Usage:
  python3 sting_match.py --target target_8k.wav --dir raw/lipu --out results/expF/lipu_sting.jsonl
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
    ap.add_argument("--dur", type=float, default=1.0)
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--hop", type=float, default=0.01)
    ap.add_argument("--ext", default=".m4a,.mp4,.wav,.mp3,.flac,.webm")
    ap.add_argument("--topn", type=int, default=3)
    args = ap.parse_args()

    t, sr = M.read_wav(args.target)
    if sr != M.SR:
        t = M.resample_linear(t, sr, M.SR)
    q = M.bandpass(t[int(args.start * M.SR):int((args.start + args.dur) * M.SR)])
    exts = tuple(args.ext.split(","))
    done = set()
    if os.path.exists(args.out):
        for l in open(args.out, encoding="utf-8"):
            try:
                done.add(json.loads(l)["file"])
            except Exception:
                pass
    files = sorted(f for f in os.listdir(args.dir) if f.endswith(exts))
    with open(args.out, "a", encoding="utf-8") as out:
        for i, fn in enumerate(files):
            if fn in done:
                continue
            try:
                c = M.decode(os.path.join(args.dir, fn))
                cb = M.bandpass(c)
                offs, vals = M.ncc_scan(q, cb, hop=max(1, int(args.hop * M.SR)))
                if len(vals) == 0:
                    rec = {"file": fn, "error": "candidate shorter than query"}
                else:
                    j = int(vals.argmax())
                    rec = {"file": fn, "duration_s": round(len(c) / M.SR, 3),
                           "sting_max": round(float(vals[j]), 4),
                           "offset_s": round(float(offs[j]), 3)}
                    # refine at 1 ms and verify 0.5 s / 1.5 s around the hit
                    best = M.local_ncc(q, cb, float(offs[j]), rates=(1.0,))
                    rec["refined_ncc"] = round(best[0], 4)
                    rec["refined_offset_s"] = None if best[1] is None else round(best[1], 3)
                    for d in (0.5, 1.5):
                        qq = M.bandpass(t[int(args.start * M.SR):int((args.start + d) * M.SR)])
                        b2 = M.local_ncc(qq, cb, float(offs[j]), rates=(1.0,))
                        rec[f"ncc_{d}s"] = round(b2[0], 4)
                out.write(json.dumps(rec, ensure_ascii=False) + "\n")
                out.flush()
                print(f"[{i+1}/{len(files)}] {fn} {rec.get('sting_max')} @ {rec.get('offset_s')}", flush=True)
            except Exception as e:
                out.write(json.dumps({"file": fn, "error": str(e)}, ensure_ascii=False) + "\n")
                out.flush()
                print(f"[{i+1}/{len(files)}] {fn} ERROR {e}", flush=True)


if __name__ == "__main__":
    main()
