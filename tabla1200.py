"""Exact table of mu(N) for Erdos 1200. Usage: tabla1200.py N0 N1 stop_if_one_N_takes_more_seconds [previous.jsonl] > out.jsonl
Upper bound: the best of a short CP-SAT run and the cover for N-1 extended. Lower bound: every set of primes that is
maximal below the cost of the cover is shown infeasible by counting or by the exhaustive search ./cubre. Exact integer costs.
Output keys: maximales = maximal sets in the last round, recuento = excluded by counting, busqueda_NO = excluded by search,
nodos = search nodes over all rounds, rondas = rounds (a feasible maximal set lowers the bound and starts a new round)."""
import sys, time, json, subprocess
from fractions import Fraction
from ortools.sat.python import cp_model
N0, N1, LIM = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3])
# optional 4th argument: a .jsonl table containing row N0-1; its cover seeds the upper bound for N0
isp = lambda p: p > 1 and all(p % q for q in range(2, int(p ** .5) + 1))
prev = None
if len(sys.argv) > 4:
    for line in open(sys.argv[4]):
        r = json.loads(line)
        if r.get('N') == N0 - 1 and 'P' in r: prev = dict(zip(r['P'], r['a']))
for N in range(N0, N1 + 1):
    t0 = time.time(); PR = [p for p in range(2, N + 1) if isp(p)]; M = 1
    for p in PR: M *= p
    W = {p: M // p for p in PR}; cost = lambda S: sum(W[p] for p in S)
    covers = lambda res: all(any(n % p == a for p, a in res.items()) for n in range(1, N + 1))
    def feasible(S):
        out = subprocess.run(['./cubre', str(N)] + [str(p) for p in S], capture_output=True, text=True, timeout=3600).stdout.split()
        return (dict(zip(S, map(int, out[1:1 + len(S)]))) if out[0] == 'SI' else None), int(out[-1].split('=')[1])
    cands = []
    m = cp_model.CpModel(); x = {(p, r): m.NewBoolVar('') for p in PR for r in range(p)}; y = {p: m.NewBoolVar('') for p in PR}
    for p in PR: m.Add(sum(x[p, r] for r in range(p)) == y[p])
    for n in range(1, N + 1): m.AddBoolOr([x[p, n % p] for p in PR])
    m.Minimize(sum(round(10 ** 12 / p) * y[p] for p in PR))
    s = cp_model.CpSolver(); s.parameters.num_workers = 1; s.parameters.max_time_in_seconds = 8
    if s.Solve(m) in (cp_model.OPTIMAL, cp_model.FEASIBLE): cands.append({p: r for p in PR for r in range(p) if s.Value(x[p, r])})
    if prev:
        for sh in (0, 1):                                   # cover for N-1 on [1,N-1], or shifted to [2,N]
            base = {p: (a + sh) % p for p, a in prev.items()}
            hole = [n for n in range(1, N + 1) if not any(n % p == a for p, a in base.items())]
            if not hole: cands.append(base); continue
            for q in PR:
                if q not in base and all(h % q == hole[0] % q for h in hole): cands.append({**base, q: hole[0] % q})
    cands = [c for c in cands if covers(c)]
    if not cands: print(json.dumps({'N': N, 'mu': 'sin cubierta'}), flush=True); prev = None; continue
    res = min(cands, key=cost); rounds = 0; nodes = 0
    while True:
        rounds += 1; c = cost(res); suf = [0] * (len(PR) + 1)
        for i in range(len(PR) - 1, -1, -1): suf[i] = suf[i + 1] + W[PR[i]]
        L = []
        def rec(i, S, cs, need):
            if cs >= c or cs + suf[i] < need: return
            if i == len(PR): L.append(list(S)); return
            p = PR[i]; S.append(p); rec(i + 1, S, cs + W[p], need); S.pop(); rec(i + 1, S, cs, max(need, c - W[p]))
        rec(0, [], 0, 0)
        better = None; ncount = nno = 0
        for S in L:
            if sum(-(-N // p) for p in S) < N: ncount += 1; continue
            r, k = feasible(S); nodes += k
            if r is not None: better = r; break
            nno += 1
        if better is None: break
        assert covers(better) and cost(better) < c; res = better
    mu = Fraction(cost(res), M); prev = res
    print(json.dumps({'N': N, 'mu': f'{mu.numerator}/{mu.denominator}', 'dec': f'{float(mu):.12f}', 'P': sorted(res),
                      'a': [res[p] for p in sorted(res)], 'maximales': len(L), 'recuento': ncount, 'busqueda_NO': nno,
                      'nodos': nodes, 'rondas': rounds, 's': round(time.time() - t0, 1)}), flush=True)
    if time.time() - t0 > LIM: print(json.dumps({'N': N, 'aviso': 'N lento, paro'}), flush=True); break
