"""Compare explicit historical MMA piano trigger grids. Rskip can only remove triggers."""
import hashlib
import json
from final_search import C,O,Q
import numpy as np

bars=[set(np.flatnonzero(Q[0][j:j+8,59:].any(1))) for j in range(0,64,8)]
# MMA counts beats from 1. C1 is beat one. Push0 defaults to 2/3.
# 3+81 means the first indicated swing subdivision after beat 3.
templates={
    'MellowJazz Chord-Piano': [[1,4+2/3]],
    'Swing1 inherited Chord': [[1,3+2/3],[1]],
}
path=C/'work/mma_g/styles'
out={}
for name,seq in templates.items():
    filename='mellowjazz.mma' if name.startswith('Mellow') else 'swing.mma'
    patterns=[{round((t-1)*2) for t in p} for p in seq]
    scores=[]
    for phase in range(8*len(patterns)):
        cells={(i*8+j+phase)%(8*len(patterns)) for i,p in enumerate(patterns) for j in p}
        hits=[]
        for i,b in enumerate(bars):
            p={j for j in range(8) if (i*8+j)%(8*len(patterns)) in cells}
            hits.append(len(b&p)/max(len(b|p),1))
        scores.append((sum(hits)/8,phase,hits))
    out[name]=dict(source='https://github.com/infojunkie/mma/blob/v16.06/lib/stdlib/'+filename,
                   sha256=hashlib.sha256((path/filename).read_bytes()).hexdigest(),
                   piano_cells=[sorted(p) for p in patterns],best_mean=max(scores),target_cells=[sorted(map(int,b)) for b in bars])
(O/'mma_v16_timing.json').write_text(json.dumps(out,indent=2))
