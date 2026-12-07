# 实验 A：真实 MIDI 渲染复核（摘要）

> 本文件是实验 A 的公开摘要。实验 A 没有独立的长报告；其原始数值保存在 `results/first_chord_waveform_test.json`、`first_chord_two_note_fit.json`、`pat_fit_summary.json`、`inferred_notes.json`。后续实验 B/C 对 A 的结论有重要修正，阅读时必须以 [实验 B](../B/experiment_B_report.md) 与 [实验 C](../C/experiment_C_report.md) 为准。

## 目的

在 48 kHz 原始文件上，用 EAWPATS 钢琴 + TiMidity 渲染一份“近似转录 MIDI”，检验能否同时复现目标的频谱、起音、衰减与立体声宽度。回答“怎么做的”，不回答“谁做的”。

## 环境与参数

| 项目 | 设置 |
|---|---|
| 引擎 | TiMidity++ 2.15.0 |
| 音色 | `acpiano.pat`、`britepno.pat`；对照 `epiano1/epiano2/synpiano/honky` |
| 采样率 | 48,000 Hz |
| 输出 | 16-bit 立体声 |
| MIDI | 从目标音频用 acpiano 频谱模板 NNLS 得到的近似转录（约 144 个强音符）；**不是原始 MIDI** |
| 力度 | 50/70/90/110；vmap（按音符幅度映射 40–105） |
| 混响 | Freeverb 0/32/64/96/127 |
| 特殊 MIDI | D2+C3、CC64 踏板、完整 Dm9 排列 |

## 主要数据

| 指标 | 目标 | acpiano | britepno |
|---|---|---|---|
| 全曲波形 NCC | — | +0.1436 | −0.1030 |
| log-mel 距离 | — | 0.8949 | 0.8925 |
| 频谱质心 | 877.5 Hz | 904.8 Hz | 1320.5 Hz |
| 四频段能量（0–200/200–800/800–2500/2500–8000 Hz） | [0.0921, 0.6079, 0.2918, 0.0073] | [0.0759, 0.6307, 0.2842, 0.0073] | [0.1764, 0.5570, 0.2338, 0.0312] |
| 首和弦 NCC | — | +0.4576 | +0.2697 |
| 力度 110 质心 | — | 951.5 Hz | 1556.6 Hz |
| 完整 Dm9 质心 | — | 907.8 Hz | — |
| 首和弦衰减 | −0.264 /s | −1.571 /s | −1.206 /s |
| 完整 Dm9 衰减 | −0.264 /s | −1.051 /s | — |
| crest factor | 4.38 | 4.61 | 4.52 |

Freeverb 扫描：side/mid≈0.09（G,32）时 decay=−1.599/s；要把 decay 拉到 −0.26/s 需要 side/mid≈0.27（G,127 时 decay=−0.92/s）。**没有档位能同时匹配目标的衰减与立体声宽度。**

## 当时结论

- `acpiano` 的频谱质心、频段平衡、首和弦 NCC 明显优于 `britepno`，是最接近的已测音色；
- 简单 TiMidity + Freeverb 不能复现目标的“慢衰减 + side/mid”组合；
- 因此“EAWPATS acpiano”只能写“最接近的候选，未完全复现”。

## 后续实验的修正（必须一起阅读）

1. **“目标衰减很慢/远慢于 acpiano”撤回**：实验 B 发现 0.12–0.80 s 事件窗受重叠音污染，衰减不可测；16.1–17.8 s 尾段是淡出，且目标比 acpiano dry 更快。
2. **“立体声 SF2 变体”否定**：实验 C 确认 SF2 579 条真实采样全部 mono，dry side/mid=0。
3. **“简单 Freeverb 不匹配”仍成立，但解释改变**：目标宽度更像混响/去相关，而不是简单 Haas；中等 Freeverb + MP3 可匹配全局统计，但尾段不像长混响。
4. **“acpiano 最接近”被加强**：实验 B 用六事件谐波包络、两套 MIDI、阳性/阴性对照，把 H1 提升到“中等偏强支持”。

## 复现

脚本见 `scripts/expB/`（实验 A 的模板转录与首和弦检查由 `patch_inventory.py`、`transcribe_independent.py`、`build_midi.py`、`render_matrix.py`、`analyze_events.py` 及 `results/` 中的 A 数据共同覆盖）。原始工作目录中的 `deep_audio` 脚本未全部纳入公开仓库；本仓库保留其结果 JSON。