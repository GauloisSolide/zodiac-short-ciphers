"""Build the closed plaintext lists of definitions.md, section 13. No cipher file is opened here.

Usage: python3 code/build_lists.py   (from the project root; downloads the USGS files once)
Input:  data/raw/, data/lists/suspects_sources.csv, data/lists/radians_inches.json
Output: data/lists/*.csv, *.json, *.gz and data/lists/SHA256SUMS
"""
import csv
import gzip
import hashlib
import io
import json
import math
import re
import tarfile
import tempfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW, OUT = ROOT / "data" / "raw", ROOT / "data" / "lists"
CACHE = Path(tempfile.gettempdir()) / "gnis_20210825"
GNIS = "https://prd-tnm.s3.amazonaws.com/StagedProducts/GeographicNames/Archive/MainDomestic/%s_Features_20210825.txt"
GNIS_SHA = {
    "CA": "c186341390893a4f044304b8f220e1d98942ca7df7abd626c8ae2474404d4722",
    "NV": "d26b73c4c374f7095159e6006e740d2bfe7f5fc174053700fb0207da04f1face",
    "OR": "f155f6995846795ebef2d1167e2307dea658c6fd1aec2fa5da722d8ba2ed7e50",
}
summary = {}


def letters(text):
    return re.sub("[^A-Z]", "", text.upper())


def write_csv(name, header, rows):
    buf = io.StringIO()
    out = csv.writer(buf, lineterminator="\n")
    out.writerow(header)
    out.writerows(rows)
    data = buf.getvalue().encode("utf-8")
    if name.endswith(".gz"):
        data = gzip.compress(data, 9, mtime=0)
    (OUT / name).write_bytes(data)
    summary[name] = len(rows)


