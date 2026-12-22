/* Cálculo directo (criba) de la función de Jacobsthal j(m) para m = producto de
   primos dados: j(m) = 1 + (máxima racha de enteros consecutivos no coprimos con m),
   recorriendo un periodo completo [1, 2m] (basta un periodo más la vuelta). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main(int argc, char **argv) {
    int k = argc - 1; long long m = 1; int p[32];
    for (int i = 0; i < k; i++) { p[i] = atoi(argv[i+1]); m *= p[i]; }
    unsigned char *nc = calloc(m + 1, 1);
    for (int i = 0; i < k; i++) for (long long x = p[i]; x <= m; x += p[i]) nc[x] = 1;
    /* rachas en [1, m] más la vuelta: el periodo es m y nc[m]=1, nc[1]=0 (1 coprimo) */
    long long best = 0, run = 0;
    for (long long x = 1; x <= m; x++) { if (nc[x]) { run++; if (run > best) best = run; } else run = 0; }
    /* m es no coprimo y m+1 ≡ 1 coprimo, así que la racha que acaba en m no continúa */
    printf("m=%lld j=%lld\n", m, best + 1);
    return 0;
}
