# Independent verifier

Written by a second AI agent that never saw `../cubre.cpp` or `../tabla1200.py`. It had access only to the data: the covers and the lists of maximal sets. Comments and messages are in Spanish; this note summarises them.

## The solver `cubre.c`

Input on stdin, one instance per line: `N p1 p2 ... pk` (N ≤ 64). For each line it prints `IMPOSIBLE` (no cover exists) or `CUBRE` (a cover exists), with the residues. Every `CUBRE` answer is re-checked by a direct loop before it is printed.

Residues are assigned prime by prime, with the primes in increasing order. The state is (i, U): U is the set of still uncovered integers. The first i primes already have residues, and the solver asks whether the remaining primes can cover U. It prunes in three ways:

1. **Counting.** The remaining primes cannot cover U when |U| > Σ_j max_r |U ∩ (r mod q_j)|.
2. **Empty classes.** A class that misses U is skipped. Some other class of the same prime meets U, and its subproblem is easier.
3. **Memoisation.** A state (i, U) is stored only after it has been proved infeasible. Lookups compare the whole key, so a hash collision cannot give a wrong answer.

`verificador.md` gives the full argument that no pruning loses a cover.

## How the solver was validated

- **Brute force.** `fuerza_bruta.c` tries every tuple of residues, with no pruning. It agrees with `cubre.c` on 3 000 random instances and on 400 harder instances that the counting bound alone does not decide.
- **Python version.** `cubre_py.py` uses only the counting bound. It agrees with `cubre.c` on every instance.
- **Jacobsthal values.** For 12 ≤ k ≤ 17, the odd primes 3, …, p_k cover h(k)/2 − 1 consecutive integers but not h(k)/2, as OEIS A048670 predicts. See `jacobsthal_out.txt` and `jacobsthal_extra_out.txt`.

## Runs

`DATA` is `../maximal_sets` (it holds `testigos.txt`, the covers, and the files `maximales_N.txt`). `PROG` is the folder containing the compiled solver: `cc -O2 -o cubre cubre.c`, then use `.`.

```sh
cc -O2 -o cubre cubre.c
python3 -I comprueba_testigos.py ../maximal_sets/testigos.txt sin_cubierta_in.txt
./cubre < sin_cubierta_in.txt        # N = 4, 6, 10 with all primes <= N: IMPOSIBLE (sin_cubierta_resultado.txt)
python3 -I ejecuta_maximales.py ../maximal_sets .
python3 -I familia_propia.py ../maximal_sets .
```

| Script | What it checks | Result |
|---|---|---|
| `comprueba_testigos.py DATA/testigos.txt OUT` | Each cover uses distinct primes ≤ N, covers [1, N] and has the stated cost, in exact fractions. For N ≤ 40 the values match the published table. | No errors |
| `ejecuta_maximales.py DATA PROG` | Runs `cubre` on every listed maximal set, N = 3, …, 64. Per-N totals are in `maximales_tabla.txt`. | 25 894 sets, all `IMPOSIBLE`; under 1 s in total |
| `familia_propia.py DATA PROG` | Does not use our lists. It enumerates every set of primes ≤ N cheaper than μ(N), keeps the maximal ones (25 908) and runs `cubre` on them. The 14 sets missing from our lists are already excluded by counting. | All `IMPOSIBLE` |

`verificador.md` is the agent's original report, written when the table stopped at N = 60; the result files here are the runs up to N = 64.

Together with the covers, the `familia_propia.py` run proves every μ(N) for N ≤ 64 without relying on our enumeration.
