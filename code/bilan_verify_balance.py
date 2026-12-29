"""Independent check of the balances and of V for the lines S1, S3, S6 and S7 of the register.
Balances: closed forms or Monte Carlo written apart from the main scripts. V of Baber (Z13): sampling of the name list."""
import json
import math
import random
import tarfile
from collections import Counter
from itertools import permutations
from multiprocessing import Pool

import numpy as np

import bilan_common as b

b.need_full_lists()
b.check_frozen()
load = lambda n: json.loads((b.OUT / (n + ".json")).read_text(encoding="utf-8"))
bz, zz, ph, z3 = (load(n) for n in ("baber_z13", "ziraoui_z13", "z32_phrases", "ziraoui_z32"))
c13 = b.cipher("z13")


def shape(seq):
    seen = {}
    return tuple(seen.setdefault(s, len(seen)) for s in seq)


def orders(wide):
    for order in permutations(range(7)):
        for hole in (range(14) if wide else (6,)):
            cells = list(range(13))
            cells.insert(hole, None)
            for back in ((True, False) if wide else (True,)):
                rows = cells[:7], cells[7:][::-1] if back else cells[7:]
                yield tuple(r[k] for r in rows for k in order if r[k] is not None)


SHAPES = {w: Counter(shape([c13[i] for i in t]) for t in set(orders(w == "wide"))) for w in ("narrow", "wide")}
with tarfile.open(b.ROOT / "data" / "raw" / "names-0.3.0.tar.gz") as tar:
    F, L = ([l.split()[0] for l in tar.extractfile("names-0.3.0/names/" + p).read().decode().splitlines()]
            for p in ("dist.male.first", "dist.all.last"))
by = {}
for n in L:
    by.setdefault(len(n), []).append(n)
weights = [len(by.get(13 - len(f), [])) for f in F]
TOTAL = sum(SHAPES["narrow"].values())


def recount(k):
    """Every pair of the list, one share of the first names: admissible pairs, their strings, sum of likelihoods."""
    pairs, texts, lik = 0, set(), 0
    for f in F[k::32]:
        for l in by.get(13 - len(f), ()):
            v = SHAPES["narrow"].get(shape(f + l), 0)
            if v:
                pairs, lik = pairs + 1, lik + v
                texts.add(f + l)
    return pairs, texts, lik


AZ = [chr(65 + i) for i in range(26)]
PARTS = {"first+last": (F, L), "first+middle+last": (F, F, L), "first+initial+last": (F, AZ, L), "initial+middle+last": (AZ, F, L)}


def sizes(parts, n=13):
    """Number of ways to reach each length with the last k lists, k = 1..len(parts)."""
    tails = [Counter({0: 1})]
    for names in reversed(parts):
        c, new = Counter(map(len, names)), Counter()
        for a, x in c.items():
            for t, y in tails[0].items():
                if a + t <= n:
                    new[a + t] += x * y
        tails.insert(0, new)
    return tails


def wide_sample(job):
    """Uniform readings of one format of the wide setting; returns the number admissible."""
    fmt, seed, n = job
    r, parts = random.Random(seed), PARTS[fmt]
    tails, pools = sizes(parts), []
    for names in parts:
        d = {}
        for x in names:
            d.setdefault(len(x), []).append(x)
        pools.append(d)
    hits = 0
    for _ in range(n):
        left, text = 13, ""
        for k, d in enumerate(pools):
            opts = [a for a in d if a <= left and tails[k + 1][left - a]]
            a = r.choices(opts, [len(d[a]) * tails[k + 1][left - a] for a in opts])[0]
            text += r.choice(d[a])
            left -= a
        hits += shape(text) in SHAPES["wide"]
    return hits


# --- number of listed phrases, bracketed with costs rounded down and up (plain convolutions) ---------------------
uni = {r["word"]: int(r["count_1950_1969"]) for r in b.rows(b.LISTS / "dictionary_unigrams.csv.gz")}
total = sum(uni.values())
cost = {w: -math.log10((c + 0.5) / total) for w, c in uni.items()}
theta = (cost["LABOR"] + cost["DAY"] + cost["FIND"]) / 12


def bracket(n_max, up, step=0.004):
    size = int(theta * n_max / step) + 2
    H = {}
    for w, c in cost.items():
        q = (math.ceil if up else math.floor)(c / step)
        if q < size:
            H.setdefault(len(w), np.zeros(size))[q] += 1
    G = {0: np.eye(1, size)[0]}
    for n in range(1, n_max + 1):
        G[n] = sum(np.convolve(G[n - m], h)[:size] for m, h in H.items() if m <= n)
    return {n: G[n][:int(theta * n / step + 1e-6) + 1].sum() for n in range(1, n_max + 1)}


