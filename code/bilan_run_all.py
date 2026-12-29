"""Single entry point for the comparison: python3 code/bilan_run_all.py (numpy and g++; network access once, for one file).
Measured on 2026-12-29 on 4 cores of an Intel Xeon at 2.30 GHz: about 7 minutes without the withheld list, about 9 with it.
Order matters: the Z13 script exports the random keys, the Z32 script the per-key results, both read by bilan_verify.py."""
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
start = time.time()
NEED_FULL = {"bilan_verify.py", "bilan_verify_balance.py", "bilan_verify_wide_z32.py", "bilan_verify_joint.py"}
for script in ("bilan_baber_z13.py", "bilan_z32_phrases.py", "bilan_ziraoui_z13.py", "bilan_ziraoui_z32.py", "bilan_models.py",
               "baber_v_exact.py", "bilan_per_entry.py", "bilan_verify.py", "bilan_verify_balance.py", "bilan_verify_wide_z32.py",
               "bilan_verify_joint.py", "bilan_report.py"):
    if script in NEED_FULL and not (HERE.parent / "data" / "lists" / "short_names_narrow.csv").exists():
        print("== skipped, needs the withheld list of names:", script, flush=True)
        continue
    print("==", script, flush=True)
    subprocess.run([sys.executable, str(HERE / script)], check=True)
print("== all steps done in %.1f minutes" % ((time.time() - start) / 60), flush=True)
