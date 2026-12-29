// Exact integer sums behind V for Baber, Z13 (retained reading of the circles only). Written apart from bilan_names.cpp.
// stdin: number of patterns, then "code t" (t = number of transpositions giving that pattern); first names; last names.
// stdout, one line per format and one for the whole list: readings, admissible readings, sum of t, distinct admissible strings, sum of t over them.
#include <algorithm>
#include <atomic>
#include <cstdint>
#include <iostream>
#include <string>
#include <thread>
#include <unordered_map>
#include <unordered_set>
#include <vector>
using namespace std;
typedef uint64_t u64;
const int N = 13;
unordered_map<u64, int> T;
unordered_set<u64> starts[N + 1];  // shapes of the first k letters of an admissible pattern

struct Shape {  // position of the first occurrence of each letter, 4 bits per position
  signed char first[26]; u64 code = 0; int len = 0;
  Shape() { fill(first, first + 26, -1); }
  void push(char ch) { signed char& f = first[ch - 'A']; if (f < 0) f = len; code |= u64(f + 1) << (4 * len++); }
};

int main() {
  ios::sync_with_stdio(false);
  int n; cin >> n;
  for (u64 c; n--;) { int t; cin >> c >> t; T[c] = t; for (int k = 0; k <= N; k++) starts[k].insert(c & ((u64(1) << (4 * k)) - 1)); }
  auto read = [] { int m; cin >> m; vector<string> v(m); for (auto& s : v) cin >> s; return v; };
  const vector<string> F = read(), L = read();
  vector<vector<string>> by(32); for (auto& l : L) by[min<size_t>(l.size(), 31)].push_back(l);
  vector<pair<u64, int>> all; u64 R = 0, A = 0, S = 0;
  auto report = [](const char* name, u64 r, u64 a, u64 s, vector<pair<u64, int>>& v) {
    sort(v.begin(), v.end()); v.erase(unique(v.begin(), v.end()), v.end());
    u64 d = 0; for (auto& p : v) d += p.second;
    cout << name << ' ' << r << ' ' << a << ' ' << s << ' ' << v.size() << ' ' << d << endl; };
  const char* names[4] = {"first+last", "first+middle+last", "first+initial+last", "initial+middle+last"};
  bool initial[26] = {}; for (auto& f : F) initial[f[0] - 'A'] = true;
  for (int fmt = 0; fmt < 4; fmt++) {
    vector<string> P;
    if (fmt == 0) P = F;
    if (fmt == 1) for (auto& f : F) for (auto& m : F) if (f.size() + m.size() < N) P.push_back(f + m);
    for (int c = 0; c < 26; c++) if (initial[c]) for (auto& f : F) {
      if (fmt == 2) P.push_back(f + char('A' + c));
      if (fmt == 3) P.push_back(char('A' + c) + f); }
    atomic<size_t> next(0); vector<thread> pool; vector<vector<pair<u64, int>>> found(4); vector<u64> r(4), s(4);
    for (int id = 0; id < 4; id++) pool.emplace_back([&, id] {
      for (size_t i; (i = next++) < P.size();) {
        const string& p = P[i]; if (p.size() >= N) continue;
        auto& B = by[N - p.size()]; r[id] += B.size();
        Shape a; for (char ch : p) a.push(ch);
        if (!starts[p.size()].count(a.code)) continue;
        for (auto& l : B) { Shape b = a; for (char ch : l) b.push(ch);
          auto it = T.find(b.code); if (it == T.end()) continue;
          u64 word = 0; for (char ch : p + l) word = word * 26 + (ch - 'A');
          found[id].push_back({word, it->second}); s[id] += it->second; } } });
    for (auto& t : pool) t.join();
    vector<pair<u64, int>> v; u64 rr = 0, ss = 0;
    for (int id = 0; id < 4; id++) { v.insert(v.end(), found[id].begin(), found[id].end()); rr += r[id]; ss += s[id]; }
    R += rr; A += v.size(); S += ss; all.insert(all.end(), v.begin(), v.end());
    report(names[fmt], rr, v.size(), ss, v);
  }
  report("all", R, A, S, all);
}
