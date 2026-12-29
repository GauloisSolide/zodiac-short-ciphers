"""Ziraoui, Z32: fixed key, coordinate window, anagram of the remaining letters, model F (settings ziraoui_z32).
Run bilan_ziraoui_z13.py first: it exports the random keys, so the joint chance rate uses the same keys."""
import json
import math
import subprocess
import tempfile
from collections import Counter, defaultdict
from itertools import permutations, product
from pathlib import Path

import numpy as np

import bilan_common as b
import build_lists as bl
from bilan_ziraoui_z13 import KEYS, ranks_for

b.check_frozen()
Z32 = b.cipher("z32")
TMP = Path(tempfile.mkdtemp())
TRI = ["TRI", "TRI_FULL", "TRI_DOT"]
SITE = (45.609, 58.719)
N_WIDE = 1500

# --- unigram model --------------------------------------------------------------------------
uni = {r["word"]: int(r["count_1950_1969"]) for r in b.rows(b.LISTS / "dictionary_unigrams.csv.gz")}
total = sum(uni.values())
score = {w: math.log10((c + 0.5) / total) for w, c in uni.items()}
PHRASE = ["LABOR", "DAY", "FIND"]
theta = sum(score[w] for w in PHRASE) / sum(map(len, PHRASE))
(TMP / "words.txt").write_text("".join("%s %.9f\n" % x for x in score.items()))

# --- schools within 800 m, on the 0.001 degree grid of the author's gate ------------------------
schools = [(float(r["lat"]), float(r["lon"])) for r in b.rows(b.LISTS / "schools.csv.gz")]


def near_grid(epoch, radius=0.8):
    grid = np.zeros((6001, 6001), np.uint8)
    axes = bl.frame(bl.dipole(epoch))
    for pos in schools:
        la, lo = bl.convert(axes, *pos, False)
        lo = -lo
        h = math.degrees(radius / 6371.0088)
        i = np.arange(math.ceil((la - h) * 1000), math.floor((la + h) * 1000) + 1)
        k = h / math.cos(math.radians(la)) * 1.01
        j = np.arange(math.ceil((lo - k) * 1000), math.floor((lo + k) * 1000) + 1)
        i, j = i[(i >= 41000) & (i <= 47000)], j[(j >= 57000) & (j <= 63000)]
        if len(i) and len(j):
            A, B = np.radians(i / 1000)[:, None], np.radians(j / 1000)[None, :]
            p, q = math.radians(la), math.radians(lo)
            hav = np.sin((A - p) / 2) ** 2 + math.cos(p) * np.cos(A) * np.sin((B - q) / 2) ** 2
            grid[np.ix_(i - 41000, j - 57000)] |= hav <= math.sin(math.radians(h) / 2) ** 2
    grid[round(SITE[0] * 1000) - 41000, round(SITE[1] * 1000) - 57000] = 1  # admitted by decision of Raph
    return grid


GRID = {"1970": near_grid(1970.0), "1960": near_grid(1960.0), "1965": near_grid(1965.0)}
GRID["1970, published place not admitted"] = GRID["1970"].copy()
GRID["1970, published place not admitted"][round(SITE[0] * 1000) - 41000, round(SITE[1] * 1000) - 57000] = int(
    any(bl.km(bl.convert(bl.frame(bl.dipole(1970.0)), SITE[0], -SITE[1], True), x) <= 0.8 for x in schools))
GRID["any place"] = np.ones((6001, 6001), np.uint8)

# --- map frame -------------------------------------------------------------------------------
pixel, _ = bl.georeference(list(bl.gnis("CA")))
o = pixel((37.7, -122.0))
dx, dy = pixel((37.7, -121.0)), pixel((38.7, -122.0))
(TMP / "map.txt").write_text(" ".join("%.12g" % v for ax in (0, 1) for v in (o[ax], dx[ax] - o[ax], dy[ax] - o[ax]))
                             + " " + " ".join(map(str, bl.MAP_FRAME)))
exe = TMP / "z32"
subprocess.run(["g++", "-O3", "-march=native", "-pthread", "-o", exe, b.ROOT / "code" / "bilan_z32.cpp"], check=True)


