exec(open('experiments/F/tools/verify_recovery.py').read().split('t=dec(TARGET)')[0])
x=dec(R/'experiments/E/raw/bili_BV1Gs4y1d7t6_360p.mp4');t=dec(TARGET);rows=[]
for pos in [38.220625,79.97]:
 a=x[round(pos*SR):round(pos*SR)+SR];q=t[:SR];gain=float(np.dot(q,a)/np.dot(q,q));res=float(np.linalg.norm(a-gain*q)/np.linalg.norm(a));n=512;hop=128
 def spec(v):
  frames=np.lib.stride_tricks.sliding_window_view(v,n)[::hop]*np.hanning(n);return np.abs(np.fft.rfft(frames,axis=1)).ravel()
 u,v=spec(q),spec(a);cos=float(np.dot(u,v)/(np.linalg.norm(u)*np.linalg.norm(v)));rows.append({'video_seconds':pos,'linear_gain':gain,'relative_residual':res,'magnitude_spectrogram_cosine':cos,'duration_checks':[]})
 for duration in [.25,.5,.75,1,1.25,1.5,2.]:
  m=int(duration*SR);seg=x[round((pos-.02)*SR):round((pos+duration+.02)*SR)];r=scan(t[:m],seg);rows[-1]['duration_checks'].append({'query_seconds':duration,**r})
 import wave
 for label,data in [('target',q),('video',a)]:
  f=O/f'conflict_{pos}_{label}.wav'
  with wave.open(str(f),'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(data/max(np.max(np.abs(data)),1e-9)*.85,-1,1)*32767).astype('<i2').tobytes())
(O/'conflict_detail.json').write_text(json.dumps(rows,indent=2));print(rows)
# Existing musicshop samples were downloaded but lacked matching results.
rows=[]
for f in (R/'experiments/F/raw/musicshop2019').glob('*.mp3'):
 try:
  a=dec(f);r=scan(t[:SR],a);rows.append({'file':str(f.relative_to(R)),'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'duration':len(a)/SR,**r})
 except Exception as e:rows.append({'file':str(f),'error':str(e)})
(O/'musicshop_existing.json').write_text(json.dumps(rows,indent=2));print('musicshop',rows)
