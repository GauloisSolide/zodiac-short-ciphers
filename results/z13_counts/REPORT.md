# Z13 : comptages à modèle égal

Rapport écrit par `code/z13_report.py`. Tout régénérer : `python3 code/z13_run_all.py` (Python et numpy). Modèles et lois nulles : `definitions/definitions.md`.

**Statut : provisoire.** Les égalités de positions viennent de `data/z13.csv`, transcription faite dans ce projet d'après l'image. Elles coïncident avec I1, vérifiée par lecture d'image avec une réserve : aucune reproduction ne résout bien le symbole des positions 5, 7 et 9. Raph les a aussi jugés identiques à l'œil sur l'image noir et blanc, sans lecture à l'aveugle. L'entropie de l'anglais (I3) reste à corriger. Provenance : `data/PROVENANCE.md`.

## 1. Les quatre cases

Paires prénom masculin + nom de 13 lettres : 18 039 638 (liste complète), soit 18 034 158 chaînes distinctes.

| Liste complète | Homophones interdits | Homophones permis |
| --- | --- | --- |
| Lecture directe | A0 : **0** [0,0 ; 3,7] | A1 : **2** [0,2 ; 7,2] |
| Transposition libre | B0 : **1 278 999** [1 225 316 ; 1 329 756] | B1 : **2 036 500** [1 923 310 ; 2 145 391] |

| Fréquences non nulles | Homophones interdits | Homophones permis |
| --- | --- | --- |
| Lecture directe | A0 : **0** [0,0 ; 3,7] | A1 : **0** [0,0 ; 3,7] |
| Transposition libre | B0 : **269 564** [256 660 ; 280 947] | B1 : **431 553** [405 309 ; 458 092] |

- Entre crochets, intervalles à 95 % : Poisson exact pour A0 et A1, rééchantillonnage des deux listes de noms pour B0 et B1. Le comptage lui-même est exact ; l'intervalle dit ce qu'on aurait pu obtenir avec d'autres noms du même genre.
- En chaînes distinctes (liste complète) : A0 = 0, A1 = 2, B0 = 1 278 531, B1 = 2 035 656.
- Noms en A1 : EDDIE RESENDES et EARLE DESERRES. Aucun ne passe A0.
- La seconde liste (3 728 509 paires) est incluse dans la première. Elle ne la confirme pas.

**Rapports permis (liste complète).** B1/A1 = 1 018 250, intervalle [281 881 ; 8 408 018]. B1/B0 = 1,59. B0/A0 n'est pas défini, car A0 = 0 ; il dépasse 346 717 à la borne basse. L'ancien ×639 500 divisait B0 par A1.

**Un gros rapport était attendu.** Le Z13 a 900 900 arrangements de même profil. Mélanger les lettres de chaque nom donnerait en moyenne 1,42 nom en A0, contre 0 observé. L'écart entre lecture directe et transposition vient donc surtout de la forme du chiffré, pas des noms.

## 2. Prédictions contre comptage

Nombre de paires attendues, liste complète :

| Loi nulle | A0 | A1 | B0 | B1 |
| --- | --- | --- | --- | --- |
| $Q_{unif}$ : 26 lettres équiprobables | 0,46 | 1,52 | 412 600 | 550 221 |
| $Q_{iid}$ : fréquences réelles, sans position | 1,59 | 23,69 | 1 433 257 | 2 936 509 |
| $Q_{pos}$ : fréquences réelles par position | 0,95 | 14,61 | 1 409 847 | 2 813 597 |
| $Q_{pos}$ : idem, selon la longueur du prénom | 0,69 | 9,47 | 1 385 846 | 2 678 449 |
| $Q_{perm}$ : lettres de chaque nom permutées | 1,42 | 8,18 | — | — |
| Chaîne de Markov d'ordre 1 (moyenne simulée) | — | 13,78 | — | — |
| **Observé** | **0** | **2** | **1 278 999** | **2 036 500** |

