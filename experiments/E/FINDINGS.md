# 实验 E 新增发现（FINDINGS）

**日期**：2026-12-07  
**范围**：只列本轮此前没有的发现。实验 A/B/C/D 已收录的事实不重复。  
**证据等级**：S / A / B / C（定义见 [EVIDENCE.md](EVIDENCE.md)）。本轮 **S=0，A=0（针对目标音频上游）**。

> **勘误（2026-12-07，实验 F）**：下方“2023-04-19 广告合集不存在目标音频”的阴性结论已被撤回。该视频 38.220625 s / 79.970 s 的 1 秒窗口 NCC 为 0.964953 / 0.995406。原文保留，详见 [../F/REPORT_F.md](../F/REPORT_F.md) 与 [../ERRATA.md](../ERRATA.md) E/F-1、E/F-2。

---

## F-E1（A）Material Center mock 分支的完整素材集合已重建

**发现**：在 renderer v1 的 `materialCenterManager` 中，`useMockData=true` 时按 `mediaType` 返回以下真实存在的素材：

| 类型 | 值 |
|---|---|
| VIDEO | `http://<base>/vendor/images/game.mp4` |
| IMAGE（APP_ICON/DYNAMIC_ICON） | `https://<base>/static/icon.png` |
| IMAGE（其他） | 1.0.317/1.0.377 为 `img_placeholder.png`；1.0.553 起为空 |
| PROPERTY | `[200, 122, 133]` / `["linear-gradient","to right","rgb(17,8,53)","rgb(255,99,99)"]` |
| TEXT | `物料中心文本物料` |
| AUDIO | `https://<base>/static/audio_material.mp3` |

`audio_material` 在每个 v1 bundle 中只出现 1 次；没有素材 ID、曲名、作者或音乐 ID 字段。

**意义**：目标音频不是孤立文件，而是物料中心 AUDIO 类型的“按类型兜底”占位值；这为“它是测试/预览素材”提供了代码级依据，但仍不证明作者。

---

## F-E2（A）mock 机制可追溯到 2020 年的编辑模式 demo

**发现**：2020-03-31 的 1.0.124（`99093f`）和 2020-06-18 的 `8c569b` 已包含硬编码 demo 创意：

```js
this._creative_ = {
  ad_id: "1621166703661095",
  button_text: "点击下载",
  icon: "https://sf3-ttcdn-tos.pstatp.com/obj/ad-pattern/static/icon.png",
  app: { app_name: "穿山甲App", app_size: 10432, comment_num: 8888, score: 4 },
  dynamic_creative: { price: ["10","200","3000"], color: "#CC00FF" },
  image: [{ url: u }, { url: u }, { url: u }],   // u = img_placeholder.png
  video: {
    video_url: "http://voffline.pstatp.com/audit/m/31962d0000b1d49478bc42/?mosaickey=...",
    video_duration: 29.861
  },
  title: "穿山甲，让全球app更有价值",
  description: "穿山甲，让全球app更有价值",
  source: "穿山甲"
};
```

1.0.317 才出现 `materialCenterManager` 与 mock switch（VIDEO/IMAGE/PROPERTY/TEXT，无 AUDIO）。两者共享同一 demo 对象、同一 ad_id、同一 icon 和同一 29.861 s 视频元数据。

**意义**：物料中心 mock 不是独立测试代码，而是从 2020 年广告创意编辑器的演示数据演化而来（B 级代码谱系）。这是本轮对“Material Center 继承自更早创意系统”的正面回答。

---

## F-E3（B）`game.mp4` 的上游是《诛仙手游》官方天华职业 CG

**发现**：

- 官方视频：`https://webdownload.wmupd.com/webdownload/client/zx_thcg_0102.mp4`；
- 官方页面：`https://zx.wanmei.com/appreciate/video/20200102/221637.shtml`；
- 官方：126.96 s，720×576，20,283,955 bytes，`Lavf57.82.101`，Last-Modified 2020-01-02；
- mock：127.52 s，1920×1080，66,406,909 bytes，`Lavf56.25.101`，Last-Modified 2022-03-11；
- 波形 NCC **0.9425**（+0.0745 s），chroma **0.9707**，关键帧场景一致。

**意义**：这是本轮唯一确认的兄弟素材确切上游（B）。诛仙“大梦天华”版本 2019-06-06 上线，新职业天华。该视频被重编码为 1080p 16:9 后作为 mock VIDEO 使用。

**注意**：这**不**证明目标音频与诛仙活动有关；目标与 CG 音轨波形 NCC 仅 0.0108。

---

## F-E4（B）发现 30 秒旧 demo 视频与当前 `game.mp4` 的替换关系

**发现**：

- 2020 demo 使用内部审核视频 `voffline.pstatp.com/audit/m/31962d0000b1d49478bc42`，29.861 s；
- 1.0.317 demo 的 `video_url` 改为 `game.mp4`，但保留 `29.861 s`、`2,356,696 bytes`、`MD5 37e40f9f577169d0e05293dced20e47c`；
- 当前 `game.mp4` 是 127.52 s / 66,406,909 bytes / 1080p 的诛仙 CG，与元数据不符；
- 内部审核视频域名 DNS 为私有 `10.8.9.202`，无 Wayback 捕获，精确 ID 搜索无结果。

