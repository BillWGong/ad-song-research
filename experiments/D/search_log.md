# 实验 D 检索日志（search_log）

**日期**：2026-12-07  
**原则**：只记录实际做过的检索/取证；失败路线写明失败原因与终止条件。  
**网络说明**：`web.archive.org`、`data.tweasel.org` 等站点在本机直连超时；Wayback 通过**本机系统代理**（`127.0.0.1:12450`，系统设置中已存在的 HTTP 代理）访问成功。这不是绕过任何登录/验证码/访问控制，只是使用本机既定网络出口。`data.tweasel.org` 即使经代理仍超时。

---

## 一、P0 穿山甲历史资源考古

### D-01 线上 CDN 直接取证

| 查询/动作 | 结果 |
|---|---|
| HEAD `.../renderer/package.json` | 200，当前 version 1.0.2512 |
| HEAD `.../renderer/0b9824/index.js` | 200，1,286,455 bytes，MD5 `c1af1755…` |
| HEAD `.../renderer/99093f/index.js`（sf3-ttcdn） | 200，245,135 bytes，MD5 `0f4eeff8…` |
| HEAD `.../renderer/bd0d24/index.js` | 200，1,079,691 bytes，MD5 `e256d3f5…`；同目录 package.json 200，version 1.0.377 |
| HEAD `.../renderer/a1aa15/index.js` | 200，937,309 bytes；国际 package.json 指向 a1aa15，version 1.0.317 |
| HEAD `.../renderer/ec5e2b/index.js` | 200，1,283,172 bytes；同目录 package.json version 1.0.542 |
| HEAD `.../renderer/c1855e/index.js` | 200，1,286,050 bytes；同目录 package.json version 1.0.550 |
| HEAD `.../build/renderer/1.0.0.2512/index.js` | 200，1,518,867 bytes，MD5 `47c2294b…` |
| HEAD `.../static/audio_material.mp3` | 200，289,965 bytes，ETag `c6289c44…`，Last-Modified 2022-08-08 11:33:55 GMT |
| HEAD 国际 SG/VA 桶同名文件 | 200，同一 MD5；Last-Modified 11:36:15 / 11:36:18 GMT |
| 版本路径 1.0.0.124/553/800/1000/1200/1500/1800/2000/2200 | 全部 404；只有 2512 存在（旧版路径已下线，但旧 build hash 仍保留） |
| 尝试目录列举 `.../static/`、`.../renderer/`、`?prefix=` | 均无对象列表（403/404/JSON 错误）；TOS 不支持匿名列举 |

**终止条件**：确认 CDN 可按已知 build hash 取旧文件；无法按版本号枚举，需要外部历史清单提供 build hash。

### D-02 Wayback CDX 枚举

| 查询 | 结果 |
|---|---|
| `sf3-ttcdn-tos.pstatp.com/obj/ad-pattern/*` | 仅 2 条：`renderer/8c569b/index.html`（2020-06-18）、`renderer/package.json`（2024-07-03） |
| `sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/*` | 68 条；含 `0b9824`、`ec5e2b`、`c1855e` 的 index.js/index.html/fallback.js；`static/audio_material.mp3`（2026-11-29） |
| `package.json*`（带 query）前缀 | 无 2021–2023 捕获 |
| `sf1/sf2/sf6-fe-tos`、`sf1/sf2/sf6-ttcdn`、`v3-be-pack` 的 `obj/ad-pattern/*` | 无相关捕获 |
| `build/renderer/*`、`renderer-v3-test/*` | 无捕获 |

**结论**：Wayback 对 `ad-pattern` 的覆盖极稀疏，只有 2020、2024、2026 三个断面；无法用它补 2021–2023 的构建清单。

### D-03 历史 renderer JS 字符串检索（实际执行）

