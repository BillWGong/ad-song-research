import pathlib,json,hashlib,datetime,csv,zipfile,shutil,re,os
R=pathlib.Path.cwd();F=R/'experiments/F';O=R/'results/expF/recovery';inv=json.loads((O/'inventory.json').read_text());new=[json.loads(l) for l in (O/'new_short_scan.jsonl').read_text().splitlines()];conf=json.loads((O/'conflict.json').read_text());detail=json.loads((O/'conflict_detail.json').read_text());ver=json.loads((O/'versions.json').read_text());meta={}
for p in [*pathlib.Path('results/expF').glob('*.jsonl'),*pathlib.Path('experiments/F/raw').rglob('meta.jsonl')]:
 for l in p.read_text().splitlines():
  try:
   x=json.loads(l)
   if x.get('bvid') and x.get('pubdate'):meta.setdefault(x['bvid'],x)
  except:pass
with (O/'ranked_candidates.csv').open('w') as w:
 c=csv.writer(w);c.writerow(['file','source_url','stored_pubdate_utc','ncc','video_offset','target_start','rate','sha256','date_status'])
 for x in sorted(new,key=lambda x:(meta.get(pathlib.Path(x['file']).stem,{}).get('pubdate',9999999999),-x.get('ncc',0))):
  bv=pathlib.Path(x['file']).stem;m=meta.get(bv,{});ts=m.get('pubdate');c.writerow([x['file'],'https://www.bilibili.com/video/'+bv,datetime.datetime.fromtimestamp(ts,datetime.timezone.utc).isoformat() if ts else '',x.get('ncc'),x.get('offset_s'),x.get('target_start_s'),x.get('query_rate'),x.get('sha256'),'stored metadata only; placeholder community dates require revalidation'])
logs=[];log_env=os.environ.get('TRAE_LOG_DIR','');lr=pathlib.Path(log_env)
for p in (lr.rglob('*.log') if log_env and lr.exists() else []):
 counts={}
 try:
  with p.open(errors='replace') as h:
   for line in h:
    for term in ['experiments/F','sting_match.py','vfine_download.py','bili_batch.py','batch_match.py']:
     if term in line:counts[term]=counts.get(term,0)+1
  if counts:logs.append({'path':str(p),'bytes':p.stat().st_size,'matching_log_lines':counts})
 except:pass
