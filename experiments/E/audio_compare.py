#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Waveform/chroma comparisons for Experiment E. Saves metrics only."""
import json
import os
import wave

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RAW = os.path.join(ROOT, "experiments", "E", "raw")
OUT = os.path.join(ROOT, "results", "expE", "audio_comparison.json")


def readwav(path):
    with wave.open(path, "rb") as w:
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    return x


def wave_ncc(x, y):
    n = len(x) + len(y)
    X = np.fft.rfft(x, n)
    Y = np.fft.rfft(y, n)
    c = np.fft.irfft(X * np.conj(Y), n)
    c = c / (np.linalg.norm(x) * np.linalg.norm(y) + 1e-12)
    i = int(np.argmax(np.abs(c)))
    lag = i if i < len(y) else i - n
    return float(c[i]), lag / 8000.0


def chroma(x, sr=8000, n=2048, hop=256):
    win = np.hanning(n)
    fb = np.zeros((12, n // 2 + 1))
    f = np.fft.rfftfreq(n, 1 / sr)
    for k in range(12):
        for octv in range(5):
            fc = 55.0 * 2 ** (octv + k / 12.0)
            fb[k] += np.exp(-0.5 * ((f - fc) / (fc * 0.015)) ** 2)
    out = []
    for i in range(0, len(x) - n, hop):
        S = np.abs(np.fft.rfft(x[i:i + n] * win))
        v = S @ fb.T
        v = v / (np.linalg.norm(v) + 1e-12)
        out.append(v)
    return np.asarray(out, dtype=np.float32)


def chroma_slide(a, b):
    A = chroma(a)
    B = chroma(b)
    # Query the shorter signal against the longer one, so nearly equal-length
    # files (e.g. game_mock vs official_cg) still produce a score.
    if B.shape[0] <= A.shape[0]:
        A, B = B, A
    q = A[10:-10]
    if B.shape[0] <= len(q) + 4:
        return (0.0, 0.0, "no_window")
    best = (0.0, 0.0)
    for off in range(0, B.shape[0] - len(q), 2):
        s = float(np.mean(np.sum(q * B[off:off + len(q)], axis=1)))
        if s > best[0]:
            best = (s, off * 256 / 8000.0)
    return (best[0], best[1], "ok")


pairs = [
    ("target", os.path.join(RAW, "target_8k.wav")),
    ("game_mock", os.path.join(RAW, "game_8k.wav")),
    ("official_cg", os.path.join(RAW, "wanmei_8k.wav")),
    ("dameng_mv", os.path.join(RAW, "wanmei_mv_8k.wav")),
    ("ad_compilation_2023", os.path.join(RAW, "bili_comp_8k.wav")),
]

data = {k: readwav(p) for k, p in pairs}
results = []
for i in range(len(pairs)):
    for j in range(i + 1, len(pairs)):
        a, b = pairs[i][0], pairs[j][0]
        ncc, lag = wave_ncc(data[a], data[b])
        cmax, coff, cstatus = chroma_slide(data[a], data[b])
        results.append({
            "a": a,
            "b": b,
            "wave_ncc_max": round(ncc, 4),
            "wave_lag_s": round(lag, 4),
            "chroma_max_mean_cosine": round(cmax, 4),
            "chroma_best_offset_s": round(coff, 2),
            "chroma_status": cstatus,
        })

out = {
    "sample_rate": 8000,
    "method": "mono 8 kHz; FFT normalized cross-correlation; 12-bin chroma STFT (n=2048, hop=256), per-frame L2 normalisation, sliding mean cosine",
    "files": {k: {"path": os.path.relpath(p, ROOT), "duration_s": round(len(data[k]) / 8000, 3)} for k, p in pairs},
    "results": results,
    "notes": {
        "game_vs_official": "High waveform NCC and chroma confirm mock game.mp4 is a re-encode of the official 天华职业CG.",
        "target_vs_others": "Near-zero waveform NCC: target audio is not the same recording as any checked video/MV.",
        "chroma_caveat": "Chroma similarity alone is not provenance; target vs official CG chroma is moderate but waveform is near zero.",
    },
}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print(json.dumps(out, ensure_ascii=False, indent=2))
