"""Oracle and frozen-model risks on explicit constructed forecast laws; exact arithmetic."""
from collections import defaultdict
from fractions import Fraction as Q
from itertools import product


def table(east_swapped=False, cell_weights=(1, 1, 1, 1)):
    """Each atom: (cell number, speed, probability). Cells: E clear, E queued, W clear, W queued."""
    vals = [(58, 62), (38, 42), (38, 42), (34, 46)]
    if east_swapped:
        vals[0], vals[1] = vals[1], vals[0]
    total = sum(cell_weights)
    if len(cell_weights) != 4 or min(cell_weights) <= 0:
        raise ValueError("four strictly positive weights required")
    return [(j, y, Q(cell_weights[j], 2 * total))
            for j, pair in enumerate(vals) for y in pair]


def means(dist, part):
    weight, weighted_y = defaultdict(Q), defaultdict(Q)
    for cell, y, w in dist:
        k = part[cell]
        weight[k] += w
        weighted_y[k] += w * y
    return [weighted_y[k] / weight[k] for k in part]


def risk(dist, forecast):
    return sum((w * (y - forecast[cell])**2 for cell, y, w in dist), Q(0))


def partitions(n):
    """Enumerate restricted growth strings, one per partition of n labelled cells."""
    def extend(part):
        if len(part) == n:
            yield part
        else:
            for k in range(max(part) + 2):
                yield from extend(part + (k,))
    if n < 1:
        raise ValueError("at least one cell")
    return list(extend((0,)))


def finer(coarse, fine):
    return all(a == b or x != y for a, x in zip(coarse, fine)
               for b, y in zip(coarse, fine))


def below(dist, cell, threshold):
    total = sum(w for j, y, w in dist if j == cell)
    return sum(w for j, y, w in dist if j == cell and y < threshold) / total


def main():
    source, transfer = table(), table(east_swapped=True)
    parts = [(0, 0, 0, 0), (0, 0, 1, 1), (0, 1, 2, 3)]
    models = [means(source, part) for part in parts]
    mse = [risk(source, m) for m in models]
    assert mse == [87, 62, 12] and models[1] == [50, 50, 40, 40]
    print("source MSE, local / local+ID / local+ID+flag:", *mse)
    assert [below(source, cell, 35) for cell in (2, 3)] == [0, Q(1, 2)]
    print("west P(speed < 35), clear / queued:", below(source, 2, 35), below(source, 3, 35))
    # Alert incurs 1 for a false alarm, silence incurs 2 for a missed slowdown.
    west = [(j, y, 2*w) for j, y, w in source if j >= 2]
    def alert_risk(flags):
        return sum(w * (int(y >= 35) if flags[j] else 2*int(y < 35))
                   for j, y, w in west)
    policies = [({2: a, 3: b}, alert_risk({2: a, 3: b})) for a, b in product([0, 1], repeat=2)]
    naive = min(v for rule,v in policies if rule[2] == rule[3])
    informed = min(v for _,v in policies)
    assert (naive, informed) == (Q(1,2), Q(1,4))
    assert [rule for rule, v in policies if v == informed] == [{2:0,3:1}]
    print("west optimal alert costs, without / with flag:", naive, informed)
    # Extremal binary signal attains the uniform upper bound for targets in [20,60].
    extremal = [(0, 20, Q(1,2)), (1, 60, Q(1,2))]
    gain = risk(extremal, means(extremal, (0,0))) - risk(extremal, means(extremal, (0,1)))
    assert gain == Q((60-20)**2,4)
    print("sharp [20,60] binary-signal bound attained:", gain)
    frozen = [risk(transfer, m) for m in models]
    assert frozen == [87, 62, 212] and risk(transfer, means(transfer, parts[-1])) == 12
    print("transfer MSE, frozen local / ID / ID+flag:", *frozen, "; refitted oracle: 12")

    cases = partitions(4)
    assert len(cases) == len(set(cases)) == 15
    nested = [(a, b) for a, b in product(cases, repeat=2) if finer(a, b)]
    for dist in (source, table(cell_weights=(1, 2, 3, 4))):
        for coarse, fine in nested:
            f, g = means(dist, coarse), means(dist, fine)
            gain = sum(w * (f[k] - g[k])**2 for k, _, w in dist)
            assert risk(dist, f) - risk(dist, g) == gain
            assert (gain == 0) == (f == g)
    print("Exact identity and equality cases:", len(nested),
          "nested partition pairs on each of two finite laws")
    print("Constructed finite laws only; no data fit or traffic benchmark.")


if __name__ == "__main__":
    main()
