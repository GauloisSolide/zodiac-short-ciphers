"""Builds results/bilan/REPORT.md, numbers.tex and PROPOSITIONS_CLAIMS.md. Every number is read from the JSON files."""
import json
import math

import bilan_common as b

J = {n: json.loads((b.OUT / (n + ".json")).read_text(encoding="utf-8"))
     for n in ("baber_z13", "z32_phrases", "ziraoui_z13", "ziraoui_z32", "models", "verify", "verify_balance", "verify_wide_z32", "baber_v_exact", "verify_joint", "per_entry")}


def ent(x):
    return f"{int(round(x)):,}".replace(",", " ")


def num(x, d=2):
    """French number: plain when readable, otherwise a power of ten."""
    if x == 0:
        return "0"
    if 0.001 <= abs(x) < 1e6:
        if abs(x) >= 1000:
            return ent(x)
        t = f"{x:.{max(d, 1 - math.floor(math.log10(abs(x))))}f}" if abs(x) < 1 else f"{x:.{d}f}"
        return t.replace(".", ",").replace("-", "−")
    m, e = f"{x:.1e}".split("e")
    return f"{m.replace('.', ',')} × 10^{int(e)}".replace("-", "−")


def dec(x, d=1):
    return f"{x:.{d}f}".replace(".", ",")


def pct(x):
    if 0.999 < x < 1:
        return f"{100 * x:.2f} %".replace(".", ",")
    return "100 %" if x == 1 else (num(100 * x, 1) + " %") if x >= 1e-5 or x == 0 else num(x)


def bits(x):
    return ("+" if x > 0 else "−") + f"{abs(x):.1f}".replace(".", ",")


bz, zz, z3, ph, mo, ve = (J[k] for k in ("baber_z13", "ziraoui_z13", "ziraoui_z32", "z32_phrases", "models", "verify"))
BN, BW = bz["settings"]["narrow"]["identical"], bz["settings"]["wide"]["identical"]
ZN, ZW = zz["settings"]["narrow"], zz["settings"]["wide"]
PB, PF = ph["claims"]["baber"], ph["claims"]["foxon"]
TN, TW = z3["settings"]["narrow"], z3["settings"]["wide"]
CR = z3["chance_rate"]
vb, vw = J["verify_balance"], J["verify_wide_z32"]
DISTINCT = vb["Baber Z13 narrow: admissible"]["distinct_strings"]
new = ve["Ziraoui Z13 narrow: chance rate on new keys"]
bound = mo["Z32_ziraoui_bound"]
own, ownw = ph["V_own_model"]["uniform on 1..n"], ph["V_own_model_wide_estimate"]
VM13, VM13W = mo["Z13"]["uniform on 1..n"]["epsilon_0 = 0"]["V"], mo["Z13_wide"]["epsilon_0 = 0"]["V"]
VM32 = [mo["Z32"][k]["epsilon_0 = 0"]["V"] for k in ("uniform on 1..n", "uniform on 1..5")]
out = []
w = out.append
w("# Bilan comparé des solutions de Ziraoui, Baber et Foxon (Z13 et Z32)\n")
w("Produit par `python3 code/bilan_run_all.py`. Tous les nombres viennent des fichiers `results/bilan/*.json`. "
  "Réglages et listes figés avant le calcul (`definitions/claims_settings.json`, `data/lists/FROZEN.json`).\n")
w("## 1. Ce qui tient, ce qui ne tient pas\n")
w("Règle fixée d'avance : une conclusion n'est retenue que si elle vaut dans le réglage étroit (la méthode telle que publiée) et dans le réglage large (les choix que le texte laisse ouverts).\n")
w("**Retenu dans les deux réglages**\n")
w(f"1. **Baber, Z13.** Le chiffré ne désigne pas MARVINMERRILL. Sa méthode admet {ent(BN['admissible'])} paires prénom et nom de sa propre liste en étroit ({ent(DISTINCT)} chaînes distinctes) et {ent(BW['admissible'])} lectures en large. "
  f"Avec les lettres du chiffré mélangées au hasard, on en attendrait {ent(BN['expected_shuffled_letters'])} et {ent(BW['expected_shuffled_letters'])}.")
