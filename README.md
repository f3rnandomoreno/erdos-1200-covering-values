# Erdős Problem 1200: exact values of μ(N) for 41 ≤ N ≤ 64

μ(N) is the least value of Σ_{p∈P} 1/p over sets P of primes ≤ N that admit one residue class per prime covering every integer in [1, N]. The Erdős Problem a Day working report on problem 1200 computes μ(N) exactly for N ≤ 40 and shows that the problem is equivalent to lim sup μ(N) < ∞.

This repository extends the exact table to every N ≤ 64. The values, the optimal covers and the method are in [`paper.pdf`](paper.pdf). The largest value up to 64 is μ(58) = 1.446031682923…, which exceeds every value for N ≤ 40. The table does not decide the problem.

| N | μ(N) | N | μ(N) |
|---|---|---|---|
| 41 | 1.364482528370 | 51 | 1.328313183682 |
| 42 | 1.373635846448 | 52 | 1.328313183682 |
| 43 | 1.140369921271 | 53 | 1.312698349590 |
| 44 | 1.140369921271 | 54 | 1.347181108211 |
| 45 | 1.297512778414 | 55 | 1.347181108211 |
| 46 | 1.387738342324 | 56 | 1.412265449157 |
| 47 | 1.161646517016 | 57 | 1.412265449157 |
| 48 | 1.161646517016 | 58 | 1.446031682923 |
| 49 | 1.161646517016 | 59 | 1.364130260753 |
| 50 | 1.328313183682 | 60 | 1.364130260753 |
|  |  | 61–64 | 1.213857036709 |

Exact fractions and covers are in [`mu_table.json`](mu_table.json). For each N the optimal set of primes is unique, because distinct sets of primes have distinct sums of reciprocals.

## Method in one paragraph

Covering is upward closed in the set of primes, so for a cover of cost c it suffices to show that no set of primes that is *maximal below c* can cover [1, N]. A set is maximal below c when its cost is below c and adding any missing prime brings it to c or above. Each such set is excluded either by counting or by an exhaustive search. Costs are compared exactly as integers.

## Reproduce

```sh
c++ -O3 -std=c++17 -o cubre cubre.cpp
python3 tabla1200.py 3 64 3600 > tabla.jsonl   # needs ortools (CP-SAT) for the first upper bound; about 20 minutes
python3 verifica_tabla.py tabla.jsonl
cd independent && cc -O2 -o cubre cubre.c
python3 -I ejecuta_maximales.py ../maximal_sets .   # second solver on every listed maximal set, < 1 s
python3 -I familia_propia.py ../maximal_sets .      # its own enumeration of all cheaper sets
```

`verifica_tabla.py` uses only the Python standard library. It checks every cover and its cost. It also recomputes the maximal sets by brute force over all subsets of primes, a different method from the search, and writes them to `maximales_N.txt` (copies in `maximal_sets/`). The search node counts in the paper depend on a starting cover found by CP-SAT with a time limit, so they may differ slightly between machines; the values and the lists do not. The folder `independent/` contains a second exact solver, written by another agent without access to `cubre.cpp`, the scripts that run it on those lists and on its own enumeration of the maximal sets, and their outputs (see `independent/README.md`).

## How this was produced

All computations, code and text were produced by AI agents (Claude Opus, Anthropic, in Claude Code). A separate referee agent examined the manuscript, code and data from scratch with its own enumeration and solver, found no error and asked for clarifications, which this version includes. Another agent, reading the submission as the site's reviewer would, recomputed μ(N) for N ≤ 48 by a direct branch and bound on the cost and found the same values. The human author, Fernando Moreno Ruiz, chose to publish and submit the work and did not check it by hand.

License: CC BY 4.0 for the text, MIT for the code.
