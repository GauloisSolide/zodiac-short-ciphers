#!/usr/bin/env python3
"""Check the formal definitions in definitions/definitions.md.

1. Exhaustive tests on toy sizes: support = admissibility, normalisation,
   nesting, profile characterisations, permutation identity.
2. Structural constants of the Z13, conditional on registry entry I1 (verified by image
   reading, with a reservation on circles 5, 7 and 9: variants are computed too).

Standard library only. Usage: python3 check_definitions.py [output.json]
"""
import json, sys
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, permutations, product
from math import comb, factorial, log2, perm, prod


def pattern(seq):
    """Restricted-growth form of the equality pattern of a sequence."""
    seen = {}
    return tuple(seen.setdefault(v, len(seen)) for v in seq)


def all_patterns(n):
    out = [()]
    for _ in range(n):
        out = [p + (i,) for p in out for i in range((max(p) + 1 if p else 0) + 1)]
    return out


def profile(seq):
    return tuple(sorted(Counter(seq).values(), reverse=True))


def merges_to(fine, coarse):
    """True if the parts of `fine` can be grouped into sums equal to `coarse`."""
    if not fine:
        return all(v == 0 for v in coarse)
    head, rest = fine[0], fine[1:]
    return any(coarse[i] >= head and
               merges_to(rest, coarse[:i] + (coarse[i] - head,) + coarse[i + 1:])
               for i in range(len(coarse)))


def T_direct(m):
    return [tuple(range(m))]


def T_free(m):
    return list(permutations(range(m)))


def admissible(c, x, a, inj, T, q, e):
    """Definition by explicit search over keys (deleted set, transposition, phi)."""
    n, m = len(c), len(x)
    if not 0 <= n - m <= q:
        return False
    for D in combinations(range(n), n - m):
        kept = [c[i] for i in range(n) if i not in D]
        syms = sorted(set(kept))
        maps = permutations(range(a), len(syms)) if inj else product(range(a), repeat=len(syms))
        for phi in maps:
            d = dict(zip(syms, phi))
            for t in T(m):
                if sum(d[kept[t[i]]] != x[i] for i in range(m)) <= e:
                    return True
    return False


def likelihood(c, x, a, K, T, q, e):
    """l_theta(pattern(c) | x) for a fixed number K of homophones per letter."""
    n, m = len(c), len(x)
    j = n - m
    if not 0 <= j <= q:
        return F(0)
    S, s, em, Tm, total = a * K + q, len(set(c)), min(e, m), T(m), F(0)
    for xp in product(range(a), repeat=m):
        d = sum(u != v for u, v in zip(x, xp))
        if d > em:
            continue
        w_err = F(1, (em + 1) * comb(m, d) * (a - 1) ** d)
        for D in combinations(range(n), j):
            kept = [c[i] for i in range(n) if i not in D]
            sp = len(set(kept))
            if sp > a * K:
                continue  # more symbols than the key can hold
            w_null = F(perm(S - sp, s - sp), S ** j)
            for t in Tm:
                owner, ok = {}, True
                for i in range(m):
                    if owner.setdefault(kept[t[i]], xp[i]) != xp[i]:
                        ok = False
                        break
                if not ok:
                    continue
                b, lam = Counter(owner.values()), Counter(xp)
                w_hom = prod((F(perm(K, b[l]), K ** lam[l]) for l in lam), start=F(1))
                total += w_err * w_null * w_hom
    return total / (len(Tm) * comb(n, j))


