"""Draws paper/figures/balance.pdf: balance of each proposal in the narrow and wide settings.
Run with: python3 code/paper_figure.py [extra_output.png]. Values come from results/bilan/*.json only."""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
load = lambda n: json.loads((ROOT / "results" / "bilan" / (n + ".json")).read_text(encoding="utf-8"))
bz, zz, z3, ph = (load(n) for n in ("baber_z13", "ziraoui_z13", "ziraoui_z32", "z32_phrases"))
S3, SB, SZ, C = z3["settings"], bz["settings"], zz["settings"], ph["claims"]
rows = [("Z13", "Baber", *(SB[k]["identical"]["balance_bits"] for k in ("narrow", "wide"))),
        ("Z13", "Ziraoui", *(SZ[k]["balance_bits"] for k in ("narrow", "wide"))),
        ("Z32", "Baber", *(C["baber"][k]["balance_bits"] for k in ("narrow", "wide"))),
        ("Z32", "Foxon", *(C["foxon"][k]["balance_bits"] for k in ("narrow", "wide"))),
        ("Z32", "Ziraoui, before condition", *(S3[k]["balance_bits_before_condition"] for k in ("narrow", "wide"))),
        ("Z32", "Ziraoui, after condition", *(S3[k]["balance_bits_after_condition"] for k in ("narrow", "wide")))]
plt.rcParams.update({"font.family": "STIXGeneral", "mathtext.fontset": "stix", "font.size": 10, "axes.labelsize": 10,
                     "xtick.labelsize": 9, "ytick.labelsize": 10, "legend.fontsize": 9, "pdf.fonttype": 42,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False})
NARROW, WIDE, LINK = "#0B5394", "#C55A11", "#8C8C8C"
fig, ax = plt.subplots(figsize=(6.2, 2.9), layout="constrained")
ypos, y, last = [], 0.0, None
for cipher, *_ in rows:
    y += 1.0 if last in (None, cipher) else 1.7
    ypos.append(y)
    last = cipher
ax.axvline(0, color="black", lw=0.9, zorder=1)
for y, (cipher, name, nar, wid) in zip(ypos, rows):
    ax.plot([nar, wid], [y, y], color=LINK, lw=1.4, zorder=2)
    ax.plot(nar, y, "o", ms=7, color=NARROW, zorder=3, label="narrow setting" if y == ypos[0] else None)
    ax.plot(wid, y, "s", ms=6.5, mfc="white", mec=WIDE, mew=1.6, zorder=3, label="wide setting" if y == ypos[0] else None)
ax.set_yticks(ypos, ["%s   %s" % (r[1], r[0]) for r in rows])
ax.tick_params(axis="y", length=0)
ax.set_xticks(range(-20, 21, 10), ["\u221220", "\u221210", "0", "10", "20"])
ax.set_xlim(-25, 23)
ax.set_ylim(ypos[-1] + 0.6, 0.4)
ax.grid(axis="x", color="#E3E3E3", lw=0.6, zorder=0)
ax.set_axisbelow(True)
ax.set_xlabel("Balance (bits)")
fig.legend(loc="outside upper center", ncols=2, frameon=False)
out = ROOT / "paper" / "figures" / "balance.pdf"
out.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(out, metadata={"CreationDate": None})
for extra in sys.argv[1:]:
    fig.savefig(extra, dpi=200)
print("figure written to", out.relative_to(ROOT))
