# Public reproduction copy for the ad-song research repository.
# Private absolute paths and proxy settings were removed; all paths are repository-relative.
# See ../README.md for the required directory layout and external data.
# -*- coding: utf-8 -*-
"""实验 B 核心分析：
   1) 在相同 MIDI/相同事件的整曲渲染之间做音色、起音、衰减、相位、循环调制比较；
   2) 用 MP3/重采样/混响退化后的已知音色渲染做阳性/阴性对照；
   3) 对 48 kHz 目标文件做同样分析。
"""
import json, subprocess, pathlib, itertools
import numpy as np
from scipy.signal import stft, butter, sosfiltfilt

ROOT = pathlib.Path(__file__).resolve().parents[2]
EXP = ROOT / 'experiments/B'
REN = EXP / 'renders'
RES = EXP / 'results'
RES.mkdir(parents=True, exist_ok=True)
TARGET = ROOT / 'data_external/target/audio_material.mp3'
SR = 48000

PATCHES = ['acpiano', 'britepno', 'epiano1', 'epiano2', 'synpiano']
MODES = ['tim_dry', 'tim_rev32', 'tim_rev96', 'tim_lin', 'wm_dry', 'wm_rev']
VELS = ['v90', 'vmap']
# 事件：拍号/小节无关，仅用秒；前半为探索，后半为独立验证
EVENTS = [
    {'name': 'F4_6.82', 'pitch': 65, 't': 6.824, 'split': 'explore'},
    {'name': 'E5_6.31', 'pitch': 76, 't': 6.306, 'split': 'explore'},
    {'name': 'B4_4.81', 'pitch': 71, 't': 4.810, 'split': 'explore'},
    {'name': 'B4_9.56', 'pitch': 71, 't': 9.560, 'split': 'heldout'},
    {'name': 'B4_12.81', 'pitch': 71, 't': 12.811, 'split': 'heldout'},
    {'name': 'C5_14.81', 'pitch': 72, 't': 14.810, 'split': 'heldout'},
]


def decode(path, sr=SR, mono=True):
    cmd = ['ffmpeg', '-v', 'error', '-i', str(path), '-f', 'f32le', '-ar', str(sr)]
    if mono:
        cmd += ['-ac', '1']
    cmd += ['-']
    raw = subprocess.check_output(cmd)
    x = np.frombuffer(raw, dtype=np.float32).astype(np.float64)
    if mono:
        return x
    return x.reshape(-1, 2)


def load_stereo(path):
    x = decode(path, mono=False)
    return x


def hz(p):
    return 440.0 * 2 ** ((p - 69) / 12)


