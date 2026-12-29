"""Writes every number of the paper: paper/numbers.tex (macros), paper/tab_balance.tex and paper/tab_trials.tex.
Run with: python3 code/paper_numbers.py. Reads the result files only; it computes nothing new except unit changes."""
import csv
import json
import math
import re
from collections import Counter

import bilan_common as b

b.check_frozen()  # stops if the settings or the lists changed since they were frozen
PAPER = b.ROOT / "paper"
load = lambda p: json.loads((b.ROOT / p).read_text(encoding="utf-8"))
bz, zz, z3, ph, mo, ve, vb = (load("results/bilan/%s.json" % n) for n in (
    "baber_z13", "ziraoui_z13", "ziraoui_z32", "z32_phrases", "models", "verify", "verify_balance"))
settings = load("definitions/claims_settings.json")["claims"]
defs = load("definitions/check_definitions.json")["z13"]
replay = load("releves/replay.json")


def group(x):
    return f"{int(round(x)):,}".replace(",", "{,}")


def sci(x, d=1):
    m, e = f"{x:.{d}e}".split("e")
    return r"%s\times 10^{%d}" % (m, int(e))


def signed(x):
    return ("+" if x > 0 else "-") + f"{abs(x):.1f}"


def percent(x, digits=2):
    """Percentage with a given number of significant digits; never rounds a share below one up to 100."""
    v = 100 * x
    if 99.9 < v < 100:
        return f"{math.floor(v * 100) / 100:.2f}\\%"
    decimals = max(0, digits - 1 - math.floor(math.log10(v)))
    return f"{v:.{decimals}f}\\%"


WORDS = "zero one two three four five six seven eight nine ten".split()
M = {}


def put(name, value, math_mode=True):
    assert name.isalpha() and name not in M, name
    M[name] = r"\ensuremath{%s}" % value if math_mode else value


# --- ciphers -----------------------------------------------------------------------------------
c13, c32 = b.cipher("z13"), b.cipher("z32")
r13 = [m for m in Counter(c13).values() if m > 1]
put("ThirteenLength", len(c13))
put("ThirteenSymbols", len(set(c13)))
put("ThirteenClasses", WORDS[len(r13)], False)
put("ThirteenConstraints", WORDS[len(c13) - len(set(c13))], False)
assert (len(c13), len(set(c13)), len(r13)) == (defs["n"], defs["s"], defs["repeated_classes"])
first = {}
put("ThirteenPattern", r"\;".join(str(first.setdefault(s, len(first) + 1)) for s in c13))
v = defs["variants_if_reading_fails"]
put("ThirteenSymbolsOneOff", v["one_circle_differs"]["s"])
put("ThirteenSymbolsAllOff", v["all_circles_differ"]["s"])
put("ThirtytwoLength", len(c32))
put("ThirtytwoSymbols", len(set(c32)))
lines = Counter(r["line"] for r in csv.DictReader((b.ROOT / "data/z32.csv").open(encoding="utf-8")))
put("ThirtytwoLineOne", lines["1"])
put("ThirtytwoLineTwo", lines["2"])
pairs = ph["cipher"]["repeated_pairs_1based"]
put("ThirtytwoPairs", r",\ ".join("(%d,%d)" % tuple(p) for p in pairs))
put("ThirtytwoPairCount", WORDS[len(pairs)], False)

# --- published methods ---------------------------------------------------------------------------
order = settings["baber_z13"]["published_path"]["column_labels"]
put("GridColumns", len(order))
put("GridOrder", r"\,".join(map(str, order)))
put("GridCells", 2 * len(order))
put("GridOrders", group(bz["column_orders"]))
put("ErrorsFoxon", WORDS[settings["foxon_z32"]["e"]], False)
put("ErrorsFoxonDigit", settings["foxon_z32"]["e"])
circles = [i + 1 for i, x in enumerate(c13) if x == "CIRC8"]
put("CirclePositions", "%d, %d and %d" % tuple(circles), False)
put("PathsFoxonWide", ph["claims"]["foxon"]["wide"]["transpositions"])
put("TrifidAssignments", WORDS[len(replay["ziraoui_z13"]["six_assignments_XYZ"])], False)
put("LettersAnagram", replay["ziraoui_z32"]["letters_left"])
put("DigitsWindow", len(replay["ziraoui_z32"]["coordinates_digits"]))
put("SymbolsDropped", WORDS[len(replay["ziraoui_z32"]["symbols_left_unread"])], False)

