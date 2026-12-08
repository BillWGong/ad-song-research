#!/usr/bin/env python3
"""Experiment H Task 2: arrangement-mechanism fingerprints.

Reads results/expH/attacks.json and events_v2.json, snaps attacks to the
120 BPM 16th grid, and reports:

  * timing / quantisation statistics
  * per-bar rhythm cells and voicings
  * chord-tone selection, bass/inversion, register and doubling
  * same-root bar comparisons
  * ending behaviour
  * Monte-Carlo controls (random rhythm, random chord voicing, rule voicing,
    human-jitter timing)

The chord labels below are inferred from chroma analysis and the transcribed
bass; they are analysis hypotheses, not recovered MIDI data.
"""
import json
import math
import pathlib
import random
from collections import Counter, defaultdict

OUT = pathlib.Path("results/expH")
BAR = 2.0          # 120 BPM, 4/4
STEP = 0.125       # 16th note
CHORDS = {
    1: ("D", "m7", [2, 5, 9, 0], [4]),       # D F A C + E(9)
    2: ("D", "m7", [2, 5, 9, 0], [4]),
    3: ("G", "7", [7, 11, 2, 5], [9]),       # G B D F + A(9)
    4: ("G", "7", [7, 11, 2, 5], [9]),
    5: ("C", "maj7", [0, 4, 7, 11], [9, 2]),  # C E G B + A(6), D(9)
    6: ("C", "maj7", [0, 4, 7, 11], [9, 2]),
    7: ("C", "maj7", [0, 4, 7, 11], [9, 2]),
    8: ("C", "maj7", [0, 4, 7, 11], [9, 2]),
}
PC_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


def pc_name(p):
    return PC_NAMES[p % 12]


def snap(t):
    return round(t / STEP) * STEP


def core_notes(a, min_conf=0.5):
    return [n for n in a["notes_sounding"] if n <= 79]


def chord_tones(bar):
    root, qual, tones, ext = CHORDS[bar]
    return tones, ext


