# Public reproduction copy for the ad-song research repository.
# Private absolute paths and proxy settings were removed; all paths are repository-relative.
# See ../README.md for the required directory layout and external data.
# -*- coding: utf-8 -*-
"""生成实验 B 的 MIDI：完整混音（固定力度/幅度映射力度）与单音测试序列。"""
import json, pathlib
import mido

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / 'experiments/MIDI/expB'
OUT.mkdir(parents=True, exist_ok=True)
NOTES = json.loads((ROOT / 'outputs/deep_audio/strong_inferred_notes.json').read_text())
BPM = 120
TPB = 480
TICKS_PER_SEC = TPB * BPM / 60.0


def sec2tick(s):
    return int(round(s * TICKS_PER_SEC))


def build(note_list, path, total=18.2, pedal=False):
    mid = mido.MidiFile(ticks_per_beat=TPB)
    tr = mido.MidiTrack()
    mid.tracks.append(tr)
    tr.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(BPM), time=0))
    events = []
    by_pitch = {}
    for n in note_list:
        by_pitch.setdefault(n['pitch'], []).append(n['time'])
    for p in by_pitch:
        by_pitch[p].sort()
    for n in note_list:
        t = n['time']
        nxt = [x for x in by_pitch[n['pitch']] if x > t + 0.05]
        dur = min(1.2, (nxt[0] - t) if nxt else 1.2)
        dur = max(0.25, dur)
        events.append((t, 1, n['pitch'], n['velocity']))
        events.append((t + dur, 0, n['pitch'], 0))
    if pedal:
        events.append((0.0, 2, 64, 127))
        events.append((total - 0.2, 2, 64, 0))
    events.sort(key=lambda e: (e[0], 0 if e[1] == 0 else 1))
    last = 0
    for t, kind, a, b in events:
        tick = sec2tick(t)
        dt = max(0, tick - last)
        last = tick
        if kind == 2:
            tr.append(mido.Message('control_change', channel=0, control=a, value=b, time=dt))
        else:
            tr.append(mido.Message('note_on' if kind else 'note_off', channel=0,
                                   note=a, velocity=b, time=dt))
    tr.append(mido.MetaMessage('end_of_track', time=sec2tick(0.3)))
    mid.save(path)


def main():
    v90 = [dict(n, velocity=90) for n in NOTES]
    amax = max(n['amplitude'] for n in NOTES)
    vmap = [dict(n, velocity=int(round(40 + 65 * n['amplitude'] / amax))) for n in NOTES]
    build(v90, OUT / 'full_v90.mid')
    build(vmap, OUT / 'full_vmap.mid')
    build(v90, OUT / 'full_v90_pedal.mid', pedal=True)
    # 单音测试序列：每个音 2.2s 间隔，1.6s 时值
    test_pitches = [65, 71, 72, 76]
    for v in [60, 75, 90, 105]:
        seq = [{'time': i * 2.2 + 0.1, 'pitch': p, 'amplitude': 1.0, 'velocity': v}
               for i, p in enumerate(test_pitches)]
        build(seq, OUT / f'single_v{v}.mid', total=9.5)
    meta = {'bpm': BPM, 'ticks_per_beat': TPB, 'notes': len(NOTES),
            'test_pitches': test_pitches,
            'velocity_variants': ['v90', 'vmap'],
            'durations': 'min(1.2s, next same pitch), >=0.25s'}
    (OUT / 'midi_meta.json').write_text(json.dumps(meta, indent=2))
    print(meta)


if __name__ == '__main__':
    main()
