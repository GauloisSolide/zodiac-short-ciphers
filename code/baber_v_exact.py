"""V of MARVINMERRILL in exact integers: V = t(x*) / sum of t(x), t(x) being the number of transpositions that give x.
Two uniform priors: on the readings of the list (used for line S1) and on its distinct strings (definitions.md, section 3).
Run with: python3 code/baber_v_exact.py. Output: results/bilan/baber_v_exact.json."""
import json
import subprocess
import tarfile
import tempfile
from collections import Counter
from itertools import permutations
from pathlib import Path

import bilan_common as b

b.check_frozen()
TARGET = "MARVINMERRILL"
c13 = b.cipher("z13")


def shape(seq):
    first = {}
    return sum((first.setdefault(v, j) + 1) << (4 * j) for j, v in enumerate(seq))


def orders(wide):
    for order in permutations(range(7)):
        for hole in (range(14) if wide else (6,)):
            cells = list(range(13))
            cells.insert(hole, None)
            for back in ((True, False) if wide else (True,)):
                rows = cells[:7], cells[7:][::-1] if back else cells[7:]
                yield tuple(r[k] for r in rows for k in order if r[k] is not None)


with tarfile.open(b.ROOT / "data" / "raw" / "names-0.3.0.tar.gz") as tar:
    F, L = ([l.split()[0] for l in tar.extractfile("names-0.3.0/names/" + p).read().decode("ascii").splitlines()]
            for p in ("dist.male.first", "dist.all.last"))
exe = Path(tempfile.mkdtemp()) / "v"
subprocess.run(["g++", "-O3", "-pthread", "-o", exe, b.ROOT / "code" / "baber_v_exact.cpp"], check=True)
main = json.loads((b.OUT / "baber_z13.json").read_text(encoding="utf-8"))["settings"]
KEYS = ("readings", "admissible_readings", "sum_t_readings", "admissible_strings", "sum_t_strings")
out = {}
for setting in ("narrow", "wide"):
    paths = set(orders(setting == "wide"))
    t = Counter(shape([c13[i] for i in p]) for p in paths)
    feed = "\n".join([str(len(t))] + ["%d %d" % kv for kv in t.items()] + [str(len(F)), *F, str(len(L)), *L])
    text = subprocess.run([exe], input=feed, capture_output=True, text=True, check=True).stdout
    table = {l.split()[0]: dict(zip(KEYS, map(int, l.split()[1:]))) for l in text.splitlines()}
    row = table["first+last"] if setting == "narrow" else table["all"]
    t_star = t[shape(TARGET)]
    old = main[setting]["identical"]
    assert (row["readings"], row["admissible_readings"], len(paths)) == (old["readings_in_list"], old["admissible"], old["transpositions"])
    assert abs(t_star / row["sum_t_readings"] / old["V_uniform_prior"] - 1) < 1e-6
    out[setting] = {"transpositions": len(paths), "t_claimed": t_star, **row,
                    "V_uniform_on_readings": t_star / row["sum_t_readings"], "V_uniform_on_strings": t_star / row["sum_t_strings"]}
    print(setting, out[setting], flush=True)
b.save("baber_v_exact", out)
