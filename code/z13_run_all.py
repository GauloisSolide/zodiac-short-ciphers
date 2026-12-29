"""Single entry point: python3 code/z13_run_all.py regenerates every number, table and the report."""
import os, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
env = {k: v for k, v in os.environ.items() if k != "PYTHONSAFEPATH"}  # the scripts import z13_core
for script in ("z13_c1.py", "z13_c2.py", "z13_checks.py", "z13_report.py"):
    print("==", script, flush=True)
    subprocess.run([sys.executable, str(HERE / script)], check=True, env=env)
