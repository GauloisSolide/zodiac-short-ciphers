"""Shared functions for the Z13 counts: corpus, key models, predictions, intervals.

Key models (decryption is a function symbol -> letter in all of them):
  A0  direct reading, no homophones : letters are equal exactly where symbols are equal
  A1  direct reading, homophones    : equal symbols give equal letters; two symbols may share a letter
  B0  free transposition, no homophones : rule A0 up to an arbitrary permutation of the 13 positions
  B1  free transposition, homophones    : rule A1 up to an arbitrary permutation of the 13 positions
Labels follow definitions/definitions.md. The register's "model A" is A1 and its "model B" is B0.
"""
import csv, hashlib, json, math, tarfile, urllib.request
from collections import Counter
from functools import lru_cache
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "results" / "z13_counts"
CFG = json.loads((Path(__file__).resolve().parent / "z13_config.json").read_text())


def read_symbols(split=()):
    """Positions (0-based) of each symbol, from the transcription; `split` relabels doubtful positions."""
    with open(ROOT / CFG["z13"]["transcription"], newline="", encoding="utf-8") as fh:
        ids = [r["symbol_id"] for r in sorted(csv.DictReader(fh), key=lambda r: int(r["pos"]))]
    for t, group in enumerate(split):
        for p in group:
            ids[p - 1] = "ALT%d" % t
    groups = {}
    for p, x in enumerate(ids):
        groups.setdefault(x, []).append(p)
    return sorted(groups.values(), key=lambda g: (len(g) == 1, len(g), g))


SYMBOLS = read_symbols()
N = sum(map(len, SYMBOLS))
CLASSES = [g for g in SYMBOLS if len(g) > 1]
PROFILE = tuple(sorted((len(c) for c in SYMBOLS), reverse=True))
# Independent equalities, as (reference position, other position)
EQUALITIES = [(c[0], p) for c in CLASSES for p in c[1:]]
CELLS = ["A0", "A1", "B0", "B1"]


# ---------- corpus ----------
def load_names():
    """Return (first, last): lists of (name, census frequency), in rank order."""
    c = CFG["names_package"]
    path = ROOT / c["local"]
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        print("Downloading", c["url"])
        path.write_bytes(urllib.request.urlopen(c["url"]).read())
    if hashlib.sha256(path.read_bytes()).hexdigest() != c["sha256"]:
        raise SystemExit("Checksum mismatch for " + str(path))
    out = []
    with tarfile.open(path) as tar:
        for key in ("first", "last"):
            rows = [l.split() for l in tar.extractfile(c[key]).read().decode("ascii").splitlines()]
            names = [(r[0], float(r[1])) for r in rows]
            assert len({n for n, _ in names}) == len(names)
            assert all(n.isalpha() and n.isupper() for n, _ in names)
            out.append(names)
    return out


def by_length(names):
    """length -> (indices, letter matrix)"""
    groups = {}
    for i, n in enumerate(names):
        groups.setdefault(len(n), []).append(i)
    return {k: (np.array(v), np.array([[ord(ch) - 65 for ch in names[i]] for i in v], dtype=np.int64))
            for k, v in groups.items()}


def splits(F, L, total=N):
    return [k for k in sorted(F) if total - k in L]


def n_pairs(F, L):
    return sum(len(F[k][0]) * len(L[N - k][0]) for k in splits(F, L))


# ---------- admissible profiles under transposition ----------
def coarsenings(parts):
    """All profiles obtained by letting several symbols share a letter."""
    seen, todo = {parts}, [parts]
    while todo:
        p = todo.pop()
        for i in range(len(p)):
            for j in range(i):
                q = tuple(sorted([x for t, x in enumerate(p) if t not in (i, j)] + [p[i] + p[j]], reverse=True))
                if q not in seen:
                    seen.add(q)
                    todo.append(q)
    return seen


COARSE = coarsenings(PROFILE)
# A profile is coded as a sum of weights, one per letter; injective because at most N letters occur
W = np.array([0] + [(N + 1) ** (m - 1) for m in range(1, N + 1)], dtype=np.int64)


def code(profile):
    return int(sum(W[m] for m in profile))


CODE_INJ = code(PROFILE)
CODES_HOM = np.array(sorted(code(p) for p in COARSE), dtype=np.int64)