对 `99093f`（1.0.124）、`bd0d24`（1.0.377）、`a1aa15`（1.0.317）、`1aff91`（2023-07 国际）、`ec5e2b`（1.0.542）、`c1855e`（1.0.550）、`0b9824`（1.0.553）、`1.0.0.2512`、v3 `3.1.0.1065` 逐文件统计：

`audio_material`、`audio`、`Audio`、`AUDIO`、`defaultMusic`、`defaultAudio`、`backgroundMusic`、`musicId`、`audioId`、`ad-pattern/static`。

| 构建 | audio_material | audio/AUDIO | 结论 |
|---|---|---|---|
| 99093f（1.0.124，2020） | 0 | 0 | 无音频 |
| bd0d24（1.0.377，2022-03 实测） | 0 | 0 | 无音频 |
| a1aa15（1.0.317） | 0 | 0 | 无音频；无 `getDefaultCDNBaseUrl` |
| 1aff91（2023-07 国际） | 1 | >0 | 有 mock 音频分支 |
| ec5e2b / c1855e / 0b9824 / 2512 | 1 | >0 | 有 mock 音频分支 |
| v3 3.1.0.1065 | 0 | 1（类别名） | v3 不走该 mock 路径 |

**说明**：任务给定的 `defaultMusic` / `defaultAudio` / `backgroundMusic` / `musicId` / `audioId` 在这些 bundle 中**全部不存在**（计数 0）。真实字段是物料中心的 `mediaType=AUDIO` + `useMockData`，以及 `getDefaultCDNBaseUrl()`；按任务要求，以实际代码字段为准继续追踪。

### D-04 代码上下文分析

- 定位 `audio_material` 唯一出现点：物料中心 `getMaterialValue` 的 mock 分支。
- 定位 `getDefaultCDNBaseUrl`：`"//"+getDefaultCDNHost()+"/obj/"+getDefaultCDNBucket()`。
- 定位 `getDefaultCDNHost`：返回模块级 `ft=Object(u.a)()`；`u.a` 为 `"sf"+(e?"1":"3")+"-fe-tos."+(t?"pglstatp-toutiao-b.com":"pglstatp-toutiao.com")`，即 `sf3-fe-tos.pglstatp-toutiao.com`。
- 定位 `getDefaultCDNBucket`：返回 `"ad-pattern"`。
- `useMockData`：构造函数默认 `false`；bundle 内无设为 `true` 的赋值；由外部宿主/编辑器注入。
- 结论：mock/预览用途，非正常线上广告的默认取值。

### D-05 其他历史资源/测量数据

| 路线 | 动作 | 结果 |
|---|---|---|
| Bitdefender 2020 报告 | 抓取博客原文 | 2020-03-31；引用 version 1.0.124 / build 99093f；index.js MD5 与线上一致 |
| EasyList Issue #8119 | GitHub API 取 issue + comments | 2021-06-16；仅记录 `renderer/package.json` 路径，无版本号/build |
| Tweasel `informed-consent` | 搜索索引中的 Datasette 行 + GitHub `datasets.json` | 2022-03-30 15:02 UTC，iOS FlipClock/3，`package.json?aid=5000546&version_code=4.1.0.2`，build `bd0d24`；数据集为 2022-03/04 |
| Tweasel `monkey-july-2023` | 搜索索引中的 Datasette 行 | 2023-07-25/26，`sf16-static.i18n-pglstatp.com/obj/ad-pattern-va|sg/renderer/1aff91/*` |
| `data.tweasel.org` 直连/代理 | 多次 curl | 连接超时；站点 HTTPS 不可达；未取得完整行数据 |
| Common Crawl index | 404/504 多种前缀/精确查询 | pglstatp 前缀 504；`sf3-ttcdn` 无相关捕获；未用于结论 |
| urlscan.io API | `domain:sf3-fe-tos...` 搜索 | 免费窗口仅近 30 天，无历史命中 |
| AlienVault OTX | URL 指标 general/http_scans | 可读今日扫描；`url_list` 403（需授权），未绕过 |
| grep.app / Sourcegraph | `audio_material.mp3` 代码搜索 | 安全验证/登录阻断，无结果 |
| GitHub issue 搜索 | `"audio_material.mp3"` | total_count=0 |