def toy_tests():
    r = {}
    # a) four cells against their combinatorial characterisations
    a, n, cnt = 4, 4, Counter()
    for c in all_patterns(n):
        for x in product(range(a), repeat=n):
            A0 = admissible(c, x, a, True, T_direct, 0, 0)
            A1 = admissible(c, x, a, False, T_direct, 0, 0)
            B0 = admissible(c, x, a, True, T_free, 0, 0)
            B1 = admissible(c, x, a, False, T_free, 0, 0)
            assert A0 == (pattern(x) == c)
            assert A1 == all(x[i] == x[k] for i in range(n) for k in range(i) if c[i] == c[k])
            assert B0 == (profile(x) == profile(c))
            assert B1 == merges_to(profile(c), profile(x))
            assert A0 <= A1 <= B1 and A0 <= B0 <= B1
            assert (A1 and B0) == A0
            cnt["A1_not_B0"] += A1 and not B0
            cnt["B0_not_A1"] += B0 and not A1
    assert cnt["A1_not_B0"] and cnt["B0_not_A1"]
    r["four_cells"] = dict(alphabet=a, n=n, status="ok", **cnt)
    # b) support = admissibility and normalisation, including nulls and errors
    a, n, runs = 3, 4, 0
    pats = all_patterns(n)
    for T in (T_direct, T_free):
        for q in (0, 1, 2):
            for e in (0, 1):
                for m in range(n - q, n + 1):
                    for x in product(range(a), repeat=m):
                        if pattern(x) != x:
                            continue  # letters are exchangeable: one x per pattern
                        for K, inj in ((1, True), (n, False)):
                            tot = F(0)
                            for c in pats:
                                l = likelihood(c, x, a, K, T, q, e)
                                assert (l > 0) == admissible(c, x, a, inj, T, q, e), (c, x, K, q, e)
                                tot += l
                            assert tot == 1, (x, K, q, e, tot)
                            runs += 1
    r["support_and_normalisation"] = dict(alphabet=a, n=n, distributions_checked=runs, status="ok")
    # c) l_B0 = 1/R(mu), and |Adm_B0| = R |Adm_A0| over all strings
    a, n = 4, 5
    for c in all_patterns(n):
        R = n_patterns(profile(c))
        strs = list(product(range(a), repeat=n))
        nA = sum(pattern(x) == c for x in strs)
        nB = sum(profile(x) == profile(c) for x in strs)
        assert nB == R * nA
        if nA:
            x = next(x for x in strs if pattern(x) == c)
            assert likelihood(c, x, a, 1, T_free, 0, 0) == F(1, R)
    r["R_identity"] = dict(alphabet=a, n=n, status="ok")
    return r


def n_patterns(mu):
    """Number R(mu) of set partitions of n positions with class sizes mu."""
    return factorial(sum(mu)) // (prod(map(factorial, mu)) *
                                  prod(map(factorial, Counter(mu).values())))


# Registry entry I1: equal positions of the Z13 (1-based), retained reading.
I1_CLASSES = [(1, 12), (3, 11), (8, 13), (5, 7, 9)]
# Reservation on I1: what changes if the three circles are not all the same symbol.
I1_VARIANTS = {"one_circle_differs": [(1, 12), (3, 11), (8, 13), (5, 7)],
               "all_circles_differ": [(1, 12), (3, 11), (8, 13)]}


def shape(classes, n=13):
    """Structural constants of an n-position pattern with the given repeated classes."""
    mu = tuple(sorted([len(k) for k in classes] + [1] * (n - sum(map(len, classes))),
                      reverse=True))
    R = n_patterns(mu)
    return dict(s=len(mu), profile=mu, repeated_classes=len(classes),
                independent_constraints=n - len(mu), R=R, log2_R=log2(R))


def z13():
    n = 13
    c = list(range(100, 100 + n))
    for cl in I1_CLASSES:
        for i in cl:
            c[i - 1] = cl[0]
    c = pattern(c)
    mu, s = profile(c), len(set(c))
    R = n_patterns(mu)
    out = dict(conditional_on="I1, retained reading (circles 5, 7, 9 identical)", n=n, s=s, profile=mu,
               repeated_classes=len(I1_CLASSES), independent_constraints=n - s,
               R=R, log2_R=log2(R),
               uniform_string_rate=dict(A1=26.0 ** (s - n), A0=perm(26, s) / 26 ** n))
    names = {}
    for name in ("EDDIERESENDES", "EARLEDESERRES", "MARVINMERRILL"):
        assert len(name) == n
        A1 = all(name[i] == name[k] for i in range(n) for k in range(i) if c[i] == c[k])
        names[name] = dict(distinct_letters=len(set(name)), A0=pattern(name) == c, A1=A1,
                           B0=profile(name) == mu, B1=merges_to(mu, profile(name)))
    out["names"] = names
    assert shape(I1_CLASSES)["R"] == R
    out["variants_if_reading_fails"] = {k: shape(v) for k, v in I1_VARIANTS.items()}
    return out


if __name__ == "__main__":
    res = dict(toy=toy_tests(), z13=z13())
    txt = json.dumps(res, indent=1)
    print(txt)
    if len(sys.argv) > 1:
        open(sys.argv[1], "w").write(txt + "\n")