def shuffle_rates(profile):
    """P(A0) and P(A1) for a uniformly random arrangement of letters with this multiplicity profile."""
    ways = Counter({tuple(profile): 1})
    for m in PROFILE:  # deal each symbol out to a letter with enough copies left
        new = Counter()
        for left, w in ways.items():
            for i, r in enumerate(left):
                if r >= m:
                    new[left[:i] + (r - m,) + left[i + 1:]] += w
        ways = new
    arrangements = math.factorial(N) / math.prod(math.factorial(m) for m in profile)
    p1 = ways[(0,) * len(profile)] / arrangements
    return (p1 if tuple(profile) == PROFILE else 0.0), p1


def string_codes(F, L, k):
    """Base-26 integers of the first and last names of split k; a pair's string is their sum."""
    num = lambda M: (M * 26 ** np.arange(M.shape[1] - 1, -1, -1, dtype=np.int64)).sum(1)
    return num(F[k][1]) * 26 ** (N - k), num(L[N - k][1])


def n_strings(F, L):
    """Number of distinct strings among all pairs."""
    parts = []
    for k in splits(F, L):
        a, b = string_codes(F, L, k)
        parts.append((a[:, None] + b[None, :]).ravel())
    return len(np.unique(np.concatenate(parts)))


def letter_counts(M):
    C = np.zeros((len(M), 26), dtype=np.int64)
    for j in range(M.shape[1]):
        C[np.arange(len(M)), M[:, j]] += 1
    return C


# ---------- exact counts ----------
def admissible_pairs(F, L):
    """Exhaustive test. Return cell -> (first, last) indices of admissible pairs, and B1 profile codes."""
    hit = {c: ([], []) for c in CELLS}
    codes_b1 = Counter()
    for k in splits(F, L):
        fi, FM = F[k]
        li, LM = L[N - k]
        FC, LC = letter_counts(FM), letter_counts(LM)
        for a in range(len(fi)):
            codes = W[LC + FC[a]].sum(1)
            t_inj = codes == CODE_INJ
            t_hom = np.isin(codes, CODES_HOM)
            codes_b1.update(dict(zip(*(x.tolist() for x in np.unique(codes[t_hom], return_counts=True)))))
            get = lambda p: FM[a, p] if p < k else LM[:, p - k]
            d_hom = np.ones(len(li), dtype=bool)
            for p, q in EQUALITIES:
                d_hom &= get(p) == get(q)
            # A0: equalities hold and there are as many letters as symbols
            d_inj = d_hom & (((LC + FC[a]) > 0).sum(1) == len(SYMBOLS))
            for c, m in zip(CELLS, (d_inj, d_hom, t_inj, t_hom)):
                ix = np.flatnonzero(m)
                hit[c][0].append(np.full(len(ix), fi[a]))
                hit[c][1].append(li[ix])
    return {c: (np.concatenate(v[0]), np.concatenate(v[1])) for c, v in hit.items()}, codes_b1


def variant_counts(F, L, symbols):
    """The four counts for another reading of the cipher (same rules, other symbol classes)."""
    prof = tuple(sorted(map(len, symbols), reverse=True))
    inj, hom = code(prof), np.array(sorted(code(p) for p in coarsenings(prof)), dtype=np.int64)
    out = dict.fromkeys(CELLS, 0)
    for k in splits(F, L):
        FM, LM = F[k][1], L[N - k][1]
        FC, LC = letter_counts(FM), letter_counts(LM)
        for a in range(len(FM)):
            codes = W[LC + FC[a]].sum(1)
            get = lambda p: FM[a, p] if p < k else LM[:, p - k]
            direct = np.ones(len(LM), dtype=bool)
            for g in symbols:
                for q in g[1:]:
                    direct &= get(g[0]) == get(q)
            b0 = codes == inj
            out["A0"] += int((direct & b0).sum())  # A0 is the intersection of A1 and B0
            out["A1"] += int(direct.sum())
            out["B0"] += int(b0.sum())
            out["B1"] += int(np.isin(codes, hom).sum())
    return out


