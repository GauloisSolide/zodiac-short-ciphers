#!/usr/bin/env python3
"""MARVINMERRILL on the Z13 through a 2x7 grid with one null: does reversing row 2 matter?

Independent of replay_published_claims.py. Reading rule: write the 13 symbols row by row in a
2x7 grid with one empty cell, optionally reverse row 2, permute the seven columns, read by rows
(or by columns), skip the empty cell. Both directions (order and inverse) are tested.
A fit = no symbol receives two letters. Usage: python3 check_boxperm_mm.py [output.json]
"""
import csv, json, sys
from itertools import permutations
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
Z13 = [r["symbol_id"] for r in csv.DictReader(open(ROOT / "data" / "z13.csv", encoding="utf-8"))]
NAME = "MARVINMERRILL"
KEY = (6, 5, 1, 2, 3, 7, 4)                      # published column labels
KEY_COLS = tuple(KEY.index(k) for k in range(1, 8))


def orders(null, rev2, cols):
    cells = list(range(13))
    cells.insert(null, None)
    rows = [cells[:7], cells[7:]]
    if rev2:
        rows[1] = rows[1][::-1]
    a, b = ([r[c] for c in cols] for r in rows)
    by_row = [x for x in a + b if x is not None]
    by_col = [x for pair in zip(a, b) for x in pair if x is not None]
    for o in (by_row, by_col):
        inv = [0] * 13
        for i, x in enumerate(o):
            inv[x] = i
        yield tuple(o)
        yield tuple(inv)


def fits(order):
    seen, back = {}, {}
    for pos, let in zip(order, NAME):
        if seen.setdefault(Z13[pos], let) != let:
            return None
        back.setdefault(let, set()).add(Z13[pos])
    return "simple" if all(len(v) == 1 for v in back.values()) else "homophonic"


out = {}
for rev2 in (False, True):
    allo = {o for null in range(14) for cols in permutations(range(7)) for o in orders(null, rev2, cols)}
    res = [fits(o) for o in allo]
    out["row2_reversed" if rev2 else "row2_as_written"] = {
        "distinct_orders": len(allo), "fits_simple": res.count("simple"),
        "fits_homophonic_only": res.count("homophonic")}
    published = next(orders(6, rev2, KEY_COLS))
    out["row2_reversed" if rev2 else "row2_as_written"]["published_key_null_end_row1"] = {
        "order_1based": [p + 1 for p in published], "fit": fits(published)}
text = json.dumps(out, indent=2)
print(text)
if len(sys.argv) > 1:
    open(sys.argv[1], "w").write(text + "\n")
