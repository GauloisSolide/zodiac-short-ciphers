"""Adversarial checks: key numbers recomputed by separate, simpler code. Any mismatch stops the script."""
import json
import math
import random
from collections import Counter
from itertools import permutations
from multiprocessing import Pool

import numpy as np

import bilan_common as b

b.need_full_lists()
b.check_frozen()
load = lambda n: json.loads((b.OUT / (n + ".json")).read_text(encoding="utf-8"))
rng, log = random.Random(5), {}
A = "ABCDEFGHIJKLMNOPQRSTUVWXYZ_"


def close(name, got, want, se):
    log[name] = {"independent": got, "script": want, "standard_error": se}
    assert abs(got - want) <= 3 * se + 1e-12, (name, got, want, se)


# 1. Baber, Z13: draw random pairs of 13 letters, test all column orders by brute force
import tarfile
with tarfile.open(b.ROOT / "data" / "raw" / "names-0.3.0.tar.gz") as tar:
    F, L = ([l.split()[0] for l in tar.extractfile("names-0.3.0/names/" + p).read().decode().splitlines()]
            for p in ("dist.male.first", "dist.all.last"))
by = {}
for n in L:
    by.setdefault(len(n), []).append(n)
c13 = b.cipher("z13")
grid = [c13[:6] + [None], c13[6:][::-1]]


def fits(name):
    for order in permutations(range(7)):
        seq = [grid[r][k] for r in (0, 1) for k in order]
        seq = [s for s in seq if s]
        m, inv = {}, {}
        if all(m.setdefault(s, ch) == ch and inv.setdefault(ch, s) == s for s, ch in zip(seq, name)):
            return True
    return False


assert fits("MARVINMERRILL")
cell = load("baber_z13")["settings"]["narrow"]["identical"]
weights = [len(by.get(13 - len(f), [])) for f in F]
assert sum(weights) == cell["readings_in_list"]
profile = sorted(Counter(c13).values())
N_PAIRS = 300000


