# Public reproduction copy for the ad-song research repository.
# Private absolute paths and proxy settings were removed; all paths are repository-relative.
# See ../README.md for the required directory layout and external data.
# -*- coding: utf-8 -*-
"""实验 C：统一参数比较。每个候选管线只允许一套全局设置（引擎/音色/混响/力度/MIDI），
   用同一套设置解释全部六个事件；禁止逐事件挑选最优。"""
import json, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts/expB'))
from analyze_events import (decode, event_features, profile_rmse, attack_corr, decay_rmse,
                            phase_coh, waveform_ncc, EVENTS, RES, REN)
OUT = ROOT / 'results/expC'
OUT.mkdir(parents=True, exist_ok=True)


def features_of(path):
    x = decode(path)
    return {e['name']: event_features(x, e['t'], e['pitch']) for e in EVENTS}


def score(feats, tf):
    pr = [profile_rmse(tf[e['name']], feats[e['name']]) for e in EVENTS]
    ac = [attack_corr(tf[e['name']], feats[e['name']]) for e in EVENTS]
    dc = [decay_rmse(tf[e['name']], feats[e['name']]) for e in EVENTS]
    ph = [phase_coh(tf[e['name']], feats[e['name']]) for e in EVENTS]
    wv = [waveform_ncc(tf[e['name']], feats[e['name']]) for e in EVENTS]
    return {'profile_per_event': [float(v) for v in pr],
            'profile_mean': float(np.mean(pr)),
            'profile_max': float(np.max(pr)),
            'attack_mean': float(np.nanmean(ac)),
            'decay_mean': float(np.nanmean(dc)),
            'phase_mean': float(np.nanmean(ph)),
            'wave_mean': float(np.nanmean(wv))}


def main():
    tgt = decode(ROOT / 'data_external/target/audio_material.mp3')
    tf = {e['name']: event_features(tgt, e['t'], e['pitch']) for e in EVENTS}
    rows = []
    # PAT / TiMidity / WildMIDI：实验 B 的渲染
    for pat in ['acpiano', 'britepno']:
        for mode in ['tim_dry', 'tim_rev32', 'tim_rev96', 'tim_lin', 'wm_dry', 'wm_rev']:
            for vel in ['v90', 'vmap']:
                p = REN / f'full_{pat}_{mode}_{vel}.wav'
                if not p.exists():
                    continue
                s = score(features_of(p), tf)
                rows.append(dict(family='PAT', setting=f'{pat}/{mode}/{vel}', **s))
    # PAT / TiMidity，独立转录 MIDI（与 SF2 的 i_* 使用同一 MIDI，便于同 MIDI 比较）
    for pat in ['acpiano', 'britepno']:
        for mode in ['tim_dry', 'tim_rev32', 'tim_rev96', 'wm_dry', 'wm_rev']:
            for vel in ['v90', 'vmap']:
                p = REN / f'full_indep_{pat}_{mode}_{vel}.wav'
                if not p.exists():
                    continue
                s = score(features_of(p), tf)
                rows.append(dict(family='PAT_indep', setting=f'{pat}/{mode}/{vel}', **s))
    # SF2 / FluidSynth
    for tag in ['a_v90', 'a_vmap', 'i_v90', 'i_vmap']:
        for fx in ['dry', 'rev', 'cho', 'revcho']:
            p = ROOT / 'experiments/C/renders' / f'fs_{tag}_{fx}.wav'
            if not p.exists():
                continue
            s = score(features_of(p), tf)
            rows.append(dict(family='SF2', setting=f'{tag}/{fx}', **s))
    for fam in ['PAT', 'PAT_indep', 'SF2']:
        rr = sorted([r for r in rows if r['family'] == fam], key=lambda x: x['profile_mean'])
        print(f'\n=== {fam} unified settings, ranked by mean profile RMSE ===')
        for r in rr[:10]:
            print(f" {r['setting']:28} mean={r['profile_mean']:.2f} max={r['profile_max']:.2f} "
                  f"attack={r['attack_mean']:.3f} wave={r['wave_mean']:.3f} "
                  f"decay={r['decay_mean']:.3f} phase={r['phase_mean']:.3f}")
    best = {fam: min([r for r in rows if r['family'] == fam], key=lambda x: x['profile_mean'])
            for fam in ['PAT', 'SF2']}
    print('\n=== best unified per family: per-event profile RMSE ===')
    for fam, r in best.items():
        print(fam, r['setting'], [round(v, 2) for v in r['profile_per_event']],
              'mean', round(r['profile_mean'], 2))
    (OUT / 'unified_compare.json').write_text(json.dumps({'rows': rows, 'best': best},
                                                        ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
