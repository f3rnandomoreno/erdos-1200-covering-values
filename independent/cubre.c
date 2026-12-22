/*
 * cubre.c -- verificador exacto e independiente para el problema de Erdős 1200.
 *
 * Pregunta decidida: dado N (1 <= N <= 64) y un conjunto S de primos
 * (cualquier tamaño de primo; los mayores que N también se admiten),
 * ¿existen restos a_p, uno por cada p de S, tales que todo entero
 * 1 <= n <= N cumple n ≡ a_p (mod p) para algún p de S?
 *
 * Algoritmo: asignación de restos PRIMO A PRIMO (orden fijo, primos
 * crecientes), con
 *   (1) cota de conteo exacta: si quedan sin cubrir U posiciones y faltan
 *       los primos q_i..q_{k-1}, cada q_j cubre como mucho
 *       max_r |U ∩ (r mod q_j)| posiciones de U; si la suma de esos máximos
 *       es < |U| no hay cubierta y se poda;
 *   (2) dominancia: para el primo actual sólo se prueban las clases r cuya
 *       traza C_r = U ∩ (r mod p) es maximal por inclusión (empates: la de
 *       menor r); una clase con traza contenida en otra nunca es necesaria.
 *       NOTA: las clases de un mismo primo son disjuntas, así que entre trazas
 *       no vacías nunca hay inclusión; en la práctica esto sólo descarta las
 *       clases con traza vacía (las que no tocan U);
 *   (3) memoización de estados FALLIDOS (i, U): el subproblema "¿cubren los
 *       primos q_i..q_{k-1} el conjunto U?" sólo depende de (i, U), y sólo se
 *       guarda cuando se ha demostrado que es imposible.
 * La justificación completa está en verificador.md.
 *
 * Entrada (stdin): una instancia por línea:  N p1 p2 ... pk
 *   (líneas vacías o que empiezan por '#' se ignoran).
 * Salida (stdout), una línea por instancia:
 *   N <tab> p1,...,pk <tab> IMPOSIBLE|CUBRE <tab> nodos <tab> segundos [<tab> a1,...,ak]
 * Si la respuesta es CUBRE, el programa comprueba la cubierta de forma
 * directa (bucle n = 1..N con el operador %) antes de imprimirla y aborta si
 * la comprobación fallase.
 *
 * Compilar: cc -O2 -o cubre cubre.c
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>

typedef uint64_t u64;
#ifdef ORDEN_DECRECIENTE
#define ORDEN_CMP(a,b) ((a) < (b))
#else
#define ORDEN_CMP(a,b) ((a) > (b))
#endif

#define MAXK 64
#define MAXP 1024

static int N, K;
static int P[MAXK];
static u64 *M[MAXK];           /* M[i][r] = { n en [1,N] : n ≡ r (mod P[i]) } como bits n-1 */
static int sol[MAXK];
static long long nodos;
static u64 TODO;               /* bits 0..N-1 */

/* ---------- tabla hash de estados fallidos ---------- */
#define HBITS 22
#define HSIZE (1u << HBITS)
#define HMASK (HSIZE - 1)
typedef struct { u64 U; uint32_t gen; uint32_t i; } Entrada;
static Entrada *H;
static uint32_t gen_actual = 0;
static long long hcount;

static inline uint32_t hfun(int i, u64 U) {
    u64 x = U * 0x9E3779B97F4A7C15ULL ^ ((u64)(i + 1) * 0xC2B2AE3D27D4EB4FULL);
    x ^= x >> 29; x *= 0xBF58476D1CE4E5B9ULL; x ^= x >> 32;
    return (uint32_t)(x & HMASK);
}
static int memo_busca(int i, u64 U) {
    uint32_t h = hfun(i, U);
    for (;;) {
        Entrada *e = &H[h];
        if (e->gen != gen_actual) return 0;
        if (e->U == U && e->i == (uint32_t)i) return 1;
        h = (h + 1) & HMASK;
    }
}
static void memo_guarda(int i, u64 U) {
#ifdef SIN_MEMO
    (void)i; (void)U; return;
#endif
    /* Si la tabla se llena dejamos de guardar: la memo es sólo una caché. */
    if (hcount > (long long)(HSIZE * 0.7)) return;
    uint32_t h = hfun(i, U);
    for (;;) {
        Entrada *e = &H[h];
        if (e->gen != gen_actual) { e->gen = gen_actual; e->U = U; e->i = (uint32_t)i; hcount++; return; }
        if (e->U == U && e->i == (uint32_t)i) return;
        h = (h + 1) & HMASK;
    }
}

/* máximo número de elementos de U que cubre una sola clase del primo i */
static inline int maxcuenta(int i, u64 U) {
    int m = 0, p = P[i];
    for (int r = 0; r < p; r++) {
        int c = __builtin_popcountll(U & M[i][r]);
        if (c > m) m = c;
    }
    return m;
}

