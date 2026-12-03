"""A learned one-layer message-passing filter on a constructed signal; Python 3 stdlib."""
from itertools import product, permutations
from math import isclose
from statistics import mean
import json
ROAD = (2, 0, 1)     # sender supplying the second input to each receiver
LOCAL = (0, 1, 2)
REVERSE = (1, 2, 0)
def forward(x, sender, weights):
    a,b=weights
    return [max(0.,a*xi+b*x[sender[i]]) for i,xi in enumerate(x)]
def target(x, law):
    # Supervisory signal is stipulated independently of the fit.
    if law=="spatial":
        return [max(0.,(x[i]+3*x[i-1])/4) for i in range(3)]
    return [max(0.,xi) for xi in x]
def train(sender,law,train_x,initial,epochs=900,step=.12):
    a,b=initial
    for _ in range(epochs):
        da=db=0.
        for x in train_x:
            for i,yi in enumerate(target(x,law)):
                left,right=x[i],x[sender[i]]
                v=a*left+b*right
                if v>0:
                    da+=2*(v-yi)*left
                    db+=2*(v-yi)*right
        a-=step*da/(3*len(train_x))
        b-=step*db/(3*len(train_x))
    return a,b
def evaluate(xs,sender,weights,law):
    return mean((o-t)**2 for x in xs for o,t in zip(forward(x,sender,weights),target(x,law)))
def main():
    train_x=list(product((-1,1),repeat=3))
    test_x=list(product((-2,-.5,.5,2),repeat=3))
    assert set(train_x).isdisjoint(test_x)
    out={}
    scores={}  # Check numerical claims before rounding for display.
    for start,initial in [('self_first',(.28,.11)),('sender_first',(.11,.28))]:
        out[start]={}
        for law in ('spatial','local'):
            out[start][law]={}
            for name,graph in [('road',ROAD),('self',LOCAL),('reverse',REVERSE)]:
                w=train(graph,law,train_x,initial)
                score=evaluate(test_x,graph,w,law)
                scores[start,law,name]=score
                out[start][law][name]=dict(weights=[round(v,8) for v in w],mse=round(score,8))
                for perm in permutations(range(3)):
                    for x in test_x:
                        xr=tuple(x[i] for i in perm)
                        gr=tuple(perm.index(graph[i]) for i in perm)
                        ref=forward(x,graph,w)
                        assert all(isclose(v,ref[i],abs_tol=1e-12) for i,v in zip(perm,forward(xr,gr,w)))
    # Representability checks independent of the optimizer, and test construction.
    assert evaluate(test_x,ROAD,(.25,.75),'spatial')==0
    assert evaluate(test_x,LOCAL,(1.,0.),'local')==0
    assert scores['self_first','spatial','road']>0
    assert scores['sender_first','spatial','road']<1e-12
    assert all(scores[k,'spatial','self']>.05 for k in out)
    assert all(scores[k,'local','self']<1e-12 for k in out)
    print(json.dumps(out,indent=2,sort_keys=True))
if __name__=='__main__':main()
