# 实验 E：穿山甲 Mock 素材包来源鉴定与上游追踪

**研究者**：BillWGong（失传媒体中文维基用户 billwgong）  
**报告日期**：2026-12-07  
**版本**：E v1.0（实验 E 独立报告；不替代 REPORT.md / REPORT_D.md）  
**继承**：REPORT.md、sources.md、实验 A/B/C、实验 D 全部报告与 raw 资源  
**引用建议**：BillWGong. 实验 E：穿山甲 Mock 素材包来源鉴定与上游追踪, v1.0, 2026-12-07.

> **勘误（2026-12-07，实验 F 追加）**：本报告关于 BV1Gs4y1d7t6 / 2023-04-19 广告合集“不存在目标音频”的整段否定已被撤回。同一视频在 38.220625 s / 79.970 s 的 1 秒窗口 NCC 为 0.964953 / 0.995406；整段低相关不能排除短片段。原文保留不改，详见 [../F/REPORT_F.md](../F/REPORT_F.md) 与 [../ERRATA.md](../ERRATA.md) 的 E/F-1、E/F-2。

> 本轮只写实际取得并复核的证据。**目标音频的上游来源仍未找到（S=0，A=0）**。本轮取得的 B 级成果是：mock 视频 `game.mp4` 的确切上游已确认为《诛仙手游》2019–2020 年“大梦天华”版本的官方天华职业 CG；同时用真实代码把 Material Center mock 机制追溯到 2020 年的编辑模式 demo，并证明 mock 分支在 bundle 内没有生产触发路径。

---

## 摘要

1. **完整重建了 Material Center mock 分支（A）**。目标音频不是孤立字符串：它是 renderer v1 物料中心 mock 开关 `useMockData` 下 `case dt.AUDIO` 的默认占位值。同一函数还返回 `game.mp4`（VIDEO）、`icon.png`（IMAGE）、两个颜色值（PROPERTY）和“物料中心文本物料”（TEXT）。v1 的 index.js、fallback.js 均有该分支；v3 3.0.24/3.1.0.1065 没有。

2. **mock 机制可追溯到 2020 年的编辑模式 demo（A）**。2020-03-31 的 1.0.124（`99093f`）和 2020-06-18 的 `8c569b` 已经包含硬编码 demo 创意（ad_id `1621166703661095`、`穿山甲App`、`icon.png`、内部审核视频 `voffline.pstatp.com/audit/m/31962d00...`，29.861 s）。1.0.317 才出现 `materialCenterManager` 与 mock switch。物料中心 mock 不是凭空出现的测试代码，而是从早期广告创意编辑器的演示数据演化而来。

3. **兄弟素材 `game.mp4` 的上游已确认（B）**。当前 mock 视频是《诛仙手游》“大梦天华”版本官方《天华职业CG》的 1080p 16:9 重编码：官方 CG 126.96 s / 720×576 / 20,283,955 bytes / `Lavf57.82.101`，mock 127.52 s / 1920×1080 / 66,406,909 bytes / `Lavf56.25.101`；波形归一化互相关 **0.9425**（滞后 +0.0745 s），chroma **0.9707**，关键帧场景一致。官方页面日期 2020-01-02，活动“大梦天华”上线 2019-06-06。

4. **发现并解释了一个 30 秒旧 demo 视频的替换（B）**。2020 年 demo 使用内部审核视频 `31962d00...`（29.861 s）；1.0.317 的 demo 数据把 `video_url` 改到 `game.mp4`，但保留 29.861 s / 2,356,696 bytes / MD5 `37e40f9f...` 元数据。当前 `game.mp4` 却是 127.52 s / 66 MB 的诛仙 CG。最合理的解释是同一路径上发生过素材替换；原 30 秒文件已不可公开取得（内部主机 `10.8.9.202`，无 Wayback 捕获）。

5. **mock 进入真实广告的调用路径被部分闭合（A/B）**。`useMockData` 在所有 bundle 中默认 `false`，bundle 内没有任何设为 `true` 的路径；它由外部编辑器/预览宿主通过 `materialCenterManager` 单例注入。正常广告 JSON 只能走 `dynamic_creative.material_center[].value`，不能触发 mock 分支。因此，代码层面“测试素材被广告配置直接触发”的路径不成立；真实广告中出现该音频，只可能来自：预览/编辑器渲染被录制、广告主直接使用该资源 URL、或 renderer 之外的服务端默认值。三者均未获实证。

6. **目标音频上游仍未知（S=0，A=0）**。目标与 mock 视频、官方 CG、官方《大梦天华》MV、2023-04-19 最早公开广告合集的音轨均不是同一录音（波形 NCC 0.01 量级）。未找到 2022-08-08 之前的同源副本；CDN 多主机/多桶均为同一对象；Common Crawl/urlscan/archive.today 无更早记录。2020 年 30 秒审核视频不可访问，无法检验“目标音频是否从该视频提取”。

---

## 1. 目标、继承与边界

### 1.1 目标

