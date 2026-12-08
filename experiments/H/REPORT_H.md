# 实验 H：编曲机制逆向报告

日期：2026-12-08（同日追加 Impro-Visor 10.2 定向核查）。范围：只使用已有目标音频、A–G 转录数据、EAWPATS acpiano 样本、已保存的 ChordPulse/MMA 资料、Impro-Visor 10.2 公开源码与发行样式。未扫描新的音乐曲库或 MIDI 曲库，未联系第三方，未推送远程仓库。

## 结论摘要

1. **关键修正**：目标不是“近似 250 毫秒网格、中位误差 21 毫秒”。42 个可检测攻击全部落在 120 BPM 的 0.25 秒网格上，最大偏差 6 毫秒，中位 3.0 毫秒。旧数据中的 21 毫秒误差和 0.08 秒网格偏移，是旧 NNLS 使用 372 毫秒窗造成的峰值滞后，不是演奏偏移。
2. **和声结构**：8 小节为 C 大调 ii–V–I：Dm7/Dm9（1–2 小节）→ G7/G9（3–4 小节）→ Cmaj7/C6（5–8 小节）。最后停在 Cmaj7，最高声部为 B。
3. **节奏结构**：42 个攻击、179 个音符事件（143 个高置信）。每小节 3–6 个攻击，全部在四分/八分位置；8 小节有 7 种不同节奏型，只有第 2、6 小节节奏完全相同（和声不同）。
4. **纹理**：低音声部加右手无根音和弦；检测到的音符约 95% 为和弦音或扩展音；低音声部以根/三/五/七级移动，常在第 4 拍反拍出现接近音。
5. **机制判断**：与“规则/模式驱动的爵士钢琴伴奏生成器”或“量化过的 8 小节练习 MIDI”一致；但音频不足以唯一指向某个软件。
6. **工具核查**：MMA v16.06 的 evansish、bossa、modernjazz、pianoballad、jazzcombo、slowjazz 默认 Chord-Piano 序列均不能复现目标的密度与逐小节变化；ChordPulse 的 Bossa Nova 固定 4 小节型最接近（平均 Jaccard 0.551，第 8 小节 0.833），但默认 140 BPM、固定型；Swing - 2 Feel 是 12 步 swing 网格，不匹配。Impro-Visor 10.2（2019 源码快照）的 145 个发行样式也不能同时解释目标：覆盖 4 个以上目标小节的样式全部为 `comp-swing` 0.55–0.67，其中 swing-* 爵士 comping 样式为 0.67，会把反拍推后约 83 ms；直拍样式逐小节起音集合最多覆盖 3/8。未确认任何具体工具。
7. **停止条件**：MP3 不含 MIDI 元数据、力度和 note-off；该编曲过于通用（ii–V–I、rootless、量化 8 分），仅凭音频无法可靠唯一识别生成软件。按用户要求停止扩大搜索。

## 方法

### 高分辨率模板矩阵

旧 `pat_fit.npz` 在 11.025 kHz 使用 4096 点 STFT（372 毫秒窗），音高可用但时间被严重平滑。本轮把 EAWPATS acpiano PAT 样本重采样到 48 kHz，用 4096 点 STFT（85 毫秒窗、128 样本 hop，约 2.67 毫秒）重建 53 个音高模板，逐帧非负最小二乘。中位相对残差从旧矩阵的 0.369 降到 0.312（本轮 18.09 秒全轨）。

脚本：`experiments/H/transcribe_v2.py`
输出：`results/expH/activation_hi.npz`、`results/expH/templates_hi.npz`

### 攻击同步音符事件

1. 用 21 毫秒谱通量检测攻击，取 prominence ≥ 0.85、间隔 ≥ 0.10 秒，切除 16.2 秒之后的尾部噪声。
2. 每个攻击取原始谱窗 `[t+0.02, t+0.10]` 和差分谱 `[t+0.02,t+0.10] − [t−0.10,t−0.02]`，分别做 NNLS。
3. 对每个候选音高做 drop-one 残差检验；只有原始谱需要、且差分谱有独立支持才接受。
4. 用“强音高 ±1/±12/±19/±24 半音”规则过滤采样模板泄漏和八度重复。
5. 用高分辨率激活矩阵估计每个音的激活峰值、相对上升、峰值时间和可听衰减时长。

