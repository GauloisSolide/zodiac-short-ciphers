"""Write the French report and the LaTeX macros. Every number is read from the JSON results or the config."""
import json
from z13_core import CFG, CELLS, OUT

c1, c2 = (json.loads((OUT / f).read_text()) for f in ("c1.json", "c2.json"))
checks = json.loads((OUT / "checks.json").read_text())
full, nz = c2["corpora"]["full"], c2["corpora"]["nonzero"]
SIM, CONF = CFG["simulation"], CFG["confidence"]


def i(x):
    return f"{int(round(x)):,}".replace(",", " ")


def d(x, k=2):
    return f"{x:.{k}f}".replace(".", ",")


def sg(x, k=1):
    return ("+" if x > 0 else "−") + d(abs(x), k)


def sci(x):
    m, e = f"{x:.1e}".split("e")
    return f"{m.replace('.', ',')} × 10^{int(e)}"


def table(head, rows):
    return "\n".join("| " + " | ".join(r) + " |" for r in [head, ["---"] * len(head)] + rows)


def cell(r, c):
    n, (lo, hi) = r["observed"][c], r["interval"][c]
    return f"**{i(n)}** [{d(lo, 1)} ; {d(hi, 1)}]" if c in "A0A1" else f"**{i(n)}** [{i(lo)} ; {i(hi)}]"


def register_check():
    rows = []
    for label, spec in CFG["values_to_confirm"].items():
        if label.startswith("_"):
            continue
        path, claimed, digits = spec
        v = c2 if path.startswith("annex") else c2["corpora"]
        for key in path.split("."):
            v = v[key]
        ok = round(v, digits) == claimed
        show = i if digits == 0 else (lambda x: d(x, digits))
        rows.append([label, show(claimed), show(v), "confirmée" if ok else "**infirmée**"])
    return rows


p, o, sp = full["predicted"], full["observed"], full["ratio"]
z13, z32 = c1["ciphers"]["Z13"], c1["ciphers"]["Z32"]
eq = {e["equality"]: e for e in full["equalities"]}
worst = min(full["equalities"], key=lambda e: e["alone_observed"] / e["alone_positional"])
names = {"uniform": "$Q_{unif}$ : 26 lettres équiprobables", "iid": "$Q_{iid}$ : fréquences réelles, sans position",
         "positional_pooled": "$Q_{pos}$ : fréquences réelles par position",
         "positional_split": "$Q_{pos}$ : idem, selon la longueur du prénom",
         "shuffle": "$Q_{perm}$ : lettres de chaque nom permutées"}
conf = f"{round(100 * CONF)} %"
real = [p[m]["A1"] for m in names if m != "uniform"]

# The wording below relies on these facts; stop rather than print a false sentence
assert o["A0"] == 0 and o["A1"] == 2 and nz["observed"]["A1"] == 0
assert z13["balance"] > 0 > z13["grid"]["2.0"] and all(v < 0 for v in z32["grid"].values())
assert min(real) > o["A1"] > p["uniform"]["A1"] and all(checks.values())
assert full["interval"]["A1"][0] < p["uniform"]["A1"] < full["interval"]["A1"][1] < min(real)
assert worst["equality"] == "L5=L7" and worst["alone_observed"] < worst["alone_uniform"]
assert c2["marvin_merrill"]["transposition"] and not c2["marvin_merrill"]["equalities_met"]
assert abs(p["iid"]["B0"] / o["B0"] - 1) < 0.2

READ = {"reading used": "Retenue : 5 = 7 = 9", "position 5 differs": "5 à part", "position 7 differs": "7 à part",
        "position 9 differs": "9 à part", "positions 5, 7 and 9 all differ": "5, 7 et 9 tous différents"}
