#!/usr/bin/env python3
"""Sliding-window audio matcher for the ad-song target.

No scipy/librosa: ffmpeg decodes to mono 8 kHz, numpy does FFT NCC and chroma.

Usage:
  python3 match_audio.py --target target.wav --candidate clip.mp4 [--json out.json]

The candidate may be any media file ffmpeg can read. Audio is decoded to
mono 8 kHz. Two complementary scores are computed:

1. wave NCC: normalized cross-correlation of the 18 s target against every
   hop in the candidate (FFT based, local mean removed).
2. chroma cosine: 12-bin chroma STFT (n=2048, hop=512) sliding mean cosine,
   which tolerates speaker/room coloration and moderate codec damage.

Both are evaluated at playback rates 0.94..1.06 to tolerate phone playback
speed drift. The best offsets are re-scored at 1 ms resolution with a
band-limited (150-2500 Hz) waveform NCC.
"""

import argparse
import json
import os
import subprocess
import tempfile
import wave

import numpy as np

SR = 8000


def decode(path):
    tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    tmp.close()
    try:
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-i", path, "-map", "0:a:0",
             "-ac", "1", "-ar", str(SR), "-f", "wav", tmp.name],
            check=True, capture_output=True)
        w = wave.open(tmp.name, "rb")
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64) / 32768.0
        sr = w.getframerate()
        w.close()
    finally:
        try:
            os.unlink(tmp.name)
        except OSError:
            pass
    if sr != SR:
        raise RuntimeError(f"unexpected sample rate {sr}")
    return x


def read_wav(path):
    w = wave.open(path, "rb")
    n = w.getnchannels()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64) / 32768.0
    if n > 1:
        x = x.reshape(-1, n).mean(axis=1)
    sr = w.getframerate()
    w.close()
    return x, sr


def resample_linear(x, sr_in, sr_out):
    if sr_in == sr_out:
        return x
    n_out = int(round(len(x) * sr_out / sr_in))
    t = np.arange(n_out) / sr_out * sr_in
    return np.interp(t, np.arange(len(x)), x)


def moving_sum(x, win):
    c = np.concatenate(([0.0], np.cumsum(x)))
    out = c[win:] - c[:-win]
    return out


def ncc_scan(query, signal, hop):
    """Return (offsets_sec, ncc) for zero-mean query sliding over signal."""
    m = len(query)
    if len(signal) < m:
        return np.array([]), np.array([])
    # remove local mean of signal with a boxcar of query length
    ms = moving_sum(signal, m) / m
    # local mean at each start position
    signal0 = signal - np.concatenate((ms, np.full(m - 1, ms[-1])))
    q = query - query.mean()
    qn = np.sqrt((q * q).sum())
    if qn == 0:
        return np.array([]), np.array([])
    nfft = 1 << int(np.ceil(np.log2(len(signal0) + m)))
    corr = np.fft.irfft(np.fft.rfft(signal0, nfft) * np.conj(np.fft.rfft(q, nfft)), nfft)
    corr = corr[:len(signal) - m + 1]
    # energy of the *zero-mean* window: sum(y^2) - m*mean(y)^2
    e = moving_sum(signal * signal, m) - m * ms * ms
    e = np.maximum(e, 1e-12)
    ncc = corr / (qn * np.sqrt(e))
    idx = np.arange(0, len(ncc), max(1, int(hop)))
    return idx / SR, ncc[idx]


def chroma(x):
    n = 2048
    hop = 512
    if len(x) < n:
        x = np.pad(x, (0, n - len(x)))
    frames = np.lib.stride_tricks.sliding_window_view(x, n)[::hop] * np.hanning(n)
    S = np.abs(np.fft.rfft(frames, axis=1))
    freqs = np.fft.rfftfreq(n, 1.0 / SR)
    mask = (freqs >= 65) & (freqs <= 2000)
    S = S[:, mask]
    f = freqs[mask]
    midi = 69 + 12 * np.log2(f / 440.0)
    pc = np.mod(np.round(midi).astype(int), 12)
    C = np.zeros((S.shape[0], 12))
    for k in range(12):
        C[:, k] = S[:, pc == k].sum(axis=1)
    C /= (np.linalg.norm(C, axis=1, keepdims=True) + 1e-9)
    return C


def chroma_scan(query_C, sig_C):
    L = query_C.shape[0]
    if sig_C.shape[0] < L:
        return np.array([]), np.array([])
    # window sum of dots for each lag: need sum over i of sig_C[t+i]*query_C[i]
    # compute with correlate per bin, then sum bins
    acc = np.zeros(sig_C.shape[0] - L + 1)
    for k in range(12):
        nfft = 1 << int(np.ceil(np.log2(sig_C.shape[0] + L)))
        c = np.fft.irfft(np.fft.rfft(sig_C[:, k], nfft) * np.conj(np.fft.rfft(query_C[:, k], nfft)), nfft)
        acc += c[:sig_C.shape[0] - L + 1]
    acc /= L
    return np.arange(len(acc)) * 512 / SR, acc


