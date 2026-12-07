# Public reproduction copy for the ad-song research repository.
# Private absolute paths and proxy settings were removed; all paths are repository-relative.
# See ../README.md for the required directory layout and external data.
# -*- coding: utf-8 -*-
"""实验 C 补充受控测量（第 4/6 条）：
   1) 目标与全部 SF2 渲染的 side/mid、左右声道相干性；
   2) 长音持音包络：SF2/FluidSynth vs PAT/TiMidity；
   3) 目标尾段整体衰减的形状与 mid/side 斜率；把目标衰减包络施加到 SF2 rev 渲染，
      检验“整体衰减是否能掩盖混响尾的 mid/side 不同速衰减”；
   4) 短时立体声（Haas/延时+增益）扫描：能否用静态短延时复现 side/mid≈0.089、
      高相干性、以及 mid/side 同速衰减；
   5) 目标 L/R 交叉谱相位斜率（探索性，判断是否像固定延时）。
   全部 48 kHz；输出 results/expC/final_metrics.json。
"""
import json, subprocess, pathlib
import numpy as np
from scipy.signal import welch, csd

ROOT = pathlib.Path(__file__).resolve().parents[2]
REN = ROOT / 'experiments/C/renders'
RES = ROOT / 'results/expC'
TARGET = ROOT / 'data_external/target/target48.wav'
SR = 48000
BANDS = [(50, 200), (200, 800), (800, 2500), (2500, 6000)]


def decode_stereo(path, sr=SR):
    cmd = ['ffmpeg', '-v', 'error', '-i', str(path), '-f', 'f32le', '-ar', str(sr), '-ac', '2', '-']
    raw = subprocess.check_output(cmd)
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64).reshape(-1, 2)


def side_mid(x):
    l, r = x[:, 0], x[:, 1]
    mid = (l + r) / 2
    side = (l - r) / 2
    return float(np.sqrt(np.mean(side ** 2)) / (np.sqrt(np.mean(mid ** 2)) + 1e-15))


def lr_corr(x):
    return float(np.corrcoef(x[:, 0], x[:, 1])[0, 1])


def band_coh(x, bands=BANDS, nperseg=8192):
    l, r = x[:, 0], x[:, 1]
    f, Pxx = welch(l, SR, nperseg=nperseg)
    _, Pyy = welch(r, SR, nperseg=nperseg)
    _, Pxy = csd(l, r, SR, nperseg=nperseg)
    coh = np.abs(Pxy) ** 2 / (Pxx * Pyy + 1e-30)
    out = []
    for lo, hi in bands:
        m = (f >= lo) & (f < hi)
        out.append(float(coh[m].mean()))
    return out


def rms_env(x, win=0.05, hop=0.01):
    mono = x.mean(axis=1) if x.ndim == 2 else x
    n = int(win * SR)
    h = int(hop * SR)
    ts, vs = [], []
    for s in range(0, len(mono) - n, h):
        ts.append((s + n / 2) / SR)
        vs.append(float(np.sqrt(np.mean(mono[s:s + n] ** 2))))
    return np.array(ts), np.array(vs)


def slope(t, v, t0, t1):
    m = (t >= t0) & (t <= t1) & (v > 1e-8)
    if m.sum() < 3:
        return None
    return float(np.polyfit(t[m], np.log10(v[m]), 1)[0])


def chan_env(x, win=0.05, hop=0.01):
    """分别返回 mid/side 的 RMS 包络。"""
    mid = (x[:, 0] + x[:, 1]) / 2
    side = (x[:, 0] - x[:, 1]) / 2
    out = {}
    for name, y in [('mid', mid), ('side', side)]:
        n = int(win * SR)
        h = int(hop * SR)
        ts, vs = [], []
        for s in range(0, len(y) - n, h):
            ts.append((s + n / 2) / SR)
            vs.append(float(np.sqrt(np.mean(y[s:s + n] ** 2))))
        out[name] = (np.array(ts), np.array(vs))
    return out


