# 实验索引

| 实验 | 内容 | 报告 / 入口 | 结构化结果 |
|---|---|---|---|
| A | 48 kHz 原始文件的真实 MIDI 渲染复核（EAWPATS + TiMidity） | [A/README.md](A/README.md) | `../results/` |
| B | 底层采样特征鉴定：独立转录、六事件、阳性/阴性对照 | [B/experiment_B_report.md](B/experiment_B_report.md) | `../results/expB/` |
| C | SoundFont 转换谱系：EAWPATS 12 vs eawpats.sf2、三引擎对照 | [C/experiment_C_report.md](C/experiment_C_report.md) | `../results/expC/` |
| D | 穿山甲 Renderer、Material Center mock、SolMiRe、编码链 | [D/REPORT_D.md](D/REPORT_D.md) | `../results/expD/` |
| E | Mock 素材包来源鉴定、2020 demo 迁移、`game.mp4` 上游 | [E/REPORT_E.md](E/REPORT_E.md) | `../results/expE/` |
| F | 历史音频库存复核、BV1Gs4y1d7t6 短片段匹配与 E/F 冲突 | [F/REPORT_F.md](F/REPORT_F.md) | `../results/expF/` |
| G | Lakh MIDI 子集检索、ChordPulse/MMA 模板对照 | [G/REPORT_G.md](G/REPORT_G.md) | `../results/expG/` |
| H | 时间网格、和声、节奏型与生成机制逆向 | [H/REPORT_H.md](H/REPORT_H.md) | `../results/expH/` |
| I | Impro-Visor 10.2 历史伴奏算法定向验证 | [../REPORT.md](../REPORT.md) §18；[I/improvisor_style_check.py](I/improvisor_style_check.py) | `../results/expI/` |
| 勘误 | B/C、E/F、G/H/I 的追加式修正 | [ERRATA.md](ERRATA.md) | — |

实验 A 的原始数值保存在 `../results/`（`first_chord_*.json`、`pat_fit_summary.json`、`inferred_notes.json`）；研究生成的近似转录 MIDI 在 [MIDI/](MIDI/)，**不是原始 MIDI**。

第三方原始音频、视频、MIDI、音色库与大型数据集不随仓库分发；`experiments/D/raw/`、`experiments/E/raw/`、`experiments/F/raw/` 已被 `.gitignore` 排除。`results/expG/review/` 仅保留我们自己的候选索引 `index.json`（名称、哈希、分数），其中的第三方 `.mid` / `.wav` 复核片段不发布。