def variant_rows(rank_of, setting):
    """rank_of(key, symbols) -> (n, 32) ranks. Returns uint8 (n, variants, 32)."""
    out = []
    if setting == "narrow":
        out.append(rank_of("z340", Z32))
        out.append(rank_of("z340", ["TRI_DOT" if s == "TRI_FULL" else s for s in Z32]))
    else:
        for k in ("z340", "z408"):
            for x, y in product(TRI, TRI):
                out.append(rank_of(k, [x if s == "TRI" else y if s == "TRI_FULL" else s for s in Z32]))
    return np.stack(out, 1).astype(np.uint8)


def run(mode, data, grid, tag, flags=None):
    data.tofile(TMP / (tag + ".bin"))
    near = TMP / (tag + ".near")
    grid.tofile(near)
    r = subprocess.run([exe, TMP / "words.txt", repr(theta), near, TMP / "map.txt", mode, TMP / (tag + ".bin"),
                        str(data.shape[1]), TMP / (tag + ".out")] + ([] if flags is None else [str(flags)]), capture_output=True, text=True, check=True)
    return r.stdout, (TMP / (tag + ".out")).read_text()


def real(k, symbols):
    return np.array([[ord(KEYS[k][s]) - 64 if s in KEYS[k] else 0 for s in symbols]])


# --- number of listed phrases: sequences of words with a given number of letters and score >= theta ---------
def phrase_strings(max_letters, bin_size=0.002):
    by = defaultdict(list)
    for w, s in score.items():
        by[len(w)].append(s)
    size = int(8 * max_letters / bin_size)
    hist = {n: np.bincount(np.minimum((-np.array(v) / bin_size).round().astype(int), size - 1), minlength=size).astype(float)
            for n, v in by.items()}
    # only scores down to theta * letters matter
    lim = int(-theta * max_letters / bin_size) + 2
    F = {0: np.eye(1, lim)[0]}
    nfft = 2 * lim
    H = {n: np.fft.rfft(h[:lim], nfft) for n, h in hist.items()}
    for n in range(1, max_letters + 1):
        acc = np.zeros(lim)
        for m in H:
            if m <= n:
                acc += np.maximum(np.fft.irfft(np.fft.rfft(F[n - m], nfft) * H[m], nfft)[:lim], 0)
        F[n] = acc
    return {n: float(F[n][:int(-theta * n / bin_size) + 1].sum()) for n in range(1, max_letters + 1)}


COUNT = phrase_strings(24)


def compass_forms(wide):
    s = set()
    for ns in (("NORTH", "SOUTH") if wide else ("NORTH",)):
        for ew in (("WEST", "EAST") if wide else ("WEST",)):
            s.add((ns, ew))
            s |= {(ns[:i] + ns[i + 1:], ew) for i in range(5)} | {(ns, ew[:i] + ew[i + 1:]) for i in range(4)}
    return s


def list_size(letters, wide):
    """Listed letter strings of this length: phrase followed by the two compass words."""
    return sum(COUNT.get(letters - len(x) - len(y), 0) for x, y in compass_forms(wide))


def multinomial(letters):
    return math.factorial(len(letters)) / math.prod(map(math.factorial, Counter(letters).values()))