wide32 = settings["ziraoui_z32"]["steps"]["window_length"]["wide"]
put("WindowsWide", "%d, %d or %d" % tuple(wide32), False)
put("SchoolRadius", re.search(r"within (\d+) m of a school", settings["ziraoui_z32"]["plaintexts"]["narrow"])[1] + r"\,\mathrm{m}")
put("ShiftMax", re.search(r"shifted by 0 to (\d+)", settings["foxon_z32"]["transpositions"]["wide"])[1])

# --- lists of plaintexts ---------------------------------------------------------------------------
S = load("data/lists/summary.json")
BN, BW = bz["settings"]["narrow"]["identical"], bz["settings"]["wide"]["identical"]
PB, PF = ph["claims"]["baber"], ph["claims"]["foxon"]
ZN, ZW = zz["settings"]["narrow"], zz["settings"]["wide"]
TN, TW = z3["settings"]["narrow"], z3["settings"]["wide"]
put("NamePairs", group(BN["readings_in_list"]))
put("NameReadingsWide", group(BW["readings_in_list"]))
put("ShortNamesNarrow", ZN["names"])
put("ShortNamesWide", group(ZW["names"]))
put("PhrasesBaberNarrow", PB["narrow"]["texts"])
put("PhrasesBaberWide", group(PB["wide"]["texts"]))
put("PhrasesFoxonNarrow", WORDS[PF["narrow"]["texts"]], False)
put("PhrasesFoxonWide", group(PF["wide"]["texts"]))
put("DictionaryWords", group(S["dictionary_unigrams.csv.gz"]))

# --- S1 ------------------------------------------------------------------------------------------
put("BaberAdmNarrow", group(BN["admissible"]))
put("BaberAdmDistinct", group(vb["Baber Z13 narrow: admissible"]["distinct_strings"]))
put("BaberAdmWide", group(BW["admissible"]))
put("BaberVNarrow", sci(BN["V_uniform_prior"]))
put("BaberVWide", sci(BW["V_uniform_prior"]))
vx = load("results/bilan/baber_v_exact.json")
for setting, B in (("narrow", BN), ("wide", BW)):
    x = vx[setting]
    assert x["admissible_readings"] == B["admissible"] and abs(x["V_uniform_on_readings"] / B["V_uniform_prior"] - 1) < 1e-6
    put("BaberTSum" + setting.title(), group(x["sum_t_readings"]))
    put("BaberTClaimed" + setting.title(), x["t_claimed"])
other = [k for k in bz["settings"]["narrow"] if k != "identical"]
for setting in ("narrow", "wide"):
    T = bz["settings"][setting]
    assert T["identical"]["target_admissible"] and not any(T[k]["target_admissible"] for k in other)
    put("BaberAdmOtherMin" + setting.title(), group(min(T[k]["admissible"] for k in other)))
    put("BaberAdmOtherMax" + setting.title(), group(max(T[k]["admissible"] for k in other)))

# --- S2, S3 -----------------------------------------------------------------------------------------
put("FoxonRandomNarrow", percent(PF["narrow"]["P_uniform_text_admissible"], 3))
put("FoxonRandomWide", percent(PF["wide"]["P_uniform_text_admissible"]))
bound = mo["Z32_ziraoui_bound"]
put("FoxonBitsNarrow", "%.1f" % -math.log2(PF["narrow"]["P_uniform_text_admissible"]))
assert ve["Ziraoui Z32: word sets with the published letters"]["independent"] == bound["word_sets_same_letters"]
put("ZiraouiRivals", WORDS[bound["word_sets_same_letters"] - 1], False)
put("ZiraouiWordGroups", bound["word_sets_same_letters"])
put("ZiraouiOrderedPhrases", int(bound["ordered_same_letters"]))
put("ZiraouiVBound", percent(bound["V_upper_bound_ordered"]))
rivals = [t.split(" + ")[0] for t in TN["best_phrases_for_the_claimed_letters"]]
assert "ALBANY DID FOR" in rivals and "A BROADLY FIND" in rivals