def phase_slope(x, f0=200, f1=2000, nperseg=16384):
    l, r = x[:, 0], x[:, 1]
    f, Pxy = csd(l, r, SR, nperseg=nperseg)
    f, Pxx = welch(l, SR, nperseg=nperseg)
    _, Pyy = welch(r, SR, nperseg=nperseg)
    mag = np.abs(Pxy) / (np.sqrt(Pxx * Pyy) + 1e-30)
    m = (f >= f0) & (f <= f1) & (mag > 0.5)
    if m.sum() < 8:
        return None
    ph = np.unwrap(np.angle(Pxy[m]))
    w = mag[m]
    A = np.vstack([f[m], np.ones(m.sum())]).T
    Aw = A * w[:, None]
    coef, *_ = np.linalg.lstsq(Aw, ph * w, rcond=None)
    pred = A @ coef
    ss_res = np.sum(w * (ph - pred) ** 2)
    ss_tot = np.sum(w * (ph - np.sum(w * ph) / np.sum(w)) ** 2) + 1e-30
    return {'delay_ms': float(-coef[0] / (2 * np.pi) * 1000),
            'r2': float(1 - ss_res / ss_tot),
            'bins': int(m.sum())}


def main():
    out = {'target': {}, 'renders': {}, 'hold': {}, 'tail': {}, 'haas': [], 'phase': {}}

    # 1) 目标与渲染的全局立体声指标
    tgt = decode_stereo(TARGET)
    tgt16 = tgt[:int(16.0 * SR)]
    out['target'] = {'duration_s': len(tgt) / SR, 'side_mid': side_mid(tgt),
                     'lr_corr': lr_corr(tgt), 'band_coh': band_coh(tgt16)}
    out['phase']['target'] = phase_slope(tgt16)

    names = ['fs_a_v90_dry', 'fs_a_v90_rev', 'fs_a_v90_cho', 'fs_a_v90_revcho',
             'fs_a_vmap_dry', 'fs_a_vmap_rev', 'fs_a_vmap_cho', 'fs_a_vmap_revcho',
             'fs_i_v90_dry', 'fs_i_v90_rev', 'fs_i_v90_cho', 'fs_i_v90_revcho',
             'fs_i_vmap_dry', 'fs_i_vmap_rev', 'fs_i_vmap_cho', 'fs_i_vmap_revcho',
             'fs_long_dry', 'fs_long_rev']
    for n in names:
        p = REN / f'{n}.wav'
        if not p.exists():
            continue
        x = decode_stereo(p)
        x16 = x[:int(16.0 * SR)] if len(x) > 16 * SR else x
        out['renders'][n] = {'duration_s': len(x) / SR, 'side_mid': side_mid(x),
                             'lr_corr': lr_corr(x), 'band_coh': band_coh(x16)}

    # 2) 持音包络（note 69）
    for n in ['fs_hold', 'pat_hold']:
        p = REN / f'{n}.wav'
        x = decode_stereo(p)
        t, v = rms_env(x)
        marks = {}
        for tt in [1.0, 2.0, 3.0, 4.0, 5.0, 6.0]:
            m = np.abs(t - tt) < 0.03
            marks[str(tt)] = float(v[m].mean()) if m.any() else None
        out['hold'][n] = {'duration_s': len(x) / SR, 'marks': marks,
                          'slope_1_6_log10_per_s': slope(t, v, 1.0, min(6.0, t[-1]))}

    # 3) 尾段整体衰减：目标 / SF2 dry / SF2 rev，以及把目标衰减施加到 SF2 rev
    def tail_report(x, label, t0=15.0, t1=18.0):
        env = chan_env(x)
        rec = {}
        for ch in ['mid', 'side']:
            t, v = env[ch]
            rec[ch] = {'slope_16.1_17.8': slope(t, v, 16.1, 17.8),
                       'marks': {str(tt): float(v[np.abs(t - tt) < 0.03].mean())
                                 for tt in [15.0, 15.5, 15.75, 16.0, 16.5, 17.0, 17.5]}}
        # 形状：0.05 s 窗，打印 mid 对数斜率随时间变化
        tm, vm = env['mid']
        shape = []
        for a in np.arange(t0, t1 - 0.3, 0.25):
            shape.append({'t': float(a + 0.15),
                          'slope': slope(tm, vm, a, a + 0.3)})
        rec['mid_local_slope'] = shape
        out['tail'][label] = rec

    tail_report(tgt, 'target')
    fs_rev = decode_stereo(REN / 'fs_a_v90_rev.wav')
    fs_dry = decode_stereo(REN / 'fs_a_v90_dry.wav')
    tail_report(fs_dry, 'sf2_dry')
    tail_report(fs_rev, 'sf2_rev')

    # 目标 mid 衰减包络（0.05 s 窗/0.01 s 步），归一化到 15.0 s，施加到 SF2 rev
    env_t = chan_env(tgt)['mid']
    tt, vv = env_t
    g = np.ones(len(fs_rev))
    ref = vv[np.abs(tt - 15.0) < 0.03].mean()
    for s in range(len(fs_rev)):
        t = s / SR
        if t < 14.9:
            continue
        j = int(np.argmin(np.abs(tt - t)))
        gain = min(1.0, vv[j] / (ref + 1e-15))
        # 15.0 s 之前不处理；15.0-18.0 按目标包络；18.0 之后归零（目标文件结束）
        g[s] = gain if t <= 18.0 else 0.0
    # 平滑增益，避免 10 ms 步进造成锯齿
    k = int(0.02 * SR)
    g = np.convolve(g, np.ones(k) / k, mode='same')
    fs_rev_faded = fs_rev * g[:, None]
    out['tail']['sf2_rev_x_target_fade'] = {}
    envf = chan_env(fs_rev_faded)
    for ch in ['mid', 'side']:
        t, v = envf[ch]
        out['tail']['sf2_rev_x_target_fade'][ch] = {
            'slope_16.1_17.8': slope(t, v, 16.1, 17.8)}

    # 4) Haas/短延时+增益扫描（源：SF2 dry，本身 side/mid=0）
    src = fs_dry[:int(18.0 * SR)]
    l = src[:, 0]
    base = side_mid(src)
    scan = []
    for d_ms in [0.0, 0.25, 0.5, 1.0, 1.5, 2.0, 3.0, 5.0, 8.0, 12.0]:
        d = int(round(d_ms / 1000 * SR))
        rd = np.roll(l, d)
        if d > 0:
            rd[:d] = 0.0
        for gdb in [0.10, 0.14, 0.18, 0.22, 0.26, 0.30]:
            r = l + gdb * rd
            xx = np.stack([l, r], axis=1)
            sm = side_mid(xx)
            scan.append({'delay_ms': d_ms, 'gain': gdb, 'side_mid': sm,
                         'lr_corr': lr_corr(xx), 'band_coh': band_coh(xx)})
    out['haas'] = {'source_side_mid': base, 'scan': scan,
                   'target_side_mid': out['target']['side_mid'],
                   'target_band_coh': out['target']['band_coh']}

    # 选择 side/mid 最接近 0.0894 的若干组合，施加目标衰减后再看 mid/side 斜率
    cand = sorted(scan, key=lambda r: abs(r['side_mid'] - 0.0894))[:4]
    for c in cand:
        d = int(round(c['delay_ms'] / 1000 * SR))
        rd = np.roll(l, d)
        if d > 0:
            rd[:d] = 0.0
        xx = np.stack([l, l + c['gain'] * rd], axis=1)
        xx = xx * g[:len(xx), None]
        e = chan_env(xx)
        c['faded_slope'] = {ch: slope(*e[ch], 16.1, 17.8) for ch in ['mid', 'side']}
        c['phase'] = phase_slope(xx[:int(16 * SR)])
    out['haas']['closest_with_fade'] = cand

    # 目标相位斜率（全曲 0-16 s）已在 out['phase']

    RES.mkdir(parents=True, exist_ok=True)
    (RES / 'final_metrics.json').write_text(json.dumps(out, ensure_ascii=False, indent=2))
    print(json.dumps({k: out[k] for k in ['target', 'hold', 'tail']}, ensure_ascii=False, indent=2))
    print('\nphase target', out['phase']['target'])
    print('\nHaas closest:')
    for c in out['haas']['closest_with_fade']:
        print(json.dumps(c, ensure_ascii=False))


if __name__ == '__main__':
    main()
