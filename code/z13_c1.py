"""C1: key-versus-redundancy balance, and its sensitivity to the entropy of the plaintext."""
import json, math
from z13_core import CFG, OUT, N, SYMBOLS, by_length, load_names, n_pairs, splits

A = math.log2(26)


def entropy_of_names(first, last):
    """Entropy (bits per letter) of a 13-letter 'first last' drawn from census frequencies."""
    w = {}
    for tag, names in (("f", first), ("l", last)):
        for n, p in names:
            if p > 0:
                w.setdefault((tag, len(n)), []).append(p)
    prod = [(sum(a), sum(b), a, b) for k in range(1, N) if (a := w.get(("f", k))) and (b := w.get(("l", N - k)))]
    Z = sum(a * b for a, b, _, _ in prod)
    H = 0.0
    for sa, sb, a, b in prod:
        # -sum p log p over a product block, with p = pa * pb / Z
        H -= (sb * sum(x * math.log2(x) for x in a) + sa * sum(x * math.log2(x) for x in b)) / Z
    return (H + math.log2(Z)) / N


def main():
    first, last = load_names()
    ent = CFG["entropy"]
    z = CFG["ciphers"]["Z13"]
    assert (z["n"], z["s"]) == (N, len(SYMBOLS)), "Z13 sizes disagree with the transcription"
    F, L = by_length([n for n, _ in first]), by_length([n for n, _ in last])
    L0 = by_length([n for n, p in last if p > 0])
    h_names = {
        "uniform_full": math.log2(n_pairs(F, L)) / N,
        "uniform_nonzero": math.log2(n_pairs(F, L0)) / N,
        "census_weighted": entropy_of_names(first, last),
    }
    out = {"log2_26": A, "entropy_status": ent["status"], "register_value": ent["register_value"],
           "name_entropy": h_names, "ciphers": {},
           "unicity_simple_substitution": math.log2(math.factorial(26)) / (A - ent["register_value"])}
    for name, c in CFG["ciphers"].items():
        n, s = c["n"], c["s"]
        bal = lambda h: n * (A - h) - s * A
        out["ciphers"][name] = {
            "n": n, "s": s, "status": c["status"], "key_bits": s * A,
            "redundancy_bits": n * (A - ent["register_value"]), "balance": bal(ent["register_value"]),
            "break_even_entropy": A * (1 - s / n),
            "grid": {str(h): bal(h) for h in ent["grid"]},
            "log2_factorial_n": math.lgamma(n + 1) / math.log(2),
            "balance_with_transposition": bal(ent["register_value"]) - math.lgamma(n + 1) / math.log(2)}
    n, s = CFG["ciphers"]["Z13"]["n"], CFG["ciphers"]["Z13"]["s"]
    sh = ent["shannon_1951"]
    num, den = sh["to_26_letters"]
    lo, hi = (h * num / den for h in sh["bounds_27"])
    points = {"short_context": sh["short_context"], "long_context": sh["long_context"], "bound_low_26": lo, "bound_high_26": hi}
    out["shannon"] = {k: {"entropy": h, "z13": n * (A - h) - s * A} for k, h in points.items()}
    out["z13_names"] = {k: {"entropy": h, "balance": n * (A - h) - s * A, "expected_spurious": 2 ** (s * A - n * (A - h))}
                        for k, h in h_names.items()}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "c1.json").write_text(json.dumps(out, indent=1))
    print("C1 done; Z13 balance %+.2f, break-even entropy %.3f" %
          (out["ciphers"]["Z13"]["balance"], out["ciphers"]["Z13"]["break_even_entropy"]))


if __name__ == "__main__":
    main()
