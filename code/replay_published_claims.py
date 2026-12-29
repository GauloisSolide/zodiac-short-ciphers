"""Replay the steps published by Ziraoui, Baber and Foxon on our own transcriptions.

This is a reading check only: no enumeration, no N_adm, no probability.
Usage: python3 code/replay_published_claims.py   (from the project root)
Output: releves/replay.json
"""
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load(name):
    with open(ROOT / "data" / name, newline="", encoding="utf-8") as fh:
        return [row["symbol_id"] for row in csv.DictReader(fh)]


def conflicts(symbols, letters):
    """Symbols that receive more than one letter: {symbol: [[pos, letter], ...]}."""
    seen = defaultdict(list)
    for pos, (sym, let) in enumerate(zip(symbols, letters), 1):
        seen[sym].append([pos, let])
    return {s: v for s, v in seen.items() if len({x[1] for x in v}) > 1}


def homophones(symbols, letters):
    """Letters carried by more than one symbol."""
    m = defaultdict(set)
    for sym, let in zip(symbols, letters):
        if let != "?":
            m[let].add(sym)
    return {k: sorted(v) for k, v in m.items() if len(v) > 1}


def unit(letter):
    return (ord(letter) - 64) % 10


z13, z32 = load("z13.csv"), load("z32.csv")
out = {}

# --- Ziraoui, Z13 (post-4803, figures 2 to 8; post-81492 for the six assignments)
row = "DREA?A?O??EDO"
dial = {"CIRC8": 4, "HOOK_T": 1}  # read by the author as Cancer = 4, Aries = 1
digits = [dial[s] if l == "?" else unit(l) for s, l in zip(z13, row)]
gaps = [abs(a - b) for a, b in zip(digits, digits[1:])]
alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ_"


def trifid(order):
    code = {d: i for i, d in enumerate(order)}
    v = [code[g] for g in gaps]
    return "".join(alphabet[9 * a + 3 * b + c] for a, b, c in zip(v[::3], v[1::3], v[2::3]))


out["ziraoui_z13"] = {
    "conflicts_with_our_transcription": conflicts(z13, row),
    "homophones_in_step_1": homophones(z13, row),
    "digits": digits,
    "gaps": gaps,
    "six_assignments_XYZ": {"".join(map(str, o)): trifid(o)
                            for o in [(3, 1, 4), (3, 4, 1), (1, 3, 4), (4, 3, 1), (4, 1, 3), (1, 4, 3)]},
}

# --- Ziraoui, Z32 (post-4803, figures 14 to 22; post-81265)
row32 = "YNSETAI?DOBP?AORT" + "RDFNOPTIYRGAIWN"
window = range(21, 31)  # positions read as digits
coords = "".join(str(unit(row32[p - 1])) for p in window)
fixed = row32[:11] + "L" + row32[12:]  # full triangle changed from P to L
left = [fixed[p - 1] for p in range(1, 33) if p not in window and fixed[p - 1] != "?"]
used_as_digit = {z32[p - 1] for p in window}
used_as_letter = {z32[p - 1] for p in range(1, 33) if p not in window}
out["ziraoui_z32"] = {
    "length": len(row32),
    "conflicts_with_our_transcription": conflicts(z32, row32),
    "homophones_in_step_1": homophones(z32, row32),
    "coordinates_digits": coords,
    "symbols_left_unread": [[p, z32[p - 1]] for p in range(1, 33) if row32[p - 1] == "?"],
    "letters_left": len(left),
    "anagram_matches_LABORDAYFIND_NORT_WEST": Counter(left) == Counter("LABORDAYFINDNORTWEST"),
    "symbols_read_both_as_digit_and_letter": sorted(used_as_digit & used_as_letter),
    "phrase_counts_by_words_sum": 8 + 649 + 2809 + 296,
}

# --- Baber, Z13: letter profile, then the scheme published in the notebook
out["baber_z13"] = {
    "profile_cipher": sorted(Counter(z13).values()),
    "profile_MARVINMERRILL": sorted(Counter("MARVINMERRILL").values()),
    "keyword_lengths": {"ELIZABETH": 9, "LIZABETH": len("LIZABETH"), "CHERIJO": len("CHERIJO")},
    "grid_columns": 7,
}

# Scheme published in the Giorgio/Henry/Wisniewski notebook: cipher written in a 2 x 7 grid,
# null at the end of row 1, row 2 written right to left; columns labelled 6 5 1 2 3 7 4.
key = [6, 5, 1, 2, 3, 7, 4]


