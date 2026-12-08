import pathlib,json,hashlib,subprocess,datetime,sys
R=pathlib.Path.cwd(); F=R/'experiments/F'; O=R/'results/expF/recovery';O.mkdir(parents=True,exist_ok=True)
media=[];metadata={};results={};pending=[]
for p in (F/'raw').rglob('*'):
 if p.suffix.lower() in ['.m4a','.mp3','.wav','.mp4']:
  media.append({'path':str(p.relative_to(R)),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
for p in (R/'results/expF').glob('*.jsonl'):
 a=[];bad=0
 for l in p.read_text().splitlines():
  try:a.append(json.loads(l))
  except:bad+=1
 results[p.name]={'rows':len(a),'malformed':bad,'errors':sum('error' in x for x in a)}
for folder,out in [('bili','bili_sting.jsonl'),('lipu','lipu_sting.jsonl'),('vfine','vfine_sting.jsonl'),('freepd','freepd_sting.jsonl'),('community','community_sting.jsonl'),('lipu2022','lipu2022_sting.jsonl'),('lipu2022_11','lipu2022_11_sting.jsonl')]:
 done=set()
 p=R/'results/expF'/out
 if p.exists():
  for l in p.read_text().splitlines():
   try:
    x=json.loads(l)
    if 'error' not in x:done.add(x.get('file'))
   except:pass
 for p in (F/'raw'/folder).glob('*'):
  if p.suffix.lower() in ['.m4a','.mp3','.mp4'] and p.name not in done:pending.append(str(p.relative_to(R)))
(O/'inventory.json').write_text(json.dumps({'media':media,'prior_results':results,'pending_short_scan':pending},ensure_ascii=False,indent=2))
(F/'RECOVERY.md').write_text('# 实验 F 现场恢复\n\n恢复日期：2026-12-07。未clone、未下载、未修改原脚本。\n\n'+f'找到 {len(media)} 个现有媒体文件，逐一保存SHA256。结构化台账见 results/expF/recovery/inventory.json。\n\n## 已完成且有结果\n\n'+''.join(f'- {k}：{v["rows"]} 行，错误 {v["errors"]} 行，损坏JSON {v["malformed"]} 行。\n' for k,v in results.items())+'\n## 已下载未完成短片段分析／中断\n\n'+''.join('- '+x+'\n' for x in pending)+'\n## 分析完成未汇总\n\n上述原始JSONL未有F正式报告；高分需要独立复核，不能直接认定命中。\n\n## 尚未完成\n\n争议视频的独立对照验证、早期候选排序、旧音乐商店证据汇总及最终F报告。未发现匹配/下载命令仍运行；TRAE应用本身运行不等于任务在运行。\n')
(F/'BREAKTHROUGH.md').write_text('# 实验 F 可核验新增证据\n\n接管时尚无经独立复核的新最早记录或原曲命中。不得将旧结果高分直接视为突破。验证结果完成后更新。\n')
print('media',len(media),'pending',len(pending),pending)
