# Public reproduction copy for the ad-song research repository.
# Private absolute paths and proxy settings were removed; all paths are repository-relative.
# See ../README.md for the required directory layout and external data.
# -*- coding: utf-8 -*-
"""实验 C 第 6 条：FluidSynth 混响参数有限扫描（4 level × 3 width）。
   目的：检验是否存在一套全局混响设置，同时接近目标的 side/mid≈0.0894
   与四频段 L/R 相干性；并对最接近的设置做与统一比较相同的六事件评分。
   输出 results/expC/revscan.json。"""
import json, subprocess, pathlib, sys
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
EXP = ROOT / 'experiments/C'
SF2 = ROOT / 'data_external/eawpats/eawpats.sf2'
MIDI = ROOT / 'experiments/MIDI/expC/full_v90_cc91.mid'
OUT = EXP / 'renders'
LOG = EXP / 'logs'
RES = EXP / 'results'
sys.path.insert(0, str(ROOT / 'scripts/expB'))
from analyze_events import decode, event_features, EVENTS  # noqa: E402

LEVELS = [0.40, 0.50, 0.60, 0.70]
WIDTHS = [0.2, 0.5, 0.8]
TARGET_SM = 0.0894
TARGET_COH = [0.969, 0.973, 0.960, 0.944]
BANDS = [(50, 200), (200, 800), (800, 2500), (2500, 6000)]
SR = 48000


def decode_stereo(path):
    cmd = ['ffmpeg', '-v', 'error', '-i', str(path), '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-']
    raw = subprocess.check_output(cmd)
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64).reshape(-1, 2)


def side_mid(x):
    mid = (x[:, 0] + x[:, 1]) / 2
    side = (x[:, 0] - x[:, 1]) / 2
    return float(np.sqrt(np.mean(side ** 2)) / (np.sqrt(np.mean(mid ** 2)) + 1e-15))


def band_coh(x):
    from scipy.signal import welch, csd
    l, r = x[:, 0], x[:, 1]
    f, Pxx = welch(l, SR, nperseg=8192)
    _, Pyy = welch(r, SR, nperseg=8192)
    _, Pxy = csd(l, r, SR, nperseg=8192)
    coh = np.abs(Pxy) ** 2 / (Pxx * Pyy + 1e-30)
    return [float(coh[(f >= lo) & (f < hi)].mean()) for lo, hi in BANDS]


def score(path):
    tgt = decode(ROOT / 'data_external/target/audio_material.mp3')
    tf = {e['name']: event_features(tgt, e['t'], e['pitch']) for e in EVENTS}
    feats = {e['name']: event_features(decode(path), e['t'], e['pitch']) for e in EVENTS}
    from analyze_events import profile_rmse, attack_corr
    pr = [profile_rmse(tf[e['name']], feats[e['name']]) for e in EVENTS]
    ac = [attack_corr(tf[e['name']], feats[e['name']]) for e in EVENTS]
    return {'profile_per_event': [float(v) for v in pr],
            'profile_mean': float(np.mean(pr)),
            'profile_max': float(np.max(pr)),
            'attack_mean': float(np.nanmean(ac))}


def main():
    rows = []
    for lv in LEVELS:
        for wd in WIDTHS:
            out = OUT / f'fs_revscan_L{lv:.2f}_W{wd:.1f}.wav'
            cmd = ['fluidsynth', '-ni', '-F', str(out), '-T', 'wav', '-r', '48000', '-g', '1.0',
                   '-o', 'synth.reverb.active=1', '-o', 'synth.chorus.active=0',
                   '-o', f'synth.reverb.level={lv}', '-o', f'synth.reverb.width={wd}',
                   str(SF2), str(MIDI)]
            p = subprocess.run(cmd, capture_output=True, text=True)
            (LOG / f'fs_revscan_L{lv:.2f}_W{wd:.1f}.log').write_text(
                '$ ' + ' '.join(cmd) + f'\nexit={p.returncode}\n---stderr---\n{p.stderr}\n')
            x = decode_stereo(out)
            x16 = x[:int(16 * SR)]
            sm = side_mid(x)
            coh = band_coh(x16)
            dist = abs(sm - TARGET_SM) / TARGET_SM + float(np.mean(np.abs(np.array(coh) - TARGET_COH)))
            rows.append({'level': lv, 'width': wd, 'file': out.name,
                         'side_mid': sm, 'band_coh': coh, 'dist': dist,
                         'sha256': __import__('hashlib').sha256(out.read_bytes()).hexdigest()})
            print(f'L={lv:.2f} W={wd:.1f} sm={sm:.4f} coh={[round(c,3) for c in coh]} dist={dist:.4f}', flush=True)
    best = min(rows, key=lambda r: r['dist'])
    best['score'] = score(OUT / best['file'])
    print('BEST', json.dumps(best, ensure_ascii=False))
    (RES / 'revscan.json').write_text(json.dumps({'target_side_mid': TARGET_SM,
                                                 'target_band_coh': TARGET_COH,
                                                 'rows': rows, 'best': best},
                                                ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