本轮不重复音色鉴定、MIDI 渲染拟合和无方向音乐搜索，重心是：

- 从实验 D 保存的 Renderer JavaScript 重建完整 mock 素材集合；
- 对兄弟素材（优先 `game.mp4`）做来源鉴定；
- 追踪 Material Center 模块的历史演化与 mock 触发路径；
- 依据真实代码/资源名定向检索上游；
- 在取得直接来源证据前，不重新进入 MIDI 溯源。

### 1.2 继承的已验证事实

- 目标 URL：`https://sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern/static/audio_material.mp3`；
- SHA-256：`44c139d9ccd6096ce729ebee8109d57d40c00aef5beea6fe62796ad12008177e`；MD5：`c6289c44f81267ac6a5b0b99053c61ed`；
- 48 kHz、双声道、128 kbps、18.084 s；ID3 `TSSE=Lavf55.10.100`，尾部 LAME tag 帧 `LAME3.98.2`；
- 2022-08-08 11:33:55 GMT（国内 `ad-pattern`）、11:36:15（`ad-pattern-sg`）、11:36:18（`ad-pattern-va`）三桶同 MD5 部署；
- Renderer 1.0.553（`0b9824`）mock 分支 `case dt.AUDIO` 直接引用该文件；
- 已知最早公开影像 2023-04-19（B站 `BV1Gs4y1d7t6`）；
- EAWPATS `acpiano` / TiMidity++ 类引擎是目前最符合目标音色的已测组合；完整制作管线未闭合。

### 1.3 本轮边界

- 不把“代码中存在某项功能”等同于“生产环境实际使用”；
- 不把旧编码器版本等同于创作时间；
- 不虚构历史存档或日期；
- 不绕过登录、验证码、访问控制；
- 不联系第三方、不修改远程仓库。

---

## 2. 方法与证据等级

| 等级 | 定义 | 本轮结果 |
|---|---|---|
| S | 直接确认目标音频原始文件、作者或明确来源 | **0** |
| A | 直接关联目标文件与某历史软件、服务或资源包 | **0（针对目标音频）**；部署/角色证据 3 组 |
| B | 独立技术证据、缩小候选或确认兄弟素材上游 | **2 组**（`game.mp4` 上游；2020 demo 素材迁移） |
| C | 技术相容性/间接线索 | 若干（社区、预览工具文档） |

工具与来源：

- 公开 CDN HEAD/GET；Wayback CDX 与 `id_` 原文；B站公开 API；完美世界官网公开视频；
- 自写脚本：mock 分支提取、MP3 取证（沿用 D）、波形 NCC、12 维 chroma 滑窗；
- 公开网页搜索（WebSearch）、GitHub issue/repo 搜索、grep.app API（失败）、Common Crawl/urlscan/archive.today（失败/受限）。

---

## 3. P0-1：完整重建 Mock 素材集合

### 3.1 真实代码结构（build `0b9824`，1.0.553）

物料中心管理器的关键字段与函数（去混淆后的等价代码；原文为压缩 JS）：

```js
function MaterialCenterManager() {
  this.visible = false;
  this.useMockData = false;          // 默认 false
  this.aiMaterialList = [];          // 由编辑器注入的物料列表
  this.materialCenterOptions = [];
  this._key_ = "materialCenterManager";
}

function getMaterialMockValue(id, fallback) {
  const mgr = getMaterialCenterManager();
  if (mgr.useMockData) {
    const m = mgr.aiMaterialList.find(x => x.id === id);
    if (m) {
      const n = getDefaultCDNBaseUrl();   // //sf3-fe-tos.pglstatp-toutiao.com/obj/ad-pattern
      switch (m.mediaType) {
        case dt.VIDEO:
          return "http://" + n + "/vendor/images/game.mp4";
        case dt.IMAGE:
          return (m.materialType === ft.APP_ICON || m.materialType === ft.DYNAMIC_ICON)
            ? "https://" + n + "/static/icon.png"
            : fallback;                    // 0b9824 中 fallback 为空
        case dt.PROPERTY:
          if (m.materialType === ft.CALC_COLOR) return "[200, 122, 133]";
          if (m.materialType === ft.CALC_GRADIENT_COLOR)
            return '["linear-gradient","to right","rgb(17,8,53)","rgb(255,99,99)"]';
          return;
        case dt.TEXT:
          return "物料中心文本物料";
        case dt.AUDIO:
          return "https://" + n + "/static/audio_material.mp3";
      }
    }
    return;
  }
  // 非 mock：读取广告主在 dynamic_creative.material_center 中配置的真实值
  return getByPath(getCurrentCreative(), "dynamic_creative.material_center")
    .find(x => x.id === id)?.value;
}
```

调用链（bundle 内实际路径）：

```js
// 只有带 materialCenterData 字段的物料砖块才进入
if (hasMaterialCenterData(brick)) {
  const v = getMaterialMockValue(Number(brick.materialCenterData));
  if (!isEmpty(v) && v !== "") return { data: v, key: "material_center" };
}
```