w(f"2. **Foxon, Z32.** Avec ses deux fautes permises, un texte tiré au hasard passe dans {pct(PF['narrow']['P_uniform_text_admissible'])} des cas en étroit et {pct(PF['wide']['P_uniform_text_admissible'])} en large. Un clair admissible ne prouve donc rien. Foxon ne prétend d'ailleurs pas avoir résolu le Z32.")
w(f"3. **Ziraoui, Z32.** Sa phrase n'est pas désignée par le chiffré : avec les mêmes lettres et les mêmes coordonnées, au moins {bound['word_sets_same_letters'] - 1} autres groupes de mots font aussi bien ou mieux selon son critère. Sa probabilité ne dépasse pas {pct(bound['V_upper_bound_ordered'])}, quel que soit le réglage (prior uniforme sur les phrases de la liste). **Limite :** le critère note la fréquence des mots, pas le sens. Un lecteur peut trouver LABOR DAY FIND plus parlant que ALBANY DID FOR ; ce jugement n'est pas mesuré ici.")
pe = J["per_entry"]  # solde par entrée de liste
e13 = [(pe["ziraoui_z13"][k]["mean_over_list"], pe["baber_z13"][k]) for k in ("narrow", "wide")]
low32e = [min(pe["ziraoui_z32"][k][c]["lowest_over_formats"] for c in ("before_condition", "after_condition")) for k in ("narrow", "wide")]
gap13 = [(ZN["balance_bits"], BN["balance_bits"]), (ZW["balance_bits"], BW["balance_bits"])]
low32 = [(PF[k]["balance_bits"], PB[k]["balance_bits"], min(T["balance_bits_after_condition"], T["balance_bits_before_condition"])) for k, T in (("narrow", TN), ("wide", TW))]
assert all(a > c for a, c in gap13) and all(a < min(c, d) for a, c, d in low32) and all(pe["checks"].values())
w(f"4. **Comparaison au Z32.** Foxon a le solde le plus bas des trois. Ce n'est pas un effet des listes : par entrée de liste, le chiffré impose {dec(pe['foxon_z32']['narrow'])} puis {dec(pe['foxon_z32']['wide'])} bits à un clair sous la méthode de Foxon, contre {num(pe['baber_z32']['narrow'], 1)} sous celle de Baber dans les deux réglages et au moins {math.floor(low32e[0])} puis {math.floor(low32e[1])} sous celle de Ziraoui, quel que soit le format. L'ordre des soldes entre Ziraoui et Baber n'est pas stable : il dépend du moment où l'on compte la condition sur les coordonnées.\n")
w("**Non retenu, car le sens s'inverse d'un réglage à l'autre**\n")
w(f"5. **Ziraoui, Z13.** En étroit, le résultat lui est favorable : une clé tirée au hasard donne un nom de la liste dans {pct(new['chance_rate'])} des cas seulement, soit environ une fois sur {ent(round(1 / new['chance_rate'], -2))}. En large, c'est {pct(ZW['chance_rate'])}, soit une fois sur {num(1 / ZW['chance_rate'], 0)}.")
w(f"6. **Ziraoui, Z32, taux du hasard.** {pct(CR['narrow, 1970']['chance_rate'])} en étroit, {pct(CR['wide, any place']['chance_rate'])} en large.")
w(f"7. **Baber, Z32.** Solde de {bits(PB['narrow']['balance_bits'])} bits en étroit et de {bits(PB['wide']['balance_bits'])} en large.")
w(f"8. **Ziraoui et Baber au Z13.** Le solde de Ziraoui dépasse celui de Baber ({bits(gap13[0][0])} contre {bits(gap13[0][1])} bits en étroit, {bits(gap13[1][0])} contre {bits(gap13[1][1])} en large), mais l'écart vient surtout de la taille des listes. Par entrée de liste, les deux méthodes sont aussi libres l'une que l'autre à un bit près, et leur ordre s'inverse : {num(e13[0][0], 1)} contre {num(e13[0][1], 1)} en étroit, {num(e13[1][0], 1)} contre {num(e13[1][1], 1)} en large. Cette comparaison figurait à tort parmi les conclusions retenues jusqu'à la relecture de Raph du 29/12/2026 (voir le § 2 bis).\n")
w("On ne peut donc écrire ni que la solution de Ziraoui est due au hasard, ni qu'elle est établie. Le bilan montre que la conclusion dépend de choix que son texte ne fixe pas.\n")

w("## 2. Tableau d'ensemble\n")
w("Λ : nombre de clairs que la méthode peut tirer du chiffré, en bits. Solde : −log2 du nombre de clairs de la liste attendus par hasard ; négatif, il veut dire qu'on en attend au moins un. "
  "V : probabilité du clair revendiqué dans le modèle de l'auteur, avec la vraisemblance de ce modèle (définitions, § 6 et 12) et un prior uniforme sur la liste. "
  "V n'est pas 1/N_adm en général, car la vraisemblance varie d'un clair admissible à l'autre (D4 ne s'applique pas).\n")