/* ¿pueden los primos i..K-1 cubrir U?  Devuelve 1 y rellena sol[i..K-1] si sí. */
static int rec(int i, u64 U) {
    nodos++;
    if (U == 0) {               /* todo cubierto: el resto de primos, resto 0 arbitrario */
        for (int j = i; j < K; j++) sol[j] = 0;
        return 1;
    }
    if (i == K) return 0;
#ifndef SIN_MEMO
    if (memo_busca(i, U)) return 0;
#endif

    /* (1) cota de conteo */
    int u = __builtin_popcountll(U);
    int cota = 0;
    for (int j = i; j < K; j++) cota += maxcuenta(j, U);
#ifndef SIN_COTA
    if (cota < u) { memo_guarda(i, U); return 0; }
#else
    (void)cota; (void)u;
#endif

    /* (2) clases candidatas del primo i, con dominancia */
    int p = P[i];
    static u64 Cbuf[MAXK][MAXP];
    static int rbuf[MAXK][MAXP];
    static int cbuf[MAXK][MAXP];
    u64 *C = Cbuf[i]; int *R = rbuf[i]; int *CN = cbuf[i];
    int nc = 0;
    for (int r = 0; r < p; r++) {
        u64 c = U & M[i][r];
        if (c == 0) continue;               /* traza vacía: dominada por cualquier traza no vacía (existe, pues U≠∅) */
        int dominada = 0;
#ifndef SIN_DOMINANCIA
        for (int t = 0; t < nc; t++) {
            if ((c & ~C[t]) == 0) { dominada = 1; break; }   /* c ⊆ C[t] (incluye c == C[t] con t anterior) */
        }
        if (dominada) continue;
        /* eliminar las ya guardadas estrictamente contenidas en c */
        int w = 0;
        for (int t = 0; t < nc; t++) {
            if ((C[t] & ~c) == 0) continue;  /* C[t] ⊊ c (la igualdad ya se descartó arriba) */
            C[w] = C[t]; R[w] = R[t]; CN[w] = CN[t]; w++;
        }
        nc = w;
#else
        (void)dominada;
#endif
        C[nc] = c; R[nc] = r; CN[nc] = __builtin_popcountll(c); nc++;
    }
    /* ordenar por cobertura decreciente (sólo afecta al orden, no a la exhaustividad) */
    for (int a = 1; a < nc; a++) {
        u64 c = C[a]; int r = R[a], cn = CN[a]; int b = a - 1;
        while (b >= 0 && CN[b] < cn) { C[b+1] = C[b]; R[b+1] = R[b]; CN[b+1] = CN[b]; b--; }
        C[b+1] = c; R[b+1] = r; CN[b+1] = cn;
    }
    for (int t = 0; t < nc; t++) {
        if (rec(i + 1, U & ~C[t])) { sol[i] = R[t]; return 1; }
    }
    memo_guarda(i, U);
    return 0;
}

static int comprueba_directo(void) {
    for (int n = 1; n <= N; n++) {
        int ok = 0;
        for (int j = 0; j < K && !ok; j++) if (n % P[j] == sol[j] % P[j]) ok = 1;
        if (!ok) return 0;
    }
    return 1;
}

static int es_primo(int x) {
    if (x < 2) return 0;
    for (int d = 2; d * d <= x; d++) if (x % d == 0) return 0;
    return 1;
}

int main(int argc, char **argv) {
    (void)argc; (void)argv;
    H = (Entrada *)calloc(HSIZE, sizeof(Entrada));
    for (int j = 0; j < MAXK; j++) M[j] = (u64 *)malloc(sizeof(u64) * MAXP);
    if (!H) { fprintf(stderr, "sin memoria\n"); return 2; }
    char linea[1 << 16];
    while (fgets(linea, sizeof linea, stdin)) {
        char *s = linea;
        while (*s == ' ' || *s == '\t') s++;
        if (*s == '#' || *s == '\n' || *s == 0) continue;
        char *fin;
        N = (int)strtol(s, &fin, 10); s = fin;
        K = 0;
        for (;;) {
            long v = strtol(s, &fin, 10);
            if (fin == s) break;
            s = fin;
            if (K >= MAXK) { fprintf(stderr, "demasiados primos\n"); return 2; }
            P[K++] = (int)v;
        }
        if (N < 1 || N > 64) { fprintf(stderr, "N fuera de rango: %d\n", N); return 2; }
        for (int j = 0; j < K; j++) {
            if (!es_primo(P[j]) || P[j] >= MAXP) { fprintf(stderr, "no primo o demasiado grande: %d\n", P[j]); return 2; }
            for (int t = 0; t < j; t++) if (P[t] == P[j]) { fprintf(stderr, "primo repetido %d\n", P[j]); return 2; }
        }
        /* orden creciente (inserción) */
        for (int a = 1; a < K; a++) { int x = P[a], b = a - 1; while (b >= 0 && ORDEN_CMP(P[b], x)) { P[b+1] = P[b]; b--; } P[b+1] = x; }
        TODO = (N == 64) ? ~0ULL : ((1ULL << N) - 1);
        for (int j = 0; j < K; j++) {
            for (int r = 0; r < P[j]; r++) M[j][r] = 0;
            for (int n = 1; n <= N; n++) M[j][n % P[j]] |= 1ULL << (n - 1);
        }
        gen_actual++; hcount = 0; nodos = 0;
        if (gen_actual == 0) { memset(H, 0, sizeof(Entrada) * HSIZE); gen_actual = 1; }
        struct timespec t0, t1;
        clock_gettime(CLOCK_MONOTONIC, &t0);
        int res = rec(0, TODO);
        clock_gettime(CLOCK_MONOTONIC, &t1);
        double seg = (t1.tv_sec - t0.tv_sec) + 1e-9 * (t1.tv_nsec - t0.tv_nsec);
        printf("%d\t", N);
        for (int j = 0; j < K; j++) printf(j ? ",%d" : "%d", P[j]);
        if (K == 0) printf("-");
        if (res) {
            if (!comprueba_directo()) { fprintf(stderr, "ERROR INTERNO: cubierta que no cubre\n"); return 3; }
            printf("\tCUBRE\t%lld\t%.4f\t", nodos, seg);
            for (int j = 0; j < K; j++) printf(j ? ",%d" : "%d", sol[j]);
            printf("\n");
        } else {
            printf("\tIMPOSIBLE\t%lld\t%.4f\n", nodos, seg);
        }
        fflush(stdout);
    }
    return 0;
}
