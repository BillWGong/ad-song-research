#!/usr/bin/env python3
"""Experiment H Task 1: high-resolution sample-template NNLS transcription.

The old Experiment A activation matrix used a 4096-point STFT at 11.025 kHz
(372 ms window).  That is enough for pitch identification but smears onsets.
Here the same EAWPATS acpiano samples are resampled to 48 kHz and analysed
with a 4096-point STFT (85 ms window, 2.67 ms hop).  Templates are built with
the same weighting as the old run so results remain comparable.

Outputs (results/expH):
  activation_hi.npz   activation[53, frames], times[frames]
  templates_hi.npz    templates[bins, 53] plus metadata
Usage:
  PYTHONPATH=<audio_libs> python3 experiments/H/transcribe_v2.py \
      --pat <acpiano.pat> --audio <target_mono48.wav> [--max-frames N]
"""
import argparse
import pathlib
import struct
import zipfile

import numpy as np
from scipy.io import wavfile
from scipy.optimize import nnls
from scipy.signal import stft


def read_pat(path):
    """Return [(rate, lo_hz, hi_hz, root_hz, samples_float)] for acpiano.pat."""
    if path.suffix.lower() == ".zip":
        with zipfile.ZipFile(path) as z:
            raw = z.read("acpiano.pat")
    else:
        raw = path.read_bytes()
    samples = []
    off = 239
    for _ in range(10):
        h = raw[off:off + 96]
        size = struct.unpack_from("<I", h, 8)[0]
        rate, lo, hi, root = struct.unpack_from("<HIII", h, 20)
        v = np.frombuffer(raw[off + 96:off + 96 + size], dtype="<i2").astype(float) / 32768.0
        samples.append((rate, lo / 1000.0, hi / 1000.0, root / 1000.0, v))
        off += 96 + size
    return samples


def build_templates(samples, sr=48000, nfft=4096, hop=128, keys=range(36, 89)):
    freq = np.fft.rfftfreq(nfft, 1 / sr)
    band = (freq >= 65) & (freq < 3500)
    columns = []
    for key in keys:
        hz = 440.0 * 2 ** ((key - 69) / 12)
        rate, lo, hi, root, v = next((s for s in samples if s[1] <= hz <= s[2]), samples[-1])
        ratio = (rate / sr) * (hz / root)
        wave = np.interp(np.arange(0, min(len(v), int(0.3 * rate)), ratio),
                         np.arange(len(v)), v)
        wave = np.pad(wave, (0, max(0, nfft - len(wave))))
        _, _, z = stft(wave, sr, nperseg=nfft, noverlap=nfft - hop, boundary="zeros")
        spec = np.mean(np.abs(z[:, 1:40]), axis=1)  # roughly 3-105 ms
        columns.append(spec[band])
    T = np.array(columns).T
    weight = 1.0 / np.maximum(np.mean(T, axis=1), 1e-5) ** 0.55
    T = T * weight[:, None]
    T /= np.linalg.norm(T, axis=0)
    return T, freq[band], weight


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pat", required=True)
    ap.add_argument("--audio", required=True)
    ap.add_argument("--out", default="results/expH")
    ap.add_argument("--max-frames", type=int, default=0)
    args = ap.parse_args()

    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    sr, x = wavfile.read(args.audio)
    x = x.astype(float)
    if np.abs(x).max() > 1.5:
        x /= 32768.0
    if x.ndim > 1:
        x = x.mean(axis=1)
    assert sr == 48000, sr

    samples = read_pat(pathlib.Path(args.pat))
    T, freqs, _ = build_templates(samples)
    nfft, hop = 4096, 128
    f, times, z = stft(x, sr, nperseg=nfft, noverlap=nfft - hop, boundary="zeros")
    band = (f >= 65) & (f < 3500)
    # same weighting as templates; recompute from target band means
    raw = np.abs(z)[band]
    weight = 1.0 / np.maximum(np.mean(raw, axis=1), 1e-5) ** 0.55
    V = raw * weight[:, None]

    n = V.shape[1] if not args.max_frames else min(args.max_frames, V.shape[1])
    A = np.zeros((53, n))
    resid = np.zeros(n)
    for i in range(n):
        a, e = nnls(T, V[:, i], maxiter=1000)
        A[:, i] = a
        resid[i] = e / (np.linalg.norm(V[:, i]) + 1e-9)
    np.savez_compressed(out / "activation_hi.npz", activation=A, times=times[:n],
                        residual=resid, freqs=freqs)
    np.savez_compressed(out / "templates_hi.npz", templates=T, freqs=freqs)
    print("frames", n, "median residual", float(np.median(resid)))
    print("peak activations", [(k + 36, round(float(A[k].max()), 3))
                                for k in np.argsort(A.max(axis=1))[-12:]])


if __name__ == "__main__":
    main()
