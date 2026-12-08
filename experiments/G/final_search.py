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
def vlq(data, i):
    v=0
    while True:
        b=data[i]; i+=1; v=(v<<7)|(b&127)
        if b<128:return v,i

def views(data):
    if data[:4]!=b'MThd':raise ValueError('SMF header')
    ppq=int.from_bytes(data[12:14],'big')
    if not 0<ppq<32768:return []
    i=8+int.from_bytes(data[4:8],'big')
    by={}; merged=[]
    while i+8<=len(data):
        size=int.from_bytes(data[i+4:i+8],'big')
        tr=data[i+8:i+8+size]; tag=data[i:i+4]; i+=8+size
        if tag!=b'MTrk':continue
        now=j=run=0; program=[0]*16
        while j<len(tr):
            delta,j=vlq(tr,j); now+=delta
            status=tr[j]
            if status>=128:j+=1
            else:status=run
            if status==255:
                j+=1; n,j=vlq(tr,j);j+=n;continue
            if status in (240,247):
                n,j=vlq(tr,j);j+=n;continue
            if not 128<=status<240:raise ValueError('MIDI status')
            run=status; kind=status>>4; ch=status&15; note=tr[j];j+=1
            if kind==12:program[ch]=note
            if kind not in (12,13):
                vel=tr[j];j+=1
                if kind==9 and vel and ch!=9:
                    e=(now/ppq,note,1.)
                    merged.append(e);by.setdefault((ch,program[ch]),[]).append(e)
    selected=sorted(((k,v) for k,v in by.items() if len(v)>=20),key=lambda kv:(kv[0][1]>7,-len(kv[1])))[:3]
    return [('merged',merged),*((str(k),v) for k,v in selected)]

def coarse(data):
    rank=[]
    for name,e in views(data):
        if len(e)<20:continue
        last=max(t for t,_,_ in e)
        if last>4000:continue
        for step in (.25,.5,1.):
            times,pitches,_=np.asarray(e).T
            c=np.zeros((int(last/step)+2,12),np.float32)
            c[np.rint(times/step).astype(int),pitches.astype(int)%12]=1
            starts=np.arange(0,len(c)-23,16)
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
            shifts=np.arange(-12,13)
            cshift=ca[:,(np.arange(12)[None,:]-shifts[:,None])%12].transpose(1,0,2)
            pshift=a[:,(np.arange(128)[None,:]-shifts[:,None])%128].transpose(1,0,2)
            chrom=np.minimum(cshift,cq).sum((1,2))/np.maximum(1,np.maximum(cshift,cq).sum((1,2)))
            exact=np.minimum(pshift,q).sum((1,2))/np.maximum(1,np.maximum(pshift,q).sum((1,2)))
            values=.48*chrom+.44*exact+.08*rhythm
            k=int(np.argmax(values))
            best=max(best,(float(values[k]),float(origin),s,int(shifts[k])))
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
    with tarfile.open(archive,'r|gz') as tf, cf.ProcessPoolExecutor(4) as pool,(O/'final_coarse_fast.jsonl').open('w',buffering=1) as out:
        chunk=[]
        for f in tf:
            if not f.isfile() or not f.name.lower().endswith(('.mid','.midi')):continue
            chunk.append((f.name,tf.extractfile(f).read()))
            if len(chunk)<64:continue
            for r in pool.map(unit,chunk,chunksize=4):rows.append(r);out.write(json.dumps(r)+'\n')
            chunk=[]
        for r in pool.map(unit,chunk,chunksize=4):rows.append(r);out.write(json.dumps(r)+'\n')
    rerank(rows, archive, "final_refined.jsonl")

def rerank(rows, archive, filename):
    selected={}
    for i in range(4):
        for name,hits,sha in sorted((r for r in rows if r[1] and r[1][i][2]),key=lambda r:r[1][i][0])[:32]:
            selected.setdefault(name,[]).append((sha,hits[i]))
    with tarfile.open(archive,'r|gz') as tf,(O/filename).open('w',buffering=1) as out:
        for f in tf:
            if f.name not in selected:continue
            data=tf.extractfile(f).read(); vv=dict(views(data))
            for sha,(_,view,step,j,k) in selected[f.name]:
                if not step:continue
                q=Q[k//3][k%3*16:k%3*16+32]
                out.write(json.dumps(dict(name=f.name,sha256=sha,view=view,ref=k,match=refine(vv[view],step,j,q)))+'\n')
if __name__=='__main__':
    if '--snapshot' in sys.argv:
        with (O/'final_coarse_fast.jsonl').open() as handle:
            rows=[json.loads(l) for l in handle if l.endswith('\n')]
        rerank(rows,C/'work/clean_midi.tar.gz','final_snapshot_refined.jsonl')
    else:
        run()