脚本：`experiments/H/extract_events.py`
输出：`results/expH/attacks.json`、`results/expH/events_v2.json`、`results/expH/events_v2_summary.json`

### 持续发声层

攻击表只记录“新击发”的音。为得到每 0.25 秒的实际发声集合，又在 64 个网格点做原始谱 NNLS + drop-one，保存 `results/expH/sonority_grid.json`。该层包含持续音，但仍受模板重叠、采样衰减和漏检影响。

脚本：`experiments/H/sonority_grid.py`

### 机制统计与对照

脚本 `experiments/H/mechanisms.py` 读取攻击表与事件表，对齐到 120 BPM 的 16 分网格，输出 `results/expH/mechanism_fingerprints.json`，包括：网格偏差、IOI、每小节节奏型、和弦音比例、低音/转位、音域、跨度、重复、同根音小节比较、结尾和 Monte-Carlo 对照。

## Task 1：音符事件识别结果

### 规模与置信度

- 攻击组：42 个（0.499–15.747 秒）。
- 事件：179 个；按启发式置信度，≥0.9 的 132 个，0.5–0.9 的 11 个，<0.5 的 36 个。
- 音高范围：36（C2）到 82（A#5）；≥80 的高音多为模板泄漏，报告中标为低置信。
- 声部分层：bass（≤47）17 个，lowmid（48–59）39 个，highmid（60–71）89 个，top（≥72）34 个。

### 与旧转录的关系

- 旧 `strong_inferred_notes.json`（153 个强音头）的时间是激活峰值，不是物理攻击：相对 0.25 秒网格的中位偏差 75 毫秒；用 0.08 秒偏移可把中位“误差”降到 21 毫秒，这个偏移是本轮修正的对象。
- 在本轮高置信事件中，±150 毫秒、同音高可匹配 114/153 个旧强音头；39 个旧音头未匹配，其中不少是持续音、弱内声部或 7.0 秒的弱重击。
- 两份独立转录之间仍然只能低比例互配（A–G 已记录）。因此本轮不把任何一份自动转录当作真值；`events_v2.json` 中的置信度是模板残差与多判据的启发式分数，不是概率。
- 旧/新不一致主要来自时间参考（激活峰值 vs 物理攻击）和音集差异（旧表的持续音/谐波泄漏 vs 新表的攻击音）；对齐后大部分强音头可对应，不能把旧表的 153 或独立表的 264 直接当作“正确音数”。

### 不确定性

- 采样模板 NNLS 的激活不是 MIDI 力度；`a_raw`、`a_diff` 只能用于同一分析内的相对比较。
- 时值是“可听衰减时长”，不是键释放时间；重叠音、踏板和混响会使时值偏高。
- 弱内声部、快速重复音和 >79 的高音漏检/误检风险最高。
- 7.0 秒存在一个差分谱可见的弱重击（F5 约 0.67），低于通量阈值，未加入 42 个攻击表；若计入，第 4 小节也具备完整四分音符骨架。

## Task 2：编曲机制指纹

### 时间量化

- 42 个攻击相对 0.25 秒网格的偏差：中位 3.0 毫秒，p90 3 毫秒，最大 6 毫秒。
- 文件起点与网格相位对齐：攻击在 0.5、1.0、1.5… 秒，t=0 是拍点；第 1 小节第 1 拍的和弦被截在文件起点，只剩持续音。
- 相邻攻击间隔（IOI）：全部为 0.25 秒或 0.50 秒，即 16 分音符的 2 或 4 倍；没有 1 或 3 个 16 分的间隔。
- 节拍分布：29 个在拍点，13 个在八分反拍，0 个在 16 分反拍。
- 结论：发布音频的击发时间被量化到 8 分/四分网格，未保留未量化的演奏微时序。不能据此判断底层是人工演奏后量化，还是步进/MIDI 生成。

