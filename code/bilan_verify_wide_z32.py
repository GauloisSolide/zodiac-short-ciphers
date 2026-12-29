"""Independent check of the wide chance rate of Ziraoui's Z32 method: look for one witness per random key.
A key counts when a phrase is found inside a time limit, using the coordinate zone only (the map frame is left out).
The share found is therefore a lower bound, and every key found must also be a hit of the main script."""
import json
import math
import time
from collections import Counter
from itertools import product
from multiprocessing import Pool

import numpy as np

import bilan_common as b

b.check_frozen()
KEYS, LIMIT = 80, 8.0
bank, flags = dict(np.load(b.TMP / "bilan_keys.npz")), np.load(b.TMP / "bilan_flags_z32.npz")["wide_any_place"]
order = {k: list(b.key(k)) for k in ("z340", "z408")}
c32 = b.cipher("z32")
uni = {r["word"]: int(r["count_1950_1969"]) for r in b.rows(b.LISTS / "dictionary_unigrams.csv.gz")}
total = sum(uni.values())
sc = {w: math.log10((c + 0.5) / total) for w, c in uni.items()}
theta = (sc["LABOR"] + sc["DAY"] + sc["FIND"]) / 12
WORDS = sorted(sc, key=lambda w: sc[w] / len(w), reverse=True)
MAT = np.array([[w.count(chr(65 + i)) for i in range(26)] for w in WORDS], dtype=np.int8)
SC = np.array([sc[w] for w in WORDS])
LEN = MAT.sum(1)
FORMS = sorted({f for ns, ew in product(("NORTH", "SOUTH"), ("WEST", "EAST"))
                for f in [ns + ew] + [(ns + ew)[:i] + (ns + ew)[i + 1:] for i in range(9)]})
RULES = (lambda r: r % 10, lambda r: (27 - r) % 10, lambda r: (r - 1) % 9 + 1)
vec = lambda t: np.bincount([ord(ch) - 65 for ch in t], minlength=26).astype(np.int8)


def phrase(rest, stop):
    """One list of words using exactly these letters with a score of at least theta per letter, or None."""
    m = int(rest.sum())
    if not m:
        return None
    idx = np.flatnonzero((MAT <= rest).all(1))
    if not len(idx):
        return None
    need = theta * m - 1e-6
    best = (SC[idx] / LEN[idx]).max()

    def rec(left, cand, s, words):
        k = int(left.sum())
        if not k:
            return words
        if time.time() > stop:
            return None
        pivot = min(np.flatnonzero(left), key=lambda i: int((MAT[cand, i] > 0).sum()))
        for w in cand[MAT[cand, pivot] > 0]:
            t = s + SC[w]
            if t + (k - LEN[w]) * best < need:
                continue
            rem = left - MAT[w]
            got = rec(rem, cand[(MAT[cand] <= rem).all(1)], t, words + [WORDS[w]])
            if got:
                return got
        return None
    return rec(rest, idx, 0.0, [])


def witness(i):
    stop, seen = time.time() + LIMIT, set()
    for k in order:
        real = dict(zip(order[k], (int(v) for v in bank[k][i])))
        for x, y in product(("TRI", "TRI_FULL", "TRI_DOT"), repeat=2):
            ranks = [real.get(x if s == "TRI" else y if s == "TRI_FULL" else s, 0) for s in c32]
            letters = Counter(r for r in ranks if r)
            for unknown_as_digit in (False, True):
                seq = ranks if unknown_as_digit else [r for r in ranks if r]
                for size, rule in product((10, 8, 6), RULES):
                    for st in range(len(seq) - size + 1):
                        win = seq[st:st + size]
                        holes = [j for j, r in enumerate(win) if not r]
                        d = [rule(r) if r else 0 for r in win]
                        ok = False
                        for fill in product(range(10), repeat=len(holes)):
                            for j, v in zip(holes, fill):
                                d[j] = v
                            for e in (d, d[::-1]):
                                h = size // 2
                                p, q = (int("".join(map(str, z))) / 10 ** (h - 2) for z in (e[:h], e[h:]))
                                ok |= (41 <= p <= 47 and 57 <= q <= 63) or (41 <= q <= 47 and 57 <= p <= 63)
                            if ok:
                                break
                        if not ok:
                            continue
                        left = letters - Counter(r for r in win if r)
                        v = np.array([left.get(a, 0) for a in range(1, 27)], dtype=np.int8)
                        if v.tobytes() in seen:
                            continue
                        seen.add(v.tobytes())
                        for f in FORMS:
                            rest = v - vec(f)
                            if rest.min() >= 0:
                                got = phrase(rest, min(stop, time.time() + 1.0))
                                if got:
                                    # full control of the witness
                                    assert Counter("".join(got) + f) == Counter({chr(64 + a): c for a, c in left.items()})
                                    assert sum(sc[w] for w in got) >= theta * len("".join(got)) - 1e-6
                                    return True
                            if time.time() > stop:
                                return False
    return False


if __name__ == "__main__":
    with Pool(4) as pool:
        got = pool.map(witness, range(KEYS), chunksize=1)
    hit = [bool(x) for x in flags[:KEYS]]
    log = {"keys": KEYS, "witness_found_by_second_code": sum(got), "hits_of_the_script_on_the_same_keys": sum(hit),
           "found_but_not_a_script_hit": sum(g and not h for g, h in zip(got, hit)), "seconds_per_key": LIMIT}
    print(json.dumps(log, indent=1))
    assert log["found_but_not_a_script_hit"] == 0
    b.save("verify_wide_z32", log)