关键事实：

- `useMockData` 在构造函数中默认 `false`；
- bundle 内没有 `useMockData = true` 的赋值；
- `aiMaterialList` 由 `initMaterialList()` / `setAiMaterialList()` 从外部注入；
- 非 mock 分支读取 `dynamic_creative.material_center[].value`，即广告主真实素材；
- `audio_material.mp3` 没有素材 ID、音乐 ID、曲名或作者字段，是“按类型兜底”的占位 URL。

### 3.2 mock 分支返回的素材（真实存在）

| 类型 | 值 | 文件/URL | 实测 |
|---|---|---|---|
| AUDIO | `audio_material.mp3` | `.../static/audio_material.mp3` | 289,965 bytes；18.084 s；48 kHz 立体声 |
| VIDEO | `game.mp4` | `.../vendor/images/game.mp4` | 66,406,909 bytes；127.52 s；1920×1080；H.264/AAC |
| IMAGE（APP_ICON / DYNAMIC_ICON） | `icon.png` | `.../static/icon.png` | 7,796 bytes；840×870；穿山甲 logo |
| IMAGE（其他） | 空（0b9824）；1.0.317/1.0.377 为 `img_placeholder.png` | `.../static/images/img_placeholder.png` | 303,983 bytes；雪山占位图 |
| PROPERTY（CALC_COLOR） | `[200, 122, 133]` | 无文件 | 合成值 |
| PROPERTY（CALC_GRADIENT_COLOR） | `["linear-gradient","to right","rgb(17,8,53)","rgb(255,99,99)"]` | 无文件 | 合成值；1.0.377 尚无 |
| TEXT | `物料中心文本物料` | 无文件 | 测试文本 |

完整清单（49 项，含 demo 素材、UI 资源、数字人资源与上游参考）见 [asset_inventory.json](../../results/expE/asset_inventory.json)。

### 3.3 内置 demo 创意引用的素材

1.0.317 / 1.0.377 的编辑模式 demo 对象（ad_id `1621166703661095`）另引用了一组真实素材：

| 字段 | 素材 | 实测/说明 |
|---|---|---|
| `icon` | `static/icon.png` | 穿山甲 logo |
| `video.video_url` | `vendor/images/game.mp4` | 元数据仍写 29.861 s / 2,356,696 bytes / MD5 `37e40f...`；当前文件为 127.52 s |
| `dpa_images[]` | `static/images/shouji111.png` | 690×388 三台手机产品图；重复 4 次 |
| `image[].url`（默认） | `static/images/img_placeholder.png` | 680×380 雪山占位图 |
| `relative_recommend[].icon` | `static/recommend_app.png` | 248×248；视觉识别为《纪念碑谷》图标，但 demo 名称写作“小狐狸2” |
| `cover_blur` | `vendor/images/black.png` | 125 bytes 黑色占位 |
| `video.cover_url` | `img/ad.union.api/4ed2b1ad...jpeg` | 690×319 封面图 |
| `live_room_data` | Temai 商品图 2 张 + 抖音头像 URL | 商品图可下载；头像 URL 已 403 |
| `endcard` | `mock/playable-mock/index.html` | 互动剧情试玩模板；controlMap 只有图片和 2 s 视频，无音频 |

这些素材混合了**穿山甲品牌图、真实游戏广告视频、电商商品图、真实游戏图标、内部占位图**，说明 demo 包是手工拼装的测试素材集合，而不是一套统一来源的商业素材包。

### 3.4 UI 静态资源与数字人

- `static/lotties/` 下存在玻璃滑动、手柄、摇一摇、手指引导等 PNG；`static/images/` 下存在 2021 圣诞/2022 春节装饰 GIF、翻书动画 webp、长按提示、关闭按钮等。它们是 renderer UI 资源，不被 mock 分支直接返回。
- 实验 D 记录的“glass-swipe 等兄弟文件 404”是路径拼错：资源加载器实际拼 `/static/lotties/`，这些文件均存在（200）。这是对 D 的一处方法修正，不影响音频结论。
- v3 3.1.0.1065 有 `aiHuman` 数字人组件，默认图 `2025317ai_human_2.png`、`2025324ai_human_placeholder.png` 等，均为 APNG/PNG 交互 UI；**v3 没有 `audio_material` 或 AUDIO mock 分支**。

---

## 4. P0-2：Renderer 时间线与 Material Center 演化

### 4.1 构建时间线