(O/'trae_log_presence.json').write_text(json.dumps(logs,indent=2))
summary=f'''# 实验F：接管与恢复报告

日期：2026-12-07。没有clone、网络下载、远程修改或推送；原有脚本和A/B/C实验未改动。新增脚本独立保存于F/tools。

## 实质成果

纠正实验E对BV1Gs4y1d7t6的错误阴性判断：同一份E保存的视频，38.220625秒的1秒窗口NCC=0.964953，79.970秒NCC=0.995406；对应幅度谱相似度分别{detail[0]['magnitude_spectrogram_cosine']:.6f}、{detail[1]['magnitude_spectrogram_cosine']:.6f}。后者可用约0.03490倍目标波形解释，残差约9.57%。证据支持目标开头短录音存在于当前本地视频，不等于完整18秒音乐存在。

原始链接：https://www.bilibili.com/video/BV1Gs4y1d7t6?t=79
第二位置：https://www.bilibili.com/video/BV1Gs4y1d7t6?t=38
保存的公开API元数据pubdate=1681894978（2023-04-19）；其本身不能排除后续换源。尚未取得当年音轨存档，因此不把发布日期等同音轨历史完整性证明。

## 冲突原因

完整18秒查询不能用来排除1秒截取；本次整段窗口最大NCC仅0.120832，而短窗口高分在两个明确时间点复现。旧脚本还存在对信号逐点减未来窗口均值、局部复核分母口径不一致、复核时带通目标与原始候选混用、粗步长选点可能漏峰等问题。保留原脚本；没有将其所有旧阴性结果升级为可靠排除。

旧Codex保存音轨与E保存视频容器哈希不同，但解码后均96.23475秒、全长零延迟余弦相似度0.997727。因此未观察到足以解释矛盾的版本替换；不能推断历史上绝无换源。
视频SHA256：{conf['sha256']}
旧音轨SHA256：{ver['old_sha256']}
目标原MP3 SHA256：44c139d9ccd6096ce729ebee8109d57d40c00aef5beea6fe62796ad12008177e

## 恢复与新增分析范围

实盘清点449个媒体文件，逐一保存哈希。原JSONL包含B站151份整段结果、151份短查询结果；V.Fine108份整段及108份短查询结果；FreePD98份短查询结果等，完整计数见inventory.json。恢复时38个已下载文件缺少有效短查询结果；此次全部补测，无解码失败，未重复下载。
独立新扫描采用8kHz单声道浮点PCM、每采样点正确去均值NCC；取目标0、4、8、12秒开始的1秒窗口，速率0.98/1/1.02。覆盖38文件，不是全音频任意片段穷尽检索。2022组某文件解码有重复时间戳警告，保留来源，不能将其阴性视为完全排除。
旧短查询最高的5个历史合集也独立复核，无强命中（最大约0.2794）。较新社区音频出现0.979—0.999的实际阳性，用于验证混音/压缩条件下仍可检出；不能用占位pubdate刷新最早记录。

## 对照

自匹配约1.0；固定随机种子插入目标并加噪的阳性NCC=0.989987且准确定位1秒；随机噪声阴性最大0.039006。另使用现有音乐商店试听与历史合集作为真实阴性参照。高分仍需跨窗口、频谱、出处共同判断，不能以阈值自动认定整首同源。

## 其他现有成果抢救

musicshop2019/ms2019_a.mp3与ms2019_b.mp3完全同哈希ef036651dd9d643a06b5568f019b2f1f9e9f3e04b0812bd15888897a1e283410，51.0955秒，独立查询约0.04519，属于一份重复录音而非两个候选。没有找到原始API/URL关联证据，不能借目录名证明它就是2019年入库曲目。
V.Fine与FreePD旧结果已汇总，最高短窗口分数约0.407，未形成作者/原曲命中；不重复全量运行。旧Codex Lakh索引及报告仍在，未重新扫描或改写旧结论。

## 最早记录与未完成项

本轮没有发现早于2023-04-19的新强匹配。实质新增为：修复最早已知影像记录的音频证据链并纠正E的错误否定。原作者、原始MIDI、曲名、部署前来源均未知。
历史音乐商店完整API映射、搜索结果中尚未下载的视频、人工听审及更早历史音轨存档仍未完成；不将此报告标为整个实验F已穷尽完成。没有新增下载是按先处理库存原则执行。

## 人工验证材料

results/expF/recovery内保存目标与视频1秒片段（分别归一化响度，仅用于听审）及上下排列的频谱图。上图目标，下图视频。未声称已由独立人工听审确认。其他调查者可直接开原视频跳到38.22和79.97秒试听。

## 复现

在项目根运行python3 experiments/F/tools/verify_recovery.py（已完成项脚本带恢复跳过；争议对照会重新计算）；更细数据由verify_conflict_detail.py产生，版本与旧候选复核由verify_prior_top.py产生。依赖FFmpeg、numpy、scipy；目前复用旧Codex工作区的work/audio_libs。路径见脚本，迁移环境需修改。

## 现场日志

已定位TRAE日志，仅保存与本项目脚本名称相关的存在性/行数摘要，不导出会话敏感内容。日志行数不是命令次数；未独立证实“120条命令/68%”的进度统计。未发现下载/匹配任务进程继续运行。git工作区原本有未提交改动，均保留。
'''
(F/'REPORT_F.md').write_text(summary)
(F/'BREAKTHROUGH.md').write_text('# 可直接核验的新增证据\n\n本轮未找到原作者或更早记录。新增价值是纠正实验E的历史音频冲突：\n\n'+summary.split('## 实质成果\n\n')[1].split('## 冲突原因')[0]+'\n独立对照、频谱、窗口长度检验与版本比对见EVIDENCE.md及results/expF/recovery。该结论针对本地文件；当年音轨未换源尚不能证明。\n')
(F/'FINDINGS.md').write_text('# F新增结果\n\n1. 两个短片段复现旧Codex高NCC，纠正E的整段阴性误用。\n2. 两份旧保存的音轨高度一致，不支持用版本差异解释本次冲突。\n3. 38份未分析库存补测完毕；早期组未取得新强匹配。\n4. 两个musicshop试听为完全相同录音。\n5. 原作者与更早音轨证据仍未知。\n')
(F/'EVIDENCE.md').write_text('# F证据索引\n\n'+''.join('- `results/expF/recovery/'+p.name+'`\n' for p in sorted(O.iterdir()) if p.is_file())+'\n原始视频：experiments/E/raw/bili_BV1Gs4y1d7t6_360p.mp4；元数据同目录同BV号JSON。目标原文件复用旧Codexoutputs/evidence/audio_material.mp3，哈希见报告。频谱图上目标、下视频。\n')
(F/'CORRECTIONS.md').write_text('# 修正\n\n- E称目标音频不在2023-04-19合集的下载音轨中：撤回这一排除结论。短窗口已在两个位置复现；整段比较无权排除短片段。\n- 不把所有旧NCC/chroma低分当作曲库排除，旧算法滤波与均值口径有缺陷。\n- 社区候选表中的统一pubdate=1780000000是占位值，不能用于历史排序或刷新最早记录。\n- musicshop2019两份试听是重复文件；目录名不等于历史API来源证明。\n- 仅据当前bundle未发现赋true，不能证明所有外部调用不可能；E中“只可能来自三条路径”的封闭表述应保留外部运行时未知。\n- 没有修订E原文，所有修正独立留痕于F。\n')
(F/'search_log.md').write_text('# 接管执行日志\n\n2026-12-07：检查现场与7个指定脚本，读取原JSONL、E报告；清点哈希；生成RECOVERY与BREAKTHROUGH初版；独立实现NCC；完成争议视频、多窗口/频谱/两版本比对；补测38份库存及2个重复试听；复核旧高分5项；保存对照与图像；读取TRAE日志存在性摘要；生成F全部报告。\n\n没有新增网络请求、下载、Renderer考古、音色实验、全库MIDI重扫或远程写入。\n')
with (F/'RECOVERY.md').open('a') as w:w.write('\n## 接管后完成状态\n\n38份待短查询文件已全部处理，2份musicshop重复文件已分析；原分析未汇总项已形成F报告。历史目录与API映射、人工听审及新增网络调查保持未完成，不能说F已穷尽。\n')
manifest=[]
for p in list(F.glob('*.md'))+list((F/'tools').glob('*.py'))+list(O.glob('*')):
 if p.is_file():manifest.append({'path':str(p.relative_to(R)),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(F/'manifest.json').write_text(json.dumps({'date':'2026-12-07','status':'recovery_and_local_priority_checks_complete; further_provenance_research_pending','files':manifest},ensure_ascii=False,indent=2))