alt_a1 = [v["counts"]["A1"] for k, v in c2["readings"].items() if k != "reading used"]
sh = c1["shannon"]
assert min(alt_a1) > o["A1"] and sh["short_context"]["z13"] < 0 < sh["bound_high_26"]["z13"]
grid = list(z13["grid"])
text = f"""# Z13 : comptages à modèle égal

Rapport écrit par `code/z13_report.py`. Tout régénérer : `python3 code/z13_run_all.py` (Python et numpy). Modèles et lois nulles : `definitions/definitions.md`.

**Statut : provisoire.** Les égalités de positions viennent de `data/z13.csv`, transcription faite dans ce projet d'après l'image. Elles coïncident avec I1, vérifiée par lecture d'image avec une réserve : aucune reproduction ne résout bien le symbole des positions 5, 7 et 9. Raph les a aussi jugés identiques à l'œil sur l'image noir et blanc, sans lecture à l'aveugle. L'entropie de l'anglais (I3) reste à corriger. Provenance : `data/PROVENANCE.md`.

## 1. Les quatre cases

Paires prénom masculin + nom de {z13["n"]} lettres : {i(full["pairs"])} (liste complète), soit {i(full["strings"])} chaînes distinctes.

{table(["Liste complète", "Homophones interdits", "Homophones permis"], [["Lecture directe", "A0 : " + cell(full, "A0"), "A1 : " + cell(full, "A1")], ["Transposition libre", "B0 : " + cell(full, "B0"), "B1 : " + cell(full, "B1")]])}

{table(["Fréquences non nulles", "Homophones interdits", "Homophones permis"], [["Lecture directe", "A0 : " + cell(nz, "A0"), "A1 : " + cell(nz, "A1")], ["Transposition libre", "B0 : " + cell(nz, "B0"), "B1 : " + cell(nz, "B1")]])}

- Entre crochets, intervalles à {conf} : Poisson exact pour A0 et A1, rééchantillonnage des deux listes de noms pour B0 et B1. Le comptage lui-même est exact ; l'intervalle dit ce qu'on aurait pu obtenir avec d'autres noms du même genre.
- En chaînes distinctes (liste complète) : {", ".join(f"{c} = {i(full['observed_strings'][c])}" for c in CELLS)}.
- Noms en A1 : {" et ".join(full["names_direct"])}. Aucun ne passe A0.
- La seconde liste ({i(nz["pairs"])} paires) est incluse dans la première. Elle ne la confirme pas.

**Rapports permis (liste complète).** B1/A1 = {i(sp["B1/A1"]["value"])}, intervalle [{i(sp["B1/A1"]["low"])} ; {i(sp["B1/A1"]["high"])}]. B1/B0 = {d(sp["B1/B0"])}. B0/A0 n'est pas défini, car A0 = {o["A0"]} ; il dépasse {i(sp["B0/A0"]["low"])} à la borne basse. L'ancien ×{i(o["B0"] / o["A1"])} divisait B0 par A1.

**Un gros rapport était attendu.** Le Z13 a {i(c2["arrangements_R"])} arrangements de même profil. Mélanger les lettres de chaque nom donnerait en moyenne {d(p["shuffle"]["A0"])} nom en A0, contre {o["A0"]} observé. L'écart entre lecture directe et transposition vient donc surtout de la forme du chiffré, pas des noms.

## 2. Prédictions contre comptage

Nombre de paires attendues, liste complète :

{table(["Loi nulle", *CELLS], [[lab, *[(d(p[m][c]) if c in ("A0", "A1") else i(p[m][c])) if c in p[m] else "—" for c in CELLS]] for m, lab in names.items()] + [["Chaîne de Markov d'ordre 1 (moyenne simulée)", "—", d(full["null"]["markov"]["mean"]), "—", "—"]] + [["**Observé**", *[f"**{i(o[c])}**" for c in CELLS]]])}

B0 et B1 sous $Q_{{pos}}$ sont estimés par simulation ({i(SIM["monte_carlo_draws"])} tirages, erreur type d'environ {i(full["mc_standard_error"]["positional_pooled"]["B1"])} au plus), et la ligne de Markov par {i(full["null"]["markov"]["reps"])} listes simulées. Les autres valeurs sont exactes.

- **L'accord {d(p["uniform"]["A1"])} contre {o["A1"]} est en partie fortuit.** Avec des fréquences réalistes, on attend de {d(min(real), 1)} à {d(max(real), 1)} noms.
- **Le comptage est plutôt bas.** Sur {i(full["null"]["positional"]["reps"])} listes simulées par loi, {o["A1"]} noms ou moins sortent avec une probabilité de {d(full["null"]["positional"]["p_at_most_observed"], 3)} (lettres par position, moyenne {d(full["null"]["positional"]["mean"], 1)}) et de {d(full["null"]["markov"]["p_at_most_observed"], 4)} (chaîne de Markov d'ordre 1, moyenne {d(full["null"]["markov"]["mean"], 1)}).
- **Une cause repérable : {worst["equality"]}.** Seule, cette égalité est satisfaite par {i(worst["alone_observed"])} paires, contre {i(worst["alone_positional"])} attendues par position. Ce constat ne vaut que pour ces deux positions ; les autres paires de lettres à même distance n'ont pas été testées.
- **Sous transposition libre**, les lettres équiprobables sous-estiment B0 d'un facteur {d(o["B0"] / p["uniform"]["B0"], 1)}. Les fréquences réelles sans position donnent {d(p["iid"]["B0"] / o["B0"])} fois le compte observé.

Chaque égalité prise seule, puis le compte A1 si on la retire (cas d'un symbole mal lu) :

{table(["Égalité", "Observé seule", "Équiprobable", "Par position", "A1 sans elle"], [[e["equality"], i(e["alone_observed"]), i(e["alone_uniform"]), i(e["alone_positional"]), i(e["count_if_dropped"])] for e in full["equalities"]])}

**Lecture douteuse des positions 5, 7 et 9.** Les quatre cases, refaites pour chaque autre lecture (liste complète) :

{table(["Lecture", "Symboles", *CELLS], [[READ[k], str(v["symbols"]), *[i(v["counts"][c]) for c in CELLS]] for k, v in c2["readings"].items()])}

Le compte en lecture directe dépend donc fortement de ce symbole : avec une autre lecture, A1 irait de {min(alt_a1)} à {i(max(alt_a1))}. Plus largement, si une seule des cinq égalités est fausse, A1 passe de {o["A1"]} à un nombre compris entre {min(e["count_if_dropped"] for e in full["equalities"])} et {max(e["count_if_dropped"] for e in full["equalities"])}.

## 3. C1 : sensibilité à l'entropie

Solde en bits, $n(\\log_2 26 - H) - s\\log_2 26$, selon $H$ (bits par lettre). Le registre utilise {d(c1["register_value"], 1)}.

{table(["Chiffre", "$n$", "$s$", *[g.replace(".", ",") for g in grid], "$H$ d'équilibre"], [[k, str(v["n"]), str(v["s"]), *[sg(v["grid"][g]) for g in grid], d(v["break_even_entropy"])] for k, v in c1["ciphers"].items()])}

- **Le signe du Z13 bascule à $H$ = {d(z13["break_even_entropy"], 2)}**, valeur donnée par $\\log_2 26\\,(1 - s/n)$. Shannon (1951, non lu en entier, voir la provenance) donne des valeurs des deux côtés : environ {d(sh["short_context"]["entropy"], 1)} bits avec des statistiques sur 8 lettres au plus, soit un solde de {sg(sh["short_context"]["z13"])} ; de {d(sh["bound_low_26"]["entropy"])} à {d(sh["bound_high_26"]["entropy"])} avec 100 lettres de contexte (bornes ramenées à 26 lettres), soit {sg(sh["bound_low_26"]["z13"])} à {sg(sh["bound_high_26"]["z13"])}. Un texte de {z13["n"]} lettres n'a pas 100 lettres de contexte, mais le clair supposé est un nom, pas de la prose. Le signe reste donc ouvert : ne pas citer +{d(z13["balance"], 1)} seul.
- **Le Z32 reste négatif** sur toute la grille ; il faudrait $H$ < {d(z32["break_even_entropy"])}.
- **C1 et C2 sont la même formule** si l'on prend la même liste. Avec les {i(full["pairs"])} paires équiprobables, l'entropie vaut {d(c1["name_entropy"]["uniform_full"], 3)} bit par lettre, le solde du Z13 {sg(c1["z13_names"]["uniform_full"]["balance"], 2)} bit, et le nombre attendu {d(c1["z13_names"]["uniform_full"]["expected_spurious"])}. Pondérée par le recensement (noms de fréquence non nulle), l'entropie tombe à {d(c1["name_entropy"]["census_weighted"], 2)} et le solde remonte à {sg(c1["z13_names"]["census_weighted"]["balance"], 1)}.
- Ces soldes supposent une lecture directe. Avec transposition libre, retirer au plus $\\log_2 n!$, soit {d(z13["log2_factorial_n"], 1)} bits pour le Z13.
- Référence, substitution simple : {d(c1["unicity_simple_substitution"], 1)} caractères.

## 4. Valeurs annoncées

{table(["Valeur", "Annoncée", "Recalculée", "Verdict"], register_check())}

## 5. Passe adverse

Contrôles automatiques, tous passés : {len(checks)}. Ils refont A1 par jointure, et B0 et B1 en Python pur par classes d'anagrammes ; comparent la règle de fusion à une affectation explicite ; retrouvent les formules par simulation. Une erreur arrête le script.

| Objection d'un relecteur | Réponse |
| --- | --- |
| « {o["A1"]} contre {d(p["uniform"]["A1"])} valide la distance d'unicité. » | Non. L'intervalle de Poisson sur {o["A1"]}, [{d(full["interval"]["A1"][0], 1)} ; {d(full["interval"]["A1"][1], 1)}], contient {d(p["uniform"]["A1"])} mais laisse passer bien d'autres valeurs, et les lois réalistes prédisent davantage. |
| « Alors la formule est réfutée. » | Non plus. Elle ne dit rien des dépendances entre lettres. L'écart est d'un facteur {d(min(real) / o["A1"], 1)} à {d(max(real) / o["A1"], 1)}, sans rapport avec sept ordres de grandeur. |
| « Vos paires ne sont pas indépendantes. » | Exact : un même prénom sert à des milliers de paires. Dans les listes simulées, la variance vaut {d(full["null"]["positional"]["variance"] / full["null"]["positional"]["mean"], 1)} fois la moyenne. Les intervalles de Poisson sont donc un peu trop étroits ; les probabilités par simulation tiennent compte de cet effet. |
| « La loi nulle a été choisie après coup. » | En partie vrai. Toutes les lois essayées figurent au tableau, et aucune n'est présentée comme la bonne. |
| « La liste ne représente pas la population concernée. » | Exact : prénoms masculins, recensement de 1990, chaque nom compté une fois quelle que soit sa fréquence. Ces comptes ne sont pas des probabilités. |
| « La transposition libre est une caricature. » | C'est une borne supérieure. Une route précise doit être jugée sur sa propre famille (modèle C). |

## 6. Révision de R1 à R3 (appliquée à `claims.md` le 29/12/2026, avec l'accord de Raph)

| # | Statut | Texte |
| --- | --- | --- |
| R1 | **Réfutée** (maintenue), motif à réécrire | L'écart venait de deux modèles différents (B0 contre A1). À modèle A1 et liste égale : {o["A1"]} noms observés, {d(p["uniform"]["A1"])} attendu avec des lettres équiprobables, {d(min(real), 1)} à {d(max(real), 1)} avec des fréquences réalistes. Retirer « La formule tient » : l'accord avec les lettres équiprobables est en partie fortuit. Retirer la seconde liste comme confirmation, car elle est incluse dans la première. |
| R2 | **Réfutée telle quelle**, car aucun modèle n'est nommé | MARVINMERRILL échoue en A0 et A1 ({c2["marvin_merrill"]["equalities_met"]} égalité sur {c2["independent_equalities"]}) et passe en B0 et B1. Toute reprise doit nommer le modèle. |
| R3 | **Réfutée telle quelle**, à scinder par modèle | En lecture directe, l'affirmation est juste en proportion : {o["A1"]} paires sur {i(full["pairs"])} en A1 ({sci(o["A1"] / full["pairs"])}), aucune en A0, aucune en A1 avec les fréquences non nulles. Elle est fausse sous transposition libre : {d(100 * o["B0"] / full["pairs"], 1)} % des paires en B0 et {d(100 * o["B1"] / full["pairs"], 1)} % en B1. |

Corrigé aussi dans C2 : nommer les modèles A1 et B0 au lieu de A et B, retirer le rapport ×{i(o["B0"] / o["A1"])}, et écrire « {c2["equality_classes"]} classes, {c2["independent_equalities"]} contraintes indépendantes » au lieu de « 4 égalités ». C2 reste « à vérifier », sous la réserve de I1.
"""
(OUT / "REPORT.md").write_text(text)