| build | 版本/时间 | 来源 | mock 分支 | AUDIO | demo 创意 | 备注 |
|---|---|---|---|---|---|---|
| `99093f` | 1.0.124，2020-03-31 | Bitdefender + 线上 | 无 | 无 | **有** | 编辑模式 demo；内部审核视频 31962d00...，29.861 s |
| `8c569b` | 2020-06-18 | Wayback | 无 | 无 | **有** | 同一 demo；无 `materialCenterManager` |
| `a1aa15` | 1.0.317 | 国际 package + 线上 | **有** | 无 | 有 | 新增 mock switch；VIDEO/IMAGE/PROPERTY/TEXT；IMAGE 兜底 img_placeholder |
| `bd0d24` | 1.0.377，2022-03-30 | Tweasel + 线上 | 有 | **无** | 有（片段） | 主链路实测在用；仍无 AUDIO |
| `1aff91` | 国际 2023-07 | Tweasel 2023-07-25/26 + 线上 | 有 | **有** | 无 | 首次观测到 AUDIO；新增渐变颜色；改用 `getDefaultCDNBaseUrl()` |
| `ec5e2b` | 1.0.542，2024-08-09 | Wayback + 线上 | 有 | 有 | 无 | AUDIO 保留 |
| `c1855e` | 1.0.550，2024-09-30 | Wayback + 线上 | 有 | 有 | 无 | AUDIO 保留 |
| `0b9824` | 1.0.553，2024-07-03/06 | Wayback + 线上 | 有 | 有 | 无 | 主证据构建 |
| `1.0.2512` | 当前 main | 线上 | 有 | 有 | 无 | 当前仍引用 `audio_material.mp3` |
| v3 `3.0.24` | 2024-07 package | 线上 | 无 | 无 | 无 | v3 无该 mock 分支 |
| v3 `3.1.0.1065` | 当前 engines.v3 | 线上 | 无 | 无 | 无 | 数字人 APNG，无音频 |

结论：

- mock 分支引入窗口：**2020-06-18（无）至 1.0.317（有）**；
- AUDIO case 引入窗口：**2022-03-30（1.0.377 无）至 2023-07-25（1aff91 有）**；
- 音频资源部署：**2022-08-08**，正好落在窗口内；
- demo 创意在 1.0.542 已移除；
- v3 与 v1 的物料中心 mock 分支无继承关系。

### 4.2 mock 分支的具体演化

| 版本 | 返回类型 | IMAGE 兜底 | CDN 解析 |
|---|---|---|---|
| 1.0.317 | VIDEO / IMAGE / PROPERTY(CALC_COLOR) / TEXT | `img_placeholder.png` | 硬编码 `g.b` + `/obj/ad-pattern` |
| 1.0.377 | 同上 | `img_placeholder.png` | 硬编码 `m.b` + `/obj/ad-pattern` |
| 1aff91 | 上述 + PROPERTY(CALC_GRADIENT_COLOR) + **AUDIO** | 空字符串 | `getDefaultCDNBaseUrl()`（按区域桶） |
| 1.0.553 | 同 1aff91 | 空字符串 | 同上 |
| 1.0.2512 | 同 1aff91 | 空字符串 | 同上 |

这解释了国际版为何能自动指向 `ad-pattern-sg` / `ad-pattern-va`：AUDIO 分支使用 `getDefaultCDNBaseUrl()`，而该方法按宿主/区域返回桶名；三个桶中的文件 MD5 相同。

### 4.3 2020 demo → 2022 mock：一条真实的素材迁移链

2020-03-31 的 1.0.124 编辑模式 demo：

```js
this._creative_ = {
  ad_id: "1621166703661095",
  button_text: "点击下载",
  icon: "https://sf3-ttcdn-tos.pstatp.com/obj/ad-pattern/static/icon.png",
  app: { app_name: "穿山甲App", app_size: 10432, comment_num: 8888, score: 4 },
  dynamic_creative: { price: ["10","200","3000"], color: "#CC00FF" },
  image: [ { url: u }, { url: u }, { url: u } ],   // u = img_placeholder.png
  video: {
    video_url: "http://voffline.pstatp.com/audit/m/31962d0000b1d49478bc42/?mosaickey=...",
    video_duration: 29.861
  },
  title: "穿山甲，让全球app更有价值",
  description: "穿山甲，让全球app更有价值",
  source: "穿山甲"
};
```

到 1.0.317，同一个 demo 对象的 `video_url` 变为 `game.mp4`，但 `video_duration` 仍是 `29.861`，并新增 `size: 2,356,696`、`file_hash: 37e40f9f577169d0e05293dced20e47c`。当前 `game.mp4` 是 127.52 s / 66,406,909 bytes 的诛仙 CG，与这些元数据不符。结合 2022-03-11 的 `game.mp4` Last-Modified，最合理的解释是：

1. 2020：30 秒内部审核视频 `31962d00...`；
2. 1.0.317：同一 30 秒视频迁移到 CDN 路径 `vendor/images/game.mp4`，元数据保留；
3. 2022-03-11：该路径上出现 127.52 秒的诛仙 CG（更可能是替换，但无法完全区分）；
4. 2022-08-08：新增 `audio_material.mp3`，AUDIO mock case 随后进入 1aff91。

第 3 步是“覆盖”还是“另一份文件替换”无法从现有证据完全区分；但元数据与当前文件的矛盾是确定的。

### 4.4 对 P0 五个问题的回答

