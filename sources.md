# 外部来源、哈希与许可状态

本文件记录研究使用的外部资料。**除特别说明外，第三方音频、音色库与平台资源不随本仓库再分发。**

## 1. 目标音频

| 项目 | 内容 |
|---|---|
| URL | `https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/static/audio_material.mp3` |
| 获取时间 | 2026-12-05（本地）；2026-12-06 HEAD 复核 HTTP/2 200 |
| 大小 | 289,965 bytes |
| MD5 | `c6289c44f81267ac6a5b0b99053c61ed` |
| SHA-256 | `44c139d9ccd6096ce729ebee8109d57d40c00aef5beea6fe62796ad12008177e` |
| 属性 | 48 kHz / 2 ch / 128 kbps / 18.084 s；ID3 `TSSE=Lavf55.10.100`；尾部 `LAME3.98.2` |
| Last-Modified | `Mon, 08 Aug 2022 11:33:55 GMT`（仅对象时间声明，不是创作/首传时间） |
| 许可 | 穿山甲/平台广告素材，未发现公开再分发许可 → **仅链接 + 哈希，不再分发** |

## 2. 网易云再上传（社区所称“母带”）

| 项目 | 内容 |
|---|---|
| 本地文件名 | `ADSONG.wav`（实际为 MP3） |
| 元数据 | title=广告的小曲；artist/album_artist=Mn_miY；album=喜欢的 |
| 163 key | programId=3709588533；musicId=3328467461；djId=3400843517；radioId=979875251；createTime=1765659822167（2025-12-14 Asia/Shanghai） |
| 大小 | 761,028 bytes |
| MD5 | `f330deeb70dcef0af1095746ea4bfb64` |
| SHA-256 | `785ce8caf5111b543574c301d091ba5f79ea9b5faa2475fd9920a75a2501aeb2` |
| 属性 | 44.1 kHz / 2 ch / 320 kbps / 18.599 s；Lavf58.76.100；L/R 相关 1.000000；side/mid 0 |
| 许可 | 用户再上传，许可不明 → **仅链接/元数据 + 哈希，不再分发** |

## 3. EAWPATS（GUS patch 集）

| 项目 | 内容 |
|---|---|
| 原始作者 | Eric A. Welsh |
| 版本 | EAWPATS 12（changelog 最后一条 `[eawpats12]`；acpiano/britepno 日期 2002-04-10） |
| 项目内包 | `eawpats.zip`，32,032,699 bytes，SHA-256 `19087fa4a40e25ec39a09cffcc9f775fc22d88bc971a7a9831e075cdae2ee1e3` |
| `acpiano.pat` | SHA-256 `a3702d1febc474106babc76e3b498240b34ae2c815755de0843caa46d36552d0` |
| `britepno.pat` | SHA-256 `f5e0172e9d56c1cc787a8d4d20f16bc97a7808de63804c1c07a77a4e1af4a043` |
| 许可 | 包内 `copyrigh.txt`：fameware，非商业，需署名；Analog drumset/pistol 等少数文件禁止商业使用；其余（含 acpiano）“fully public domain as far as I know” |
| 再分发 | 为避免与“整套 fameware/非商业”声明冲突，**本仓库不再分发**；请按原作者声明使用 |

原始下载链接：2015 年 Dropbox 原链已失效；2018-02-07 补链 `https://www.dropbox.com/s/4hftbg8e0erf4fj/eawpats.zip?dl=0`（本环境不可达）。

## 4. eawpats.sf2（SoundFont 转换版）

| 项目 | 内容 |
|---|---|
| 仓库 | `https://github.com/jami223/eawpats` |
| 提交 | `57ce08a2a0d6e308b3be57c2ebcdbe1c3fb45db8`（2022-11-15，“Add files via upload / eawpats.sf2 soundfont”） |
| 仓库文件 | `eawpats the soundfont.7z`，22,836,886 bytes |
| 7z SHA-256 | `677e80be076c29cdb1afb29162a3dbd1108340f21b266a0a2c8c32c032b6a99e` |
| 7z MD5 | `243e10a4fb8473dadddfebaf6ab5dda1` |
| 解出 SF2 | `eawpats.sf2`，34,300,668 bytes |
| SF2 SHA-256 | `dc11abae7f39240c7b25f67549e9c2fc424f6106ed0358cf80a9d4c628d9b3b3` |
| SF2 MD5 | `3d0c3171dbeea09d7362b4e59b5dfcc8` |
| 归档内时间 | 2022-11-02 22:19:37 |
| 许可 | 仓库未提供 LICENSE；转换者未声明许可 → **不再分发** |
| 版本不确定性 | 无黑八侧哈希；未取得 2015/2018 原始包；SF2 INFO 为空 |

发布史：ZDoom 论坛 `https://forum.zdoom.org/viewtopic.php?t=50217`，Bashe 于 2015-12-24 发布，使用 Awave Studio + Viena；作者自述改了 volume、decay/release，整体更干（去掉了 TiMidity++ 的大量混响）。

