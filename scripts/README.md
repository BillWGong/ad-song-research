# 脚本说明（公开复现版）

本目录是实验 B/C 的分析脚本。为了保护隐私与可移植性，已做以下处理：

- 删除本机绝对路径与代理地址；
- `ROOT` 改为“脚本所在仓库根目录”（`parents[2]`）；
- 原 `work/expB` → `experiments/B`，`work/expC` → `experiments/C`；
- 原 `outputs/evidence` → `data_external/target`；
- 原 `outputs/source_check/eawpats.zip` → `data_external/eawpats/eawpats.zip`；
- 原 SF2 路径 → `data_external/eawpats/eawpats.sf2`。

## 目录要求

```
ad-song-research/
├── scripts/expB/
├── scripts/expC/
├── experiments/{B,C}/...        # 结果与 MIDI 输入
├── results/{expB,expC}/...      # 已保存的结构化结果
└── data_external/               # 需自行准备，不随仓库分发
    ├── target/audio_material.mp3
    ├── target/target48.wav
    └── eawpats/{eawpats.zip,eawpats.sf2}
```

`data_external/` 中的文件因许可不明不随仓库分发；获取方式与哈希见根目录 [sources.md](../sources.md)。

## 依赖

```bash
python3 -m pip install numpy scipy mido
# 系统工具：ffmpeg、fluidsynth、timidity、wildmidi、7zz
```

版本：TiMidity++ 2.15.0；WildMIDI 0.5.1；FluidSynth 2.6.3；FFmpeg（当前环境，libmp3lame）；Python 3 + numpy/scipy。

## 数据准备

```bash
mkdir -p data_external/target data_external/eawpats
curl -L 'https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/static/audio_material.mp3' \
  -o data_external/target/audio_material.mp3
# SHA-256 应为 44c139d9ccd6096ce729ebee8109d57d40c00aef5beea6fe62796ad12008177e
ffmpeg -i data_external/target/audio_material.mp3 -ar 48000 -ac 2 data_external/target/target48.wav

# EAWPATS：按 sources.md 的链接与哈希自行取得
#   data_external/eawpats/eawpats.zip   （PAT 包）
#   data_external/eawpats/eawpats.sf2   （7z 解出）
```

## 运行顺序（示例）

```bash
# 实验 B：音色库取证 → 转录 → MIDI → 渲染 → 事件分析 → 对照
PYTHONPATH=scripts/expB python3 scripts/expB/patch_inventory.py
PYTHONPATH=scripts/expB python3 scripts/expB/transcribe_independent.py
PYTHONPATH=scripts/expB python3 scripts/expB/build_midi.py
PYTHONPATH=scripts/expB python3 scripts/expB/render_matrix.py
PYTHONPATH=scripts/expB python3 scripts/expB/analyze_events.py
PYTHONPATH=scripts/expB python3 scripts/expB/controls.py
PYTHONPATH=scripts/expB python3 scripts/expB/global_compare.py
PYTHONPATH=scripts/expB python3 scripts/expB/engine_compare.py

# 实验 C：SF2 解析 → 同源比较 → FluidSynth 矩阵 → 统一评分 → 补充测量
PYTHONPATH=scripts/expC python3 scripts/expC/parse_sf2.py
PYTHONPATH=scripts/expC python3 scripts/expC/compare_sf2_pat.py
PYTHONPATH=scripts/expC python3 scripts/expC/render_fs_matrix.py
PYTHONPATH=scripts/expC python3 scripts/expC/unified_compare.py
PYTHONPATH=scripts/expC python3 scripts/expC/final_metrics.py
PYTHONPATH=scripts/expC python3 scripts/expC/render_rev_scan.py
PYTHONPATH=scripts/expC python3 scripts/expC/stereo_predictability.py
PYTHONPATH=scripts/expC python3 scripts/expC/render_timidity_sf2.py
PYTHONPATH=scripts/expC python3 scripts/expC/tim_sf2_hold.py
PYTHONPATH=scripts/expC python3 scripts/expC/tim_reverb_scan.py
PYTHONPATH=scripts/expC python3 scripts/expC/mp3_coh.py
PYTHONPATH=scripts/expC python3 scripts/expC/attack_lag.py
```

## 已知依赖与限制

1. **渲染文件不在仓库中**：`final_metrics.py`、`attack_lag.py`、`tim_reverb_scan.py` 等会读取 `experiments/B/renders/` 或 `experiments/C/renders/` 中已生成的 WAV；需先运行对应的 `render_*.py`（或从实验归档中恢复渲染）。
2. **`final_metrics.py` 需要 `data_external/target/target48.wav`**。
3. **`compare_sf2_pat.py` 需要 `data_external/eawpats/eawpats.zip` 与 `eawpats.sf2`**。
4. **TiMidity 的 SF2 支持不完整**：`-x 'soundfont ...'` 可用，但部分 generator 可能被忽略；这本身是实验结论的一部分。
5. **WildMIDI 不支持 SF2**：只能用于 PAT 对照。
6. **FluidSynth 陷阱**：`-R 0` 不会关闭混响；用 `-o synth.reverb.active=0` / `-o synth.chorus.active=0`。
7. **SF2 的 gen16/gen15 缺省为 0**：需在 MIDI 中加入 CC91/CC93 才触发 FluidSynth 混响/合唱。
8. 脚本中的路径映射是按公开仓库布局写的；若移动到其他目录，请保持 `data_external/` 与 `experiments/` 的相对结构。

## 脚本与用途

### expB

| 脚本 | 用途 |
|---|---|
| `patch_inventory.py` | 解析 `.pat`、采样率/loop/根音/采样哈希 |
| `transcribe_independent.py` | 无模板谐波梳 NNLS + 谐波和显著度 |
| `build_midi.py` | 生成 full/single/长音 MIDI |
| `render_matrix.py` | TiMidity/WildMIDI × 5 patch × 模式 × 力度 |
| `analyze_events.py` | 六事件谐波/起音/相位/波形/衰减 |
| `controls.py` | MP3 128k / 44.1k 退化阳性阴性对照 |
| `independent_robustness.py` | 独立转录 MIDI 重建与复核 |
| `global_compare.py` | 频段/质心/side-mid/相干性 |
| `engine_compare.py` | 引擎间差异与目标归属 |

### expC

| 脚本 | 用途 |
|---|---|
| `parse_sf2.py` | SF2 RIFF 解析 |
| `compare_sf2_pat.py` | SF2 vs PAT 逐样本同源 |
| `render_fs_matrix.py` | FluidSynth 4 MIDI × 4 效果 |
| `unified_compare.py` | 统一参数六事件评分 |
| `final_metrics.py` | 全局立体声/持音/尾段/Haas |
| `render_rev_scan.py` | FluidSynth 混响 4×3 扫描 |
| `stereo_predictability.py` | M→S 10.7 ms FIR、L/R 互相关 |
| `render_timidity_sf2.py` | TiMidity 渲染同一 SF2 并评分 |
| `tim_sf2_hold.py` | 持音包络、TiMidity/SF2 vs TiMidity/PAT |
| `tim_reverb_scan.py` | TiMidity Freeverb G,8…72 立体声统计 |
| `mp3_coh.py` | MP3 128k 对立体声统计影响 |
| `attack_lag.py` | 起音包络最佳滞后/峰值时刻 |

## 许可

脚本采用 MIT。第三方音频与音色库不随本仓库分发，见根目录 [sources.md](../sources.md)。