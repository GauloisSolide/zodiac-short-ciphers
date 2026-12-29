"""Baber and Foxon, Z32: family C with homophones, direct reading or enumerated paths, up to e errors.

Likelihood of section 6 with e errors (d uniform on 0..e, places and wrong letters uniform), K homophones
per letter (K uniform on a declared range) and a uniform transposition. All sums are exact.
Every repeated symbol of Z32 occurs exactly twice, which the closed forms below use.
"""
import math
from collections import Counter

import numpy as np

import bilan_common as b

b.check_frozen()
C = b.cipher("z32")
N, S32 = len(C), len(set(C))
PAIRS = [tuple(i for i, s in enumerate(C) if s == v) for v, m in Counter(C).items() if m > 1]
assert all(len(p) == 2 for p in PAIRS) and len(PAIRS) == N - S32
FREE = N - 2 * len(PAIRS)


def path(shift, corner, direction):
    """Row 2 shifted right by `shift` (cyclic, width 17); diagonal steps of 2 columns between the two rows."""
    cell = {(0, c): c for c in range(17)}
    cell.update({(1, (c + shift) % 17): 17 + c for c in range(15)})
    row, col = corner
    seq = []
    for step in range(34):
        p = cell.get(((row + step) % 2, (col + direction * 2 * step) % 17))
        if p is not None:
            seq.append(p)
    assert sorted(seq) == list(range(N))
    return tuple(seq)


IDENT = tuple(range(N))
PUBLISHED = path(2, (0, 0), 1)
WIDE = {IDENT} | {path(s, (r, c), d) for s in range(17) for r in (0, 1) for c in (0, 16) for d in (1, -1)}
assert PUBLISHED in WIDE
phr = b.rows(b.LISTS / "radians_inches_32.csv.gz")
narrow = {o: sorted({r["text"] for r in phr if r["setting"] == "narrow" and r["form"] == o}) for o in ("baber", "foxon")}
wide = sorted({r["text"] for r in phr if r["setting"] == "wide"})
places = sorted({r["text"] for r in b.rows(b.LISTS / "map_places.csv.gz") if int(r["length"]) == N})


def pairs_after(path_):
    where = {p: i for i, p in enumerate(path_)}
    return [(where[i], where[j]) for i, j in PAIRS]


def mat(texts):
    return np.array([[ord(ch) - 65 for ch in t] for t in texts], dtype=np.int64)


def conflicts(M, paths):
    return np.stack([sum((M[:, i] != M[:, j]).astype(int) for i, j in pairs_after(t)) for t in paths], 1)


def forest(edges):
    root = list(range(N))

    def find(i):
        while root[i] != i:
            i = root[i]
        return i
    for i, j in edges:
        i, j = find(i), find(j)
        if i == j:
            return False
        root[i] = j
    return True


