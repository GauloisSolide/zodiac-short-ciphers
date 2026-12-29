// Scan name readings of 13 letters against sets of admissible patterns.
// stdin: P patterns "code v1..v5"; first names "NAME w"; last names "NAME w"; output: one line per format.
#include <bits/stdc++.h>
#include <thread>
using namespace std;
typedef unsigned long long u64;
const int N = 13, R = 5;
struct Name { string s; double w; };
struct Slot { u64 k; float v[R]; };
vector<Slot> tab; u64 mask_;
const Slot* find(u64 k) { u64 h = (k * 0x9E3779B97F4A7C15ULL) >> 20 & mask_;
  while (tab[h].k) { if (tab[h].k == k) return &tab[h]; h = (h + 1) & mask_; } return nullptr; }
struct Acc { double n = 0, w = 0, b0[R] = {}, adm[R] = {}, sum[R] = {}, wadm[R] = {}, wsum[R] = {};
  void add(const Acc& o) { n += o.n; w += o.w; for (int r = 0; r < R; r++) { b0[r] += o.b0[r]; adm[r] += o.adm[r]; sum[r] += o.sum[r]; wadm[r] += o.wadm[r]; wsum[r] += o.wsum[r]; } } };
struct Prefix { string s; double w; };
int profOf[R]; map<int, int> dummy;
u64 profkey[R];
int main() {
  int np; cin >> np; size_t cap = 1; while (cap < (size_t)np * 4 + 16) cap <<= 1; tab.assign(cap, Slot{0, {}}); mask_ = cap - 1;
  for (int r = 0; r < R; r++) cin >> profkey[r];
  for (int i = 0; i < np; i++) { Slot s; cin >> s.k; for (float& x : s.v) cin >> x; u64 h = (s.k * 0x9E3779B97F4A7C15ULL) >> 20 & mask_; while (tab[h].k) h = (h + 1) & mask_; tab[h] = s; }
  auto rd = [] { int n; cin >> n; vector<Name> v(n); for (auto& a : v) cin >> a.s >> a.w; return v; };
  vector<Name> F = rd(), L = rd(); vector<vector<Name>> byLen(20); for (auto& l : L) if (l.s.size() < 20) byLen[l.s.size()].push_back(l);
  double init[26] = {}; for (auto& f : F) init[f.s[0] - 'A'] += f.w;
  for (int fmt = 0; fmt < 4; fmt++) {
    vector<Prefix> P;
    if (fmt == 0) for (auto& f : F) P.push_back({f.s, f.w});
    if (fmt == 1) for (auto& f : F) for (auto& m : F) if (f.s.size() + m.s.size() < N) P.push_back({f.s + m.s, f.w * m.w});
    if (fmt == 2) for (auto& f : F) for (int c = 0; c < 26; c++) if (init[c] > 0) P.push_back({f.s + char('A' + c), f.w * init[c]});
    if (fmt == 3) for (int c = 0; c < 26; c++) if (init[c] > 0) for (auto& m : F) P.push_back({string(1, 'A' + c) + m.s, init[c] * m.w});
    vector<Acc> acc(4); atomic<size_t> next(0); vector<thread> T;
    for (int t = 0; t < 4; t++) T.emplace_back([&, t] { Acc a; size_t i;
      while ((i = next.fetch_add(64)) < P.size()) for (size_t p = i; p < min(P.size(), i + 64); p++) {
        int k = P[p].s.size(); if (k >= N) continue; auto& B = byLen[N - k];
        unsigned char first0[26], cnt0[26] = {}; memset(first0, 255, 26); u64 code0 = 0;
        for (int j = 0; j < k; j++) { int c = P[p].s[j] - 'A'; if (first0[c] == 255) first0[c] = j; cnt0[c]++; code0 |= (u64)(first0[c] + 1) << (4 * j); }
        for (auto& l : B) { unsigned char fi[26], cn[26]; memcpy(fi, first0, 26); memcpy(cn, cnt0, 26); u64 code = code0; int j = k;
          for (char ch : l.s) { int c = ch - 'A'; if (fi[c] == 255) fi[c] = j; cn[c]++; code |= (u64)(fi[c] + 1) << (4 * j); j++; }
          double w = P[p].w * l.w; a.n++; a.w += w; u64 pk = 0; for (int c = 0; c < 26; c++) if (cn[c]) pk += 1ULL << (4 * (cn[c] - 1));
          bool any = false; for (int r = 0; r < R; r++) if (pk == profkey[r]) { a.b0[r]++; any = true; }
          if (!any) continue; const Slot* s = find(code); if (!s) continue;
          for (int r = 0; r < R; r++) if (s->v[r] > 0) { a.adm[r]++; a.sum[r] += s->v[r]; a.wadm[r] += w; a.wsum[r] += w * s->v[r]; } } }
      acc[t] = a; });
    for (auto& t : T) t.join(); Acc s; for (auto& a : acc) s.add(a);
    printf("%d %.0f %.17g", fmt, s.n, s.w); for (int r = 0; r < R; r++) printf(" %.0f %.0f %.17g %.17g %.17g", s.b0[r], s.adm[r], s.sum[r], s.wadm[r], s.wsum[r]); puts(""); fflush(stdout);
  } }
