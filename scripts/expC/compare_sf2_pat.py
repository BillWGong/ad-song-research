# Public reproduction copy for the ad-song research repository.
# Private absolute paths and proxy settings were removed; all paths are repository-relative.
# See ../README.md for the required directory layout and external data.
# -*- coding: utf-8 -*-
"""逐采样比较 eawpats.sf2 与 GUS acpiano.pat / britepno.pat：
   长度、采样率、根音、循环点、PCM 相关、增益比例、残差、归一化哈希。"""
import struct, json, pathlib, hashlib, sys
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts/expB'))
from patch_inventory import parse_pat

SF2 = ROOT / 'data_external/eawpats/eawpats.sf2'
ZIP = ROOT / 'data_external/eawpats/eawpats.zip'
OUT = ROOT / 'results/expC'
OUT.mkdir(parents=True, exist_ok=True)


def chunks(data, start, end):
    o = start
    while o + 8 <= end:
        cid = data[o:o + 4].decode('latin1')
        size = struct.unpack_from('<I', data, o + 4)[0]
        yield cid, o + 8, size
        o = o + 8 + size + (size & 1)


def load_sf2():
    data = SF2.read_bytes()
    smpl = None
    pdta = {}
    for cid, b, s in chunks(data, 12, len(data)):
        if cid == 'LIST':
            typ = data[b:b + 4].decode('latin1')
            if typ == 'sdta':
                for c2, b2, s2 in chunks(data, b + 4, b + s):
                    if c2 == 'smpl':
                        smpl = data[b2:b2 + s2]
            elif typ == 'pdta':
                for c2, b2, s2 in chunks(data, b + 4, b + s):
                    pdta[c2] = data[b2:b2 + s2]
    samples = []
    sh = pdta['shdr']
    for i in range(len(sh) // 46):
        o = i * 46
        name = sh[o:o + 20].split(b'\x00')[0].decode('latin1', 'replace')
        start, end, ls, le, rate, pitch, corr, link, typ = struct.unpack_from('<IIIIIBbHH', sh, o + 20)
        pcm = smpl[start * 2:end * 2]
        samples.append({'index': i, 'name': name, 'start': start, 'end': end,
                        'loop_start': ls, 'loop_end': le, 'rate': rate,
                        'original_pitch': pitch, 'pitch_correction': corr,
                        'sample_link': link, 'sample_type_raw': typ,
                        'pcm': pcm, 'samples': end - start})
    return samples


def pat_pcm(data):
    out = []
    off = 239
    while off + 96 <= len(data):
        h = data[off:off + 96]
        name = h[:8].split(b'\x00')[0].decode('latin1', 'replace')
        size = struct.unpack_from('<I', h, 8)[0]
        loop_start, loop_end = struct.unpack_from('<II', h, 12)
        rate = struct.unpack_from('<H', h, 20)[0]
        lo, hi, root = struct.unpack_from('<III', h, 22)
        if size <= 0 or off + 96 + size > len(data):
            break
        out.append({'name': name, 'size': size, 'loop_start': loop_start,
                    'loop_end': loop_end, 'rate': rate, 'root_hz': root / 1000,
                    'pcm': data[off + 96:off + 96 + size]})
        off += 96 + size
    return out


def compare(pat_insts, sf2_samples):
    rows = []
    for pi, si in zip(pat_insts, sf2_samples):
        a = np.frombuffer(pi['pcm'], dtype='<i2').astype(np.float64)
        b = np.frombuffer(si['pcm'], dtype='<i2').astype(np.float64)
        n = min(len(a), len(b))
        a, b = a[:n], b[:n]
        corr = float(np.corrcoef(a, b)[0, 1]) if n > 1 else None
        # 最小二乘比例 b ≈ k a
        k = float(np.dot(a, b) / (np.dot(a, a) + 1e-12))
        resid = b - k * a
        # 若 b = round(a/2) 则 2b 与 a 至多差 1
        d2 = np.abs(2 * b - a)
        rows.append({
            'pat_name': pi['name'], 'sf2_name': si['name'],
            'pat_samples': len(a), 'sf2_samples': len(b),
            'length_equal': bool(len(a) == len(b)),
            'pat_rate': pi['rate'], 'sf2_rate': si['rate'],
            'rate_equal': bool(pi['rate'] == si['rate']),
            'pat_root_midi': round(69 + 12 * np.log2(pi['root_hz'] / 440), 3),
            'sf2_root_midi': si['original_pitch'],
            'root_equal': bool(abs((69 + 12 * np.log2(pi['root_hz'] / 440)) - si['original_pitch']) < 0.05),
            'pat_loop': [pi['loop_start'], pi['loop_end']],
            'sf2_loop_abs': [si['loop_start'], si['loop_end']],
            'sf2_loop_rel': [si['loop_start'] - si['start'], si['loop_end'] - si['start']],
            'loop_start_diff': int(si['loop_start'] - si['start'] - pi['loop_start']),
            'loop_end_diff': int(si['loop_end'] - si['start'] - pi['loop_end']),
            'loop_equal': bool(si['loop_start'] - si['start'] == pi['loop_start'] and
                               si['loop_end'] - si['start'] == pi['loop_end']),
            'pcm_corr': corr,
            'gain_k': k,
            'resid_rms': float(np.sqrt(np.mean(resid ** 2))),
            'resid_max': float(np.max(np.abs(resid))),
            'twice_minus_pat_max': float(d2.max()),
            'twice_minus_pat_mean': float(d2.mean()),
            'exact_after_double': bool(d2.max() <= 1),
            'pat_pcm_sha256': hashlib.sha256(pi['pcm']).hexdigest(),
            'sf2_pcm_sha256': hashlib.sha256(si['pcm']).hexdigest(),
        })
    return rows


def main():
    import zipfile
    z = zipfile.ZipFile(ZIP)
    sf2 = load_sf2()
    out = {'sf2_sha256': hashlib.sha256(SF2.read_bytes()).hexdigest()}
    for pat_name, idx_start, count in [('acpiano.pat', 502, 10), ('britepno.pat', 0, 12)]:
        pats = pat_pcm(z.read(pat_name))
        rows = compare(pats, sf2[idx_start:idx_start + count])
        out[pat_name] = rows
        print(f'\n=== {pat_name} vs sf2 samples {idx_start}-{idx_start+count-1} ===')
        for r in rows:
            print(f" {r['pat_name']:>8}/{r['sf2_name']:>8} len={r['length_equal']} "
                  f"rate={r['rate_equal']} root={r['root_equal']} loop={r['loop_equal']} "
                  f"loopdiff={r['loop_start_diff']:+d}/{r['loop_end_diff']:+d} "
                  f"corr={r['pcm_corr']:.8f} k={r['gain_k']:.5f} "
                  f"2b-a max={r['twice_minus_pat_max']:.0f} exact2x={r['exact_after_double']}")
    (OUT / 'sample_homology.json').write_text(json.dumps(out, ensure_ascii=False, indent=2))
    # 汇总
    for k in ['acpiano.pat', 'britepno.pat']:
        rows = out[k]
        print(f"\n{k}: n={len(rows)} corr_min={min(r['pcm_corr'] for r in rows):.8f} "
              f"k_min={min(r['gain_k'] for r in rows):.5f} k_max={max(r['gain_k'] for r in rows):.5f} "
              f"all_len={all(r['length_equal'] for r in rows)} all_rate={all(r['rate_equal'] for r in rows)} "
              f"all_root={all(r['root_equal'] for r in rows)} all_loop={all(r['loop_equal'] for r in rows)} "
              f"all_exact2x={all(r['exact_after_double'] for r in rows)}")


if __name__ == '__main__':
    main()