### 和声与低音

- 逐拍 chroma 与逐小节音级统计一致：第 1–2 小节 D–F–A–C（+E），第 3–4 小节 G–B–D–F（+A），第 5–8 小节 C–E–G–B（+A/D）。
- 低音根音按两小节聚合为 D–G–C–C；第 5–8 小节是长时间的 C 持续。
- 低音/最低发声声部不是每小节都从根音开始：Dm 段可见 D–A–C–F–A 的移动，G 段 G–D–B，C 段 C–E–G–B。该声部与 acpiano 低音区吻合，未发现独立贝斯音色证据。

### 节奏型与同根音差异

16 分格上的攻击位置（每小节）：

| 小节 | 和弦 | 位置 | 攻击数 |
|---|---|---|---|
| 1 | Dm7 | 4, 8, 12 | 3 |
| 2 | Dm7 | 0, 4, 6, 8, 12, 14 | 6 |
| 3 | G7 | 0, 4, 8, 10, 12 | 5 |
| 4 | G7 | 0, 4, 6, 10, 12 | 5 |
| 5 | Cmaj7 | 0, 2, 4, 8, 12 | 5 |
| 6 | Cmaj7 | 0, 4, 6, 8, 12, 14 | 6 |
| 7 | Cmaj7 | 0, 2, 6, 8, 10, 12 | 6 |
| 8 | Cmaj7 | 0, 4, 8, 10, 12, 14 | 6 |

- 第 1 小节第 1 拍的和弦在 t=0 已处于发声状态，攻击瞬态不在文件内；第 4 小节第 3 拍是弱重击（7.0 秒），未入表。计入该弱重击后，第 2–8 小节都有四分音符骨架（0/4/8/12；第 4 小节第 3 拍由该弱重击补足），反拍是可选的八分添加。
- 8 小节共 7 种不同节奏型；唯一的完全相同是第 2 与第 6 小节（0101000101010001），但两者和声不同（Dm7 vs Cmaj7）。这说明节奏型与和声不是逐小节绑定的。
- 同根音比较：Dm 的第 1–2 小节节奏 Jaccard 0.50、音级 0.80；G 的第 3–4 小节节奏 0.67、音级 0.67；C 的第 5–8 小节音级 Jaccard 为 1.00（5/7/8）或 0.57（6），但节奏 Jaccard 只有 0.50–0.71；第 7–8 小节音高集合 Jaccard 0.83，而节奏只有 0.50。
- 解释：和声/音高材料在相同根音段落内高度稳定，节奏与具体排列逐小节变化。这不是“一小节固定 loop 复制”，而更像“固定和声/音色池 + 每小节选择的节奏型/排列”。

### 和弦选音、转位与声部

- 179 个事件中检测到的音级约 95% 属于当前和弦音或 9/6 扩展；非和弦音很少（第 1/2 小节的 G、第 3/4 小节的 A/C 等）。
- 每次攻击 1–6 个检测音，常见 2–4 个（33/42）；跨度中位约 18 半音。常见省略根音的壳式/无根音排列（17/42 个攻击未检测到根音）；检测音域 36–82，高置信主体 36–79。
- 低音转位不固定：42 个攻击中，最低音为根音 12、三音 11、五音 11、七音 7、其他 1；根音并非固定低音。全音集根音出现 25/42、三音 26/42、五音 26/42、七音 29/42；第 4 拍反拍的接近音（A→G、B→C）反复出现。
- 采样漏检使“音符数”和“跨度”只能视为下限；不能把这些统计当作完整钢琴谱。

### 力度与重音

