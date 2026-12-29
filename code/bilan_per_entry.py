"""Balance per list entry: what the cipher imposes on ONE candidate, without the size of the list.
For a list X with an expected number E of accidental matches, the balance is -log2(E) and the balance per entry is
-log2(E / |X|). For texts of one length n over 26 letters it equals n log2(26) - Lambda. When a list mixes lengths it is
an average over the list, so each length is given as well. Reads results/bilan/*.json; recounts by a second route where
one exists. Also gives the column orders under which MARVINMERRILL fits Z13 (the 2 of 2/14851).
Run with: python3 code/bilan_per_entry.py. Writes results/bilan/per_entry.json and a readable table, results/bilan/PER_ENTRY.md."""
import json
import math
from collections import Counter, defaultdict
from itertools import permutations, product

import numpy as np

import bilan_common as b
import bilan_ziraoui_z13 as z13

b.check_frozen()
load = lambda n: json.loads((b.OUT / (n + ".json")).read_text(encoding="utf-8"))
bz, zz, z3, ph = (load(n) for n in ("baber_z13", "ziraoui_z13", "ziraoui_z32", "z32_phrases"))
WIDTHS = ("narrow", "wide")
log2 = math.log2
out = {"definition": "minus log2 of the probability that one listed entry, replaced by a uniform text of its format, can be drawn"}


def close(x, y, tol=1e-6):
    assert abs(x - y) <= tol, (x, y)
    return x


# --- one length: Baber (both ciphers) and Foxon ----------------------------------------------------------------
c13, c32 = b.cipher("z13"), b.cipher("z32")
out["baber_z13"], out["baber_z32"], out["foxon_z32"] = {}, {}, {}
for w in WIDTHS:
    x = bz["settings"][w]["identical"]
    out["baber_z13"][w] = close(x["balance_bits"] + log2(x["readings_in_list"]), len(c13) * log2(26) - x["Lambda_bits"])
    x = ph["claims"]["baber"][w]
    out["baber_z32"][w] = close(x["balance_bits"] + log2(x["texts"]), (len(c32) - len(set(c32))) * log2(26))
    x = ph["claims"]["foxon"][w]
    out["foxon_z32"][w] = close(x["balance_bits"] + log2(x["texts"]), -log2(x["P_uniform_text_admissible"]))

