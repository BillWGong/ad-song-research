# Public reproduction copy for the ad-song research repository.
# Private absolute paths and proxy settings were removed; all paths are repository-relative.
# See ../README.md for the required directory layout and external data.
# -*- coding: utf-8 -*-
"""实验 C 第 6 条补充：用 10.7 ms 因果 FIR 从 M=(L+R)/2 预测 S=(L-R)/2。
   - 若 S 可由短 FIR 高精度预测，则更像“短时立体声处理/延时/梳状”；
   - 若预测精度低，则 S 含较长混响或独立去相关成分。
   同时给出 L/R 互相关的峰值滞后。输出 results/expC/stereo_predictability.json。"""
import json, subprocess, pathlib
import numpy as np
from scipy.linalg import solve_toeplitz
from scipy.signal import fftconvolve

ROOT = pathlib.Path(__file__).resolve().parents[2]
REN = ROOT / 'experiments/C/renders'
OUT = ROOT / 'results/expC'
SR = 48000
P = 512  # 10.67 ms


def decode_stereo(path, dur=16.0):
    cmd = ['ffmpeg', '-v', 'error', '-i', str(path), '-t', str(dur), '-f', 'f32le',
           '-ar', str(SR), '-ac', '2', '-']
    raw = subprocess.check_output(cmd)
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64).reshape(-1, 2)


def fir_r2(m, s, p=P):
    m = m - m.mean()
    s = s - s.mean()
    n = len(m)
    ac = fftconvolve(m, m[::-1], mode='full')[n - 1:n - 1 + p]
    cc = fftconvolve(s, m[::-1], mode='full')[n - 1:n - 1 + p]
    h = solve_toeplitz(ac, cc)
    sh = np.convolve(m, h)[:n]
    r2 = 1 - np.sum((s - sh) ** 2) / (np.sum(s ** 2) + 1e-30)
    peak = int(np.argmax(np.abs(h)))
    return {'r2': float(r2), 'peak_tap': peak, 'peak_ms': peak / SR * 1000,
            'peak_gain': float(h[peak]), 'h_norm': float(np.sqrt(np.sum(h ** 2)))}


def xcorr_lag(x, max_ms=5):
    l = x[:, 0] - x[:, 0].mean()
    r = x[:, 1] - x[:, 1].mean()
    n = len(l)
    c = fftconvolve(l, r[::-1], mode='full') / (np.linalg.norm(l) * np.linalg.norm(r) + 1e-30)
    lags = np.arange(-n + 1, n)
    m = np.abs(lags) <= int(max_ms / 1000 * SR)
    j = np.argmax(c[m])
    return {'lag_ms': float(lags[m][j] / SR * 1000), 'ncc': float(c[m][j]),
            'ncc_at_0': float(c[n - 1])}


def analyse(x, label):
    m = (x[:, 0] + x[:, 1]) / 2
    s = (x[:, 0] - x[:, 1]) / 2
    rec = {'label': label,
           'side_mid': float(np.sqrt(np.mean(s ** 2)) / (np.sqrt(np.mean(m ** 2)) + 1e-15)),
           'fir': fir_r2(m, s),
           'xcorr': xcorr_lag(x)}
    print(label, json.dumps(rec, ensure_ascii=False), flush=True)
    return rec


def main():
    # 合成校验：S = 0.1 * M 延迟 3 ms
    rng = np.random.default_rng(0)
    m = rng.standard_normal(SR * 4)
    d = int(0.003 * SR)
    s = 0.1 * np.concatenate([np.zeros(d), m[:-d]])
    print('SYNTH', json.dumps(fir_r2(m, s), ensure_ascii=False))

    recs = []
    recs.append(analyse(decode_stereo(ROOT / 'data_external/target/target48.wav'), 'target'))
    for n in ['fs_a_v90_dry', 'fs_a_v90_rev', 'fs_a_v90_cho',
              'fs_revscan_L0.50_W0.8']:
        recs.append(analyse(decode_stereo(REN / f'{n}.wav'), n))
    # Haas 对照：源 dry，R = L + 0.18 * delay(L, 3 ms)
    src = decode_stereo(REN / 'fs_a_v90_dry.wav')
    d = int(0.003 * SR)
    rd = np.roll(src[:, 0], d)
    rd[:d] = 0
    haas = np.stack([src[:, 0], src[:, 0] + 0.18 * rd], axis=1)
    recs.append(analyse(haas, 'haas_3ms_g0.18'))

    (OUT / 'stereo_predictability.json').write_text(json.dumps(recs, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
