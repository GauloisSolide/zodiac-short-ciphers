"""Baber, Z13: family C with enumerated grid transpositions, no homophones (settings baber_z13)."""
import math
import subprocess
import tarfile
import tempfile
from collections import Counter
from itertools import permutations
from pathlib import Path

import bilan_common as b

b.check_frozen()
FORMATS = ["first+last", "first+middle+last", "first+initial+last", "initial+middle+last"]
TARGET = "MARVINMERRILL"
READ = b.readings_z13()


def path(order, null_cell, reverse):
    """Cipher positions (0-based) read after filling a 2 x 7 grid and sorting columns by label."""
    cells = list(range(13))
    cells.insert(null_cell - 1, None)
    r1, r2 = cells[:7], cells[7:]
    if reverse:
        r2 = r2[::-1]
    column = sorted(range(7), key=lambda i: order[i])
    return tuple(p for row in (r1, r2) for p in (row[i] for i in column) if p is not None)


def code(seq):
    first, out = {}, 0
    for j, v in enumerate(seq):
        out |= (first.setdefault(v, j) + 1) << (4 * j)
    return out


def profile_key(seq):
    return sum(1 << (4 * (m - 1)) for m in Counter(seq).values())


def keyword_orders():
    """Column orders given by the declared word list: first, last or all copies of a letter; direct or inverted."""
    found = set()
    for row in b.rows(b.LISTS / "keywords.csv.gz"):
        w = row["word"]
        for rule in ("first", "last", "all"):
            idx = (range(len(w)) if rule == "all" else
                   sorted({(w.index if rule == "first" else w.rindex)(ch) for ch in set(w)}))
            ranked = sorted(idx, key=lambda i: (w[i], i))[:7]
            if len(ranked) < 7:
                continue
            label = {i: r + 1 for r, i in enumerate(ranked)}
            order = tuple(label[i] for i in sorted(ranked))
            found.add(order)
            found.add(tuple(order.index(r) + 1 for r in range(1, 8)))
    return found


ORDERS = list(permutations(range(1, 8)))
keywords = keyword_orders()
assert (6, 5, 1, 2, 3, 7, 4) in keywords
T = {"narrow": {path(o, 7, True) for o in ORDERS},
     "wide": {path(o, c, r) for o in ORDERS for c in range(1, 15) for r in (True, False)},
     "narrow, keyword orders only": {path(o, 7, True) for o in keywords}}
delta = b.CFG["conventions"]["delta_name_frequency_percent"]
with tarfile.open(b.ROOT / "data" / "raw" / "names-0.3.0.tar.gz") as tar:
    names = []
    for part in ("dist.male.first", "dist.all.last"):
        text = tar.extractfile("names-0.3.0/names/" + part).read().decode("ascii")
        names.append([(l.split()[0], max(float(l.split()[1]), delta)) for l in text.splitlines()])
freq = [dict(n) for n in names]

exe = Path(tempfile.mkdtemp()) / "names"
subprocess.run(["g++", "-O3", "-march=native", "-pthread", "-o", exe, b.ROOT / "code" / "bilan_names.cpp"], check=True)
out = {"target": TARGET, "keyword_column_orders": len(keywords), "column_orders": len(ORDERS), "settings": {}}
for setting, paths in T.items():
    if setting != "narrow" and paths == T["narrow"]:  # same set of transpositions: same result
        out["settings"][setting] = out["settings"]["narrow"]
        continue
    weight, info = {}, {}
    for r, (label, c) in enumerate(READ.items()):
        pats = Counter(code([c[p] for p in t]) for t in paths)
        info[label] = {"transpositions": len(paths), "patterns": len(pats), "s": len(set(c))}
        for k, m in pats.items():
            weight.setdefault(k, [0.0] * 5)[r] = m / len(paths)
    lines = [str(len(weight)), " ".join(str(profile_key(c)) for c in READ.values())]
    lines += ["%d %s" % (k, " ".join("%.9g" % x for x in v)) for k, v in weight.items()]
    for n in names:
        lines += [str(len(n))] + ["%s %.6g" % x for x in n]
    text = subprocess.run([exe], input="\n".join(lines), capture_output=True, text=True, check=True).stdout
    table = [list(map(float, l.split())) for l in text.splitlines()]
    use = range(4) if setting == "wide" else [0]
    res = {}
    for r, label in enumerate(READ):
        c, n = READ[label], 13
        s = info[label]["s"]
        mu = Counter(c).values()
        R = math.factorial(n) / math.prod(map(math.factorial, mu)) / math.prod(map(math.factorial, Counter(mu).values()))
        X = sum(table[f][1] for f in use)
        cols = [table[f][3 + 5 * r: 8 + 5 * r] for f in use]
        b0, adm, lik = (sum(v[i] for v in cols) for i in range(3))
        D = info[label]["patterns"] * math.perm(26, s)
        e_unif = X * D / 26 ** n
        lt = weight.get(code(TARGET), [0.0] * 5)[r]
        fx, gx = freq[0]["MARVIN"], freq[1]["MERRILL"]
        # nominal prior: equal weight on formats, product of frequencies normalised inside each format
        z_nom = sum(table[f][7 + 5 * r] / table[f][2] for f in use) / len(use)
        p_nom = fx * gx / table[0][2] / len(use)
        res[label] = {**info[label], "readings_in_list": X, "admissible": adm, "admissible_free_transposition_B0": b0,
                      "Lambda_bits": math.log2(D), "expected_uniform": e_unif, "balance_bits": -math.log2(e_unif),
                      "expected_shuffled_letters": b0 * info[label]["patterns"] / R,
                      "target_admissible": lt > 0, "target_likelihood": lt,
                      "Z_uniform_prior": lik / X, "V_uniform_prior": lt / lik if lik else None,
                      "Z_name_prior": z_nom, "V_name_prior": p_nom * lt / z_nom if z_nom else None,
                      "p_target_uniform": 1 / X, "p_target_name": p_nom,
                      "admissible_by_format": {FORMATS[f]: table[f][4 + 5 * r] for f in use}}
    out["settings"][setting] = res
b.save("baber_z13", out)
for s, v in out["settings"].items():
    for l, x in v.items():
        print(s, "|", l, {k: x[k] for k in ("patterns", "readings_in_list", "admissible", "expected_uniform", "expected_shuffled_letters", "balance_bits", "V_uniform_prior", "V_name_prior")})
print(len(keywords), "keyword orders")