def main():
    attacks = json.loads((OUT / "attacks.json").read_text())
    events = json.loads((OUT / "events_v2.json").read_text())

    # add note-level confidence to attacks
    by_attack = defaultdict(dict)
    for e in events:
        by_attack[e["attack_id"]][e["pitch"]] = e

    rows = []
    for a in attacks:
        t = snap(a["time"])
        bar = int(t // BAR) + 1
        if bar < 1 or bar > 8:
            continue
        pos = int(round((t - (bar - 1) * BAR) / STEP))
        notes = [p for p in a["notes_sounding"] if p <= 79]
        confs = [by_attack[a["attack_id"]].get(p, {}).get("confidence", 0) for p in notes]
        notes_core = [p for p, c in zip(notes, confs) if c >= 0.5]
        if not notes_core:
            notes_core = notes
        if not notes_core:
            continue
        rows.append({
            "attack_id": a["attack_id"],
            "t": t,
            "bar": bar,
            "pos": pos,
            "flux": a["flux_strength"],
            "notes": sorted(notes_core),
            "all_notes": sorted(notes),
            "bass": min(notes_core),
            "top": max(notes_core),
        })

    # ---------- timing ----------
    raw_t = {a["attack_id"]: a["time"] for a in attacks}
    raw_resid = [abs(raw_t[r["attack_id"]] - r["t"]) for r in rows]
    iois = [round((rows[i + 1]["t"] - rows[i]["t"]) / STEP) for i in range(len(rows) - 1)]
    metrical = Counter()
    for r in rows:
        beat = (r["t"] % BAR) / 0.5
        if abs(beat - round(beat)) < 1e-6:
            metrical["beat"] += 1
        elif abs(beat * 2 - round(beat * 2)) < 1e-6:
            metrical["8th_offbeat"] += 1
        else:
            metrical["16th_offbeat"] += 1

    # ---------- per-bar ----------
    bars = {}
    for b in range(1, 9):
        rr = [r for r in rows if r["bar"] == b]
        if not rr:
            continue
        grid = 0
        for r in rr:
            grid |= 1 << r["pos"]
        union = sorted({p for r in rr for p in r["notes"]})
        pcs = sorted({p % 12 for p in union})
        tones, ext = chord_tones(b)
        ct = [p for p in union if p % 12 in tones]
        ex = [p for p in union if p % 12 in ext]
        nc = [p for p in union if p % 12 not in tones and p % 12 not in ext]
        bars[b] = {
            "attacks": [r["t"] for r in rr],
            "grid_bits": format(grid, "016b"),
            "positions": sorted(r["pos"] for r in rr),
            "union": union,
            "pitch_classes": [pc_name(p) for p in pcs],
            "chord": CHORDS[b][0] + CHORDS[b][1],
            "chord_tone_ratio": round(len(ct) / max(1, len(union)), 3),
            "extension_ratio": round(len(ex) / max(1, len(union)), 3),
            "non_chord": [pc_name(p) for p in nc],
            "bass_pcs": [pc_name(min(r["notes"])) for r in rr],
            "top_pcs": [pc_name(max(r["notes"])) for r in rr],
            "n_attacks": len(rr),
        }

    # ---------- per-attack voicing ----------
    voicings = []
    for r in rows:
        b = r["bar"]
        tones, ext = chord_tones(b)
        pcs = [p % 12 for p in r["notes"]]
        ct = sum(1 for p in pcs if p in tones)
        ex = sum(1 for p in pcs if p in ext)
        span = r["top"] - r["bass"]
        intervals = [r["notes"][i + 1] - r["notes"][i] for i in range(len(r["notes"]) - 1)]
        root_pc = {"D": 2, "G": 7, "C": 0}[CHORDS[b][0]]
        bass_pc = r["bass"] % 12
        if bass_pc == root_pc:
            inversion = "root"
        elif bass_pc == (root_pc + 3) % 12 or bass_pc == (root_pc + 4) % 12:
            inversion = "third"
        elif bass_pc == (root_pc + 7) % 12:
            inversion = "fifth"
        elif bass_pc == (root_pc + 10) % 12 or bass_pc == (root_pc + 11) % 12:
            inversion = "seventh"
        else:
            inversion = "other"
        voicings.append({
            "attack_id": r["attack_id"],
            "t": r["t"],
            "bar": b,
            "pos": r["pos"],
            "notes": r["notes"],
            "n": len(r["notes"]),
            "bass": r["bass"],
            "top": r["top"],
            "span": span,
            "interval_set": sorted(intervals),
            "doubled_pcs": [pc_name(p) for p, c in Counter(pcs).items() if c > 1],
            "chord_tone_ratio": round(ct / max(1, len(pcs)), 3),
            "extension_ratio": round(ex / max(1, len(pcs)), 3),
            "inversion": inversion,
            "root_in_bass": inversion == "root",
            "third_present": any(p % 12 in ((root_pc + 3) % 12, (root_pc + 4) % 12) for p in r["notes"]),
            "seventh_present": any(p % 12 in ((root_pc + 10) % 12, (root_pc + 11) % 12) for p in r["notes"]),
        })

    # ---------- same-root comparisons ----------
    def jacc(a, b):
        a, b = set(a), set(b)
        return round(len(a & b) / max(1, len(a | b)), 3)

    pairs = [(1, 2), (3, 4), (5, 6), (5, 7), (6, 8), (7, 8)]
    comp = []
    for i, j in pairs:
        if i not in bars or j not in bars:
            continue
        comp.append({
            "bars": [i, j],
            "rhythm_jaccard": jacc(bars[i]["positions"], bars[j]["positions"]),
            "pc_jaccard": jacc(bars[i]["pitch_classes"], bars[j]["pitch_classes"]),
            "exact_note_jaccard": jacc(bars[i]["union"], bars[j]["union"]),
            "n_attacks": [bars[i]["n_attacks"], bars[j]["n_attacks"]],
        })

    # ---------- exact voicing repeats ----------
    voice_sets = Counter(tuple(v["notes"]) for v in voicings)
    repeat_sets = {k: v for k, v in voice_sets.items() if v > 1}
    pcs_sets = Counter(tuple(sorted({p % 12 for p in v["notes"]})) for v in voicings)

    # ---------- ending ----------
    last = voicings[-1]
    tail = [v for v in voicings if v["t"] >= 14.0]
    ending = {
        "last_attack": last,
        "last_bar": bars.get(8),
        "tail_attacks": [{"t": v["t"], "notes": v["notes"]} for v in tail],
        "final_notes": last["notes"],
        "final_pcs": [pc_name(p) for p in last["notes"]],
        "last_two_rhythm": [v["pos"] for v in tail],
    }

    # ---------- controls ----------
    random.seed(7)
    # random rhythm: same per-bar density, uniform 16th positions
    rand_rhythm = {}
    for b in range(1, 9):
        k = bars[b]["n_attacks"] if b in bars else 4
        rand_rhythm[b] = sorted(random.sample(range(16), min(k, 16)))
    rand_rhythm_j = []
    for i, j in pairs:
        if i in rand_rhythm and j in rand_rhythm:
            rand_rhythm_j.append(jacc(rand_rhythm[i], rand_rhythm[j]))

    # random voicings: same number of notes per attack, sampled from chord pcs
    rand_spans, rand_ct, rand_jump = [], [], []
    for v in voicings:
        tones, ext = chord_tones(v["bar"])
        pool = tones + ext
        k = v["n"]
        chosen = [random.choice(pool) for _ in range(k)]
        # place around the observed register, root position-ish
        root_pc = {"D": 2, "G": 7, "C": 0}[CHORDS[v["bar"]][0]]
        notes = sorted(48 + ((x - root_pc) % 12) + 12 * random.randint(0, 1) for x in chosen)
        rand_spans.append(max(notes) - min(notes))
        rand_ct.append(sum(1 for p in notes if p % 12 in tones) / len(notes))

    # rule voicing: rootless close position 3-5-7-9, bass root
    rule_spans, rule_ct = [], []
    for v in voicings:
        root_pc = {"D": 2, "G": 7, "C": 0}[CHORDS[v["bar"]][0]]
        # rootless: 3,5,7,9 above middle C
        ivs = [4, 7, 10, 14] if CHORDS[v["bar"]][1] in ("7",) else [4, 7, 11, 14]
        if CHORDS[v["bar"]][1].startswith("m"):
            ivs = [3, 7, 10, 14]
        notes = [root_pc + 48] + [root_pc + 48 + i for i in ivs]
        rule_spans.append(max(notes) - min(notes))
        tones, ext = chord_tones(v["bar"])
        rule_ct.append(sum(1 for p in notes if p % 12 in tones) / len(notes))

    # human jitter: add gaussian timing noise to the snapped grid
    def jitter_stats(sigma):
        vals = []
        for r in rows:
            t = r["t"] + random.gauss(0, sigma)
            vals.append(abs(t - round(t / STEP) * STEP))
        return {"median_ms": round(1000 * sorted(vals)[len(vals) // 2], 1),
                "p90_ms": round(1000 * sorted(vals)[int(len(vals) * .9)], 1),
                "frac_under_30ms": round(sum(v < .03 for v in vals) / len(vals), 2)}

    controls = {
        "random_rhythm_pair_jaccard_mean": round(sum(rand_rhythm_j) / max(1, len(rand_rhythm_j)), 3),
        "target_rhythm_pair_jaccard_mean": round(sum(c["rhythm_jaccard"] for c in comp) / max(1, len(comp)), 3),
        "random_voicing_span_mean": round(sum(rand_spans) / max(1, len(rand_spans)), 2),
        "target_span_mean": round(sum(v["span"] for v in voicings) / len(voicings), 2),
        "random_voicing_chord_tone_mean": round(sum(rand_ct) / max(1, len(rand_ct)), 3),
        "target_chord_tone_mean": round(sum(v["chord_tone_ratio"] for v in voicings) / len(voicings), 3),
        "rule_voicing_span_mean": round(sum(rule_spans) / max(1, len(rule_spans)), 2),
        "rule_voicing_chord_tone_mean": round(sum(rule_ct) / max(1, len(rule_ct)), 3),
        "human_jitter_10ms": jitter_stats(.010),
        "human_jitter_20ms": jitter_stats(.020),
        "target_raw_grid_residual": {
            "median_ms": round(1000 * sorted(raw_resid)[len(raw_resid) // 2], 1),
            "p90_ms": round(1000 * sorted(raw_resid)[int(len(raw_resid) * .9)], 1),
            "frac_under_30ms": round(sum(x < .03 for x in raw_resid) / len(raw_resid), 2),
        },
    }

    result = {
        "n_attacks": len(rows),
        "n_events": len(events),
        "timing": {
            "step_s": STEP,
            "raw_residual": controls["target_raw_grid_residual"],
            "ioi_16th_counts": dict(sorted(Counter(iois).items())),
            "metrical": dict(metrical),
            "ioi_multiple_of_2_16ths": round(sum(i % 2 == 0 for i in iois) / max(1, len(iois)), 3),
            "ioi_multiple_of_4_16ths": round(sum(i % 4 == 0 for i in iois) / max(1, len(iois)), 3),
        },
        "bars": bars,
        "voicings": voicings,
        "same_root_comparison": comp,
        "repeats": {
            "exact_voicing_sets_repeated": {str(k): v for k, v in repeat_sets.items()},
            "n_distinct_voicings": len(voice_sets),
            "n_distinct_pc_sets": len(pcs_sets),
            "most_common_pc_sets": [
                {"pcs": [pc_name(p) for p in k], "n": v}
                for k, v in pcs_sets.most_common(5)
            ],
        },
        "ending": ending,
        "controls": controls,
        "chord_labels": {str(k): {"root": v[0], "quality": v[1],
                                  "chord_tones": [pc_name(x) for x in v[2]],
                                  "extensions": [pc_name(x) for x in v[3]]}
                         for k, v in CHORDS.items()},
    }
    (OUT / "mechanism_fingerprints.json").write_text(json.dumps(result, indent=2))
    print(json.dumps({k: result[k] for k in
                      ["n_attacks", "n_events", "timing", "same_root_comparison",
                       "repeats", "ending", "controls"]}, indent=2, ensure_ascii=False)[:8000])


if __name__ == "__main__":
    main()
