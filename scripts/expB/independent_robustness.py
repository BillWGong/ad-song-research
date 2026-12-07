# Public reproduction copy for the ad-song research repository.
# Private absolute paths and proxy settings were removed; all paths are repository-relative.
# See ../README.md for the required directory layout and external data.
# -*- coding: utf-8 -*-
"""用无音色模板的独立转录构建第二套 MIDI，并渲染，检验结论是否依赖实验 A 的 acpiano 模板。"""
import json, sys, pathlib, subprocess, hashlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts/expB'))
from build_midi import build
from analyze_events import (decode, event_features, profile_rmse, attack_corr,
                            decay_rmse, phase_coh, waveform_ncc, EVENTS, PATCHES, SR)

EXP = ROOT / 'experiments/B'
MIDI = ROOT / 'experiments/MIDI/expB'
REN = EXP / 'renders'
RES = EXP / 'results'
PATCHES = ['acpiano', 'britepno', 'epiano1', 'epiano2', 'synpiano']
MODES = {'tim_dry': ['timidity', '-EFreverb=d'],
         'tim_rev32': ['timidity', '-EFreverb=G,32'],
         'tim_rev96': ['timidity', '-EFreverb=G,96'],
         'wm_dry': ['wildmidi'],
         'wm_rev': ['wildmidi', '-b']}
VELS = ['v90', 'vmap']


def make_midi():
    N = json.loads((RES / 'independent_notes_nnls.json').read_text())
    N = [n for n in N if 0.08 <= n['time'] <= 16.2]
    N.sort(key=lambda n: -n['onset_strength'])
    N = N[:153]
    # 强制把六个事件音放在实验 A 的时间点上（这些时间已被独立显著度法与黑八标注交叉确认）
    for ev in EVENTS:
        if not any(abs(n['time'] - ev['t']) < 0.09 and n['pitch'] == ev['pitch'] for n in N):
            N.append({'time': ev['t'], 'pitch': ev['pitch'], 'amplitude': 1.0,
                      'onset_strength': 1.0})
    for n in N:
        n['velocity'] = 90
    build(N, MIDI / 'full_indep_v90.mid')
    amax = max(n.get('activation', 0.3) for n in N)
    M = [dict(n, velocity=int(round(40 + 65 * min(1.0, n.get('activation', 0.3) / amax)))) for n in N]
    build(M, MIDI / 'full_indep_vmap.mid')
    meta = {'selected': len(N), 'source': 'independent_notes_nnls.json top onset_strength',
            'forced_events': [e['name'] for e in EVENTS]}
    (RES / 'independent_midi_meta.json').write_text(json.dumps(meta, indent=2))
    print(meta)


def render():
    recs = []
    for pat in PATCHES:
        cfg = EXP / 'cfg' / f'{pat}.cfg'
        for mode, args in MODES.items():
            for vel in VELS:
                out = REN / f'full_indep_{pat}_{mode}_{vel}.wav'
                if args[0] == 'timidity':
                    cmd = ['timidity', '-Ow', '-o', str(out), '-s', '48000', '--output-stereo',
                           *args[1:], '-c', str(cfg), str(MIDI / f'full_indep_{vel}.mid')]
                else:
                    cmd = ['wildmidi', '-o', str(out), '-r', '48000', *args[1:],
                           '-c', str(cfg), str(MIDI / f'full_indep_{vel}.mid')]
                p = subprocess.run(cmd, capture_output=True, text=True)
                recs.append({'patch': pat, 'mode': mode, 'velocity': vel, 'exit': p.returncode,
                             'path': out.name,
                             'sha256': hashlib.sha256(out.read_bytes()).hexdigest() if out.exists() else None})
                print(recs[-1], flush=True)
    (RES / 'render_matrix_indep.json').write_text(json.dumps(recs, indent=2))


def analyze():
    target = decode(ROOT / 'data_external/target/audio_material.mp3')
    tf = {ev['name']: event_features(target, ev['t'], ev['pitch']) for ev in EVENTS}
    cand = {}
    for pat in PATCHES:
        for mode in MODES:
            for vel in VELS:
                p = REN / f'full_indep_{pat}_{mode}_{vel}.wav'
                if not p.exists():
                    continue
                x = decode(p)
                for ev in EVENTS:
                    cand[(pat, mode, vel, ev['name'])] = event_features(x, ev['t'], ev['pitch'])
    metrics = ['profile', 'attack', 'decay', 'phase', 'wave']
    detail = {}
    ranks = {m: {p: [] for p in PATCHES} for m in metrics}
    for ev in EVENTS:
        detail[ev['name']] = {}
        for pat in PATCHES:
            vals = {m: [] for m in metrics}
            for mode in MODES:
                for vel in VELS:
                    cf = cand.get((pat, mode, vel, ev['name']))
                    if cf is None:
                        continue
                    vals['profile'].append(profile_rmse(tf[ev['name']], cf))
                    vals['attack'].append(-attack_corr(tf[ev['name']], cf))
                    vals['decay'].append(decay_rmse(tf[ev['name']], cf))
                    vals['phase'].append(-phase_coh(tf[ev['name']], cf))
                    vals['wave'].append(-waveform_ncc(tf[ev['name']], cf))
            detail[ev['name']][pat] = {m: (float(np.nanmin(vals[m])) if vals[m] else 9.0) for m in metrics}
        for m in metrics:
            order = sorted(PATCHES, key=lambda p: detail[ev['name']][p][m])
            for r, p in enumerate(order):
                ranks[m][p].append(r + 1)
    out = {'detail': detail,
           'mean_rank': {m: {p: float(np.mean(ranks[m][p])) for p in PATCHES} for m in metrics}}
    (RES / 'event_analysis_indep.json').write_text(json.dumps(out, ensure_ascii=False, indent=2))
    for ev in EVENTS:
        print(f"\n--- indep {ev['name']} ({ev['split']}) ---")
        for pat in PATCHES:
            d = detail[ev['name']][pat]
            print(f" {pat:9} profileRMSE={d['profile']:.2f} attackCorr={-d['attack']:.3f} "
                  f"decayRMSE={d['decay']:.3f} phaseCoh={-d['phase']:.3f} waveNCC={-d['wave']:.3f}")
    print('\nmean rank:')
    for m in metrics:
        print(m, {p: round(out['mean_rank'][m][p], 2) for p in PATCHES})


if __name__ == '__main__':
    import numpy as np
    make_midi()
    render()
    analyze()