- 模板激活的分布连续，没有可分离的离散力度层；无法从 MP3 恢复 MIDI velocity。
- 以 `a_raw` 做相对电平，拍点与反拍没有稳定的大幅重音差；更强的差异来自和弦本身（低音/右手厚度），不是可证明的力度分组。
- 结论：不能支持“固定力度分层/重音模板”的强判断；只能说不存在明显的极端强弱交替。

### 结尾

- 最后一次攻击在 15.747 秒（第 8 小节第 4 拍反拍），检测音为 C4+B4；最终和声是省略 E/G 的 Cmaj7。
- 16.0 秒后自然衰减：16.0–16.25 秒 RMS 从 0.020 降到 0.005，17.0 秒约 0.00025，17.25 秒后数字静音。
- 音频文件长 18.084 秒，即 8 小节（16 秒）+ 约 1.25 秒尾音 + 约 0.8 秒静音。属于固定 8 小节长度加短尾音，不是开放式即兴。

### 对照

| 对照 | 结果 | 含义 |
|---|---|---|
| 目标时间偏差 | 中位 3.0 ms，p90 3 ms | 量化到 8 分/四分网格 |
| 10 ms 人工抖动 | 中位约 5.7 ms，p90 约 13.5 ms | 目标比 10 ms 抖动更整齐 |
| 20 ms 人工抖动 | p90 约 37.0 ms | 目标远不是未量化演奏 |
| 随机节奏（同密度） | 同根音节奏 Jaccard 均值 0.238，目标 0.587 | 目标的节奏型有结构，不是均匀随机 |
| 随机和弦选音 | 跨度均值 11.2 半音，目标约 18 | 目标的跨度更大，可能与双手/低音分离有关 |
| 规则 rootless 排列 | 跨度 14 半音 | 规则排列不能完全解释目标的 18 半音跨度 |
| 密集模板 Jaccard | 多个风格可达 0.8–1.0 | 仅凭“落点密集”不能识别软件 |

### 假说对比

| 假说 | 支持证据 | 反对/限制 |
|---|---|---|
| 未量化人工演奏 | 和弦音选择、声部连接自然 | 攻击时间 p90 3 ms，远超未量化演奏的微时序；基本排除 |
| 人工演奏后量化到 8 分 | 时间精确、和声/声部自然、逐小节有变化 | 无法与步进/MIDI 编曲区分；力度/键释已丢失 |
| 固定自动伴奏模板逐小节复制 | 四分骨架、rootless、低音接近音、与 Bossa 固定型部分重合 | 8 小节 7 种节奏型；第 2/6 小节节奏相同但和声不同；第 7/8 小节音高 0.83 重合而节奏仅 0.50；不是单小节 loop |
| 规则/模式生成 + 每小节选择 | 和声材料稳定、节奏型变化、和弦音比例高、低音有接近音规则 | 没有可验证的默认样式唯一匹配；规则空间仍很大 |
| 随机生成 | 节奏型有变化 | 和弦音比例约 95%、声部/音域有约束、重复型存在；纯随机对照的节奏 Jaccard 0.238，低于目标 0.587 |

同根音小节的差异因此更像“同一和声框架下的节奏型/排列变奏”，而不是随机噪声或固定 loop：Dm 段第 1 小节稀疏、第 2 小节密集；G 段第 3/4 小节节奏相近但扩展音不同；C 段第 5/7/8 小节音级完全一致，第 7/8 小节音高集合 0.83 重合，但节奏不同。

## Task 3：工具核查

### MMA v16.06

版本时间：GitHub tag `v16.06` 的 commit date 为 2016-06-17，早于 2022 年部署。实际读取 `lib/stdlib` 中的公开样式文件（URL 与 SHA-256 见 `results/expH/tool_checks.json`）：

