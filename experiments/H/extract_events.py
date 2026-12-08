#!/usr/bin/env python3
"""Experiment H Task 1: attack-synchronous note events from sample templates.

Inputs
  results/expH/activation_hi.npz  (A, times, residual)  from transcribe_v2.py
  results/expH/templates_hi.npz   (T, freqs)
  target audio (48 kHz mono wav)

Outputs
  results/expH/attacks.json
  results/expH/events_v2.json
  results/expH/events_v2_summary.json

Method
  * onset candidates from a 21 ms spectral-flux STFT, prominence >= 0.85
  * at each onset, two non-negative template fits:
      raw  = mean spectrum in [t+0.02, t+0.10]
      diff = max(mean spectrum in attack window - mean spectrum before, 0)
  * drop-one pitch test: relative residual increase when a pitch is removed
  * independent high-resolution activation A is used for rise time and decay
  * all numbers are estimates; no MIDI velocity or key-release time is claimed
"""
import argparse
import json
import pathlib

import numpy as np
from scipy.io import wavfile
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import nnls
from scipy.signal import find_peaks, stft

KEYS = np.arange(36, 89)


def load_audio(path):
    sr, x = wavfile.read(path)
    x = x.astype(float)
    if np.abs(x).max() > 1.5:
        x /= 32768.0
    if x.ndim > 1:
        x = x.mean(axis=1)
    assert sr == 48000
    return x, sr


def weighted_spectra(x, sr=48000, nfft=4096, hop=128):
    f, times, z = stft(x, sr, nperseg=nfft, noverlap=nfft - hop, boundary="zeros")
    band = (f >= 65) & (f < 3500)
    raw = np.abs(z)[band]
    weight = 1.0 / np.maximum(np.mean(raw, axis=1), 1e-5) ** 0.55
    return times, raw * weight[:, None]


def drop_one(T, v, min_a=0.05):
    a, e = nnls(T, v, maxiter=1000)
    norm = np.linalg.norm(v) + 1e-9
    rows = {}
    for k in np.where(a >= min_a)[0]:
        _, e2 = nnls(np.delete(T, k, axis=1), v, maxiter=1000)
        rows[int(k)] = (float(a[k]), float((e2 - e) / norm))
    return float(e / norm), rows