# --- 1. Names -------------------------------------------------------------------------------
def names():
    short = {}
    with open(OUT / "suspects_sources.csv", newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            words = [w for w in row["name"].split() if w != "Jr."]
            forms = {}
            for item in filter(None, row["short_forms"].split(";")):
                form, _, ids = item.partition(":")
                forms[form] = ids.split("+")
            if not row["name"].startswith("("):
                surname = letters("".join(words[-2:] if words[-2:-1] == ["Van"] else words[-1:]))  # a particle belongs to the surname
                forms.setdefault(surname, row["source_ids"].split(";"))
            for form, ids in forms.items():
                if len(form) in (3, 4):
                    short.setdefault(form, set()).update(ids)
    write_csv("short_names_narrow.csv", ["token", "source_ids"],
              [(t, ";".join(sorted(s))) for t, s in sorted(short.items())])
    kinds = {t: {"suspect_list"} for t in short}
    firsts = set()
    with tarfile.open(RAW / "names-0.3.0.tar.gz") as tar:
        for part, kind in (("dist.male.first", "male_first"), ("dist.female.first", "female_first"),
                           ("dist.all.last", "surname")):
            for line in tar.extractfile("names-0.3.0/names/" + part).read().decode("ascii").splitlines():
                token = line.split()[0].upper()
                if kind != "surname":
                    firsts.add(token)
                if len(token) in (3, 4):
                    kinds.setdefault(token, set()).add(kind)
    write_csv("short_names_wide.csv", ["token", "kinds"], [(t, ";".join(sorted(k))) for t, k in sorted(kinds.items())])
    return firsts


# --- 2. Dictionary and language models ------------------------------------------------------
def dictionary(firsts):
    words = set()
    with tarfile.open(RAW / "lists" / "scowl-2020.12.07.tar.gz") as tar:
        present = set(tar.getnames())
        for kind in ("english-words", "american-words", "english-upper", "american-upper"):
            for size in (10, 20, 35, 40, 50, 55, 60):
                member = "scowl-2020.12.07/final/%s.%d" % (kind, size)
                if member not in present:
                    continue
                for word in tar.extractfile(member).read().decode("latin-1").split():
                    if re.fullmatch("[A-Za-z]+", word) and (len(word) > 1 or word in ("a", "I")):
                        words.add(word.upper())
    counts = {}
    with gzip.open(RAW / "lists" / "google_1grams_en-us_1950_1969.csv.gz", "rt", encoding="ascii") as fh:
        for row in csv.DictReader(fh):
            counts[row["word"]] = int(row["count_1950_1969"])
    assert set(counts) == words, "the 1-gram file was not built from this dictionary"
    write_csv("dictionary_unigrams.csv.gz", ["word", "count_1950_1969"], sorted(counts.items()))
    bigrams = []
    with gzip.open(RAW / "lists" / "symspell_bigrams_en_243_342.txt.gz", "rt", encoding="utf-8") as fh:
        for line in fh:
            a, b, n = line.split()
            a, b = a.upper(), b.upper()
            if a in words and b in words:
                bigrams.append((a, b, int(n)))
    write_csv("bigrams.csv.gz", ["word_1", "word_2", "count"], sorted(bigrams))
    write_csv("keywords.csv.gz", ["word"], [(w,) for w in sorted(words | firsts) if len(w) >= 7])


# --- 3. Radians and inches ------------------------------------------------------------------
NUMBER = ("ZERO ONE TWO THREE FOUR FIVE SIX SEVEN EIGHT NINE TEN ELEVEN TWELVE THIRTEEN FOURTEEN FIFTEEN SIXTEEN "
          "SEVENTEEN EIGHTEEN NINETEEN TWENTY TWENTYONE TWENTYTWO TWENTYTHREE TWENTYFOUR").split()


def phrases():
    cfg = json.loads((OUT / "radians_inches.json").read_text(encoding="utf-8"))
    size, rows = cfg["length"], {}

    def add(text, setting, form):
        text = letters(text)
        if len(text) == size:
            rows.setdefault((setting, text), form)

    for owner, templates in cfg["narrow_templates"].items():
        for tpl in templates:
            for a in NUMBER[:7]:
                for n in NUMBER[:13]:
                    add(tpl.format(A=a, L=n), "narrow", owner)
    g, fractions = cfg["wide_grammar"], cfg["numbers"]["wide"]["fractions"]
    lead, link, tail = (g[k]["attested"] + g[k]["added"] for k in ("lead", "link", "tail"))
    angles = [n + f + u for n in NUMBER[:13] for f in fractions for u in cfg["units"]["angle"]]
    lengths = [n + f + u for n in NUMBER[:25] for f in fractions for u in cfg["units"]["length"]]
    for first, second, form in ((angles, lengths, "angle_first"), (lengths, angles, "length_first")):
        for x in lead:
            for y in link:
                for z in tail:
                    for p in first:
                        for q in second:
                            if len(x) + len(p) + len(y) + len(q) + len(z) == size:
                                add(x + p + y + q + z, "wide", form)
    for (setting, text), form in list(rows.items()):
        if setting == "narrow":
            rows.setdefault(("wide", text), form)
    write_csv("radians_inches_32.csv.gz", ["setting", "text", "form"], [(s, t, f) for (s, t), f in sorted(rows.items())])


# --- 4. Geomagnetic frame, schools, places --------------------------------------------------
def dipole(epoch):
    rows = [l.split() for l in (RAW / "lists" / "IGRF14.shc").read_text().splitlines() if not l.startswith("#")]
    years = [float(v) for v in rows[1]]
    i = max(k for k in range(len(years) - 1) if years[k] <= epoch)
    t = (epoch - years[i]) / (years[i + 1] - years[i])
    c = {int(r[1]): float(r[2 + i]) * (1 - t) + float(r[3 + i]) * t for r in rows[2:5]}
    norm = math.sqrt(sum(v * v for v in c.values()))
    return math.asin(-c[0] / norm), math.atan2(-c[-1], -c[1])  # north geomagnetic pole


def frame(pole):
    p, l = pole
    z = (math.cos(p) * math.cos(l), math.cos(p) * math.sin(l), math.sin(p))
    y = (-math.sin(l), math.cos(l), 0.0)
    x = (y[1] * z[2] - y[2] * z[1], y[2] * z[0] - y[0] * z[2], y[0] * z[1] - y[1] * z[0])
    return x, y, z


def convert(axes, lat, lon, to_geographic):
    la, lo = math.radians(lat), math.radians(lon)
    v = (math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la))
    if to_geographic:
        w = [sum(v[k] * axes[k][i] for k in range(3)) for i in range(3)]
    else:
        w = [sum(v[i] * axis[i] for i in range(3)) for axis in axes]
    return math.degrees(math.asin(w[2])), math.degrees(math.atan2(w[1], w[0]))