def bandpass(x, lo=150.0, hi=2500.0):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1.0 / SR)
    X[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(X, len(x))


def local_ncc(query, signal, center, rates=(0.98, 0.99, 1.0, 1.01, 1.02)):
    best = (-9.0, None, None)
    for r in rates:
        q = resample_linear(query, SR, int(round(SR * r)))
        m = len(q)
        start = int(round(center * SR))
        lo = max(0, start - 2000)
        hi = min(len(signal), start + m + 2000)
        seg = signal[lo:hi]
        if len(seg) < m:
            continue
        ms = moving_sum(seg, m) / m
        seg0 = seg - np.concatenate((ms, np.full(m - 1, ms[-1])))
        q0 = q - q.mean()
        qn = np.sqrt((q0 * q0).sum())
        nfft = 1 << int(np.ceil(np.log2(len(seg0) + m)))
        corr = np.fft.irfft(np.fft.rfft(seg0, nfft) * np.conj(np.fft.rfft(q0, nfft)), nfft)
        corr = corr[:len(seg) - m + 1]
        e = np.maximum(moving_sum(seg0 * seg0, m), 1e-12)
        vals = corr / (qn * np.sqrt(e))
        j = int(np.argmax(vals))
        if vals[j] > best[0]:
            best = (float(vals[j]), (lo + j) / SR, r)
    return best


def analyze(target, candidate, topn=5, rates=(0.96, 0.98, 1.0, 1.02, 1.04)):
    t = target
    c = candidate
    # If the candidate is shorter than the target (e.g. a 15 s stock-music
    # edit), search the candidate inside the target instead. Offsets are then
    # relative to the target.
    swapped = len(c) < len(t)
    if swapped:
        t, c = c, t
    # band-limit both to the piano/speaker band for the main scan
    tb = bandpass(t)
    cb = bandpass(c)
    all_wave = []
    for r in rates:
        q = resample_linear(tb, SR, int(round(SR * r)))
        offs, vals = ncc_scan(q, cb, hop=int(0.25 * SR))
        if len(vals) == 0:
            continue
        order = np.argsort(vals)[-topn:][::-1]
        for j in order:
            all_wave.append({"offset_s": round(float(offs[j]), 3), "ncc": round(float(vals[j]), 4), "rate": r})
    all_wave.sort(key=lambda d: -d["ncc"])
    # dedupe offsets within 1 s
    wave_top = []
    for d in all_wave:
        if all( abs(d["offset_s"] - e["offset_s"]) > 1.0 or d["rate"] != e["rate"] for e in wave_top):
            wave_top.append(d)
        if len(wave_top) >= topn:
            break

    Ct = chroma(tb)
    Cc = chroma(cb)
    offs_c, vals_c = chroma_scan(Ct, Cc)
    chroma_top = []
    if len(vals_c):
        order = np.argsort(vals_c)[-topn:][::-1]
        for j in order:
            chroma_top.append({"offset_s": round(float(offs_c[j]), 3),
                               "chroma_cos": round(float(vals_c[j]), 4)})
        chroma_top.sort(key=lambda d: -d["chroma_cos"])

    verified = []
    for d in wave_top:
        ncc, at, rate = local_ncc(tb, c, d["offset_s"])
        verified.append({**d, "refined_ncc": round(ncc, 4), "refined_offset_s": None if at is None else round(at, 3),
                         "refined_rate": rate})
    verified.sort(key=lambda d: -d["refined_ncc"])
    return {
        "duration_s": round(len(candidate) / SR, 3),
        "query_duration_s": round(len(t) / SR, 3),
        "swapped": swapped,
        "wave_top": verified,
        "chroma_top": chroma_top,
        "wave_max": verified[0]["refined_ncc"] if verified else None,
        "chroma_max": chroma_top[0]["chroma_cos"] if chroma_top else None,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", required=True)
    ap.add_argument("--candidate", required=True)
    ap.add_argument("--json")
    ap.add_argument("--rates", default="0.96,0.98,1.0,1.02,1.04")
    args = ap.parse_args()
    rates = tuple(float(x) for x in args.rates.split(","))
    t, sr = read_wav(args.target)
    if sr != SR:
        t = resample_linear(t, sr, SR)
    c = decode(args.candidate)
    res = analyze(t, c, rates=rates)
    res["target"] = args.target
    res["candidate"] = args.candidate
    print(json.dumps(res, ensure_ascii=False, indent=2))
    if args.json:
        with open(args.json, "w") as f:
            json.dump(res, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
