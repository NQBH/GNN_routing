"""Enumerate permutations for small teaching instances; no third-party packages."""
from dataclasses import dataclass
from itertools import permutations
from pathlib import Path
from typing import Optional
import sys
import re


@dataclass(frozen=True)
class Instance:
    windows: tuple[tuple[int, int, int], ...]
    durations: tuple[tuple[int, ...], ...]


def integers(path: Path) -> list[int]:
    """The wire format is ASCII; a minus counts towards the 12-byte limit."""
    tokens = path.read_bytes().split()  # ASCII whitespace only
    for token in tokens:
        if len(token) > 12 or not re.fullmatch(rb"-?[0-9]+", token):
            raise ValueError("expected an ASCII decimal integer of at most 12 bytes")
    return list(map(int, tokens))


def read_instance(path: Path) -> Instance:
    values = integers(path)
    if not values:
        raise ValueError("empty instance")
    n = values[0]
    m = n + 1
    if not 1 <= n <= 8 or len(values) != 1 + 3 * m + m * m:
        raise ValueError("the Python oracle takes 1..8 customers and a complete record")
    v = values[1:]
    w = tuple(tuple(v[i:i + 3]) for i in range(0, 3 * m, 3))
    v = v[3 * m:]
    d = tuple(tuple(v[i:i + m]) for i in range(0, m * m, m))
    if not all(0 <= a <= b <= 1_000_000 and 0 <= s <= 1_000_000 for a, b, s in w):
        raise ValueError("invalid window/service")
    if w[0][0] != 0 or w[0][2] != 0 or any(d[i][i] != 0 for i in range(m)):
        raise ValueError("depot or diagonal")
    if not all(-1 <= k <= 1_000_000 for row in d for k in row):
        raise ValueError("invalid duration")
    return Instance(w, d)


def read_mask(path: Optional[Path], m: int):
    if path is None:
        return ((1,) * m,) * m
    v = integers(path)
    if len(v) != m * m or set(v) - {0, 1}:
        raise ValueError("invalid mask")
    return tuple(tuple(v[k:k + m]) for k in range(0, m * m, m))


def simulate(I: Instance, route, mask):
    """Earliest legal timing of this physical visit sequence; no DP."""
    n = len(I.windows) - 1
    if len(route) != n + 2 or route[0] != 0 or route[-1] != 0:
        return None
    visited = [False] * (n + 1)
    for node in route[1:-1]:
        if not 1 <= node <= n or visited[node]:
            return None
        visited[node] = True
    travel = clock = 0
    candidate_ok = True
    for i, j in zip(route, route[1:]):
        duration = I.durations[i][j]
        if duration == -1:
            return None
        a, b, service = I.windows[j]
        travel += duration
        clock = max(clock + duration, a)
        if clock > b:
            return None
        clock += service
        candidate_ok &= bool(mask[i][j])
    return clock, travel, candidate_ok


def optimum(I: Instance, mask):
    best = None
    for p in permutations(range(1, len(I.windows))):
        route = (0, *p, 0)
        result = simulate(I, route, mask)
        if result is not None and result[2]:
            candidate = (result[0], route)
            if best is None or candidate < best:
                best = candidate  # lexicographic tie only for this oracle
    return best


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        print("usage: python3 reference.py INSTANCE [SUPPORT]", file=sys.stderr)
        raise SystemExit(2)
    try:
        instance = read_instance(Path(sys.argv[1]))
        support = read_mask(Path(sys.argv[2]) if len(sys.argv) == 3 else None,
                            len(instance.windows))
        best = optimum(instance, support)
    except (ValueError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
    if best is None:
        print("NO_TOUR")
    else:
        cost, route = best
        print("ROUTE", cost, *route)
