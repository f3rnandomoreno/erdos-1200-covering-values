#!/usr/bin/env python3
"""Segunda implementación, independiente de cubre.c (otro lenguaje, otra
representación): asignación de restos primo a primo (primos crecientes) con la
cota de conteo como ÚNICA poda (sin memoización y sin dominancia; sólo se
descartan clases con la misma traza, que dan el mismo subproblema).
U se guarda como frozenset de enteros; las cuentas por clase se hacen con
n % q sobre los elementos de U.

Entrada: líneas "N p1 ... pk".  Salida: "N<TAB>p1,...<TAB>CUBRE|IMPOSIBLE<TAB>nodos".
"""
import sys

def resuelve(N, P):
    P = sorted(P)
    k = len(P)
    nodos = 0

    def cota(i, U):
        tot = 0
        for q in P[i:]:
            h = {}
            for n in U:
                r = n % q
                h[r] = h.get(r, 0) + 1
            tot += max(h.values())
        return tot

    def rec(i, U):
        nonlocal nodos
        nodos += 1
        if not U:
            return True
        if i == k:
            return False
        if cota(i, U) < len(U):
            return False
        p = P[i]
        vistos = set()
        hijos = []
        for r in range(p):
            resto = frozenset(n for n in U if n % p != r)
            if resto == U or resto in vistos:
                continue
            vistos.add(resto)
            hijos.append(resto)
        hijos.sort(key=len)
        for V in hijos:
            if rec(i + 1, V):
                return True
        return False

    return rec(0, frozenset(range(1, N + 1))), nodos

def main():
    sys.setrecursionlimit(10000)
    for linea in sys.stdin:
        t = linea.split()
        if not t or t[0].startswith('#'):
            continue
        N = int(t[0]); P = [int(x) for x in t[1:]]
        ok, nodos = resuelve(N, P)
        print(f"{N}\t{','.join(map(str, sorted(P)))}\t{'CUBRE' if ok else 'IMPOSIBLE'}\t{nodos}", flush=True)

if __name__ == '__main__':
    main()
