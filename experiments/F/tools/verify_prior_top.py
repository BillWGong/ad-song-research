exec(open('experiments/F/tools/verify_recovery.py').read().split('t=dec(TARGET)')[0])
t=dec(TARGET);rows=[]
a=[json.loads(l) for l in pathlib.Path('results/expF/bili_sting.jsonl').read_text().splitlines()];a.sort(key=lambda r:r.get('refined_ncc',-1),reverse=True)
for old in a[:5]:
 p=R/'experiments/F/raw/bili'/old['file'];x=dec(p);r=scan(t[:SR],x);rows.append({'file':str(p.relative_to(R)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'prior':old,'independent':r})
(O/'prior_top_recheck.json').write_text(json.dumps(rows,indent=2));print([(r['file'],r['independent']) for r in rows])
# Two independently saved versions of the disputed video, audio-track comparison.
old=pathlib.Path(os.environ.get('CODEX_WORK',''))/'work/bili_277_audio.m4s';new=R/'experiments/E/raw/bili_BV1Gs4y1d7t6_360p.mp4'
if old.exists():
 a,b=dec(old),dec(new);n=min(len(a),len(b));record={'old':str(old),'old_sha256':hashlib.sha256(old.read_bytes()).hexdigest(),'new_sha256':hashlib.sha256(new.read_bytes()).hexdigest(),'old_duration':len(a)/SR,'new_duration':len(b)/SR,'zero_lag_audio_cosine':float(np.dot(a[:n],b[:n])/(np.linalg.norm(a[:n])*np.linalg.norm(b[:n])))};(O/'versions.json').write_text(json.dumps(record,indent=2));print(record)
