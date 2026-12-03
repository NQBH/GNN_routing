"""Exact, finite checks of support thresholds on undirected Hamiltonian tours.

Python standard library. No learned scores, stochastic sampling or optimizer.
Number the vertices 0,...,n-1. A tour includes its closing edge.
"""
from fractions import Fraction
from itertools import combinations, permutations
from collections import Counter


def edge(u, v):
    return (min(u, v), max(u, v))


def tours(n):
    """Every undirected Hamiltonian cycle exactly once; small n only."""
    assert 3 <= n <= 8
    for tail in permutations(range(1, n)):
        if tail[0] < tail[-1]:  # fix orientation as well as origin
            order = (0,) + tail
            yield frozenset(edge(order[i-1], order[i]) for i in range(n))


def marginals(cycles, edges):
    count = Counter(e for tour in cycles for e in tour)
    return {e: Fraction(count[e], len(cycles)) for e in edges}


def cut(n, a):
    return {e for e in combinations(range(n), 2) if (e[0] < a) != (e[1] < a)}


def connected(n, edges):
    reached = {0}
    while True:
        new = reached.union(*(set(e) for e in edges if reached.intersection(e)))
        if new == reached:
            return len(reached) == n
        reached = new


def main():
    # A single discarded edge gives equality in the union bound.
    cycles4=list(tours(4))
    through=next(t for t in cycles4 if (0,1) in t)
    avoids=next(t for t in cycles4 if (0,1) not in t)
    for r in [Fraction(i,8) for i in range(9)]:
        distribution=[(through,r),(avoids,1-r)]
        removed_mass=sum(w for t,w in distribution if (0,1) in t)
        survival=sum(w for t,w in distribution if (0,1) not in t)
        assert removed_mass==r and survival==1-r
    cases = 0
    for n in range(3, 9):
        cycles = list(tours(n))
        for a in range(1, n // 2 + 1):
            crossed = cut(n, a)
            selected = [t for t in cycles if len(t & crossed) == 2]
            p = marginals(selected, list(combinations(range(n), 2)))
            k = Fraction(2, a * (n-a))
            assert {p[e] for e in crossed} == {k}
            assert all(sum(p[e] for e in p if v in e) == 2 for v in range(n))
            assert connected(n,{e for e in p if p[e] >= Fraction(2, n*n//4)})
            assert not connected(n,{e for e in p if p[e] > k})
            cases += 1
            if n == 6 and a == 3:
                assert len(selected) == 18
                assert {p[e] for e in p if e not in crossed} == {Fraction(2,3)}
                keep = {e for e in p if p[e] >= Fraction(1,2)}
                assert len(keep) == 6 and not any(t <= keep for t in cycles)
                print("Six sites:",len(selected),"label tours; internal = 2/3, crossing = 2/9;",
                      "cycles retained at 1/2 = 0.")
    # On a balanced 4|4 cut, force the crossing edge (0,4) in the label tours.
    n = 8
    crossed = cut(n, 4)
    cycles = list(tours(n))
    labels = [t for t in cycles if (0,4) in t and len(t & crossed) == 2]
    assert len(labels) == 36
    p = marginals(labels, list(combinations(range(n),2)))
    keep = {e for e in p if p[e] >= Fraction(1,8)}
    assert (keep & crossed) == {(0,4)}
    assert {p[e] for e in p if e not in crossed} == {Fraction(1,3),Fraction(2,3)}
    assert sum(p[e] for e in p if e not in keep) == 1
    assert connected(n,keep) and not any(t <= keep for t in cycles)
    assert all(len(t-keep)==1 for t in labels)
    print("Eight sites:",len(labels),"label tours; at 1/8 the support is connected;",
          "one cut bridge, zero retained Hamiltonian cycles; discarded marginal mass = 1.")
    print(cases,"cut-size extremizers checked on K_3 through K_8.")


if __name__ == "__main__":
    main()
