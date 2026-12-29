# Bilan comparé des solutions de Ziraoui, Baber et Foxon (Z13 et Z32)

Produit par `python3 code/bilan_run_all.py`. Tous les nombres viennent des fichiers `results/bilan/*.json`. Réglages et listes figés avant le calcul (`definitions/claims_settings.json`, `data/lists/FROZEN.json`).

## 1. Ce qui tient, ce qui ne tient pas

Règle fixée d'avance : une conclusion n'est retenue que si elle vaut dans le réglage étroit (la méthode telle que publiée) et dans le réglage large (les choix que le texte laisse ouverts).

**Retenu dans les deux réglages**

1. **Baber, Z13.** Le chiffré ne désigne pas MARVINMERRILL. Sa méthode admet 12 524 paires prénom et nom de sa propre liste en étroit (12 518 chaînes distinctes) et 18 060 546 lectures en large. Avec les lettres du chiffré mélangées au hasard, on en attendrait 6 133 et 14 500 118.
2. **Foxon, Z32.** Avec ses deux fautes permises, un texte tiré au hasard passe dans 21,0 % des cas en étroit et 99,99 % en large. Un clair admissible ne prouve donc rien. Foxon ne prétend d'ailleurs pas avoir résolu le Z32.
3. **Ziraoui, Z32.** Sa phrase n'est pas désignée par le chiffré : avec les mêmes lettres et les mêmes coordonnées, au moins 9 autres groupes de mots font aussi bien ou mieux selon son critère. Sa probabilité ne dépasse pas 1,3 %, quel que soit le réglage (prior uniforme sur les phrases de la liste). **Limite :** le critère note la fréquence des mots, pas le sens. Un lecteur peut trouver LABOR DAY FIND plus parlant que ALBANY DID FOR ; ce jugement n'est pas mesuré ici.
4. **Comparaison au Z32.** Foxon a le solde le plus bas des trois. Ce n'est pas un effet des listes : par entrée de liste, le chiffré impose 2,3 puis 0,0 bits à un clair sous la méthode de Foxon, contre 14,1 sous celle de Baber dans les deux réglages et au moins 65 puis 48 sous celle de Ziraoui, quel que soit le format. L'ordre des soldes entre Ziraoui et Baber n'est pas stable : il dépend du moment où l'on compte la condition sur les coordonnées.

**Non retenu, car le sens s'inverse d'un réglage à l'autre**

5. **Ziraoui, Z13.** En étroit, le résultat lui est favorable : une clé tirée au hasard donne un nom de la liste dans 0,0094 % des cas seulement, soit environ une fois sur 10 600. En large, c'est 19,6 %, soit une fois sur 5.
6. **Ziraoui, Z32, taux du hasard.** 0,089 % en étroit, 93,1 % en large.
7. **Baber, Z32.** Solde de +8,6 bits en étroit et de −2,3 en large.
8. **Ziraoui et Baber au Z13.** Le solde de Ziraoui dépasse celui de Baber (+9,6 contre −11,0 bits en étroit, −4,2 contre −22,3 en large), mais l'écart vient surtout de la taille des listes. Par entrée de liste, les deux méthodes sont aussi libres l'une que l'autre à un bit près, et leur ordre s'inverse : 13,5 contre 13,2 en étroit, 8,5 contre 9,5 en large. Cette comparaison figurait à tort parmi les conclusions retenues jusqu'à la relecture de Raph du 29/12/2026 (voir le § 2 bis).

On ne peut donc écrire ni que la solution de Ziraoui est due au hasard, ni qu'elle est établie. Le bilan montre que la conclusion dépend de choix que son texte ne fixe pas.

## 2. Tableau d'ensemble

