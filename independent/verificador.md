# Verificador independiente — Erdős 1200 (μ(N), 3 ≤ N ≤ 60)

> Nota posterior: este informe se escribió cuando la tabla llegaba a N = 60 y los datos estaban en `../datos/`. Ahora están en `../maximal_sets/`. Las ejecuciones hasta N = 64 (25 894 listas, 25 908 conjuntos de la familia propia, todos IMPOSIBLE) están en `*_resultado.txt` y resumidas en `README.md`.

Plaza `prog-1`. Escrito sin abrir el código original; sólo se leyeron los datos de
`../datos/` (testigos.txt y maximales_N.txt) y la tabla publicada del informe
(https://erdosproblemaday.com/report/1200, sección 4.1, sólo para N ≤ 40).

## Pregunta que decide el programa

Dado N y un conjunto S de primos, ¿existen restos a_p (uno por p ∈ S) tales que
todo n ∈ [1, N] cumple n ≡ a_p (mod p) para algún p ∈ S?

Notación: para el primo q y la clase r, `T_q(r, U) = U ∩ {n : n ≡ r (mod q)}` es
la *traza* de la clase sobre el conjunto U de posiciones aún sin cubrir.

## Algoritmo (`cubre.c`)

Asignación de restos **primo a primo**, en orden fijo de primos crecientes
q_0 < q_1 < … < q_{k−1}. El estado es (i, U): ya se han fijado los restos de
q_0..q_{i−1} y U ⊆ [1, N] es lo que queda sin cubrir (máscara de 64 bits).
`rec(i, U)` responde a «¿pueden q_i..q_{k−1} cubrir U?»:

1. Si U = ∅ → sí (los primos restantes toman resto 0 arbitrario).
2. Si i = k → no.
3. Si (i, U) está en la tabla de estados ya demostrados imposibles → no.
4. **Cota de conteo**: si |U| > Σ_{j ≥ i} max_r |T_{q_j}(r, U)| → no (y se guarda).
5. Se recorren las clases r de q_i con traza no vacía (por cobertura
   decreciente; el orden no afecta al resultado) y se llama a `rec(i+1, U \ T_{q_i}(r, U))`.
   Si alguna responde sí → sí. Si todas responden no → no (y se guarda (i, U)).

No se ramifica en «la menor posición sin cubrir»: la variable de ramificación es
el resto del siguiente primo.

## Por qué es exhaustivo (ninguna poda descarta una cubierta)

Sea (a_{q_i}, …, a_{q_{k−1}}) una asignación que cubre U. Hay que ver que
`rec(i, U)` no puede responder «no».

* **Recorrido.** Sin podas, `rec` prueba todas las clases de q_i y recursa; por
  inducción sobre k − i, responde sí exactamente cuando existe asignación. Cada
  poda sólo puede cortar ramas sin cubierta:
* **Cota de conteo (paso 4).** Si la asignación cubre U, cada n ∈ U está en la
  clase elegida de algún q_j, luego
  |U| ≤ Σ_j |T_{q_j}(a_{q_j}, U)| ≤ Σ_j max_r |T_{q_j}(r, U)|.
  Si la desigualdad falla no hay cubierta: la poda es correcta.
* **Clases con traza vacía (paso 5).** Si T_{q_i}(r, U) = ∅ el hijo es (i+1, U).
  Como U ≠ ∅ y las clases de q_i forman una partición de ℤ, existe r' con traza
  no vacía, y el subproblema (i+1, U \ T(r', U)) es *más fácil* que (i+1, U)
  (monotonía: lo que cubre un conjunto cubre todos sus subconjuntos). Por tanto
  saltarse r nunca pierde una cubierta. (El código implementa una dominancia
  general «traza contenida en otra traza»; como las clases de un mismo primo son
  disjuntas, entre trazas no vacías nunca hay inclusión, de modo que en la
  práctica esa dominancia se reduce exactamente a esto.)
* **Memoización (paso 3).** La respuesta de `rec(i, U)` depende sólo de (i, U),
  no del camino. Sólo se guarda (i, U) tras demostrar que es imposible (pasos 4
  o 5 completos), y la búsqueda compara la clave completa (U, i), así que no hay
  falsos positivos por colisión. Si la tabla se llena (70 %), simplemente se
  deja de guardar: la memo es una caché que sólo puede ahorrar trabajo.
* **Respuesta positiva.** Toda respuesta CUBRE se reconstruye y se comprueba
  aparte con un bucle directo n = 1..N usando `%`; el programa aborta si fallase.

Los primos de S mayores que N están permitidos (cubren ≤ 1 posición); hacía falta
para los controles de Jacobsthal (p. ej. 53 con N = 52).

## Validaciones del propio verificador

| Control | Resultado |
|---|---|
| Fuerza bruta pura (`fuerza_bruta.c`, todas las tuplas de restos, sin poda) frente a `cubre` en 3000 instancias aleatorias (N ≤ 40, ∏p ≤ 3·10⁶) | 0 discrepancias (650 cubren, 2350 no) |
| Ídem en 400 instancias «de frontera» (8 ≤ N ≤ 40, ∏p ≤ 4·10⁷, Σ⌈N/p⌉ ≥ N) | 0 discrepancias (69 cubren, 331 no) |
| Variantes compiladas sin memo, sin dominancia, sólo cota, y orden decreciente de primos | mismas respuestas en todas las pruebas (la de orden decreciente sólo en las pruebas pequeñas: es demasiado lenta para N grande) |
| Segunda implementación en Python (`cubre_py.py`, sólo cota de conteo, frozensets y `%`) | 0 discrepancias con `cubre` en las 12 098 listas, en las 12 112 de la familia propia, en las 54 de Jacobsthal y en las 400 de frontera (contra fuerza bruta); mismos nodos que la variante C «sólo cota» |

### Jacobsthal (A048670)

h(k) para k ≤ 9 se recalculó por criba directa (`jacob_criba.c`, recorriendo un
periodo completo de p_k#): 2, 4, 6, 10, 14, 22, 26, 34, 40, y las mitades impares
2, 3, 5, 7, 11, 13, 17, 20 confirman j(2m) = 2 j(m).

| k | p_k | h(k) | primos 3..p_k cubren h/2 − 1 | no cubren h/2 |
|---|---|---|---|---|
| 12 | 37 | 66 | 32: CUBRE | 33: IMPOSIBLE |
| 13 | 41 | 74 | 36: CUBRE | 37: IMPOSIBLE |
| 14 | 43 | 90 | 44: CUBRE | 45: IMPOSIBLE |
| 15 | 47 | 100 | 49: CUBRE | 50: IMPOSIBLE |
| 16 | 53 | 106 | 52: CUBRE | 53: IMPOSIBLE (56 110 nodos) |

Extra: con todos los primos 2..p_k, cubre h(k) − 1 y no h(k) para k = 1..11, y con
los impares para k = 2..17 (h(17) = 118: cubre 58, no 59, 221 620 nodos). Los
valores k = 10, 11, 17 son de memoria de A048670 (46, 58, 118); los k ≤ 9 de la criba.

## Resultados

**Testigos** (`comprueba_testigos.py`, Fraction exacta y bucle directo con `%`):
las 55 filas con testigo están bien (primos distintos ≤ N, Σ1/p = μ afirmado,
cubren [1, N]); no falta ningún N de 3 a 60. Las 3 filas `sin_cubierta`
(N = 4, 6, 10): `cubre` confirma que ni todos los primos ≤ N cubren.
Para 3 ≤ N ≤ 40 los μ(N) coinciden exactamente con la tabla publicada.

**Listas maximales** (`ejecuta_maximales.py`, tabla completa en
`maximales_tabla.txt`): 12 098 conjuntos, **todos IMPOSIBLE**, 0 cubren.
Tiempo total de pared 0,35–0,5 s; el caso más duro es N = 60 (264 579 nodos,
0,03 s), que es el conjunto de los primos impares 3..59 (= control Jacobsthal k = 17).
Todos los S de las listas son primos distintos ≤ N con Σ1/p < μ(N).
No hay fichero para N = 4, 6, 10 (μ = ∞) y maximales_3.txt está vacío.

**Extra — familia propia** (`familia_propia.py`): sin usar las listas, enumeré
todos los S ⊆ {primos ≤ N} con Σ1/p < μ(N) y sus maximales (12 112 en total):
todos IMPOSIBLE. Coinciden con las listas dadas salvo 14 conjuntos que no están
en ellas y que caen ya por Σ⌈N/p⌉ < N (N = 3: {2}, {3}; N = 5: {2,5}, {3,5};
N = 7–9: {3,5,7}; N = 11–12: {3,5,7,11}; N = 43–44: {5,…,43}; N = 47–49: {5,…,47}).
Con esto μ(N) queda confirmado para todo 3 ≤ N ≤ 60 sin depender de la
afirmación de contención.

## Reproducir

```
cc -O2 -o cubre cubre.c
python3 -I comprueba_testigos.py ../datos/testigos.txt sin_cubierta_in.txt
./cubre < sin_cubierta_in.txt
./cubre < jacobsthal_in.txt ; ./cubre < jacobsthal_extra_in.txt
python3 -I ejecuta_maximales.py ../datos .
python3 -I familia_propia.py ../datos .
python3 -I cubre_py.py < maximales_in.txt
```
