# Public reproduction copy for the ad-song research repository.
# Private absolute paths and proxy settings were removed; all paths are repository-relative.
# See ../README.md for the required directory layout and external data.
# -*- coding: utf-8 -*-
"""实验 C 交叉检验：同一个 eawpats.sf2 分别用 TiMidity++ 与 FluidSynth 渲染，
   分离“引擎差异”与“SF2 转换/包络差异”。
   渲染 dry / Freeverb G,32 / G,96，并用实验 B 的六事件指标评分。
   输出 results/expC/tim_sf2_compare.json。"""
import json, subprocess, pathlib, sys
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
EXP = ROOT / 'experiments/C'
SF2 = ROOT / 'data_external/eawpats/eawpats.sf2'
MIDI = ROOT / 'experiments/MIDI/expB/full_v90.mid'
OUT = EXP / 'renders'
LOG = EXP / 'logs'
RES = EXP / 'results'
sys.path.insert(0, str(ROOT / 'scripts/expB'))
from analyze_events import (decode, event_features, profile_rmse, attack_corr,
                            decay_rmse, phase_coh, waveform_ncc, EVENTS)  # noqa: E402

MODES = {'tim_sf2_dry': 'd', 'tim_sf2_rev32': 'G,32',
         'tim_sf2_rev40': 'G,40', 'tim_sf2_rev96': 'G,96'}


def render():
    for tag, fx in MODES.items():
        out = OUT / f'{tag}.wav'
        cmd = ['timidity', '-Ow', '-o', str(out), '-s', '48000', '--output-stereo',
               f'-EFreverb={fx}', '-x', f'soundfont {SF2}', str(MIDI)]
        p = subprocess.run(cmd, capture_output=True, text=True)
        (LOG / f'{tag}.log').write_text('$ ' + ' '.join(cmd) + f'\nexit={p.returncode}\n'
                                        f'---stdout---\n{p.stdout}\n---stderr---\n{p.stderr}\n')
        print(tag, p.returncode, out.stat().st_size if out.exists() else 0,
              (p.stderr or '')[:200])


def score(path, tf):
    feats = {e['name']: event_features(decode(path), e['t'], e['pitch']) for e in EVENTS}
    pr = [profile_rmse(tf[e['name']], feats[e['name']]) for e in EVENTS]
    ac = [attack_corr(tf[e['name']], feats[e['name']]) for e in EVENTS]
    dc = [decay_rmse(tf[e['name']], feats[e['name']]) for e in EVENTS]
    ph = [phase_coh(tf[e['name']], feats[e['name']]) for e in EVENTS]
    wv = [waveform_ncc(tf[e['name']], feats[e['name']]) for e in EVENTS]
    return {'profile_per_event': [float(v) for v in pr],
            'profile_mean': float(np.mean(pr)), 'profile_max': float(np.max(pr)),
            'attack_mean': float(np.nanmean(ac)), 'decay_mean': float(np.nanmean(dc)),
            'phase_mean': float(np.nanmean(ph)), 'wave_mean': float(np.nanmean(wv))}


def main():
    render()
    tgt = decode(ROOT / 'data_external/target/audio_material.mp3')
    tf = {e['name']: event_features(tgt, e['t'], e['pitch']) for e in EVENTS}
    rows = []
    for tag in MODES:
        p = OUT / f'{tag}.wav'
        if p.exists() and p.stat().st_size > 1000:
            rows.append({'setting': tag, **score(p, tf)})
    print(json.dumps(rows, ensure_ascii=False, indent=2))
    (RES / 'tim_sf2_compare.json').write_text(json.dumps(rows, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