### D-06 Pangle SDK 功能时间线

| 动作 | 结果 |
|---|---|
| 抓取 Android SDK 版本发布记录 `csjplatform.com/supportcenter/5395` | 5.0.0.3（2022-12-19）新增“穿山甲有声广告”与录音权限 |
| 抓取 iOS 版本记录 `.../5373` | 未出现“有声广告/录音权限”字样；不作时间锚点 |
| 抓取预览工具文档 `.../5427` | 仅证明存在广告预览工具与素材类型，不涉及音频 mock |

### D-07 mock 资产包旁证

| 动作 | 结果 |
|---|---|
| HEAD `vendor/images/game.mp4` | 66,406,909 bytes；Last-Modified 2022-03-11 15:59:52；ffprobe `encoder=Lavf56.25.101`；AAC 44.1 kHz |
| HEAD `static/icon.png` | 7,796 bytes；Last-Modified 2022-03-11 04:25:04 |
| 结论 | mock 视频/图片同批 2022-03-11 入库；视频是 2015 时代旧编码，支持“旧资产重传” |

### D-08 兄弟文件探测（阴性）

对 `audio_material.mid/.wav/`（无扩展）、`audio.mid`、`audio.mp3`、`music.mid`、`music.mp3`、`default_audio.mp3`、`default_music.mp3`、`bgm.mp3`、`audio_material_1.mp3`、`audio_material_source.mp3` 共 12 个名字做 HEAD：全部 404。Wayback `static/*` 中也只有 `audio_material.mp3` 一个音频。停止：不再扩大猜测字典。

---

## 二、P0 SolMiRe 与历史 MIDI 转换服务

| 动作 | 结果 |
|---|---|
| `solmire.com` 直连 | 已停服；CNAME 到 `pltraffic7.com`，parking 页面 |
| Wayback CDX `solmire.com/*` | 2009–2026 大量页面；抓取 about/advanced/home/chords/midi-info/ringtone-info/help 等 |
| Advanced 页（2010-11-27） | 15 个 soundfont，含 **EAWPats**、FluidR3、Merlin Vienna；64–256 kbps；Stereo/Mono；Reverb/Chorus |
| Home 页（2010-11-01） | 默认 SGM V2.01、128Kbps Stereo；Tempo/Key；15 sets |
| Help 页（2012-10-06） | 上传/转换/编辑/特效/Karaoke 流程 |
| 2016 midi-info 页 | conversion settings；MP3 波形；站点仍运行 |
| mp3download.php（2012-12-02） | 下载 URL 为 `http://solmire.com/uploads/<name>.mp3`；上传文件约 1 小时后删除 |
| CDX `solmire.com/uploads/*` | 无 MP3 存档（仅 `/uploads` 目录 301/200） |
| 站点源码/技术文档 | 未找到；无 FFmpeg/LAME 证据 |
| Web 搜索 “solmire ffmpeg/lame/timidity” | 无有效结果；SEO 垃圾页居多 |
| GitHub 仓库搜索 `solmire` | API 返回异常/限流；无可用仓库 |

**结论**：SolMiRe 能力匹配（EAWPats/128 kbps/混响），但无可取得的输出样本与编码器证据；保持 B 级候选。

---

## 三、P1 原始 MIDI 定向追踪

