import json, pathlib, statistics, sys
from collections import Counter
out=pathlib.Path('results/expG')
ref=json.loads((out/'structure_controls.json').read_text())
notes=json.loads((pathlib.Path(sys.argv[1])/'outputs/deep_audio/inferred_notes.json').read_text())
strong=[n for n in notes if n['amplitude']>=.35 and n['time']<16.2]
errors=[abs((n['time']-.08)-round((n['time']-.08)*4)/4) for n in strong]
bars=[{(t,p) for t,pitches in b for p in pitches} for b in ref['bars']]
pairs=[]
for i,j in [(0,1),(2,3),(4,5),(4,6),(5,7),(6,7)]:
    pairs.append(dict(bars=[i+1,j+1],exact=len(bars[i]&bars[j]),union=len(bars[i]|bars[j]),lowest=[min(p for _,p in bars[k]) for k in (i,j)]))
last=max(t for t,_ in ref['query'])
s={'events':len(strong),'grid_median_abs_error_ms':statistics.median(errors)*1000,'within_60ms':sum(x<=.06 for x in errors),'comparison':pairs,'last_group':next(s for t,s in ref['query'] if t==last),'last_grid':last}
(out/'structure_summary.json').write_text(json.dumps(s,indent=2))
print(s)