## 5. 传播与代码证据

| 来源 | 链接/标识 | 用途 |
|---|---|---|
| B 站 2023-04-19 视频 | `https://www.bilibili.com/video/BV1Gs4y1d7t6`；pubdate 1681894978 | 38.220625 s NCC 0.964953；79.970 s NCC 0.995406；支持局部录音同源，不等于逐字节一致 |
| Bitdefender 2020 报告 | `https://www.bitdefender.com/en-gb/blog/labs/infected-zoom-apps-for-android-target-work-from-home-users` | renderer 1.0.124、`99093f`、JS MD5 `0f4eeff8f4ebfa230471c43dbf2e8bae` |
| 2020 renderer JS | `https://sf3-ttcdn-tos.pstatp.com/obj/ad-pattern/renderer/99093f/index.js` | 245,135 bytes；无 `audio_material` 字面串 |
| EasyList #8119 | `https://github.com/easylist/easylist/issues/8119` | 2021-06-16 记录 `renderer/package.json` 路径 |
| Wayback 2024 清单 | `https://web.archive.org/web/20240703045503id_/https://sf3-ttcdn-tos.pstatp.com/obj/ad-pattern/renderer/package.json` | renderer 1.0.553 / build `0b9824` |
| 2024 renderer JS | `https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/renderer/0b9824/index.js` | 1,286,455 bytes；MD5 `c1af1755b44c18c6a139efaadcaaddad`；含 `/static/audio_material.mp3` |
| 当前清单 | renderer 1.0.2512 / build 1.0.0.2512；v3 3.0.1065 | mock 分支引用 |

### 5.1 历史软件源码

| 软件 | 版本/提交 | 用途 |
|---|---|---|
| Impro-Visor | `550bbb554962249aceb0e82a72142e3e5b3c0d4a`（2019-06-19，10.2） | 145 个 `.sty`、chord/bass pattern、`comp-swing`、voicing |
| Musical MIDI Accompaniment | v16.06（2016-06-17 tag） | `lib/stdlib` 默认样式；本仓库仅保存对比结果 |
| ChordPulse | 2.6（2020 安装包） | 本地样式/工程截图与模板时序；不重新分发安装包 |

Impro-Visor 源码：`https://github.com/Impro-Visor/Impro-Visor`；样式与核心类路径见 [REPORT.md](REPORT.md) §18。

## 6. 检索语料（阴性覆盖）

| 语料 | 链接 | 覆盖 |
|---|---|---|
| Lakh clean MIDI | `https://colinraffel.com/projects/lmd/`；`http://hog.ee.columbia.edu/craffel/lmd/clean_midi.tar.gz` | 遍历 17,256、成功评分 17,182（99.57%）、125 复筛、12 逐小节；未扫完整 176,581 |
| FreePD | 项目内 `outputs/public_music/waveform_comparison.json` | 12 首 |
| V.Fine | `https://pro-api.vfinemusic.com/web/music/list` | 109 首中实比 20 首 + Zema 全曲 |
| Incompetech | 项目内 `work/incompetech/mp3/` | Silent Film/Comedy 31 首 |
| musicshow 谱面 | `https://www.midishow.com/zh-tw/midi/257671.html` | 403，未取得 MIDI |
| Shazam | 多窗口 | 结果冲突，判为假阳性 |

## 7. 工具

- TiMidity++ 2.15.0；WildMIDI 0.5.1；FluidSynth 2.6.3；FFmpeg（当前环境，libmp3lame）；Python 3 + numpy/scipy；7-Zip (`7zz`)。
- FluidSynth 陷阱：`-R 0` 不会关闭混响；必须用 `-o synth.reverb.active=0` / `-o synth.chorus.active=0`。
- SF2 的 gen16/gen15 缺省为 0；需在 MIDI 中加入 CC91/CC93 才能触发混响/合唱。

## 8. 再分发检查结论

| 文件 | 许可状态 | 是否纳入仓库 |
|---|---|---|
| 目标 `audio_material.mp3` | 平台素材，许可不明 | 否（链接 + 哈希） |
| 网易云 `ADSONG.wav` | 用户再上传，许可不明 | 否（元数据 + 哈希） |
| `eawpats.zip` / `.pat` | fameware，非商业、需署名 | 否（链接 + 哈希） |
| `eawpats.sf2` / `.7z` | 仓库无 LICENSE，转换者未声明 | 否（链接 + 哈希） |
| B 站视频 / 截图 | 平台内容 | 否（链接） |
| `experiments/F/raw/` | B 站/社区音视频原始捕获 | 否（`.gitignore` 排除） |
| `results/expG/review/` | Lakh 第三方 MIDI/音频复核片段 | 否（`.gitignore` 排除；仅 `index.json` 索引保留） |
| 本研究脚本、报告、JSON | 自有 | 是（MIT / CC BY 4.0） |
| 研究生成的 MIDI | 基于目标音频的近似转录，非原始 MIDI | 是（仅作实验输入，MIT） |