w("| Solution | Réglage | Λ | Clairs de la liste | N_adm | Solde | Taux du hasard | V |\n|---|---|---|---|---|---|---|---|")
row = lambda *c: w("| " + " | ".join(c) + " |")
row("Baber, Z13", "étroit", num(BN["Lambda_bits"], 1), ent(BN["readings_in_list"]), ent(BN["admissible"]), bits(BN["balance_bits"]), f"{ent(BN['expected_shuffled_letters'])} attendus (a)", num(BN["V_uniform_prior"]))
row("", "large", num(BW["Lambda_bits"], 1), ent(BW["readings_in_list"]), ent(BW["admissible"]), bits(BW["balance_bits"]), f"{ent(BW['expected_shuffled_letters'])} attendus (a)", num(BW["V_uniform_prior"]))
row("Ziraoui, Z13", "étroit", num(ZN["Lambda_bits"], 1), ent(ZN["names"]), ent(ZN["admissible"]), bits(ZN["balance_bits"]), pct(new["chance_rate"]), num(zz["likelihood_narrow"]["V"]["KAYE"]))
row("", "large", num(ZW["Lambda_bits"], 1), ent(ZW["names"]), ent(ZW["admissible"]), bits(ZW["balance_bits"]), pct(ZW["chance_rate"]), num(zz["likelihood_wide"]["V"]["KAYE"]))
for n, p, ow in (("Baber, Z32", PB, "baber"), ("Foxon, Z32", PF, "foxon")):
    row(n, "étroit", num(p["narrow"]["Lambda_bits"], 1), ent(p["narrow"]["texts"]), ent(p["narrow"]["admissible"]), bits(p["narrow"]["balance_bits"]), pct(p["narrow"]["shuffle_rate"]) + " (b)", num(own[ow]["V"]))
    row("", "large", num(p["wide"]["Lambda_bits"], 1), ent(p["wide"]["texts"]), ent(p["wide"]["admissible"]), bits(p["wide"]["balance_bits"]), pct(p["wide"]["shuffle_rate"]) + " (b)", num(ownw[ow]["V"]))
row("Ziraoui, Z32", "étroit, 1970", num(TN["Lambda_bits_after_condition"], 1), num(TN["list_size"]), f"{TN['admissible_word_sets_unigram']} (c)", bits(TN["balance_bits_after_condition"]), pct(CR["narrow, 1970"]["chance_rate"]), num(TN["V_claimed_uniform_prior"]))
row("", "large", num(TW["Lambda_bits_after_condition"], 1), "non dénombrée", f"{ent(TW['admissible_word_sets'])} (c)", bits(TW["balance_bits_after_condition"]), pct(CR["wide, any place"]["chance_rate"]), f"au plus {num(bound['V_upper_bound_ordered'])}")
w("\n(a) Le taux du hasard du § 12 ne s'applique qu'à une clé fixée. Pour Baber, on donne le nombre de noms attendus quand les lettres du chiffré sont mélangées. "
  "(b) Part des mélanges du chiffré où au moins un texte de la liste passe. Cette mesure est une **extension** des définitions figées. "
  "(c) Groupes de mots, sans compter leur ordre ; avec l'ordre : "
  f"{ent(TN['admissible_ordered_unigram'])} et {ent(TW['admissible_ordered'])}. "
  f"Le solde de Ziraoui au Z32 est donné après sa condition sur les coordonnées ; avant elle, il est de {bits(TN['balance_bits_before_condition'])} en étroit et de {bits(TW['balance_bits_before_condition'])} en large. "
  "N_adm et V de Ziraoui ne se lisent jamais sans Λ et le taux du hasard (§ 12).\n")

VX = J["baber_v_exact"]
w("**Vraisemblance et prior employés pour V**\n")
w("- *Baber, Z13 (modèle C, sans homophone ni faute).* La vraisemblance d'un clair x est proportionnelle à t(x), le nombre de transpositions de la famille qui le rendent compatible avec le chiffré, donc V(x*) = t(x*) / Σ t(x), somme sur les clairs admissibles. "
  "Le prior est uniforme sur les paires prénom et nom en étroit et sur les lectures (format, prénom, nom) en large, non sur les chaînes distinctes. "
  f"Pour MARVINMERRILL, V = {VX['narrow']['t_claimed']} / {ent(VX['narrow']['sum_t_readings'])} en étroit et {VX['wide']['t_claimed']} / {ent(VX['wide']['sum_t_readings'])} en large (sommes entières exactes : `code/baber_v_exact.py`). "
  f"Ce n'est pas 1/N_adm, qui vaudrait {num(1 / BN['admissible'])} et {num(1 / BW['admissible'])}. Les {ent(BW['admissible'])} du large sont des lectures, pas des chaînes distinctes.")
w("- *Baber et Foxon, Z32 (modèle C, homophones permis).* Vraisemblance du § 6 des définitions, moyenne sur 1 à n symboles par lettre ; prior uniforme sur les textes distincts de la liste.")
w("- *Ziraoui, Z13 et Z32 (modèle F).* Vraisemblance du § 12 des définitions ; prior uniforme sur les noms de la liste au Z13, sur les phrases ordonnées avec leurs coordonnées au Z32. "
  f"Le plafond du Z32 vient de {int(bound['ordered_same_letters'])} phrases ordonnées de même vraisemblance, dont la sienne.\n")

