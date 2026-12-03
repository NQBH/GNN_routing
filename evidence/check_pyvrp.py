"""Independently recompute summaries from reported Table 3 rounded costs, not solver runs.

Source: Wouda, Lan & Kool (2024), PyVRP: A High-Performance VRP Solver Package,
INFORMS Journal on Computing, 36(4), Table 3, pp. 951–952, doi:10.1287/ijoc.2023.0055.
The CSV stores the instance name, BKS and three objective columns only.
"""
from csv import DictReader
from decimal import Decimal as D
from pathlib import Path

with Path(__file__).with_name("pyvrp_printed_rows.csv").open() as src:
    rows=list(DictReader(src))
assert len(rows)==len(set(r["instance"] for r in rows))==100
bks=[D(r["bks_2023_02_28"]) for r in rows]
assert min(bks)>0 and sum(bks)/len(rows)==D("63106.7")
for key, expected in [
    ("pyvrp_mean_distance", ("0.22","0.27")),
    ("hgs2012_mean_distance", ("0.21","0.28")),
    ("hgscvrp_mean_distance", ("0.11","0.16")),
]:
    c=[D(r[key]) for r in rows]
    per=100*sum((v-b)/b for v,b in zip(c,bks))/len(c)
    total=100*(sum(c)-sum(bks))/sum(bks)
    assert (f"{per:.2f}",f"{total:.2f}")==expected
    print(key, f"{per:.7f}%", f"{total:.7f}%")
