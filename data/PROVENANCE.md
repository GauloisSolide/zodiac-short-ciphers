# Provenance of the primary data

English translation of `PROVENANCE.fr.md`, for readers. The French file is the working version: if the two differ, the French one prevails. Neither file has been checked by an independent reader.

Accessed on 29 December 2026 (UTC). Check: `python3 code/verify_transcriptions.py`. The files of the folder `images/` are named below but are not included in this archive. I1 and I2 are entries of the working register, which is not included either: I1 is the list of equal positions in Z13, and I2 the number of symbols of each cipher.

## 1. Images

| File | Content | Origin | SHA-256 |
|---|---|---|---|
| `images/z32_letter_1970-06-26.jpg` | "Button" letter, full page, colour scan, 1000×1395 | [zodiackiller.com](https://zodiackiller.com/PLHR.html), `images/phillips66letter.jpg` | `ca3435e8c217bb5770b89becfd97fd95e5b9c808b0497dbacd7fbafb04052dbc` |
| `images/z32_map_phillips66.jpg` | Annotated Phillips 66 map, colour scan, 1000×1163 | [zodiackiller.com](https://zodiackiller.com/PMHR.html), `images/phillipsmap.jpg` | `5355967ce8c0d173591e9608fdaf5f4bb6e7caffd4322625f5be25e5f7be475e` |
| `images/z13_letter_excerpt_1970-04-20.png` | "My name is" letter, top of the page, black and white, 655×236 | Figure 7 of [arXiv:2403.17350v1](https://arxiv.org/abs/2403.17350) | `c690968d01ee31a99150c1d74de3e69e85dc820fa2be3eb65d280d41cff16878` |

- **How they were obtained.** The three files were extracted with `pdfimages` from the arXiv PDF of Oranchak, Blake and Van Eycke. For the letter of 26 June and the map, the SHA-256 is the same as that of the files served by zodiackiller.com: they are the same bytes.
- **Digests.** The SHA-256 in the table is that of the original files, kept unchanged in `images/originals.tar` (full digests in its `SHA256SUMS`). The open copies in `images/` received C2PA metadata when they were saved in the project folder: their digest differs, their pixels are identical (checked).
- **Z13.** The arXiv figure is a formatted excerpt. It was compared by eye with the full page [mynameisletter.gif](https://zodiackiller.com/images/mynameisletter.gif) (640×829, SHA-256 `ad7b7bf1…fb5e8ff`, consulted but not copied here). Same strokes, same "San Francisco Police" ruler: it is probably the same photograph, and therefore not a second independent witness.
- **Z13, second reproduction, in colour.** [zodiackillerfacts.com gallery](https://zodiackillerfacts.com/gallery/displayimage.php?album=11&pid=161), 407×576, SHA-256 `a0ec5768a0afb3afdb57813e5cc3dacec92c99a94730c9f04b1af36a09c1ac69` (consulted enlarged in the browser, not copied). Without the police ruler, so another photograph of the same document. A private site kept by an author on the case; only the image is used.
- **Map, larger version:** [hugemap.jpg](https://zodiackiller.com/images/hugemap.jpg), 1967×2287, SHA-256 `28886d7a…92f73d` (not copied).
- **Nature.** These are reproductions of the letters, not the originals. zodiackiller.com (T. Voigt) is a private archive site; only its images are used, none of its readings.

## 2. Official corroboration (FBI)

[FBI file 9-49911, part 3 of 5](https://commons.wikimedia.org/wiki/File:FBIZodiacFile3.pdf) (258 pages, SHA-1 `dd828e37ae5360e3f1ff66c3552fcce5db27bf38`). Pages of the PDF read on screen:

| Page | Date | Content |
|---|---|---|
| 171-172 | 28 April 1970 | Items Qc45 to Qc47: envelope postmarked 20 April 1970 and letter "This is the Zodiac…". No decipherment obtained for the enciphered part of Qc46. |
| 225 | 15 July 1970 | Item Qc51: photograph of the envelope postmarked 26 June 1970, of the map and of the letter. |
| 231 | 20 July 1970 | No decipherment obtained for the symbols of Qc51. |
| 243 | August 1970 | The mention of the "Mt. Diablo code" probably refers to the map of Qc51. |

Parts 1 to 5 were skimmed as thumbnails (1,037 pages, except part 5, pages 351-373, and a few bottoms of sheets): no reproduction of Z13, of Z32 or of the map was noticed. The FBI attests the mailings and their dates, not the sequence of symbols.

## 3. Transcription

- **Method.** Visual reading by Claude, an AI model, on enlarged images, then a check of positions 5, 7 and 9 on the colour reproduction. `z13.csv` and `z32.csv` have one line per position, with a confidence and the possible readings.
- **Independence.** No transcription by a claimant was used to fill in the files. But the equalities of I1 and the counts of I2 were known before the reading: **it is not blind.** Only positions 5, 7 and 9 of Z13 had a second reading (see below). A blind reading of the whole is still desirable.
- **Glyphs.** The column `glyph` is a Unicode approximation. Only `symbol_id` is authoritative.

### Z13

`A E N ⌖ ⑧ K ⑧ M ⑧ ⟂ N A M`

- **Positions 5, 7 and 9 (circle containing a kind of 8 or cross).** On the black and white copy, the orientation of the inner drawing seems to vary. On the colour copy, all three show the same structure: a central crossing with light gaps around it. Reading retained: a single symbol. **The resolution (circles about ten pixels wide) does not allow this to be proved.**
- **Second reading of positions 5, 7 and 9.** By the author (Raph), on 29 December 2026, on `images/z13_letter_excerpt_1970-04-20.png`: the three circles "look identical". This reading is not blind and uses the same low-resolution image. It agrees with the first one but does not remove the reservation about resolution. If one of the three differs, there are 9 symbols; if all three differ, 10.
- **Position 10 (inverted T, right arm curved).** Uncertain shape, but unique: no effect on the equalities.

### Z32

Line 1 (17): `C △ J I ■ O ꓘ ⚓ A M ꟻ ▲ Ω O R T G`
Line 2 (15): `X ⊙ F D V τ ◪ H C E L ⌖ P W △`

- **Repetitions:** C (1, 26), △ (2, 32), O (6, 14).
- **Position 24.** The half-filled square looks almost full on the black and white copies; the colour scan shows the white corner. It is therefore distinct from the filled square (5).
- **Positions 4, 8 and 23.** The name of the symbol is debatable, with no effect on the count.
- **Convention.** A letter and its mirror image (F and ꟻ), an empty shape and a filled one (△ and ▲) count as distinct.

### Map

Circle crossed by a cross, centred on Mount Diablo, with 0 at the top, 3 on the right, 6 at the bottom, 9 on the left, and the handwritten note "0 is to be set to Mag. N.". Printed scale: one inch for about 6.4 miles.

## 4. Constants

- **Entropy of English.** C. E. Shannon, "Prediction and Entropy of Printed English", *Bell System Technical Journal* 30(1), 50-64, 1951, DOI [10.1002/j.1538-7305.1951.tb01366.x](https://doi.org/10.1002/j.1538-7305.1951.tb01366.x) (metadata checked on Crossref). [Copy consulted](https://sites.socsci.uci.edu/~rfutrell/teaching/itl-davis/readings/shannon1951prediction.pdf). **Not read in full:** pages 50, 51, 54, 58 (in part), 63 and 64 seen on screen. The introduction (p. 50) gives about 2.3 bits per letter (statistics over 8 letters at most) and of the order of 1 bit per letter (up to 100 letters). The table on p. 64 gives, in column 100, bounds of 0.6 and 1.3 bits (alphabet of 27 signs). Page 54 gives the factor 4.5/5.5 to go from 26 to 27 signs.
- **Z408, 54 symbols.** arXiv:2403.17350v1, p. 36 (solved portion of 390 characters). Recounted on the key of Figure 4: 54 (`z408_key_counts.csv`). The last 18 characters are read with the same key (p. 36), so they add no symbol.
- **Z340, 63 symbols.** Same article, p. 23, and repeated later. Recounted on the key of Figure 44 (`z340_key.csv`).
- **Keys of Z408 and Z340** (`z408_key.csv`, `z340_key.csv`, 29 December 2026). Read by eye on Figures 4 (printed p. 3) and 44 (printed p. 30) of arXiv:2403.17350v1, SHA-256 of the PDF `8bbdbea255b64dfe8f7125377133cdfb45fff240a70ff677fc1e5f4e43b56b99`. 54 and 63 symbols; Z408 agrees with `z408_key_counts.csv`. Reservation: the G of Z32 is identified with the sign shaped like a 6 in both keys.
- **Reading of this article:** body read, appendices skimmed.
- **Foxon, ePrint 2023/982:** read in full on 29 December 2026. The counts of I2 do not rest on it.

## 5. Rights

- **Letters of 20 April and 26 June 1970.** Wikisource (20 April) and Wikimedia Commons ([letter of 26 June](https://commons.wikimedia.org/wiki/File:Zodiac-Colour-SFC.jpg), [20 April](https://commons.wikimedia.org/wiki/File:Zodiac-name.gif)) declare them in the public domain in the United States; reason given by Wikisource: publication without a copyright notice. This is a declaration by contributors, not verified in law.
- **Phillips 66 map.** Commercial work, status **not established**. Not to be reproduced in the article without verification; cite it or redraw the annotation.
- **FBI file.** Marked as public domain on Commons.
- **Figures of the arXiv article.** Licence not noted; take the images from the original source.

## 6. Lists of names

- **File:** `data/raw/names-0.3.0.tar.gz`, PyPI package `names` 0.3.0 (T. Hunner, MIT licence), [original archive](https://files.pythonhosted.org/packages/44/4e/f9cb7ef2df0250f4ba3334fbdabaa94f9c88097089763d8e85ada8092f84/names-0.3.0.tar.gz).
- **SHA-256:** `726e46254f2ed03f1ffb5d941dae3bc67c35123941c29becd02d48d0caa2a671` (recomputed, identical to `code/z13_config.json`).
- **Content used:** `dist.male.first` (1,219 lines) and `dist.all.last` (88,799 lines).
- **Origin "1990 U.S. census":** declared by the README of the package ("public domain, derived from 1990 Census data"), **checked on 29 December 2026**: `dist.male.first`, `dist.female.first` and `dist.all.last` are identical, byte for byte, to the files of the [Census Bureau](https://www2.census.gov/topics/genealogy/1990surnames/).

## 7. Lists of plaintexts of § 13 (frozen by Raph on 29 December 2026)

Sources, licences, rules and reservations: `lists/LISTS.md`. Digests: `lists/SHA256SUMS`. Construction: `code/build_lists.py` and `code/build_unigrams.py`.
