# Public reproduction copy for the ad-song research repository.
# Private absolute paths and proxy settings were removed; all paths are repository-relative.
# See ../README.md for the required directory layout and external data.
# -*- coding: utf-8 -*-
"""实验 C 第 6 条：利用实验 B 已生成的 TiMidity Freeverb 扫描（G,8…72），
   计算 WAV 与 MP3 128k 后的 side/mid、L/R 相关、四频段相干性；
   找出最接近目标全局立体声统计的一套全局设置，并做六事件评分。
   不重新渲染音频，只做编码与测量。输出 results/expC/tim_reverb_scan.json。"""
import json, subprocess, pathlib, sys
import numpy as np
from scipy.signal import welch, csd

ROOT = pathlib.Path(__file__).resolve().parents[2]
REN = ROOT / 'experiments/B/renders'
TMP = ROOT / 'experiments/C/tmp'
RES = ROOT / 'results/expC'
SR = 48000
BANDS = [(50, 200), (200, 800), (800, 2500), (2500, 6000)]
TARGET_SM = 0.0894
TARGET_COH = [0.969, 0.973, 0.960, 0.944]
sys.path.insert(0, str(ROOT / 'scripts/expB'))
from analyze_events import (decode, event_features, profile_rmse, attack_corr,
                            decay_rmse, phase_coh, waveform_ncc, EVENTS)  # noqa: E402


def decode_stereo(path, dur=16.0):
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


def score(path, tf):
    feats = {e['name']: event_features(decode(path), e['t'], e['pitch']) for e in EVENTS}
    pr = [profile_rmse(tf[e['name']], feats[e['name']]) for e in EVENTS]
    ac = [attack_corr(tf[e['name']], feats[e['name']]) for e in EVENTS]
    dc = [decay_rmse(tf[e['name']], feats[e['name']]) for e in EVENTS]
    ph = [phase_coh(tf[e['name']], feats[e['name']]) for e in EVENTS]
    wv = [waveform_ncc(tf[e['name']], feats[e['name']]) for e in EVENTS]
    return {'profile_per_event': [float(v) for v in pr], 'profile_mean': float(np.mean(pr)),
            'profile_max': float(np.max(pr)), 'attack_mean': float(np.nanmean(ac)),
            'decay_mean': float(np.nanmean(dc)), 'phase_mean': float(np.nanmean(ph)),
            'wave_mean': float(np.nanmean(wv))}


def main():
    rows = []
    for n in [8, 16, 24, 32, 40, 48, 56, 64, 72]:
        wav = REN / f'revscan_{n}.wav'
        mp3 = TMP / f'revscan_{n}_128.mp3'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(wav), '-t', '18',
                        '-c:a', 'libmp3lame', '-b:a', '128k', str(mp3)], check=True)
        mw = metrics(decode_stereo(wav))
        mm = metrics(decode_stereo(mp3))
        dist = abs(mm['side_mid'] - TARGET_SM) / TARGET_SM + float(
            np.mean(np.abs(np.array(mm['band_coh']) - TARGET_COH)))
        rows.append({'G': n, 'wav': mw, 'mp3': mm, 'dist_mp3': dist})
        print(f"G,{n} wav sm={mw['side_mid']:.4f} coh={[round(c,3) for c in mw['band_coh']]} "
              f"| mp3 sm={mm['side_mid']:.4f} coh={[round(c,3) for c in mm['band_coh']]} dist={dist:.4f}", flush=True)
    best = min(rows, key=lambda r: r['dist_mp3'])
    tgt = decode(ROOT / 'data_external/target/audio_material.mp3')
    tf = {e['name']: event_features(tgt, e['t'], e['pitch']) for e in EVENTS}
    best['score_wav'] = score(REN / f"revscan_{best['G']}.wav", tf)
    print('BEST', json.dumps(best, ensure_ascii=False))
    (RES / 'tim_reverb_scan.json').write_text(json.dumps(
        {'target_side_mid': TARGET_SM, 'target_band_coh': TARGET_COH,
         'rows': rows, 'best': best}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
