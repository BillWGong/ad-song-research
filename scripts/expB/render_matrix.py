# Public reproduction copy for the ad-song research repository.
# Private absolute paths and proxy settings were removed; all paths are repository-relative.
# See ../README.md for the required directory layout and external data.
# -*- coding: utf-8 -*-
"""受控渲染矩阵：TiMidity++ / WildMIDI × 5 个 GUS 钢琴音色 × 混响 × 力度。"""
import subprocess, pathlib, json, hashlib, time

ROOT = pathlib.Path(__file__).resolve().parents[2]
EXP = ROOT / 'experiments/B'
MIDI = ROOT / 'experiments/MIDI/expB'
CFG = EXP / 'cfg'
OUT = EXP / 'renders'
LOG = EXP / 'logs'
OUT.mkdir(parents=True, exist_ok=True)
LOG.mkdir(parents=True, exist_ok=True)
PATCHES = ['acpiano', 'britepno', 'epiano1', 'epiano2', 'synpiano']
MODES = {
    'tim_dry': ['timidity', '-EFreverb=d'],
    'tim_rev32': ['timidity', '-EFreverb=G,32'],
    'tim_rev96': ['timidity', '-EFreverb=G,96'],
    'tim_lin': ['timidity', '-EFreverb=G,32', '-EFresamp=l'],
    'wm_dry': ['wildmidi'],
    'wm_rev': ['wildmidi', '-b'],
}


def cmd_for(engine_args, cfg, midi, out):
    prog = engine_args[0]
    if prog == 'timidity':
        return ['timidity', '-Ow', '-o', str(out), '-s', '48000', '--output-stereo',
                *engine_args[1:], '-c', str(cfg), str(midi)]
    return ['wildmidi', '-o', str(out), '-r', '48000', *engine_args[1:],
            '-c', str(cfg), str(midi)]


def run(cmd, log):
    t0 = time.time()
    p = subprocess.run(cmd, capture_output=True, text=True)
    dt = time.time() - t0
    log.write_text(f"$ {' '.join(cmd)}\nexit={p.returncode} time={dt:.2f}s\n"
                   f"--- stdout ---\n{p.stdout}\n--- stderr ---\n{p.stderr}\n")
    return p.returncode, dt


def main():
    records = []
    jobs = []
    for pat in PATCHES:
        cfg = CFG / f'{pat}.cfg'
        for mode, args in MODES.items():
            if mode == 'tim_lin' and pat != 'acpiano':
                continue
            for vel in ['v90', 'vmap']:
                jobs.append((pat, mode, vel, MIDI / f'full_{vel}.mid', OUT / f'full_{pat}_{mode}_{vel}.wav'))
            for vel in ['v60', 'v75', 'v90', 'v105']:
                jobs.append((pat, mode, vel, MIDI / f'single_{vel}.mid', OUT / f'single_{pat}_{mode}_{vel}.wav'))
    for pat, mode, vel, midi, out in jobs:
        rc, dt = run(cmd_for(MODES[mode], CFG / f'{pat}.cfg', midi, out), LOG / f'{out.stem}.log')
        rec = {'patch': pat, 'mode': mode, 'velocity': vel, 'midi': midi.name,
               'wav': out.name, 'exit': rc, 'seconds': round(dt, 2),
               'bytes': out.stat().st_size if out.exists() else 0}
        if out.exists():
            rec['sha256'] = hashlib.sha256(out.read_bytes()).hexdigest()
        records.append(rec)
        print(rec, flush=True)
    (EXP / 'results' / 'render_matrix.json').write_text(json.dumps(records, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