- `evansish.mma`：rootless，Chord-Piano 为 `{C13; $PUSH4 8 0 80} {C13; $PUSH2 8 0 70}`，约 3 个和弦攻击/小节；默认 PUSH0=0.666（swing），目标为直八分。
- `bossanova.mma`：`C1233'4' C1'2'34`，固定两小节型，约 4.5 个攻击/小节；目标 8 小节有 7 种不同型。
- `modernjazz.mma`：`C24 Sync34 C2 Sync33`，稀疏。
- `pianoballad.mma`：`C1 C13 C3 C1`，稀疏。
- `jazzcombo.mma`：`C13 {C13; C4 Shift .66}`，稀疏且 swing 移位。
- `slowjazz.mma`：`R1 R2 / Swing8`，稀疏。

结论：上述 MMA 默认样式的事件生成规则不能复现目标的“每拍密集 + 逐小节变化 + 直八分”。MMA 的 Linux/Python 工作流本身不构成来源证据，不把 MMA 列为已确认来源。

### ChordPulse

版本时间：实验 G 记录的是 ChordPulse 2.6（2020 安装包），早于 2022 年部署。读取已保存的 191 个样式块中的代表性直拍/爵士/Bossa 样式：

- Bossa Nova（block_190，默认 140 BPM，16 步/小节）：固定 4 小节钢琴型 `[0,4,8,10,14] / [0,2,6,8,12] / [0,4,8,10,14] / [0,6,8,10,14]`；与目标 8 小节平均 Jaccard 0.551，第 8 小节 0.833。最接近的固定型，但仍不是逐小节变化，默认速度也不符。
- Steady Beat（block_376，105 BPM）：每个八分都触发，平均 Jaccard 0.656，属于密度假象，不具鉴别力。
- Quarter Rock（block_350，115 BPM）：几乎每个八分加一个 16 分，平均 0.583。
- Swing - 2 Feel（block_333，140 BPM，12 步/小节）：swing 网格，平均 0.207。
- Simple Way（block_188，120 BPM）：每小节一个和弦，平均 0.158。
- 会话 block_118（Jazz Loop）确认 ChordPulse 支持 rootlessVoicing 和 autoBass，但该会话是 D–G–C–A / 140 BPM，不是目标的 D–G–C–C / 120 BPM。

结论：ChordPulse 具备和声/低音生成功能，且 Bossa Nova 固定型与目标 C 段部分重合；但没有一个已检查样式同时解释目标的和声、逐小节节奏变化、直八分量化与低音接近音。未确认。

### Impro-Visor 10.2（2022 前源码快照）

此前 A–H 的工具核查只覆盖 MMA 与 ChordPulse；仓库内没有 Impro-Visor 的调查记录，本轮是首次定向核查。GitHub 仓库 `Impro-Visor/Impro-Visor` 只有 `master` 一个分支，HEAD 为提交 `550bbb5`（2019-06-19），README 标注 Version 10.2（2019-06-12）；无 tags、无 releases。该快照早于 2022 年，是当前可核对的最新 2022 前开源源码。

