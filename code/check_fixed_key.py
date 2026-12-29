"""Check the fixed-key model F(k, Omega) of definitions/definitions.md, sections 12 and 13.

1. Exact identities on toy sizes (exhaustive, rational arithmetic).
2. Reading check: the published path of each claim is one option of the proposed settings.
No enumeration of the options on the real ciphers, no N_adm, no probability for a claim.

Usage: python3 code/check_fixed_key.py   (from the project root)
Output: definitions/check_fixed_key.json
"""
import csv
import json
import random
from collections import Counter
from fractions import Fraction as F
from itertools import permutations, product
from math import perm
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
out = {"toy": {}, "coverage": {}}


def rows(name):
    with open(ROOT / "data" / name, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def pattern(seq):
    seen = {}
    return tuple(seen.setdefault(v, len(seen)) for v in seq)


# ---------------------------------------------------------------- 1. toy identities
def likelihood(options, sigma, n):
    """L_F(c|x) = sum over usable options of w * 1[f(c)=x] / |f^-1(x)|."""
    ciphers = list(product(range(sigma), repeat=n))
    pre = [Counter(f(c) for c in ciphers) for f in options]
    images = {x for p in pre for x in p if x is not None}

    def L(c, x):
        usable = [i for i, p in enumerate(pre) if p.get(x)]
        return sum((F(1, len(usable) * pre[i][x]) for i in usable if options[i](c) == x), F(0))
    return ciphers, images, L


def toy_chain(assign, use_gaps, drop_last):
    """Symbol -> digit -> gaps -> gate (at most 2 values) -> letters by pairs -> reading."""
    digit = {0: 0, 1: 1, 2: 1, 3: 2}

    def f(c):
        d = [digit[s] for s in c]
        g = [abs(a - b) for a, b in zip(d, d[1:])] if use_gaps else d
        if len(g) % 2 or not set(g) <= set(assign):
            return None
        bits = [assign.index(v) for v in g]
        w = tuple(2 * a + b for a, b in zip(bits[::2], bits[1::2]))
        return w[:-1] if drop_last else w
    return f


options = [toy_chain(a, g, r) for a in permutations(range(3), 2) for g in (False, True) for r in (False, True)]
ok_norm = ok_supp = True
for n in (4, 5):
    ciphers, images, L = likelihood(options, 4, n)
    for x in images:
        ok_norm &= sum(L(c, x) for c in ciphers) == 1
    for c in ciphers:
        reach = {f(c) for f in options} - {None}
        ok_supp &= all((L(c, x) > 0) == (x in reach) for x in images)
out["toy"]["F_is_normalised_over_symbol_strings"] = ok_norm
out["toy"]["admissible_iff_likelihood_positive"] = ok_supp


def ell_K(c, x, K):
    """Pattern likelihood of section 6, direct reading, K symbols per letter."""
    if any(len({x[i] for i in range(len(c)) if c[i] == s}) > 1 for s in set(c)):
        return F(0)
    r = F(1)
    for a in set(x):
        r *= F(perm(K, len({c[i] for i in range(len(c)) if x[i] == a})), K ** x.count(a))
    return r


# Averaging a fixed key over all relabelings of the symbols gives the pattern model.
ok_link = ok_lift = True
for a, K, n in ((2, 2, 4), (3, 2, 3), (2, 3, 3), (3, 1, 4)):
    S = a * K
    ciphers = list(product(range(S), repeat=n))
    for x in product(range(a), repeat=n):
        total = F(0)
        for c in ciphers:
            lifted = ell_K(c, x, K) / perm(S, len(set(c)))
            total += lifted
            if pattern(c) == tuple(sorted(set(c)).index(v) for v in c):  # one cipher per pattern is enough
                hits = sum(all(s[c[i]] // K == x[i] for i in range(n)) for s in permutations(range(S)))
                ok_link &= F(hits, perm(S, S) * K ** n) == lifted
        ok_lift &= total == 1
out["toy"]["average_over_relabelings_equals_pattern_model"] = ok_link
out["toy"]["pattern_model_lifted_to_symbols_is_normalised"] = ok_lift

# Size of the decodable set for A_1 and A_0, and fixed key inside C(1, T, 0, 0).
ok_size = ok_nest = True
for a, n in ((2, 4), (3, 4), (4, 3)):
    words = list(product(range(a), repeat=n))
    for c in {pattern(c) for c in product(range(n), repeat=n)}:
        A1 = [x for x in words if all(x[i] == x[j] for i in range(n) for j in range(i) if c[i] == c[j])]
        A0 = [x for x in words if pattern(x) == c]
        s = len(set(c))
        ok_size &= len(A1) == a ** s and len(A0) == perm(a, s)
        for key in product(range(a), repeat=s):
            for t in ((0,) + tuple(range(n - 1, 0, -1)), tuple(range(n))):
                x = tuple(key[c[i]] for i in t)
                cc = [c[i] for i in t]
                ok_nest &= all(x[i] == x[j] for i in range(n) for j in range(i) if cc[i] == cc[j])
out["toy"]["decodable_set_sizes_A1_A0"] = ok_size
out["toy"]["fixed_key_with_T_is_inside_C_1_T_0_0"] = ok_nest

# Expected number of admissible texts under Q_unif = |X| |D| / product of alphabet sizes.
rng = random.Random(0)
table = {c: rng.randrange(-1, 9) for c in product(range(3), repeat=3)}
D = {divmod(table[c], 3) for c in list(table)[:6] if table[c] >= 0}
lists = list(product(product(range(3), repeat=2), repeat=2))  # every possible list of 2 words
out["toy"]["expected_count_formula"] = (
    F(sum(sum(w in D for w in l) for l in lists), len(lists)) == F(2 * len(D), 9))

# ---------------------------------------------------------------- 2. coverage of the published paths
settings = json.loads((ROOT / "definitions" / "claims_settings.json").read_text(encoding="utf-8"))["claims"]
z13 = [r["symbol_id"] for r in rows("z13.csv")]
z32 = [r["symbol_id"] for r in rows("z32.csv")]
keys = {k: {r["symbol_id"]: r["plain"] for r in rows(f"{k}_key.csv")} for k in ("z340", "z408")}
counts = {r["plain"]: int(r["n_symbols"]) for r in rows("z408_key_counts.csv")}
cov = out["coverage"]
cov["key_sizes"] = {k: len(v) for k, v in keys.items()}
cov["z408_key_matches_counts_file"] = Counter(keys["z408"].values()) == Counter(counts)


def read(key, symbols):
    return "".join(keys[key].get(s, "?") for s in symbols)


def allowed(claim, step, value):
    return value in settings[claim]["steps"][step]["narrow"]


def unit(letter):
    return (ord(letter) - 64) % 10


# Ziraoui, Z13
p = settings["ziraoui_z13"]["published_path"]
row = read(p["key"], z13)
dial = {"CIRC8": p["dial_CIRC8"], "HOOK_T": p["dial_HOOK_T"]}


def gate(seq):
    return len(seq) % 3 == 0 and len(set(seq)) == 3


def digits_with(aries):
    m = dict(dial, HOOK_T=aries)
    return [m[s] if l == "?" else unit(l) for s, l in zip(z13, row)]


def gaps(d):
    return [abs(a - b) for a, b in zip(d, d[1:])]


ALPHA = "ABCDEFGHIJKLMNOPQRSTUVWXYZ_"


def letter(group):
    return ALPHA[9 * group[0] + 3 * group[1] + group[2]]


trits = [p["trifid_assignment_XYZ"].index(v) for v in gaps(digits_with(p["dial_HOOK_T"]))]
groups = [trits[i:i + 3] for i in range(0, 12, 3)]
result = "".join(map(letter, groups))
last = groups[-1]
fixed = [[2 if (i == 0) else v for i, v in enumerate(last)], [v - 1 for v in last]]
cov["ziraoui_z13"] = {
    "independent_key_gives_published_row": row == "DREA?A?O??EDO",
    "steps_inside_narrow": all(allowed("ziraoui_z13", s, p[s]) for s in
                               ("key", "letter_to_digit", "dial_CIRC8", "dial_HOOK_T", "differences", "trifid_grouping")),
    "result": result, "result_as_published": result == p["result"],
    "readings_as_published": {
        "drop_last_letter": result[:-1] == p["readings"]["drop_last_letter"],
        "last_group_one_trit_changed_as_published":
            result[:-1] + letter(fixed[0]) == p["readings"]["last_group_one_trit_changed_as_published"],
        "last_group_shifted_as_published":
            result[:-1] + letter(fixed[1]) == p["readings"]["last_group_shifted_as_published"]},
    "gate_without_differences": gate(digits_with(1)),
    "gate_with_aries_6": gate(gaps(digits_with(6))),
}

# Ziraoui, Z32
p = settings["ziraoui_z32"]["published_path"]
row = read(p["key"], z32)
swapped = read(p["key"], ["TRI_DOT" if s == "TRI_FULL" else s for s in z32])
kept = [l for l in swapped if l != "?"]
d = [unit(l) for l in (x for x in row if x != "?")]
start = p["window_start_nulls_skipped"] - 1


def in_gate(q):
    hits = []
    for i in range(len(q) - 9):
        a, b = (int("".join(map(str, q[j:j + 5]))) / 1000 for j in (i, i + 5))
        for order, lat, lon in (("lat_lon", a, b), ("lon_lat", b, a)):
            if 41 <= lat <= 47 and 57 <= lon <= 63:
                hits.append([i + 1, order, lat, lon])
    return hits


cov["ziraoui_z32"] = {
    "independent_key_gives_published_row": row == "YNSETAI?DOBP?AORT" + "RDFNOPTIYRGAIWN",
    "steps_inside_narrow": all(allowed("ziraoui_z32", s, p[s]) for s in
                               ("key", "unresolved_symbols", "triangle_confusion", "letter_to_digit",
                                "window_length", "window_direction", "coordinate_order")),
    "digits_as_published": "".join(map(str, d[start:start + 10])) == p["digits"],
    "text_is_anagram_of_remaining_letters": Counter(kept[:start] + kept[start + 10:]) == Counter(p["text"]),
    "windows_in_author_gate_forward": in_gate(d),
    "windows_in_author_gate_backward": in_gate(d[::-1]),
}

# Baber and Foxon: published paths, compared with releves/replay.json
replay = json.loads((ROOT / "releves" / "replay.json").read_text(encoding="utf-8"))
cov["baber_z13"] = {"no_conflict_no_homophone": not replay["baber_z13"]["notebook_order_row2_reversed"]["conflicts"]
                    and not replay["baber_z13"]["notebook_order_row2_reversed"]["homophones"]}
cov["baber_z32"] = {"no_conflict": not replay["baber_z32"]["conflicts_direct_reading"]}
clash = replay["foxon_z32"]["conflicts_after_path"]
cov["foxon_z32"] = {"letters_to_change": sum(len(v) - max(Counter(l for *_, l in v).values()) for v in clash.values()),
                    "e_allowed": settings["foxon_z32"]["e"]}

path = ROOT / "definitions" / "check_fixed_key.json"
path.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps(out, indent=1, ensure_ascii=False))