1. **为什么测试素材会出现在真实广告中？**  
   代码层面，mock 分支不能被正常广告 JSON 触发（见 §6）。测试素材若出现在成片广告中，最可能是编辑/预览环境被录制，或广告主把该资源 URL 当作真实素材使用，或 renderer 之外的服务端默认值。没有证据支持“正常广告配置直接触发 mock”。

2. **mock 模式是否存在可由正常广告配置触发的分支？**  
   没有。`useMockData` 只在 `materialCenterManager` 单例上，默认 `false`；bundle 内无 true 赋值；广告数据只影响 `aiMaterialList`/`dynamic_creative.material_center`，不影响该旗标。

3. **是否另有组件直接引用相同音频？**  
   没有。`audio_material` 在每个 v1 bundle 中只出现 1 次；`fallback.js` 同样是 1 次；`vendors~lp-sdk.js`、v3 bundle 均为 0 次。

4. **物料中心是否继承自更早的广告创意系统？**  
   有代码级证据：2020-03/06 的编辑模式 demo 已包含硬编码创意数据；1.0.317 才出现 `materialCenterManager` 与 mock switch。二者共享同一 demo 对象、同一 ad_id、同一 icon 和同一 29.861 s 视频元数据。因此“物料中心 mock 继承自早期创意编辑器 demo”是合理且可复核的演化路径（B）。

5. **默认音频是否从其他字节产品迁移而来？**  
   没有证据。音频的编码指纹、无标题/作者、与 demo 视频/CG/MV 均不匹配，不能证明来自其他字节产品。2020 内部审核视频不可访问，无法排除“从该视频提取”的可能，但也无正面证据。

---

## 5. P0-3：兄弟素材来源鉴定

### 5.1 `game.mp4` → 官方《天华职业CG》（B）

**官方来源**：

- 页面：`https://zx.wanmei.com/appreciate/video/20200102/221637.shtml`（《诛仙》手游官网，“天华职业CG”）；
- 视频：`https://webdownload.wmupd.com/webdownload/client/zx_thcg_0102.mp4`；
- 20,283,955 bytes；126.96 s；720×576；H.264 + AAC；`Lavf57.82.101`；Last-Modified 2020-01-02 09:20:58 GMT。

**mock 文件**：

- 66,406,909 bytes；127.52 s；1920×1080；H.264 + AAC 44.1 kHz；`Lavf56.25.101`；Last-Modified 2022-03-11 15:59:52 GMT。

**同源核验**：

| 指标 | 结果 | 解释 |
|---|---|---|
| 波形 NCC | **0.9425**，滞后 +0.0745 s | 同一录音，仅重编码/时间偏移 |
| chroma 最大平均余弦 | **0.9707** | 同一音乐/对白结构 |
| 关键帧 | 1 s、20 s、40 s、60 s、80 s、100 s、120 s 场景对应 | 官方 4:3 画面被裁切/放大为 16:9 1080p |
| 时长 | 126.96 vs 127.52 s | 容器/编码 padding 差异 |

**活动背景**：

- “大梦天华”版本 2019-06-06 上线，新职业天华；
- 官方新闻 2019-05-31、2019-06-04、2019-06-06；
- 视频页路径日期 2020-01-02（官方视频归档日期）。

**结论**：`game.mp4` 是官方天华职业 CG 的 1080p 重编码；这是本轮唯一确认的兄弟素材上游（B）。它**不**证明目标音频与诛仙活动有关。

**编码器年代的含义**：CG 内容为 2019–2020 年，但 mock 文件写入 `Lavf56.25.101`（FFmpeg 2.7，2015 年构建）。这说明“旧编码器 ≠ 旧内容”，也说明字节侧或广告主侧确实存在用旧 FFmpeg 处理较新素材的管线。该事实削弱“`Lavf55.10.100` 必然代表 2013 年创作”的推断，但**不能**单独证明目标音频也是旧管线产物。

### 5.2 30 秒旧 demo 视频：发现、元数据与不可达

- 2020 编辑模式 demo 使用 `http://voffline.pstatp.com/audit/m/31962d0000b1d49478bc42/?mosaickey=31962d0000b1d49478bc42`，`video_duration = 29.861`。
- 该域名 DNS 解析到私有地址 `10.8.9.202`，HTTP/HTTPS 均超时；Wayback 无捕获；精确视频 ID 搜索无公开结果。
- 1.0.317 demo 元数据保留 `29.861 s`、`2,356,696 bytes`、`MD5 37e40f9f577169d0e05293dced20e47c`，但 URL 已改为 `game.mp4`。
- 当前 `game.mp4` 为 127.52 s / 66 MB，说明原 30 秒对象已被替换。

**判定**：原 30 秒视频是“2020 demo → 2022 mock”迁移链中的缺失环节；它可能包含与目标音频相关的音频，但**没有任何可检验的公开副本**。这是一条明确的开放线索，不是已证实来源。

### 5.3 `icon.png`

