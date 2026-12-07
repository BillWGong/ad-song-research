# Public reproduction copy for the ad-song research repository.
# Private absolute paths and proxy settings were removed; all paths are repository-relative.
# See ../README.md for the required directory layout and external data.
# -*- coding: utf-8 -*-
"""阳性/阴性对照：把已知音色的整曲渲染经过 MP3 128k、44.1k 重采样、混响退化，
   再用与目标完全相同的事件特征/排名流程识别，检查能否正确找回源音色。"""
import json, sys, pathlib, subprocess, tempfile
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts/expB'))
from analyze_events import (decode, event_features, profile_rmse, attack_corr,
                            decay_rmse, phase_coh, waveform_ncc, EVENTS, PATCHES,
                            MODES, VELS, REN, RES, SR)

METRICS = ['profile', 'attack', 'decay', 'phase', 'wave']


def build_candidates():
    cand = {}
    for pat in PATCHES:
        for mode in MODES:
            for vel in VELS:
                p = REN / f'full_{pat}_{mode}_{vel}.wav'
                if not p.exists():
                    continue
                x = decode(p)
                for ev in EVENTS:
                    cand[(pat, mode, vel, ev['name'])] = event_features(x, ev['t'], ev['pitch'])
    return cand


def degrade(src, dst, rate=48000):
    mid = dst.with_suffix('.mid.mp3')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(src), '-ar', str(rate),
                    '-ac', '2', '-b:a', '128k', str(mid)], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(mid), '-ar', str(SR),
                    '-ac', '2', str(dst)], check=True)
    mid.unlink(missing_ok=True)


def estimate_lag(a, b, sr=SR, maxlag=3000):
    """a=原渲染, b=退化后；返回 b 相对 a 的延迟样本数。"""
    n = min(len(a), len(b), sr * 14)
    a, b = a[:n:8], b[:n:8]
    a = a - a.mean()
    b = b - b.mean()
    best = (-9, 0)
    step = 2
    for lag in range(-maxlag // 8, maxlag // 8 + 1, step):
        if lag >= 0:
            x, y = a[lag:], b[:len(b) - lag]
        else:
            x, y = a[:len(a) + lag], b[-lag:]
        if len(x) < 5000:
            continue
        c = float(np.dot(x, y) / (np.linalg.norm(x) * np.linalg.norm(y) + 1e-12))
        if c > best[0]:
            best = (c, lag)
    return best[1] * 8, best[0]


def classify(feats, cand, events):
    per_event = {}
    for ev in events:
        tf = feats[ev['name']]
        if tf is None:
            continue
        detail = {}
        for pat in PATCHES:
            vals = {m: [] for m in METRICS}
            for mode in MODES:
                for vel in VELS:
                    cf = cand.get((pat, mode, vel, ev['name']))
                    if cf is None:
                        continue
                    vals['profile'].append(profile_rmse(tf, cf))
                    vals['attack'].append(-attack_corr(tf, cf))
                    vals['decay'].append(decay_rmse(tf, cf))
                    vals['phase'].append(-phase_coh(tf, cf))
                    vals['wave'].append(-waveform_ncc(tf, cf))
            detail[pat] = {m: (float(np.nanmin(vals[m])) if vals[m] else 9.0) for m in METRICS}
        # 以 profile 为主判据给出该事件 top-1
        order = sorted(PATCHES, key=lambda p: detail[p]['profile'])
        per_event[ev['name']] = {'order': order,
                                 'profile_db': {p: detail[p]['profile'] for p in PATCHES},
                                 'detail': detail}
    votes = {p: 0 for p in PATCHES}
    ranks = {p: [] for p in PATCHES}
    for ev, r in per_event.items():
        votes[r['order'][0]] += 1
        for i, p in enumerate(r['order']):
            ranks[p].append(i + 1)
    return {'per_event': per_event, 'votes': votes,
            'mean_rank_profile': {p: float(np.mean(ranks[p])) for p in PATCHES} if ranks else {}}


def main():
    cand = build_candidates()
    out = {}
    rows = []
    with tempfile.TemporaryDirectory() as td:
        td = pathlib.Path(td)
        sources = [(p, m, v) for p in PATCHES for m in ['tim_dry', 'tim_rev32', 'tim_rev96', 'wm_dry']
                   for v in ['v90']]
        for pat, mode, vel in sources:
            src = REN / f'full_{pat}_{mode}_{vel}.wav'
            if not src.exists():
                continue
            base = decode(src)
            for rate in [48000, 44100]:
                dst = td / f'{pat}_{mode}_{vel}_{rate}.wav'
                degrade(src, dst, rate=rate)
                y = decode(dst)
                lag, cc = estimate_lag(base, y)
                feats = {ev['name']: event_features(y, ev['t'] + lag / SR, ev['pitch']) for ev in EVENTS}
                res = classify(feats, cand, EVENTS)
                top = max(res['votes'], key=res['votes'].get)
                rows.append({'source_patch': pat, 'mode': mode, 'velocity': vel,
                             'degrade_rate': rate, 'lag_samples': lag, 'lag_cc': round(cc, 4),
                             'votes': res['votes'], 'top1': top, 'correct': top == pat,
                             'mean_rank_profile': res['mean_rank_profile'],
                             'per_event_order': {k: v['order'] for k, v in res['per_event'].items()},
                             'per_event_profile_db': {k: {p: round(q, 2) for p, q in v['profile_db'].items()}
                                                      for k, v in res['per_event'].items()}})
                print(f"{pat:9} {mode:10} {rate} lag={lag:+6d} votes={res['votes']} top={top} "
                      f"correct={top == pat}", flush=True)
    # 混淆矩阵（只看第一次 48k 退化，每音色取 tim_rev32 作代表）
    rep = [r for r in rows if r['degrade_rate'] == 48000 and r['mode'] == 'tim_rev32']
    cm = {p: {q: 0 for q in PATCHES} for p in PATCHES}
    for r in rep:
        cm[r['source_patch']][r['top1']] += 1
    out = {'rows': rows, 'confusion_48k_tim_rev32': cm,
           'accuracy_48k_all': float(np.mean([r['correct'] for r in rows if r['degrade_rate'] == 48000])),
           'accuracy_44k_all': float(np.mean([r['correct'] for r in rows if r['degrade_rate'] == 44100]))}
    (RES / 'controls.json').write_text(json.dumps(out, ensure_ascii=False, indent=2))
    print('\nconfusion (48k, tim_rev32):')
    for p in PATCHES:
        print(p, cm[p])
    print('accuracy 48k all conditions', out['accuracy_48k_all'],
          '44.1k', out['accuracy_44k_all'])


if __name__ == '__main__':
    main()
