# Graph learning for logistics and transportation — corrected mathematical edition

Read **UMT_Transport_Corrected.pdf** for the scientific report. **UMT_Transport_Corrected.tex** is its editable, self-contained source. The examples and reconstruction scripts below require no network connection, traffic dataset, trained weights, GPU or third-party Python packages.

## Reproduce the examples and tables

Use Python 3.10 or newer on a Unix-like host and compilers that implement the specific C++26 and C23 features in the native route lab. Tested: Python 3.12.14, G++/GCC 14.2.0, libstdc++ release 14, Linux x86-64. The native build uses strict modes `-std=c++26` and `-std=c23`, both with `-pedantic-errors`; no older-dialect fallback is provided. Set `CXX` and `CC` to select alternate compilers. Do not use Python's `-O` option.

From the unpacked directory, run:

```sh
python3 check_examples.py
```

It also works from another working directory if called by its full path. The runner executes each program in a temporary working directory, builds native executables there, and compares their results with the transcripts in **expected/**. Compiler banners and the Python version are retained in the routing transcript but ignored for the cross-host comparison. To save fresh raw outputs to a separate directory, run `python3 check_examples.py --capture ../my-results`. Use a fresh capture directory outside the release tree; the runner will not overwrite earlier transcripts. Each component can instead be run directly, e.g. `python3 lessons/diffusion_bound.py`.

| Program | What it checks |
| --- | --- |
| `lessons/graph_filter.py` | Twelve fits of a two-coefficient ReLU filter across constructed signal laws, graph choices and initializations; joint relabeling and disjoint teaching inputs. |
| `lessons/decision_boundaries.py` | Fair-action sampling, the open log-loss domain, optimal-tour survival mass, failure of square integrability and individually feasible but incompatible waits. |
| `lessons/decision_example.py` | An explicit reversal between forecast error and decision loss, and a four-context example with rational costs. |
| `lessons/information_gain.py` | Conditional means, squared-risk reduction, alert costs, equality cases and a constructed reversal under transfer. |
| `lessons/diffusion_bound.py` | Exact finite stochastic-kernel inequalities and a pair of kernels attaining the multi-step bound. |
| `lessons/cut_marginals.py` | Cut marginals and thresholded tour supports, including a connected support that still admits no Hamiltonian tour. |
| `lessons/margin_certificates.py` | Perturbation radii, shared arcs, tie boundaries and regret in finite route-choice examples. |
| `lessons/route_slack.py` | Earliest return and latest feasible departure on fixed routes, compared against independent forward replay. |
| `code/test_lab.py` | A C++26 subset solver, an independent C23 physical route checker and a Python permutation oracle; malformed and absent certificates, hard masks and representational boundaries. |
| `evidence/recheck_panels.py` | Paired differences, ties and counts on archived dispatch scores; six descriptive development rows. |
| `evidence/check_pyvrp.py` | Two inequivalent percentage-gap aggregations from published, rounded costs and positive dated best-known references. |

The exact route lab minimizes return time for **one trip with mandatory service**. Candidate support restricts every move, including the drive back to the depot; the validator reports physical validity and support membership separately. Support masks and time windows can rule out every route. The subset solver accepts at most 16 customers and the exhaustive oracle at most 8. See **code/README.md** for specifications and negative cases. The graph and routing exercises are constructed examples. They demonstrate mechanisms and check arithmetic; they do not estimate a model's performance in a city or fleet.

## Data and evidence

- **evidence/dispatch_scores.csv** is the six-column numeric extract of all 3,000 entries from archived replay file `contest/replayed_cases.csv` (source CSV SHA-256 `f9cd05d6ac6f8c6766eadbc34c8b75c55db498d2026a11cf1f2f17191c622449`). Primary sources: W. Kool et al., PMLR vol. 220, pp. 35–49 (2023); organizers’ [pinned release](https://github.com/ortec/euro-neurips-vrp-2022-quickstart/tree/77a1a24e6b30baf3aab8931c020302c3975ca77e), especially final_results.ipynb, instances/final/configs.json and results. Here the script recalculates paired scores, not travel times from the original route logs or a new solver execution. A score of one billion for an empty output is a scoring penalty, not observed driving time.
- **evidence/pilot_costs.csv** contains the six matched development rows in `fxwork/derived/pilot_analysis.json` within the earlier findings packet (packet SHA-256 `3d6718c19d657856d14872587204de68aabdddc6977170860d526a34267b61e7`). Two distinct synthetic parent cases and repeated deadlines per case; these were recorded under a deficient cold-start clock. Values are preserved for an engineering diagnostic only. No new benchmark or confirmatory campaign was run.
- **evidence/pyvrp_printed_rows.csv** transcribes the 100 printed X-instance rows from Wouda, Lan & Kool, [published Table 3; compare Table 2](https://doi.org/10.1287/ijoc.2023.0055). Reference date 28 February 2023. Costs are printed aggregates. **check_pyvrp.py** recomputes both summaries; no solver is run.
- **expected/** contains exact stdout from the eleven included programs on the tested host. The native test verifies the printed C++26 diagnostic by deliberately compiling an impossible subset layout; it also exercises the 16-customer input boundary. These are implementation checks, not a full language-conformance test.

## Rebuild the report

Use a TeX Live installation with pdfLaTeX, Latin Modern, microtype, AMS packages, booktabs, tabularx, fancyhdr, hyperref, tocloft and TikZ. Run the following command three times from the unpacked directory to stabilize citations, cross-references and contents:

```sh
pdflatex -interaction=nonstopmode -halt-on-error UMT_Transport_Corrected.tex
```

The bibliography, diagrams and short code excerpts are embedded in the TeX source. The PDF byte stream can vary with TeX versions, fonts or build time. **SHA256SUMS** identifies the exact distributed artifacts; verify from the unpacked directory with `sha256sum -c SHA256SUMS`.