w("## 2 bis. Solde par entrée de liste\n")
w("Le solde mêle la méthode et la taille de la liste. Le solde par entrée, −log2(E / nombre d'entrées), retire l'effet de la liste : c'est ce que le chiffré impose à un seul candidat. Pour des textes d'une seule longueur n, il vaut n log2 26 − Λ. Script : `code/bilan_per_entry.py`.\n")
w("| Solution | Étroit | Large | Remarque |\n|---|---|---|---|")
Z13E, Z32E = pe["ziraoui_z13"], pe["ziraoui_z32"]
row("Baber, Z13", num(pe["baber_z13"]["narrow"]), num(pe["baber_z13"]["wide"]), "13 lettres")
row("Ziraoui, Z13", num(Z13E["narrow"]["mean_over_list"]), num(Z13E["wide"]["mean_over_list"]), f"moyenne sur la liste ({Z13E['narrow']['names_of_3_letters']} noms de 3 lettres et {Z13E['narrow']['names_of_4_letters']} de 4 en étroit, {ent(Z13E['wide']['names_of_3_letters'])} et {ent(Z13E['wide']['names_of_4_letters'])} en large)")
row("dont noms de 3 lettres", num(Z13E["narrow"]["3_letters"]), num(Z13E["wide"]["3_letters"]), "plus bas que Baber dans les deux réglages")
row("dont noms de 4 lettres", num(Z13E["narrow"]["4_letters"]), num(Z13E["wide"]["4_letters"]), "l'ordre avec Baber s'inverse")
row("Baber, Z32", num(pe["baber_z32"]["narrow"]), num(pe["baber_z32"]["wide"]), "trois paires de symboles répétés")
row("Foxon, Z32", num(pe["foxon_z32"]["narrow"]), dec(pe["foxon_z32"]["wide"], 4), "")
for c, lab in (("before_condition", "avant"), ("after_condition", "après")):
    row(f"Ziraoui, Z32, {lab} la condition", num(Z32E["narrow"][c]["mean_over_list"], 1), num(Z32E["wide"][c]["mean_over_list"], 1), f"moyenne ; en large, de {num(Z32E['wide'][c]['lowest_over_formats'], 1)} à {num(Z32E['wide'][c]['highest_over_formats'], 1)} selon le format. Une entrée est un lieu et une phrase. Valeurs par format : `PER_ENTRY.md`")
w("\nLa coupe par longueur a été regardée après les moyennes : elle n'est pas une conclusion. "
  "Au Z32, le solde par entrée de Ziraoui dépasse celui de Baber dans les deux réglages, mais sa liste de lieux et de phrases est si longue que l'ordre des soldes, lui, n'est pas réglé en large.\n")
MO = pe["marvinmerrill_orders"]
w(f"**D'où vient le {len(MO['found'])} de {VX['narrow']['t_claimed']} / {ent(VX['narrow']['sum_t_readings'])}.** Deux ordres de colonnes donnent MARVINMERRILL : l'ordre publié {' '.join(map(str, MO['published']))}, et celui qui échange les colonnes {' et '.join(map(str, MO['columns_that_differ_from_the_published_order'][0]))}. Ce second ordre échange seulement les positions {' et '.join(map(str, MO['positions_exchanged'][0]))}, qui portent toutes deux un cercle.\n")

w("## 3. Z13 de Baber : lecture des cercles 5, 7 et 9\n")
w("| Lecture | Λ étroit | N_adm étroit | Solde étroit | N_adm large | Solde large | MARVINMERRILL admissible |\n|---|---|---|---|---|---|---|")
fr = {"identical": "identiques (retenue)", "5 differs": "5 diffère", "7 differs": "7 diffère", "9 differs": "9 diffère", "all differ": "les trois diffèrent"}
for k, lab in fr.items():
    x, y = bz["settings"]["narrow"][k], bz["settings"]["wide"][k]
    row(lab, num(x["Lambda_bits"], 1), ent(x["admissible"]), bits(x["balance_bits"]), ent(y["admissible"]), bits(y["balance_bits"]), "oui" if x["target_admissible"] and y["target_admissible"] else "non")
w("\nLa conclusion 1 tient dans toutes les lectures. Si un seul des trois cercles diffère, MARVINMERRILL sort même de la liste admissible.")
w(f"Avec un prior qui suit la fréquence des noms, V vaut {num(BN['V_name_prior'])} en étroit et {num(BW['V_name_prior'])} en large. "
  f"Restreindre aux ordres de colonnes tirés d'un mot-clé ne change rien : la liste de mots atteint {ent(bz['keyword_column_orders'])} ordres sur {ent(bz['column_orders'])}.\n")
