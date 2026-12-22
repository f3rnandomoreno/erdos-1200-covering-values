#!/usr/bin/env python3
"""Comprobación propia (extra) de la cota inferior mu(N) >= valor del testigo,
SIN usar las listas maximales_N.txt.

Para cada N (3..64, con testigo finito) se enumeran TODOS los subconjuntos S de
primos <= N con sum_{p in S} 1/p < mu(N) (aritmética entera exacta), se extraen
los maximales por inclusión de esa familia (cerrada hacia abajo) y se pasan a
cubre. Si todos son IMPOSIBLE, por monotonía todo S más barato que el testigo
es imposible, y con el testigo queda mu(N) demostrado.
También se compara con las listas dadas: cuántos de nuestros maximales están
contenidos en alguno de la lista y, para los que no, si caen ya por la cota de
conteo en la raíz (sum ceil(N/p) < N).

Uso: python3 -I familia_propia.py DIR_DATOS DIR_PROG
"""
import os
import subprocess
import sys
from fractions import Fraction

def es_primo(x):
    return x >= 2 and all(x % d for d in range(2, int(x**0.5) + 1))

def main():
    datos, prog = sys.argv[1], sys.argv[2]
    mu = {}
    for linea in open(os.path.join(datos, 'testigos.txt')):
        t = linea.split('|')[0].split()
        if t and t[1] != 'sin_cubierta':
            mu[int(t[0])] = Fraction(t[1])
    instancias = []   # (N, S)
    resumen = {}
    for N in range(3, 65):
        if N not in mu:
            continue
        pr = [p for p in range(2, N + 1) if es_primo(p)]
        L = 1
        for p in pr:
            L *= p
        w = {p: L // p for p in pr}
        a, b = mu[N].numerator, mu[N].denominator
        lim = a * L          # S en la familia  <=>  b * sum w < a * L
        familia = []
        k = len(pr)
        # enumeración completa de los 2^k subconjuntos (k <= 17)
        for m in range(1 << k):
            s = 0
            for i in range(k):
                if m >> i & 1:
                    s += w[pr[i]]
            if b * s < lim:
                familia.append(m)
        fam = set(familia)
        maximales = [m for m in familia
                     if all((m >> i & 1) or ((m | (1 << i)) not in fam) for i in range(k))]
        lista = []
        ruta = os.path.join(datos, f'maximales_{N}.txt')
        if os.path.exists(ruta):
            for l in open(ruta):
                P = [int(x) for x in l.split()]
                if P:
                    lista.append(sum(1 << pr.index(p) for p in P))
        contenidos = 0
        fuera_conteo = 0
        fuera_otros = []
        for m in maximales:
            if any((m & ~t) == 0 for t in lista):
                contenidos += 1
            else:
                S = [pr[i] for i in range(k) if m >> i & 1]
                if sum(-(-N // p) for p in S) < N:
                    fuera_conteo += 1
                else:
                    fuera_otros.append(S)
        exactas = len(set(maximales) & set(lista))
        resumen[N] = (len(familia), len(maximales), len(lista), exactas, contenidos,
                      fuera_conteo, fuera_otros)
        for m in maximales:
            instancias.append((N, [pr[i] for i in range(k) if m >> i & 1]))
    ent = os.path.join(prog, 'familia_in.txt')
    sal = os.path.join(prog, 'familia_out.txt')
    with open(ent, 'w') as f:
        for N, S in instancias:
            f.write(f"{N} {' '.join(map(str, S))}\n")
    with open(ent) as fi, open(sal, 'w') as fo:
        r = subprocess.run([os.path.join(prog, 'cubre')], stdin=fi, stdout=fo)
    if r.returncode:
        print('cubre falló', r.returncode)
        return 2
    out = [l.rstrip('\n').split('\t') for l in open(sal)]
    assert len(out) == len(instancias)
    por_N = {}
    cubren = []
    for (N, S), o in zip(instancias, out):
        assert int(o[0]) == N
        d = por_N.setdefault(N, [0, 0, 0.0])
        d[0] += 1
        d[1] += o[2] == 'IMPOSIBLE'
        d[2] += float(o[4])
        if o[2] != 'IMPOSIBLE':
            cubren.append((N, S, o[5]))
    print('N\t|fam|\tmaxim_propios\tlista_dada\tiguales\tcontenidos_en_lista\tfuera_y_caen_por_conteo\tfuera_otros\timposibles\ttiempo_s')
    for N in sorted(resumen):
        f, mx, ll, ex, c, fc, fo = resumen[N]
        d = por_N.get(N, [0, 0, 0.0])
        print(f'{N}\t{f}\t{mx}\t{ll}\t{ex}\t{c}\t{fc}\t{len(fo)}\t{d[1]}/{d[0]}\t{d[2]:.4f}')
        for S in fo:
            print('   fuera de la lista y no trivial por conteo:', S)
    print('Total maximales propios:', len(instancias))
    print('Maximales propios que SÍ cubren:', cubren if cubren else 'ninguno')
    return 1 if cubren else 0

if __name__ == '__main__':
    sys.exit(main())