def p_uniform_admissible(paths, e, rng):
    """P(a uniform random text is admissible), exact for few distinct pairs, otherwise simulated."""
    need = len(PAIRS) - e  # number of repeated pairs that must already agree
    if need <= 0:
        return 1.0, 0.0
    if len(paths) == 1:
        k = len(PAIRS)
        return sum(math.comb(k, a) * 25 ** (k - a) for a in range(need, k + 1)) / 26 ** k, 0.0
    edges = [tuple(sorted(e)) for t in paths for e in pairs_after(t)]
    if len(paths) == 2 and len(set(edges)) == len(edges) and forest(edges):  # agreements are then independent
        q = p_uniform_admissible(paths[:1], e, rng)[0]
        return 1 - (1 - q) ** 2, 0.0
    draws = 400000
    ok = 0
    for _ in range(8):
        ok += int((conflicts(rng.integers(0, 26, (draws // 8, N)), paths).min(1) <= e).sum())
    p = ok / draws
    return p, math.sqrt(p * (1 - p) / draws)


# --- likelihood ----------------------------------------------------------------------------
KS = {"uniform on 1..n": range(1, N + 1), "uniform on 1..5": range(1, 6)}
FALL = {K: np.array([math.perm(K, v) if v <= K else 0 for v in range(N + 1)], dtype=float) / 1.0 for K in range(1, N + 1)}


def total_with_changes(free, bcount, K, d):
    """Sum over d changed free positions (to any other letter) of prod_a (K)_{b'_a}. d is 0, 1 or 2."""
    f = FALL[K]
    base = math.prod(f[v] for v in bcount)
    if d == 0:
        return base
    # polynomial in removals (r) and labelled additions (s): coefficient table per letter
    table = np.zeros((d + 1, d + 1))
    table[0, 0] = 1.0
    for a in range(26):
        new = np.zeros_like(table)
        for r in range(min(d, free[a]) + 1):
            for s in range(d + 1):
                v = bcount[a] - r + s
                w = math.comb(free[a], r) * f[v] / math.factorial(s)
                if w:
                    new[r:, s:] += w * table[:d + 1 - r, :d + 1 - s]
        table = new
    unconstrained = table[d, d] * math.factorial(d)
    n = sum(free)
    if d == 1:
        return unconstrained - n * base
    one = total_with_changes(free, bcount, K, 1) + n * base
    return unconstrained - (n - 1) * one + math.comb(n, 2) * base


def lik_text(x, path_, e, Ks):
    """Mean over K of l(pattern | x) for one path, exact sum over the errors."""
    prs = pairs_after(path_)
    inpair = {i for p in prs for i in p}
    free = [0] * 26
    for i, v in enumerate(x):
        if i not in inpair:
            free[v] += 1
    bad = [(x[i], x[j]) for i, j in prs if x[i] != x[j]]
    good = [x[i] for i, j in prs if x[i] == x[j]]
    if len(bad) > e:
        return 0.0
    out = 0.0
    for K in Ks:
        def val(pair_letters, d):
            bc = list(free)
            for v in pair_letters:
                bc[v] += 1
            return total_with_changes(free, bc, K, d)
        tot = 0.0
        for d in range(e + 1):
            part = 0.0
            if len(bad) == 0:
                part += val(good, d)
                if d == 2:  # both places of one agreeing pair changed to the same new letter
                    for q in range(len(good)):
                        rest = good[:q] + good[q + 1:]
                        part += sum(val(rest + [v], 0) for v in range(26) if v != good[q])
            elif len(bad) == 1 and d >= 1:
                u, w = bad[0]
                part += val(good + [u], d - 1) + val(good + [w], d - 1)
                if d == 2:
                    part += sum(val(good + [v], 0) for v in range(26) if v not in (u, w))
            elif len(bad) == 2 and d == 2:
                part += sum(val(good + [u, w], 0) for u in bad[0] for w in bad[1])
            tot += part / (math.comb(N, d) * 25 ** d)
        out += tot / (e + 1) / float(K) ** N
    return out / len(Ks)


def lik(x, paths, e, Ks):
    return sum(lik_text(x, t, e, Ks) for t in paths) / len(paths)


def self_test():
    """Compare the closed form with a direct enumeration of one error, and a random check of two."""
    rng = np.random.default_rng(1)
    for text in ("TWELVEINCHESALONGTHETHREERADIANS", "ESTIMATEFOURRADIANANDTHREEINCHES"):
        x = [ord(ch) - 65 for ch in text]
        for t in (IDENT, PUBLISHED):
            prs, K = pairs_after(t), 6

            def direct(y):
                if any(y[i] != y[j] for i, j in prs):
                    return 0.0
                cnt = Counter(y)
                for i, _ in prs:
                    cnt[y[i]] -= 1
                return math.prod(FALL[K][v] for v in cnt.values()) / float(K) ** N
            tot = [direct(x), 0.0, 0.0]
            singles = [(i, v) for i in range(N) for v in range(26) if v != x[i]]
            for i, v in singles:
                y = list(x); y[i] = v
                tot[1] += direct(y)
            for a, (i, v) in enumerate(singles):
                for j, w in singles[a + 1:]:
                    if j != i:
                        y = list(x); y[i] = v; y[j] = w
                        tot[2] += direct(y)
            want = sum(tot[d] / (math.comb(N, d) * 25 ** d) for d in range(3)) / 3
            got = lik_text(x, t, 2, [K])
            assert abs(want - got) <= 1e-9 * max(want, got), (text, want, got)


self_test()
rng = np.random.default_rng(b.CFG["seed"])
union_narrow = sorted(set(narrow["baber"]) | set(narrow["foxon"]))
CLAIMS = {
    "baber": {"text": "ESTIMATEFOURRADIANANDTHREEINCHES", "e": 0,
              "narrow": ([IDENT], narrow["baber"]), "wide": ([IDENT], wide)},
    "foxon": {"text": "TWELVEINCHESALONGTHETHREERADIANS", "e": 2,
              "narrow": ([IDENT, PUBLISHED], narrow["foxon"]), "wide": (sorted(WIDE), sorted(set(wide) | set(places)))}}
out = {"claims": {}}
for who, c in CLAIMS.items():
    res = out["claims"][who] = {}
    for setting in ("narrow", "wide"):
        paths, X = c[setting]
        conf = conflicts(mat(X), paths)
        ok = conf.min(1) <= c["e"]
        p, se = p_uniform_admissible(paths, c["e"], rng)
        # letters of each text permuted at random: chance prediction that keeps the letter counts
        M = mat(X)
        reps = max(1, 20000 // len(M))
        shuffled = [int((conflicts(rng.permuted(M, axis=1), paths).min(1) <= c["e"]).sum()) for _ in range(max(reps, 5))]
        # random reorderings of the cipher = random placement of the repeated pairs
        found = 0
        draws = 2000
        for _ in range(draws):
            perm = rng.permutation(N)
            sub = np.stack([sum((M[:, perm[i]] != M[:, perm[j]]).astype(np.int8) for i, j in pairs_after(t))
                            for t in (paths if len(paths) < 5 else [paths[k] for k in rng.choice(len(paths), 5, False)])], 1)
            found += bool((sub.min(1) <= c["e"]).any())
        res[setting] = {"transpositions": len(paths), "texts": len(X), "admissible": int(ok.sum()),
                        "P_uniform_text_admissible": p, "P_standard_error": se,
                        "Lambda_bits": N * math.log2(26) + math.log2(p), "expected_uniform": len(X) * p,
                        "balance_bits": -math.log2(len(X) * p), "expected_shuffled_letters": float(np.mean(shuffled)),
                        "shuffle_rate": found / draws, "shuffle_rate_note": "wide: 5 paths drawn per trial, so a lower bound" if len(paths) >= 5 else "all paths",
                        "target_admissible": bool(ok[X.index(c["text"])])}
        if setting == "narrow":
            res[setting]["admissible_texts"] = [X[i] for i in np.flatnonzero(ok)]

# V inside each author's own narrow model, and all named solutions under the common model on the union of lists
out["V_own_model"], out["common_model"] = {}, {}
SOL = {"baber": CLAIMS["baber"]["text"], "gray": "ESTIMATEFOURRADIANSANDFIVEINCHES", "foxon": CLAIMS["foxon"]["text"],
       "foxon_second": "THREERADIANSANDTWELVEINCHESALONG"}
num = lambda t: [ord(ch) - 65 for ch in t]
for kname, Ks in KS.items():
    for who, c in CLAIMS.items():
        paths, X = c["narrow"]
        L = {t: lik(num(t), paths, c["e"], Ks) for t in X}
        Z = sum(L.values())
        out["V_own_model"].setdefault(kname, {})[who] = {
            "likelihood": L[c["text"]], "Z_uniform_prior": Z / len(X), "V": L[c["text"]] / Z,
            "best_text": max(L, key=L.get), "best_V": max(L.values()) / Z}
    L = {t: lik(num(t), [IDENT, PUBLISHED], 2, Ks) for t in union_narrow}
    Z = sum(L.values())
    ref = L[SOL["baber"]]
    out["common_model"][kname] = {"texts": len(union_narrow), "admissible": sum(v > 0 for v in L.values()),
                                  "Z_uniform_prior": Z / len(union_narrow),
                                  "V": {n: L[t] / Z for n, t in SOL.items()},
                                  "ratio_to_baber": {n: L[t] / ref for n, t in SOL.items()}}
# wide setting: likelihood on a random sample of the list, always with the claimed text
Ks = KS["uniform on 1..n"]
sample = 60
out["V_own_model_wide_estimate"] = {}
for who, c in CLAIMS.items():
    paths, X = c["wide"]
    if who == "baber":
        M = mat(X)
        adm = [X[i] for i in np.flatnonzero(conflicts(M, paths).min(1) == 0)]
        pick, scale, pp = [adm[i] for i in rng.choice(len(adm), min(sample * 10, len(adm)), False)], len(adm), paths
        w = [lik(num(t), pp, 0, Ks) for t in pick]
        tgt = lik(num(c["text"]), pp, 0, Ks)
    else:
        w = []
        for i in rng.choice(len(X), sample, False):  # one random path per sampled text: unbiased for Z
            w.append(np.mean([lik_text(num(X[i]), paths[k], 2, [int(rng.integers(1, N + 1))]) for k in rng.choice(len(paths), 60)]))
        scale = len(X)
        tgt = lik(num(c["text"]), paths, 2, Ks[::1])
    Z = float(np.mean(w)) * scale
    out["V_own_model_wide_estimate"][who] = {"V": tgt / Z, "relative_standard_error": 0.0 if len(w) == scale else float(np.std(w) / np.sqrt(len(w)) / np.mean(w)),
                                             "Z_uniform_prior": Z / len(X), "likelihood": tgt, "sampled": len(w)}
ladder = []
for step, paths, e in (("direct reading", [IDENT], 0), ("+ published path", [IDENT, PUBLISHED], 0), ("+ one error", [IDENT, PUBLISHED], 1),
                       ("+ two errors (narrow)", [IDENT, PUBLISHED], 2), ("+ 137 paths (wide)", sorted(WIDE), 2)):
    p, se = p_uniform_admissible(paths, e, rng)
    ladder.append({"step": step, "Lambda_bits": N * math.log2(26) + math.log2(p), "P_uniform_text_admissible": p, "se": se})
out["foxon_steps_opened_in_turn"] = ladder
out["cipher"] = {"n": N, "s": S32, "repeated_pairs_1based": [[i + 1, j + 1] for i, j in PAIRS]}
b.save("z32_phrases", out)
import json
print(json.dumps(out, default=float))
