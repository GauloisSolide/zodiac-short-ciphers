"""Shared helpers for the comparison of the published solutions (definitions.md, sections 7, 8, 12, 13)."""
import csv
import gzip
import hashlib
import json
import math
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "results" / "bilan"
OUT.mkdir(parents=True, exist_ok=True)
CFG = json.loads((ROOT / "code" / "bilan_config.json").read_text(encoding="utf-8"))
SETTINGS_PATH = ROOT / "definitions" / "claims_settings.json"
LISTS = ROOT / "data" / "lists"
TMP = Path(tempfile.gettempdir())  # large files passed from one script to the next


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def withheld():
    """What the public archive leaves out (data/lists/WITHHELD.json, written by build_archive.py). Empty in the full project."""
    path = LISTS / "WITHHELD.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def short_names(setting):
    """Sorted short names of the narrow or wide setting. In the public archive the narrow list is absent (None), and the
    wide one lacks the forms found in no census file. All of these are in the narrow list: once rebuilt, it completes the wide one."""
    tokens = lambda path: {r["token"] for r in rows(path)} if path.exists() else set()
    full = tokens(LISTS / ("short_names_%s.csv" % setting))
    if not full and setting == "wide":
        full = tokens(LISTS / "short_names_wide_public.csv") | tokens(LISTS / "short_names_narrow.csv")
    return sorted(full) or None


def need_full_lists():
    if not (LISTS / "short_names_narrow.csv").exists():
        raise SystemExit("This script needs data/lists/short_names_narrow.csv, which is withheld from the public archive: see README.md.")


def check_frozen():
    """Stop if the settings or the lists differ from what was frozen before counting. Withheld files may be absent."""
    assert sha(SETTINGS_PATH) == CFG["claims_settings_sha256"], "claims_settings.json changed"
    frozen = json.loads((LISTS / "FROZEN.json").read_text(encoding="utf-8"))
    assert sha(LISTS / "SHA256SUMS") == frozen["sha256_of_SHA256SUMS"], "SHA256SUMS changed"
    for line in (LISTS / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split("  ")
        if name in withheld().get("files", {}) and not (ROOT / name).exists():
            continue
        assert sha(ROOT / name) == digest, name


def rows(path):
    path = Path(path)
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def cipher(name):
    return [r["symbol_id"] for r in rows(ROOT / "data" / (name + ".csv"))]


def readings_z13():
    """The retained reading of circles 5, 7, 9 and the alternatives of reservation I1."""
    base, out = cipher("z13"), {}
    for label, split in (("identical", []), ("5 differs", [5]), ("7 differs", [7]), ("9 differs", [9]),
                         ("all differ", [5, 7, 9])):
        c = list(base)
        for p in split:
            c[p - 1] = "ALT%d" % p
        out[label] = c
    return out


def key(name):
    return {r["symbol_id"]: r["plain"] for r in rows(ROOT / "data" / (name + "_key.csv"))}


def sigma_size():
    """Size S of the union of the symbols of the four ciphers."""
    return len(set(key("z340")) | set(key("z408")) | set(cipher("z13")) | set(cipher("z32")))


def log2_falling(S, s):
    return sum(math.log2(S - i) for i in range(s))


def save(name, data):
    (OUT / (name + ".json")).write_text(json.dumps(data, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
