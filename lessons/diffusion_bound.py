"""Finite rational checks of propagation under two aligned stochastic kernels."""
from fractions import Fraction as F
from itertools import product
def apply(P,x):
    return tuple(sum(v*w for v,w in zip(row,x,strict=True)) for row in P)
def gap(P,Q):
    return max(sum(abs(p-q) for p,q in zip(r,s,strict=True))/2 for r,s in zip(P,Q,strict=True))
def main():
    grid=[F(i,4) for i in range(5)]
    kernels=[((a,1-a),(b,1-b)) for a,b in product(grid,repeat=2)]
    signals=((F(0),F(1)),(F(3),F(3)),(F(7),F(-3)))
    n=0
    for P,Q in product(kernels,repeat=2):
        delta=gap(P,Q)
        for x in signals:
            u=v=x
            for k in range(1,6):
                u=apply(P,u);v=apply(Q,v)
                assert max(abs(a-b) for a,b in zip(u,v)) <= (max(x)-min(x))*(1-(1-delta)**k)
                n+=1
    P=((F(1),F(0)),(F(0),F(1)))
    for delta in grid+[F(1,10)]:
        Q=((1-delta,delta),(F(0),F(1)));x=(F(60),F(20));v=x
        for k in range(1,7):
            v=apply(Q,v)
            assert x[0]-v[0]==40*(1-(1-delta)**k)
            if k==3 and delta==F(1,10):
                print(f"Two sites, three steps: {v[0]} mph; difference {60-v[0]} mph.")
    print(f"{n} exact grid inequalities; 36 attained equality cases.")
if __name__=='__main__':main()
