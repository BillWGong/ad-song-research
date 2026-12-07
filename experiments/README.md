# 实验索引

| 实验 | 内容 | 文件 |
|---|---|---|
| A | 48 kHz 原始文件的真实 MIDI 渲染复核（EAWPATS + TiMidity） | [A/README.md](A/README.md) |
| B | 底层采样特征鉴定：独立转录、六事件、阳性/阴性对照 | [B/experiment_B_report.md](B/experiment_B_report.md) |
| C | SoundFont 转换谱系：EAWPATS 12 vs eawpats.sf2、三引擎对照 | [C/experiment_C_report.md](C/experiment_C_report.md) |
| 勘误 | 实验 C 对实验 B 的 10 项修正 | [ERRATA.md](ERRATA.md) |

实验 A 的原始数值保存在 `../results/`（`first_chord_*.json`、`pat_fit_summary.json`、`inferred_notes.json`）；实验 B/C 的结构化结果分别在 `../results/expB/`、`../results/expC/`。研究生成的近似转录 MIDI 在 [MIDI/](MIDI/)，**不是原始 MIDI**。