- 840×870，7,796 bytes，Last-Modified 2022-03-11 04:25:04。
- 视觉为穿山甲（Pangle）四竖条 logo + 文字。
- demo 中 `app_name = 穿山甲App`，`icon` 指向同一文件。
- 结论：平台品牌素材，不是第三方素材；与音频无来源关系。

### 5.4 demo 图片：手工拼装的测试素材

| 素材 | 视觉/来源 | 判定 |
|---|---|---|
| `shouji111.png` | 三台手机产品图（iPhone/OPPO/Huawei 风格） | 电商/产品图，无 EXIF/上游；文件名“手机111” |
| `img_placeholder.png` | 雪山风景占位图 | stock photo 风格；无上游 |
| `recommend_app.png` | 《纪念碑谷》应用图标 | 真实第三方游戏图标；demo 却写“小狐狸2” |
| Temai 商品图 ×2 | 小鱼干、蟹黄罐 | 抖音电商 Temai 资源；第三方商品图 |
| `black.png` | 125 bytes 黑色图 | 合成占位 |
| `float-layer.png` | 促销浮层 | 内部 demo UI |

这些素材的组合方式（真实品牌 + 假名称 + 占位图）进一步支持：mock 包是**手工拼装的演示/测试素材集合**，不是一套有统一版权来源的商业素材包。

### 5.5 互动试玩 mock

- `mock/playable-mock/index.html`（8.6 KB）与 `index.js`（230 KB）是通用互动剧情试玩模板；
- controlMap 只有图片和 2 秒视频片段（`剧情选择1-0.mp4`、`1-0成功.mp4`），没有音频条目；
- 运行时代码支持 AUDIO 类型，但 demo 数据未使用。
- 结论：该模板不是目标音频的来源。

---

## 6. P0-4：Mock 素材进入真实广告的调用路径

### 6.1 代码路径

```text
广告 JSON (dynamic_creative.material_center)
        │
        ▼
物料砖块 materialCenterData = 某个 material id
        │
        ▼
getMaterialMockValue(id)
        │
        ├── useMockData === false ──► 读取 material_center[id].value（广告主真实 URL）
        │
        └── useMockData === true  ──► 按 mediaType 返回内置占位：
                                      VIDEO  -> game.mp4
                                      IMAGE  -> icon.png / 空
                                      AUDIO  -> audio_material.mp3
                                      ...
```

`useMockData` 的来源：

- 构造函数默认 `false`；
- bundle 内无 `true` 赋值；
- 由外部编辑器/预览宿主通过 `materialCenterManager` 单例设置；
- HTML 模板 `window.SDK_INJECT_DATA="{{SDK_INJECT_DATA}}"` 由宿主替换，但 creative 数据本身不包含该旗标的读取路径。

### 6.2 三种可能路径（按证据强度排序）

| 路径 | 说明 | 证据状态 |
|---|---|---|
| A. 预览/编辑器渲染被录制 | 编辑器的 mock/预览模式显示默认音频，用户录屏后传播 | 代码支持；未取得具体预览页面/录制证据 |
| B. 广告主直接使用资源 URL | 广告主把 `audio_material.mp3` 填入自己的 `material_center[].value` | 技术上可行；未在公开广告数据中观察到 |
| C. renderer 之外的默认值 | 服务端/模板/其他组件也引用同一文件 | **未发现**其他代码引用；无法排除服务端 |

**不能**把“代码中存在 mock 分支”直接等同于“生产环境实际使用该分支”。本轮能确定的是：**正常广告配置不能直接触发 mock**；因此“测试素材被广告配置自动带入生产”这一假说缺乏代码支持。

### 6.3 预览工具文档（C）

穿山甲 SDK 预览工具文档（`https://www.csjplatform.com/supportcenter/5427`）说明：

- 预览工具仅用于测试环节（Debug 包）；
- 需要前置申请权限、开启“全局广告预览模式”；
- 支持的素材类型为小图、横版大图、组图、横版视频、竖版视频、竖版大图、直播拉流；**文档未列出音频素材**。

这支持“预览/测试环境存在独立的素材注入链”，但不能直接证明本目标音频来自该工具。

### 6.4 结论

- 代码层面：mock 进入真实广告的路径**没有闭合**；闭合的是“正常广告 JSON 不能触发 mock”这一负向路径。
- 若要在生产环境看到该音频，必须存在上述 A/B/C 之一；目前均无直接证据。
- 这也是为什么“目标音频出现在广告中”不能反推“它是某个广告主的商业音乐”。

---

## 7. P1：部署前相同音频与同源核验

### 7.1 与已知兄弟/参考音频的比对

| 对比 | 波形 NCC | chroma | 判定 |
|---|---|---|---|
| 目标 vs `game.mp4` 音轨 | 0.0112 | 0.7407 | 不是同一录音 |
| 目标 vs 官方天华 CG 音轨 | 0.0108 | 0.7407 | 不是同一录音 |
| 目标 vs 官方《大梦天华》MV | 0.0097 | 0.6935 | 不是同一录音/片段 |
| 目标 vs 2023-04-19 最早广告合集音轨 | -0.0203 | 0.6926 | 下载音轨中不存在目标 |
| `game.mp4` vs 官方 CG | **0.9425** | **0.9707** | 同一录音，确认上游 |