# --- S4, S5 -------------------------------------------------------------------------------------------
new = ve["Ziraoui Z13 narrow: chance rate on new keys"]
CN, CW = z3["chance_rate"]["narrow, 1970"], z3["chance_rate"]["wide, any place"]
for name, p, se, n in (("ZThirteenNarrow", new["chance_rate"], new["se"], new["keys"]),
                       ("ZThirteenWide", ZW["chance_rate"], ZW["chance_rate_se"], ZW["random_keys_used"]),
                       ("ZThirtytwoNarrow", CN["chance_rate"], CN["se"], CN["random_keys"]),
                       ("ZThirtytwoWide", CW["chance_rate"], CW["se"], CW["random_keys"])):
    put("Chance" + name, percent(p, 3 if p > 0.01 else 2))
    put("ChanceError" + name, percent(se, 1))
    put("ChanceKeys" + name, group(n))

# --- S8: one random key, both ciphers ------------------------------------------------------------------------
for name, x in (("Narrow", CN), ("Wide", CW)):
    put("JointHits" + name, group(x["joint_hits"]))
    put("JointKeys" + name, group(x["random_keys"]))
vj = load("results/bilan/verify_joint.json")
assert all(vj[k]["same_keys_one_by_one"] and vj[k]["joint_second_code"] == x["joint_hits"] and vj[k]["keys"] == x["random_keys"]
           for k, x in (("narrow", CN), ("wide", CW)))
put("JointShareWide", percent(CW["joint_hits"] / CW["random_keys"], 3))

# --- S6, S7: balances --------------------------------------------------------------------------------------
ROWS = [  # label, claim key, narrow (Lambda, balance), wide (Lambda, balance)
    ("Z13", "Baber", "BaberThirteen", (BN["Lambda_bits"], BN["balance_bits"]), (BW["Lambda_bits"], BW["balance_bits"])),
    ("Z13", "Ziraoui", "ZiraouiThirteen", (ZN["Lambda_bits"], ZN["balance_bits"]), (ZW["Lambda_bits"], ZW["balance_bits"])),
    ("Z32", "Baber", "BaberThirtytwo", (PB["narrow"]["Lambda_bits"], PB["narrow"]["balance_bits"]), (PB["wide"]["Lambda_bits"], PB["wide"]["balance_bits"])),
    ("Z32", "Foxon", "FoxonThirtytwo", (PF["narrow"]["Lambda_bits"], PF["narrow"]["balance_bits"]), (PF["wide"]["Lambda_bits"], PF["wide"]["balance_bits"])),
    ("Z32", "Ziraoui, before condition", "ZiraouiThirtytwoBefore",
     (TN["Lambda_bits_before_condition"], TN["balance_bits_before_condition"]), (TW["Lambda_bits_before_condition"], TW["balance_bits_before_condition"])),
    ("Z32", "Ziraoui, after condition", "ZiraouiThirtytwoAfter",
     (TN["Lambda_bits_after_condition"], TN["balance_bits_after_condition"]), (TW["Lambda_bits_after_condition"], TW["balance_bits_after_condition"]))]
for _, _, name, nar, wid in ROWS[:3]:  # the others are quoted in the table only
    put("Balance" + name + "Narrow", signed(nar[1]))
    put("Balance" + name + "Wide", signed(wid[1]))
bal = {r[2]: (r[3][1], r[4][1]) for r in ROWS}
sizes = ((BN["readings_in_list"], ZN["names"]), (BW["readings_in_list"], ZW["names"]))
for i, setting in enumerate(("Narrow", "Wide")):  # how much of the gap on Z13 is the size of the two lists
    put("GapThirteen" + setting, "%.1f" % (bal["ZiraouiThirteen"][i] - bal["BaberThirteen"][i]))
    put("GapThirteenLists" + setting, "%.1f" % math.log2(sizes[i][0] / sizes[i][1]))