- **生成规则**：`Style.getChordPattern` 按权重随机选择样式内的 chord-pattern / bass-pattern，并在和弦边界切分（[Style.java L1108-L1199](https://github.com/Impro-Visor/Impro-Visor/blob/550bbb554962249aceb0e82a72142e3e5b3c0d4a/src/imp/style/Style.java#L1108-L1199)）。145 个 `.sty` 中 104 个 `comp-swing=0.5`，13 个 0.55、2 个 0.6、1 个 0.65、25 个 0.67。
- **时间**：`Part.makeSwing` 把半拍起音移到 `beatValue × comp-swing`（[Part.java L1436-L1465](https://github.com/Impro-Visor/Impro-Visor/blob/550bbb554962249aceb0e82a72142e3e5b3c0d4a/src/imp/data/Part.java#L1436-L1465)）。120 BPM 下 0.55/0.60/0.65/0.67 分别偏晚 25/50/75/83 ms；目标反拍最大偏差 6 ms。覆盖 4 个以上目标小节的样式全部落在 0.55–0.67；其中 swing-* 爵士 comping 样式（swing-BudPowell、HoraceSilver、BobbyTimmons 等）均为 0.67，直接排除。
- **节奏集合**：按源码规则逐小节枚举，直拍样式最多精确覆盖 3/8 个目标小节（oldtime1-A，非爵士）。放宽到任意相位后仅 oldtime1-A 单小节 8/8，但完整 8 小节枚举仍无精确解；Latin 系列最多 5/8。
- **和声/低音**：`ChordForm.generateVoicings` 会去掉根音并使用 priority/color tones，bass-pattern 支持 B/C/S/A 等音级（[ChordForm.java L870-L878](https://github.com/Impro-Visor/Impro-Visor/blob/550bbb554962249aceb0e82a72142e3e5b3c0d4a/src/imp/data/ChordForm.java#L870-L878)、[BassPatternElement.java L38](https://github.com/Impro-Visor/Impro-Visor/blob/550bbb554962249aceb0e82a72142e3e5b3c0d4a/src/imp/style/stylePatterns/BassPatternElement.java#L38)）。这些与目标的 rootless、9/6 扩展、低音转位定性兼容，但不具鉴别力。
- **结论**：没有样式/版本能同时解释 42 个攻击、严格直八分网格、7 种节奏型、低音转位与扩展音；未发现可辨识对应。证据见 `results/expI/improvisor_style_check.json` 与 `experiments/I/improvisor_style_check.py`。

### 未验证的候选

Band-in-a-Box、iReal Pro 等专有工具没有可用的样式源码或默认输出，未做实际事件比对。按“不能仅根据产品介绍判断”的要求，不把它们列为候选结论。

## 技术瓶颈与停止理由

- MP3 只保留渲染后的音频；MIDI 轨道、力度、note-off、音源名称、元数据均不可恢复。
- 目标是一个高度通用的 8 小节 ii–V–I 爵士钢琴伴奏：直八分、rootless、根/三/五/七低音、每小节变奏。许多工具和人工编排都能产生同类结果。
- 当前可验证的默认样式（MMA、ChordPulse、Impro-Visor 10.2）均未给出唯一匹配；专有工具无法核对源码/默认输出。
- Impro-Visor 10.2 的直拍/摇摆规则与目标严格八分网格冲突，发行样式也未覆盖目标的逐小节起音集合；没有可辨识对应。
- 因此，继续扩大软件列表或模板枚举不会提高识别率；按用户停止条件，本轮在此停止。

## 复现

在项目根运行（需要旧 Codex 工作区的 `audio_libs` 与 EAWPATS）：

```bash
# CODEX_WORK 指向旧 Codex 工作区；EAWPATS 路径可按 sources.md 自行取得
export PYTHONPATH="$CODEX_WORK/work/audio_libs"

python3 experiments/H/transcribe_v2.py \
  --pat "$CODEX_WORK/work/eawpats_test/eawpats/acpiano.pat" \
  --audio experiments/E/raw/target_mono48.wav

python3 experiments/H/extract_events.py
python3 experiments/H/mechanisms.py
python3 experiments/H/sonority_grid.py
```

`extract_events.py` 和 `sonority_grid.py` 使用项目根相对路径；在项目根运行即可（Python 会自动把脚本所在目录加入 `sys.path`，因此 `sonority_grid.py` 可以导入 `extract_events`）。所有输入/输出哈希见 `results/expH/manifest.json`。

Impro-Visor 定向核查只需要发行样式，不需要编译 Java：

```bash
git clone --depth 1 --filter=blob:none --sparse \
  https://github.com/Impro-Visor/Impro-Visor.git /tmp/iv_improvisor
git -C /tmp/iv_improvisor sparse-checkout set styles

python3 experiments/I/improvisor_style_check.py \
  --styles /tmp/iv_improvisor/styles \
  --out results/expI/improvisor_style_check.json
```

脚本直接解析 `.sty` 并复现 `getPattern/getChordPattern` 的选择/切分逻辑，不修改任何模板。完整 8 小节枚举因组合爆炸未运行；逐小节支持度与 `comp-swing` 时间检验已足以区分全部 145 个样式。