def summary(text, setting, grid):
    wide = setting == "wide"
    D = [l.split() for l in text.splitlines() if l[0] == "D"]
    U = [l.split() for l in text.splitlines() if l[0] == "U"]
    P = defaultdict(lambda: [0, 0.0, False])
    for l in text.splitlines():
        if l[0] == "P":
            _, r, f, sets, ordered, cap = l.split()
            P[r][0] += int(sets)
            P[r][1] += float(ordered)
            P[r][2] |= cap == "1"
    res = {"gated_texts_groups": len(D), "phrase_theta_per_letter": theta}
    arr = sum(multinomial(d[4]) for d in D)
    res["Lambda_bits_after_condition"] = math.log2(arr)
    res["Lambda_bits_before_condition"] = math.log2(sum(multinomial(u[2]) * int(u[3]) for u in U))
    cells = float(grid.sum()) / 1e10
    LAT, LON = 6.0, 6.0

    def coordinate_share(digits, frame):
        """Share of digit strings of this length that the list of places accepts."""
        if not wide:
            return cells
        h = digits // 2
        a, c = 10 ** (h - 2), 10 ** (h - 3) if h > 2 else 1
        gm = (6 * a + 1) ** 2 / 10 ** digits
        la, lo = np.meshgrid(np.arange(10 ** h) / a, np.arange(10 ** h) / c, indexing="ij") if h < 5 else (None, None)
        if h == 5:
            la, lo = np.meshgrid(np.arange(35000, 40000) / a, np.arange(12000, 12400) / c, indexing="ij")
        x = o[0] + (dx[0] - o[0]) * (122 - lo) + (dy[0] - o[0]) * (la - 37.7)
        y = o[1] + (dx[1] - o[1]) * (122 - lo) + (dy[1] - o[1]) * (la - 37.7)
        l, t, r, bt = bl.MAP_FRAME
        geo = ((x >= l) & (x <= r) & (y >= t) & (y <= bt)).sum() / 10 ** digits
        return gm + geo
    share = {w: coordinate_share(w, None) for w in ((6, 8, 10) if wide else (10,))}
    res["share_of_digit_strings_accepted"] = {str(k): v for k, v in share.items()}
    res["expected_uniform_after_condition"] = sum(
        share[len(d[1]) + len(d[2])] * multinomial(d[4]) * list_size(len(d[4]), wide) / 26 ** len(d[4]) for d in D)
    res["expected_uniform_before_condition"] = sum(
        int(u[3]) * share[2 * int(u[1])] * multinomial(u[2]) * list_size(len(u[2]), wide) / 26 ** len(u[2]) for u in U)
    for k in ("after", "before"):
        res["balance_bits_%s_condition" % k] = -math.log2(res["expected_uniform_%s_condition" % k])
    # number of (digits, letters) strings that can be drawn, format by format: the per-entry balance needs them
    by = {"after": defaultdict(float), "before": defaultdict(float)}
    for d in D:
        by["after"][len(d[1]) + len(d[2]), len(d[4])] += multinomial(d[4])
    for u in U:
        by["before"][2 * int(u[1]), len(u[2])] += multinomial(u[2]) * int(u[3])
    for k in by:
        res["by_format_%s_condition" % k] = [{"digits": w, "letters": m, "decodable": v, "listed_phrases": list_size(m, wide),
                                               "share_of_digit_strings_accepted": share[w]} for (w, m), v in sorted(by[k].items())]
    res["listed_phrases"] = {str(n): list_size(n, wide) for n in sorted({len(d[4]) for d in D})}
    if wide:
        res["residues_with_a_phrase"] = sum(v[0] > 0 for v in P.values())
        res["residues"] = len(P)
        res["admissible_ordered"] = sum(P[d[4]][1] for d in D)
        res["admissible_word_sets"] = sum(P[d[4]][0] for d in D)
        res["admissible_is_lower_bound"] = any(v[2] for v in P.values())
    return res, D


# --- narrow: every anagram of the real residues, scored with both language models ---------------------------
bi, first = {}, Counter()
for r in b.rows(b.LISTS / "bigrams.csv.gz"):
    bi[r["word_1"], r["word_2"]] = int(r["count"])
    first[r["word_1"]] += int(r["count"])


def bigram_score(words):
    """Best order of the words: interpolation 0.6 bigram + 0.4 unigram."""
    best = -1e9
    for order in set(permutations(words)):
        s = score[order[0]]
        for u, v in zip(order, order[1:]):
            s += math.log10(0.6 * bi.get((u, v), 0) / first[u] + 0.4 * 10 ** score[v] if first[u] else 10 ** score[v])
        best = max(best, s)
    return best


out = {"theta_per_letter": theta, "settings": {}, "narrow_variants": {}}
narrow_real = variant_rows(real, "narrow")
_, text = run("N", narrow_real, GRID["1970"], "narrow")
res, D = summary(text, "narrow", GRID["1970"])
sets = defaultdict(dict)
for l in text.splitlines():
    if l[0] == "L":
        _, r, f, s, *w = l.split()
        sets[r][f, tuple(w)] = float(s)
n_letters = lambda w: sum(map(len, w))
good = {r: {k for k, s in v.items() if s >= theta * n_letters(k[1]) - 1e-9} for r, v in sets.items()}
floor = bigram_score(tuple(PHRASE)) / 12
good2 = {}
for r, v in sets.items():
    good2[r] = {k for k, s in v.items() if len(k[1]) <= 6 and s / n_letters(k[1]) >= floor - 0.25
                and bigram_score(k[1]) / n_letters(k[1]) >= floor - 1e-6}


