# Provenance des données primaires

Accès : 29/12/2026 (UTC). Contrôle : `python3 code/verify_transcriptions.py`.

## 1. Images

| Fichier | Contenu | Origine | SHA-256 |
|---|---|---|---|
| `images/z32_letter_1970-06-26.jpg` | Lettre « Button », page entière, scan couleur, 1000×1395 | [zodiackiller.com](https://zodiackiller.com/PLHR.html), `images/phillips66letter.jpg` | `ca3435e8c217bb5770b89becfd97fd95e5b9c808b0497dbacd7fbafb04052dbc` |
| `images/z32_map_phillips66.jpg` | Carte Phillips 66 annotée, scan couleur, 1000×1163 | [zodiackiller.com](https://zodiackiller.com/PMHR.html), `images/phillipsmap.jpg` | `5355967ce8c0d173591e9608fdaf5f4bb6e7caffd4322625f5be25e5f7be475e` |
| `images/z13_letter_excerpt_1970-04-20.png` | Lettre « My name is », haut de page, noir et blanc, 655×236 | Figure 7 de [arXiv:2403.17350v1](https://arxiv.org/abs/2403.17350) | `c690968d01ee31a99150c1d74de3e69e85dc820fa2be3eb65d280d41cff16878` |

- **Chemin suivi.** Les trois fichiers ont été extraits du PDF arXiv d'Oranchak, Blake et Van Eycke avec `pdfimages`. Pour la lettre du 26 juin et la carte, le SHA-256 est identique à celui des fichiers servis par zodiackiller.com : ce sont les mêmes octets.
- **Empreintes.** Le SHA-256 du tableau est celui des fichiers d'origine, conservés tels quels dans `images/originals.tar` (empreintes complètes dans son `SHA256SUMS`). Les copies ouvertes de `images/` ont reçu des métadonnées C2PA lors de l'enregistrement dans le dossier du projet : leur empreinte diffère, leurs pixels sont identiques (vérifié).
- **Z13.** La figure arXiv est un extrait mis en forme. Elle a été comparée à l'œil avec la page entière [mynameisletter.gif](https://zodiackiller.com/images/mynameisletter.gif) (640×829, SHA-256 `ad7b7bf1…fb5e8ff`, consultée mais non copiée ici). Même tracé, même réglette « San Francisco Police » : c'est probablement la même photographie, donc pas un second témoin indépendant.
- **Z13, seconde reproduction, en couleur.** [Galerie zodiackillerfacts.com](https://zodiackillerfacts.com/gallery/displayimage.php?album=11&pid=161), 407×576, SHA-256 `a0ec5768a0afb3afdb57813e5cc3dacec92c99a94730c9f04b1af36a09c1ac69` (consultée agrandie dans le navigateur, non copiée). Sans la réglette de police, donc une autre prise de vue du même document. Site privé tenu par un auteur sur l'affaire ; seule l'image est utilisée.
- **Carte, version plus grande :** [hugemap.jpg](https://zodiackiller.com/images/hugemap.jpg), 1967×2287, SHA-256 `28886d7a…92f73d` (non copiée).
- **Nature.** Ce sont des reproductions des lettres, pas les originaux. zodiackiller.com (T. Voigt) est un site d'archives privé ; seules ses images sont utilisées, aucune de ses lectures.

## 2. Corroboration officielle (FBI)

[Dossier FBI 9-49911, fichier 3 sur 5](https://commons.wikimedia.org/wiki/File:FBIZodiacFile3.pdf) (258 pages, SHA-1 `dd828e37ae5360e3f1ff66c3552fcce5db27bf38`). Pages du PDF lues à l'écran :

| Page | Date | Contenu |
|---|---|---|
| 171-172 | 28/04/1970 | Pièces Qc45 à Qc47 : enveloppe postée le 20 avril 1970 et lettre « This is the Zodiac… ». Aucun déchiffrement obtenu pour la partie chiffrée de Qc46. |
| 225 | 15/07/1970 | Pièce Qc51 : photographie de l'enveloppe postée le 26 juin 1970, de la carte et de la lettre. |
| 231 | 20/07/1970 | Aucun déchiffrement obtenu pour les symboles de Qc51. |
| 243 | août 1970 | La mention du « Mt. Diablo code » renvoie probablement à la carte de Qc51. |

Survol en vignettes des fichiers 1 à 5 (1 037 pages, sauf 5 : 351-373 et quelques bas de planche) : aucune reproduction du Z13, du Z32 ni de la carte repérée. Le FBI atteste les envois et leurs dates, pas la suite des symboles.

## 3. Transcription

- **Méthode.** Lecture visuelle par Claude sur images agrandies, puis contrôle des positions 5, 7 et 9 sur la reproduction couleur. `z13.csv` et `z32.csv` : une ligne par position, avec confiance et lectures possibles.
- **Indépendance.** Aucune transcription de revendiquant n'a servi à remplir les fichiers. Mais les égalités de I1 et les comptes de I2 étaient connus avant la lecture : elle n'est pas aveugle. Seules les positions 5, 7 et 9 du Z13 ont eu une seconde lecture (voir plus bas) ; une lecture aveugle de l'ensemble reste souhaitable.
- **Glyphes.** La colonne `glyph` est une approximation Unicode ; seule `symbol_id` fait foi.

### Z13

`A E N ⌖ ⑧ K ⑧ M ⑧ ⟂ N A M`

- **Positions 5, 7 et 9 (cercle contenant une sorte de 8 ou de croix).** Sur la copie noir et blanc, l'orientation du dessin intérieur semble varier. Sur la copie couleur, les trois montrent la même structure : un croisement central et des vides clairs autour. Lecture retenue : un seul symbole. La résolution (cercles d'une dizaine de pixels) ne permet pas de le prouver.
- **Seconde lecture des positions 5, 7 et 9.** Raph, le 29/12/2026, sur `images/z13_letter_excerpt_1970-04-20.png` : les trois cercles lui ont « l'air identique[s] ». Lecture non aveugle, sur la même image peu résolue : elle concorde avec la première mais ne lève pas la réserve de résolution. Si l'un des trois diffère, on a 9 symboles ; si les trois diffèrent, 10.
- **Position 10 (T renversé, bras droit recourbé).** Forme incertaine, mais unique : sans effet sur les égalités.

### Z32

Ligne 1 (17) : `C △ J I ■ O ꓘ ⚓ A M ꟻ ▲ Ω O R T G`
Ligne 2 (15) : `X ⊙ F D V τ ◪ H C E L ⌖ P W △`

- **Répétitions :** C (1, 26), △ (2, 32), O (6, 14).
- **Position 24.** Le carré à moitié plein paraît presque plein sur les copies noir et blanc ; le scan couleur montre le coin blanc. Il est donc distinct du carré plein (5).
- **Positions 4, 8 et 23.** Nom du symbole discutable, sans effet sur le compte.
- **Convention.** Lettre et miroir (F et ꟻ), forme vide et forme pleine (△ et ▲) comptent comme distincts.

### Carte

Cercle barré d'une croix centré sur le mont Diablo, avec 0 en haut, 3 à droite, 6 en bas, 9 à gauche, et la note manuscrite « 0 is to be set to Mag. N. ». Échelle imprimée : un pouce pour environ 6,4 miles.

## 4. Constantes

- **Entropie de l'anglais.** C. E. Shannon, « Prediction and Entropy of Printed English », *Bell System Technical Journal* 30(1), 50-64, 1951, DOI [10.1002/j.1538-7305.1951.tb01366.x](https://doi.org/10.1002/j.1538-7305.1951.tb01366.x) (métadonnées contrôlées sur Crossref). [Copie consultée](https://sites.socsci.uci.edu/~rfutrell/teaching/itl-davis/readings/shannon1951prediction.pdf). **Non lu en entier** : p. 50, 51, 54, 58 (en partie), 63 et 64 vues à l'écran. L'introduction (p. 50) donne environ 2,3 bits par lettre (statistiques sur 8 lettres au plus) et de l'ordre de 1 bit par lettre (jusqu'à 100 lettres). Le tableau de la p. 64 donne, colonne 100, des bornes de 0,6 et 1,3 bit (alphabet de 27 signes). La p. 54 donne le facteur 4,5/5,5 pour passer de 26 à 27 signes.
- **Z408, 54 symboles.** arXiv:2403.17350v1, p. 36 (portion résolue de 390 caractères). Recompté sur la clé de la figure 4 : 54 (`z408_key_counts.csv`). Les 18 derniers caractères se lisent avec cette même clé (p. 36), donc ils n'ajoutent pas de symbole.
- **Z340, 63 symboles.** Même article, p. 23, et répété plus loin. Recompté sur la clé de la figure 44 (`z340_key.csv`).
- **Clés du Z408 et du Z340** (`z408_key.csv`, `z340_key.csv`, 29/12/2026). Lues à l'œil sur les figures 4 (p. imprimée 3) et 44 (p. imprimée 30) de arXiv:2403.17350v1, SHA-256 du PDF `8bbdbea255b64dfe8f7125377133cdfb45fff240a70ff677fc1e5f4e43b56b99`. 54 et 63 symboles ; le Z408 concorde avec `z408_key_counts.csv`. Réserve : le G du Z32 est identifié au signe en forme de 6 des deux clés.
- **Lecture de cet article** : corps lu, annexes parcourues.
- **Foxon, ePrint 2023/982** : lu en entier le 29/12/2026. Les comptes de I2 ne reposent pas sur lui.

## 5. Droits

- **Lettres du 20 avril et du 26 juin 1970.** Wikisource (20 avril) et Wikimedia Commons ([lettre du 26 juin](https://commons.wikimedia.org/wiki/File:Zodiac-Colour-SFC.jpg), [20 avril](https://commons.wikimedia.org/wiki/File:Zodiac-name.gif)) les déclarent dans le domaine public aux États-Unis ; motif donné par Wikisource : publication sans mention de copyright. Déclaration de contributeurs, non vérifiée en droit.
- **Carte Phillips 66.** Œuvre commerciale, statut **non établi**. Ne pas la reproduire dans l'article sans vérification ; la citer ou en redessiner l'annotation.
- **Dossier FBI.** Indiqué domaine public sur Commons.
- **Figures de l'article arXiv.** Licence non relevée ; reprendre les images depuis la source d'origine.

## 6. Listes de noms

- **Fichier :** `data/raw/names-0.3.0.tar.gz`, paquet PyPI `names` 0.3.0 (T. Hunner, licence MIT), [archive d'origine](https://files.pythonhosted.org/packages/44/4e/f9cb7ef2df0250f4ba3334fbdabaa94f9c88097089763d8e85ada8092f84/names-0.3.0.tar.gz).
- **SHA-256 :** `726e46254f2ed03f1ffb5d941dae3bc67c35123941c29becd02d48d0caa2a671` (recalculé, identique à `code/z13_config.json`).
- **Contenu utilisé :** `dist.male.first` (1 219 lignes) et `dist.all.last` (88 799 lignes).
- **Origine « recensement américain de 1990 » :** déclarée par le README du paquet (« public domain, derived from 1990 Census data »), **contrôlée le 29/12/2026** : `dist.male.first`, `dist.female.first` et `dist.all.last` sont identiques, octet pour octet, aux fichiers du [Census Bureau](https://www2.census.gov/topics/genealogy/1990surnames/).

## 7. Listes de clairs du § 13 (figées par Raph le 29/12/2026)

Sources, licences, règles et réserves : `lists/LISTS.md` (en anglais). Empreintes : `lists/SHA256SUMS`. Construction : `code/build_lists.py` et `code/build_unigrams.py`.