pe = load("results/bilan/per_entry.json")  # balance per list entry
assert all(pe["checks"].values())
PE13, PE32 = pe["ziraoui_z13"], pe["ziraoui_z32"]
low32 = lambda w: min(PE32[w][k]["lowest_over_formats"] for k in ("before_condition", "after_condition"))
for setting in ("narrow", "wide"):
    S_ = setting.title()
    put("EntryBaberThirteen" + S_, "%.1f" % pe["baber_z13"][setting])
    put("EntryZiraouiThirteen" + S_, "%.1f" % PE13[setting]["mean_over_list"])
    put("EntryZiraouiThree" + S_, "%.1f" % PE13[setting]["3_letters"])
    put("EntryZiraouiFour" + S_, "%.1f" % PE13[setting]["4_letters"])
    put("EntryFoxonThirtytwo" + S_, "%.1f" % pe["foxon_z32"][setting])
    put("EntryLowZiraouiThirtytwo" + S_, "%.1f" % low32(setting))
    assert PE13[setting]["3_letters"] < pe["baber_z13"][setting] and (PE13[setting]["4_letters"] > pe["baber_z13"][setting]) == (setting == "narrow")
    # Ziraoui and Baber on Z32: the order per entry is the same everywhere, the order of the balances is not settled in the wide setting
    assert low32(setting) > pe["baber_z32"][setting]
assert min(bal[k][1] for k in bal if k.startswith("ZiraouiThirtytwo")) < bal["BaberThirtytwo"][1] < max(bal[k][1] for k in bal if k.startswith("ZiraouiThirtytwo"))
# footnote on the formats of Ziraoui's entries for Z32: an extreme value and its format, "6 digits and 23 letters"
form = lambda name: "%s digits and %s letters" % (name.split()[0], name.split()[3])
only = PE32["narrow"]["before_condition"]["by_format"]
assert len(only) == 1 and set(only) == set(PE32["narrow"]["after_condition"]["by_format"])
put("FormatOnlyNarrow", form(next(iter(only))), False)
for k in ("before", "after"):
    cell = PE32["wide"][k + "_condition"]
    put("FormatMean" + k.title(), "%.1f" % cell["mean_over_list"])
    for tag, pick in (("Low", min), ("High", max)):
        best = pick(cell["by_format"], key=cell["by_format"].get)
        put("Format%s%s" % (tag, k.title()), "%.1f" % cell["by_format"][best])
        put("Format%s%sName" % (tag, k.title()), form(best), False)
put("FormatsWide", PE32["wide"]["before_condition"]["formats"])
put("FormatsWideNone", WORDS[len(PE32["wide"]["after_condition"]["formats_with_no_text"])], False)
put("EntryBaberThirtytwoNarrow", "%.1f" % pe["baber_z32"]["narrow"])
assert abs(pe["baber_z32"]["narrow"] - pe["baber_z32"]["wide"]) < 1e-9  # "in both"
put("NamesThreeNarrow", WORDS[PE13["narrow"]["names_of_3_letters"]], False)
put("NamesFourNarrow", PE13["narrow"]["names_of_4_letters"])
orders2 = pe["marvinmerrill_orders"]
assert len(orders2["found"]) == vx["narrow"]["t_claimed"] == vx["wide"]["t_claimed"]
put("SwapColumns", "%d and %d" % tuple(orders2["columns_that_differ_from_the_published_order"][0]), False)
put("SwapPositions", "%d and %d" % tuple(orders2["positions_exchanged"][0]), False)
assert all(c13[p - 1] == "CIRC8" for p in orders2["positions_exchanged"][0])
zp = load("results/bilan/ziraoui_z13_public.json")["settings"]["wide"]  # same computation with the lists of the public archive
put("WithheldWide", WORDS[ZW["names"] - zp["names"]], False)
assert zp["chance_rate"] == ZW["chance_rate"]  # "unchanged"
for i in (0, 1):  # register line S7: the comparison on Z32
    assert bal["FoxonThirtytwo"][i] < min(bal[k][i] for k in bal if k.endswith(("Before", "After")) or k == "BaberThirtytwo")

