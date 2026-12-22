#!/usr/bin/env python3
"""Comprobación directa de testigos.txt (independiente de cubre.c).

Para cada fila "N mu p1 ... pk | a1 ... ak":
  * los p_i son primos distintos <= N y hay tantos restos como primos;
  * sum 1/p_i == mu exactamente (fractions.Fraction);
  * todo n en [1, N] cumple n % p_i == a_i % p_i para algún i (bucle directo).
Filas "N sin_cubierta": se emite una instancia "N <todos los primos <= N>" para
que cubre.c confirme que ni siquiera todos los primos cubren.
Además compara con la tabla publicada del informe para N <= 40 (copiada a mano
abajo desde https://erdosproblemaday.com/report/1200, sección 4.1).

Uso: python3 -I comprueba_testigos.py ruta/testigos.txt salida_sin_cubierta.txt
"""
import sys
from fractions import Fraction

def es_primo(x):
    return x >= 2 and all(x % d for d in range(2, int(x**0.5) + 1))

# Tabla publicada (N -> mu), None = +infinito (sin cubierta)
PUB = {}
def _pub(ns, v):
    for n in ns:
        PUB[n] = v
_pub([1, 2, 4, 6, 10], None)
_pub([3], Fraction(5, 6))
_pub([5], Fraction(31, 30))
_pub(range(7, 10), Fraction(247, 210))
_pub(range(11, 13), Fraction(2927, 2310))
_pub([13], Fraction(5153, 4290))
_pub(range(14, 17), Fraction(40361, 30030))
_pub([17], Fraction(91891, 72930))
_pub([18], Fraction(60887, 46410))
_pub(range(19, 22), Fraction(2435549, 1939938))
_pub([22], Fraction(1203263, 881790))
_pub(range(23, 26), Fraction(57957565, 44618574))
_pub(range(26, 28), Fraction(28556839, 20281170))
_pub([28], Fraction(24403493, 17160990))
_pub(range(29, 31), Fraction(1725387959, 1293938646))
_pub(range(31, 34), Fraction(3083613541, 2359535178))
_pub(range(34, 37), Fraction(54780965375, 40112098026))
_pub([37], Fraction(104678672837, 78113032998))
_pub(range(38, 40), Fraction(86744262653, 62359143990))
_pub([40], Fraction(2067007816901, 1484147626962))

def main():
    ruta, salida = sys.argv[1], sys.argv[2]
    errores = 0
    vistos = set()
    sin = []
    mu = {}
    for linea in open(ruta):
        linea = linea.strip()
        if not linea:
            continue
        izq, _, der = linea.partition('|')
        t = izq.split()
        N = int(t[0])
        vistos.add(N)
        if t[1] == 'sin_cubierta':
            mu[N] = None
            sin.append(N)
            continue
        v = Fraction(t[1])
        P = [int(x) for x in t[2:]]
        A = [int(x) for x in der.split()]
        ok = True
        msg = []
        if len(P) != len(A):
            ok = False; msg.append('nº restos != nº primos')
        if len(set(P)) != len(P):
            ok = False; msg.append('primos repetidos')
        if any((not es_primo(p)) or p > N for p in P):
            ok = False; msg.append('algún p no es primo o p > N')
        s = sum(Fraction(1, p) for p in P)
        if s != v:
            ok = False; msg.append(f'suma {s} != {v}')
        sin_cubrir = [n for n in range(1, N + 1)
                      if not any(n % p == a % p for p, a in zip(P, A))]
        if sin_cubrir:
            ok = False; msg.append(f'no cubre {sin_cubrir}')
        mu[N] = v
        print(f'N={N:2d} mu={v} ({float(v):.12f}) |P|={len(P)} '
              + ('OK' if ok else 'FALLO: ' + '; '.join(msg)))
        if not ok:
            errores += 1
    faltan = [n for n in range(3, 65) if n not in vistos]
    print('N de 3 a 64 ausentes de testigos.txt:', faltan)
    print('Filas sin_cubierta:', sin)
    with open(salida, 'w') as f:
        for N in sin:
            f.write(f"{N} " + " ".join(str(p) for p in range(2, N + 1) if es_primo(p)) + "\n")
    # comparación con la tabla publicada
    dif = []
    for N in range(3, 41):
        if N in mu and N in PUB and mu[N] != PUB[N]:
            dif.append((N, mu[N], PUB[N]))
        if N not in mu:
            dif.append((N, 'ausente', PUB.get(N)))
    print('Comparación con la tabla publicada (3 <= N <= 40):',
          'coincide en todos' if not dif else f'DIFERENCIAS {dif}')
    print('Errores en testigos:', errores)
    return 1 if errores or dif else 0

if __name__ == '__main__':
    sys.exit(main())
