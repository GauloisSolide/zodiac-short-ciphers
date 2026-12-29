// Ziraoui, Z32: coordinate windows and anagrams of the remaining letters (definitions.md, sections 12-13).
// usage: z32 words.txt theta near.bin map.txt mode rows.bin variants lines_out
// rows.bin: 32 bytes per variant row, letter rank 1..26 or 0 when the symbol is not in the key.
// mode n/w = chance rate (one 0/1 per key); N/W = full enumeration on one key; near.bin holds 6001 x 6001 cells.
#include <bits/stdc++.h>
#include <thread>
using namespace std;
struct W { string s; double sc; array<signed char, 26> c; };
vector<W> words; double theta; vector<unsigned char> nearCell; double A[2][3], FR[4];
const string PIV = "JQXZKVWFBYGPMHCULDORNTSIAE";
typedef array<signed char, 26> Cnt;
long long capped = 0;
struct Finder {
  vector<const W*> fit[26]; double best; double need; long long nodes, cap; bool all; Cnt r;
  long long sets = 0; double ordered = 0; vector<pair<double, string>> list; vector<const W*> stack_;
  bool go(int left, double sc) {
    if (left == 0) { if (sc < need) return false; if (!all) return true; sets++; map<string, int> m; for (auto w : stack_) m[w->s]++; double o = 1; for (size_t i = 2; i <= stack_.size(); i++) o *= i; for (auto& e : m) for (int i = 2; i <= e.second; i++) o /= i; ordered += o; string t; for (auto& e : m) for (int i = 0; i < e.second; i++) t += e.first + " "; if (list.size() < 5000000) list.push_back({sc, t}); return false; }
    if (sc + left * best < need || ++nodes > cap) return false;
    int p = -1; for (char ch : PIV) if (r[ch - 'A'] > 0) { p = ch - 'A'; break; }
    for (auto w : fit[p]) { if ((int)w->s.size() > left) continue; bool ok = true; for (char ch : w->s) if (r[ch - 'A'] < w->c[ch - 'A']) { ok = false; break; } if (!ok) continue;
      for (char ch : w->s) r[ch - 'A']--; stack_.push_back(w); bool f = go(left - w->s.size(), sc + w->sc); stack_.pop_back(); for (char ch : w->s) r[ch - 'A']++; if (f) return true; if (nodes > cap) return false; }
    return false; }
  bool run(const Cnt& c, double needPerLetter, bool every, long long limit) {
    r = c; all = every; nodes = 0; cap = limit; best = -99; int n = 0; for (int i = 0; i < 26; i++) { fit[i].clear(); n += c[i]; } need = needPerLetter * n - 1e-6; sets = 0; ordered = 0; list.clear();
    for (auto& w : words) { if ((int)w.s.size() > n) continue; bool ok = true; for (char ch : w.s) if (w.c[ch - 'A'] > c[ch - 'A']) { ok = false; break; } if (!ok) continue; best = max(best, w.sc / w.s.size()); for (char ch : PIV) if (w.c[ch - 'A']) { fit[ch - 'A'].push_back(&w); } }
    if (n == 0) return false; for (auto& f : fit) sort(f.begin(), f.end(), [](const W* a, const W* b) { return a->sc / a->s.size() > b->sc / b->s.size(); });
    // keep a word only under its first pivot letter: any solution uses it when that letter is the pivot
    return go(n, 0); }
};
vector<string> forms(bool wide) { set<string> o; for (string ns : wide ? vector<string>{"NORTH", "SOUTH"} : vector<string>{"NORTH"}) for (string ew : wide ? vector<string>{"WEST", "EAST"} : vector<string>{"WEST"}) { string t = ns + ew; o.insert(t); for (size_t i = 0; i < t.size(); i++) { string u = t; u.erase(i, 1); o.insert((i < 5 ? u.substr(0, 4) + "|" + u.substr(4) : u.substr(0, 5) + "|" + u.substr(5))); } } vector<string> v; for (auto& s : o) v.push_back(s); return v; }
vector<string> FN, FWv;
bool sub(const Cnt& c, const string& f, Cnt& o) { o = c; for (char ch : f) if (ch != '|' && --o[ch - 'A'] < 0) return false; return true; }
bool phrase(const Cnt& c, bool wide, Finder& F, map<Cnt, bool>& memo) { auto it = memo.find(c); if (it != memo.end()) return it->second; bool ok = false; Cnt o; set<Cnt> done; for (auto& f : wide ? FWv : FN) if (sub(c, f, o) && done.insert(o).second) { if (F.run(o, theta, false, 3000000)) { ok = true; break; } if (F.nodes > F.cap) capped++; } if (memo.size() > 200000) memo.clear(); return memo[c] = ok; }
int digit(int rank, int rule) { return rule == 0 ? rank % 10 : rule == 1 ? (27 - rank) % 10 : (rank - 1) % 9 + 1; }
bool gmGate(double la, double lo) { return la >= 41 && la <= 47 && lo >= 57 && lo <= 63; }
bool onMap(double la, double lo) { double b[3] = {1, 122 - lo, la - 37.7}, p[2]; for (int i = 0; i < 2; i++) p[i] = A[i][0] * b[0] + A[i][1] * b[1] + A[i][2] * b[2]; return p[0] >= FR[0] && p[0] <= FR[2] && p[1] >= FR[1] && p[1] <= FR[3]; }
double num(const int* d, int n, int dec) { double v = 0; for (int i = 0; i < n; i++) v = v * 10 + d[i]; return v / pow(10, dec); }
struct Hit { string coord; Cnt rest; int lat, lon; bool nearSchool; };
// visit all options of one key; cb returns true to stop
// flags: 1 unresolved symbols as any digit, 2 three digit rules, 4 windows of 6, 8 or 10, 8 any place and map frame, 16 all compass words
int FL = 0;
template <class F> bool options(const unsigned char* rows, int variants, bool, bool gated, F cb) {
  const bool wide = FL & 8;
  for (int v = 0; v < variants; v++) { const unsigned char* L = rows + 32 * v;
    for (int mode = 0; mode < (FL & 1 ? 2 : 1); mode++) { vector<int> seq; for (int i = 0; i < 32; i++) if (mode || L[i]) seq.push_back(L[i]);
      Cnt total{}; for (int i = 0; i < 32; i++) if (L[i]) total[L[i] - 1]++;
      for (int rule = 0; rule < (FL & 2 ? 3 : 1); rule++) for (int w = FL & 4 ? 6 : 10; w <= 10; w += 2) for (int st = 0; st + w <= (int)seq.size(); st++) {
        vector<int> wild; for (int i = 0; i < w; i++) if (!seq[st + i]) wild.push_back(i); if (mode && wild.empty()) continue;
        int combos = 1; for (size_t i = 0; i < wild.size(); i++) combos *= 10; Cnt rest = total; int d0[10]; for (int i = 0; i < w; i++) { int r = seq[st + i]; if (r) { rest[r - 1]--; d0[i] = digit(r, rule); } }
        for (int cb_ = 0; cb_ < combos; cb_++) { int x = cb_; for (int i : wild) { d0[i] = x % 10; x /= 10; }
          for (int dir = 0; dir < 2; dir++) { int d[10]; for (int i = 0; i < w; i++) d[i] = dir ? d0[w - 1 - i] : d0[i];
            for (int ord = 0; ord < 2; ord++) { int h = w / 2; const int *la = ord ? d + h : d, *lo = ord ? d : d + h; double a = num(la, h, h - 2), o2 = num(lo, h, h - 2), o3 = num(lo, h, h - 3);
              Hit H; H.rest = rest; H.nearSchool = false; H.lat = H.lon = 0; bool g = gmGate(a, o2); bool m = wide && onMap(a, o3);
              if (gated && !g && !m) continue; if (g && w == 10) { H.lat = (int)lround(a * 1000); H.lon = (int)lround(o2 * 1000); H.nearSchool = nearCell[(size_t)(H.lat - 41000) * 6001 + (H.lon - 57000)]; }
              string c; for (int i = 0; i < h; i++) c += char('0' + la[i]); c += ' '; for (int i = 0; i < h; i++) c += char('0' + lo[i]);
              if (!gated) { H.coord = c + " ?"; if (cb(H)) return true; continue; }
              if (g) { H.coord = c + " gm"; if (cb(H)) return true; } if (m) { H.coord = c + " geo"; if (cb(H)) return true; } } } } } } }
  return false; }
