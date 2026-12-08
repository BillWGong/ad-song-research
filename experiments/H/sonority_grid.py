#!/usr/bin/env python3
"""Experiment H: sounding-note roll on the 8th-note grid.

The attack-synchronous table only lists notes that are newly struck.  For
harmony and voicing statistics we also need notes that are still ringing.
This script samples the raw sample-template fit at every 0.25 s grid point and
records the sounding pitch set, with the same drop-one and leakage filters.
"""
import json
import pathlib

import numpy as np
from scipy.optimize import nnls

from extract_events import load_audio, weighted_spectra

OUT = pathlib.Path("results/expH")


def drop_one(T, v, min_a=0.07):
    a, e = nnls(T, v, maxiter=1000)
    norm = np.linalg.norm(v) + 1e-9
    rows = {}
    for k in np.where(a >= min_a)[0]:
        _, e2 = nnls(np.delete(T, k, axis=1), v, maxiter=1000)
        rows[int(k)] = (float(a[k]), float((e2 - e) / norm))
    return float(e / norm), rows


def main():
    x, sr = load_audio("experiments/E/raw/target_mono48.wav")
    vt, V = weighted_spectra(x, sr)
    T = np.load(OUT / "templates_hi.npz")["templates"]
    rows = []
    for i in range(64):
        t = i * 0.25
        if t > 15.8:
            break
        w = np.where((vt >= t + 0.02) & (vt <= t + 0.10))[0]
        b = np.where((vt >= t - 0.10) & (vt <= t - 0.02))[0]
        v = V[:, w].mean(axis=1)
        vd = np.maximum(v - V[:, b].mean(axis=1), 0) if len(b) else v
        res, rr = drop_one(T, v)
        resd, dd = drop_one(T, vd, min_a=0.05)
        sounding = {}
        for k, (a, d) in rr.items():
            if a >= 0.08 and d >= 0.008 and 34 <= k + 36 <= 82:
                sounding[int(k + 36)] = {
                    "a": round(a, 3), "d_resid": round(d, 4),
                    "a_diff": round(dd.get(k, (0.0, 0.0))[0], 3),
                }
        # leakage filter: drop a note that is 1/12/19/24 semitones from a
        # substantially stronger note
        keys = sorted(sounding, key=lambda p: -sounding[p]["a"])
        keep = []
        for p in keys:
            a = sounding[p]["a"]
            drop = False
            for q in keep:
                if sounding[q]["a"] >= 2.5 * a and abs(p - q) in (1, 12, 19, 24):
                    drop = True
                    break
            if not drop:
                keep.append(p)
        keep.sort()
        rows.append({
            "t": t,
            "notes": keep,
            "detail": {str(p): sounding[p] for p in keep},
            "bass": min(keep) if keep else None,
            "top": max(keep) if keep else None,
            "residual": round(res, 3),
            "residual_diff": round(resd, 3),
        })
    (OUT / "sonority_grid.json").write_text(json.dumps(rows, indent=2))
    print("cells", len(rows))
    for r in rows[:12]:
        print(r["t"], r["notes"], r["bass"], r["top"])


if __name__ == "__main__":
    main()
