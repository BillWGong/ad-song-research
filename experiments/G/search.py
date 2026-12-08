"""Local multi-register interval and rhythm search, with synthetic controls."""
import collections, hashlib, json, pathlib, random, tarfile, sys
C=pathlib.Path(sys.argv[1])
O=pathlib.Path('results/expG')
# Adapted from the previous SMF parser to retain simultaneous pitches.
def vlq(b,o):
 v=0
 for _ in range(4):
  c=b[o];o+=1;v=(v<<7)|(c&127)
  if c<128:return v,o
 raise ValueError('VLQ')
def parse(b):
 if b[:4]!=b'MThd':raise ValueError('not SMF')
 n=int.from_bytes(b[10:12],'big');o=8+int.from_bytes(b[4:8],'big');tracks=[];merged={};texts=[]
 for _ in range(n):
  if b[o:o+4]!=b'MTrk':raise ValueError('track')
  size=int.from_bytes(b[o+4:o+8],'big');tr=b[o+8:o+8+size];o+=size+8;k=0;tick=0;run=None;events={}
  while k<len(tr):
   d,k=vlq(tr,k);tick+=d;s=tr[k]
   if s>=128:k+=1
   else:
    if run is None:raise ValueError('running')
    s=run
   if s==255:
    typ=tr[k];k+=1;l,k=vlq(tr,k)
    if typ in (1,2,3) and len(texts)<10:texts.append(tr[k:k+l].decode('latin1',errors='replace'))
    k+=l;continue
   if s in (240,247):l,k=vlq(tr,k);k+=l;continue
   run=s;kind=s&240;ch=s&15;d1=tr[k];k+=1
   if kind not in (192,208):d2=tr[k];k+=1
   else:d2=0
   if kind==144 and d2>0 and ch!=9:
    events.setdefault(tick,set()).add(d1);merged.setdefault(tick,set()).add(d1)
  if events:tracks.append([(t,events[t]) for t in sorted(events)])
 tracks.append([(t,merged[t]) for t in sorted(merged)])
 return tracks,texts
def load_notes(path,field,threshold):
    groups=collections.defaultdict(set)
    for n in json.loads(path.read_text()):
        if n[field]>=threshold and n['time']<16.2 and 36<=n['pitch']<=88:
            groups[round((n['time']-.08)*4)].add(n['pitch'])
    return sorted(groups.items())
q=load_notes(C/'outputs/deep_audio/inferred_notes.json','amplitude',.35)
other=load_notes(pathlib.Path('results/expB/independent_notes_nnls.json'),'onset_strength',.025)
def grams(events):
    for i,(t,p) in enumerate(events):
        for j in range(i+1,min(i+3,len(events))):
            u,r=events[j]
            for k in range(j+1,min(j+3,len(events))):
                v,s=events[k]
                if u<=t or v<=u:continue
                a,b,c=min(p),min(r),min(s)
                yield (b-a,c-a,max(p)-a,max(r)-b,max(s)-c), (u-t)/(v-t),i,k
def index(events):
    d=collections.defaultdict(list)
    for key,ratio,i,k in grams(events):d[key].append((ratio,i,k))
    return d
indexes=[index(q),index(other)]
lookup={key:tuple((n,idx[key]) for n,idx in enumerate(indexes) if key in idx) for key in indexes[0].keys()|indexes[1].keys()}
def score(tracks):
    best=[0,0]
    for tr in tracks:
        hits=[set(),set()]
        for key,ratio,_,_ in grams(tr):
            for n,records in lookup.get(key,()):
                for ref,i,k in records:
                    if abs(ref-ratio)<=.13:hits[n].add((i,k,key))
        for n in range(2):best[n]=max(best[n],len(hits[n]))
    return best
rng=random.Random(427)
transformed=[(round(t*19.5)+500,{p+5 for p in s}) for t,s in q]
damaged=[(t,{min(s),max(s)} if i%3==0 else s) for i,(t,s) in enumerate(transformed) if i%7!=0]
negative=[]
for _ in range(100):
    chords=[s for _,s in q];rng.shuffle(chords)
    negative.append(score([[(t,s) for (t,_),s in zip(q,chords)]]))
common=[(i*2,{r,r+7,r+12,r+16+(r!=38)}) for i,r in enumerate([38]*8+[43]*8+[36]*16)]
structure=[]
for i in range(8):
    window=[(t-i*8,sorted(s)) for t,s in q if i*8<=t<(i+1)*8]
    structure.append(window)
(O/'structure_controls_v2.json').write_text(json.dumps(dict(query=[(t,sorted(s)) for t,s in q],independent=[(t,sorted(s)) for t,s in other],bars=structure,self=score([q]),independent_self=score([other]),embedded_transposed_scaled=score([[(-50,{80}),*transformed,(5000,{71})]]),damaged=score([damaged]),shuffled=negative,common_chords=score([common])),indent=2))
with tarfile.open(C/'work/clean_midi.tar.gz','r|gz') as corpus,(O/'lakh_v2.jsonl').open('w') as out:
    for member in corpus:
        if not member.isfile() or not member.name.lower().endswith(('.mid','.midi')):continue
        row={'name':member.name}
        try:
            if member.size>2000000:raise ValueError('size limit')
            data=corpus.extractfile(member).read()
            tracks,metadata=parse(data)
            row.update(scores=score(tracks),sha256=hashlib.sha256(data).hexdigest(),metadata=metadata[:2])
        except (ValueError,IndexError) as error:row['error']=str(error)
        out.write(json.dumps(row)+'\n')
