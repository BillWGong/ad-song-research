# Public reproduction copy for the ad-song research repository.
# Private absolute paths and proxy settings were removed; all paths are repository-relative.
# See ../README.md for the required directory layout and external data.
# -*- coding: utf-8 -*-
"""EAWPATS GUS .pat 取证：采样率、loop 点、根音、采样数据哈希、跨音色共享采样。"""
import zipfile, struct, hashlib, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
ZIP = ROOT / 'data_external/eawpats/eawpats.zip'
OUT = ROOT / 'results/expB'
OUT.mkdir(parents=True, exist_ok=True)

TARGETS = ['acpiano.pat', 'britepno.pat', 'epiano1.pat', 'epiano2.pat', 'synpiano.pat']


def parse_pat(data):
    """GUS GF1 patch。instrument header 96B: name[8], size@8, loop_start@12,
    loop_end@16, rate(H)@20, low@22, high@26, root@30 (milliHz), data@+96."""
    insts = []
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
        sample = data[off + 96: off + 96 + size]
        insts.append({
            'name': name,
            'offset': off,
            'data_offset': off + 96,
            'size_bytes': size,
            'samples_16bit': size // 2,
            'loop_start': loop_start,
            'loop_end': loop_end,
            'loop_len_samples': loop_end - loop_start,
            'loop_len_sec': round((loop_end - loop_start) / rate, 6) if rate else None,
            'rate': rate,
            'low_hz': round(lo / 1000, 3),
            'high_hz': round(hi / 1000, 3),
            'root_hz': round(root / 1000, 3),
            'sample_sha256': hashlib.sha256(sample).hexdigest(),
            'sample_md5': hashlib.md5(sample).hexdigest(),
        })
        off += 96 + size
    return insts


def main():
    z = zipfile.ZipFile(ZIP)
    names = [n for n in z.namelist() if n.lower().endswith('.pat')]
    result = {'archive_sha256': hashlib.sha256(ZIP.read_bytes()).hexdigest(),
              'archive_size': ZIP.stat().st_size,
              'pat_count_total': len(names),
              'patches': {}}
    hash_to_owner = {}
    for t in TARGETS:
        data = z.read(t)
        insts = parse_pat(data)
        result['patches'][t] = {
            'sha256': hashlib.sha256(data).hexdigest(),
            'size': len(data),
            'instruments': insts,
        }
        for ins in insts:
            hash_to_owner.setdefault(ins['sample_sha256'], []).append(f"{t}:{ins['name']}")
    # 跨音色完全相同的采样块
    shared = {h: v for h, v in hash_to_owner.items() if len(v) > 1}
    result['cross_patch_identical_samples'] = shared
    (OUT / 'patch_inventory.json').write_text(json.dumps(result, ensure_ascii=False, indent=2))
    for t, info in result['patches'].items():
        print(f"\n=== {t} sha256={info['sha256'][:16]} insts={len(info['instruments'])} ===")
        for i in info['instruments']:
            print(f" {i['name']:>6} rate={i['rate']:>5} root={i['root_hz']:>8.2f}Hz "
                  f"range={i['low_hz']:.1f}-{i['high_hz']:.1f}Hz "
                  f"len={i['samples_16bit']:>7} loop={i['loop_start']}-{i['loop_end']} "
                  f"({i['loop_len_sec']}s) sha={i['sample_sha256'][:10]}")
    print('\nshared identical samples:', len(shared))


if __name__ == '__main__':
    main()