# --- Ziraoui, Z13: names of 3 and 4 letters written with 27 signs ------------------------------------------------
out["ziraoui_z13"] = {}
for w in WIDTHS:
    results = sorted({int(c[0]) for c, _ in z13.results(z13.real_ranks(), w)} - {-1})
    words = ["".join(z13.SIGNS[v // 27 ** i % 27] for i in (3, 2, 1, 0)) for v in results]
    texts = set().union(*(z13.readings(t, w) for t in words))
    D3, D4 = (sum(len(t) == m for t in texts) for m in (3, 4))
    if w in z13.short and not b.withheld():
        X3, X4 = (sum(len(t) == m for t in z13.short[w]) for m in (3, 4))
    else:  # public archive: the balance needs the number of names of each length, not the names
        X3, X4 = (b.withheld()["short_names_by_length"][w][m] for m in ("3", "4"))
    # a name of 3 letters can be reached as 3 signs, or as 3 signs and a blank
    p3, p4 = D3 / 27 ** 3 + D4 / 27 ** 4, D4 / 27 ** 4
    x = zz["settings"][w]
    mean = close(-log2((X3 * p3 + X4 * p4) / (X3 + X4)), x["balance_bits"] + log2(x["names"]))
    # second route: count, among all 27^3 and 27^4 strings, those that some result yields under the author's readings
    table3, table4 = np.zeros(27 ** 3, bool), np.zeros(27 ** 4, bool)
    for t in texts:
        (table3 if len(t) == 3 else table4)[z13.code(t)] = True
    close(table3.mean() + table4.mean(), p3, 1e-12)
    out["ziraoui_z13"][w] = {"mean_over_list": mean, "names_of_3_letters": X3, "names_of_4_letters": X4,
                             "3_letters": -log2(p3), "4_letters": -log2(p4)}
gap = {w: out["ziraoui_z13"][w]["mean_over_list"] - out["baber_z13"][w] for w in WIDTHS}
out["z13_gap_ziraoui_minus_baber"] = {
    w: {"mean_over_list": gap[w], **{k: out["ziraoui_z13"][w][k] - out["baber_z13"][w] for k in ("3_letters", "4_letters")}} for w in WIDTHS}


# --- Ziraoui, Z32: an entry is a place (digits) and a phrase (letters); one value for each format --------------------
def recount(wide):
    """Strings that can be drawn before the condition on the place, format by format. Written apart from bilan_z32.cpp."""
    tri = ("TRI", "TRI_FULL", "TRI_DOT")
    seen = defaultdict(set)  # (window, remaining letters) -> digit strings, latitude first
    for name in (("z340", "z408") if wide else ("z340",)):
        key = b.key(name)
        for t1, t2 in (product(tri, tri) if wide else (("TRI", "TRI_FULL"), ("TRI", "TRI_DOT"))):
            letters = [key.get({"TRI": t1, "TRI_FULL": t2}.get(s, s)) for s in c32]
            for keep in ((False, True) if wide else (False,)):  # unread symbols dropped, or read as any digit
                row = [x for x in letters if x or keep]
                for size in ((6, 8, 10) if wide else (10,)):
                    for at in range(len(row) - size + 1):
                        window = row[at:at + size]
                        rest = Counter(x for x in letters if x)
                        rest.subtract(x for x in window if x)
                        rest = "".join(sorted(rest.elements()))
                        for rule in ((0, 1, 2) if wide else (0,)):
                            rank = lambda x: ord(x) - 64
                            val = [None if not x else (rank(x) % 10, (27 - rank(x)) % 10, (rank(x) - 1) % 9 + 1)[rule] for x in window]
                            num = np.zeros(1, np.int64)
                            back = np.zeros(1, np.int64)
                            for i, v in enumerate(val):
                                d = np.arange(10) if v is None else np.array([v])
                                num = (num[:, None] * 10 + d).ravel()
                                back = (back[:, None] + d * 10 ** i).ravel()
                            half = 10 ** (size // 2)
                            for n in (num, back):
                                for m in (n, n % half * half + n // half):
                                    seen[size, rest].update(m.tolist())
    total = defaultdict(float)
    for (size, rest), strings in seen.items():
        ways = math.factorial(len(rest)) / math.prod(map(math.factorial, Counter(rest).values()))
        total[size, len(rest)] += len(strings) * ways
    return total


out["ziraoui_z32"] = {}
for w in WIDTHS:
    S, cell = z3["settings"][w], {}
    second = recount(w == "wide")
    # the list is the same before and after the condition: formats of which no text passes the condition stay in the average
    size = {(f["digits"], f["letters"]): f["share_of_digit_strings_accepted"] * 10 ** f["digits"] * f["listed_phrases"] for f in S["by_format_before_condition"]}
    for k in ("before", "after"):
        F = S["by_format_%s_condition" % k]
        bits = {(f["digits"], f["letters"]): f["digits"] * log2(10) + f["letters"] * log2(26) - log2(f["decodable"]) for f in F}
        assert set(bits) <= set(size)
        E = sum(size[f] * 2 ** -bits[f] for f in bits)
        if k == "before":
            assert set(second) == set(bits)
            for f in bits:
                close(second[f] / next(x["decodable"] for x in F if (x["digits"], x["letters"]) == f), 1, 1e-9)
        cell[k + "_condition"] = {
            "lowest_over_formats": min(bits.values()), "highest_over_formats": max(bits.values()), "formats": len(bits),
            "mean_over_list": -log2(E / sum(size.values())), "balance_all_formats": -log2(E),
            "by_format": {"%d digits + %d letters" % f: v for f, v in bits.items()},
            "formats_with_no_text": ["%d digits + %d letters" % f for f in size if f not in bits]}
        close(-log2(E), S["balance_bits_%s_condition" % k])
    cell["recounted_before_condition"] = True
    out["ziraoui_z32"][w] = cell

# --- what the text may say -----------------------------------------------------------------------------------------
low = {w: min(out["ziraoui_z32"][w][k + "_condition"]["lowest_over_formats"] for k in ("before", "after")) for w in WIDTHS}
out["checks"] = {
    "z13_order_reverses": gap["narrow"] * gap["wide"] < 0, "z13_gap_below_one_bit": all(abs(g) < 1 for g in gap.values()),
    "z32_foxon_lowest_in_both": all(out["foxon_z32"][w] < min(out["baber_z32"][w], low[w]) for w in WIDTHS)}
assert all(out["checks"].values())

# --- the 2 of 2/14851: column orders under which MARVINMERRILL has the repetitions of Z13 -----------------------------
name = "MARVINMERRILL"
grid = [list(range(7)), list(range(7, 14))[::-1]]  # positions 1..13, null after position 6 (cell 7 of the first row)
cell_of = lambda i: None if i == 6 else i + 1 if i < 6 else i
found = []
for order in permutations(range(7)):
    pos = [cell_of(row[k]) for row in grid for k in order]
    pos = [p for p in pos if p]
    code = [c13[p - 1] for p in pos]
    if all((code[i] == code[j]) == (name[i] == name[j]) for i in range(13) for j in range(i)):
        label = [0] * 7
        for place, column in enumerate(order):
            label[column] = place + 1
        found.append({"column_labels": label, "columns_read": [k + 1 for k in order], "positions": pos})
published = b.json.loads(b.SETTINGS_PATH.read_text(encoding="utf-8"))["claims"]["baber_z13"]["published_path"]["column_labels"]
assert published in [f["column_labels"] for f in found]
other = [f for f in found if f["column_labels"] != published]
ref = next(f for f in found if f["column_labels"] == published)
moved = [[c for c, (x, y) in enumerate(zip(ref["column_labels"], f["column_labels"]), 1) if x != y] for f in other]
out["marvinmerrill_orders"] = {"published": published, "found": found, "columns_that_differ_from_the_published_order": moved,
                               "positions_exchanged": [sorted({p for p, q in zip(ref["positions"], f["positions"]) if p != q}) for f in other]}
assert len(found) == load("baber_v_exact")["narrow"]["t_claimed"]
b.save("per_entry", out)

# --- the same values, readable -----------------------------------------------------------------------------------------
v = lambda x: "none" if x is None else "%.1f" % x
t = ["# Balance per entry, format by format", "",
     "Written by `code/bilan_per_entry.py` from `per_entry.json`. Values in bits: what the cipher imposes on a single candidate, -log2(E/|X|), "
     "with E the expected number of accidental matches and |X| the size of the list. A lower value means a freer method.", "",
     "For a list that mixes several formats, Table 2 of the paper gives the average over the list: minus log2 of the average probability of an entry, "
     "and not the average of the values below.", "",
     "## Ziraoui, Z32", "",
     "An entry is a place, written with digits, together with a phrase. The condition is that the digits give coordinates in the accepted zone. "
     "\"none\": no text of this format passes the condition. These formats stay in the list, with probability zero, when the average is taken.", ""]
for w in WIDTHS:
    B, A = (out["ziraoui_z32"][w][k + "_condition"] for k in ("before", "after"))
    t += ["**%s setting**" % w.title(), "", "| Digits | Letters | Before the condition | After the condition |", "|---|---|---|---|"]
    for name_, x in sorted(B["by_format"].items(), key=lambda kv: (int(kv[0].split()[0]), int(kv[0].split()[3]))):
        t.append("| %s | %s | %s | %s |" % (name_.split()[0], name_.split()[3], v(x), v(A["by_format"].get(name_))))
    t += ["| | **Lowest** | %s | %s |" % (v(B["lowest_over_formats"]), v(A["lowest_over_formats"])),
          "| | **Highest** | %s | %s |" % (v(B["highest_over_formats"]), v(A["highest_over_formats"])),
          "| | **Average over the list (Table 2)** | %s | %s |" % (v(B["mean_over_list"]), v(A["mean_over_list"])), ""]
Z = out["ziraoui_z13"]
t += ["## Ziraoui, Z13", "", "| Names | Number, narrow | Narrow | Number, wide | Wide |", "|---|---|---|---|---|"]
for m in ("3", "4"):
    t.append("| %s letters | %d | %s | %d | %s |" % (m, Z["narrow"]["names_of_%s_letters" % m], v(Z["narrow"][m + "_letters"]), Z["wide"]["names_of_%s_letters" % m], v(Z["wide"][m + "_letters"])))
t += ["| **Average over the list (Table 2)** | | %s | | %s |" % tuple(v(Z[w]["mean_over_list"]) for w in WIDTHS), "",
      "## Lists with a single format", "", "| Proposal | Letters | Narrow | Wide |", "|---|---|---|---|"]
for label, k, c in (("Baber, Z13", "baber_z13", c13), ("Baber, Z32", "baber_z32", c32), ("Foxon, Z32", "foxon_z32", c32)):
    t.append("| %s | %d | %s | %s |" % (label, len(c), v(out[k]["narrow"]), v(out[k]["wide"])))
(b.OUT / "PER_ENTRY.md").write_text("\n".join(t) + "\n", encoding="utf-8")
print(json.dumps({k: v for k, v in out.items() if k != "ziraoui_z32"}, indent=1))
print(json.dumps({w: {k: {a: c for a, c in v.items() if a != "by_format"} if isinstance(v, dict) else v for k, v in x.items()} for w, x in out["ziraoui_z32"].items()}, indent=1))
