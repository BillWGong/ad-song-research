import concurrent.futures as cf
import hashlib, json, os, pathlib, sys, tarfile, wave
import numpy as np

C=pathlib.Path(sys.argv[1]); R=pathlib.Path(sys.argv[2])
O=R/'results/expG'; sys.path.insert(0,str(C/'work/midi_libs'))
import mido

def grid(events, step, length, origin=0):
    a=np.zeros((length,128),np.float32)
    for t,p,w in events:
        i=round((t-origin)/step)
        if 0<=i<length:a[i,p]=max(a[i,p],w)
    return a

def chroma(a):
    return np.pad(a,((0,0),(0,4))).reshape(len(a),11,12).max(1)

def features(a):
    c=chroma(a)
    return batch_features(c[None])[0]

def batch_features(c):
    total=c.sum((1,2))
    parts=[np.abs(np.fft.rfft(c.sum(1),axis=1))[:,1:]/np.maximum(total[:,None],1e-6)]
    for d in (1,2,4):
        left,right=c[:,:-d],c[:,d:]
        cor=np.fft.irfft(np.sum(np.fft.rfft(left,axis=2)*np.fft.rfft(right,axis=2).conj(),axis=1),n=12,axis=1)
        parts.append(cor/np.maximum((left.sum((1,2))+right.sum((1,2)))[:,None]*.5,1e-6))
    return np.concatenate(parts,axis=1)

def refs():
    aa=[]
    for path,field,cut in [(C/'outputs/deep_audio/inferred_notes.json','amplitude',.24),
                           (R/'results/expB/independent_notes_nnls.json','onset_strength',.024),
                           (R/'results/expB/independent_notes_salience.json','z',3.5)]:
        e=[(n['time'],n['pitch'],min(1,n[field]/(2*cut))) for n in json.loads(path.read_text()) if n[field]>=cut and 33<=n['pitch']<=96]
        aa.append(grid(e,.25,64,.08))
    with wave.open(str(C/'work/adsong_stereo.wav')) as w:
        sr=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,w.getnchannels()).mean(1)
    n=8192; pitch=np.arange(36,89); bins=(440*2**((pitch-69)/12))*n/sr
    frames=[]
    for t in np.arange(.08,16.08,.25):
        weights=[]
        for offset in (0,.06,.12):
            start=round((t+offset)*sr)
            spec=np.abs(np.fft.rfft(np.pad(x[start:start+n],(0,max(0,n-len(x[start:start+n]))))*np.hanning(n)))
            f=np.interp(bins,np.arange(len(spec)),spec)
            floor=np.maximum(np.interp(bins*.97,np.arange(len(spec)),spec),np.interp(bins*1.03,np.arange(len(spec)),spec))
            weights.append(np.maximum(f-floor,0))
        v=np.max(weights,axis=0); v=np.sqrt(v/max(v.max(),1))
        a=np.zeros(128,np.float32); a[pitch]=np.where(v>.26,v,0); frames.append(a)
    return np.array([*aa,frames])

Q=refs()
F=np.array([features(q[j:j+32]) for q in Q for j in (0,16,32)])
def views(data):
    import io
    m=mido.MidiFile(file=io.BytesIO(data),clip=True)
    if m.ticks_per_beat<=0: return []
    by={}; merged=[]
    for i,tr in enumerate(m.tracks):
        t=0
        for msg in tr:
            t+=msg.time
            if msg.type=='note_on' and msg.velocity and msg.channel!=9:
                event=(t/m.ticks_per_beat,msg.note,1.)
                by.setdefault((i,msg.channel),[]).append(event);merged.append(event)
    return [('merged',merged),*((str(k),v) for k,v in by.items() if len(v)>=20)]

