# Public reproduction copy for the ad-song research repository.
# Private absolute paths and proxy settings were removed; all paths are repository-relative.
# See ../README.md for the required directory layout and external data.
# -*- coding: utf-8 -*-
"""最小 SF2 (SoundFont 2) 解析器：INFO、pdta 层级、生成器、采样头与 PCM 哈希。
   仅使用标准库，便于复现。"""
import struct, json, hashlib, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
SF2 = ROOT / 'data_external/eawpats/eawpats.sf2'
OUT = ROOT / 'results/expC'
OUT.mkdir(parents=True, exist_ok=True)

GEN_NAMES = {
    0: 'startAddrsOffset', 1: 'endAddrsOffset', 2: 'startloopAddrsOffset',
    3: 'endloopAddrsOffset', 4: 'startAddrsCoarseOffset', 5: 'modLfoToPitch',
    6: 'vibLfoToPitch', 7: 'modEnvToPitch', 8: 'initialFilterFc',
    9: 'initialFilterQ', 10: 'modLfoToFilterFc', 11: 'modEnvToFilterFc',
    12: 'endAddrsCoarseOffset', 13: 'modLfoToVolume', 15: 'chorusEffectsSend',
    16: 'reverbEffectsSend', 17: 'pan', 21: 'delayModLFO', 22: 'freqModLFO',
    23: 'delayVibLFO', 24: 'freqVibLFO', 25: 'delayModEnv', 26: 'attackModEnv',
    27: 'holdModEnv', 28: 'decayModEnv', 29: 'sustainModEnv', 30: 'releaseModEnv',
    31: 'keynumToModEnvHold', 32: 'keynumToModEnvDecay', 33: 'delayVolEnv',
    34: 'attackVolEnv', 35: 'holdVolEnv', 36: 'decayVolEnv', 37: 'sustainVolEnv',
    38: 'releaseVolEnv', 39: 'keynumToVolEnvHold', 40: 'keynumToVolEnvDecay',
    41: 'instrument', 43: 'keyRange', 44: 'velRange', 45: 'startloopAddrsCoarseOffset',
    46: 'keynum', 47: 'velocity', 48: 'initialAttenuation', 50: 'endloopAddrsCoarseOffset',
    51: 'coarseTune', 52: 'fineTune', 53: 'sampleID', 54: 'sampleModes',
    55: 'scaleTuning', 56: 'exclusiveClass', 57: 'overridingRootKey', 58: 'endOper',
}
SAMPLE_TYPES = {1: 'mono', 2: 'right', 4: 'left', 8: 'link', 0x8000: 'ROM'}


def chunks(data, start, end):
    o = start
    while o + 8 <= end:
        cid = data[o:o + 4].decode('latin1')
        size = struct.unpack_from('<I', data, o + 4)[0]
        body = o + 8
        yield cid, body, size
        o = body + size + (size & 1)


def parse_list(data, o, size):
    typ = data[o:o + 4].decode('latin1')
    out = {}
    for cid, b, s in chunks(data, o + 4, o + size):
        out.setdefault(typ, {})[cid] = data[b:b + s]
    return typ, out[typ]


def parse_info(d):
    out = {}
    for cid, b, s in chunks(d, 0, len(d)):
        out[cid] = d[b:b + s].rstrip(b'\x00').decode('latin1', 'replace')
    return out


def parse_phdr(d):
    out = []
    n = len(d) // 38
    for i in range(n):
        o = i * 38
        name = d[o:o + 20].split(b'\x00')[0].decode('latin1', 'replace')
        preset, bank, bag = struct.unpack_from('<HHH', d, o + 20)
        out.append({'name': name, 'preset': preset, 'bank': bank, 'bag': bag})
    return out