int main(int argc, char** argv) {
  { ifstream f(argv[1]); W w; while (f >> w.s >> w.sc) { w.c.fill(0); for (char ch : w.s) w.c[ch - 'A']++; words.push_back(w); } } theta = atof(argv[2]);
  { ifstream f(argv[3], ios::binary); nearCell.assign(istreambuf_iterator<char>(f), {}); } { ifstream f(argv[4]); for (auto& r : A) for (double& x : r) f >> x; for (double& x : FR) f >> x; }
  char mode = argv[5][0]; vector<unsigned char> R; { ifstream f(argv[6], ios::binary); R.assign(istreambuf_iterator<char>(f), {}); } int V = atoi(argv[7]); FN = forms(false); FWv = forms(true); bool wide = mode == 'w' || mode == 'W'; FL = argc > 9 ? atoi(argv[9]) : wide ? 31 : 0; const bool allWords = FL & 16, anyPlace = FL & 8; size_t stride = 32 * V, K = R.size() / stride; ofstream out(argv[8]); out << setprecision(12);
  if (mode == 'n' || mode == 'w') { string res(K, '0'); atomic<size_t> nx(0); vector<thread> T; vector<array<long long, 2>> st(4); for (int t = 0; t < 4; t++) T.emplace_back([&, t] { Finder F; map<Cnt, bool> memo; long long gate = 0, sch = 0; size_t i; while ((i = nx++) < K) { bool g = false, s = false; bool ok = options(&R[i * stride], V, wide, true, [&](Hit& h) { g = true; if (!anyPlace && !h.nearSchool) return false; s = true; return phrase(h.rest, allWords, F, memo); }); gate += g; sch += s; if (ok) res[i] = '1'; } st[t] = {gate, sch}; }); for (auto& t : T) t.join(); out << res << "\n"; long long g = 0, s = 0; for (auto& x : st) { g += x[0]; s += x[1]; } printf("%zu %lld %lld %lld\n", K, g, s, capped); return 0; }
  // enumeration: distinct (coordinates, remaining letters)
  for (int gated = 1; gated >= (mode == 'D' ? 1 : 0); gated--) { set<pair<string, Cnt>> D; map<pair<string, Cnt>, bool> nearS; options(&R[0], V, wide, gated, [&](Hit& h) { D.insert({h.coord, h.rest}); if (h.nearSchool) nearS[{h.coord, h.rest}] = true; return false; });
    map<string, Cnt> dummy; map<string, long long> agg; for (auto& d : D) { string s; for (int i = 0; i < 26; i++) s += string(d.second[i], 'A' + i); if (gated) out << "D " << d.first << " " << s << " " << nearS.count(d) << "\n"; else agg[(to_string(d.first.find(' ')) + " ") + s]++; } for (auto& a : agg) out << "U " << a.first << " " << a.second << "\n";
    if (gated && mode != 'D') { map<Cnt, int> done; for (auto& d : D) { if (done.count(d.second)) continue; done[d.second] = 1; string s; for (int i = 0; i < 26; i++) s += string(d.second[i], 'A' + i); Finder F; Cnt o; for (auto& f : wide ? FWv : FN) if (sub(d.second, f, o)) { F.run(o, wide ? theta : -99, true, wide ? 4000000 : 4000000000LL); out << "P " << s << " " << f << " " << F.sets << " " << F.ordered << " " << (F.nodes > F.cap) << "\n"; if (!wide) for (auto& l : F.list) out << "L " << s << " " << f << " " << l.first << " " << l.second << "\n"; else if (F.list.size()) { auto b = max_element(F.list.begin(), F.list.end()); out << "B " << s << " " << f << " " << b->first << " " << b->second << "\n"; } } } } }
}
