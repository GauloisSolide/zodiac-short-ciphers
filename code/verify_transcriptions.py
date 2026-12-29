#!/usr/bin/env python3
"""Check the Z13 and Z32 transcriptions against registry entries I1, I2, I4,
and show how the C1 balance depends on the entropy value (I3).

Run: python3 code/verify_transcriptions.py
"""
import csv
import math
from collections import Counter, defaultdict
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
LOG26 = math.log2(26)


def load(name):
    with open(DATA / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def classes(rows):
    pos = defaultdict(list)
    for r in rows:
        pos[r["symbol_id"]].append(int(r["pos"]))
    return pos


def check(label, got, want):
    print(f"{'OK ' if got == want else 'FAIL'} {label}: got {got}, expected {want}")
    return got == want


def balance(n, s, h):
    """C1 model: n*(log2 26 - H) - s*log2 26."""
    return n * (LOG26 - h) - s * LOG26


z13, z32 = load("z13.csv"), load("z32.csv")
c13, c32 = classes(z13), classes(z32)
ok = True

print("Z13:", " ".join(r["glyph"] for r in z13))
ok &= check("Z13 length", len(z13), 13)
ok &= check("Z13 distinct symbols", len(c13), 8)
ok &= check("Z13 repeated positions (I1)",
            sorted(p for p in c13.values() if len(p) > 1),
            [[1, 12], [3, 11], [5, 7, 9], [8, 13]])
ok &= check("Z13 repeat profile", sorted(Counter(r["symbol_id"] for r in z13).values()),
            [1, 1, 1, 1, 2, 2, 2, 3])
base = len(c13)
print(f"     if one of 5/7/9 differs: {base + 1} distinct; if all differ: {base + 2}")

print("Z32:", " ".join(r["glyph"] for r in z32))
ok &= check("Z32 length", len(z32), 32)
ok &= check("Z32 line lengths", [sum(r["line"] == k for r in z32) for k in "12"], [17, 15])
ok &= check("Z32 distinct symbols", len(c32), 29)
print("     Z32 repeated positions:",
      {k: v for k, v in c32.items() if len(v) > 1})

ok &= check("Z408 key symbols (I4)",
            sum(int(r["n_symbols"]) for r in load("z408_key_counts.csv")), 54)

# Shannon 1951: N=100 bounds (27-letter alphabet, p. 64), factor 4.5/5.5 (p. 54).
k = 4.5 / 5.5
lo26, hi26 = 0.6 / k, 1.3 / k
print(f"\nShannon N=100 bounds, 27 letters: 0.6 to 1.3; 26-letter equivalent: "
      f"{lo26:.2f} to {hi26:.2f} bits/letter")
print("C1 balance in bits, by entropy H (26-letter)")
ciphers = {"Z408": (408, 54), "Z340": (340, 63), "Z32": (32, 29), "Z13": (13, 8)}
hs = [lo26, 1.0, 1.5, hi26, 2.3]
print("cipher " + "".join(f"  H={h:4.2f}" for h in hs) + "   zero at H=")
for name, (n, s) in ciphers.items():
    print(f"{name:6s} " + "".join(f"{balance(n, s, h):+8.1f}" for h in hs)
          + f"   {LOG26 * (1 - s / n):.2f}")

print("\nALL CHECKS PASSED" if ok else "\nSOME CHECKS FAILED")
raise SystemExit(0 if ok else 1)