def parse_bag(d, rec=4):
    return [{'gen': struct.unpack_from('<H', d, i * rec)[0],
             'mod': struct.unpack_from('<H', d, i * rec + 2)[0]} for i in range(len(d) // rec)]


def parse_gen(d):
    out = []
    for i in range(len(d) // 4):
        oper, amount = struct.unpack_from('<Hh', d, i * 4)
        out.append({'oper': oper, 'name': GEN_NAMES.get(oper, f'gen{oper}'), 'amount': amount})
    return out


def parse_inst(d):
    out = []
    for i in range(len(d) // 22):
        o = i * 22
        out.append({'name': d[o:o + 20].split(b'\x00')[0].decode('latin1', 'replace'),
                    'bag': struct.unpack_from('<H', d, o + 20)[0]})
    return out


def parse_shdr(d):
    out = []
    for i in range(len(d) // 46):
        o = i * 46
        name = d[o:o + 20].split(b'\x00')[0].decode('latin1', 'replace')
        start, end, ls, le, rate, pitch, corr, link, typ = struct.unpack_from('<IIIIIBbHH', d, o + 20)
        out.append({'index': i, 'name': name, 'start': start, 'end': end,
                    'loop_start': ls, 'loop_end': le, 'sample_rate': rate,
                    'original_pitch': pitch, 'pitch_correction': corr,
                    'sample_link': link, 'sample_type': SAMPLE_TYPES.get(typ, str(typ)),
                    'sample_type_raw': typ, 'samples': end - start})
    return out


def zone_gens(gen_list, bag_start, bag_end):
    return gen_list[bag_start:bag_end]


def main():
    data = SF2.read_bytes()
    assert data[:4] == b'RIFF' and data[8:12] == b'sfbk'
    info = {}
    lists = {}
    for cid, b, s in chunks(data, 12, len(data)):
        if cid == 'LIST':
            typ, sub = parse_list(data, b, s)
            lists[typ] = sub
    info = parse_info(lists['INFO']['INFO']) if 'INFO' in lists['INFO'] else {}
    pdta = lists['pdta']
    phdr = parse_phdr(pdta['phdr'])
    pbag = parse_bag(pdta['pbag'])
    pgen = parse_gen(pdta['pgen'])
    inst = parse_inst(pdta['inst'])
    ibag = parse_bag(pdta['ibag'])
    igen = parse_gen(pdta['igen'])
    shdr = parse_shdr(pdta['shdr'])
    smpl = lists['sdta']['smpl']

    # 预设层级
    presets = []
    for i, p in enumerate(phdr[:-1]):
        bag_start = p['bag']
        bag_end = phdr[i + 1]['bag']
        pzones = []
        for bi in range(bag_start, bag_end):
            g0 = pbag[bi]['gen']
            g1 = pbag[bi + 1]['gen'] if bi + 1 < len(pbag) else len(pgen)
            pzones.append(pgen[g0:g1])
        presets.append({'name': p['name'], 'preset': p['preset'], 'bank': p['bank'],
                        'zones': pzones})
    instruments = []
    for i, ins in enumerate(inst[:-1]):
        bag_start = ins['bag']
        bag_end = inst[i + 1]['bag']
        izones = []
        for bi in range(bag_start, bag_end):
            g0 = ibag[bi]['gen']
            g1 = ibag[bi + 1]['gen'] if bi + 1 < len(ibag) else len(igen)
            izones.append(igen[g0:g1])
        instruments.append({'name': ins['name'], 'zones': izones})

    # 找到钢琴 preset：bank 0, program 0；同时列出所有含 piano 的 preset
    piano_presets = [p for p in presets if 'piano' in p['name'].lower()]
    # 采样 PCM 哈希
    for s in shdr:
        a, b = s['start'] * 2, s['end'] * 2
        pcm = smpl[a:b]
        s['pcm_sha256'] = hashlib.sha256(pcm).hexdigest()
        s['pcm_md5'] = hashlib.md5(pcm).hexdigest()
        s['pcm_bytes'] = len(pcm)

    out = {
        'sf2_path': str(SF2.relative_to(ROOT)),
        'sf2_bytes': len(data),
        'sf2_sha256': hashlib.sha256(data).hexdigest(),
        'sf2_md5': hashlib.md5(data).hexdigest(),
        'info': info,
        'preset_count': len(presets) - 1 if presets and presets[-1]['name'] == 'EOP' else len(presets),
        'presets': presets,
        'instruments': instruments,
        'samples': shdr,
        'piano_presets': piano_presets,
        'smpl_bytes': len(smpl),
    }
    (OUT / 'sf2_structure.json').write_text(json.dumps(out, ensure_ascii=False, indent=2))
    print('SF2', out['sf2_bytes'], out['sf2_sha256'])
    print('INFO', info)
    print('presets', len(presets), 'instruments', len(instruments), 'samples', len(shdr))
    print('\nPresets containing piano:')
    for p in piano_presets:
        print(' ', p['bank'], p['preset'], repr(p['name']), 'zones', len(p['zones']))
    print('\nFirst 12 presets:')
    for p in presets[:12]:
        print(' ', p['bank'], p['preset'], repr(p['name']), 'zones', len(p['zones']))
    print('\nFirst 12 samples:')
    for s in shdr[:12]:
        print(' ', s['index'], repr(s['name']), s['samples'], 'rate', s['sample_rate'],
              'root', s['original_pitch'], 'loop', s['loop_start'], s['loop_end'],
              'type', s['sample_type'], 'link', s['sample_link'], s['pcm_sha256'][:10])
    # 统计立体声
    stereo = [s for s in shdr if s['sample_type'] in ('left', 'right')]
    print('\nstereo-linked samples', len(stereo),
          'left', sum(1 for s in stereo if s['sample_type'] == 'left'),
          'right', sum(1 for s in stereo if s['sample_type'] == 'right'))


if __name__ == '__main__':
    main()
