"""Ziraoui, Z13: fixed key and enumerated steps, model F (settings ziraoui_z13). Also exports the random keys
used for the chance rate, so that Z13 and Z32 can be judged on the same keys."""
import json
import math
from itertools import combinations, permutations

import numpy as np

import bilan_common as b

b.check_frozen()
SIGNS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ_"
Z13 = b.cipher("z13")
KEYS = {k: b.key(k) for k in ("z340", "z408")}
SIGMA_KNOWN = {"z340": 63, "z408": 54}
N_RANDOM = 400000
TRIT = np.array([[i // 9, i // 3 % 3, i % 3] for i in range(27)])
short = {s: b.short_names(s) for s in ("narrow", "wide")}
short = {s: names for s, names in short.items() if names is not None}  # the public archive has the wide list only
FULL = "narrow" in short
strict = sorted(r["token"] for r in b.rows(b.LISTS / "short_names_narrow.csv") if r["source_ids"] != "S3") if FULL else []


def to_digit(rank, rule):
    """rank is 1..26 (array); returns one digit."""
    if rule == "rank_unit":
        return rank % 10
    if rule == "reversed_rank_unit":
        return (27 - rank) % 10
    return (rank - 1) % 9 + 1  # digits added until one remains


OPT = {
    "narrow": {"key": ["z340"], "digit": ["rank_unit"], "hook": [1, 6], "diff": ["absolute"], "group": ["consecutive"]},
    "wide": {"key": ["z340", "z408"], "digit": ["rank_unit", "reversed_rank_unit", "digit_sum"], "hook": [1, 6, "PERP"],
             "diff": ["absolute", "next-prev", "prev-next"], "group": ["consecutive", "columns"]}}
# "none" for the differences leaves 13 digits, never a multiple of 3: the author's condition always fails.


def code(word):
    v = 0
    for ch in word:
        v = v * 27 + SIGNS.index(ch)
    return v


def readings(word, setting):
    """Plaintexts the author may read from a 4-sign result."""
    if setting == "narrow":
        g = TRIT[SIGNS.index(word[3])]
        out = {word, word[:3], word[:3] + SIGNS[18 + 3 * g[1] + g[2]]}
        if min(g) >= 1:
            out.add(word[:3] + SIGNS[9 * (g[0] - 1) + 3 * (g[1] - 1) + g[2] - 1])
        return out
    out = {word} | {word[:i] + word[i + 1:] for i in range(4)}
    return out | {word[:i] + c + word[i + 1:] for i in range(4) for c in SIGNS}


def results(letter_rank, setting, at_most=False, opt=None):
    """letter_rank: key -> array (batch, 13) of ranks (0 when the symbol is not in the key), plus PERP rank.
    Yields arrays (batch,) of 4-sign codes, -1 when the author's condition fails."""
    o = opt or OPT[setting]
    for k in o["key"]:
        ranks, perp = letter_rank[k]
        for rule in o["digit"]:
            base = to_digit(ranks, rule)
            for hook in o["hook"]:
                d = base.copy()
                d[:, [i for i, s in enumerate(Z13) if s == "CIRC8"]] = 4
                at = [i for i, s in enumerate(Z13) if s == "HOOK_T"]
                d[:, at] = to_digit(perp, rule)[:, None] if hook == "PERP" else hook
                for diff in o["diff"]:
                    g = d[:, 1:] - d[:, :-1]
                    g = np.abs(g) if diff == "absolute" else (g % 10 if diff == "next-prev" else -g % 10)
                    present = np.zeros((len(g), 10), bool)
                    present[np.arange(len(g))[:, None], g] = True
                    gate = present.sum(1) <= 3 if at_most else present.sum(1) == 3
                    order = np.cumsum(present, 1) - 1  # rank of each digit among those present
                    t = np.take_along_axis(order, g, 1)
                    for sigma in permutations(range(3)):
                        u = np.array(sigma)[np.clip(t, 0, 2)]
                        for grp in o["group"]:
                            v = u.reshape(-1, 4, 3) if grp == "consecutive" else u.reshape(-1, 3, 4).transpose(0, 2, 1)
                            signs = v @ np.array([9, 3, 1])
                            c = signs @ np.array([27 ** 3, 27 ** 2, 27, 1])
                            yield np.where(gate, c, -1), gate


def real_ranks():
    out = {}
    for k, key in KEYS.items():
        r = np.array([[ord(key[s]) - 64 if s in key else 0 for s in Z13]])
        out[k] = (r, np.array([ord(key["PERP"]) - 64]))
    return out


# lookup: 4-sign code -> does any reading give a listed name?
def lookup(words, setting):
    words = set(words)
    table = np.zeros(27 ** 4, bool)
    three = np.zeros(27 ** 3, bool)
    four = np.zeros(27 ** 4, bool)
    for w in words:
        if len(w) == 3:
            three[code(w)] = True
            four[code(w + "_")] = True  # a final blank sign is dropped
        else:
            four[code(w)] = True
    ids = np.arange(27 ** 4)
    s = np.stack([ids // 27 ** 3, ids // 27 ** 2 % 27, ids // 27 % 27, ids % 27], 1)
    pack = lambda cols: sum(c * 27 ** (len(cols) - 1 - i) for i, c in enumerate(cols))
    table |= four
    if setting == "narrow":
        table |= three[pack([s[:, 0], s[:, 1], s[:, 2]])]
        g = TRIT[s[:, 3]]
        table |= four[pack([s[:, 0], s[:, 1], s[:, 2], 18 + 3 * g[:, 1] + g[:, 2]])]
        ok = g.min(1) >= 1
        table |= ok & four[pack([s[:, 0], s[:, 1], s[:, 2], np.maximum(9 * (g[:, 0] - 1) + 3 * (g[:, 1] - 1) + g[:, 2] - 1, 0)])]
    else:
        cube = four.reshape(27, 27, 27, 27)
        for i in range(4):
            table |= three[pack([s[:, j] for j in range(4) if j != i])]
            table |= np.broadcast_to(cube.any(axis=i, keepdims=True), cube.shape).ravel()
    return table


def random_keys(rng, n):
    """Random reassignment of each key's letters to its symbols: arrays (n, symbols) of ranks."""
    out = {}
    for k, key in KEYS.items():
        letters = np.array([ord(v) - 64 for v in key.values()], dtype=np.int8)
        out[k] = rng.permuted(np.broadcast_to(letters, (n, len(letters))), axis=1)
    return out


def ranks_for(keys, k, symbols):
    col = {s: i for i, s in enumerate(KEYS[k])}
    out = np.zeros((len(keys[k]), len(symbols)), dtype=np.int64)
    for j, s in enumerate(symbols):
        if s in col:
            out[:, j] = keys[k][:, col[s]]
    return out


# --- likelihood under the narrow setting ------------------------------------------------------
def likelihoods(words):
    """L_F(c|x) for the real cipher: average over the options able to produce x of 1[f(c)=x]/|f^-1(x)|."""
    weight = {}
    for hook in OPT["narrow"]["hook"]:
        w = np.zeros(10)
        for letter in KEYS["z340"].values():
            w[to_digit(ord(letter) - 64, "rank_unit")] += 1
        w[4] += 1
        w[hook] += 1
        weight[hook] = w
    step = {g: np.array([[abs(i - j) == g for j in range(10)] for i in range(10)], float) for g in range(10)}
    triples = [t for t in combinations(range(10), 3)]
    real = [c[0] for c, _ in results(real_ranks(), "narrow")]  # hook x sigma

    def originals(x, reading):
        """4-sign results that the reading turns into x (x padded with a blank sign when it has 3 letters)."""
        full = [x] if len(x) == 4 else [x + "_"]
        if reading == "drop_last":
            return [x + s for s in SIGNS] if len(x) == 3 else []
        out = []
        for f in full:
            g = TRIT[SIGNS.index(f[3])]
            if reading == "as_is":
                out.append(f)
            elif reading == "one_trit" and g[0] == 2:
                out += [f[:3] + SIGNS[9 * a + 3 * g[1] + g[2]] for a in (0, 1)]
            elif reading == "shift" and max(g) <= 1:
                out.append(f[:3] + SIGNS[9 * (g[0] + 1) + 3 * (g[1] + 1) + g[2] + 1])
        return out

    cache = {}

    def preimages(word, hook, sigma):
        if (word, hook, sigma) not in cache:
            trits = np.concatenate([TRIT[SIGNS.index(ch)] for ch in word])
            total = 0.0
            if len(set(trits)) == 3:
                inverse = [sigma.index(t) for t in trits]
                for tri in triples:
                    v = weight[hook].copy()
                    for t in inverse:
                        v = (v @ step[tri[t]]) * weight[hook]
                        if not v.any():
                            break
                    total += v.sum()
            cache[word, hook, sigma] = total
        return cache[word, hook, sigma]
    out = {}
    for x in words:
        usable = hits = 0
        for h, hook in enumerate(OPT["narrow"]["hook"]):
            for s, sigma in enumerate(permutations(range(3))):
                got = real[h * 6 + s]
                for reading in ("as_is", "drop_last", "one_trit", "shift"):
                    orig = originals(x, reading)
                    size = sum(preimages(o, hook, sigma) for o in orig)
                    if size:
                        usable += 1
                        if got >= 0 and got in [code(o) for o in orig]:
                            hits += 1 / size
        out[x] = hits / usable if usable else 0.0
    return out


def wide_likelihood(names, list_size):
    """Same definition as likelihoods(), for the wide options. Sizes |f^-1(x)| by dynamic programming in blocks."""
    originals = {}
    for x in names:
        o = set()
        for f in ([x] if len(x) == 4 else [x + "_"]):
            o |= {f[:i] + c + f[i + 1:] for i in range(4) for c in SIGNS}
        dropped = {x[:i] + c + x[i:] for i in range(4) for c in SIGNS} if len(x) == 3 else set()
        same = {x if len(x) == 4 else x + "_"}
        originals[x] = {"as_is": sorted(same), "drop": sorted(dropped), "change": sorted(o)}
    words = sorted({w for v in originals.values() for g in v.values() for w in g})
    trits = np.array([np.concatenate([TRIT[SIGNS.index(ch)] for ch in w]) for w in words])  # (W, 12)
    index = {w: i for i, w in enumerate(words)}
    sizes, hits = {}, {}
    sigmas, triples = list(permutations(range(3))), np.array(list(combinations(range(10), 3)))
    diffs = {"absolute": lambda i, j: abs(i - j), "next-prev": lambda i, j: (j - i) % 10, "prev-next": lambda i, j: (i - j) % 10}
    steps = {n: np.array([[[float(f(i, j) == g) for j in range(10)] for i in range(10)] for g in range(10)]) for n, f in diffs.items()}
    full = np.array([len(set(t)) == 3 for t in trits])
    # sequence of gap ranks per word, grouping and sigma, without duplicates
    variants = []
    for grp in ("consecutive", "columns"):
        t = trits if grp == "consecutive" else trits.reshape(-1, 4, 3).transpose(0, 2, 1).reshape(-1, 12)
        for sg in sigmas:
            variants.append(((sg, grp), np.array([sg.index(v) for v in range(3)])[t]))
    allseq = np.concatenate([v for _, v in variants])
    uniq, back = np.unique(allseq, axis=0, return_inverse=True)
    back = back.reshape(len(variants), len(words))
    configs = {}
    for k in OPT["wide"]["key"]:
        for rule in OPT["wide"]["digit"]:
            for hook in OPT["wide"]["hook"]:
                w = np.zeros(10)
                for l in KEYS[k].values():
                    w[to_digit(ord(l) - 64, rule)] += 1
                w[4] += 1
                w[to_digit(ord(KEYS[k]["PERP"]) - 64, rule) if hook == "PERP" else hook] += 1
                configs[k, rule, hook] = w
    # share common prefixes: extend sequences one gap at a time
    pre = [np.unique(uniq[:, :m], axis=0, return_inverse=True) for m in range(1, 13)]
    for (cfg, w), diff in ((c, d) for c in configs.items() for d in diffs):
        tot = np.zeros(len(uniq))
        for tri in triples:
            M = steps[diff][tri] * w  # (3, 10, 10): from digit i to digit j, weighted by the symbols of j
            state = np.broadcast_to(w, (1, 10))
            parent = None
            for m in range(12):
                seqs, inv = pre[m]
                src = np.zeros(len(seqs), int)
                if m:
                    src[inv.ravel()] = pre[m - 1][1].ravel()
                new = np.empty((len(seqs), 10))
                for g in range(3):
                    sel = seqs[:, m] == g
                    new[sel] = state[src[sel]] @ M[g]
                state = new
            tot += state.sum(1)[pre[11][1].ravel()]
        sizes[cfg + (diff,)] = tot[back] * full  # (variants, words)
    real = {}
    it = results(real_ranks(), "wide")
    for k in OPT["wide"]["key"]:
        for rule in OPT["wide"]["digit"]:
            for hook in OPT["wide"]["hook"]:
                for diff in OPT["wide"]["diff"]:
                    for sg in sigmas:
                        for grp in ("consecutive", "columns"):
                            real[k, rule, hook, diff, sg, grp] = int(next(it)[0][0])
    vindex = {v: i for i, (v, _) in enumerate(variants)}
    out = {}
    for x, groups in originals.items():
        usable = got = 0
        for (k, rule, hook, diff, sg, grp), res in real.items():
            row = sizes[k, rule, hook, diff][vindex[sg, grp]]
            for o in groups.values():
                if o:
                    size = row[[index[w] for w in o]].sum()
                    if size:
                        usable += 1
                        got += (res in {code(w) for w in o}) / size if res >= 0 else 0
        out[x] = got / usable
    Z = sum(out.values())
    return {"by_name": out, "V": {k: v / Z for k, v in out.items()}, "Z_uniform_prior": Z / list_size}


def main():
    rng = np.random.default_rng(b.CFG["seed"])
    keys = random_keys(rng, N_RANDOM)
    out = {"random_keys": N_RANDOM, "settings": {}}
    flags = {}
    for setting in short:
        real = sorted({int(c[0]) for c, _ in results(real_ranks(), setting)} - {-1})
        words = ["".join(SIGNS[v // 27 ** i % 27] for i in (3, 2, 1, 0)) for v in real]
        D = set().union(*(readings(w, setting) for w in words))
        found = sorted({w.rstrip("_") for w in D} & set(short[setting]))
        X3, X4 = (sum(len(w) == m for w in short[setting]) for m in (3, 4))
        D3, D4 = (sum(len(w) == m for w in D) for m in (3, 4))
        # a listed 3-letter name can be reached as 3 signs or as 3 signs and a blank
        e = X3 * D3 / 27 ** 3 + (X4 + X3) * D4 / 27 ** 4
        n = N_RANDOM if setting == "narrow" else 40000
        rk = {k: (ranks_for(keys, k, Z13)[:n], ranks_for(keys, k, ["PERP"])[:n, 0]) for k in OPT[setting]["key"]}
        table = lookup(short[setting], setting)
        assert all(table[code(w)] == bool({r.rstrip("_") for r in readings(w, setting)} & set(short[setting])) for w in words)
        hit, passed = np.zeros(n, bool), np.zeros(n, bool)
        for c, gate in results(rk, setting):
            hit |= (c >= 0) & table[np.maximum(c, 0)]
            passed |= gate
        flags[setting] = hit
        p = hit.mean()
        out["settings"][setting] = {
            "names": len(short[setting]), "results": words if len(words) < 40 else len(words), "decodable_texts": len(D),
            "Lambda_bits": math.log2(len(D)), "admissible": len(found), "admissible_names": found if len(found) < 40 else found[:40],
            "expected_uniform": e, "balance_bits": -math.log2(e),
            "chance_rate": p, "chance_rate_se": math.sqrt(p * (1 - p) / n), "random_keys_used": n,
            "condition_met_rate": passed.mean(), "chance_rate_given_condition": p / passed.mean()}
        if setting == "narrow":
            t2 = lookup(strict, setting)
            h2 = np.zeros(n, bool)
            for c, _ in results(rk, setting):
                h2 |= (c >= 0) & t2[np.maximum(c, 0)]
            out["settings"][setting]["without_names_known_from_S3_only"] = {
                "names": len(strict), "admissible_names": sorted(set(found) & set(strict)), "chance_rate": h2.mean()}
            real2 = {int(c[0]) for c, _ in results(real_ranks(), setting, True)} - {-1}
            h3 = np.zeros(n, bool)
            for c, _ in results(rk, setting, True):
                h3 |= (c >= 0) & table[np.maximum(c, 0)]
            out["settings"][setting]["variant_at_most_three_digits"] = {
                "same_results_on_the_cipher": real2 == set(real), "chance_rate": h3.mean()}
            L = likelihoods(short["narrow"])
            Z = sum(L.values())
            out["likelihood_narrow"] = {"by_name": {k: v for k, v in L.items() if v}, "Z_uniform_prior": Z / len(L),
                                        "V": {k: v / Z for k, v in L.items() if v}}
    # choices opened one after the other, in the order of the author's text
    opt = {k: list(v) for k, v in OPT["narrow"].items()}
    n, ladder = 40000, []
    rk = {k: (ranks_for(keys, k, Z13)[:n], ranks_for(keys, k, ["PERP"])[:n, 0]) for k in KEYS}
    for step, field, reading, words in (
            ("published method", None, "narrow", "narrow"), ("+ key of Z340 or Z408", "key", "narrow", "narrow"),
            ("+ three letter-to-digit rules", "digit", "narrow", "narrow"), ("+ reading of position 10", "hook", "narrow", "narrow"),
            ("+ signed differences", "diff", "narrow", "narrow"), ("+ Trifid read by columns", "group", "narrow", "narrow"),
            ("+ any one letter dropped or changed", None, "wide", "narrow"), ("+ all short names of the census", None, "wide", "wide")):
        if field:
            opt[field] = OPT["wide"][field]
        if words not in short:
            continue
        table = lookup(short[words], reading)
        m = len(rk["z340"][0]) if words == "wide" else n
        hit = np.zeros(n, bool)
        for c, _ in results(rk, "wide", opt=opt):
            hit |= (c >= 0) & table[np.maximum(c, 0)]
        real = {int(c[0]) for c, _ in results(real_ranks(), "wide", opt=opt)} - {-1}
        D = set().union(*(readings("".join(SIGNS[v // 27 ** i % 27] for i in (3, 2, 1, 0)), reading) for v in real))
        ladder.append({"step": step, "Lambda_bits": math.log2(len(D)), "admissible": len({w.rstrip("_") for w in D} & set(short[words])),
                       "random_keys": n, "chance_rate": hit.mean(), "se": math.sqrt(hit.mean() * (1 - hit.mean()) / n)})
    out["steps_opened_in_turn"] = ladder
    out["likelihood_wide"] = wide_likelihood(out["settings"]["wide"]["admissible_names"], len(short["wide"]))
    # background: uniform texts of 4 signs (27^4); sum of L over every text the options can draw
    if FULL:
        texts = sorted(set().union(*(readings(w, "narrow") for w in out["settings"]["narrow"]["results"])))
        plain = sorted({t.rstrip("_") for t in texts if len(t.rstrip("_")) >= 3})
        out["background_narrow"] = sum(likelihoods(plain).values()) / 27 ** 4
    b.save("ziraoui_z13" if FULL else "ziraoui_z13_public", out)
    np.savez_compressed(b.TMP / "bilan_keys.npz", **flags, **keys)
    print(json.dumps(out, default=float))


if __name__ == "__main__":
    main()
