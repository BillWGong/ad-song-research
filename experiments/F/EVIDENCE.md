# F证据索引

- `results/expF/recovery/conflict.json`
- `results/expF/recovery/conflict_38.220625_target.wav`
- `results/expF/recovery/conflict_38.220625_video.wav`
- `results/expF/recovery/conflict_79.97_target.wav`
- `results/expF/recovery/conflict_79.97_video.wav`
- `results/expF/recovery/conflict_detail.json`
- `results/expF/recovery/controls.json`
- `results/expF/recovery/inventory.json`
- `results/expF/recovery/musicshop_existing.json`
- `results/expF/recovery/new_short_scan.jsonl`
- `results/expF/recovery/prior_top_recheck.json`
- `results/expF/recovery/ranked_candidates.csv`
- `results/expF/recovery/spectrum_38.220625.png`
- `results/expF/recovery/spectrum_79.97.png`
- `results/expF/recovery/trae_log_presence.json`
- `results/expF/recovery/versions.json`

原始视频：`experiments/E/raw/bili_BV1Gs4y1d7t6_360p.mp4`；元数据同目录同 BV 号 JSON。目标原文件复用旧 Codex `outputs/evidence/audio_material.mp3`，哈希见报告。频谱图上目标、下视频。

上述 4 个 `conflict_*.wav` 为本地听审用片段（含目标音频与第三方视频音轨），**不随仓库再分发**，仅保留本索引与 `conflict.json` 中的数值结果；需要听审时按报告时间点打开原始视频。`experiments/E/raw/` 与 `experiments/F/raw/` 同样被 `.gitignore` 排除。