def coarse(data):
    rank=[]
    for name,e in views(data):
        if len(e)<20:continue
        last=max(t for t,_,_ in e)
        if last>4000:continue
        for step in (.25,.5,1.):
            a=grid(e,step,int(last/step)+2)
            c=chroma(a)
            starts=np.arange(0,len(a)-23,16)
            if not len(starts):continue
            windows=np.pad(c,((0,32),(0,0)))[starts[:,None]+np.arange(32)]
            distances=((batch_features(windows)[:,None,:]-F[None,:,:])**2).mean(2)
            for ref in range(4):
                block=distances[:,3*ref:3*ref+3]
                j,k=np.unravel_index(block.argmin(),block.shape)
                rank.append((float(block[j,k]),name,step,int(starts[j]),3*ref+int(k)))
    return [min((x for x in rank if x[4]//3==i),default=(999,'',0,0,0)) for i in range(4)]

def unit(job):
    name,data=job
    try:return (name,coarse(data),hashlib.sha256(data).hexdigest())
    except Exception as exc:return (name,None,str(exc))

def refine(e,step,start,q):
    best=(0,0,0,0)
    for scale in (.80,.90,1.,1.1,1.25):
        s=step*scale
        for delta in np.arange(-8,9,2):
            origin=(start+delta)*step
            a=grid(e,s,32,origin)
            ca, cq=chroma(a),chroma(q)
            rhythm=float(np.dot((a>0).any(1),(q>0).any(1).astype(float))/max(1,(q>0).any(1).sum()))
            for sh in range(-12,13):
                chrom=float(np.minimum(np.roll(ca,sh,axis=1),cq).sum()/max(1,np.maximum(np.roll(ca,sh,axis=1),cq).sum()))
                shifted=np.roll(a,sh,axis=1)
                exact=float(np.minimum(shifted,q).sum()/max(1,np.maximum(shifted,q).sum()))
                val=.48*chrom+.44*exact+.08*rhythm
                best=max(best,(val,origin,s,sh))
    return best

def run():
    # Independent MIDI fixture exercises the archive parser, transposition and phase.
    import io
    m=mido.MidiFile(ticks_per_beat=480); t=m.add_track(); last=0
    for i,row in enumerate(Q[0]):
        for p in np.flatnonzero(row):
            tick=i*240+1920
            t.append(mido.Message('note_on',note=int(p)+5,velocity=70,time=tick-last));last=tick
    b=io.BytesIO();m.save(file=b)
    hits=coarse(b.getvalue())
    q=Q[0][hits[0][4]%3*16:hits[0][4]%3*16+32]
    pos=refine(views(b.getvalue())[0][1],hits[0][2],hits[0][3],q)
    rng=np.random.default_rng(42)
    neg=refine(views(b.getvalue())[0][1],hits[0][2],hits[0][3],q[rng.permutation(32)])
    (O/'final_controls.json').write_text(json.dumps(dict(positive=pos,shuffled=neg,coarse=hits)))
    assert pos[0]>neg[0]+.15,(pos,neg)
    archive=C/'work/clean_midi.tar.gz'
    rows=[]
    with tarfile.open(archive,'r|gz') as tf, cf.ProcessPoolExecutor(6) as pool,(O/'final_coarse.jsonl').open('w',buffering=1) as out:
        chunk=[]
        for f in tf:
            if not f.isfile() or not f.name.lower().endswith(('.mid','.midi')):continue
            chunk.append((f.name,tf.extractfile(f).read()))
            if len(chunk)<64:continue
            for r in pool.map(unit,chunk,chunksize=4):rows.append(r);out.write(json.dumps(r)+'\n')
            chunk=[]
        for r in pool.map(unit,chunk,chunksize=4):rows.append(r);out.write(json.dumps(r)+'\n')
    selected={}
    for i in range(4):
        for name,hits,sha in sorted((r for r in rows if r[1]),key=lambda r:r[1][i][0])[:32]:
            selected.setdefault(name,[]).append((sha,hits[i]))
    with tarfile.open(archive,'r|gz') as tf,(O/'final_refined.jsonl').open('w',buffering=1) as out:
        for f in tf:
            if f.name not in selected:continue
            data=tf.extractfile(f).read(); vv=dict(views(data))
            for sha,(_,view,step,j,k) in selected[f.name]:
                if not step:continue
                q=Q[k//3][k%3*16:k%3*16+32]
                out.write(json.dumps(dict(name=f.name,sha256=sha,view=view,ref=k,match=refine(vv[view],step,j,q)))+'\n')
if __name__=='__main__':run()