def event_features(x, t0, pitch, sr=SR):
    """返回该音符事件的谐波幅度、起音包络、衰减斜率、相对相位、波形NCC原料。"""
    f0 = hz(pitch)
    pre = 0.05
    dur = 1.0
    s = max(0, int((t0 - pre) * sr))
    seg = x[s:s + int((pre + dur) * sr)]
    if len(seg) < sr * 0.6:
        return None
    # 谐波幅度：8192 点 STFT，hop 256
    nfft = 8192
    hop = 256
    _, tt, Z = stft(seg, sr, nperseg=nfft, noverlap=nfft - hop, boundary='zeros')
    freqs = np.fft.rfftfreq(nfft, 1 / sr)
    tt = tt - pre  # 相对事件起点
    mag = np.abs(Z)
    K = 16
    amp = np.zeros((K, mag.shape[1]))
    phase = np.zeros((K, mag.shape[1]), dtype=complex)
    for k in range(1, K + 1):
        fk = k * f0
        if fk >= sr / 2 - 100:
            break
        bw = max(8.0, fk * 0.0025)
        lo = np.searchsorted(freqs, fk - bw)
        hi = np.searchsorted(freqs, fk + bw)
        if hi <= lo:
            hi = lo + 1
        idx = lo + np.argmax(mag[lo:hi], axis=0)
        amp[k - 1] = mag[idx, np.arange(mag.shape[1])]
        phase[k - 1] = Z[idx, np.arange(mag.shape[1])]
    # 稳定窗谐波幅度 dB re H1
    m = (tt >= 0.12) & (tt <= 0.45)
    prof = 20 * np.log10(np.maximum(amp[:, m].mean(axis=1), 1e-12))
    prof = prof - prof[0]
    # 起音包络：0-0.15s，H1-H4 归一化
    a = (tt >= -0.01) & (tt <= 0.15)
    att = amp[:4, a]
    att = att / (att.max(axis=1, keepdims=True) + 1e-12)
    # 衰减斜率：0.12-0.8s，H1-H6，log10 幅度线性拟合
    d = (tt >= 0.12) & (tt <= 0.80)
    slopes = []
    for k in range(min(6, K)):
        y = np.log10(np.maximum(amp[k, d], 1e-12))
        slopes.append(float(np.polyfit(tt[d], y, 1)[0]))
    # 相对相位（对时移不敏感）：φ_k - k φ_1
    ph = phase[:, m]
    rel = np.angle(np.mean(np.exp(1j * (ph - np.angle(ph[0])[None, :] * np.arange(1, K + 1)[:, None])), axis=1))
    # 循环调制：谐波包络 0.2-0.9s 去趋势后的谱峰
    mod = {}
    e = (tt >= 0.2) & (tt <= 0.9)
    for k in range(min(6, K)):
        y = amp[k, e]
        y = y - np.polyval(np.polyfit(tt[e], y, 2), tt[e])
        if len(y) < 32:
            continue
        win = np.hanning(len(y))
        sp = np.abs(np.fft.rfft(y * win))
        fr = np.fft.rfftfreq(len(y), hop / sr)
        band = (fr >= 4) & (fr <= 90)
        if band.sum() == 0:
            continue
        j = np.argmax(sp[band])
        mod[k + 1] = {'peak_hz': float(fr[band][j]),
                      'strength': float(sp[band][j] / (np.median(sp[band]) + 1e-12))}
    # 带通波形
    sos = butter(4, [80, 3500], btype='band', fs=sr, output='sos')
    wf = sosfiltfilt(sos, seg)
    wstart = int((pre + 0.02) * sr)
    wf = wf[wstart:wstart + int(0.33 * sr)]
    return {'profile_db': prof.tolist(), 'attack': att.tolist(),
            'decay_slope': slopes, 'rel_phase': rel.tolist(),
            'mod': mod, 'waveform': wf.tolist(), 'f0': f0}


def profile_rmse(a, b, kmin=2, kmax=12):
    a = np.array(a['profile_db'][kmin - 1:kmax])
    b = np.array(b['profile_db'][kmin - 1:kmax])
    return float(np.sqrt(np.mean((a - b) ** 2)))


def attack_corr(a, b):
    x = np.array(a['attack']).ravel()
    y = np.array(b['attack']).ravel()
    n = min(len(x), len(y))
    x, y = x[:n], y[:n]
    return float(np.corrcoef(x, y)[0, 1])


def decay_rmse(a, b):
    x = np.array(a['decay_slope'])
    y = np.array(b['decay_slope'])
    n = min(len(x), len(y))
    return float(np.sqrt(np.mean((x[:n] - y[:n]) ** 2)))


def phase_coh(a, b, kmax=10):
    x = np.array(a['rel_phase'][1:kmax])
    y = np.array(b['rel_phase'][1:kmax])
    n = min(len(x), len(y))
    return float(np.mean(np.cos(x[:n] - y[:n])))


def waveform_ncc(a, b, maxlag=1500):
    x = np.array(a['waveform'])
    y = np.array(b['waveform'])
    n = min(len(x), len(y))
    x, y = x[:n], y[:n]
    x = x - x.mean()
    y = y - y.mean()
    best = -9
    for lag in range(-maxlag, maxlag + 1, 10):
        if lag >= 0:
            xx, yy = x[lag:], y[:n - lag]
        else:
            xx, yy = x[:n + lag], y[-lag:]
        if len(xx) < 1000:
            continue
        c = float(np.dot(xx, yy) / (np.linalg.norm(xx) * np.linalg.norm(yy) + 1e-12))
        best = max(best, c)
    return best