def baber_part(seed):
    r, count = random.Random(seed), 0
    for f in r.choices(F, weights, k=N_PAIRS // 30):
        name = f + r.choice(by[13 - len(f)])
        count += sorted(Counter(name).values()) == profile and fits(name)
    return count


# 2. Ziraoui, Z13: chance rate and results with plain loops
key = {k: b.key(k) for k in ("z340", "z408")}
rank = lambda l: ord(l) - 64
short = {s: set(b.short_names(s)) for s in ("narrow", "wide")}


def draw(k):
    v = list(key[k].values())
    rng.shuffle(v)
    return dict(zip(key[k], v))


def narrow13(k):
    out = set()
    for hook in (1, 6):
        d = [4 if s == "CIRC8" else hook if s == "HOOK_T" else rank(k[s]) % 10 for s in c13]
        g = [abs(x - y) for x, y in zip(d, d[1:])]
        if len(set(g)) == 3:
            for o in permutations(sorted(set(g))):
                t = [o.index(v) for v in g]
                w = [t[i:i + 3] for i in range(0, 12, 3)]
                word = lambda gs: "".join(A[9 * x + 3 * y + z] for x, y, z in gs)
                r = word(w)
                out |= {r, r[:3], r[:3] + word([[2] + w[3][1:]])}
                if min(w[3]):
                    out.add(r[:3] + word([[v - 1 for v in w[3]]]))
    return {x.rstrip("_") for x in out}


z = load("ziraoui_z13")["settings"]
assert sorted(narrow13(key["z340"]) & short["narrow"]) == z["narrow"]["admissible_names"]
KEYFILE, NAMES340 = dict(np.load(b.TMP / "bilan_keys.npz")), list(key["z340"])  # read in full before the workers start
Z32FLAGS = dict(np.load(b.TMP / "bilan_flags_z32.npz"))
ORDER = {"z340": NAMES340, "z408": list(key["z408"])}


def stored(k, i, bank={}):
    if k not in bank:
        bank[k] = KEYFILE[k]
    return dict(zip(ORDER[k], (chr(64 + v) for v in bank[k][i])))


def same_narrow(r):
    return [i for i in range(*r) if narrow13(stored("z340", i)) & short["narrow"]]


def new_narrow(seed):
    r, v0, count = random.Random(seed), list(key["z340"].values()), 0
    for _ in range(NEW_KEYS):
        v = v0[:]
        r.shuffle(v)
        count += bool(narrow13(dict(zip(NAMES340, v))) & short["narrow"])
    return count


NEW_KEYS = 100000
rules = (lambda r: r % 10, lambda r: (27 - r) % 10, lambda r: r if r < 10 else sum(map(int, str(r))) % 9 or 9)
near4 = {w for w in short["wide"]}
RELAXED = set()
for w_ in near4:
    full_ = w_ if len(w_) == 4 else w_ + "_"
    RELAXED |= {full_[:i] + ch + full_[i + 1:] for i in range(4) for ch in A}
    if len(w_) == 3:
        RELAXED |= {w_[:i] + ch + w_[i:] for i in range(4) for ch in A}


def wide13(ks):
    for k in ks:
        for rule in rules:
            dig = lambda s: rule(rank(k[s])) if s in k else 0
            for hook in (1, 6, rule(rank(k["PERP"]))):
                d = [4 if s == "CIRC8" else hook if s == "HOOK_T" else dig(s) for s in c13]
                for f in (lambda x, y: abs(x - y), lambda x, y: (y - x) % 10, lambda x, y: (x - y) % 10):
                    g = [f(x, y) for x, y in zip(d, d[1:])]
                    if len(set(g)) == 3:
                        for o in permutations(sorted(set(g))):
                            t = [o.index(v) for v in g]
                            for w in ([t[i:i + 3] for i in range(0, 12, 3)], [t[i::4] for i in range(4)]):
                                if "".join(A[9 * x + 3 * y + z_] for x, y, z_ in w) in RELAXED:
                                    return True
    return False


def same_wide(r):
    return [i for i in range(*r) if wide13([stored("z340", i), stored("z408", i)])]


# 3. Z32 phrases: admissibility by dictionaries, share of random texts
c32 = b.cipher("z32")
ph = load("z32_phrases")["claims"]
texts = b.rows(b.LISTS / "radians_inches_32.csv.gz")
ok = lambda t: all(len({l for l, s in zip(t, c32) if s == v}) == 1 for v in set(c32))
for setting in ("narrow", "wide"):
    got = sum(ok(r["text"]) for r in texts if r["setting"] == setting and (setting == "wide" or r["form"] == "baber"))
    log["Baber Z32 %s: admissible" % setting] = got
    assert got == ph["baber"][setting]["admissible"]

# 4. Ziraoui, Z32: anagram sets of the published letters, by plain recursion on sorted words
uni = {r["word"]: int(r["count_1950_1969"]) for r in b.rows(b.LISTS / "dictionary_unigrams.csv.gz")}
tot = sum(uni.values())
sc = {w: math.log10((c + 0.5) / tot) for w, c in uni.items()}
theta = (sc["LABOR"] + sc["DAY"] + sc["FIND"]) / 12
FORMS = {"NORTHWEST"} | {"NORTHWEST"[:i] + "NORTHWEST"[i + 1:] for i in range(9)}


def word_sets(full, first_only):
    """Sets of dictionary words that use the letters exactly, with a compass form, scoring at least theta per letter."""
    found = set()
    for f in FORMS:
        if Counter(f) - full:
            continue
        rest = full - Counter(f)
        m = sum(rest.values())
        ws = sorted((w for w in sc if set(w) <= set(rest) and not Counter(w) - rest), key=lambda w: sc[w])[::-1]
        cnt = {w: Counter(w) for w in ws}

        def rec(left, start, words, s):
            k = sum(left.values())
            if not k:
                found.add((f, tuple(sorted(words))))
                return True
            for i in range(start, len(ws)):
                w = ws[i]
                if s + sc[w] < theta * m - 1e-6:
                    break
                if len(w) <= k and not cnt[w] - left and rec(left - cnt[w], i, words + [w], s + sc[w]) and first_only:
                    return True
            return False
        if rec(rest, 0, [], 0.0) and first_only:
            return found
    return found


# Own geomagnetic conversion: rotate the published frame with numpy, pole read from the IGRF-14 file
igrf = [l.split() for l in (b.ROOT / "data/raw/lists/IGRF14.shc").read_text().splitlines() if l[0] != "#"]
col = 3 + [float(v) for v in igrf[1]].index(1970.0) - 1
g10, g11, h11 = (float(igrf[i][col]) for i in (2, 3, 4))
ez = -np.array([g11, h11, g10]) / np.linalg.norm([g11, h11, g10])
ey = np.cross([0, 0, 1], ez) / np.linalg.norm(np.cross([0, 0, 1], ez))
R = np.stack([np.cross(ey, ez), ey, ez])
unit = lambda la, lo: np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], -1)
SCHOOLS = unit(*np.radians([[float(r["lat"]), float(r["lon"])] for r in b.rows(b.LISTS / "schools.csv.gz")]).T)


