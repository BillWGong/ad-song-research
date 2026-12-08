# 实验 H：证据记录

## 输入

| 文件 | 字节 | SHA-256 |
|---|---:|---|
| `experiments/D/raw/sg_audio_material.mp3`（目标 MP3） | 289,965 | `44c139d9ccd6096ce729ebee8109d57d40c00aef5beea6fe62796ad12008177e` |
| `experiments/E/raw/target_mono48.wav`（48 kHz 单声道分析副本） | 1,735,084 | `183c5f0ddf091481ccbbe11dfcf5cc90becbde190c8caffaae6ca45993160823` |
| `results/strong_inferred_notes.json`（A 的 153 强音头，旧数据） | 10,584 | `fe521c893e32f6b1725eacbc82aa454e2d3ae4ccf4a9857fd1feb83214508caf` |
| `results/inferred_notes.json`（A 的完整 399 事件，旧数据） | 27,597 | `708aa4a348e3b06f177c73769a89f93d287f3b4853d2d91143cbe18190ac36ae` |

## 输出

| 文件 | SHA-256 |
|---|---|
| `results/expH/activation_hi.npz`（53×6779 激活矩阵） | `edfbe349d2b2babf748d557cdd9a821d24bf4068c7cdfd861005738889c90ade` |
| `results/expH/templates_hi.npz`（53 个 48 kHz 模板） | `b0d4c6569e7ac31e94e611eebbe3cf1bfc9879bc9e40d04fe166bce450e86582` |
| `results/expH/attacks.json`（42 攻击） | `a4d42c7fea238b1b45b215abb7fccd8ec47f428bb7423a4e5807cb42fb07bb60` |
| `results/expH/events_v2.json`（179 事件） | `57184ad8208871ce41c3da2e4bfccbf2f99ef3425f874ea6160d83298aaee762` |
| `results/expH/events_v2_summary.json` | `ef6adb6492a4059ad7aa146db1a044d4a61384188e0f904f2ad8b3224b1e637d` |
| `results/expH/mechanism_fingerprints.json` | `fc73ed86a939e23882ee7f4064f14840e2c46c10d4b29966522abf1f0e51d0ea` |
| `results/expH/sonority_grid.json`（64 个 0.25 s 发声集合） | `1bc0b8c95bb3fd6aa3e8865565b044a91a44e004dcd68b11a241ca85d6453885` |
| `results/expH/tool_checks.json` | 见 `manifest.json` |

完整清单和脚本哈希：`results/expH/manifest.json`。

## 时间网格

- 攻击数 42；相对 0.25 s 网格：中位 3.0 ms，p90 3 ms，最大 6 ms。
- IOI：全部为 2 或 4 个 16 分（0.25/0.50 s）；没有 1 或 3 个 16 分的间隔。
- 节拍位置：拍点 29，八分反拍 13，16 分反拍 0。
- 旧 153 强音头：相对 0.25 s 网格中位 75 ms；用 0.08 s 偏移后中位 21 ms。旧偏移是 NNLS 372 ms 窗的峰值滞后。

原始 42 个偏差（毫秒，按时间顺序）：

```
1, 3, 3, 1, 2, 3, 3, 6, 3, 3, 3, 4, 4, 1, 3, 3, 2, 2, 1, 3, 1,
3, 2, 3, 3, 2, 2, 3, 0, 3, 3, 3, 0, 1, 3, 2, 2, 3, 2, 2, 3, 3
```

节拍位置与相对电平（高置信事件，音高 ≤79）：拍点 110 个，`a_raw` 中位 0.528、均值 0.594，`a_diff` 中位 0.412；八分反拍 30 个，`a_raw` 中位 0.501、均值 0.614，`a_diff` 中位 0.373。没有稳定的大幅重音差。

## 每小节节奏型（16 分位置）

| 小节 | 和弦 | 位置 |
|---|---|---|
| 1 | Dm7 | 4, 8, 12（第 1 拍被开头截断） |
| 2 | Dm7 | 0, 4, 6, 8, 12, 14 |
| 3 | G7 | 0, 4, 8, 10, 12 |
| 4 | G7 | 0, 4, 6, 10, 12（7.0 s 弱重击未入表） |
| 5 | Cmaj7 | 0, 2, 4, 8, 12 |
| 6 | Cmaj7 | 0, 4, 6, 8, 12, 14 |
| 7 | Cmaj7 | 0, 2, 6, 8, 10, 12 |
| 8 | Cmaj7 | 0, 4, 8, 10, 12, 14 |

完全相同：第 2 与第 6 小节（`0101000101010001`）。其余 7 对不全相同。

## 和声与低音

- 逐拍 chroma 最佳标签：Dm9/Dm7（1–2）、G9/G7（3–4）、Cmaj9/Cmaj7（5–8）。
- 每小节音级并集（`sonority_grid.json`）：
  - 第 1 小节：D F A C + G
  - 第 2 小节：D F A C + E
  - 第 3 小节：G B D F + A
  - 第 4 小节：G B D F + C/E
  - 第 5 小节：C E G B（G#/D# 为泄漏）
  - 第 6 小节：C E G B（A/D 为经过音）
  - 第 7 小节：C E G B
  - 第 8 小节：C E G B
