/* Fuerza bruta pura (para validar cubre.c): recorre TODAS las tuplas de restos
   (a_p) con 0 <= a_p < p, sin ninguna poda, y comprueba con el operador %.
   Entrada: líneas "N p1 ... pk". Salida: "N<TAB>p1,...<TAB>CUBRE|IMPOSIBLE". */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main(void) {
    char linea[4096];
    while (fgets(linea, sizeof linea, stdin)) {
        char *s = linea, *fin; if (*s=='#'||*s=='\n') continue;
        int N = (int)strtol(s, &fin, 10); s = fin;
        int P[64], K = 0;
        for (;;) { long v = strtol(s, &fin, 10); if (fin == s) break; s = fin; P[K++] = (int)v; }
        int a[64]; memset(a, 0, sizeof a);
        int cubre = 0;
        for (;;) {
            int ok = 1;
            for (int n = 1; n <= N && ok; n++) {
                int c = 0;
                for (int j = 0; j < K; j++) if (n % P[j] == a[j]) { c = 1; break; }
                if (!c) ok = 0;
            }
            if (ok) { cubre = 1; break; }
            int j = 0;
            while (j < K) { a[j]++; if (a[j] < P[j]) break; a[j] = 0; j++; }
            if (j == K) break;
        }
        printf("%d\t", N);
        for (int j = 0; j < K; j++) printf(j ? ",%d" : "%d", P[j]);
        if (K == 0) printf("-");
        printf("\t%s\n", cubre ? "CUBRE" : "IMPOSIBLE");
    }
    return 0;
}