def undo_box(reverse_second_row):
    first = list(range(1, 7)) + [None]
    second = list(range(7, 14))
    if reverse_second_row:
        second.reverse()
    cols = {k: i for i, k in enumerate(key)}
    return [row[cols[k]] for row in (first, second) for k in range(1, 8)]


def key_from_word(word, width):
    """Rank letters alphabetically, keep the last copy of repeats, stop at the grid width."""
    ranks = {}
    for ch in sorted(set(word))[:width]:
        ranks[word.rindex(ch)] = len(ranks) + 1
    return [ranks[i] for i in sorted(ranks)]


for name, rev in [("notebook_order_row2_reversed", True), ("same_key_row2_not_reversed", False)]:
    cells = undo_box(rev)
    positions = [p for p in cells if p]
    symbols = [z13[p - 1] for p in positions]
    out["baber_z13"][name] = {
        "path_positions": positions,
        "null_at_plain_cell": cells.index(None) + 1,
        "conflicts": conflicts(symbols, "MARVINMERRILL"),
        "homophones": homophones(symbols, "MARVINMERRILL"),
    }
out["baber_z13"]["key_from_ELIZABETH_last_E"] = key_from_word("ELIZABETH", 7)
out["baber_z13"]["key_matches_published"] = key_from_word("ELIZABETH", 7) == key

# --- Baber, Z32: direct reading (chapter 3, p. 9-10)
for key, text in [("baber_z32", "ESTIMATEFOURRADIANANDTHREEINCHES"),
                  ("earlier_solution_quoted_with_baber", "ESTIMATEFOURRADIANSANDFIVEINCHES")]:
    out[key] = {"text": text, "length": len(text), "conflicts_direct_reading": conflicts(z32, text),
                "homophones": homophones(z32, text)}

# --- Foxon, Z32: second row shifted right by 2, then (+1 row, +2 columns) path, blanks skipped
text = "TWELVEINCHESALONGTHETHREERADIANS"
cell = {(0, c): c + 1 for c in range(17)}
cell.update({(1, c + 2): 18 + c for c in range(15)})
order, col = [], 0
for step in range(34):
    pos = cell.get((step % 2, col))
    if pos:
        order.append(pos)
    col = (col + 2) % 17
out["foxon_z32"] = {
    "text": text,
    "length": len(text),
    "path_positions": order,
    "path_is_permutation": sorted(order) == list(range(1, 33)),
    "conflicts_after_path": {s: [[order[i - 1], i, l] for i, l in v]
                             for s, v in conflicts([z32[p - 1] for p in order], text).items()},
    "conflicts_direct_reading": conflicts(z32, text),
    "homophones": homophones([z32[p - 1] for p in order], text),
}

# Both 32-letter plaintexts named by Foxon (p. 8): direct reading, then the published path
path_symbols = [z32[p - 1] for p in order]
out["foxon_z32"]["both_published_plaintexts"] = {
    t: {"length": len(t),
        "conflicts_direct_reading": conflicts(z32, t),
        "conflicts_after_path": conflicts(path_symbols, t)}
    for t in (text, "THREERADIANSANDTWELVEINCHESALONG")
}
# Figure 1 of the paper, compared with our data only through its pattern of equal symbols
fig_a = "C1JI2O34AM567ORTG" + "X8FDV9!HCEL?PW1"
fig_c = "CX2VAC7PGID4H6?TJ" + "F3!5LR118O9MEOW"
fig_d = "TWELVTINCHESALONG" + "THETHREERADIAAS"


def pattern(seq):
    return [seq.index(x) for x in seq]


out["foxon_z32"]["figure_1"] = {
    "A_same_equalities_as_our_transcription": pattern(fig_a) == pattern(z32),
    "C_equals_A_read_along_our_path": "".join(fig_a[p - 1] for p in order) == fig_c,
    "D_conflicts_along_path": conflicts(path_symbols, fig_d),
    "D_cells_changed_from_plaintext": [[i, a, b] for i, (a, b) in enumerate(zip(text, fig_d), 1) if a != b],
}

# --- Grinell, Z32, both versions as quoted by Foxon (p. 2-3): direct reading
out["grinell_z32_quoted_by_foxon"] = {
    t: {"length": len(t), "conflicts_direct_reading": conflicts(z32, t)}
    for t in ("RADIANSAND5INCHESALONGTHERADIANS", "ESTIMATEFOURRADIANSANDFIVEINCHES")
}

path = ROOT / "releves" / "replay.json"
path.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps(out, indent=None, ensure_ascii=False))