> chroma 对调性音乐普遍偏高（0.69–0.74），不能单独作为同源证据；波形 NCC 是判据。上表的 chroma 只用于说明“调性相似不等于同源”。

### 7.2 更早副本搜索

| 路线 | 结果 |
|---|---|
| Wayback CDX（国内 `ad-pattern`） | 仅 2026-11-29 捕获，SHA-256 与目标一致 |
| Wayback CDX（`ad-pattern-sg` / `ad-pattern-va`） | 无更早捕获 |
| Wayback CDX（旧主机 `sf3-ttcdn-tos.pstatp.com`） | 无捕获 |
| CDN 多主机 × 三桶矩阵 | 全部同一对象，Last-Modified 均为 2022-08-08 11:33:55 |
| Common Crawl 精确 URL（2022-40/2023-06/2023-50/2024-33） | 索引 504 / 无记录 |
| urlscan | 仅 30 天窗口，无记录 |
| archive.today | 超时/无捕获 |
| 精确字符串搜索（`audio_material.mp3`、`aiMaterialList`、`物料中心文本物料`） | 无公开代码/页面命中 |
| GitHub issue/repo、grep.app | 无命中/受限 |
| 目标 MD5/SHA-256 搜索 | 无公开结果 |

### 7.3 结论

- 没有取得 2022-08-08 之前的同源音频（A=0）；
- 没有取得目标音频的原始文件、作者、曲名或版权元数据（S=0）；
- 没有取得目标音频与任何具体历史素材包/服务的直接关联（A=0）；
- 目标音频与已知兄弟视频/官方 CG/MV 不是同一录音；
- 2020 年 30 秒审核视频不可访问，是唯一尚未排除的“同包旧音频”线索，但无正面证据。

---

## 8. 来源关系图

### 8.1 Mermaid

```mermaid
graph TD
  T["目标音频 audio_material.mp3<br/>SHA-256 44c139d9...<br/>来源未知"]
  M["Material Center mock 分支<br/>case dt.AUDIO"]
  U["useMockData（默认 false）<br/>外部编辑器/预览宿主"]
  P["穿山甲 ad-pattern CDN<br/>国内/SG/VA 三桶"]
  V["mock 视频 game.mp4<br/>127.52 s / 66 MB"]
  CG["官方《天华职业CG》<br/>126.96 s / 2020-01-02"]
  ZX["《诛仙手游》大梦天华<br/>2019-06-06"]
  I["icon.png<br/>穿山甲 logo"]
  D["2020 编辑模式 demo<br/>ad_id 1621166703661095"]
  A0["内部审核视频 31962d00...<br/>29.861 s（不可达）"]
  G30["原 30 s game.mp4<br/>MD5 37e40f...（不可得）"]
  S["shouji111.png<br/>三手机产品图"]
  H["img_placeholder.png<br/>雪山占位图"]
  R["recommend_app.png<br/>纪念碑谷图标"]
  MV["《大梦天华》MV<br/>320.6 s"]
  V3["v3 aiHuman APNG<br/>无 audio_material"]

  T -->|"AUDIO mock 默认值"| M
  M -->|"由 useMockData 门控"| U
  M -->|"getDefaultCDNBaseUrl()"| P
  V -->|"VIDEO mock 默认值"| M
  V -->|"重编码（NCC 0.9425）"| CG
  CG -->|"官方活动视频"| ZX
  I -->|"品牌素材"| P
  D -->|"video_url"| A0
  D -->|"元数据迁移"| G30
  D -->|"video_url 改为"| V
  D -->|"dpa_images"| S
  D -->|"默认图"| H
  D -->|"relative_recommend"| R
  T -.->|"不是同一录音（NCC 0.011）"| CG
  T -.->|"不是同一录音（NCC 0.010）"| MV
  T -.->|"未检验（不可达）"| A0
  V3 -.->|"无引用"| T
```

### 8.2 文本关系

```text
已验证（实线）：
  目标音频 --AUDIO mock--> Material Center --useMockData--> 外部编辑器/预览宿主
  Material Center --getDefaultCDNBaseUrl--> 穿山甲 ad-pattern（三桶）
  game.mp4 --VIDEO mock--> Material Center
  game.mp4 --重编码--> 官方天华职业CG --官方--> 诛仙手游大梦天华
  icon.png --品牌--> 穿山甲
  2020 demo --video_url--> 内部审核视频 31962d00...（不可达）
  2020 demo --元数据迁移--> 原 30 s game.mp4 --路径替换--> 当前 127 s game.mp4

候选（虚线）：
  2020 demo --图片--> shouji111 / img_placeholder / 纪念碑谷图标
  目标音频 --可能提取自--> 原 30 s demo 视频（无证据，不可检验）

阴性：
  目标音频 ≠ game.mp4 / 官方 CG / 大梦天华 MV / 2023 广告合集音轨
  v3 数字人组件 --无 audio_material 引用--> 目标音频
```

