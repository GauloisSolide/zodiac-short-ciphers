"""C2: four-cell count of 13-letter names compatible with the Z13, predictions and uncertainty."""
import json, os
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from z13_core import *

SIM, CONF = CFG["simulation"], CFG["confidence"]


def chain(M):
    """First-order Markov model of a list of names of one length, as cumulative tables."""
    T = np.zeros((26, 26))
    np.add.at(T, (M[:, :-1].ravel(), M[:, 1:].ravel()), 1)
    T[T.sum(1) == 0] = 1
    return T


def draw(M, model, rng, T=None):
    """Synthetic list with as many names of the same length. Letters: positional or Markov."""
    P = freq(M)
    X = np.empty_like(M)
    for j in range(M.shape[1]):
        u = rng.random(len(M))
        if model == "positional" or j == 0:
            c = np.cumsum(P[j]); c[-1] = 1.0 + 1e-9
            X[:, j] = np.searchsorted(c, u, side="right")
        else:
            c = np.cumsum(T / T.sum(1, keepdims=True), axis=1); c[:, -1] = 1.0 + 1e-9
            X[:, j] = (u[:, None] >= c[X[:, j - 1]]).sum(1)
    return X


def null_counts(F, L, model, reps, rng):
    """Direct-reading counts (homophones allowed) in synthetic first and last name lists."""
    ks = splits(F, L)
    # One transition table per list, pooled over lengths
    TF = sum(chain(F[k][1]) for k in ks if k > 1)
    TL = sum(chain(L[N - k][1]) for k in ks if N - k > 1)
    out = np.zeros(reps, dtype=np.int64)
    for k in ks:
        for r in range(reps):
            out[r] += join_count(draw(F[k][1], model, rng, TF), draw(L[N - k][1], model, rng, TL), EQUALITIES)
    return out


def summary(x, observed):
    lo, hi = np.quantile(x, [(1 - CONF) / 2, (1 + CONF) / 2])
    return {"mean": float(x.mean()), "variance": float(x.var(ddof=1)), "low": float(lo), "high": float(hi),
            "p_at_most_observed": float((1 + (x <= observed).sum()) / (1 + len(x))), "reps": len(x)}


def boot_task(hit, nf, nl, reps, seed):
    """Two-way bootstrap: resample both name lists, recount the admissible pairs."""
    rng, out = np.random.default_rng(seed), []
    for _ in range(reps):
        wf = rng.multinomial(nf, np.full(nf, 1 / nf))
        wl = rng.multinomial(nl, np.full(nl, 1 / nl))
        out.append(int((wf[hit[0]] * wl[hit[1]]).sum()))
    return out


def null_task(f, l, model, reps, seed):
    return null_counts(by_length(f), by_length(l), model, reps, np.random.default_rng(seed))


