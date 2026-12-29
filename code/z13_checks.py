"""Adversarial checks: recompute key results by other methods, without the functions that produced them."""
import json, random
from collections import Counter, defaultdict
from z13_core import CFG, COARSE, OUT, PROFILE, SYMBOLS, N, load_names, shuffle_rates


def can_merge(parts, target):
    """Literal test: can the symbol multiplicities be dealt out to letters with these multiplicities?"""
    if not parts:
        return not any(target)
    return any(can_merge(parts[1:], target[:i] + (t - parts[0],) + target[i + 1:])
               for i, t in enumerate(target) if t >= parts[0])


def main():
    c2 = json.loads((OUT / "c2.json").read_text())
    full = c2["corpora"]["full"]
    first, last = load_names()
    f, l = [n for n, _ in first], [n for n, _ in last]
    checks = {}
    # 1. Direct count by the independent join
    checks["direct count: scan equals join"] = full["observed"]["A1"] == full["join_direct_homophones"]
    # 2. Listed names: rebuild a key symbol by symbol, in plain Python
    def key_exists(text):
        return all(len({text[p] for p in s}) == 1 for s in SYMBOLS)
    checks["every listed name has an explicit key"] = all(key_exists(x.replace(" ", "")) for x in full["names_direct"])
    # 3. Merging rule: closure of pairwise merges equals literal assignment, over all partitions of N
    def partitions(n, m):
        if n == 0:
            yield ()
        for x in range(min(n, m), 0, -1):
            for r in partitions(n - x, x):
                yield (x,) + r
    checks["merged profiles: closure equals assignment"] = \
        {p for p in partitions(N, N) if can_merge(PROFILE, p)} == COARSE
    # 4. Transposition counts: group anagram classes, plain Python, full corpus
    A, B = defaultdict(Counter), defaultdict(Counter)
    for src, dst in ((f, A), (l, B)):
        for n in src:
            if len(n) < N:
                dst[len(n)]["".join(sorted(n))] += 1
    inj = hom = 0
    memo = {}
    for k in A:
        lasts = [(Counter(s), c) for s, c in B.get(N - k, {}).items()]
        for s, cf in A[k].items():
            base = Counter(s)
            for cnt, cl in lasts:
                d = dict(cnt)
                for ch, m in base.items():
                    d[ch] = d.get(ch, 0) + m
                p = tuple(sorted(d.values(), reverse=True))
                if p not in memo:
                    memo[p] = (p == PROFILE, p in COARSE)
                if memo[p][0]:
                    inj += cf * cl
                if memo[p][1]:
                    hom += cf * cl
    checks["transposition, no homophones: second method"] = inj == full["observed"]["B0"]
    checks["transposition, homophones: second method"] = hom == full["observed"]["B1"]
    # 5. Nesting of the four cells
    o = full["observed"]
    checks["cells are nested"] = (o["A0"] <= o["A1"] <= o["B1"]
                                  and o["A0"] <= o["B0"] <= o["B1"])
    checks["variant code reproduces the main counts"] = c2["readings"]["reading used"]["counts"] == o
    # The register's own list of equalities (entry I1) against the independent transcription
    checks["transcription matches register entry I1"] = \
        {tuple(p + 1 for p in s) for s in SYMBOLS if len(s) > 1} == {(1, 12), (3, 11), (8, 13), (5, 7, 9)}
    # 6. Simulated positional corpora average to the closed-form prediction (4 standard errors)
    for name, r in c2["corpora"].items():
        z = r["null"]["positional"]
        se = (z["variance"] / z["reps"]) ** 0.5
        checks["simulated mean equals closed form (%s)" % name] = \
            abs(z["mean"] - r["predicted"]["positional_split"]["A1"]) < 4 * se
    # 7. Shuffle rates against brute-force shuffling of one admissible and one merged profile
    rng = random.Random(CFG["simulation"]["seed"])
    for prof in (PROFILE, tuple(sorted(Counter("EDDIERESENDES").values(), reverse=True))):
        text = [i for i, m in enumerate(prof) for _ in range(m)]
        t, hit = 400000, 0
        for _ in range(t):
            rng.shuffle(text)
            hit += key_exists(text)
        p = shuffle_rates(prof)[1]
        checks["shuffle rate %s" % (prof,)] = abs(hit - t * p) < 5 * (t * p + 1) ** 0.5
    checks["B0 over R equals shuffle prediction for A0"] = all(
        abs(r["observed"]["B0"] / c2["arrangements_R"] - r["predicted"]["shuffle"]["A0"]) < 1e-9
        for r in c2["corpora"].values())
    (OUT / "checks.json").write_text(json.dumps(checks, indent=1))
    for k, v in checks.items():
        print("PASS" if v else "FAIL", k)
    if not all(checks.values()):
        raise SystemExit("A check failed")


if __name__ == "__main__":
    main()
