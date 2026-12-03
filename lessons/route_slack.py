"""Exact departure certificates for an ordered route; stdlib, no model or fleet data."""
from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from pathlib import Path


@dataclass(frozen=True)
class Stop:
    a: int
    b: int
    service: int


@dataclass(frozen=True)
class Certificate:
    latest: int
    latest_starts: tuple[int, ...]
    travel_and_service: int
    release_floor: int

    def earliest_return(self, departure):
        if not 0 <= departure <= self.latest:
            return None
        return max(departure + self.travel_and_service, self.release_floor)


def certificate(stops, arcs, depot_deadline):
    """Arcs contain all directed legs including the return; None means unavailable."""
    n = len(stops)
    assert n >= 1 and len(arcs) == n + 1
    if any(d is None for d in arcs):
        return None
    assert all(d >= 0 for d in arcs)
    assert all(0 <= q.a <= q.b and q.service >= 0 for q in stops)
    latest_starts = [0] * n
    downstream_latest = depot_deadline
    tail_duration = 0
    release_floor = 0
    for i in range(n - 1, -1, -1):
        stop = stops[i]
        service_and_arc = stop.service + arcs[i + 1]
        latest_starts[i] = min(stop.b, downstream_latest - service_and_arc)
        if latest_starts[i] < stop.a:
            return None
        downstream_latest = latest_starts[i]
        tail_duration += service_and_arc
        release_floor = max(release_floor, stop.a + tail_duration)
    latest_departure = latest_starts[0] - arcs[0]
    if latest_departure < 0:
        return None
    return Certificate(latest_departure, tuple(latest_starts),
                       arcs[0] + tail_duration, release_floor)


def replay(stops, arcs, depot_deadline, departure):
    """Independent forward event loop; does not call certificate or use its fields."""
    if departure < 0:
        return None
    now = departure
    for q, leg in zip(stops, arcs[:-1], strict=True):
        if leg is None:
            return None
        now = max(q.a, now + leg)
        if now > q.b:
            return None
        now += q.service
    if arcs[-1] is None or now + arcs[-1] > depot_deadline:
        return None
    return now + arcs[-1]


def from_wait_file():
    path = Path(__file__).resolve().parents[1] / "code" / "examples" / "wait.txt"
    it = iter(map(int, path.read_text().split()))
    n = next(it)
    stops = tuple(Stop(next(it), next(it), next(it)) for _ in range(n + 1))
    matrix = tuple(tuple(next(it) for _ in range(n + 1)) for _ in range(n + 1))
    assert next(it, None) is None and n == 2
    return stops, matrix


def main():
    nodes, matrix = from_wait_file()
    for order, expected in [((0, 1, 2, 0), (9, 13)), ((0, 2, 1, 0), (4, 12))]:
        stops = tuple(nodes[j] for j in order[1:-1])
        arcs = tuple(matrix[i][j] for i, j in zip(order, order[1:]))
        cert = certificate(stops, arcs, nodes[0].b)
        assert (cert.latest, cert.earliest_return(0)) == expected
        assert replay(stops, arcs, nodes[0].b, cert.latest) == cert.earliest_return(cert.latest)
        assert replay(stops, arcs, nodes[0].b, cert.latest + Fraction(1, 100)) is None
        # Each absent traversed leg, including the final one, invalidates only this order.
        for i in range(len(arcs)):
            missing = list(arcs)
            missing[i] = None
            assert certificate(stops, missing, nodes[0].b) is None
            assert replay(stops, missing, nodes[0].b, 0) is None
        print("order", order, "latest departure", cert.latest, "earliest return",
              cert.earliest_return(0), "latest service starts", cert.latest_starts)
    tested = feasible = queries = 0
    windows = tuple(Stop(a, a + width, s)
                    for a, width, s in product((0, 2), (0, 3), (0, 1)))
    for stops in product(windows, repeat=2):
        for arcs in product((0, 1, 2), repeat=3):
            for deadline in (0, 3, 6, 9):
                tested += 1
                cert = certificate(stops, arcs, deadline)
                feasible += cert is not None
                # Include every integer departure through the maximum possible deadline
                # and its successor, and confirm the earliest return, not just feasibility.
                for departure in range(11):
                    found = replay(stops, arcs, deadline, departure)
                    predicted = None if cert is None else cert.earliest_return(departure)
                    assert found == predicted, (stops, arcs, deadline, departure, cert, found)
                    queries += 1
    print(f"Verified {tested} two-stop specifications ({feasible} admit departure 0), "
          f"{queries} forward replays; constructed examples only.")


if __name__ == "__main__":
    main()