Λ : nombre de clairs que la méthode peut tirer du chiffré, en bits. Solde : −log2 du nombre de clairs de la liste attendus par hasard ; négatif, il veut dire qu'on en attend au moins un. V : probabilité du clair revendiqué dans le modèle de l'auteur, avec la vraisemblance de ce modèle (définitions, § 6 et 12) et un prior uniforme sur la liste. V n'est pas 1/N_adm en général, car la vraisemblance varie d'un clair admissible à l'autre (D4 ne s'applique pas).

| Solution | Réglage | Λ | Clairs de la liste | N_adm | Solde | Taux du hasard | V |
|---|---|---|---|---|---|---|---|
| Baber, Z13 | étroit | 48,0 | 18 039 638 | 12 524 | −11,0 | 6 133 attendus (a) | 1,3 × 10^−4 |
|  | large | 51,6 | 3 779 206 177 | 18 060 546 | −22,3 | 14 500 118 attendus (a) | 5,8 × 10^−8 |
| Ziraoui, Z13 | étroit | 4,2 | 15 | 2 | +9,6 | 0,0094 % | 0,80 |
|  | large | 10,4 | 6 640 | 21 | −4,2 | 19,6 % | 0,038 |
| Baber, Z32 | étroit | 136,3 | 44 | 9 | +8,6 | 0,45 % (b) | 0,14 |
|  | large | 136,3 | 89 230 | 44 | −2,3 | 73,5 % (b) | 0,030 |
| Foxon, Z32 | étroit | 148,2 | 4 | 2 | +0,3 | 68,8 % (b) | 0,62 |
|  | large | 150,4 | 89 393 | 89 393 | −16,4 | 100 % (b) | 1,8 × 10^−5 |
| Ziraoui, Z32 | étroit, 1970 | 57,0 | 1,5 × 10^15 | 12 (c) | +19,9 | 0,089 % | 0,0070 |
|  | large | 78,2 | non dénombrée | 10 670 (c) | +0,6 | 93,1 % | au plus 0,013 |

(a) Le taux du hasard du § 12 ne s'applique qu'à une clé fixée. Pour Baber, on donne le nombre de noms attendus quand les lettres du chiffré sont mélangées. (b) Part des mélanges du chiffré où au moins un texte de la liste passe. Cette mesure est une **extension** des définitions figées. (c) Groupes de mots, sans compter leur ordre ; avec l'ordre : 126 et 127 508. Le solde de Ziraoui au Z32 est donné après sa condition sur les coordonnées ; avant elle, il est de +15,5 en étroit et de −7,7 en large. N_adm et V de Ziraoui ne se lisent jamais sans Λ et le taux du hasard (§ 12).

**Vraisemblance et prior employés pour V**

- *Baber, Z13 (modèle C, sans homophone ni faute).* La vraisemblance d'un clair x est proportionnelle à t(x), le nombre de transpositions de la famille qui le rendent compatible avec le chiffré, donc V(x*) = t(x*) / Σ t(x), somme sur les clairs admissibles. Le prior est uniforme sur les paires prénom et nom en étroit et sur les lectures (format, prénom, nom) en large, non sur les chaînes distinctes. Pour MARVINMERRILL, V = 2 / 14 851 en étroit et 2 / 34 590 449 en large (sommes entières exactes : `code/baber_v_exact.py`). Ce n'est pas 1/N_adm, qui vaudrait 8,0 × 10^−5 et 5,5 × 10^−8. Les 18 060 546 du large sont des lectures, pas des chaînes distinctes.
- *Baber et Foxon, Z32 (modèle C, homophones permis).* Vraisemblance du § 6 des définitions, moyenne sur 1 à n symboles par lettre ; prior uniforme sur les textes distincts de la liste.
- *Ziraoui, Z13 et Z32 (modèle F).* Vraisemblance du § 12 des définitions ; prior uniforme sur les noms de la liste au Z13, sur les phrases ordonnées avec leurs coordonnées au Z32. Le plafond du Z32 vient de 78 phrases ordonnées de même vraisemblance, dont la sienne.

## 2 bis. Solde par entrée de liste

