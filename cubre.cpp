// Can the primes of S cover [1,N] with one residue class each?  (N <= 127)
// Usage: cubre N p1 p2 ...  -> "SI a1 a2 ... nodos=..." (yes, with residues a_i: n = a_i mod p_i) or "NO nodos=...".
// Branches on the least uncovered n: some unassigned prime p must take a_p = n mod p.
// After the branch for p has been explored, a_p = n mod p is forbidden in the sibling branches (no cover is lost).
// Prune: the sum, over unassigned primes, of the largest intersection of an allowed class with U must be >= |U|.
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <algorithm>
typedef unsigned __int128 B;
int N, K; std::vector<int> P; std::vector<std::vector<B>> C; std::vector<std::vector<char>> ban; std::vector<int> a; long long nodos = 0;
static inline int pc(B x) { return __builtin_popcountll((unsigned long long)x) + __builtin_popcountll((unsigned long long)(x >> 64)); }
static inline int lo(B x) { unsigned long long l = (unsigned long long)x; return l ? __builtin_ctzll(l) : 64 + __builtin_ctzll((unsigned long long)(x >> 64)); }
bool dfs(B U) {
  nodos++;
  if (!U) return true;
  int u = pc(U), cap = 0;
  for (int i = 0; i < K && cap < u; i++) if (a[i] < 0) {
    int g = 0; for (int r = 0; r < P[i]; r++) if (!ban[i][r]) { int c = pc(U & C[i][r]); if (c > g) g = c; }
    cap += g;
  }
  if (cap < u) return false;
  int n = lo(U) + 1; std::vector<int> tocados;
  bool ok = false;
  for (int i = 0; i < K && !ok; i++) if (a[i] < 0) {
    int r = n % P[i]; if (ban[i][r]) continue;
    a[i] = r; ok = dfs(U & ~C[i][r]); if (ok) break; a[i] = -1;
    ban[i][r] = 1; tocados.push_back(i);
  }
  for (int i : tocados) ban[i][n % P[i]] = 0;
  return ok;
}
int main(int c, char** v) {
  N = atoi(v[1]); for (int i = 2; i < c; i++) P.push_back(atoi(v[i])); K = P.size();
  if (N > 127) return 2;
  C.resize(K); ban.resize(K); a.assign(K, -1);
  for (int i = 0; i < K; i++) { C[i].assign(P[i], 0); ban[i].assign(P[i], 0);
    for (int n = 1; n <= N; n++) C[i][n % P[i]] |= (B)1 << (n - 1); }
  B U = 0; for (int n = 1; n <= N; n++) U |= (B)1 << (n - 1);
  bool ok = dfs(U);
  if (ok) { printf("SI"); for (int i = 0; i < K; i++) printf(" %d", a[i] < 0 ? 0 : a[i]); printf(" nodos=%lld\n", nodos); }
  else printf("NO nodos=%lld\n", nodos);
}
