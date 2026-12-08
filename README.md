# 《广告の小曲》音源取证研究 / Ad Song Research

本仓库是《广告の小曲》（穿山甲广告素材 `audio_material.mp3`）音源取证、音色库鉴定、生成机制与历史软件核查的公开存档，对应 2026-12-06 至 2026-12-08 完成的实验 A–I。

- **完整报告**：[REPORT.md](REPORT.md)（v2.0，供失传媒体中文维基引用）
- **实验索引**：[experiments/README.md](experiments/README.md)
- **勘误历史**：[experiments/ERRATA.md](experiments/ERRATA.md)
- **外部来源与许可**：[sources.md](sources.md)
- **文件哈希**：[manifest.json](manifest.json)
- **研究者**：BillWGong（失传媒体中文维基用户 billwgong）
- **状态**：Suspended / Unresolved（暂缓调查、未解决）

## 版本

| 版本 | 日期 | 内容 |
|---|---|---|
| v1.0 | 2026-12-06 | 实验 A/B/C；固定引用保留在 `v1.0` 标签 |
| v2.0 | 2026-12-08 | 追加实验 D–I、勘误与综合结论 |

v1.0 的 `REPORT.md` 原文与既有脚注指向的固定版本不变；v2.0 通过追加章节整合 D–I，不静默覆盖旧错误。

## 主要发现

| 问题 | 结论 | 强度 |
|---|---|---|
| 目标文件 | 48 kHz / 双声道 / 128 kbps / 18.084 s；MD5 `c6289c44f81267ac6a5b0b99053c61ed` | 已验证 |
| 平台角色 | 穿山甲 Material Center 的 AUDIO mock 默认素材；`useMockData` 默认 false | A |
| 部署时间 | 三桶 2022-08-08 11:33:55–11:36:18 UTC 同步出现同一 MD5 | A/B |
| 音频功能窗口 | Renderer 1.0.377（2022-03-30）无音频；1aff91（2023-07-25）已含 mock 分支 | B+ |
| 编码链 | `Lavf55.10.100` + `LAME3.98.2`；旧 FFmpeg/LAME 转码，不是创作时间 | B+ |
| 兄弟素材 | `game.mp4` 为《诛仙手游》天华职业 CG 重编码；NCC 0.9425、chroma 0.9707 | B |
| 最早影像 | BV1Gs4y1d7t6（2023-04-19）在 38.22 s / 79.97 s 有目标短录音；NCC 0.995 | B |
| 底层 PCM | `eawpats.sf2` program 0 与 EAWPATS 12 `acpiano` 10/10 同源；−6.00 dB + 舍入 | 强 |
| 引擎 | 更像 TiMidity++/GUS 风格；FluidSynth 2.6.3 起音晚约 60 ms，不符 | 中/强 |
| 音乐结构 | 120 BPM、8 小节、严格 8 分/4 分网格、Dm7–G7–Cmaj7；42 个可检测攻击 | A（音频） |
| 原曲检索 | 已测 Lakh 子集 17,256 个文件、MMA/ChordPulse/Impro-Visor 默认模板均无有效对应 | 有限阴性 |
| 作者 / 原始 MIDI | 未找到 | — |

**一句话**：目标文件已确认是穿山甲 Material Center 的内部 AUDIO mock 素材，底层采样与 EAWPATS 12 `acpiano` 同源；但原始曲名、作者、制作软件、原始 MIDI/工程及进入穿山甲前的来源仍未解决。

## 实验索引

| 实验 | 主题 | 报告 |
|---|---|---|
| A | 真实 MIDI 渲染复核 | [A/README.md](experiments/A/README.md) |
| B | 底层采样特征鉴定 | [B/experiment_B_report.md](experiments/B/experiment_B_report.md) |
| C | SoundFont 转换谱系 | [C/experiment_C_report.md](experiments/C/experiment_C_report.md) |
| D | 历史制作工具与原始 MIDI 溯源 | [D/REPORT_D.md](experiments/D/REPORT_D.md) |
| E | Mock 素材包来源与上游追踪 | [E/REPORT_E.md](experiments/E/REPORT_E.md) |
| F | 历史音频检索与 E/F 冲突复核 | [F/REPORT_F.md](experiments/F/REPORT_F.md) |
| G | 创作来源、MIDI 指纹与伴奏模板 | [G/REPORT_G.md](experiments/G/REPORT_G.md) |
| H | 音乐生成机制逆向工程 | [H/REPORT_H.md](experiments/H/REPORT_H.md) |
| I | Impro-Visor 历史伴奏算法定向验证 | [REPORT.md §18](REPORT.md) / [脚本](experiments/I/improvisor_style_check.py) |

## 目录

```text
REPORT.md                 完整研究报告（v2.0，A–I）
README.md                 本文件
sources.md                外部来源、哈希、许可状态
manifest.json             仓库文件哈希与环境信息
experiments/
  A/ … I/                 实验报告、脚本与证据
  ERRATA.md               勘误汇总（追加式）
  README.md               全部实验索引
scripts/                  实验 A/B/C 复现脚本
results/                  结构化结果（原始媒体不随仓库分发）
data_external/            外部数据放置位（不随仓库分发）
```

## 复现

外部音频、视频、MIDI、音色库与大型数据集因许可/体量原因**不随仓库再分发**。请按 [sources.md](sources.md) 的链接与哈希自行取得，放入 `data_external/` 或各实验说明的位置，再按对应报告的复现命令运行。

- A/B/C：[scripts/README.md](scripts/README.md)
- D：[experiments/D/REPORT_D.md](experiments/D/REPORT_D.md)
- E：[experiments/E/REPORT_E.md](experiments/E/REPORT_E.md)
- F：[experiments/F/REPORT_F.md](experiments/F/REPORT_F.md)
- G：[experiments/G/REPORT_G.md](experiments/G/REPORT_G.md)
- H：[experiments/H/REPORT_H.md](experiments/H/REPORT_H.md)
- I：[experiments/I/improvisor_style_check.py](experiments/I/improvisor_style_check.py)

## 引用

> BillWGong. 《广告の小曲》音源取证、音色库鉴定与渲染管线研究报告, v2.0, 2026-12-08.

v1.0 既有脚注请继续使用 `v1.0` 标签/Release 的 `REPORT.md` 永久链接；该版本内容不变。

## 许可与边界

- 正文：CC BY 4.0；脚本：MIT。
- 目标广告音频、视频、第三方 MIDI、EAWPATS patch/SF2、音乐商店试听、B 站视频等第三方内容**不包含**在本仓库中；仅提供来源链接与哈希。
- 本研究只使用公开资源；未绕过登录、验证码或访问控制；未联系作者/公司/社区。
- 本仓库不是对既有社区调查的否定；勘误针对具体技术表述，社区贡献见报告 §10.2。
- 调查报告不写入未经证实的开发人员身份、私人联系方式或人员关联推测。
