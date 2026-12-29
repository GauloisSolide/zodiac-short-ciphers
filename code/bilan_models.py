"""V between models (definitions.md, sections 7 and 12), narrow settings, equal model weights.

The two solutions of a cipher live in different formats, so the common prior gives half of its mass to each
format, uniform inside. Models: F (Ziraoui), C (Baber on Z13, Foxon on Z32), A1 (direct, homophones), M0 (unrelated).
"""
import json
import math
from collections import Counter

import bilan_common as b

b.check_frozen()
S = b.sigma_size()
load = lambda n: json.loads((b.OUT / (n + ".json")).read_text(encoding="utf-8"))
z13f, z13c, ph, z32f = load("ziraoui_z13"), load("baber_z13"), load("z32_phrases"), load("ziraoui_z32")
lift = lambda s: 2.0 ** -b.log2_falling(S, s)


def ell_mean(c, x, Ks):
    """Mean over K of the pattern likelihood, direct reading; 0 if x breaks an equality of c."""
    seen = {}
    for s, l in zip(c, x):
        if seen.setdefault(s, l) != l:
            return 0.0
    bcount = Counter(seen.values())
    return sum(math.prod(math.perm(K, v) for v in bcount.values()) / K ** len(x) for K in Ks) / len(Ks)


def random_text(n, s, Ks, letters=26):
    """Mean pattern likelihood when the plaintext letters are uniform: n uniform draws among 26K symbols."""
    return sum(math.exp(math.lgamma(letters * K + 1) - math.lgamma(letters * K - s + 1) - n * math.log(letters * K))
               for K in Ks if letters * K >= s) / len(Ks)


def table(models, targets, eps_values):
    """models: name -> (Z, Z0). targets: name -> (prior, {model: likelihood})."""
    out = {}
    for eps in eps_values:
        parts = {m: (1 - eps) * Z + eps * Z0 for m, (Z, Z0) in models.items()}
        den = sum(parts.values())
        out["epsilon_0 = %g" % eps] = {
            "model_shares": {m: v / den for m, v in parts.items()},
            "V": {t: (1 - eps) * p * sum(L.get(m, 0) for m in models) / den for t, (p, L) in targets.items()}}
    return out


eps = b.CFG["conventions"]["epsilon_0"]
out = {"S": S, "weights": "equal", "Z13": {}, "Z32": {}}
KS = {"uniform on 1..n": None, "uniform on 1..5": range(1, 6)}
c13, c32 = b.cipher("z13"), b.cipher("z32")
Fz = z13f["likelihood_narrow"]
cb = z13c["settings"]["narrow"]["identical"]
nX = cb["readings_in_list"]
A1_NAMES = ["EDDIERESENDES", "EARLEDESERRES"]  # the only two pairs admissible under A1, results/z13_counts
registered = json.loads((b.ROOT / "results" / "z13_counts" / "c2.json").read_text())
assert registered["corpora"]["full"]["observed"]["A1"] == 2 if "corpora" in registered else True
# Background for F: uniform 4-sign texts; the sum of L over all decodable texts is taken on the six results
for name, Ks in KS.items():
    K13, K32 = Ks or range(1, 14), Ks or range(1, 33)
    a1 = sum(ell_mean(c13, x, K13) for x in A1_NAMES) / nX * lift(8)
    p_short, p_long = 0.5 / z13f["settings"]["narrow"]["names"], 0.5 / nX
    none = S ** -13.0
    lk = {t: Fz["by_name"][t] for t in Fz["by_name"]}
    bg_c = math.perm(26, 8) / 26 ** 13 * lift(8)
    models = {"F_ziraoui": (0.5 * Fz["Z_uniform_prior"], z13f["background_narrow"]),
              "C_baber": (0.5 * cb["Z_uniform_prior"] * lift(8), bg_c),
              "A1": (0.5 * a1, random_text(13, 8, K13) * lift(8)), "M0": (none, none)}
    targets = {"KAY": (p_short, {"F_ziraoui": lk["KAY"], "M0": none}), "KAYE": (p_short, {"F_ziraoui": lk["KAYE"], "M0": none}),
               "MARVINMERRILL": (p_long, {"C_baber": cb["target_likelihood"] * lift(8), "M0": none})}
    out["Z13"][name] = table(models, targets, eps)
    v = z32f["settings"]["narrow"]
    cm, own = ph["common_model"][name], ph["V_own_model"][name]
    n_u = cm["texts"]
    zc = cm["Z_uniform_prior"]
    none = S ** -32.0
    from bilan_z32_lists import union_narrow, SOL
    la = {t: ell_mean(c32, x, K32) * lift(29) for t, x in SOL.items()}
    za = sum(ell_mean(c32, x, K32) for x in union_narrow) / n_u * lift(29)
    models = {"F_ziraoui": (0.5 * v["Z_uniform_prior"], v["background_sum_over_decodable"]),
              "C_foxon": (0.5 * zc * lift(29), random_text(32, 29, K32) * lift(29)),
              "A1": (0.5 * za, random_text(32, 29, K32) * lift(29)), "M0": (none, none)}
    targets = {"ziraoui": (0.5 / v["list_size"], {"F_ziraoui": v["likelihood_claimed"], "M0": none})}
    for t in SOL:
        targets[t] = (0.5 / n_u, {"C_foxon": cm["V"][t] * zc * n_u * lift(29), "A1": la[t], "M0": none})
    out["Z32"][name] = table(models, targets, eps)
# Wide setting of Z13 (epsilon_0 = 0): F, C and M0 only; the A1 count was not made on the wide name formats
w, cw = z13f["likelihood_wide"], z13c["settings"]["wide"]["identical"]
none, nW = S ** -13.0, z13f["settings"]["wide"]["names"]
models = {"F_ziraoui": (0.5 * w["Z_uniform_prior"], 0), "C_baber": (0.5 * cw["Z_uniform_prior"] * lift(8), 0), "M0": (none, 0)}
targets = {t: (0.5 / nW, {"F_ziraoui": w["by_name"][t], "M0": none}) for t in ("KAY", "KAYE")}
targets["MARVINMERRILL"] = (0.5 / cw["readings_in_list"], {"C_baber": cw["target_likelihood"] * lift(8), "M0": none})
out["Z13_wide"] = table(models, targets, [0.0])
# Z32, any setting: texts with the same coordinates and the same letters have the same likelihood, so V <= 1 / their number
same = [c for c in z32f["settings"]["narrow"]["coordinates"]
        if c["coordinates"] == "45609 58719" and c["letters"] == "".join(sorted("LABORDAYFINDNORTWEST"))][0]
out["Z32_ziraoui_bound"] = {"word_sets_same_letters": same["word_sets_unigram"], "ordered_same_letters": same["ordered_unigram"],
                            "V_upper_bound_ordered": 1 / same["ordered_unigram"], "V_upper_bound_word_sets": 1 / same["word_sets_unigram"]}
b.save("models", out)
print(json.dumps(out, indent=1))