Le solde mêle la méthode et la taille de la liste. Le solde par entrée, −log2(E / nombre d'entrées), retire l'effet de la liste : c'est ce que le chiffré impose à un seul candidat. Pour des textes d'une seule longueur n, il vaut n log2 26 − Λ. Script : `code/bilan_per_entry.py`.

| Solution | Étroit | Large | Remarque |
|---|---|---|---|
| Baber, Z13 | 13,15 | 9,50 | 13 lettres |
| Ziraoui, Z13 | 13,55 | 8,52 | moyenne sur la liste (3 noms de 3 lettres et 12 de 4 en étroit, 973 et 5 667 en large) |
| dont noms de 3 lettres | 11,58 | 7,70 | plus bas que Baber dans les deux réglages |
| dont noms de 4 lettres | 15,43 | 8,72 | l'ordre avec Baber s'inverse |
| Baber, Z32 | 14,10 | 14,10 | trois paires de symboles répétés |
| Foxon, Z32 | 2,25 | 0,0001 |  |
| Ziraoui, Z32, avant la condition | 65,9 | 56,2 | moyenne ; en large, de 48,9 à 61,4 selon le format. Une entrée est un lieu et une phrase. Valeurs par format : `PER_ENTRY.md` |
| Ziraoui, Z32, après la condition | 70,2 | 64,6 | moyenne ; en large, de 55,2 à 70,2 selon le format. Une entrée est un lieu et une phrase. Valeurs par format : `PER_ENTRY.md` |

La coupe par longueur a été regardée après les moyennes : elle n'est pas une conclusion. Au Z32, le solde par entrée de Ziraoui dépasse celui de Baber dans les deux réglages, mais sa liste de lieux et de phrases est si longue que l'ordre des soldes, lui, n'est pas réglé en large.

**D'où vient le 2 de 2 / 14 851.** Deux ordres de colonnes donnent MARVINMERRILL : l'ordre publié 6 5 1 2 3 7 4, et celui qui échange les colonnes 5 et 7. Ce second ordre échange seulement les positions 7 et 9, qui portent toutes deux un cercle.

## 3. Z13 de Baber : lecture des cercles 5, 7 et 9

| Lecture | Λ étroit | N_adm étroit | Solde étroit | N_adm large | Solde large | MARVINMERRILL admissible |
|---|---|---|---|---|---|---|
| identiques (retenue) | 48,0 | 12 524 | −11,0 | 18 060 546 | −22,3 | oui |
| 5 diffère | 51,5 | 47 566 | −14,5 | 45 189 528 | −24,6 | non |
| 7 diffère | 51,0 | 48 380 | −14,0 | 85 028 436 | −25,3 | non |
| 9 diffère | 52,3 | 92 418 | −15,3 | 104 271 842 | −25,9 | non |
| les trois diffèrent | 54,6 | 232 514 | −17,6 | 228 168 432 | −27,6 | non |

La conclusion 1 tient dans toutes les lectures. Si un seul des trois cercles diffère, MARVINMERRILL sort même de la liste admissible.
Avec un prior qui suit la fréquence des noms, V vaut 0,0035 en étroit et 7,6 × 10^−5 en large. Restreindre aux ordres de colonnes tirés d'un mot-clé ne change rien : la liste de mots atteint 5 040 ordres sur 5 040.

Pour Ziraoui, les cercles 5, 7 et 9 n'entrent pas dans ce tableau : il leur impose à tous le chiffre 4.

## 4. Quels choix pèsent, un par un

**Ziraoui, Z13** (part des clés au hasard qui donnent un nom)

| Choix ouvert, cumulé | Taux | Erreur type |
|---|---|---|
| méthode publiée | 0,0075 % | 0,0043 % |
| + clé du Z340 ou du Z408 | 0,013 % | 0,0056 % |
| + trois règles lettre vers chiffre | 0,083 % | 0,014 % |
| + lecture de la position 10 | 0,10 % | 0,016 % |
| + différences signées | 0,10 % | 0,016 % |
| + Trifide lu en colonnes | 0,14 % | 0,019 % |
| + une lettre quelconque ôtée ou changée | 1,9 % | 0,068 % |
| + tous les noms courts du recensement | 19,6 % | 0,20 % |

L'essentiel du changement vient de deux choix : la lettre corrigée librement et la liste de tous les noms courts. Avant eux, le taux reste à 0,14 %.

**Ziraoui, Z32**

| Choix ouvert, cumulé | Taux | Erreur type |
|---|---|---|
| méthode publiée | 0,10 % | 0,022 % |
| + tout lieu de la zone ou de la carte | 2,0 % | 0,099 % |
| + clé du Z340 ou du Z408 | 2,3 % | 0,11 % |
| + symboles inconnus lus comme des chiffres | 21,7 % | 0,29 % |
| + trois règles lettre vers chiffre | 28,3 % | 1,2 % |
| + fenêtres de 6, 8 ou 10 chiffres | 66,7 % | 1,2 % |
| + toute confusion de triangles | 77,5 % | 1,1 % |
| + quatre directions | 93,1 % | 0,66 % |

**Foxon, Z32**

| Choix ouvert, cumulé | Λ | Part des textes au hasard admissibles |
|---|---|---|
| lecture directe | 136,3 | 0,0057 % |
| + parcours publié | 137,3 | 0,011 % |
| + une faute | 143,6 | 0,86 % |
| + deux fautes (étroit) | 148,2 | 21,0 % |
| + tous les parcours (large) | 150,4 | 99,99 % |

## 5. Variantes ambiguës

- Année magnétique (Ziraoui, Z32, étroit), taux du hasard : 1960 : 0,054 % ; 1965 : 0,067 % ; 1970 : 0,089 %.
- Son lieu publié est admis d'office. Sans cette faveur, aucune phrase ne passe en étroit (N_adm = 0), car aucun repère testé ne retrouve son école à moins de 800 m.
- Si tout lieu est accepté, le taux étroit monte à 2,2 %.
- Noms connus par un seul message de forum retirés (Ziraoui, Z13) : reste KAYE, taux 0,0015 %.
- Condition « au plus trois chiffres » au lieu de « exactement trois » : mêmes résultats, taux 0,0080 %.
- Autre modèle de langue (paires de mots) au Z32 : 23 groupes de mots au lieu de 12.
- Réussir les deux chiffrés avec la même clé tirée au hasard : 0 cas sur 400 000 en étroit, 18,4 % en large.

## 6. Comparaison entre modèles (V, poids égaux)

| Clair | V |
|---|---|
| Z13, étroit : KAYE | 0,80 |
| Z13, étroit : KAY | 0,20 |
| Z13, étroit : MARVINMERRILL | 9,2 × 10^−9 |
| Z13, large : KAYE | 0,0048 |
| Z13, large : KAY | 0,0071 |
| Z13, large : MARVINMERRILL | 5,0 × 10^−8 |
| Z32, étroit : Ziraoui | 0,0059 à 0,0069 |
| Z32, étroit : Baber | 0,0046 à 0,023 |
| Z32, étroit : Gray | 0,011 à 0,030 |
| Z32, étroit : Foxon | 1,8 × 10^−6 à 2,1 × 10^−6 |

**À ne pas citer seul.** Au Z13, le V élevé de KAYE en étroit vient surtout du prior : la moitié du poids va à une liste de 15 noms de suspects, contre 18 039 638 noms pour Baber. En large, il tombe à 0,0048. Au Z32, aucun clair ne dépasse 3,0 %. Au Z32 en réglage large, V entre modèles n'est pas calculé ; seul le plafond de la conclusion 3 est établi.

Baber et Gray dans un même modèle : le texte de Gray s'ajuste mieux que celui de Baber, d'un facteur 1,3 ou 2,3 selon la loi des homophones.

## 7. Passe adverse

Recalcul par un second code, plus simple et écrit à part (`code/bilan_verify.py`) :

- Ziraoui Z13 étroit : 400 000 clés, 30 succès dans les deux codes, les mêmes clés une par une.
- Ziraoui Z13 large : 3 000 clés, 603 succès dans les deux codes, les mêmes clés une par une.
- Ziraoui Z32 étroit, tout lieu : 600 clés, 10 succès dans les deux codes, les mêmes clés une par une.
- Ziraoui Z32 étroit, 1970 : 12 000 clés, 13 succès dans les deux codes, les mêmes clés une par une.
- Baber, Z13 étroit : part de noms admissibles 0,064 % sur un échantillon, 0,069 % dans le compte complet (erreur type 0,0048 %).
- Ziraoui, Z13 étroit : premier taux 7,5 × 10^−5 sur 400 000 clés. Une première vérification donnait un taux presque double ; les deux codes trouvent pourtant les mêmes clés. C'était du bruit d'échantillonnage. Le taux publié ici, 9,4 × 10^−5 ± 7,7 × 10^−6, vient de 1 600 000 clés neuves.

- Baber, Z13 : recompte complet en étroit, 12 524 paires et V identiques. En large, taille de la liste identique et part admissible conforme sur un échantillon de chaque format de nom.
- Soldes de Baber (Z13, Z32) et de Ziraoui (Z13), part des textes au hasard de Foxon : refaits par des formules ou des tirages écrits à part, concordants.
- Ziraoui, Z32 : le nombre de phrases de la liste, qui fixe l'essentiel du solde, est encadré par deux calculs arrondis dans des sens opposés.
- Ziraoui, Z32 large : sur 80 clés, le second code trouve une phrase pour 71, le premier pour 71, et ce sont les mêmes clés.
- Ziraoui, les deux chiffrés avec la même clé : le second code trouve 0 succès commun sur 400 000 clés en étroit et 276 sur 1 500 en large ; le premier en trouve 0 et 276, sur les mêmes clés.
- Sans second calcul : V de Baber et de Foxon au Z32, V entre modèles, nombre exact de phrases de Ziraoui en large.

**Objections probables d'un relecteur**

- *Le réglage large est trop généreux.* Il a été figé avant tout compte. La partie 4 montre l'effet de chaque choix, donc chacun peut s'arrêter où il veut.
- *Le réglage étroit est trop favorable aux auteurs.* C'est exact : il reprend des choix faits après avoir vu le résultat. Le nombre d'essais non publiés est inconnu, et aucun calcul ici ne le corrige.
- *LABOR DAY FIND a un sens, les autres phrases non.* Le bilan ne mesure pas le sens. Les deux modèles de langue, mots seuls et paires de mots, laissent passer d'autres phrases, mais un jugement humain fixé d'avance et à l'aveugle serait le bon test.
- *La liste de suspects a été faite après coup.* Elle ne contient que des noms publiés avant 2021 par d'autres que Ziraoui, mais elle reste un choix. Le passage aux noms du recensement mesure ce qu'elle pèse.
- *Les gabarits de phrases de Baber et de Foxon sont tirés de leurs propres solutions.* C'est exact en étroit, et cela les favorise. C'est pourquoi le solde de Baber au Z32 n'est pas retenu.
- *La liste de Baber n'a que des prénoms masculins.* Le réglage le suit. Ajouter des prénoms ne ferait qu'augmenter le nombre de noms admissibles.
- *Des arguments extérieurs au chiffré existent.* Ils sont hors du champ : le bilan ne dit rien de l'identité ni de la culpabilité de qui que ce soit.

**Non calculé** : la première version de Ziraoui pour le Z32, avec une grille de 4 × 5, dont les réglages ne sont pas publiés assez précisément.
