# Public reproduction copy for the ad-song research repository.
# Private absolute paths and proxy settings were removed; all paths are repository-relative.
# See ../README.md for the required directory layout and external data.
# -*- coding: utf-8 -*-
"""判断 TiMidity 是否真的应用了 SF2 的音量包络：
   - 同一 hold_note.mid，TiMidity/SF2 vs FluidSynth/SF2 vs TiMidity/PAT；
   - 比较 1–6 s 持音 RMS 包络；
   - 比较 TiMidity/SF2 dry 与 TiMidity/PAT dry 的六事件特征（若几乎相同，
     说明 TiMidity 忽略了 SF2 预设包络/增益，只用了 PCM）。
   输出 results/expC/tim_sf2_hold.json。"""
import json, subprocess, pathlib, sys
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
EXP = ROOT / 'experiments/C'
SF2 = ROOT / 'data_external/eawpats/eawpats.sf2'
OUT = EXP / 'renders'
LOG = EXP / 'logs'
RES = EXP / 'results'
SR = 48000
sys.path.insert(0, str(ROOT / 'scripts/expB'))
from analyze_events import decode, event_features, profile_rmse, attack_corr, waveform_ncc, EVENTS  # noqa


def render_tim_hold():
    out = OUT / 'tim_sf2_hold.wav'
    cmd = ['timidity', '-Ow', '-o', str(out), '-s', '48000', '--output-stereo', '-EFreverb=d',
           '-x', f'soundfont {SF2}', str(EXP / 'midi/hold_note.mid')]
    p = subprocess.run(cmd, capture_output=True, text=True)
    (LOG / 'tim_sf2_hold.log').write_text('$ ' + ' '.join(cmd) + f'\nexit={p.returncode}\n'
                                          f'---stderr---\n{p.stderr}\n')
    print('render', p.returncode, out.stat().st_size if out.exists() else 0)


def rms_marks(path):
    x = decode(path, mono=False)
    mono = x.mean(axis=1)
    t = np.arange(len(mono)) / SR
    marks = {}
    for tt in [1.0, 2.0, 3.0, 4.0, 5.0, 6.0]:
        m = np.abs(t - tt) < 0.03
        marks[str(tt)] = float(np.sqrt(np.mean(mono[m] ** 2))) if m.any() else None
    m = (t >= 1.0) & (t <= min(6.0, t[-1]))
    slope = float(np.polyfit(t[m], np.log10(np.maximum(np.abs(mono[m]), 1e-9)), 1)[0]) if m.sum() > 10 else None
    # 用 50 ms 窗的 RMS 更稳健
    win = int(0.05 * SR)
    ts, vs = [], []
    for s in range(0, len(mono) - win, win // 2):
        ts.append((s + win / 2) / SR)
        vs.append(float(np.sqrt(np.mean(mono[s:s + win] ** 2))))
    ts, vs = np.array(ts), np.array(vs)
    m = (ts >= 1.0) & (ts <= 6.0) & (vs > 1e-8)
    slope50 = float(np.polyfit(ts[m], np.log10(vs[m]), 1)[0]) if m.sum() > 5 else None
    return {'duration_s': len(mono) / SR, 'marks': marks, 'slope_1_6': slope50}


def main():
    render_tim_hold()
    out = {}
    for name, p in [('tim_sf2_hold', OUT / 'tim_sf2_hold.wav'),
                    ('fs_hold', OUT / 'fs_hold.wav'),
                    ('pat_hold', OUT / 'pat_hold.wav')]:
        out[name] = rms_marks(p)
        print(name, out[name])

    # TiMidity/SF2 与 TiMidity/PAT 的直接对比
    a = OUT / 'tim_sf2_dry.wav'
    b = ROOT / 'experiments/B/renders/full_acpiano_tim_dry_v90.wav'
    xa = decode(a)
    xb = decode(b)
    n = min(len(xa), len(xb))
    xa, xb = xa[:n], xb[:n]
    gain = float(np.sqrt(np.mean(xa ** 2)) / (np.sqrt(np.mean(xb ** 2)) + 1e-15))
    fa = {e['name']: event_features(xa, e['t'], e['pitch']) for e in EVENTS}
    fb = {e['name']: event_features(xb, e['t'], e['pitch']) for e in EVENTS}
    inter = {}
    for e in EVENTS:
        inter[e['name']] = {
            'profile_rmse': float(profile_rmse(fa[e['name']], fb[e['name']])),
            'attack_corr': float(attack_corr(fa[e['name']], fb[e['name']])),
            'wave_ncc': float(waveform_ncc(fa[e['name']], fb[e['name']])),
        }
    out['tim_sf2_vs_tim_pat'] = {'rms_gain_ratio': gain, 'events': inter,
                                 'profile_mean': float(np.mean([v['profile_rmse'] for v in inter.values()])),
                                 'attack_mean': float(np.mean([v['attack_corr'] for v in inter.values()])),
                                 'wave_mean': float(np.mean([v['wave_ncc'] for v in inter.values()]))}
    print('tim_sf2 vs tim_pat', json.dumps(out['tim_sf2_vs_tim_pat'], ensure_ascii=False))
    (RES / 'tim_sf2_hold.json').write_text(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