# --- checks by the second program -----------------------------------------------------------------------------
for name, key in (("ThirteenNarrow", "Ziraoui Z13 narrow"), ("ThirteenWide", "Ziraoui Z13 wide"), ("ThirtytwoNarrow", "Ziraoui Z32 narrow, 1970")):
    x = ve[key + ": keys with a hit"]
    assert x["same_keys_one_by_one"] and x["independent"] == x["script"]
    put("CheckKeys" + name, group(x["keys"]))
    put("CheckHits" + name, group(x["script"]))
vw = load("results/bilan/verify_wide_z32.json")
assert vw["witness_found_by_second_code"] == vw["hits_of_the_script_on_the_same_keys"] and not vw["found_but_not_a_script_hit"]
put("CheckKeysThirtytwoWide", vw["keys"])
put("CheckHitsThirtytwoWide", vw["witness_found_by_second_code"])
assert vb["Baber Z13 narrow: admissible"]["independent"] == vb["Baber Z13 narrow: admissible"]["script"]
assert all(abs(x["independent"] - x["script"]) < 1e-6 for k, x in vb.items() if k.endswith(": balance"))

HEAD = "% generated by code/paper_numbers.py, do not edit\n"
PAPER.mkdir(exist_ok=True)
(PAPER / "numbers.tex").write_text(HEAD + "".join("\\newcommand{\\%s}{%s}\n" % kv for kv in M.items()), encoding="utf-8")

t = [HEAD + r"\setlength{\tabcolsep}{4.5pt}\begin{tabular}{@{}llrrrrrrl@{}}", r"\toprule",
     r" & & \multicolumn{3}{c}{Narrow} & \multicolumn{3}{c}{Wide} & \\", r"\cmidrule(lr){3-5}\cmidrule(lr){6-8}",
     r"Cipher & Proposal & $\Lambda$ & Balance & Per entry & $\Lambda$ & Balance & Per entry & Sign \\", r"\midrule"]
ENTRY = {"BaberThirteen": pe["baber_z13"], "ZiraouiThirteen": {k: v["mean_over_list"] for k, v in PE13.items()}, "BaberThirtytwo": pe["baber_z32"],
         "FoxonThirtytwo": pe["foxon_z32"], "ZiraouiThirtytwoBefore": {k: v["before_condition"]["mean_over_list"] for k, v in PE32.items()},
         "ZiraouiThirtytwoAfter": {k: v["after_condition"]["mean_over_list"] for k, v in PE32.items()}}
last = "Z13"
for cipher, label, key_, nar, wid in ROWS:
    if cipher != last:
        t.append(r"\addlinespace")
        last = cipher
    t.append("%s & %s & %.1f & $%s$ & %.1f & %.1f & $%s$ & %.1f & %s \\\\" % (cipher, label, nar[0], signed(nar[1]), ENTRY[key_]["narrow"], wid[0], signed(wid[1]), ENTRY[key_]["wide"],
                                                             "same" if nar[1] * wid[1] > 0 else "changes"))
t += [r"\bottomrule", r"\end{tabular}"]
(PAPER / "tab_balance.tex").write_text("\n".join(t) + "\n", encoding="utf-8")

t = [HEAD + r"\begin{tabular}{@{}lllrr@{}}", r"\toprule",
     r"Cipher & Proposal & What is drawn at random & Narrow & Wide \\", r"\midrule",
     r"Z13 & Ziraoui & letters of the key among its symbols & \ChanceZThirteenNarrow & \ChanceZThirteenWide \\",
     r"Z32 & Ziraoui & letters of the key among its symbols & \ChanceZThirtytwoNarrow & \ChanceZThirtytwoWide \\",
     r"Z32 & Foxon & a text of uniform letters & \FoxonRandomNarrow & \FoxonRandomWide \\", r"\bottomrule", r"\end{tabular}"]
(PAPER / "tab_trials.tex").write_text("\n".join(t) + "\n", encoding="utf-8")
print(len(M), "macros and 2 tables written to", PAPER.name)