def listed(count, letters, wide):
    forms = set()
    for ns in ("NORTH", "SOUTH") if wide else ("NORTH",):
        for ew in ("WEST", "EAST") if wide else ("WEST",):
            forms |= {(ns, ew)} | {(ns[:i] + ns[i + 1:], ew) for i in range(5)} | {(ns, ew[:i] + ew[i + 1:]) for i in range(4)}
    return sum(count[letters - len(x) - len(y)] for x, y in forms)


# --- Foxon, wide: own construction of the diagonal paths ------------------------------------------------------------
def foxon_paths():
    found = {tuple(range(32))}
    for shift in range(17):
        grid = [[None] * 17, [None] * 17]
        for c in range(17):
            grid[0][c] = c
        for c in range(15):
            grid[1][(c + shift) % 17] = 17 + c
        for r in (0, 1):
            for c0 in (0, 16):
                for d in (2, -2):
                    seq = [grid[(r + k) % 2][(c0 + d * k) % 17] for k in range(34)]
                    found.add(tuple(x for x in seq if x is not None))
    return found


def main():
    log = {}

    def same(name, got, want, tol):
        log[name] = {"independent": got, "script": want}
        assert abs(got - want) <= tol, (name, got, want)

    # Baber, Z13: X * (number of shapes) * 26!/(26-8)! / 26^13
    for w in ("narrow", "wide"):
        cell = bz["settings"][w]["identical"]
        same("Baber Z13 %s: balance" % w,
             13 * math.log2(26) - math.log2(cell["readings_in_list"] * len(SHAPES[w]) * math.perm(26, 8)), cell["balance_bits"], 1e-6)
    # Ziraoui, Z13: from the number of decodable texts of 3 and 4 signs and the lengths of the listed names
    for w in ("narrow", "wide"):
        cell = zz["settings"][w]
        names = set(b.short_names(w))
        D = round(2 ** cell["Lambda_bits"])
        n3 = sum(len(n) == 3 for n in names)
        # each distinct result gives one 3-sign text in the narrow setting (last sign dropped), four in the wide one
        d3 = len(cell["results"]) * (1 if w == "narrow" else 4)
        same("Ziraoui Z13 %s: balance" % w, -math.log2(n3 * d3 / 27 ** 3 + len(names) * (D - d3) / 27 ** 4), cell["balance_bits"], 1e-6)
    # Z32: direct reading, three repeated pairs, so 26^-3 for a uniform text; Foxon by simulation
    c32 = b.cipher("z32")
    pairs = 32 - len(set(c32))
    for w in ("narrow", "wide"):
        cell = ph["claims"]["baber"][w]
        same("Baber Z32 %s: balance" % w, 3 * math.log2(26) - math.log2(cell["texts"]), cell["balance_bits"], 1e-6)
        assert pairs == 3
    cell = ph["claims"]["foxon"]["narrow"]
    # two paths, three disjoint pairs each; two errors repair two pairs, so at least one pair must agree
    approx = 1 - (25 / 26) ** 6
    log["Foxon Z32 narrow: share of random texts, independent pairs"] = {"independent": approx, "script": cell["P_uniform_text_admissible"]}
    assert abs(approx - cell["P_uniform_text_admissible"]) < 1e-3
    paths = foxon_paths()
    wide = ph["claims"]["foxon"]["wide"]
    assert len(paths) == wide["transpositions"]
    twins = [[i for i, s in enumerate(c32) if s == v] for v, m in Counter(c32).items() if m == 2]
    edges = {tuple(sorted((t.index(i), t.index(j)))) for t in paths for i, j in twins}
    # with two errors allowed, a text fails a path only when its three pairs all disagree
    rng = np.random.default_rng(11)
    n, bad = 2000000, 0
    for _ in range(20):
        T = rng.integers(0, 26, (n // 20, 32), dtype=np.int8)
        bad += int((~np.any([T[:, i] == T[:, j] for i, j in edges], axis=0)).sum())
    miss, q = bad / n, 1 - wide["P_uniform_text_admissible"]
    log["Foxon Z32 wide: share of random texts refused"] = {"independent": miss, "script": q, "texts": n}
    assert abs(miss - q) <= 3 * math.sqrt(miss / n + wide["P_standard_error"] ** 2)
    # Ziraoui, Z32: size of the list of phrases, the main ingredient of the balance
    lo, hi = bracket(24, True), bracket(24, False)
    for w in ("narrow", "wide"):
        for m, v in z3["settings"][w]["listed_phrases"].items():
            a, c = (listed(k, int(m), w == "wide") for k in (lo, hi))
            log["Ziraoui Z32 %s: listed phrases of %s letters" % (w, m)] = {"lower": a, "script": v, "upper": c}
            assert a <= v <= c, (w, m, a, v, c)
    # Baber, Z13: full recount of the list, distinct strings, V of MARVINMERRILL
    with Pool(4) as pool:
        parts = pool.map(recount, range(32), chunksize=1)
    cell = bz["settings"]["narrow"]["identical"]
    texts = set().union(*(p[1] for p in parts))
    log["Baber Z13 narrow: admissible"] = {"independent": sum(p[0] for p in parts), "script": cell["admissible"], "distinct_strings": len(texts)}
    assert sum(p[0] for p in parts) == cell["admissible"] and "MARVINMERRILL" in texts
    same("Baber Z13 narrow: V", SHAPES["narrow"][shape("MARVINMERRILL")] / sum(p[2] for p in parts), cell["V_uniform_prior"], 1e-10)
    # Baber, Z13, wide: size of the list and share admissible, format by format
    wide = bz["settings"]["wide"]["identical"]
    X = {f: sizes(p)[0][13] for f, p in PARTS.items()}
    same("Baber Z13 wide: readings in the list", sum(X.values()), wide["readings_in_list"], 0)
    n = 400000
    with Pool(4) as pool:
        for f in PARTS:
            got = sum(pool.map(wide_sample, [(f, s, n // 8) for s in range(8)])) / n
            want = wide["admissible_by_format"][f] / X[f]
            log["Baber Z13 wide, %s: share admissible" % f] = {"independent": got, "script": want, "readings_drawn": n}
            assert abs(got - want) <= 3.5 * math.sqrt(want / n), (f, got, want)
    # register line S7: on Z32, Foxon's balance is the lowest of the three, and so is the balance per entry
    low = {w: min(z3["settings"][w]["balance_bits_%s_condition" % k] for k in ("after", "before")) for w in ("narrow", "wide")}
    log["S7"] = {w: ph["claims"]["foxon"][w]["balance_bits"] < min(ph["claims"]["baber"][w]["balance_bits"], low[w]) for w in low}
    # per entry: Foxon by the share of random texts found above, Baber by three equalities, Ziraoui by format (recount in bilan_per_entry.py)
    pe = load("per_entry")
    second = {"narrow": -math.log2(approx), "wide": -math.log2(1 - miss)}
    for w in low:
        log["per entry, Foxon Z32 " + w] = {"independent": second[w], "script": pe["foxon_z32"][w]}
        assert abs(second[w] - pe["foxon_z32"][w]) < 0.01
        log["S7"][w + ", per entry"] = second[w] < min(3 * math.log2(26), min(pe["ziraoui_z32"][w][k]["lowest_over_formats"] for k in ("before_condition", "after_condition")))
    # per entry on Z13, from the independent balances above and the sizes of the lists: the order reverses and the gap stays below one bit
    gap = {}
    for w in low:
        names = len(b.short_names(w))
        gap[w] = (log["Ziraoui Z13 %s: balance" % w]["independent"] + math.log2(names)
                  - log["Baber Z13 %s: balance" % w]["independent"] - math.log2(bz["settings"][w]["identical"]["readings_in_list"]))
        assert abs(gap[w] - pe["z13_gap_ziraoui_minus_baber"][w]["mean_over_list"]) < 1e-6
    log["per entry, Z13: Ziraoui minus Baber"] = gap
    # Ziraoui, Z32: the list does not change with the condition, so both ways of counting must differ by the same number of bits
    for w in low:
        a, c = (pe["ziraoui_z32"][w][k + "_condition"]["mean_over_list"] - z3["settings"][w]["balance_bits_%s_condition" % k] for k in ("before", "after"))
        log["per entry, Ziraoui Z32 %s: log2 of the list, before and after the condition" % w] = [a, c]
        assert abs(a - c) < 1e-6
    assert all(log["S7"].values()) and gap["narrow"] > 0 > gap["wide"] and max(map(abs, gap.values())) < 1
    b.save("verify_balance", log)
    print(json.dumps(log, indent=1))


if __name__ == "__main__":
    main()
