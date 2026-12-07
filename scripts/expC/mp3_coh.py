# Public reproduction copy for the ad-song research repository.
# Private absolute paths and proxy settings were removed; all paths are repository-relative.
# See ../README.md for the required directory layout and external data.
# -*- coding: utf-8 -*-
"""MP3 128k 对立体声统计的影响（有限对照）：
   同一渲染在 WAV 与 MP3 128k→48k 后的 side/mid、L/R 相关、四频段相干性。
   用于判断目标较低的相干性（0.944–0.969）是否可由编码解释。
   输出 results/expC/mp3_coh.json。"""
import json, subprocess, pathlib
import numpy as np
from scipy.signal import welch, csd

ROOT = pathlib.Path(__file__).resolve().parents[2]
REN = ROOT / 'experiments/C/renders'
TMP = ROOT / 'experiments/C/tmp'
RES = ROOT / 'results/expC'
TMP.mkdir(parents=True, exist_ok=True)
SR = 48000
BANDS = [(50, 200), (200, 800), (800, 2500), (2500, 6000)]


def decode(path, dur=16.0):
    cmd = ['ffmpeg', '-v', 'error', '-i', str(path), '-t', str(dur), '-f', 'f32le',
           '-ar', str(SR), '-ac', '2', '-']
    raw = subprocess.check_output(cmd)
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64).reshape(-1, 2)


def metrics(x):
    mid = (x[:, 0] + x[:, 1]) / 2
    side = (x[:, 0] - x[:, 1]) / 2
    f, Pxx = welch(x[:, 0], SR, nperseg=8192)
    _, Pyy = welch(x[:, 1], SR, nperseg=8192)
    _, Pxy = csd(x[:, 0], x[:, 1], SR, nperseg=8192)
    coh = np.abs(Pxy) ** 2 / (Pxx * Pyy + 1e-30)
    return {'side_mid': float(np.sqrt(np.mean(side ** 2)) / (np.sqrt(np.mean(mid ** 2)) + 1e-15)),
            'lr_corr': float(np.corrcoef(x[:, 0], x[:, 1])[0, 1]),
            'band_coh': [float(coh[(f >= lo) & (f < hi)].mean()) for lo, hi in BANDS]}


def main():
    rows = {}
    for name in ['tim_sf2_dry', 'tim_sf2_rev32', 'fs_a_v90_rev', 'fs_revscan_L0.50_W0.8']:
        wav = REN / f'{name}.wav'
        if not wav.exists():
            continue
        mp3 = TMP / f'{name}_128.mp3'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(wav), '-t', '18',
                        '-c:a', 'libmp3lame', '-b:a', '128k', str(mp3)], check=True)
        rows[name] = {'wav': metrics(decode(wav)), 'mp3': metrics(decode(mp3))}
        print(name, json.dumps(rows[name], ensure_ascii=False), flush=True)
    (RES / 'mp3_coh.json').write_text(json.dumps(rows, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
