# 实验 H：新增发现

以下只记录本轮相对于 A–G 的新增内容。置信度为证据判断，不是统计概率。

## F1 时间网格修正（高置信）

42 个可检测攻击全部落在 120 BPM 的 0.25 秒网格上：中位偏差 3.0 ms，p90 3 ms，最大 6 ms。IOI 只有 0.25 s 或 0.50 s，没有 16 分反拍攻击。文件起点与网格相位对齐（t=0 是拍点）。

旧 `strong_inferred_notes.json` 的时间相对同一网格中位偏差 75 ms；旧报告中的“0.08 秒偏移、21 ms 误差”由 372 ms NNLS 窗的峰值滞后造成。

证据：`results/expH/attacks.json`、`results/expH/mechanism_fingerprints.json` 的 `timing`。

## F2 8 小节和声图（高置信）

Dm7/Dm9（1–2 小节）→ G7/G9（3–4 小节）→ Cmaj7/C6（5–8 小节）；低音按两小节聚合为 D–G–C–C；最后为 Cmaj7，最高声部 B。逐拍 chroma、逐小节音级统计和模板转录三者一致。

证据：`results/expH/sonority_grid.json`、`results/expH/mechanism_fingerprints.json` 的 `bars`、`chord_labels`。

## F3 每拍骨架与逐小节变奏（高置信）

第 1 小节第 1 拍的和弦在 t=0 已处于发声状态，攻击瞬态不在文件内。第 4 小节第 3 拍是 7.0 秒的弱重击，未加入 42 攻击表；计入后，第 2–8 小节都有 0/4/8/12（四分音符）骨架，反拍是可选的八分添加。8 小节有 7 种不同节奏型，唯一的完全相同是第 2、6 小节，但和声不同。第 7、8 小节音高集合 Jaccard 0.83，节奏 Jaccard 仅 0.50。

解释：相同根音段落内音高材料稳定、节奏逐小节变化；节奏型与和声不是逐小节绑定。不是单小节固定 loop。

证据：`results/expH/mechanism_fingerprints.json` 的 `bars`、`same_root_comparison`、`repeats`。

## F4 Rootless/壳式和弦与低音接近音（中置信）

检测音约 95% 为和弦音或 9/6 扩展；右手常见 3–5 个音的无根音排列；低音/最低声部在根、三、五、七级之间移动，第 4 拍反拍常见 A→G、B→C 的接近音。由于模板漏检，音符数和跨度只能视为下限。

证据：`results/expH/events_v2.json`、`results/expH/sonority_grid.json`。

## F5 结尾与文件长度（高置信）

最后攻击 15.747 s（C4+B4），16.0 s 后自然衰减，17.25 s 后数字静音；文件 18.084 s = 8 小节 16 s + 约 1.25 s 尾音 + 约 0.8 s 静音。固定 8 小节长度，不是开放式结尾。

证据：`results/expH/mechanism_fingerprints.json` 的 `ending`；尾部 RMS 见 `EVIDENCE.md`。

## F6 机制对照（中置信）

- 目标时间 p90 3 ms；10 ms 人工抖动 p90 约 13.5 ms，20 ms 抖动 p90 约 37.0 ms。发布音频明显经过量化。
- 随机节奏的同根音 Jaccard 均值 0.238，目标 0.587；随机和弦排列的跨度均值 11.2 半音，目标约 18；规则 rootless 排列跨度 14 半音。目标跨度更大，可能与双手/低音分离有关，不能据此识别软件。
- 模板落点密集时 Jaccard 可达 0.8–1.0，说明“节奏密集”本身没有鉴别力。

证据：`results/expH/mechanism_fingerprints.json` 的 `controls`。

## F7 工具核查为阴性/部分重合（高置信的阴性）

- MMA v16.06 的 evansish、bossanova、modernjazz、pianoballad、jazzcombo、slowjazz 默认 Chord-Piano 序列均不能复现目标的每拍密度 + 逐小节变化 + 直八分。
- ChordPulse Bossa Nova 固定 4 小节型平均 Jaccard 0.551（第 8 小节 0.833），是最接近的固定型，但默认 140 BPM 且不逐小节变化；Swing - 2 Feel 为 12 步 swing 网格（0.207）；Steady Beat 的高分是密度假象。
- 没有找到能同时解释以下五项的具体历史实现：8 小节 ii–V–I、直八分量化、每拍骨架、逐小节节奏变化、低音接近音。未确认任何具体工具。

证据：`results/expH/tool_checks.json`；MMA 样式 URL 与 SHA-256 见同文件。

## F8 技术瓶颈（结论）

MP3 不含 MIDI 轨道、力度、note-off 或音源元数据；该编曲是通用的 ii–V–I 爵士钢琴伴奏。现有可验证默认样式无唯一匹配，专有工具无法核对源码/默认输出。仅凭音频继续枚举软件不会提高识别率，按用户停止条件停止。

## F9 Impro-Visor 10.2 定向核查为阴性（高置信的阴性）

GitHub 仓库只有 `master` 分支，HEAD 为 `550bbb5`（2019-06-19），README 标注 Version 10.2（2019-06-12）；无 tags/releases，属于 2022 前源码快照。

- 145 个发行样式中 104 个 `comp-swing=0.5`，其余 41 个为 0.55–0.67。`Part.makeSwing` 把半拍起音移到 `beatValue × comp-swing`；120 BPM 下 0.55/0.60/0.65/0.67 分别偏晚 25/50/75/83 ms，超过目标 6 ms 容差。覆盖 4 个以上目标小节的样式全部为 0.55–0.67；swing-* 爵士 comping 样式均为 0.67，直接排除。
- 直拍样式逐小节枚举最多精确覆盖 3/8 个目标小节（oldtime1-A，非爵士）；放宽相位后 oldtime1-A 单小节 8/8，但完整 8 小节仍无精确解；Latin 最多 5/8。
- `ChordForm.generateVoicings` 去根音、bass-pattern 的 B/C/S/A 音级与目标的 rootless/9/6/低音转位定性兼容，但不具鉴别力。
- 结论：没有样式/版本能同时解释 42 个攻击、严格直八分、7 种节奏型、低音转位与扩展音。证据：`results/expI/improvisor_style_check.json`、`experiments/I/improvisor_style_check.py`。