| 动作 | 结果 |
|---|---|
| `midishow.com/zh-tw/midi/257671.html` | 可访问；2026-08-25 上传；拂晓_Music 扒谱；MIDI TYPE 1；1.26 KB；16 s；BPM 120；双钢琴轨 |
| `midishow.com/zh-tw/midi/download?id=257671` | 返回页面要求 3 积分/登录；**未绕过**，记录障碍 |
| midishow 搜索 `广告の小曲` | 仅该扒谱条目；无原始 MIDI |
| B站 `BV1rQM66uEoQ`（拂晓_Music 扒谱视频） | 2026-08-05 发布；评论为翻奏/求谱，无来源 |
| B站 `BV1Gs4y1d7t6`（2023-04-19 广告合集） | 已知最早影像；评论有人称查过 2022-08-14 起的广告系列未找到更早 |
| B站 `BV1whNR6uEAa`（wiki 研究视频） | 描述汇总社区线索：2026-01-29 首个专门视频；2026-04-03 古筝曲混入；2026-03-30 Games Station 说法；2026-05-03 “2019 起源”与 Noriaki 8039 说法 |
| Noriaki 8039《Blue Moon》 | Apple Music/Gaana：2023-05-19；晚于 2023-04-19；未取得音频 |
| 陈新《我如古城一般爱你》 | 2024-12-31 专辑；只能给 2024-12 上界；C 级 |
| EAWPATS 包内 demo | 解压清单只有 .pat/文档，无 MIDI/MP3；无 demo 曲路线 |

---

## 四、P1 历史编码软件

| 动作 | 结果 |
|---|---|
| 解析目标 MP3 帧/Xing/LAME tag（`mp3_forensics.py`） | ID3 TSSE=Lavf55.10.100；Info 帧内偏移 197 也有 Lavf55.10.100；尾部 LAME3.98.2 + 0x55；CBR 128/48k/立体声；754 音频帧 |
| 当前 FFmpeg 63 对照编码 | TSSE=Lavf63.1.102；Info 帧无 Lavf 串；LAME4.0 tag 结构不同 → 目标确为旧版布局 |
| Web 搜索 `"Lavf55.10.100" "LAME3.98.2"` | 无结果 |
| Web 搜索软件/发行包 | 未找到同时带该组合的公开构建或样本 |
| 结论 | 能确认“旧 FFmpeg + 旧 LAME 一次转码”，不能区分在线服务/桌面软件/平台旧流程 |

---

## 五、失败/终止路线汇总

| 路线 | 失败原因 | 是否还有价值 | 终止条件 |
|---|---|---|---|
| Wayback 补 2021–2023 构建 | 无捕获 | 有，但需其他数据源 | 已穷尽 CDX 前缀/域名/查询串 |
| Common Crawl 枚举 | 504/索引过载 | 低 | 多次重试仍 504 |
| Tweasel 全量查询 | HTTPS 不可达 | 有，搜索索引已给关键行 | 站点恢复后再查 |
| urlscan 历史 | 免费窗口 30 天 | 低 | 无 API key |
| OTX url_list | 403 | 低 | 需授权，不绕过 |
| 代码搜索 | 安全验证 | 中 | 换用 GitHub issue/仓库搜索，仍无 |
| midishow 原 MIDI | 积分/登录 | 低（本来也是扒谱） | 不绕过 |
| SolMiRe 输出样本 | 1 小时删除，无存档 | 中 | 无公开样本 |
| 兄弟 MIDI/WAV | 404 | 低 | 12 个候选全 404 |
| 社区来源候选 | 时间不符/无证据 | 低 | 记录为 C 级 |

---

## 六、如果继续，下一条最有价值的路线

1. **优先**：获取 2022-08 至 2022-12 的国内 renderer 构建（build hash 或 package.json 快照），确认 `audio_material.mp3` 是否在“有声广告”上线时就被引入，并查看当时的物料中心/模板默认值逻辑。
2. **并行**：在 2013–2015 年的 SolMiRe 用户成品/论坛附件中寻找带 `Lavf55.10.100 + LAME3.98.2` 的 MP3；若找到同指纹样本，可把 SolMiRe 从 B 升到 A。
3. **低成本**：检索 2010–2015 年中文广告模板/素材站的钢琴 BGM 试听目录，寻找 8 小节、120 BPM、ii–V–I 的相同循环（限定目录，不做全网 MIDI 扫描）。
