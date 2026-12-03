"""Exact checks for perturbation radii of finite route choices; Python standard library.

Costs and decisions are paired by a dot product. Admissible changes here are
axis-aligned boxes in a possibly strict coordinate subspace. The theorem in
the report also allows other norms/subspaces, not tested by this script.
"""
from fractions import Fraction as F
from itertools import product


def dot(a, b):
    assert len(a) == len(b)
    return sum((x*y for x, y in zip(a, b)), F(0))


def winners(g, routes):
    values = [dot(g, x) for x in routes]
    return {i for i, v in enumerate(values) if v == min(values)}


def certificate(g, routes, axes):
    chosen = winners(g, routes)
    if len(chosen) != 1:
        raise ValueError("certificate requires a unique nominal minimizer")
    i, = chosen
    quotients = []
    for k, x in enumerate(routes):
        if k != i:
            exposure = sum(abs(x[j] - routes[i][j]) for j in axes)
            if exposure:
                quotients.append((dot(g, x) - dot(g, routes[i])) / exposure)
    return i, min(quotients, default=None)  # None means infinite radius.


def box_outcomes(g, routes, axes, r):
    # Separate oracle: evaluate physical costs for every route at every corner.
    # No decision differences, dual norms or formula for the radius used here.
    result = []
    for sign_pattern in product((-1, 1), repeat=len(axes)):
        actual = list(g)
        for i, s in zip(axes, sign_pattern):
            actual[i] += r*s
        result.append(winners(actual, routes))
    return result


def crosscheck(g, routes, axes):
    i, r = certificate(g, routes, axes)
    if r is None:
        assert all(w == {i} for w in box_outcomes(g, routes, axes, F(1000000)))
        return None
    assert all(w == {i} for w in box_outcomes(g, routes, axes, F(99,100)*r))
    on_boundary = box_outcomes(g, routes, axes, r)
    assert all(i in w for w in on_boundary) and any(len(w) > 1 for w in on_boundary)
    assert any(i not in w for w in box_outcomes(g, routes, axes, F(101,100)*r))
    return r


def main():
    trunk_routes = [(1,1,0,0), (1,0,1,1)]
    g = (5,5,2,4)
    assert crosscheck(g, trunk_routes, range(4)) == F(1,3)
    assert crosscheck(g, trunk_routes, [0]) is None
    direct = [(1,0), (0,1)]
    assert crosscheck((10,11), direct, [0,1]) == F(1,2)
    assert crosscheck((10,11), direct[:1], [0,1]) is None
    print("Shared-trunk network: arc radius 1/3; shared-trunk-only radius infinite.")
    print("Independent whole-route prices: radius 1/2. Singleton: radius infinite.")

    # More than two routes: the least costly rival need not give the first tie.
    routes = [(1,0,0,0), (0,1,0,0), (0,0,2,2)]
    g2 = (10,11,3,3)
    assert crosscheck(g2, routes, range(4)) == F(2,5)
    print("Three actions: nominal gaps 1 and 2; first tie is against the gap-2 rival at 2/5.")

    # Strictly positive (not necessarily metric) costs; no inputs are field observations.
    actions = [(1,0,0), (0,2,0), (0,0,1), (0,1,1)]
    checked = 0
    for g3 in product(range(1,5), repeat=3):
        if len(winners(g3, actions)) != 1:
            continue
        for bits in product((0,1), repeat=3):
            axes = [j for j, allowed in enumerate(bits) if allowed]
            crosscheck(g3, actions, axes)
            checked += 1
    print(f"Exact box-corner comparisons passed on {checked} unique-center cost/subspace pairs.")

    # Two nominally tied itineraries: adversarial tie switching saturates the bound.
    g0 = (10,10)
    assert winners(g0, direct) == {0,1}
    actual = (11,9)
    assert winners(actual, direct) == {1}
    assert dot(actual, direct[0]) - dot(actual, direct[1]) == 2
    # If their cost difference is invisible to the admissible errors, ties cannot split.
    assert all(w == {0,1} for w in box_outcomes((2,2,10), [(1,0,1),(0,1,1)], [2], F(100)))
    print("Tied center: regret 2 for unit maximum-norm error, attaining the diameter bound.")


if __name__ == "__main__":
    main()
