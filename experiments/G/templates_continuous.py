import pathlib, re, json, sys, hashlib
base=pathlib.Path(sys.argv[1])
out=pathlib.Path('results/expG')
ref=json.loads((out/'structure_controls.json').read_text())
rows=[]
for f in sorted((base/'work/chordpulse_blocks').glob('*')):
    raw=f.read_bytes()
    if not raw.startswith(b'<ChordPulse Style File>'):continue
    text=raw.decode(errors='replace')
    steps=int(re.search(r'^stepsPerBar=(\d+)',text,re.M)[1])
    name=re.search(r'^name=(.*)',text,re.M)[1].strip()
    tracks=[]
    for n,track in enumerate(re.findall(r'<tracks>(.*?)</tracks>',text,re.S)):
        if not re.search(r'^type=3\s*$',track,re.M) or not re.search(r'^prog=0\s*$',track,re.M):continue
        for pattern in re.findall(r'<arp>(.*?)</arp>',track,re.S):
            events=[(int(p),float(t)) for p,t in re.findall(r'^(\d+);\d+;([\d.]+);[\d.]+\s*$',pattern,re.M)]
            length=re.search(r'^length=(\d+)',pattern,re.M)
            if not events or not length:continue
            length=int(length[1])
            if length<=0:continue
            hits=[]
            by_phase=[[] for _ in range(length)]
            for span in (0,2,4,6):
                q={t-span*8 for t,s in ref['query'] if span*8<=t<(span+2)*8 and max(s)>=59}
                best=0.
                for phase in range(length):
                    projected={(t-phase-span*steps)%length for _,t in events}
                    v={round((t+k*length)*8/steps) for t in projected for k in range(1+2*steps//length) if t+k*length<2*steps}
                    value=len(q&v)/max(1,len(q|v))
                    by_phase[phase].append(value)
                    best=max(best,value)
                hits.append(best)
            tracks.append(dict(track=n,length=length,rows=len(events),distinct_raw_pitches=len(set(p for p,_ in events)),timing_jaccard=hits,continuous_phase_best_min=max(map(min,by_phase))))
    rows.append(dict(file=f.name,name=name,sha256=hashlib.sha256(raw).hexdigest(),tracks=tracks))
(out/'template_screen_continuous.json').write_text(json.dumps(rows,indent=2))
print(len(rows),sum(len(x['tracks']) for x in rows))
print(next(x for x in rows if x['file']=='block_333.bin'))