def corpus_report(first, last, seeds, pool):
    f, l = [n for n, _ in first], [n for n, _ in last]
    F, L = by_length(f), by_length(l)
    pairs = n_pairs(F, L)
    parts = SIM["parts"]  # fixed number of parts, so results do not depend on the machine
    rng = np.random.default_rng(seeds.spawn(1)[0])
    null_jobs = {m: [pool.submit(null_task, f, l, m, SIM["null_corpora"] // parts, s) for s in seeds.spawn(parts)]
                 for m in ("positional", "markov")}
    hits, codes_b1 = admissible_pairs(F, L)
    strings = {c: len({f[i] + l[j] for i, j in zip(*v)}) for c, v in hits.items()}
    total_strings = n_strings(F, L)
    obs = {c: len(v[0]) for c, v in hits.items()}
    tables = positional(F, L)
    pooled = sum(n * P for n, P in tables.values()) / pairs
    q = pooled.mean(0)
    uni = np.full(26, 1 / 26)

    pred = {"uniform": {}, "iid": {}, "positional_pooled": {}, "positional_split": {}}
    for c, inj in ((CELLS[0], True), (CELLS[1], False)):
        pred["uniform"][c] = pairs * p_direct(np.tile(uni, (N, 1)), inj)
        pred["iid"][c] = pairs * p_direct(np.tile(q, (N, 1)), inj)
        pred["positional_pooled"][c] = pairs * p_direct(pooled, inj)
        pred["positional_split"][c] = sum(n * p_direct(P, inj) for n, P in tables.values())
    for c, profs in ((CELLS[2], {PROFILE}), (CELLS[3], COARSE)):
        pred["uniform"][c] = pairs * p_transposition_iid(uni, profs)
        pred["iid"][c] = pairs * p_transposition_iid(q, profs)
    mc_se = {}
    for name, tab in (("positional_pooled", {0: (pairs, pooled)}), ("positional_split", tables)):
        p, se = mc_transposition(tab, SIM["monte_carlo_draws"], rng)
        pred[name].update({CELLS[2]: pairs * p[0], CELLS[3]: pairs * p[1]})
        mc_se[name] = {CELLS[2]: pairs * se[0], CELLS[3]: pairs * se[1]}

    # Shuffle null: keep each pair's letters, permute them uniformly over the 13 positions
    rate = {code(p): shuffle_rates(p) for p in COARSE}
    pred["shuffle"] = {CELLS[i]: sum(n * rate[c][i] for c, n in codes_b1.items()) for i in (0, 1)}
    pred_strings = {c: pred["uniform"][c] * total_strings / pairs for c in CELLS}

    # Uncertainty: exact Poisson for direct cells, two-way bootstrap over both lists for the others
    ci = {c: garwood(obs[c], CONF) for c in CELLS[:2]}
    boot_jobs = {c: [pool.submit(boot_task, hits[c], len(f), len(l), SIM["bootstrap"] // parts, s)
                     for s in seeds.spawn(parts)] for c in CELLS[2:]}
    boot = {c: [x for j in jobs for x in j.result()] for c, jobs in boot_jobs.items()}
    ci.update({c: tuple(np.quantile(b, [(1 - CONF) / 2, (1 + CONF) / 2])) for c, b in boot.items()})

    k = obs[CELLS[1]]
    ratio = {"B1/A1": {"value": obs[CELLS[3]] / k if k else None,
                            "low": obs[CELLS[3]] / ci[CELLS[1]][1],
                            "high": obs[CELLS[3]] / ci[CELLS[1]][0] if k else None},
             "B0/A0": {"value": obs[CELLS[2]] / obs[CELLS[0]] if obs[CELLS[0]] else None,
                           "low": obs[CELLS[2]] / ci[CELLS[0]][1],
                           "high": None if not obs[CELLS[0]] else obs[CELLS[2]] / ci[CELLS[0]][0]},
             "B1/B0": obs[CELLS[3]] / obs[CELLS[2]]}
    nulls = {m: summary(np.concatenate([j.result() for j in jobs]), k) for m, jobs in null_jobs.items()}
    lam = {m: pred[m][CELLS[1]] for m in pred}
    # Each equality alone, then the count when it is dropped (robustness to one misread symbol)
    eq = []
    for i, (a, b) in enumerate(EQUALITIES):
        eq.append({"equality": "L%d=L%d" % (a + 1, b + 1),
                   "alone_observed": join_total(F, L, [(a, b)]),
                   "alone_uniform": pairs / 26,
                   "alone_positional": sum(n * float((P[a] * P[b]).sum()) for n, P in tables.values()),
                   "count_if_dropped": join_total(F, L, [e for j, e in enumerate(EQUALITIES) if j != i])})
    return hits, {"first": len(f), "last": len(l), "pairs": pairs, "strings": total_strings, "observed": obs, "observed_strings": strings,
                  "predicted_uniform_strings": pred_strings, "predicted": pred,
                  "mc_standard_error": mc_se, "interval": {c: [float(x) for x in v] for c, v in ci.items()},
                  "ratio": ratio, "null": nulls,
                  "poisson_p_at_most_observed": {m: poisson_cdf(k, x) for m, x in lam.items()},
                  "equalities": eq,
                  "names_direct": [f[i] + " " + l[j] for i, j in zip(*hits[CELLS[1]])],
                  "join_direct_homophones": join_total(F, L)}


def variant_task(names, split):
    F, L = (by_length(x) for x in names)
    return variant_counts(F, L, read_symbols(split))


def middle_initial(f, l):
    """Direct reading of first name + free middle initial + last name (13 letters in all)."""
    triples = 0
    F, L = by_length(f), by_length(l)
    for k in sorted(F):
        m = N - 1 - k
        if m not in L:
            continue
        for a in range(26):
            FM = np.hstack([F[k][1], np.full((len(F[k][1]), 1), a)])
            triples += join_count(FM, L[m][1], EQUALITIES)
    return triples


def main():
    seeds = np.random.SeedSequence(SIM["seed"]).spawn(2)
    pool = ProcessPoolExecutor(os.cpu_count())
    first, last = load_names()
    res = {"profile": PROFILE, "arrangements_R": round(1 / shuffle_rates(PROFILE)[0]), "symbols": len(SYMBOLS), "independent_equalities": len(EQUALITIES),
           "equality_classes": len(CLASSES), "z13_status": CFG["z13"]["status"], "corpora": {}}
    for seed, name, sub in zip(seeds, ("full", "nonzero"), (last, [x for x in last if x[1] > 0])):
        hits, r = corpus_report(first, sub, seed, pool)
        res["corpora"][name] = r
        print(name, r["pairs"], r["observed"], r["names_direct"])
        if name == "full":
            t1, t2 = CFG["annex"]["top_first"], CFG["annex"]["top_last"]
            i, j = hits[CELLS[2]]
            res["annex"] = {"middle_initial_direct": middle_initial([n for n, _ in first], [n for n, _ in last]),
                            "top_first": t1, "top_last": t2, "top_profile_b": int(((i < t1) & (j < t2)).sum())}
    lists = ([n for n, _ in first], [n for n, _ in last])
    alt = {"reading used": [], **CFG["z13"]["alternatives"]}
    jobs = {k: pool.submit(variant_task, lists, v) for k, v in alt.items()}
    res["readings"] = {k: {"symbols": len(read_symbols(alt[k])), "counts": j.result()} for k, j in jobs.items()}
    ref = "MARVINMERRILL"  # name discussed in register entry R2
    prof = tuple(sorted(Counter(ref).values(), reverse=True))
    res["marvin_merrill"] = {
        "profile": prof, "direct": all(ref[a] == ref[b] for a, b in EQUALITIES),
        "equalities_met": sum(ref[a] == ref[b] for a, b in EQUALITIES), "transposition": prof == PROFILE}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "c2.json").write_text(json.dumps(res, indent=1))
    print("C2 done")


if __name__ == "__main__":
    main()