def near_school(la, lo):
    if (la, lo) == (45609, 58719):
        return True  # admitted by decision
    p = unit(math.radians(la / 1000), math.radians(-lo / 1000)) @ R
    return 2 * math.asin(np.linalg.norm(SCHOOLS - p, axis=1).min() / 2) * 6371.0088 <= 0.8


def z32_key(k, any_place):
    for swap in (False, True):
        seq = [k[t] for t in (("TRI_DOT" if swap and s == "TRI_FULL" else s) for s in c32) if t in k]
        for st in range(len(seq) - 9):
            block = [rank(l) % 10 for l in seq[st:st + 10]]
            rest = Counter(seq[:st] + seq[st + 10:])
            for d in (block, block[::-1]):
                x, y = (int("".join(map(str, p))) for p in (d[:5], d[5:]))
                for la, lo in ((x, y), (y, x)):
                    if 41000 <= la <= 47000 and 57000 <= lo <= 63000 and (any_place or near_school(la, lo)) and word_sets(rest, True):
                        return True
    return False


def z32_same(job):
    start, stop, any_place = job
    return [i for i in range(start, stop) if z32_key(stored("z340", i), any_place)]


def flagged(flags, n):
    return [int(i) for i in np.flatnonzero(flags[:n])]


if __name__ == "__main__":
    with Pool(4) as pool:
        cut = lambda n, m, *a: [(i, min(i + m, n)) + a for i in range(0, n, m)]
        join = lambda f, jobs: sorted(sum(pool.map(f, jobs, chunksize=1), []))
        n = len(KEYFILE["narrow"])
        for name, f, jobs, want, m in (
                ("Ziraoui Z13 narrow", same_narrow, cut(n, 10000), KEYFILE["narrow"], n),
                ("Ziraoui Z13 wide", same_wide, cut(3000, 100), KEYFILE["wide"], 3000),
                ("Ziraoui Z32 narrow, any place", z32_same, cut(600, 15, True), Z32FLAGS["narrow_any_place"], 600),
                ("Ziraoui Z32 narrow, 1970", z32_same, cut(12000, 300, False), Z32FLAGS["narrow_1970"], 12000)):
            got = join(f, jobs)
            log[name + ": keys with a hit"] = {"keys": m, "independent": len(got), "script": len(flagged(want, m)),
                                                "same_keys_one_by_one": got == flagged(want, m)}
            print(name, log[name + ": keys with a hit"], flush=True)
            assert got == flagged(want, m), name
        hits = sum(pool.map(new_narrow, range(100, 116)))
        baber = sum(pool.map(baber_part, range(30), chunksize=1))
    share = cell["admissible"] / cell["readings_in_list"]
    close("Baber Z13 narrow: share of names admissible", baber / N_PAIRS, share, math.sqrt(share / N_PAIRS))
    n2 = 16 * NEW_KEYS
    p, p0 = hits / n2, z["narrow"]["chance_rate"]
    log["Ziraoui Z13 narrow: chance rate on new keys"] = {
        "keys": n2, "hits": hits, "chance_rate": p, "se": math.sqrt(p / n2), "first_estimate": p0,
        "difference_in_se": (p - p0) / math.sqrt(p / n2 + p0 / n)}
    assert abs(p - p0) <= 3 * math.sqrt(p / n2 + p0 / n)
    found = word_sets(Counter("LABORDAYFINDNORTWEST"), False)
    want = load("models")["Z32_ziraoui_bound"]["word_sets_same_letters"]
    log["Ziraoui Z32: word sets with the published letters"] = {"independent": len(found), "script": want}
    assert len(found) == want
    b.save("verify", log)
    print(json.dumps(log, indent=1))
