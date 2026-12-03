# Route laboratory: a solver, a physical route checker and an independent oracle

**Problem.** A single vehicle leaves depot 0 at time 0, visits every customer exactly once, and returns once. The objective is earliest depot return. Waiting is free and permitted anywhere. A window constrains service **start**, not the end of service. The depot deadline includes the drive back. Travel and service are measured in the same integer time units. All durations, windows and service times are known before departure. No capacities, multiple vehicles, time-dependent travel or learning are modeled. The support matrix restricts the search only; it does not change what the physical network permits. These are teaching examples, not operational data.

**One command.** From this directory, with Python 3.10+ and compilers accepting the explicit ISO C++26 and C23 build modes below:

```sh
python3 test_lab.py
```

No installation, trained weights or network access is required. The script builds in a temporary directory. Override default compilers with the environment variables `CC` and `CXX`. The build used Python 3.12.14, GCC/G++ 14.2.0 and libstdc++ release 14 on Linux x86-64. The driver does not retry using an older language dialect. Do not pass Python's `-O` option: assertions implement the cross-checks.

**Run the components separately** (POSIX shell; from this directory):

```sh
g++ -std=c++26 -pedantic-errors -Wall -Wextra -Werror -O2 earliest.cpp -o earliest
gcc -std=c23 -pedantic-errors -Wall -Wextra -Werror -O2 validate.c -o validate
./earliest examples/wait.txt > route.txt
./validate examples/wait.txt < route.txt
python3 reference.py examples/wait.txt
./earliest examples/wait.txt examples/no_2_to_1.mask
./validate examples/wait.txt examples/no_return_arcs.mask < route.txt
```

The last command checks a valid physical route against a mask it violates; it must say `VALID return=12 travel=7 support=no`. A hard-masked producer cannot count such a route as a supported success. A clock violation, absent physical edge or incorrect claimed return results in `INVALID` instead. Neither validator success nor its exit code alone establishes optimality.

**Whitespace-separated integer input.** First line: customer count (n), excluding depot. Next (n+1) triples: earliest allowed service start, latest allowed service start, service duration for IDs 0 through n; depot triple is `0 deadline 0`. Finally an (n+1)-square directed travel-duration matrix in row-major order: diagonal zero; `-1` denotes an absent physical arc, while zero off the diagonal is a valid zero-duration arc. Other times lie in `0..1000000`; all left endpoints must be at most their right endpoints. No arbitrary metric or symmetry assumption. Optional separate file: exactly the same number of entries as the matrix, each 0 or 1 (0 forbids the arc in the candidate support). Diagonal entries of the mask do not affect a tour. Nonnegative integer times and bounds include their endpoints. An integer token consists of an optional minus sign followed by one or more ASCII digits and has at most 12 bytes including the sign; leading zeroes and negative zero are permitted. Token separators are space, tab, newline, carriage return, form feed and vertical tab. No plus signs, exponents, underscores, non-ASCII text or comments are accepted. C and C++ accept 1 through 16 customers; the factorial Python oracle is capped at 8.

**Output.** The C++ solver and Python reference produce `ROUTE T 0 j1 ... jn 0` or `NO_TOUR` for a well-formed input; if a mask is supplied, absence concerns that restriction. Ties need not give the same route. The C checker reads the receipt on standard input and recomputes all times from the matrix and windows. Its exit codes are: 0 `VALID` (inspect the support field); 1 `INVALID` certificate with an indicated reason; 2 invalid invocation/instance/support; 3 `NO_RETURN` for empty input or `NO_WITNESS` for a well-formed `NO_TOUR` claim. The checker does not authenticate infeasibility or measure elapsed wall time. An observed nonreturn cannot be reclassified as an infeasible physical instance. For invalid instances or supports all three command-line programs report an input error (exit 2); this is not a solver finding of infeasibility.

See `examples/expected.tsv` for expected hand-calculated named cases. The test additionally exhausts all 64 off-diagonal masks for `wait.txt`, compares 18 deterministic generated inputs for one to six customers (fixed Python seed 714), and tests prohibited physical and candidate returns, malformed certificates, duplicate visits, cost confusion and both customer and depot deadlines. These tests do not constitute a dataset, field study or comparison of learned policies.

**Why the language modes matter.** The C++26 solver uses the P2741R3 form of `static_assert`: the message is a compile-time-selected string view explaining why a requested subset-table layout is invalid. A 32-bit unsigned mask holds the subset identifier. The count `2^n` must also fit in that type, and the number of table entries must fit in `std::size_t`. The assertions check arithmetic representability, not available physical RAM. Input is further capped at 16 customers, so there are at most 1,114,112 slots in each of the two DP arrays. The actual build reported `__cplusplus=202400L` and `__cpp_static_assert=202306L`. GCC documents its [C++26 support](https://gcc.gnu.org/projects/cxx-status.html) as experimental; successful execution establishes the features used here, not full implementation of the standard. The C23 verifier independently declares its size cap with `constexpr` and uses C23's native `bool` for the support flag. GCC 14 reports `__STDC_VERSION__=202000L` in its `-std=c23` mode on this host.

Two additional checks concern boundaries rather than average behavior. The build instantiates a deliberately impossible layout for 32 customers and requires compilation to fail with the computed range diagnostic. A 16-customer directed cycle then exercises the highest allowed customer bit and yields a uniquely forced return time of 17; the C verifier replays it. Both native programs reject 17 customers at input. The factorial Python oracle is not run on the 16-customer case.
