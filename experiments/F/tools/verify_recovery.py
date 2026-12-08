import sys,pathlib,json,hashlib,subprocess,time,os
CODEX_WORK=os.environ.get('CODEX_WORK','')
sys.path.insert(0,str(pathlib.Path(CODEX_WORK)/'work/audio_libs'))
import numpy as np
from scipy.signal import fftconvolve
R=pathlib.Path.cwd();O=R/'results/expF/recovery';SR=8000
TARGET=pathlib.Path(os.environ.get('TARGET_AUDIO','data_external/audio_material.mp3'))
def dec(p):return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-map','0:a:0','-ac','1','-ar','8000','-f','f32le','-']),dtype='<f4').astype(float)
def scan(q,x):
 if len(q)>len(x):return {'ncc':None}
 q=q-q.mean();sq=np.sum(q*q)
 if sq<1e-10:return {'ncc':None}
 c=fftconvolve(x,q[::-1],mode='valid');s=np.r_[0.,np.cumsum(x)];ss=np.r_[0.,np.cumsum(x*x)];m=len(q);en=(ss[m:]-ss[:-m])-(s[m:]-s[:-m])**2/m;ok=en>m*1e-10;v=np.zeros(len(c));v[ok]=c[ok]/np.sqrt(sq*en[ok]);j=int(np.argmax(v));return {'ncc':float(v[j]),'offset_s':j/SR,'local_rms':float(np.sqrt(max(en[j],0)/m))}
t=dec(TARGET);rng=np.random.default_rng(427);q=t[:SR];noise=rng.normal(0,np.std(q),SR*4);positive=noise.copy();positive[SR:SR*2]=q*.7+rng.normal(0,np.std(q)*.1,SR)
controls={'positive_embedded_noise':scan(q,positive),'negative_noise':scan(q,noise),'self':scan(q,t),'target_sha256':hashlib.sha256(TARGET.read_bytes()).hexdigest()};(O/'controls.json').write_text(json.dumps(controls,indent=2));print('CONTROLS',controls,flush=True)
p=R/'experiments/E/raw/bili_BV1Gs4y1d7t6_360p.mp4';x=dec(p);rows=[]
for duration in [.5,1.,1.5,18.]:
 a=scan(t[:int(duration*SR)],x);a['query_seconds']=duration;rows.append(a)
for pos in [38.22,79.97]:
 seg=x[int((pos-.3)*SR):int((pos+1.8)*SR)];a=scan(q,seg);a.update(claimed_position=pos,absolute_offset_s=(a.get('offset_s') or 0)+pos-.3);rows.append(a)
(O/'conflict.json').write_text(json.dumps({'file':str(p.relative_to(R)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'duration':len(x)/SR,'results':rows},indent=2));print('CONFLICT',rows,flush=True)
inv=json.loads((O/'inventory.json').read_text());files=sorted(inv['pending_short_scan'],key=lambda f:('2022' not in f,'community' in f,f));out=O/'new_short_scan.jsonl';done=set()
if out.exists():
 for line in out.read_text().splitlines():
  try:done.add(json.loads(line)['file'])
  except:pass
with out.open('a') as w:
 for name in files:
  if name in done:continue
  try:
   p=R/name;x=dec(p);best={'ncc':-1};candidates=[]
   for st in [0,4,8,12]:
    base=t[st*SR:(st+1)*SR]
    for rate in [.98,1.,1.02]:
     qq=np.interp(np.arange(int(len(base)*rate))/rate,np.arange(len(base)),base);a=scan(qq,x);a.update(target_start_s=st,query_rate=rate)
     if a.get('ncc') is not None and a['ncc']>best['ncc']:best=a
   row={'file':name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'duration_s':len(x)/SR,**best}
  except Exception as e:row={'file':name,'error':str(e)}
  w.write(json.dumps(row)+'\n');w.flush();print('NEW',name,row.get('ncc'),row.get('offset_s'),flush=True)
