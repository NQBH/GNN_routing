"""Recompute results on archived numeric records. No calls to a trained model or solver."""
from collections import Counter, defaultdict
from csv import DictReader
from decimal import Decimal
from pathlib import Path
from statistics import mean
d=Path(__file__).resolve().parent
with (d/'dispatch_scores.csv').open() as f:rows=list(DictReader(f))
assert len(rows)==3000
by=defaultdict(dict)
for row in rows:
    g=by[row['track'],row['team']];i=(int(row['index']),row['instance'])
    assert i not in g
    g[i]=int(row['score_used'])
assert len(by)==30 and all(len(g)==100 for g in by.values())
def compare(track,a,b):
    x,y=by[track,a],by[track,b];assert x.keys()==y.keys()
    delta=[x[k]-y[k] for k in x]
    return [f"{Decimal(sum(delta))/len(x):.2f}",sum(v<0 for v in delta),delta.count(0),sum(v>0 for v in delta)]
for track,a,b,wanted in [
    ('static','OptiML','Kleopatra',['-11.94',46,16,38]),
    ('dynamic','OptiML','Kleopatra',['10438.53',8,0,92]),
    ('dynamic','Kleopatra','baseline_greedy',['-50893.41',100,0,0]),
    ('dynamic','baseline_dqn','baseline_greedy',['5.84',18,73,9])]:
    ans=compare(track,a,b);assert ans==wanted;print(track,a,b,*ans)
empty=[r for r in rows if 'empty' in r['verification'] and 'nonempty' not in r['verification']]
assert len(empty)==9 and all(r['team']=='dynamo' and r['track']=='dynamic' and int(r['score_used'])==10**9 for r in empty)
print('Dynamic dynamo empty records:',len(empty),'of 100.')
with (d/'pilot_costs.csv').open() as f:pilot=list(DictReader(f))
assert len(pilot)==6
for r in pilot: print('Development only',r['n'],r['budget_s'],int(r['distance_cost'])-int(r['neural_cost']))