w("Pour Ziraoui, les cercles 5, 7 et 9 n'entrent pas dans ce tableau : il leur impose à tous le chiffre 4.\n")

w("## 4. Quels choix pèsent, un par un\n")
w("**Ziraoui, Z13** (part des clés au hasard qui donnent un nom)\n")
STEP = {"published method": "méthode publiée", "+ key of Z340 or Z408": "+ clé du Z340 ou du Z408", "+ three letter-to-digit rules": "+ trois règles lettre vers chiffre",
        "+ reading of position 10": "+ lecture de la position 10", "+ signed differences": "+ différences signées", "+ Trifid read by columns": "+ Trifide lu en colonnes",
        "+ any one letter dropped or changed": "+ une lettre quelconque ôtée ou changée", "+ all short names of the census": "+ tous les noms courts du recensement",
        "+ any place of the zone or map": "+ tout lieu de la zone ou de la carte", "+ unresolved symbols as digits": "+ symboles inconnus lus comme des chiffres",
        "+ windows of 6, 8 or 10 digits": "+ fenêtres de 6, 8 ou 10 chiffres", "+ any triangle confusion": "+ toute confusion de triangles", "+ four compass pairs": "+ quatre directions",
        "direct reading": "lecture directe", "+ published path": "+ parcours publié", "+ one error": "+ une faute", "+ two errors (narrow)": "+ deux fautes (étroit)", "+ 137 paths (wide)": "+ tous les parcours (large)"}
w("| Choix ouvert, cumulé | Taux | Erreur type |\n|---|---|---|")
for s in zz["steps_opened_in_turn"]:
    row(STEP[s["step"]], pct(s["chance_rate"]), pct(s["se"]))
L = {s["step"]: s for s in zz["steps_opened_in_turn"]}
w(f"\nL'essentiel du changement vient de deux choix : la lettre corrigée librement et la liste de tous les noms courts. Avant eux, le taux reste à {pct(L['+ Trifid read by columns']['chance_rate'])}.\n")
w("**Ziraoui, Z32**\n\n| Choix ouvert, cumulé | Taux | Erreur type |\n|---|---|---|")
for s in z3["steps_opened_in_turn"]:
    row(STEP[s["step"]], pct(s["chance_rate"]), pct(s["se"]))
w("\n**Foxon, Z32**\n\n| Choix ouvert, cumulé | Λ | Part des textes au hasard admissibles |\n|---|---|---|")
for s in ph["foxon_steps_opened_in_turn"]:
    row(STEP[s["step"]], num(s["Lambda_bits"], 1), pct(s["P_uniform_text_admissible"]))

w("\n## 5. Variantes ambiguës\n")
nv = z3["narrow_variants"]
w("- Année magnétique (Ziraoui, Z32, étroit), taux du hasard : " + " ; ".join(f"{y} : {pct(CR['narrow, ' + y]['chance_rate'])}" for y in ("1960", "1965", "1970")) + ".")
w(f"- Son lieu publié est admis d'office. Sans cette faveur, aucune phrase ne passe en étroit (N_adm = {nv['1970, published place not admitted']['admissible_word_sets_unigram']}), car aucun repère testé ne retrouve son école à moins de 800 m.")
w(f"- Si tout lieu est accepté, le taux étroit monte à {pct(CR['narrow, any place']['chance_rate'])}.")
s3 = ZN["without_names_known_from_S3_only"]
w(f"- Noms connus par un seul message de forum retirés (Ziraoui, Z13) : reste {', '.join(s3['admissible_names'])}, taux {pct(s3['chance_rate'])}.")
w(f"- Condition « au plus trois chiffres » au lieu de « exactement trois » : mêmes résultats, taux {pct(ZN['variant_at_most_three_digits']['chance_rate'])}.")
w(f"- Autre modèle de langue (paires de mots) au Z32 : {TN['admissible_word_sets_bigram']} groupes de mots au lieu de {TN['admissible_word_sets_unigram']}.")
w(f"- Réussir les deux chiffrés avec la même clé tirée au hasard : {CR['narrow, 1970']['joint_hits']} cas sur {ent(CR['narrow, 1970']['random_keys'])} en étroit, {pct(CR['wide, any place']['joint_hits'] / CR['wide, any place']['random_keys'])} en large.\n")

w("## 6. Comparaison entre modèles (V, poids égaux)\n")
w("| Clair | V |\n|---|---|")
for n, k in (("KAYE", "KAYE"), ("KAY", "KAY"), ("MARVINMERRILL", "MARVINMERRILL")):
    row(f"Z13, étroit : {n}", num(VM13[k]))
for n in ("KAYE", "KAY", "MARVINMERRILL"):
    row(f"Z13, large : {n}", num(VM13W[n]))