def find_attacks(x, sr):
    f, tt, z = stft(x, sr, nperseg=1024, noverlap=1024 - 32, boundary="zeros")
    S = np.abs(z)
    L = np.log1p(20 * S)
    flux = np.maximum(0, np.diff(L, axis=1)).sum(axis=0) / (S[:, 1:].sum(axis=0) + 1e-9)
    env = gaussian_filter1d(flux, 1.5)
    peaks, props = find_peaks(env, distance=int(0.10 * sr / 32),
                              prominence=0.85)
    keep = tt[peaks] < 16.2
    return tt[peaks][keep], props["prominences"][keep], env, tt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--audio", default="experiments/E/raw/target_mono48.wav")
    ap.add_argument("--act", default="results/expH/activation_hi.npz")
    ap.add_argument("--tpl", default="results/expH/templates_hi.npz")
    ap.add_argument("--out", default="results/expH")
    args = ap.parse_args()
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    x, sr = load_audio(args.audio)
    vtimes, V = weighted_spectra(x, sr)
    act = np.load(args.act)
    A, at, resid = act["activation"], act["times"], act["residual"]
    T = np.load(args.tpl)["templates"]

    onsets, strengths, env, env_t = find_attacks(x, sr)

    # independent transcriptions for cross-reference only
    indep_nnls = json.loads(pathlib.Path("results/expB/independent_notes_nnls.json").read_text())
    indep_sal = json.loads(pathlib.Path("results/expB/independent_notes_salience.json").read_text())

    def indep_match(t, p, data, tol=0.12):
        return any(abs(x["time"] - t) <= tol and x["pitch"] == p for x in data)

    def indep_octave(t, p, data, tol=0.12):
        return any(abs(x["time"] - t) <= tol and abs(x["pitch"] - p) in (0, 12, 24)
                   for x in data)

    attacks = []
    events = []
    for ai, (t0, strength) in enumerate(zip(onsets, strengths)):
        w = np.where((vtimes >= t0 + 0.02) & (vtimes <= t0 + 0.10))[0]
        b = np.where((vtimes >= t0 - 0.10) & (vtimes <= t0 - 0.02))[0]
        if not len(w) or not len(b):
            continue
        v_raw = V[:, w].mean(axis=1)
        v_diff = np.maximum(V[:, w].mean(axis=1) - V[:, b].mean(axis=1), 0)
        res_raw, raw = drop_one(T, v_raw)
        res_diff, diff = drop_one(T, v_diff)

        # high-resolution activation descriptors
        aw = np.where((at >= t0 - 0.03) & (at <= t0 + 0.12))[0]
        ab = np.where((at >= t0 - 0.14) & (at < t0 - 0.03))[0]
        if not len(aw):
            continue
        lev = A[:, aw].max(axis=1)
        rise = lev - (np.median(A[:, ab], axis=1) if len(ab) else 0)
        tpeak = at[aw][np.argmax(A[:, aw], axis=1)]

        # A note is accepted only when the raw attack spectrum needs it; the
        # difference spectrum (new energy) supplies independent support.  The
        # activation-rise criterion alone is too permissive because overlapping
        # sample templates leak across neighbouring pitches.
        candidates = set()
        for k, (a, d) in raw.items():
            if a < 0.08 or d < 0.008:
                continue
            ad, dd = diff.get(k, (0.0, 0.0))
            if (ad >= 0.05 and dd >= 0.006) or a >= 0.20:
                candidates.add(k)
        sounding = set()
        for k, (a, d) in raw.items():
            if a >= 0.08 and d >= 0.010:
                sounding.add(k)

        # keep a plausible piano register; extreme high bins are usually leakage
        candidates = {k for k in candidates if 34 <= k + 36 <= 82}
        sounding = {k for k in sounding if 34 <= k + 36 <= 82}

        # suppress octave / semitone leakage around a stronger accepted note
        def drop_leakage(keys):
            keys = sorted(keys, key=lambda k: -raw.get(k, (0, 0))[0])
            keep = []
            for k in keys:
                a = raw.get(k, (0, 0))[0]
                drop = False
                for j in keep:
                    aj = raw.get(j, (0, 0))[0]
                    if aj < 2.5 * max(a, 1e-9):
                        continue
                    if abs((k + 36) - (j + 36)) in (1, 12, 24, 19):
                        drop = True
                        break
                if not drop:
                    keep.append(k)
            return set(keep)

        candidates = drop_leakage(candidates)
        sounding = drop_leakage(sounding)

        attack_notes = []
        for k in sorted(candidates):
            p = int(k + 36)
            voice = ("bass" if p <= 47 else "lowmid" if p <= 59
                     else "highmid" if p <= 71 else "top")
            a_diff = diff.get(k, (0.0, 0.0))
            a_raw = raw.get(k, (0.0, 0.0))
            conf = 0.0
            if a_diff[0] >= 0.07 and a_diff[1] >= 0.008:
                conf += 0.35
            if rise[k] >= 0.15 and lev[k] >= 0.18:
                conf += 0.30
            if a_raw[0] >= 0.10 and a_raw[1] >= 0.015:
                conf += 0.20
            if p in [int(q + 36) for q in sounding]:
                conf += 0.05
            # independent methods are noisy; they only add a little weight
            if indep_match(float(t0), p, indep_nnls):
                conf += 0.05
            if indep_match(float(t0), p, indep_sal):
                conf += 0.05
            conf = min(1.0, conf)
            attack_notes.append({
                "pitch": p,
                "voice": voice,
                "a_diff": round(float(a_diff[0]), 4),
                "d_resid_diff": round(float(a_diff[1]), 4),
                "a_raw": round(float(a_raw[0]), 4),
                "d_resid_raw": round(float(a_raw[1]), 4),
                "activation_peak": round(float(lev[k]), 4),
                "activation_rise": round(float(rise[k]), 4),
                "peak_time": round(float(tpeak[k]), 3),
                "confidence": round(conf, 2),
                "indep_nnls": indep_match(float(t0), p, indep_nnls),
                "indep_salience": indep_match(float(t0), p, indep_sal),
                "indep_octave": indep_octave(float(t0), p, indep_nnls),
            })

        attacks.append({
            "attack_id": ai,
            "time": round(float(t0), 3),
            "flux_strength": round(float(strength), 3),
            "residual_raw": round(res_raw, 3),
            "residual_diff": round(res_diff, 3),
            "notes_attacked": [n["pitch"] for n in attack_notes],
            "notes_sounding": sorted(int(k + 36) for k in sounding),
            "bass": min([n["pitch"] for n in attack_notes], default=None),
            "top": max([n["pitch"] for n in attack_notes], default=None),
        })

        for n in attack_notes:
            p = n["pitch"]
            k = p - 36
            # crude audible duration: activation falls below 25% of its peak and stays low
            start = int(np.searchsorted(at, n["peak_time"]))

            def low(j):
                return A[k, j] < max(0.25 * n["activation_peak"], 0.06)

            end = start
            run = 0
            for j in range(start, min(len(at), start + int(2.0 / 0.0027))):
                run = run + 1 if low(j) else 0
                if run >= 4:
                    end = j - 3
                    break
            else:
                end = min(len(at) - 1, start + int(2.0 / 0.0027))
            duration = max(0.0, float(at[end] - n["peak_time"]))

            ev = dict(n)
            ev.update({
                "event_id": len(events),
                "attack_id": ai,
                "time": round(float(t0), 3),
                "duration_s": round(duration, 3),
                "duration_flag": "low_confidence" if duration >= 1.8 else "decay_estimate",
                "rel_db_raw": None,
            })
            events.append(ev)

    # relative level in dB, referenced to the strongest observed template activation
    maxraw = max((e["a_raw"] for e in events), default=1.0) or 1.0
    for e in events:
        e["rel_db_raw"] = round(float(20 * np.log10(max(e["a_raw"], 1e-4) / maxraw)), 1)

    # add the truncated start chord: notes already sounding at t=0
    start_raw = {}
    w = np.where((vtimes >= 0.02) & (vtimes <= 0.12))[0]
    if len(w):
        r0, start_raw = drop_one(T, V[:, w].mean(axis=1))
    start_notes = []
    for k, (a, d) in start_raw.items():
        if a >= 0.10 and d >= 0.012 and 34 <= k + 36 <= 84:
            start_notes.append({"pitch": int(k + 36), "a_raw": round(a, 4),
                                "d_resid": round(d, 4)})
    start_notes.sort(key=lambda n: n["pitch"])

    summary = {
        "attacks": len(attacks),
        "events": len(events),
        "median_residual_raw": round(float(np.median([a["residual_raw"] for a in attacks])), 3),
        "median_residual_diff": round(float(np.median([a["residual_diff"] for a in attacks])), 3),
        "confidence_counts": {
            ">=0.75": sum(e["confidence"] >= 0.75 for e in events),
            "0.5-0.75": sum(0.5 <= e["confidence"] < 0.75 for e in events),
            "<0.5": sum(e["confidence"] < 0.5 for e in events),
        },
        "indep_nnls_match": sum(e["indep_nnls"] for e in events),
        "indep_salience_match": sum(e["indep_salience"] for e in events),
        "indep_octave_match": sum(e["indep_octave"] for e in events),
        "start_sounding": start_notes,
        "start_residual": round(r0, 3) if len(w) else None,
        "note": ("events are template-fit estimates; a_raw/a_diff are not MIDI velocity; "
                 "duration is an audible-decay estimate, not key release"),
    }
    (out / "attacks.json").write_text(json.dumps(attacks, indent=2))
    (out / "events_v2.json").write_text(json.dumps(events, indent=2))
    (out / "events_v2_summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))
    for a in attacks[:6]:
        print(a["time"], a["notes_attacked"], "sounding", a["notes_sounding"])


if __name__ == "__main__":
    main()