def km(a, b):
    p, q, d = math.radians(a[0]), math.radians(b[0]), math.radians(b[1] - a[1])
    h = math.sin((p - q) / 2) ** 2 + math.cos(p) * math.cos(q) * math.sin(d / 2) ** 2
    return 2 * 6371.0088 * math.asin(math.sqrt(h))


def gnis(state):
    """Rows of the USGS file of one state, archive of 25 August 2021. Downloaded once, kept only if its digest is the recorded one."""
    path = CACHE / (state + ".txt")
    if path.exists():
        data = path.read_bytes()
    else:
        with urllib.request.urlopen(GNIS % state, timeout=300) as r:
            data = r.read()
    if hashlib.sha256(data).hexdigest() != GNIS_SHA[state]:
        raise SystemExit("GNIS file for %s: SHA-256 differs from the one recorded on 2026-12-29 (%s). Source: %s, local copy: %s" % (state, GNIS_SHA[state], GNIS % state, path))
    if not path.exists():
        CACHE.mkdir(exist_ok=True)
        path.write_bytes(data)
    for row in csv.DictReader(io.StringIO(data.decode("utf-8-sig")), delimiter="|", quoting=csv.QUOTE_NONE):
        try:
            row["pos"] = (float(row["PRIM_LAT_DEC"]), float(row["PRIM_LONG_DEC"]))
        except ValueError:
            continue
        if row["pos"][0]:
            yield row


# Town circles and Mount Diablo read on data/images/z32_map_phillips66.jpg (pixels) -> GNIS name
CONTROL = {"Stinson Beach": (61, 276.7), "Fairfax": (126.7, 171.7), "Mill Valley": (157.7, 277.7),
           "Sausalito": (214, 353.3), "Rodeo": (447.3, 138), "Piedmont": (458, 408.3), "Mount Diablo": (780, 362),
           "Antioch": (900.7, 217), "Clayton": (764.3, 285.7), "Pittsburg": (823.3, 186.7), "Martinez": (576.3, 170.7),
           "Danville": (688.3, 430), "Birds Landing": (848, 50), "Montara": (149.3, 738.3),
           "Half Moon Bay": (226, 861.7), "La Honda": (362, 1041), "Woodside": (395.3, 903.7), "Livermore": (904, 626.3),
           "Pleasanton": (796.7, 639.7), "Sunol": (777.7, 726.7), "Cupertino": (602, 1057.3), "Milpitas": (739.3, 930.7),
           "Newark": (617.7, 796)}
MAP_FRAME = (52, 43, 929, 1104)  # left, top, right, bottom of the printed map, pixels
BAY = {"Marin", "Contra Costa", "Solano", "San Mateo", "Alameda", "Santa Clara"}


def solve3(m, v):
    m = [row[:] + [b] for row, b in zip(m, v)]
    for i in range(3):
        k = max(range(i, 3), key=lambda r: abs(m[r][i]))
        m[i], m[k] = m[k], m[i]
        for r in range(3):
            if r != i:
                f = m[r][i] / m[i][i]
                m[r] = [a - f * b for a, b in zip(m[r], m[i])]
    return [m[i][3] / m[i][i] for i in range(3)]


def georeference(features):
    pts = {}
    for row in features:
        name = row["FEATURE_NAME"]
        kind = "Summit" if name == "Mount Diablo" else "Populated Place"
        if name in CONTROL and row["FEATURE_CLASS"] == kind and row["COUNTY_NAME"] in BAY:
            pts.setdefault(name, row["pos"])
    assert set(pts) == set(CONTROL), set(CONTROL) - set(pts)
    base = [(1.0, pts[n][1] + 122, pts[n][0] - 37.7) for n in CONTROL]
    normal = [[sum(b[i] * b[j] for b in base) for j in range(3)] for i in range(3)]
    coef = [solve3(normal, [sum(b[i] * CONTROL[n][axis] for b, n in zip(base, CONTROL)) for i in range(3)])
            for axis in (0, 1)]

    def pixel(pos):
        b = (1.0, pos[1] + 122, pos[0] - 37.7)
        return tuple(sum(c * v for c, v in zip(coef[axis], b)) for axis in (0, 1))

    errors = {n: math.dist(pixel(pts[n]), CONTROL[n]) for n in CONTROL}
    return pixel, errors


