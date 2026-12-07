# 研究生成的 MIDI（非原始 MIDI）

本目录中的 `.mid` 文件是实验 B/C 为受控渲染而生成的**近似转录/测试事件**，不是《广告の小曲》的原始 MIDI，也不是作曲者的工程文件。

- `expB/`：实验 B 的完整曲 MIDI（`full_v90`、`full_vmap`、`full_indep_*`）与单音/长音测试 MIDI。
- `expC/`：实验 C 的 `full_v90_cc91`、`full_v90_cc93`、`full_v90_cc91_93` 等，用于触发 FluidSynth 的混响/合唱发送；`hold_note.mid` 为 6 s 持音测试。

这些 MIDI 来源于对目标音频的频谱/谐波分析（NNLS 与显著度），存在漏音、重音与节奏误差；不得把它们当作“原始 MIDI”发布或引用。

许可：MIT（与本研究脚本一致）。