def orders(words):
    return math.factorial(len(words)) / math.prod(map(math.factorial, Counter(words).values()))


res["all_word_sets_by_residue"] = {r: len(v) for r, v in sets.items()}
res["coordinates"] = [{"coordinates": d[1] + " " + d[2], "letters": d[4], "near_school_1970": d[5] == "1",
                       "word_sets_unigram": len(good.get(d[4], ())), "word_sets_bigram": len(good2.get(d[4], ())),
                       "ordered_unigram": sum(orders(k[1]) for k in good.get(d[4], ()))} for d in D]
for name, grid in GRID.items():
    near = {(d[1], d[2]): bool(grid[round(int(d[1]) - 41000), round(int(d[2]) - 57000)]) for d in D}
    keep = [d for d in D if near[d[1], d[2]]]
    n1 = sum(len(good.get(d[4], ())) for d in keep)
    share = float(grid.sum()) / 1e10
    e = sum(share * multinomial(d[4]) * list_size(20, False) / 26 ** 20 for d in D)
    out["narrow_variants"][name] = {"accepted_coordinates": sorted({d[1] + " " + d[2] for d in keep}),
                                    "admissible_word_sets_unigram": n1,
                                    "admissible_word_sets_bigram": sum(len(good2.get(d[4], ())) for d in keep),
                                    "admissible_ordered_unigram": sum(orders(k[1]) for d in keep for k in good.get(d[4], ())),
                                    "expected_uniform_after_condition": e, "balance_bits_after_condition": -math.log2(e)}
claimed = "".join(sorted("LABORDAYFINDNORTWEST"))
res["claimed_phrase_found"] = any(set(k[1]) == set(PHRASE) for k in good[claimed])
res["best_phrases_for_the_claimed_letters"] = [" ".join(k[1]) + " + " + k[0] for k in
                                              sorted(good[claimed], key=lambda k: -sets[claimed][k] / n_letters(k[1]))[:12]]
res.update({k: v for k, v in out["narrow_variants"]["1970"].items() if k.startswith("admissible")})

# likelihood of the claimed plaintext, narrow: every option can write it, so |Omega_x| is the number of options
symbols = b.sigma_size()
off = symbols - len(KEYS["z340"])
options = 21 * 2 * 2 * 2


def inverse_size(coord, letters, swapped):
    count = Counter(KEYS["z340"].values())
    if swapped:
        count["P"] -= 1
        count["L"] += 1
    dig = Counter()
    for l, c in count.items():
        dig[(ord(l) - 64) % 10] += c
    v = math.comb(32, 2) * off ** 2 * multinomial(letters)
    return v * math.prod(dig[int(ch)] for ch in coord) * math.prod(count[l] for l in letters)


swap_letters = {}
for sw in (0, 1):
    kept = Counter(chr(64 + v) for v in narrow_real[0, sw] if v)
    swap_letters[sw] = kept
lik = {}
for d in D:
    for sw in (0, 1):
        rest = swap_letters[sw] - Counter()
        used = rest.copy()
        used.subtract(Counter(d[4]))
        if min(used.values()) < 0 or sorted((ord(l) - 64) % 10 for l in used.elements()) != sorted(int(c) for c in d[1] + d[2]):
            continue
        key_ = (d[1], d[2], d[4])
        lik[key_] = lik.get(key_, 0) + 1 / options / inverse_size(d[1] + d[2], d[4], sw)
keep = [d for d in D if d[5] == "1"]
Zsum = sum(lik[d[1], d[2], d[4]] * sum(orders(k[1]) for k in good.get(d[4], ())) for d in keep)
L_star = lik["45609", "58719", claimed]
size_X = float(GRID["1970"].sum()) * list_size(20, False)
res["likelihood_claimed"] = L_star
res["V_claimed_uniform_prior"] = L_star / Zsum
res["Z_uniform_prior"] = Zsum / size_X
res["list_size"] = size_X
res["background_sum_over_decodable"] = sum(lik[d[1], d[2], d[4]] * multinomial(d[4]) for d in D) / (1e10 * 26 ** 20)
out["settings"]["narrow"] = res