---

## 9. 成功标准判定

| 标准 | 判定 | 说明 |
|---|---|---|
| **S：原始文件、作者或明确原始来源** | **未达成** | 未找到原始 MIDI、作曲者、曲名、版权元数据或母带文件 |
| **A：早于穿山甲部署的同源音频，或具体历史素材包** | **未达成（针对目标音频）** | 无 2022-08-08 前副本；无具体素材包关联。A 级仅用于“目标文件的平台角色/部署” |
| **B：兄弟素材确切上游，并建立与目标音频的实际关联** | **部分达成** | `game.mp4` 上游 = 官方天华职业CG（B，实证）；它与目标音频的实际关联仅为“同一 mock 分支的兄弟素材”，**不是同一录音/同一来源** |
| **闭合 mock 素材进入真实广告的调用路径** | **部分达成** | 证明正常广告配置不能触发 mock；三种可能路径均未实证 |

**结论一句话**：目标音频是穿山甲 renderer v1 物料中心的 AUDIO mock 占位素材；其兄弟视频 `game.mp4` 已被确认为《诛仙手游》官方天华职业 CG 的重编码；mock 机制可追溯到 2020 年编辑模式 demo；但目标音频本身的作者、原始文件和上游来源仍未找到（S=0，A=0）。

---

## 10. 对 D / REPORT 的修正与补充

1. **修正 D 的“兄弟文件 404”**：`glass-swipe`、`playable/gamepad.png`、`hand.png` 等并非缺失；资源加载器实际拼接 `/static/lotties/`，这些文件均 200。D 探测的是 `/obj/ad-pattern/glass-swipe/` 等错误路径。该修正不影响 D 的音频结论。
2. **补充 D 未发现的 2020 demo 谱系**：1.0.124 / `8c569b` 已有硬编码 demo 创意和内部审核视频 `31962d00...`；1.0.317 才加入物料中心 mock switch。
3. **补充 30 秒 demo 视频与当前 `game.mp4` 的元数据矛盾**：demo 元数据仍是 29.861 s / 2,356,696 bytes / MD5 `37e40f...`，当前文件为 127.52 s / 66 MB。该矛盾是素材替换的直接证据。
4. **补充编码器年代的反例**：`game.mp4` 内容为 2019–2020 年，但编码器是 `Lavf56.25.101`（2015 年构建）。这支持 D 的“不能把编码器版本当创作时间”，并说明旧 FFmpeg 管线可能处理较新素材。
5. **补充负向调用路径**：`useMockData` 在 bundle 内无 true 赋值；正常广告配置不能触发 mock。这是对“测试素材为何进入真实广告”的代码级回答。

---

## 11. 下一步建议

1. **优先寻找 2020 内部审核视频 `31962d00...` 的公开副本**：它可能包含目标音频；但当前主机私有、无 Wayback、无公开 ID 命中。若未来取得，先做波形 NCC/编码器对比，再决定是否重启 MIDI 溯源。
2. **寻找穿山甲/巨量引擎公开广告创意数据集**：若某数据集包含 2022–2023 年的 `audio_material.mp3` 作为真实素材，可闭合“B 路径”（广告主直接使用资源 URL）。
3. **寻找预览/编辑器录屏**：若能证明某条“广告の小曲”视频来自编辑器预览，可闭合“A 路径”。
4. **不要**在没有新直接证据的情况下重复 MIDI 音色拟合或全网音频搜索；本轮已证明目标与已知兄弟音频/官方视频不是同一录音。
5. 若只能提交阶段性成果：本轮可写入维基的新事实是“目标文件是穿山甲物料中心 AUDIO mock 默认素材；mock 机制源自 2020 编辑模式 demo；`game.mp4` 是诛仙手游天华 CG 的重编码；正常广告配置不能触发 mock”。这些均有代码/文件/测量证据，但**不涉及作者**。

---

## 附录：交付物

- [FINDINGS.md](FINDINGS.md)：本轮新增发现（F-E1–F-E9）
- [EVIDENCE.md](EVIDENCE.md)：证据台账（E-E01–E-E41）
- [asset_inventory.json](../../results/expE/asset_inventory.json)：49 项素材/参考清单（哈希、HTTP 头、媒体信息）
- [asset_provenance.json](../../results/expE/asset_provenance.json)：来源关系图（节点/边/阴性）
- [renderer_history.json](../../results/expE/renderer_history.json)：11 个构建的时间线、mock 变体、结论
- [audio_comparison.json](../../results/expE/audio_comparison.json)：波形/chroma 比对指标
- [manifest.json](../../results/expE/manifest.json)：取得文件的哈希与来源
- [search_log.md](search_log.md)：调查路线、查询、结果与失败原因
- `raw/`：本轮取得的原始素材（不纳入 Git）
