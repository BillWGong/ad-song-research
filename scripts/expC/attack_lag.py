# Public reproduction copy for the ad-song research repository.
# Private absolute paths and proxy settings were removed; all paths are repository-relative.
# See ../README.md for the required directory layout and external data.
# -*- coding: utf-8 -*-
"""起音诊断：H1–H4 归一化包络在 ±32 ms 内的最佳相关与滞后。
   用于判断 FluidSynth 的低起音相关是“形状不同”还是“起音时延不同”。
   输出 results/expC/attack_lag.json。"""
import json, pathlib, sys
import numpy as np
from scipy.signal import stft

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts/expB'))
from analyze_events import decode, hz, EVENTS, SR  # noqa: E402


def attack_env(x, t0, pitch):
    f0 = hz(pitch)
    pre = 0.05
    s = max(0, int((t0 - pre) * SR))
    seg = x[s:s + int((pre + 0.20) * SR)]
    nfft, hop = 8192, 256
    _, tt, Z = stft(seg, SR, nperseg=nfft, noverlap=nfft - hop, boundary='zeros')
    freqs = np.fft.rfftfreq(nfft, 1 / SR)
    tt = tt - pre
    mag = np.abs(Z)
    rows = []
    for k in range(1, 5):
        fk = k * f0
        bw = max(8.0, fk * 0.0025)
        lo = np.searchsorted(freqs, fk - bw)
        hi = np.searchsorted(freqs, fk + bw)
        idx = lo + np.argmax(mag[lo:hi], axis=0)
        rows.append(mag[idx, np.arange(mag.shape[1])])
    a = np.array(rows)
    m = (tt >= -0.01) & (tt <= 0.15)
    a = a[:, m]
    a = a / (a.max(axis=1, keepdims=True) + 1e-12)
    return a.ravel(), tt[m]


def best_lag(a, ta, b, tb, max_frames=20):
    # 同一时间网格（来自相同 STFT 参数）
    if len(a) != len(b):
        n = min(len(a), len(b))
        a, b = a[:n], b[:n]
        ta, tb = ta[:n], tb[:n]
    assert np.allclose(ta, tb, atol=1e-9)
    best = (-2, 0)
    for lag in range(-max_frames, max_frames + 1):
        if lag < 0:
            x, y = a[-lag:], b[:len(b) + lag]
        elif lag > 0:
            x, y = a[:len(a) - lag], b[lag:]
        else:
            x, y = a, b
        c = float(np.corrcoef(x, y)[0, 1])
        if c > best[0]:
            best = (c, lag)
    return {'corr': best[0], 'lag_frames': best[1], 'lag_ms': best[1] * 256 / SR * 1000}


def main():
    tgt = decode(ROOT / 'data_external/target/audio_material.mp3')
    renders = {
        'pat_tim_dry': ROOT / 'experiments/B/renders/full_acpiano_tim_dry_v90.wav',
        'fs_dry': ROOT / 'experiments/C/renders/fs_a_v90_dry.wav',
        'tim_sf2_dry': ROOT / 'experiments/C/renders/tim_sf2_dry.wav',
        'tim_sf2_rev32': ROOT / 'experiments/C/renders/tim_sf2_rev32.wav',
    }
    out = {}
    for name, p in renders.items():
        x = decode(p)
        rows = []
        for e in EVENTS:
            a, ta = attack_env(tgt, e['t'], e['pitch'])
            b, tb = attack_env(x, e['t'], e['pitch'])
            r = best_lag(a, ta, b, tb)
            r['event'] = e['name']
            r['corr_zero'] = float(np.corrcoef(a, b)[0, 1])
            for lab, env in [('target', a), ('render', b)]:
                n = len(env) // 4
                m = env.reshape(4, n).mean(axis=0)
                r[f'{lab}_peak_ms'] = float(ta[np.argmax(m)] * 1000)
            rows.append(r)
        out[name] = {'events': rows,
                     'corr_mean': float(np.mean([r['corr'] for r in rows])),
                     'lag_mean_ms': float(np.mean([r['lag_ms'] for r in rows]))}
        print(name, json.dumps(out[name], ensure_ascii=False))
    (ROOT / 'results/expC/attack_lag.json').write_text(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
