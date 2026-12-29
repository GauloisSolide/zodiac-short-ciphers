"""The narrow list of radians-and-inches phrases and the published solutions of Z32."""
import bilan_common as b

union_narrow = sorted({r["text"] for r in b.rows(b.LISTS / "radians_inches_32.csv.gz") if r["setting"] == "narrow"})
SOL = {"baber": "ESTIMATEFOURRADIANANDTHREEINCHES", "gray": "ESTIMATEFOURRADIANSANDFIVEINCHES",
       "foxon": "TWELVEINCHESALONGTHETHREERADIANS", "foxon_second": "THREERADIANSANDTWELVEINCHESALONG"}