for k, n in (("ziraoui", "Ziraoui"), ("baber", "Baber"), ("gray", "Gray"), ("foxon", "Foxon")):
    row(f"Z32, étroit : {n}", " à ".join(num(x) for x in sorted(v[k] for v in VM32)))
w(f"\n**À ne pas citer seul.** Au Z13, le V élevé de KAYE en étroit vient surtout du prior : la moitié du poids va à une liste de {ZN['names']} noms de suspects, contre {ent(BN['readings_in_list'])} noms pour Baber. En large, il tombe à {num(VM13W['KAYE'])}. "
  f"Au Z32, aucun clair ne dépasse {pct(max(max(v.values()) for v in VM32))}. Au Z32 en réglage large, V entre modèles n'est pas calculé ; seul le plafond de la conclusion 3 est établi.\n")
cm = ph["common_model"]
w("Baber et Gray dans un même modèle : le texte de Gray s'ajuste mieux que celui de Baber, d'un facteur " + " ou ".join(num(cm[k]["ratio_to_baber"]["gray"], 1) for k in cm) + " selon la loi des homophones.\n")

w("## 7. Passe adverse\n")
w("Recalcul par un second code, plus simple et écrit à part (`code/bilan_verify.py`) :\n")
for k, v in ve.items():
    if k.endswith("hit"):
        w(f"- {k.split(':')[0].replace('narrow', 'étroit').replace('wide', 'large').replace('any place', 'tout lieu')} : {ent(v['keys'])} clés, {v['independent']} succès dans les deux codes, " + ("les mêmes clés une par une." if v["same_keys_one_by_one"] else "ÉCART."))
s = ve["Baber Z13 narrow: share of names admissible"]
w(f"- Baber, Z13 étroit : part de noms admissibles {pct(s['independent'])} sur un échantillon, {pct(s['script'])} dans le compte complet (erreur type {pct(s['standard_error'])}).")
w(f"- Ziraoui, Z13 étroit : premier taux {num(new['first_estimate'])} sur {ent(zz['random_keys'])} clés. Une première vérification donnait un taux presque double ; les deux codes trouvent pourtant les mêmes clés. C'était du bruit d'échantillonnage. Le taux publié ici, {num(new['chance_rate'])} ± {num(new['se'])}, vient de {ent(new['keys'])} clés neuves.\n")
w(f"- Baber, Z13 : recompte complet en étroit, {ent(vb['Baber Z13 narrow: admissible']['independent'])} paires et V identiques. En large, taille de la liste identique et part admissible conforme sur un échantillon de chaque format de nom.")
w("- Soldes de Baber (Z13, Z32) et de Ziraoui (Z13), part des textes au hasard de Foxon : refaits par des formules ou des tirages écrits à part, concordants.")
w("- Ziraoui, Z32 : le nombre de phrases de la liste, qui fixe l'essentiel du solde, est encadré par deux calculs arrondis dans des sens opposés.")
w(f"- Ziraoui, Z32 large : sur {vw['keys']} clés, le second code trouve une phrase pour {vw['witness_found_by_second_code']}, le premier pour {vw['hits_of_the_script_on_the_same_keys']}, et ce sont les mêmes clés.")
vj = J["verify_joint"]
w(f"- Ziraoui, les deux chiffrés avec la même clé : le second code trouve {vj['narrow']['joint_second_code']} succès commun sur {ent(vj['narrow']['keys'])} clés en étroit et {vj['wide']['joint_second_code']} sur {ent(vj['wide']['keys'])} en large ; le premier en trouve {vj['narrow']['joint_script']} et {vj['wide']['joint_script']}"
  + (", sur les mêmes clés." if vj["narrow"]["same_keys_one_by_one"] and vj["wide"]["same_keys_one_by_one"] else ". En large, le second code cherche en temps limité : son compte est une borne basse."))
w("- Sans second calcul : V de Baber et de Foxon au Z32, V entre modèles, nombre exact de phrases de Ziraoui en large.\n")
w("**Objections probables d'un relecteur**\n")
for q, a in (
        ("Le réglage large est trop généreux.", "Il a été figé avant tout compte. La partie 4 montre l'effet de chaque choix, donc chacun peut s'arrêter où il veut."),
        ("Le réglage étroit est trop favorable aux auteurs.", "C'est exact : il reprend des choix faits après avoir vu le résultat. Le nombre d'essais non publiés est inconnu, et aucun calcul ici ne le corrige."),
        ("LABOR DAY FIND a un sens, les autres phrases non.", "Le bilan ne mesure pas le sens. Les deux modèles de langue, mots seuls et paires de mots, laissent passer d'autres phrases, mais un jugement humain fixé d'avance et à l'aveugle serait le bon test."),
        ("La liste de suspects a été faite après coup.", "Elle ne contient que des noms publiés avant 2021 par d'autres que Ziraoui, mais elle reste un choix. Le passage aux noms du recensement mesure ce qu'elle pèse."),
        ("Les gabarits de phrases de Baber et de Foxon sont tirés de leurs propres solutions.", "C'est exact en étroit, et cela les favorise. C'est pourquoi le solde de Baber au Z32 n'est pas retenu."),
        ("La liste de Baber n'a que des prénoms masculins.", "Le réglage le suit. Ajouter des prénoms ne ferait qu'augmenter le nombre de noms admissibles."),
        ("Des arguments extérieurs au chiffré existent.", "Ils sont hors du champ : le bilan ne dit rien de l'identité ni de la culpabilité de qui que ce soit.")):
    w(f"- *{q}* {a}")
