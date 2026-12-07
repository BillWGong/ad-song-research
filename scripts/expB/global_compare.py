# Public reproduction copy for the ad-song research repository.
# Private absolute paths and proxy settings were removed; all paths are repository-relative.
# See ../README.md for the required directory layout and external data.
# -*- coding: utf-8 -*-
"""全局管线比较：频段平衡、频谱质心、side/mid、整曲衰减；TiMidity vs WildMIDI。"""
import json, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts/expB'))
from analyze_events import load_stereo, global_features, decode, event_features, profile_rmse, EVENTS, PATCHES, SR, RES, REN

MODES = ['tim_dry', 'tim_rev32', 'tim_rev96', 'tim_lin', 'wm_dry', 'wm_rev']
VELS = ['v90', 'vmap']


def main():
    tgt = global_features(load_stereo(ROOT / 'data_external/target/audio_material.mp3'))
    rows = []
    for pref in ['full', 'full_indep']:
        for pat in PATCHES:
            for mode in MODES:
                for vel in VELS:
                    p = REN / f'{pref}_{pat}_{mode}_{vel}.wav'
                    if not p.exists():
                        continue
                    g = global_features(load_stereo(p))
                    d_band = float(np.abs(np.array(g['band_energy']) - np.array(tgt['band_energy'])).sum())
                    d_cen = abs(g['centroid'] - tgt['centroid'])
                    d_sm = abs(g['side_mid'] - tgt['side_mid'])
                    rows.append({'prefix': pref, 'patch': pat, 'mode': mode, 'velocity': vel,
                                 'band_energy': g['band_energy'], 'centroid': g['centroid'],
                                 'side_mid': g['side_mid'], 'decay_slope': g['decay_slope'],
                                 'd_band': d_band, 'd_centroid': d_cen, 'd_side_mid': d_sm,
                                 'total_shape': d_band + d_cen / 500 + d_sm})
    out = {'target': tgt, 'rows': rows}
    (RES / 'global_compare.json').write_text(json.dumps(out, ensure_ascii=False, indent=2))
    print('target', {k: (round(v, 4) if isinstance(v, float) else [round(z, 4) for z in v]) for k, v in tgt.items()})
    print('\nTop 15 by band+centroid+side/mid:')
    for r in sorted(rows, key=lambda x: x['total_shape'])[:15]:
        print(f"{r['prefix']:10} {r['patch']:9} {r['mode']:10} {r['velocity']:4} "
              f"dband={r['d_band']:.3f} dcen={r['d_centroid']:.1f} dsm={r['d_side_mid']:.4f} "
              f"sm={r['side_mid']:.4f} cen={r['centroid']:.1f}")
    print('\nPer patch best (A MIDI):')
    for pat in PATCHES:
        rr = [r for r in rows if r['prefix'] == 'full' and r['patch'] == pat]
        if rr:
            b = min(rr, key=lambda x: x['total_shape'])
            print(pat, b['mode'], b['velocity'], 'dband', round(b['d_band'], 3),
                  'dcen', round(b['d_centroid'], 1), 'dsm', round(b['d_side_mid'], 4))


if __name__ == '__main__':
    main()