# --- wide ---------------------------------------------------------------------------------------
_, text = run("W", variant_rows(real, "wide"), GRID["any place"], "wide")
res, D = summary(text, "wide", GRID["any place"])
best = sorted((float(l.split()[3]) / sum(map(len, l.split()[4:])), " ".join(l.split()[4:]) + " + " + l.split()[2])
              for l in text.splitlines() if l[0] == "B")[-12:]
res["examples_of_other_phrases"] = [t for _, t in best[::-1]]
out["settings"]["wide"] = res

# --- chance rate on random keys, same keys as Z13 -----------------------------------------------------------------
store = np.load(b.TMP / "bilan_keys.npz")
keys = {k: store[k] for k in KEYS}
rate, saved = {}, {}
for setting, n in (("narrow", len(keys["z340"])), ("wide", N_WIDE)):
    sub = {k: v[:n] for k, v in keys.items()}
    data = variant_rows(lambda k, s: ranks_for(sub, k, s), setting)
    for name in (("1970", "1960", "1965", "any place") if setting == "narrow" else ("any place",)):
        msg, flags = run(setting[0], data, GRID[name], "rate")
        hit = np.array([c == "1" for c in flags.strip()])
        n_, gate, school, capped = map(int, msg.split())
        saved[setting + '_' + name.replace(' ', '_')] = hit
        p = hit.mean()
        z13 = store[setting][:n] if setting in store else None  # no joint count without the narrow list
        rate[setting + ", " + name] = {
            "random_keys": n, "hits": int(hit.sum()), "chance_rate": p, "se": math.sqrt(p * (1 - p) / n),
            "upper_95_if_zero": 3 / n if not hit.any() else None, "keys_with_a_coordinate_in_the_gate": gate / n,
            "keys_with_an_accepted_place": school / n, "searches_stopped_early": capped,
            "z13_hits_same_keys": None if z13 is None else int(z13.sum()), "joint_hits": None if z13 is None else int((hit & z13).sum()),
            "joint_if_independent": None if z13 is None else float(p * z13.mean())}
out["chance_rate"] = rate
np.savez_compressed(b.TMP / "bilan_flags_z32.npz", **saved)  # for the independent check

# --- opening the choices one after the other, in the order of the author's text ---------------------------------------
def rows_for(rank_of, keys_, triangles):
    pairs = list(product(TRI, TRI)) if triangles else [("TRI", "TRI_FULL"), ("TRI", "TRI_DOT")]
    return np.stack([rank_of(k, [x if s == "TRI" else y if s == "TRI_FULL" else s for s in Z32])
                     for k in keys_ for x, y in pairs], 1).astype(np.uint8)


ladder, one, both = [], ("z340",), ("z340", "z408")
sub = {k: v[:20000] for k, v in keys.items()}
for step, ks, tri, fl in (("published method", one, 0, 0), ("+ any place of the zone or map", one, 0, 8), ("+ key of Z340 or Z408", both, 0, 8),
                          ("+ unresolved symbols as digits", both, 0, 9), ("+ three letter-to-digit rules", both, 0, 11),
                          ("+ windows of 6, 8 or 10 digits", both, 0, 15), ("+ any triangle confusion", both, 1, 15),
                          ("+ four compass pairs", both, 1, 31)):
    n = 20000 if fl < 11 else 1500
    part = {k: v[:n] for k, v in sub.items()}
    _, text = run("w", rows_for(lambda k, s: ranks_for(part, k, s), ks, tri), GRID["any place"] if fl & 8 else GRID["1970"], "step", fl)
    hit = np.array([c == "1" for c in text.strip()])
    _, text = run("D", rows_for(real, ks, tri), GRID["any place"], "stepD", fl)
    lam = sum(multinomial(l.split()[4]) for l in text.splitlines() if l[0] == "D")
    ladder.append({"step": step, "Lambda_bits_after_condition": math.log2(lam), "random_keys": n, "chance_rate": hit.mean(), "se": math.sqrt(hit.mean() * (1 - hit.mean()) / n)})
out["steps_opened_in_turn"] = ladder
b.save("ziraoui_z32" if "narrow" in store else "ziraoui_z32_public", out)
print(json.dumps(out, indent=None, default=float))