B0 et B1 sous $Q_{pos}$ sont estimés par simulation (4 000 000 tirages, erreur type d'environ 3 273 au plus), et la ligne de Markov par 2 000 listes simulées. Les autres valeurs sont exactes.

- **L'accord 1,52 contre 2 est en partie fortuit.** Avec des fréquences réalistes, on attend de 8,2 à 23,7 noms.
- **Le comptage est plutôt bas.** Sur 2 000 listes simulées par loi, 2 noms ou moins sortent avec une probabilité de 0,021 (lettres par position, moyenne 9,3) et de 0,0025 (chaîne de Markov d'ordre 1, moyenne 13,8).
- **Une cause repérable : L5=L7.** Seule, cette égalité est satisfaite par 506 803 paires, contre 848 262 attendues par position. Ce constat ne vaut que pour ces deux positions ; les autres paires de lettres à même distance n'ont pas été testées.
- **Sous transposition libre**, les lettres équiprobables sous-estiment B0 d'un facteur 3,1. Les fréquences réelles sans position donnent 1,12 fois le compte observé.

Chaque égalité prise seule, puis le compte A1 si on la retire (cas d'un symbole mal lu) :

| Égalité | Observé seule | Équiprobable | Par position | A1 sans elle |
| --- | --- | --- | --- | --- |
| L1=L12 | 875 787 | 693 832 | 875 787 | 37 |
| L3=L11 | 1 087 714 | 693 832 | 1 087 760 | 26 |
| L8=L13 | 1 147 050 | 693 832 | 1 054 910 | 45 |
| L5=L7 | 506 803 | 693 832 | 848 262 | 116 |
| L5=L9 | 1 166 154 | 693 832 | 1 189 685 | 83 |

**Lecture douteuse des positions 5, 7 et 9.** Les quatre cases, refaites pour chaque autre lecture (liste complète) :

| Lecture | Symboles | A0 | A1 | B0 | B1 |
| --- | --- | --- | --- | --- | --- |
| Retenue : 5 = 7 = 9 | 8 | 0 | 2 | 1 278 999 | 2 036 500 |
| 5 à part | 9 | 6 | 99 | 1 877 927 | 4 675 970 |
| 7 à part | 9 | 15 | 116 | 1 877 927 | 4 675 970 |
| 9 à part | 9 | 2 | 83 | 1 877 927 | 4 675 970 |
| 5, 7 et 9 tous différents | 10 | 113 | 3 225 | 3 469 374 | 12 090 030 |

Le compte en lecture directe dépend donc fortement de ce symbole : avec une autre lecture, A1 irait de 83 à 3 225. Plus largement, si une seule des cinq égalités est fausse, A1 passe de 2 à un nombre compris entre 26 et 116.

## 3. C1 : sensibilité à l'entropie

Solde en bits, $n(\log_2 26 - H) - s\log_2 26$, selon $H$ (bits par lettre). Le registre utilise 1,5.

| Chiffre | $n$ | $s$ | 0,6 | 1,0 | 1,3 | 1,5 | 1,75 | 2,0 | 2,3 | 3,0 | 4,14 | $H$ d'équilibre |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Z408 | 408 | 54 | +1419,2 | +1256,0 | +1133,6 | +1052,0 | +950,0 | +848,0 | +725,6 | +440,0 | −25,2 | 4,08 |
| Z340 | 340 | 63 | +1098,0 | +962,0 | +860,0 | +792,0 | +707,0 | +622,0 | +520,0 | +282,0 | −105,6 | 3,83 |
| Z32 | 32 | 29 | −5,1 | −17,9 | −27,5 | −33,9 | −41,9 | −49,9 | −59,5 | −81,9 | −118,4 | 0,44 |
| Z13 | 13 | 8 | +15,7 | +10,5 | +6,6 | +4,0 | +0,8 | −2,5 | −6,4 | −15,5 | −30,3 | 1,81 |

- **Le signe du Z13 bascule à $H$ = 1,81**, valeur donnée par $\log_2 26\,(1 - s/n)$. Shannon (1951, non lu en entier, voir la provenance) donne des valeurs des deux côtés : environ 2,3 bits avec des statistiques sur 8 lettres au plus, soit un solde de −6,4 ; de 0,73 à 1,59 avec 100 lettres de contexte (bornes ramenées à 26 lettres), soit +14,0 à +2,8. Un texte de 13 lettres n'a pas 100 lettres de contexte, mais le clair supposé est un nom, pas de la prose. Le signe reste donc ouvert : ne pas citer +4,0 seul.
- **Le Z32 reste négatif** sur toute la grille ; il faudrait $H$ < 0,44.
- **C1 et C2 sont la même formule** si l'on prend la même liste. Avec les 18 039 638 paires équiprobables, l'entropie vaut 1,854 bit par lettre, le solde du Z13 −0,60 bit, et le nombre attendu 1,52. Pondérée par le recensement (noms de fréquence non nulle), l'entropie tombe à 1,36 et le solde remonte à +5,9.
- Ces soldes supposent une lecture directe. Avec transposition libre, retirer au plus $\log_2 n!$, soit 32,5 bits pour le Z13.
- Référence, substitution simple : 27,6 caractères.

## 4. Valeurs annoncées

| Valeur | Annoncée | Recalculée | Verdict |
| --- | --- | --- | --- |
| pairs, full list | 18 039 638 | 18 039 638 | confirmée |
| pairs, non-zero frequencies | 3 728 509 | 3 728 509 | confirmée |
| A0, full list | 0 | 0 | confirmée |
| A1, full list | 2 | 2 | confirmée |
| B0, full list | 1 278 999 | 1 278 999 | confirmée |
| B1, full list | 2 036 500 | 2 036 500 | confirmée |
| A1, non-zero frequencies | 0 | 0 | confirmée |
| B0, non-zero frequencies | 269 564 | 269 564 | confirmée |
| A1 prediction, uniform letters | 1,52 | 1,52 | confirmée |
| A1 prediction, uniform, non-zero | 0,31 | 0,31 | confirmée |
| A1 prediction, real frequencies by position | 14,6 | 14,6 | confirmée |
| A1 with a middle initial | 49 | 49 | confirmée |
| B0 among the most common names | 6 246 | 6 246 | confirmée |

## 5. Passe adverse

Contrôles automatiques, tous passés : 13. Ils refont A1 par jointure, et B0 et B1 en Python pur par classes d'anagrammes ; comparent la règle de fusion à une affectation explicite ; retrouvent les formules par simulation. Une erreur arrête le script.

| Objection d'un relecteur | Réponse |
| --- | --- |
| « 2 contre 1,52 valide la distance d'unicité. » | Non. L'intervalle de Poisson sur 2, [0,2 ; 7,2], contient 1,52 mais laisse passer bien d'autres valeurs, et les lois réalistes prédisent davantage. |
| « Alors la formule est réfutée. » | Non plus. Elle ne dit rien des dépendances entre lettres. L'écart est d'un facteur 4,1 à 11,8, sans rapport avec sept ordres de grandeur. |
| « Vos paires ne sont pas indépendantes. » | Exact : un même prénom sert à des milliers de paires. Dans les listes simulées, la variance vaut 1,8 fois la moyenne. Les intervalles de Poisson sont donc un peu trop étroits ; les probabilités par simulation tiennent compte de cet effet. |
| « La loi nulle a été choisie après coup. » | En partie vrai. Toutes les lois essayées figurent au tableau, et aucune n'est présentée comme la bonne. |
| « La liste ne représente pas la population concernée. » | Exact : prénoms masculins, recensement de 1990, chaque nom compté une fois quelle que soit sa fréquence. Ces comptes ne sont pas des probabilités. |
| « La transposition libre est une caricature. » | C'est une borne supérieure. Une route précise doit être jugée sur sa propre famille (modèle C). |

## 6. Révision de R1 à R3 (appliquée à `claims.md` le 29/12/2026, avec l'accord de Raph)

| # | Statut | Texte |
| --- | --- | --- |
| R1 | **Réfutée** (maintenue), motif à réécrire | L'écart venait de deux modèles différents (B0 contre A1). À modèle A1 et liste égale : 2 noms observés, 1,52 attendu avec des lettres équiprobables, 8,2 à 23,7 avec des fréquences réalistes. Retirer « La formule tient » : l'accord avec les lettres équiprobables est en partie fortuit. Retirer la seconde liste comme confirmation, car elle est incluse dans la première. |
| R2 | **Réfutée telle quelle**, car aucun modèle n'est nommé | MARVINMERRILL échoue en A0 et A1 (0 égalité sur 5) et passe en B0 et B1. Toute reprise doit nommer le modèle. |
| R3 | **Réfutée telle quelle**, à scinder par modèle | En lecture directe, l'affirmation est juste en proportion : 2 paires sur 18 039 638 en A1 (1,1 × 10^-7), aucune en A0, aucune en A1 avec les fréquences non nulles. Elle est fausse sous transposition libre : 7,1 % des paires en B0 et 11,3 % en B1. |

Corrigé aussi dans C2 : nommer les modèles A1 et B0 au lieu de A et B, retirer le rapport ×639 500, et écrire « 4 classes, 5 contraintes indépendantes » au lieu de « 4 égalités ». C2 reste « à vérifier », sous la réserve de I1.
