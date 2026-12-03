"""Build from source and exercise exact search, certificates and negative cases."""
import itertools
import os
from pathlib import Path
import platform
from random import Random
import shlex
import sys
from subprocess import run
from tempfile import TemporaryDirectory
from reference import optimum, read_instance, read_mask, simulate

BASE = Path(__file__).resolve().parent
EX = BASE / "examples"


def go(cmd, data=None, expected_rc=0):
    p = run(cmd, input=data, capture_output=True, text=True, check=False, timeout=30)
    if p.returncode != expected_rc:
        raise AssertionError(f"{cmd}: expected {expected_rc}, got {p.returncode}: {p.stdout!r} {p.stderr!r}")
    return p.stdout.strip()


def main():
    with TemporaryDirectory(prefix="route-lab-") as scratch:
        scratch = Path(scratch)
        cpp, c = scratch / "earliest", scratch / "validate"
        for env, default, std, src, exe in [
            ("CXX", "g++", "c++26", "earliest.cpp", cpp), ("CC", "gcc", "c23", "validate.c", c)
        ]:
            compiler = shlex.split(os.environ.get(env, default))
            print(go([*compiler, "--version"]).splitlines()[0])
            go([*compiler, "-O2", f"-std={std}", "-Wall", "-Wextra", "-Werror", "-pedantic-errors",
                str(BASE / src), "-o", str(exe)])
        cxx = shlex.split(os.environ.get("CXX", "g++"))
        # Deliberately make 2^32 unrepresentable in the 32-bit DP mask type.
        bad = run([*cxx, "-std=c++26", "-pedantic-errors", "-fsyntax-only",
                   "-I", str(BASE), "-x", "c++", "-"],
                  input='#include "subset_layout.hpp"\nstatic_assert(sizeof(routing::SubsetLayout<32>) > 0);\n',
                  text=True, capture_output=True, timeout=30)
        assert bad.returncode != 0 and "subset count is not representable in the mask type" in bad.stderr
        print("C++26 computed diagnostic rejected a 32-bit shift count")
        print("C++26 / C23; strict ISO dialects, -pedantic-errors; no fallback")
        print("Python", platform.python_version())
        def check(instance_path, mask_path=None):
            I = read_instance(instance_path)
            mask = read_mask(mask_path, len(I.windows))
            args = [str(instance_path)] + ([str(mask_path)] if mask_path else [])
            s = go([cpp, *args])
            answer = optimum(I, mask)
            if answer is None:
                assert s == "NO_TOUR" and go([c, *args], s, 3) == "NO_WITNESS"
                return s, None
            tag, amount, *nodes = s.split()
            route = tuple(map(int, nodes))
            assert tag == "ROUTE" and int(amount) == answer[0]
            replay = simulate(I, route, mask)
            assert replay is not None and replay[2] and replay[0] == answer[0]
            physical = go([c, *args], s)
            assert physical == f"VALID return={answer[0]} travel={replay[1]} support=yes"
            return s, physical

        for fname, support, gold in [
            ("trap.txt", None, ("ROUTE 8 0 1 2 0","VALID return=8 travel=8 support=yes")),
            ("wait.txt", None, ("ROUTE 12 0 2 1 0","VALID return=12 travel=7 support=yes")),
            ("wait.txt", "no_2_to_1.mask", ("ROUTE 13 0 1 2 0","VALID return=13 travel=3 support=yes")),
            ("wait.txt", "no_return_arcs.mask", ("NO_TOUR",None)),
            ("deadline.txt", None, ("NO_TOUR",None))
        ]:
            out = check(EX/fname, EX/support if support else None)
            assert out == gold
            print(fname, support or "all physical arcs", ":", *[x for x in out if x is not None])

        # Six admissible off-diagonal directions for n=2: exhaustive graph restriction.
        mf = scratch / "candidate.mask"
        arcs = list(itertools.permutations(range(3), 2))
        for bits in range(64):
            mp = [[0]*3 for _ in range(3)]
            for k,(u,v) in enumerate(arcs):
                mp[u][v] = (bits>>k)&1
            mf.write_text("\n".join(" ".join(map(str,row)) for row in mp))
            check(EX/"wait.txt",mf)
        print("64 directed support masks checked against the permutation oracle")

        # Additional static checks for mixed windows, zero/absent/asymmetric arcs, service and ties.
        rng = Random(714)
        ip = scratch / "instance.txt"
        for n in range(1,7):
            for variant in range(3):
                m = n+1
                windows = [(0, 100 if variant < 2 else 14, 0)]
                for _ in range(n):
                    l = 0 if variant == 0 else rng.randrange(8)
                    windows.append((l, 100 if variant == 0 else l+rng.randrange(2,18), rng.randrange(3)))
                matrix = [[0 if i==j else rng.randrange(-1 if variant else 0,10) for j in range(m)] for i in range(m)]
                ip.write_text(str(n)+"\n"+"\n".join(" ".join(map(str,row)) for row in [*windows,*matrix])+"\n")
                check(ip)
        print("18 deterministic small instances checked against the permutation oracle (seed 714)")

        wait,trap,tight = (EX/x for x in ("wait.txt","trap.txt","deadline.txt"))
        for args, receipt, rc, status in [
            ([wait], "", 3, "NO_RETURN"),
            ([wait], "NO_TOUR", 3, "NO_WITNESS"),  # deliberately unsupported negative claim
            ([wait], "ROUTE 12 0 1 1 0", 1, "INVALID visits"),
            ([wait], "ROUTE 12 1 2 1 0", 1, "INVALID depot_endpoints"),
            ([trap], "ROUTE 8 0 2 1 0", 1, "INVALID service_start_window"),
            ([tight], "ROUTE 12 0 2 1 0", 1, "INVALID return_deadline"),
            ([wait], "ROUTE 7 0 2 1 0", 1, "INVALID stated_return"),
            ([wait], "ROUTE 12 0 2 1", 1, "INVALID format"),
            ([wait], "ROUTE 12 0 2 1 0 9", 1, "INVALID format"),
            ([wait,EX/"no_return_arcs.mask"], "ROUTE 12 0 2 1 0", 0, "VALID return=12 travel=7 support=no"),
        ]:
            assert go([c,*args], receipt, rc) == status
        # Only the last arc of this one-customer tour is physically impossible.
        ip.write_text("1\n0 10 0\n0 5 0\n0 2\n-1 0\n")
        assert check(ip) == ("NO_TOUR",None)
        assert go([c,ip],"ROUTE 4 0 1 0",1) == "INVALID physical_arc"
        print("11 independent validator controls passed, including a blocked closing arc")
        # These are syntax and boundary controls, not "no route" claims.
        # Exercise shared n<=8 input grammar without sharing any parsing code.
        one = b"1 0 0 0 0 0 0 0 0 0 0"
        mask1 = scratch / "one.mask"
        def reject(path, mask=None):
            args = [str(path)] + ([str(mask)] if mask is not None else [])
            go([cpp, *args], expected_rc=2)
            go([c, *args], expected_rc=2)
            go([sys.executable, str(BASE/"reference.py"), *args], expected_rc=2)
        for bad_data in (
            b"", b"+1"+one[1:], b"0_1"+one[1:], "１".encode()+one[1:],
            b"0"*12+one, b"1\x00"+one[1:], one+b" junk",
            one.replace(b" ", b"\xc2\xa0", 1),
        ):
            ip.write_bytes(bad_data)
            reject(ip)
        ip.write_bytes(one)
        mask1.write_bytes(b"1 1 1 +1")
        reject(ip, mask1)
        mask1.write_bytes(b"1 1 1")
        reject(ip, mask1)
        # Twelve digits, minus zero and ordinary ASCII whitespace are valid.
        ip.write_bytes(b"000000000001\t0\r0\v-0\f0 0 0 0 0 0 0")
        assert check(ip) == ("ROUTE 0 0 1 0","VALID return=0 travel=0 support=yes")
        assert go([c,ip], "ROUTE 0 0 1 0\x00", 1) == "INVALID format"
        print("10 invalid instance/support files rejected by all three readers;"
              " valid numeric boundary and malformed receipt distinguished")
        # Boundary DP witness: only one possible cycle, with a required highest customer bit.
        n = 16
        lines = [str(n), *["0 17 0"]*(n+1)]
        lines += [" ".join(str(0 if i==j else 1 if j==(i+1)%(n+1) else -1)
                           for j in range(n+1)) for i in range(n+1)]
        ip.write_text("\n".join(lines)+"\n")
        witness = "ROUTE 17 0 " + " ".join(map(str,range(1,n+1))) + " 0"
        assert go([cpp,ip]) == witness
        assert go([c,ip],witness) == "VALID return=17 travel=17 support=yes"
        ip.write_text("17\n")
        go([cpp,ip],expected_rc=2)
        go([c,ip],expected_rc=2)
        print("16-customer maximum: unique 17-arc cycle certified; 17 customers rejected")
        print("PASS: teaching checks only; no learned model, fleet dataset or runtime benchmark.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run Python without -O: the teaching harness uses assertions.")
    main()
