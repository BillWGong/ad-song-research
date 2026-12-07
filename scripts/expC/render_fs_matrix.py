# Public reproduction copy for the ad-song research repository.
# Private absolute paths and proxy settings were removed; all paths are repository-relative.
# See ../README.md for the required directory layout and external data.
# -*- coding: utf-8 -*-
"""FluidSynth 受控渲染矩阵（修正 -R/-C 参数陷阱，统一用 -o synth.*.active=0/1）。"""
import subprocess, pathlib, json, hashlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
EXP = ROOT / 'experiments/C'
SF2 = ROOT / 'data_external/eawpats/eawpats.sf2'
OUT = EXP / 'renders'
LOG = EXP / 'logs'
OUT.mkdir(parents=True, exist_ok=True)
LOG.mkdir(parents=True, exist_ok=True)
MIDI = ROOT / 'experiments/MIDI/expC'

SETTINGS = {
    'dry': {'rev': 0, 'cho': 0, 'suffix': 'cc91'},
    'rev': {'rev': 1, 'cho': 0, 'suffix': 'cc91'},
    'cho': {'rev': 0, 'cho': 1, 'suffix': 'cc93'},
    'revcho': {'rev': 1, 'cho': 1, 'suffix': 'cc91_93'},
}
TAGS = ['a_v90', 'a_vmap', 'i_v90', 'i_vmap']
BASE = {'a_v90': 'full_v90', 'a_vmap': 'full_vmap',
        'i_v90': 'full_indep_v90', 'i_vmap': 'full_indep_vmap'}


def run(cmd, log):
    p = subprocess.run(cmd, capture_output=True, text=True)
    log.write_text('$ ' + ' '.join(cmd) + f'\nexit={p.returncode}\n---stdout---\n{p.stdout}\n---stderr---\n{p.stderr}\n')
    return p.returncode


def main():
    recs = []
    for tag in TAGS:
        for fx, s in SETTINGS.items():
            out = OUT / f'fs_{tag}_{fx}.wav'
            mid = MIDI / f'{BASE[tag]}_{s["suffix"]}.mid'
            cmd = ['fluidsynth', '-ni', '-F', str(out), '-T', 'wav', '-r', '48000', '-g', '1.0',
                   '-o', f'synth.reverb.active={s["rev"]}',
                   '-o', f'synth.chorus.active={s["cho"]}',
                   str(SF2), str(mid)]
            rc = run(cmd, LOG / f'fs_{tag}_{fx}.log')
            rec = {'tag': tag, 'fx': fx, 'exit': rc, 'bytes': out.stat().st_size if out.exists() else 0,
                   'sha256': hashlib.sha256(out.read_bytes()).hexdigest() if out.exists() else None}
            recs.append(rec)
            print(rec, flush=True)
    # 长音（循环/包络）
    for fx, s in [('dry', SETTINGS['dry']), ('rev', SETTINGS['rev'])]:
        out = OUT / f'fs_long_{fx}.wav'
        cmd = ['fluidsynth', '-ni', '-F', str(out), '-T', 'wav', '-r', '48000', '-g', '1.0',
               '-o', f'synth.reverb.active={s["rev"]}', '-o', f'synth.chorus.active={s["cho"]}',
               str(SF2), str(ROOT / 'experiments/MIDI/expB/long_notes.mid')]
        rc = run(cmd, LOG / f'fs_long_{fx}.log')
        print(out.name, rc, out.stat().st_size if out.exists() else 0)
    (EXP / 'results' / 'fs_render_matrix.json').write_text(json.dumps(recs, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