w("\n**Non calculé** : la première version de Ziraoui pour le Z32, avec une grille de 4 × 5, dont les réglages ne sont pas publiés assez précisément.")
(b.OUT / "REPORT.md").write_text("\n".join(out) + "\n", encoding="utf-8")

# --- LaTeX macros --------------------------------------------------------------------------------
def tex(x, d=2):
    if isinstance(x, int) or abs(x) >= 1000:
        return f"{int(round(x)):,}".replace(",", "\\,")
    if abs(x) >= 0.001 or x == 0:
        return f"{x:.{d}f}" if abs(x) >= 1 else f"{x:.3g}"
    m, e = f"{x:.1e}".split("e")
    return "%s\\times 10^{%d}" % (m, int(e))


M = {"BaberZthirteenNadmNarrow": BN["admissible"], "BaberZthirteenNadmWide": BW["admissible"], "BaberZthirteenLambdaNarrow": BN["Lambda_bits"],
     "BaberZthirteenLambdaWide": BW["Lambda_bits"], "BaberZthirteenBalanceNarrow": BN["balance_bits"], "BaberZthirteenBalanceWide": BW["balance_bits"],
     "BaberZthirteenVNarrow": BN["V_uniform_prior"], "BaberZthirteenVWide": BW["V_uniform_prior"],
     "ZiraouiZthirteenLambdaNarrow": ZN["Lambda_bits"], "ZiraouiZthirteenLambdaWide": ZW["Lambda_bits"], "ZiraouiZthirteenBalanceNarrow": ZN["balance_bits"],
     "ZiraouiZthirteenBalanceWide": ZW["balance_bits"], "ZiraouiZthirteenChanceNarrow": new["chance_rate"], "ZiraouiZthirteenChanceWide": ZW["chance_rate"],
     "BaberZthirtytwoNadmNarrow": PB["narrow"]["admissible"], "BaberZthirtytwoNadmWide": PB["wide"]["admissible"], "BaberZthirtytwoBalanceNarrow": PB["narrow"]["balance_bits"],
     "BaberZthirtytwoBalanceWide": PB["wide"]["balance_bits"], "FoxonZthirtytwoRandomNarrow": PF["narrow"]["P_uniform_text_admissible"],
     "FoxonZthirtytwoRandomWide": PF["wide"]["P_uniform_text_admissible"], "FoxonZthirtytwoBalanceNarrow": PF["narrow"]["balance_bits"], "FoxonZthirtytwoBalanceWide": PF["wide"]["balance_bits"],
     "ZiraouiZthirtytwoBalanceNarrow": TN["balance_bits_after_condition"], "ZiraouiZthirtytwoBalanceWide": TW["balance_bits_after_condition"],
     "ZiraouiZthirtytwoChanceNarrow": CR["narrow, 1970"]["chance_rate"], "ZiraouiZthirtytwoChanceWide": CR["wide, any place"]["chance_rate"], "ZiraouiZthirtytwoVBound": bound["V_upper_bound_ordered"]}
(b.OUT / "numbers.tex").write_text("% generated by code/bilan_report.py, do not edit\n" + "".join("\\newcommand{\\%s}{\\ensuremath{%s}}\n" % (k, tex(v)) for k, v in M.items()), encoding="utf-8")

LOW = {w_: math.floor(min(pe["ziraoui_z32"][w_][c]["lowest_over_formats"] for c in ("before_condition", "after_condition"))) for w_ in ("narrow", "wide")}

