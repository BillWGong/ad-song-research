from final_search import *
import struct
source=O/'final_snapshot_refined.jsonl'
if (O/'final_refined.jsonl').exists(): source=O/'final_refined.jsonl'
rows=[json.loads(l) for l in source.read_text().splitlines()]
top={}
for k in range(4):
    for r in sorted((r for r in rows if r['ref']//3==k),key=lambda r:-r['match'][0])[:3]:
        top.setdefault(r['name'],[]).append(r)
dst=O/'review';dst.mkdir(exist_ok=True)
report=[]
with tarfile.open(C/'work/clean_midi.tar.gz','r|gz') as tf:
    for f in tf:
        if f.name not in top:continue
        raw=tf.extractfile(f).read()
        candidates=dict(views(raw))
        for r in top[f.name]:
            _,origin,step,shift=r['match']; k=r['ref']; q=Q[k//3]
            origin-=k%3*16*step
            a=np.roll(grid(candidates[r['view']],step,64,origin),shift,axis=1)
            pretty=[]
            for j in range(0,64,8):
                y=a[j:j+8]; z=q[j:j+8]
                common=np.minimum(y,z).sum()
                pretty.append([round(float(common/max(np.maximum(y,z).sum(),1)),3),int(((y>0)&(z>0)).sum())])
            stub=str(len(report)+1).zfill(2)
            m=mido.MidiFile(ticks_per_beat=480); tr=m.add_track()
            tr.append(mido.MetaMessage('set_tempo',tempo=500000))
            ev=[]
            for i,p in zip(*np.nonzero(a)):
                ev.extend([(int(i)*240,int(p),True),(int(i)*240+190,int(p),False)])
            last=0
            for tick,p,on in sorted(ev):
                tr.append(mido.Message('note_on' if on else 'note_off',note=p,velocity=74 if on else 0,time=tick-last))
                last=tick
            m.save(dst/(stub+'-aligned.mid'))
            (dst/(stub+'-source.mid')).write_bytes(raw)
            report.append(dict(r,clip=stub,bars=pretty))
(dst/'index.json').write_text(json.dumps(report,indent=2))
