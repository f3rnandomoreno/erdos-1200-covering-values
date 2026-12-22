#!/usr/bin/env python3
"""Ejecuta cubre sobre todas las listas maximales_N.txt (N = 3..64) y agrega.

Uso: python3 -I ejecuta_maximales.py DIR_DATOS DIR_PROG
Escribe en DIR_PROG: maximales_in.txt, maximales_out.txt, maximales_tabla.txt
Comprueba además, por cada S de la lista: primos distintos <= N y
sum 1/p < mu(N) (mu tomado de testigos.txt), sólo como información.
"""
import os
import subprocess
import sys
import time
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
    entradas = []
    avisos = []
    ficheros = {}
    for N in range(3, 65):
        ruta = os.path.join(datos, f'maximales_{N}.txt')
        if not os.path.exists(ruta):
            ficheros[N] = None
            continue
        n = 0
        for linea in open(ruta):
            P = [int(x) for x in linea.split()]
            if not P:
                continue
            n += 1
            if len(set(P)) != len(P) or any(not es_primo(p) or p > N for p in P):
                avisos.append(f'N={N}: conjunto mal formado {P}')
            if N in mu and sum(Fraction(1, p) for p in P) >= mu[N]:
                avisos.append(f'N={N}: S={P} no es más barato que el testigo')
            entradas.append((N, P))
        ficheros[N] = n
    with open(os.path.join(prog, 'maximales_in.txt'), 'w') as f:
        for N, P in entradas:
            f.write(f"{N} {' '.join(map(str, P))}\n")
    t0 = time.time()
    with open(os.path.join(prog, 'maximales_in.txt')) as fin, \
         open(os.path.join(prog, 'maximales_out.txt'), 'w') as fout:
        r = subprocess.run([os.path.join(prog, 'cubre')], stdin=fin, stdout=fout)
    pared = time.time() - t0
    if r.returncode != 0:
        print('cubre terminó con código', r.returncode)
        return 2
    salida = [l.rstrip('\n').split('\t') for l in open(os.path.join(prog, 'maximales_out.txt'))]
    if len(salida) != len(entradas):
        print('número de salidas distinto del de entradas', len(salida), len(entradas))
        return 2
    agg = {}
    cubiertas = []
    for (N, P), s in zip(entradas, salida):
        assert int(s[0]) == N and s[1] == ','.join(map(str, sorted(P))), (N, P, s)
        a = agg.setdefault(N, [0, 0, 0.0, 0, 0.0])
        a[0] += 1
        if s[2] == 'IMPOSIBLE':
            a[1] += 1
        else:
            cubiertas.append((N, P, s[5]))
        a[2] += float(s[4])
        a[3] = max(a[3], int(s[3]))
        a[4] = max(a[4], float(s[4]))
    lineas = ['N\tlista\tcomprobados\timposibles\tcubren\ttiempo_total_s\ttiempo_max_s\tnodos_max']
    for N in range(3, 65):
        if ficheros.get(N) is None:
            lineas.append(f'{N}\t(no hay fichero)\t0\t0\t0\t0\t0\t0')
            continue
        a = agg.get(N, [0, 0, 0.0, 0, 0.0])
        lineas.append(f'{N}\t{ficheros[N]}\t{a[0]}\t{a[1]}\t{a[0]-a[1]}\t{a[2]:.4f}\t{a[4]:.4f}\t{a[3]}')
    tabla = '\n'.join(lineas)
    open(os.path.join(prog, 'maximales_tabla.txt'), 'w').write(tabla + '\n')
    print(tabla)
    print(f'Total conjuntos: {len(entradas)}; tiempo de pared: {pared:.2f} s')
    print('Avisos de formato/coste:', avisos if avisos else 'ninguno')
    print('Conjuntos que SÍ cubren (refutarían la tabla):', cubiertas if cubiertas else 'ninguno')
    return 1 if cubiertas else 0

if __name__ == '__main__':
    sys.exit(main())