# --- proposed register changes -------------------------------------------------------------------------
p = []
w = p.append
src = "`results/bilan/REPORT.md`, régénéré par `python3 code/bilan_run_all.py`"
w("# Changements de claims.md\n\nApprouvés par Raph le 29/12/2026 (« Tout inscrire ») et inscrits au registre le même jour. La parenthèse de S1 sur V a été précisée ensuite, avec son accord du 29/12/2026. Le même jour, il a approuvé l'ajout de réserves à S1, S2, S3 et S7 et de la ligne S8 (texte dans `paper/propositions_registre_note.md`). Après sa relecture de la note, il a approuvé le nouveau texte de S7 et H1c et la ligne S9 (texte complet dans `paper/propositions_registre_relecture.md`).\n")
w("## A. Nouvelles lignes, statut « Vérifiée par script »\n\n| Id | Affirmation | Réserves |\n|---|---|---|")
row("S1", f"Baber, Z13 : sa méthode admet {ent(BN['admissible'])} paires prénom et nom de la liste en étroit ({ent(DISTINCT)} chaînes distinctes) et {ent(BW['admissible'])} lectures en large. Le chiffré ne désigne donc pas MARVINMERRILL (V = {num(BN['V_uniform_prior'])} et {num(BW['V_uniform_prior'])}, prior uniforme sur les paires ou lectures, vraisemblance du modèle C proportionnelle au nombre de transpositions compatibles ; D4 ne s'applique pas, car cette vraisemblance n'est pas constante).", f"Réserve de I1 : si un des cercles 5, 7, 9 diffère, le nom n'est plus admissible. {src}, § 3.")
row("S2", f"Foxon, Z32 : un texte au hasard est admissible dans {pct(PF['narrow']['P_uniform_text_admissible'])} des cas en étroit et {pct(PF['wide']['P_uniform_text_admissible'])} en large.", "Foxon ne revendique pas de solution : l'écrire à chaque usage.")
row("S3", f"Ziraoui, Z32 : avec les mêmes lettres et les mêmes coordonnées, {bound['word_sets_same_letters'] - 1} autres groupes de mots font aussi bien ou mieux selon le critère retenu ; V ne dépasse pas {pct(bound['V_upper_bound_ordered'])}.", "Le critère mesure la fréquence des mots, pas le sens. Seuil fixé au score de sa propre phrase. Son lieu est admis d'office.")
row("S4", f"Ziraoui, Z13 : le taux du hasard va de {pct(new['chance_rate'])} (étroit) à {pct(ZW['chance_rate'])} (large).", "Ne citer que les deux nombres ensemble. Aucune conclusion pour ou contre.")
row("S5", f"Ziraoui, Z32 : le taux du hasard va de {pct(CR['narrow, 1970']['chance_rate'])} (étroit) à {pct(CR['wide, any place']['chance_rate'])} (large).", "Même règle que S4.")
row("S6", f"Baber, Z32 : le solde change de signe ({bits(PB['narrow']['balance_bits'])} puis {bits(PB['wide']['balance_bits'])} bits).", "Même règle que S4.")
row("S7", f"Comparaison au Z32 : le solde de Foxon est le plus bas des trois dans les deux réglages. Il l'est aussi par entrée de liste : {dec(pe['foxon_z32']['narrow'])} puis {dec(pe['foxon_z32']['wide'])} bits, contre {dec(pe['baber_z32']['narrow'])} pour Baber dans les deux réglages et au moins {LOW['narrow']} puis {LOW['wide']} pour Ziraoui, quel que soit le format.", "Ne classe pas les soldes de Ziraoui et de Baber au Z32. Le solde ignore les essais non publiés.")
row("S9", f"Comparaison au Z13, par entrée de liste : le chiffré impose à un candidat {dec(pe['ziraoui_z13']['narrow']['mean_over_list'])} bits sous la méthode de Ziraoui et {dec(pe['baber_z13']['narrow'])} sous celle de Baber en étroit, {dec(pe['ziraoui_z13']['wide']['mean_over_list'])} et {dec(pe['baber_z13']['wide'])} en large. L'ordre s'inverse.", "Même règle que S4. La valeur de Ziraoui est une moyenne sur des noms de 3 et 4 lettres.")
w("\n## B. Lignes à modifier\n")
w("- **H1c** : passer de « À vérifier » à « **Vérifiée en partie** » : les libertés se comptent dans une unité commune (Λ, solde et solde par entrée) pour les trois auteurs. Trois conclusions sont stables (S1, S2, S3), plus une comparaison au Z32 (S7). La comparaison au Z13 s'inverse (S9). La colonne d'antériorité ne change pas.")
w("- **H1b** (« le modèle pèse plus que tout le reste ») : rester « À vérifier ». Pour Ziraoui, la liste de clairs acceptés pèse autant que la méthode (§ 4 du rapport).")
w("\n## C. À inscrire parmi les formulations interdites\n")
w("- « La solution de Ziraoui est due au hasard » et « la solution de Ziraoui a une chance sur dix mille d'être fausse » : ni l'une ni l'autre ne suit des calculs.")
w("- Tout V entre modèles du Z13 cité seul : il dépend surtout de la taille des listes.")
(b.OUT / "PROPOSITIONS_CLAIMS.md").write_text("\n".join(p) + "\n", encoding="utf-8")
print("report, numbers.tex and proposals written")