def join_count(FM, LM, equalities):
    """Pairs meeting position equalities, by a join on shared letters (independent of the scan above)."""
    k = FM.shape[1]
    parent = list(range(N))
    def root(x):
        while parent[x] != x:
            x = parent[x]
        return x
    for p, q in equalities:
        parent[root(q)] = root(p)
    groups = {}
    for p in range(N):
        groups.setdefault(root(p), []).append(p)
    okF, okL = np.ones(len(FM), bool), np.ones(len(LM), bool)
    keyF, keyL, size = np.zeros(len(FM), np.int64), np.zeros(len(LM), np.int64), 1
    for g in groups.values():
        a, b = [p for p in g if p < k], [p - k for p in g if p >= k]
        for p in a[1:]:
            okF &= FM[:, p] == FM[:, a[0]]
        for p in b[1:]:
            okL &= LM[:, p] == LM[:, b[0]]
        if a and b:
            keyF, keyL, size = keyF * 26 + FM[:, a[0]], keyL * 26 + LM[:, b[0]], size * 26
    kf, cf = np.unique(keyF[okF], return_counts=True)
    kl, cl = np.unique(keyL[okL], return_counts=True)
    _, i, j = np.intersect1d(kf, kl, return_indices=True)
    return int((cf[i] * cl[j]).sum())


def join_total(F, L, equalities=EQUALITIES):
    return sum(join_count(F[k][1], L[N - k][1], equalities) for k in splits(F, L))


# ---------- predictions ----------
def freq(M):
    """Position-by-letter relative frequencies of a letter matrix."""
    return np.stack([np.bincount(M[:, j], minlength=26) for j in range(M.shape[1])]) / len(M)


def positional(F, L):
    """Per split: (number of pairs, 13 x 26 table), names counted once each."""
    return {k: (len(F[k][0]) * len(L[N - k][0]), np.vstack([freq(F[k][1]), freq(L[N - k][1])]))
            for k in splits(F, L)}


def p_direct(P, injective):
    """Exact probability of a direct reading when positions are independent with table P."""
    S = np.stack([np.prod(P[c], axis=0) for c in SYMBOLS])
    if not injective:
        return float(np.prod(S.sum(1)))
    # Sum over injective symbol -> letter maps: dynamic programme over letters, state = symbols placed
    dp = np.zeros(1 << len(S))
    dp[0] = 1.0
    for l in range(26):
        new = dp.copy()
        for s in range(len(S)):
            masks = np.array([m for m in range(len(dp)) if not m >> s & 1])
            new[masks | (1 << s)] += dp[masks] * S[s, l]
        dp = new
    return float(dp[-1])


def p_transposition_iid(q, profiles):
    """Exact probability that N iid letters with frequencies q have a profile in `profiles`."""
    state = {(): 1.0}
    for l in range(26):
        new = Counter()
        for prof, w in state.items():
            left = N - sum(prof)
            for m in range(left + 1):
                new[tuple(sorted(prof + ((m,) if m else ()), reverse=True))] += w * float(q[l]) ** m / math.factorial(m)
        state = new
    return math.factorial(N) * sum(state.get(p, 0.0) for p in profiles)


def mc_transposition(tables, draws, rng):
    """Monte Carlo probabilities (and standard errors) of the two transposition cells, positional model."""
    total = sum(n for n, _ in tables.values())
    per = rng.multinomial(draws, [n / total for n, _ in tables.values()])
    hits = np.zeros(2)
    for m, (_, P) in zip(per, tables.values()):
        for start in range(0, m, 200000):
            b = min(200000, m - start)
            X = np.stack([rng.choice(26, size=b, p=P[j]) for j in range(N)], axis=1)
            codes = W[letter_counts(X)].sum(1)
            hits += [(codes == CODE_INJ).sum(), np.isin(codes, CODES_HOM).sum()]
    p = hits / draws
    return p, np.sqrt(p * (1 - p) / draws)


# ---------- uncertainty ----------
def poisson_cdf(k, lam):
    return math.fsum(math.exp(-lam + i * math.log(lam) - math.lgamma(i + 1)) for i in range(k + 1)) if lam > 0 else 1.0


def _bisect(f, lo, hi):
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) > 0 else (lo, mid)
    return (lo + hi) / 2


def garwood(k, conf):
    """Exact Poisson interval for the mean behind a small count k (two-sided; k = 0 gives lower bound 0)."""
    a = (1 - conf) / 2
    hi_max = 10 * k + 50
    lower = 0.0 if k == 0 else _bisect(lambda m: a - (1 - poisson_cdf(k - 1, m)), 0, hi_max)
    return lower, _bisect(lambda m: poisson_cdf(k, m) - a, 0, hi_max)