**意义**：mock 包不是 2022 年一次性生成的，而是经历了“2020 内部视频 → CDN game.mp4 → 2022 诛仙 CG 替换”的迁移/替换。原 30 秒视频是唯一可能承载“同包旧音频”的缺失环节，但不可公开取得。

---

## F-E5（A）mock 分支在 bundle 内没有生产触发路径

**发现**：

- `useMockData` 在 `materialCenterManager` 构造函数中默认 `false`；
- 所有 v1 bundle（index.js、fallback.js、1.0.2512）内没有 `useMockData = true` 的赋值；
- 它由外部编辑器/预览宿主通过单例设置；
- 正常广告 JSON 只影响 `aiMaterialList` / `dynamic_creative.material_center`，不影响该旗标；
- 非 mock 分支读取 `dynamic_creative.material_center[].value`，即广告主真实素材。

**意义**：代码层面“正常广告配置直接触发 mock”的路径不成立。若真实广告中出现该音频，只能来自预览/编辑器渲染、广告主直接使用资源 URL、或 renderer 之外的服务端默认值；三者均未实证。

---

## F-E6（B，阴性）目标音频与所有已检查的兄弟/官方音轨都不是同一录音

**发现**：

| 对比 | 波形 NCC | 判定 |
|---|---|---|
| 目标 vs `game.mp4` | 0.0112 | 不是同一录音 |
| 目标 vs 官方天华 CG | 0.0108 | 不是同一录音 |
| 目标 vs 官方《大梦天华》MV | 0.0097 | 不是同一录音/片段 |
| 目标 vs 2023-04-19 最早广告合集 | -0.0203 | 下载音轨中不存在 |
| `game.mp4` vs 官方 CG | **0.9425** | 同一录音，确认上游 |

**意义**：排除了“目标音频是 `game.mp4` 音轨”“是诛仙 CG/MV 片段”等假说。目标音频与兄弟视频只是同一 mock 包中的并列素材，不是同一来源。

---

## F-E7（B）mock 包是手工拼装的测试素材集合

**发现**：demo 包同时包含：

- 穿山甲 logo（`icon.png`）；
- 真实游戏广告视频（诛仙天华 CG 重编码）；
- 电商/产品图（`shouji111.png`：三台手机）；
- 雪山 stock 占位图（`img_placeholder.png`）；
- 《纪念碑谷》图标（`recommend_app.png`，demo 名称却写“小狐狸2”）；
- 抖音电商 Temai 商品图（小鱼干、蟹黄罐）；
- 测试文本、假价格、假评分、假评论数、假 ad_id。

**意义**：这不是一套有统一版权来源的商业素材包，而是手工拼装的演示/测试集合。目标音频最可能也是其中的测试/示例素材，而非为某广告专门制作的商业音乐；但该推断仍需直接来源证据。

---

## F-E8（B）v3 数字人组件与目标音频无关

**发现**：v3 3.1.0.1065 有 `aiHuman` 数字人组件，默认图为 `2025317ai_human_2.png`、`2025324ai_human_placeholder.png` 等 APNG/PNG；v3 没有 `audio_material`、AUDIO mock 分支或音频引用。

**意义**：2026 年社区描述的“AI 生成人像广告”可能使用 v3 数字人组件，但该组件本身不引用目标音频；不能把“数字人广告使用该音频”作为代码证据。

---

## F-E9（C）预览工具文档支持测试链路，但不含音频素材类型

**发现**：穿山甲 SDK 预览工具文档（`https://www.csjplatform.com/supportcenter/5427`）说明预览工具仅用于 Debug 测试、需申请权限、开启全局广告预览模式；支持的素材类型为小图、横版大图、组图、横版视频、竖版视频、竖版大图、直播拉流，**未列出音频**。

**意义**：存在独立的测试/预览素材注入链，但不能直接证明目标音频来自该工具；只能作为“测试素材进入预览环境”的间接支持。

---

## 对既有报告的修正

1. **D 的“兄弟文件 404”是路径错误**：`glass-swipe/fingerPointer.png`、`playable/gamepad.png`、`hand.png` 等实际位于 `/static/lotties/` 下，均 200。该修正不影响 D 的音频结论。
2. **补充 D 未发现的 2020 demo 谱系**：1.0.124 / `8c569b` 已有 demo 创意和内部审核视频；1.0.317 才加入物料中心 mock switch。
3. **补充 30 秒 demo 视频与当前 `game.mp4` 的元数据矛盾**：这是素材替换的直接证据。
4. **补充编码器年代反例**：`game.mp4` 内容为 2019–2020 年，但编码器为 `Lavf56.25.101`（2015 年构建），说明旧编码器不等于旧内容。

---

## 一句话结论

**本轮首次证明：目标音频是穿山甲 renderer v1 物料中心的 AUDIO mock 占位素材；mock 机制源自 2020 年编辑模式 demo；兄弟视频 `game.mp4` 是《诛仙手游》官方天华职业 CG 的重编码；正常广告配置不能触发 mock；但目标音频的作者、原始文件和上游来源仍未找到（S=0，A=0）。**
