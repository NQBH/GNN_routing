"""Exact, small witnesses for the decision and feasibility qualifications.

All probabilities and risks below are stipulated constructions. A finite
calculation can demonstrate a counterexample, not establish general priority.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, permutations, product


def randomized_decisions():
    # Same conditional law on two prefixes with the same residual problem.
    # A joint law of independent fair draws vs one with shared randomness.
    choices = ("B", "C")
    independent = list(product(choices, repeat=2))
    matched = list(zip(choices, choices))
    inverted = list(zip(choices, reversed(choices)))
    for pairs in (independent, matched, inverted):
        assert Counter(a for a, b in pairs) == Counter(b for a, b in pairs)
    def discordance(pairs):
        return F(sum(a != b for a, b in pairs), len(pairs))
    assert discordance(independent) == F(1, 2) and discordance(matched) == 0
    assert discordance(inverted) == 1
    print("Identical fair action laws: mismatch 1/2 for independent bits; for a shared bit, 0 with identical mappings and 1 with reversed mappings.")


def edge_losses():
    # Exact derivative of the expected weighted negative log likelihood at u.
    def derivative(p, u, w1, w0):
        return -w1*p/u + w0*(1-p)/(1-u)
    p, w1, w0 = F(1,3), 3, 2
    ustar = w1*p/(w1*p+w0*(1-p))
    assert ustar == F(3,7)
    for k in range(1, 21):
        u = F(k, 21)
        v = derivative(p, u, w1, w0)
        assert ((v>0)-(v<0)) == ((u>ustar)-(u<ustar))
        assert derivative(F(0),u,w1,w0) > 0 and derivative(F(1),u,w1,w0) < 0
    # For p=0 improve every u by u/2; p=1 by (1+u)/2.
    # -log is strictly decreasing and tends to 0 as its argument tends to 1.
    for u in [F(k,21) for k in range(1,21)]:
        assert 0 < u/2 < u < (1+u)/2 < 1
    print("Weighted edge loss: interior optimum 3/7; at deterministic labels the open domain has only an infimum.")


def optimum_mass():
    # Five-site metric: every undirected edge costs 2 except (0,1), cost 1.
    # Thus an optimal cycle is one containing (0,1). Drop edge (2,3).
    edge = lambda a,b: (min(a,b), max(a,b))
    def cycle(order):
        return frozenset(edge(order[i-1], order[i]) for i in range(len(order)))
    tours = [cycle((0,)+tail) for tail in permutations(range(1,5)) if tail[0]<tail[-1]]
    def cost(tour):
        return sum(1 if e==(0,1) else 2 for e in tour)
    best = min(map(cost,tours))
    assert len(set(tours))==12 and best==9
    killed = (2,3)
    def representative(opt, lost):
        return next(t for t in tours if (cost(t)==best)==opt and (killed in t)==lost)
    lost_best, kept_best, kept_other = (representative(True,True),
                                        representative(True,False),
                                        representative(False,False))
    def summarize(masses):
        law = list(zip((lost_best,kept_best,kept_other), masses, strict=True))
        q = sum(w for t,w in law if cost(t)==best)
        edges = set(combinations(range(5),2))
        marginals = {e:sum(w for t,w in law if e in t) for e in edges}
        r = sum(marginals[e] for e in {killed})
        joint = sum(w for t,w in law if killed not in t and cost(t)==best)
        return q,r,joint
    assert summarize((F(1,4),F(1,2),F(1,4))) == (F(3,4),F(1,4),F(1,2))
    assert summarize((F(3,4),F(0),F(1,4))) == (F(3,4),F(3,4),F(0))
    print("Five-site law: q=3/4, discarded mass r=1/4, optimal-and-retained mass 1/2 = q-r.")
    # A zero-probability optimal cycle can still exist physically; the strict
    # certificate concerns probability under the specified law.
    print("At q=r=3/4 the optimal-and-retained mass under another law is 0.")


def moments():
    # Discrete *independent* analogue of the Pareto example. For k>=0, let
    # X=2**k with probability 3/4**(k+1). Geometric summation gives total
    # mass 1 and mean 3/2, but each term in E[X²] is 3/4. For every finite a,
    # (X-a)² >= X²/4 when X>=2|a|, so no constant has finite square risk.
    # The assertions verify the finite partial-sum formulas, not a numeric infinity.
    n=16
    law=[(2**k,F(3,4**(k+1))) for k in range(n)]
    assert sum(w for x,w in law)==1-F(1,4)**n
    assert sum(x*w for x,w in law)==F(3,2)*(1-F(1,2)**n)
    assert {x*x*w for x,w in law}=={F(3,4)}
    assert F(1) < F(5,4) < F(3,2)  # wrong finite price < competitor < true mean
    print("Geometric-tail example: first moment 3/2; each second-moment term is 3/4 (divergent sum).")


def joint_wait():
    # Two stops with windows [0,1], departing at 0, no travel/service, depot
    # deadline 1. Holds are incremental waits before service, not absolute shifts.
    def return_or_none(holds):
        clock=0
        for h in holds:
            clock+=h
            if clock>1: return None
        return clock
    got = [return_or_none(pair) for pair in [(0,0),(1,0),(0,1),(1,1)]]
    assert got == [0,1,1,None]
    print("Two unit holds: feasible separately at either stop, infeasible when both are inserted.")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Run without -O: assertions cross-check the examples.")
    randomized_decisions()
    edge_losses()
    optimum_mass()
    moments()
    joint_wait()
