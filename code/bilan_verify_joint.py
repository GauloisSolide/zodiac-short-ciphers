"""Second count of the random keys that succeed on Z13 and on Z32 at the same time (line S8 of claims.md).
Uses only the simple programs of bilan_verify.py and bilan_verify_wide_z32.py, on the keys exported by bilan_ziraoui_z13.py.
Wide setting: a key counts when a phrase is found inside a time limit, so the count is a lower bound of the exact one."""
import json
from multiprocessing import Pool

import numpy as np

import bilan_common as b
import bilan_verify as v
import bilan_verify_wide_z32 as w

w.LIMIT = 30.0
main = json.loads((b.OUT / "ziraoui_z32.json").read_text(encoding="utf-8"))["chance_rate"]
narrow32 = lambda i: v.z32_key(v.stored("z340", i), False)


def narrow_job(i):
    return narrow32(i)


if __name__ == "__main__":
    log = {}
    with Pool(4) as pool:
        for setting, name, first, second, flags in (
                ("narrow", "narrow, 1970", v.same_narrow, narrow_job, v.Z32FLAGS["narrow_1970"]),
                ("wide", "wide, any place", v.same_wide, w.witness, v.Z32FLAGS["wide_any_place"])):
            n = main[name]["random_keys"]
            z13 = sorted(sum(pool.map(first, [(i, min(i + 100, n)) for i in range(0, n, 100)], chunksize=1), []))
            hit = [i for i, ok in zip(z13, pool.map(second, z13, chunksize=1)) if ok]
            script = [i for i in z13 if flags[i]]
            log[setting] = {"keys": n, "z13_hits_second_code": len(z13), "z13_hits_script": main[name]["z13_hits_same_keys"],
                            "joint_second_code": len(hit), "joint_script": main[name]["joint_hits"],
                            "same_keys_one_by_one": hit == script, "found_but_not_a_script_hit": len(set(hit) - set(script))}
            print(setting, json.dumps(log[setting]), flush=True)
            assert len(z13) == main[name]["z13_hits_same_keys"] and len(script) == main[name]["joint_hits"]
            assert not log[setting]["found_but_not_a_script_hit"]
    b.save("verify_joint", log)
