# 《广告の小曲》音源取证研究 / Ad Song Research

本仓库是《广告の小曲》（穿山甲广告素材 `audio_material.mp3`）音源取证、音色库鉴定与渲染管线研究的公开存档，对应 2026-12-06 完成的实验 A/B/C 及其勘误。

- **完整报告**：[REPORT.md](REPORT.md)（供失传媒体中文维基引用）
- **版本**：v1.0（2026-12-06）；本目录为本地整理稿，尚未推送至 GitHub
- **研究者**：BillWGong（失传媒体中文维基用户 billwgong）

## 主要发现

| 问题 | 结论 | 强度 |
|---|---|---|
| 目标文件 | 48 kHz / 双声道 / 128 kbps / 18.084 s；MD5 `c6289c44f81267ac6a5b0b99053c61ed` | 已验证 |
| 底层 PCM 是否同源 | `eawpats.sf2` program 0 与 EAWPATS 12 `acpiano.pat` **10/10 同源**；PCM 相关 ≥0.99999997，增益 −6.00 dB，残差 ≤0.95 LSB | 强 |
| SF2 转换是否改音色 | PCM 不改；新增包络/衰减元数据；579 条真实采样全部 mono | 强 |
| 哪种引擎更像 | TiMidity++/GUS 风格；FluidSynth 2.6.3 起音晚约 60 ms，WildMIDI 0.5.1 不符 | 强 |
| 统一管线 | TiMidity + 中等 Freeverb G,32–40 + MP3 可一致解释六事件，但残差 4.2–4.9 dB；**未闭合** | 中 |
| 立体声宽度 | 不是采样自带，不是 MP3 凭空产生，不是简单 Haas；更像混响/去相关后处理 | 中 |
| 44.1 kHz “母带” | 实为 2025-12-14 网易云再上传（L/R=1.000000、side/mid=0） | 已验证 |
| 2013 年“制作时间” | 只是编码器构建窗口（Lavf55.10.100，2013-06-24/25）；非创作时间 | 已验证 |
| 作者 / 原始 MIDI | 未找到 | — |

**一句话**：底层采样已确认来自 EAWPATS 12 `acpiano`，SF2 只是它的 −6 dB 格式转换；目标更像 TiMidity/GUS 风格渲染，但完整管线与作者/MIDI 仍未确认。

## 目录

```
REPORT.md                 完整研究报告（11 章 + 结论）
README.md                 本文件
sources.md                外部来源、哈希、许可状态
manifest.json             仓库文件哈希与环境信息
experiments/
  A/README.md             实验 A 摘要（48 kHz 真实 MIDI 渲染复核）
  B/experiment_B_report.md 实验 B 原文（含勘误）
  C/experiment_C_report.md 实验 C 原文（含勘误）
  ERRATA.md               实验 B 勘误汇总（C 复核）
  MIDI/                   研究生成的近似转录 MIDI（非原始 MIDI）
scripts/
  expB/                   PAT 解析、独立转录、渲染、事件分析、对照
  expC/                   SF2 解析、同源比较、FluidSynth/TiMidity 对照
  README.md               运行方式与目录要求
results/
  expB/                   实验 B 结构化结果
  expC/                   实验 C 结构化结果
  *.json                  实验 A 结果
data_external/            外部数据放置位（目标音频、音色库；不随仓库分发）
```

## 复现

外部音频与音色库因许可不明**不随仓库再分发**。请按 [sources.md](sources.md) 的链接与哈希自行取得，放入 `data_external/`，再按 [scripts/README.md](scripts/README.md) 运行。

## 引用

> BillWGong. 《广告の小曲》音源取证、音色库鉴定与渲染管线研究报告, v1.0, 2026-12-06.

维基脚注建议引用固定版本（v1.0 Release 的 `REPORT.md` 永久链接），避免后续修改导致引用内容变化。

## 许可与边界

- 正文：CC BY 4.0；脚本：MIT。
- 目标广告音频、EAWPATS patch/SF2、网易云再上传、B 站视频等第三方内容**不包含**在本仓库中；仅提供来源链接与哈希。
- 本研究只使用公开资源；未绕过登录、验证码或访问控制；未联系作者/公司/社区。
- 本仓库不是对既有社区调查的否定；勘误针对具体技术表述，社区贡献见报告 §10.2。