- 低音根音按两小节聚合：D–G–C–C。
- 最低声部示例（0.25 s 格）：第 1 小节 D2,D2,D3,D3,A3,C3,F3,A2；第 3 小节 G2,G2,D3,D3,D4,D3,B2,B2；第 5 小节 C2,C2,E3,E3,B3,C3,G3,B2。
- 42 个攻击的最低音转位：根音 12、三音 11、五音 11、七音 7、其他 1；全音集根音 25、三音 26、五音 26、七音 29。2 音排列 10、3 音 10、4 音 13、5 音 6、1 音 2、6 音 1。

## 结尾

| 时间窗 | RMS |
|---|---|
| 15.75–16.00 | 0.06404 |
| 16.00–16.25 | 0.02034 |
| 16.25–16.50 | 0.00532 |
| 16.50–16.75 | 0.00342 |
| 16.75–17.00 | 0.00133 |
| 17.00–17.25 | 0.00025 |
| 17.25–17.50 | 0.00000 |

最后攻击 15.747 s，检测音 C4+B4（Cmaj7 的省略排列）。文件长 18.084 s。

## 旧/新转录交叉

- 旧 153 强音头 → 新高置信事件（143 个）：±60 ms 同音高 31；±100 ms 88；±150 ms 114；±150 ms 允许八度 127。
- 新高置信事件 → 旧 153：±150 ms 同音高 114/143。
- 两份独立转录（A 的 acpiano 模板 vs B 的 harmonic comb/salience）互配率仍低；不作为独立真值。

## 工具核查

### MMA v16.06（公开源码，raw.githubusercontent.com，tag v16.06，commit date 2016-06-17）

| 样式 | SHA-256 | 关键序列 | 判断 |
|---|---|---|---|
| evansish | `5fd2503db3677111409fc212a808117b0dda24c4b4447a3cbb2d4b27491a336e` | `{ C13; $PUSH4 8 0 80 } { C13; $PUSH2 8 0 70 }` | 约 3 攻击/小节，swing 默认；不匹配 |
| bossanova | `10c684959957dd6cf61fddc64376dca294f0f18fc842cb8c7c8107aea9b5ac92` | `C1233'4' C1'2'34` | 固定两小节型；部分重合 |
| modernjazz | `e137d4435b4dd0c008f87dc30f4f66ee73d90848a3e62a2d3c607982778e3ef3` | `C24 Sync34 C2 Sync33` | 稀疏；不匹配 |
| pianoballad | `ac34ca0435bd5bb9d3ab4cedb2460a762d67e7b7d2bb70eadd0e5db87312f25e` | `C1 C13 C3 C1` | 稀疏；不匹配 |
| jazzcombo | `af3ac06a1fcc33bf82a8e6b10d643a99a49348e2f85001e5a2032191af5c2465` | `C13 {C13; C4 Shift .66}` | 稀疏、swing；不匹配 |
| slowjazz | `6a47ee2fbb5c371ff952e7ef2d1c732c0c63bb9906ecdfa5973f43200584578c` | `R1 R2 / Swing8` | 稀疏；不匹配 |

URL 模板：`https://raw.githubusercontent.com/infojunkie/mma/v16.06/lib/stdlib/<style>.mma`

### ChordPulse（已保存样式块；2.6 安装包，2020）

| 文件 | 样式 | 默认 BPM | stepsPerBar | 钢琴位置（16 分） | 与目标 8 小节平均 Jaccard |
|---|---|---|---:|---|---:|
| block_190 | Bossa Nova | 140 | 16 | 固定 4 小节：`[0,4,8,10,14] [0,2,6,8,12] [0,4,8,10,14] [0,6,8,10,14]` | 0.551 |
| block_376 | Steady Beat | 105 | 16 | `[0,2,4,6,8,10,12,14]` | 0.656（密度假象） |
| block_350 | Quarter Rock | 115 | 16 | `[0,2,4,6,7,8,10,12,14]` | 0.583 |
| block_333 | Swing - 2 Feel | 140 | 12 | swing 网格 | 0.207 |
| block_188 | Simple Way | 120 | 16 | `[0]` | 0.158 |

SHA-256：block_190 `c08aa21f25c00fa3e9070426c2edda09fef8f324068760e420361c6588d6e31a`；block_376 `585446df1790256ad12784c84f85afeffe28886e68d75482959556aebf9d2909`；会话 block_118（Jazz Loop）见 `tool_checks.json`。

注意：实验 G 的 `block_118` 是会话，不是样式块；其 SHA-256 为 `7cdb5ad02c0acb66c6c14f2a2eebb7ba211d86e51e8c9bc755aacb8c01c0ac7b`。

## 独立复核建议

1. 用 `ffmpeg` 解码目标 MP3，按 0.25 s 网格检查谱通量峰值；应复现 42 个攻击在 0–6 ms 内的结果。
2. 用任意 MIDI 钢琴音源渲染 8 小节 Dm7–G7–Cmaj7（120 BPM，直八分），比较低音/和弦节奏；若某工具默认输出同时复现第 2/6 小节的节奏重复和第 7/8 小节的音高重合，再进入工具比对。
3. 对 `results/expH/attacks.json` 的每个时间点做听审；7.0 s 的弱重击是当前阈值边界，建议单独标记。
4. 所有脚本与数据哈希见 `results/expH/manifest.json`；任何改动后重新运行并比较哈希。