def geography():
    epochs = [1960.0, 1965.0, 1970.0]
    frames = {e: frame(dipole(e)) for e in epochs}
    states = {s: list(gnis(s)) for s in GNIS_SHA}
    pixel, errors = georeference(states["CA"])
    left, top, right, bottom = MAP_FRAME
    schools, places, seen = [], {}, set()
    for state, features in states.items():
        for row in features:
            pos = row["pos"]
            x, y = pixel(pos)
            on_map = state == "CA" and left <= x <= right and top <= y <= bottom
            if row["FEATURE_CLASS"] == "School" and row["FEATURE_ID"] not in seen:
                gm = {e: convert(f, *pos, False) for e, f in frames.items()}
                gate = any(40.9 <= g[0] <= 47.1 and -63.1 <= g[1] <= -56.9 for g in gm.values())
                if gate or on_map:
                    seen.add(row["FEATURE_ID"])
                    schools.append((row["FEATURE_ID"], row["FEATURE_NAME"], state, "%.7f" % pos[0], "%.7f" % pos[1],
                                    int("(historical)" in row["FEATURE_NAME"]), int(on_map)))
            if on_map:
                text = letters(row["FEATURE_NAME"].replace("(historical)", ""))
                places.setdefault(text, set()).add(row["FEATURE_CLASS"])
    write_csv("schools.csv.gz", ["gnis_id", "name", "state", "lat", "lon", "historical", "on_map"], sorted(schools))
    write_csv("map_places.csv.gz", ["text", "length", "classes"],
              [(t, len(t), ";".join(sorted(c))) for t, c in sorted(places.items())])
    # Reading check on the published point only: does any epoch put it where the author says?
    target = next(r["pos"] for r in states["CA"] if r["FEATURE_NAME"] == "South Tahoe Middle School")
    sites = [(float(s[3]), float(s[4]), s[1]) for s in schools]
    check = {}
    for epoch in [float(y) for y in range(1960, 1971)] + [1975.0, 2020.0]:
        pole = dipole(epoch)
        point = convert(frame(pole), 45.609, -58.719, True)
        near = min(sites, key=lambda s: km(point, s))
        check["%.1f" % epoch] = {
            "pole_lat_lon": [round(math.degrees(v), 3) for v in pole],
            "published_point_geographic": [round(v, 4) for v in point],
            "km_to_South_Tahoe_Middle_School": round(km(point, target), 2),
            "km_to_nearest_listed_school": round(km(point, near), 2)}
    rms = math.sqrt(sum(e * e for e in errors.values()) / len(errors))
    corners = {"control_points": len(errors), "rms_error_pixels": round(rms, 2),
               "max_error_pixels": round(max(errors.values()), 2), "frame_pixels": MAP_FRAME}
    (OUT / "geomagnetic.json").write_text(json.dumps({
        "model": "centred dipole, degree-1 coefficients of IGRF-14, spherical Earth, linear interpolation between epochs",
        "source": "IGRF14.shc from PyPI ppigrf 2.2.0; coefficients: doi 10.5281/zenodo.14012302",
        "proposed_main_epoch": 1970.0, "proposed_sensitivity_epochs": [1960.0, 1965.0],
        "reading_check_of_published_point_45.609N_58.719W": check, "map_georeference": corners}, indent=1),
        encoding="utf-8")


if __name__ == "__main__":
    dictionary(names())
    phrases()
    geography()
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    tracked = sorted(p for d in (OUT, RAW / "lists") for p in d.iterdir()
                     if p.name not in ("SHA256SUMS", "LISTES.md", "LISTS.md"))
    lines = ["%s  %s" % (hashlib.sha256(p.read_bytes()).hexdigest(), p.relative_to(ROOT)) for p in tracked]
    (OUT / "SHA256SUMS").write_text("\n".join(lines) + "\n", encoding="ascii")
    print(json.dumps(summary, indent=1))
