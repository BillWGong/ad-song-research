# Public reproduction copy for the ad-song research repository.
# Private absolute paths and proxy settings were removed; all paths are repository-relative.
# See ../README.md for the required directory layout and external data.
# -*- coding: utf-8 -*-
"""引擎假说：同一音色在 TiMidity++ 与 WildMIDI 下的可分辨度，以及目标更接近哪一个。"""
import json, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts/expB'))
from analyze_events import (decode, event_features, profile_rmse, attack_corr, decay_rmse,
                            phase_coh, EVENTS, SR, RES, REN)

PATCHES = ['acpiano', 'britepno']
MODES = ['tim_dry', 'tim_rev32', 'tim_rev96', 'tim_lin', 'wm_dry', 'wm_rev']
VELS = ['v90', 'vmap']


def main():
    target = decode(ROOT / 'data_external/target/audio_material.mp3')
    tf = {ev['name']: event_features(target, ev['t'], ev['pitch']) for ev in EVENTS}
    feats = {}
    for pat in PATCHES:
        for mode in MODES:
            for vel in VELS:
                p = REN / f'full_{pat}_{mode}_{vel}.wav'
                if not p.exists():
                    continue
                x = decode(p)
                feats[(pat, mode, vel)] = {ev['name']: event_features(x, ev['t'], ev['pitch']) for ev in EVENTS}
    rows = []
    for pat in PATCHES:
        for mode in MODES:
            for vel in VELS:
                if (pat, mode, vel) not in feats:
                    continue
                pr = [profile_rmse(tf[e['name']], feats[(pat, mode, vel)][e['name']]) for e in EVENTS]
                ac = [attack_corr(tf[e['name']], feats[(pat, mode, vel)][e['name']]) for e in EVENTS]
                dc = [decay_rmse(tf[e['name']], feats[(pat, mode, vel)][e['name']]) for e in EVENTS]
                ph = [phase_coh(tf[e['name']], feats[(pat, mode, vel)][e['name']]) for e in EVENTS]
                rows.append({'patch': pat, 'mode': mode, 'velocity': vel,
                             'profile_mean': float(np.mean(pr)), 'attack_mean': float(np.nanmean(ac)),
                             'decay_mean': float(np.mean(dc)), 'phase_mean': float(np.nanmean(ph))})
    # 引擎间差异（同音色/同力度，tim_dry vs wm_dry）
    inter = []
    for pat in PATCHES:
        for vel in VELS:
            a = feats.get((pat, 'tim_dry', vel))
            b = feats.get((pat, 'wm_dry', vel))
            if not a or not b:
                continue
            for e in EVENTS:
                inter.append({'patch': pat, 'velocity': vel, 'event': e['name'],
                              'profile_rmse': profile_rmse(a[e['name']], b[e['name']]),
                              'attack_corr': attack_corr(a[e['name']], b[e['name']]),
                              'decay_rmse': decay_rmse(a[e['name']], b[e['name']]),
                              'phase_coh': phase_coh(a[e['name']], b[e['name']])})
    out = {'rows': rows, 'inter_engine': inter}
    (RES / 'engine_compare.json').write_text(json.dumps(out, ensure_ascii=False, indent=2))
    print('target-relative, mean over 6 events:')
    for r in sorted(rows, key=lambda x: (x['patch'], x['profile_mean'])):
        print(f"{r['patch']:9} {r['mode']:10} {r['velocity']:4} "
              f"profile={r['profile_mean']:5.2f}dB attack={r['attack_mean']:.3f} "
              f"decay={r['decay_mean']:.3f} phase={r['phase_mean']:.3f}")
    print('\ninter-engine (tim_dry vs wm_dry), mean:')
    for pat in PATCHES:
        rr = [x for x in inter if x['patch'] == pat]
        print(pat, 'profile', round(float(np.mean([x['profile_rmse'] for x in rr])), 3),
              'attack_corr', round(float(np.mean([x['attack_corr'] for x in rr])), 3),
              'decay', round(float(np.mean([x['decay_rmse'] for x in rr])), 3),
              'phase', round(float(np.mean([x['phase_coh'] for x in rr])), 3))
    print('\nbest per engine for acpiano:')
    for eng in ['tim', 'wm']:
        rr = [x for x in rows if x['patch'] == 'acpiano' and x['mode'].startswith(eng)]
        b = min(rr, key=lambda x: x['profile_mean'])
        print(eng, b)


if __name__ == '__main__':
    main()
