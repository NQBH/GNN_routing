#!/usr/bin/env python3
"""Verify all teaching examples and published-table/archival arithmetic, offline."""
import argparse
import difflib
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

BASE = Path(__file__).resolve().parent
CHECKS = (
    ("lessons/graph_filter.py", "graph_filter.json"),
    ("lessons/decision_boundaries.py", "decision_boundaries.txt"),
    ("lessons/decision_example.py", "decision_examples.txt"),
    ("lessons/information_gain.py", "information_gain.txt"),
    ("lessons/diffusion_bound.py", "diffusion_bound.txt"),
    ("lessons/cut_marginals.py", "cut_marginals.txt"),
    ("lessons/margin_certificates.py", "margin_certificates.txt"),
    ("lessons/route_slack.py", "route_slack.txt"),
    ("code/test_lab.py", "routing_checks.txt"),
    ("evidence/recheck_panels.py", "panels.txt"),
    ("evidence/check_pyvrp.py", "pyvrp.txt"),
)


def portable_lines(name, value):
    lines = value.splitlines()
    if name == "routing_checks.txt":
        # The first two lines are host-specific compiler banners. Python's
        # version is similarly descriptive; keep every functional check.
        return [line for line in lines[2:] if not line.startswith("Python ")]
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capture", metavar="DIRECTORY", type=Path,
                        help="also retain this execution's actual stdout per program")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Run without -O: the individual exercises use assertions.")
    if sys.version_info < (3, 10):
        parser.error("Python 3.10 or newer is required.")
    if args.capture:
        args.capture = args.capture.resolve()
        if args.capture == BASE or BASE in args.capture.parents:
            parser.error("Capture outside the release tree; the reference must stay unchanged.")
        args.capture.mkdir(parents=True, exist_ok=True)
        if any((args.capture / name).exists() or (args.capture / name).is_symlink()
               for _, name in CHECKS):
            parser.error("Capture into a fresh directory; existing transcripts are not replaced.")
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUTF8": "1"}
    env.pop("PYTHONOPTIMIZE", None)
    implemented = {p.relative_to(BASE).as_posix() for p in (BASE / "lessons").glob("*.py")}
    listed = {p for p, _ in CHECKS if p.startswith("lessons/")}
    if implemented != listed:
        raise SystemExit(f"Unregistered or missing lessons: {sorted(implemented ^ listed)}")
    with TemporaryDirectory(prefix="transport-checks-") as work:
        for script, name in CHECKS:
            result = subprocess.run([sys.executable, str(BASE / script)],
                                    cwd=work, env=env, capture_output=True,
                                    text=True, encoding="utf-8")
            if args.capture:
                with (args.capture / name).open("x", encoding="utf-8") as output:
                    output.write(result.stdout)
            if result.returncode:
                sys.stderr.write(result.stdout + result.stderr)
                raise SystemExit(f"FAIL {script}: subprocess exit code {result.returncode}")
            reference = (BASE / "expected" / name).read_text(encoding="utf-8")
            expected = portable_lines(name, reference)
            obtained = portable_lines(name, result.stdout)
            if obtained != expected:
                diff = difflib.unified_diff(expected, obtained, fromfile=name,
                                            tofile=script, lineterm="")
                raise SystemExit("Transcript mismatch:\n" + "\n".join(diff))
            print(f"PASS  {script}", flush=True)
    print(f"Verified {len(CHECKS)} programs. Teaching and table checks only.")


if __name__ == "__main__":
    main()