# LaTeX macros for the note (rule 5: no hand-typed number in the .tex)
W = {"0": "Zero", "1": "One"}
mac = {"ZPairs": i(full["pairs"]), "ZArrangements": i(c2["arrangements_R"]),
       "ZBalance": f"{z13['balance']:+.1f}", "ZBreakEven": f"{z13['break_even_entropy']:.2f}",
       "ZRatioBOneAOne": i(sp["B1/A1"]["value"]), "ZRatioBOneAOneLow": i(sp["B1/A1"]["low"]), "ZRatioBOneAOneHigh": i(sp["B1/A1"]["high"])}
for tag, r in (("Full", full), ("NonZero", nz)):
    for c in CELLS:
        n = c[0] + W[c[1]]
        mac[f"ZCount{tag}{n}"] = i(r["observed"][c])
        for m, lab in (("uniform", "Unif"), ("iid", "Iid"), ("positional_pooled", "Pos"), ("positional_split", "PosSplit"), ("shuffle", "Perm")):
            if c in r["predicted"][m]:
                v = r["predicted"][m][c]
                mac[f"ZPred{lab}{tag}{n}"] = f"{v:.2f}" if c[0] == "A" else i(v)
(OUT / "numbers.tex").write_text("% Generated by code/z13_report.py; do not edit\n" + "".join(
    "\\newcommand{\\%s}{%s}\n" % (k, v.replace(" ", "\\,")) for k, v in mac.items()))
print("Report and", len(mac), "LaTeX macros written to", OUT)