def global_features(x_stereo):
    if x_stereo.ndim == 1:
        x_stereo = np.stack([x_stereo, x_stereo], axis=1)
    L, R = x_stereo[:, 0], x_stereo[:, 1]
    mid = (L + R) / 2
    side = (L - R) / 2
    n = min(len(mid), int(16.0 * SR))
    mid, side = mid[:n], side[:n]
    # 频段能量
    X = np.abs(np.fft.rfft(mid * np.hanning(n))) ** 2
    fr = np.fft.rfftfreq(n, 1 / SR)
    bands = [(0, 200), (200, 800), (800, 2500), (2500, 8000)]
    tot = X.sum() + 1e-12
    be = [float(X[(fr >= a) & (fr < b)].sum() / tot) for a, b in bands]
    centroid = float((fr * X).sum() / tot)
    # RMS 包络衰减斜率（log RMS/s），1-15s
    win = int(0.1 * SR)
    rms = np.array([np.sqrt(np.mean(mid[i:i + win] ** 2)) for i in range(int(1 * SR), int(15 * SR), win)])
    t = np.arange(len(rms)) * 0.1 + 1.0
    slope = float(np.polyfit(t, np.log10(rms + 1e-9), 1)[0])
    sm = float(np.sqrt(np.mean(side ** 2)) / (np.sqrt(np.mean(mid ** 2)) + 1e-12))
    return {'band_energy': be, 'centroid': centroid, 'decay_slope': slope, 'side_mid': sm}


def degrade(src, dst, rate=48000, bitrate='128k', mp3=True):
    if mp3:
        mid = dst.with_suffix('.tmp.mp3')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(src), '-ar', str(rate),
                        '-ac', '2', '-b:a', bitrate, str(mid)], check=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(mid), '-ar', str(SR),
                        '-ac', '2', str(dst)], check=True)
        mid.unlink(missing_ok=True)
    else:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(src), '-ar', str(rate),
                        '-ac', '2', str(dst)], check=True)


def main():
    target = decode(TARGET)
    feats_target = {}
    for ev in EVENTS:
        feats_target[ev['name']] = event_features(target, ev['t'], ev['pitch'])
    glob_target = global_features(load_stereo(TARGET))

    cand = {}
    for pat in PATCHES:
        for mode in MODES:
            for vel in VELS:
                p = REN / f'full_{pat}_{mode}_{vel}.wav'
                if not p.exists():
                    continue
                x = decode(p)
                for ev in EVENTS:
                    key = (pat, mode, vel, ev['name'])
                    cand[key] = event_features(x, ev['t'], ev['pitch'])
    # 逐事件、逐指标：每个 patch 取所有渲染条件中的最优
    metrics = ['profile', 'attack', 'decay', 'phase', 'wave']
    ranks = {m: {p: [] for p in PATCHES} for m in metrics}
    detail = {ev['name']: {} for ev in EVENTS}
    for ev in EVENTS:
        tf = feats_target[ev['name']]
        detail[ev['name']] = {}
        for pat in PATCHES:
            vals = {m: [] for m in metrics}
            for mode in MODES:
                for vel in VELS:
                    cf = cand.get((pat, mode, vel, ev['name']))
                    if cf is None:
                        continue
                    vals['profile'].append(profile_rmse(tf, cf))
                    vals['attack'].append(-attack_corr(tf, cf))  # 越小越好
                    vals['decay'].append(decay_rmse(tf, cf))
                    vals['phase'].append(-phase_coh(tf, cf))
                    vals['wave'].append(-waveform_ncc(tf, cf))
            best = {m: float(np.min(vals[m])) if vals[m] else 9 for m in metrics}
            detail[ev['name']][pat] = best
        for m in metrics:
            order = sorted(PATCHES, key=lambda p: detail[ev['name']][p][m])
            for r, p in enumerate(order):
                ranks[m][p].append(r + 1)
    out = {'events': EVENTS, 'target_event_features': {
               k: {kk: vv for kk, vv in v.items() if kk != 'waveform'} for k, v in feats_target.items()},
           'target_global': glob_target, 'detail': detail,
           'mean_rank': {m: {p: float(np.mean(ranks[m][p])) for p in PATCHES} for m in metrics}}
    (RES / 'event_analysis.json').write_text(json.dumps(out, ensure_ascii=False, indent=2))
    print('=== target global ===', {k: (round(v, 4) if isinstance(v, float) else [round(z, 4) for z in v]) for k, v in glob_target.items()})
    for ev in EVENTS:
        print(f"\n--- {ev['name']} ({ev['split']}) ---")
        for pat in PATCHES:
            d = detail[ev['name']][pat]
            print(f" {pat:9} profileRMSE={d['profile']:.2f}dB attackCorr={-d['attack']:.3f} "
                  f"decayRMSE={d['decay']:.3f} phaseCoh={-d['phase']:.3f} waveNCC={-d['wave']:.3f}")
    print('\n=== mean rank (1=best) ===')
    for m in metrics:
        print(m, {p: round(out['mean_rank'][m][p], 2) for p in PATCHES})


if __name__ == '__main__':
    main()
