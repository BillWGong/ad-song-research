# Public reproduction copy for the ad-song research repository.
# Private absolute paths and proxy settings were removed; all paths are repository-relative.
# See ../README.md for the required directory layout and external data.
# -*- coding: utf-8 -*-
"""无音色模板的独立转录：通用谐波梳 NNLS + 谐波和显著度。
   不使用 acpiano/britepno 的任何采样频谱，避免实验 A 的模板偏置。"""
import subprocess, json, pathlib
import numpy as np
from scipy.signal import stft, find_peaks
from scipy.optimize import nnls

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / 'results/expB'
OUT.mkdir(parents=True, exist_ok=True)
SR = 48000
NFFT = 8192
HOP = 480


def load_target():
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i',
                                   str(ROOT / 'data_external/target/audio_material.mp3'),
                                   '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'])
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64)


def build_dictionary(freqs, pitches, inharm=0.0004):
    D = np.zeros((len(freqs), len(pitches)))
    for j, p in enumerate(pitches):
        f0 = 440.0 * 2 ** ((p - 69) / 12)
        for k in range(1, 25):
            fk = k * f0 * np.sqrt(1 + inharm * k * k)
            if fk > freqs[-1] - 50:
                break
            sigma = max(1.3 * (freqs[1] - freqs[0]), fk * 0.003)
            amp = 1.0 / k ** 0.5
            D[:, j] += amp * np.exp(-0.5 * ((freqs - fk) / sigma) ** 2)
    D /= np.linalg.norm(D, axis=0, keepdims=True)
    return D


def transcribe(x):
    _, times, Z = stft(x, SR, nperseg=NFFT, noverlap=NFFT - HOP, boundary='zeros')
    mag = np.abs(Z)
    freqs = np.fft.rfftfreq(NFFT, 1 / SR)
    band = (freqs >= 30) & (freqs <= 6000)
    freqs_b = freqs[band]
    pitches = np.arange(36, 97)
    D = build_dictionary(freqs_b, pitches)
    V = mag[band]
    # 谱白化权重：抑制持续强频段，避免低音支配
    w = 1.0 / np.maximum(np.mean(V, axis=1), 1e-5) ** 0.5
    Vw = V * w[:, None]
    Vw /= (np.linalg.norm(Vw, axis=0, keepdims=True) + 1e-12)
    A = np.zeros((len(pitches), Vw.shape[1]))
    resid = []
    for i in range(Vw.shape[1]):
        a, e = nnls(D, Vw[:, i], maxiter=400)
        A[:, i] = a
        resid.append(e)
    # 时间平滑；用激活的正向增量（起音强度）而不是稳态幅度做峰值
    ker = np.ones(3) / 3
    As = np.apply_along_axis(lambda r: np.convolve(r, ker, mode='same'), 1, A)
    onset = np.diff(As, axis=1, prepend=As[:, :1])
    onset = np.maximum(onset, 0)
    notes = []
    for j, p in enumerate(pitches):
        row = As[j]
        od = onset[j]
        if od.max() <= 0:
            continue
        peaks, _ = find_peaks(od, distance=12, height=max(0.02, 0.25 * od.max()),
                              prominence=0.02)
        for q in peaks:
            if row[q] < 0.10 * row.max():
                continue
            notes.append({'time': round(float(times[q]), 3), 'pitch': int(p),
                          'activation': round(float(row[q]), 4),
                          'onset_strength': round(float(od[q]), 4)})
    notes.sort(key=lambda a: (a['time'], a['pitch']))
    # 谐波和显著度（第二独立方法）
    sal = np.zeros((len(pitches), mag.shape[1]))
    for j, p in enumerate(pitches):
        f0 = 440.0 * 2 ** ((p - 69) / 12)
        for k in range(1, 16):
            fk = k * f0
            if fk > 6000:
                break
            lo = np.searchsorted(freqs, fk * 2 ** (-0.25 / 12))
            hi = np.searchsorted(freqs, fk * 2 ** (0.25 / 12))
            if hi <= lo:
                hi = lo + 1
            sal[j] += mag[lo:hi].max(axis=0) / k
    sal = np.log1p(sal)
    notes_sal = []
    for j, p in enumerate(pitches):
        row = sal[j]
        med = np.median(row)
        mad = np.median(np.abs(row - med)) + 1e-6
        z = (row - med) / (1.4826 * mad)
        peaks, _ = find_peaks(z, distance=12, height=3.5, prominence=2.0)
        for q in peaks:
            notes_sal.append({'time': round(float(times[q]), 3), 'pitch': int(p),
                              'z': round(float(z[q]), 3)})
    notes_sal.sort(key=lambda a: (a['time'], a['pitch']))
    meta = {'median_relative_residual': float(np.median(resid)),
            'frames': int(V.shape[1]),
            'method': 'harmonic-comb NNLS + harmonic-sum salience; no patch spectra used',
            'nfft': NFFT, 'hop': HOP, 'sr': SR}
    return notes, notes_sal, meta


def match(a, b, dt=0.07):
    used = set()
    pairs = []
    for x in a:
        best = None
        for i, y in enumerate(b):
            if i in used or y['pitch'] != x['pitch']:
                continue
            d = abs(y['time'] - x['time'])
            if d <= dt and (best is None or d < best[0]):
                best = (d, i)
        if best:
            used.add(best[1])
            pairs.append((x, b[best[1]], best[0]))
    return pairs


if __name__ == '__main__':
    x = load_target()
    notes, notes_sal, meta = transcribe(x)
    (OUT / 'independent_notes_nnls.json').write_text(json.dumps(notes, indent=2))
    (OUT / 'independent_notes_salience.json').write_text(json.dumps(notes_sal, indent=2))
    (OUT / 'independent_transcription_meta.json').write_text(json.dumps(meta, indent=2))
    A = json.loads((ROOT / 'outputs/deep_audio/strong_inferred_notes.json').read_text())
    p1 = match(notes, A)
    p2 = match(notes_sal, A)
    p3 = match(notes, notes_sal)
    print('NNLS notes', len(notes), 'salience notes', len(notes_sal), 'A notes', len(A))
    print('NNLS vs A matched', len(p1), 'of', len(notes), 'precision', round(len(p1) / max(1, len(notes)), 3),
          'recall', round(len(p1) / len(A), 3))
    print('salience vs A matched', len(p2), 'precision', round(len(p2) / max(1, len(notes_sal)), 3),
          'recall', round(len(p2) / len(A), 3))
    print('NNLS vs salience matched', len(p3), 'of', len(notes))
    print('meta', meta)
    # B4/F4 附近
    for p, t in [(71, 12.78), (65, 6.78)]:
        near = [n for n in notes if n['pitch'] == p and abs(n['time'] - t) < 0.15]
        near2 = [n for n in notes_sal if n['pitch'] == p and abs(n['time'] - t) < 0.15]
        print('pitch', p, 't', t, 'nnls', near, 'sal', near2)
