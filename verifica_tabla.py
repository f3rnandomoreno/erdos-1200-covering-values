"""Independent check of tabla.jsonl for Erdős 1200 (standard library only).
For each row: (1) the witness uses distinct primes <= N and covers [1,N]; its cost equals the stated mu exactly.
(2) Brute force over all subsets of primes <= N: the sets with cost < mu that are maximal (adding any prime reaches mu)
    are counted, and those that pass the counting bound sum ceil(N/p) >= N are listed for the exhaustive check.
Writes maximales_N.txt with one set per line: the lower bound then reduces to showing every listed set cannot cover."""
import json, sys
from fractions import Fraction
rows = [json.loads(l) for l in open(sys.argv[1])]
for r in rows:
    N = r['N']
    if r['mu'] == 'sin cubierta': continue
    pr = [p for p in range(2, N + 1) if all(p % q for q in range(2, p))]
    P, a = r['P'], r['a']
    assert len(set(P)) == len(P) and set(P) <= set(pr)
    assert all(any((n - x) % p == 0 for p, x in zip(P, a)) for n in range(1, N + 1)), N
    mu = sum(Fraction(1, p) for p in P); assert mu == Fraction(r['mu']), N
    M = 1
    for p in pr: M *= p
    w = [M // p for p in pr]; c = mu * M; assert c.denominator == 1; c = c.numerator; k = len(pr)
    cost = [0] * (1 << k)
    for m in range(1, 1 << k):
        low = (m & -m).bit_length() - 1; cost[m] = cost[m & (m - 1)] + w[low]
    maxi = [m for m in range(1 << k) if cost[m] < c and all(m >> i & 1 or cost[m] + w[i] >= c for i in range(k))]
    hard = [m for m in maxi if sum(-(-N // pr[i]) for i in range(k) if m >> i & 1) >= N]
    with open(f'maximales_{N}.txt', 'w') as f:
        for m in hard: f.write(' '.join(str(pr[i]) for i in range(k) if m >> i & 1) + '\n')
    print(N, 'mu ok', 'maximales', len(maxi), 'tabla', r['maximales'], 'pasan recuento', len(hard), 'tabla', r['busqueda_NO'] + (r['maximales'] - r['recuento'] - r['busqueda_NO']))
