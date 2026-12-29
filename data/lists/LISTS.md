# Lists of plaintexts of Section 13: approved and frozen by Raph on 29 December 2026 (magnetic year: 1970), before any count

English translation of the working file `LISTES.md`, which is in French and is not included, because its Section 1 discusses the withheld names. Section 1 is shortened here for that reason, and the other sections are complete. "Section 13" is that of `definitions/definitions.md`. "Raph" is the author of the paper.

29 December 2026. **No $N_{\text{adm}}$, balance or chance rate has been computed.** [Translator's note: this was true on the day when the lists were frozen, before the comparison.] The script that builds the lists opens no cipher file. Everything is rebuilt with `python3 code/build_lists.py`; two successive runs give the same digests. Full digests: `SHA256SUMS`. Sizes: `summary.json`.

**Limit on independence.** The lists were made with knowledge of the published plaintexts, and it was checked that those of Baber, Gray and Foxon are in them. The effect on the result was not looked at.

## 1. Names and aliases (Ziraoui, Z13)

The list of the narrow setting (15 forms) is not reproduced: it contains persons who were never charged. Its sources, its rule and the number of names of each length are in `short_names_sources_public.json`, and its digest in `SHA256SUMS`. The wide list is given without the forms that occur in no census file (`short_names_wide_public.csv`).

- **Real persons.** These names were published by others. To be among them proves nothing.
- **Reservations.** S1 was modified after January 2021: only its accusations dated 2020 or earlier are kept. S3 gives no source for its aliases, and some forms come from S3 alone. S1 to S5 were read through a tool that summarises, and no copy was kept.
- **Likely objection.** "One person has five forms and the others almost none: the list is made for that person." This is correct, because that person's aliases are better documented. Reply: the result is also given without the forms known from S3 alone (`without_names_known_from_S3_only` in `results/bilan/ziraoui_z13.json`), and in the wide setting, which depends on no suspect.

## 2. Dictionary and language model (Ziraoui, Z32)

| | |
|---|---|
| Files | `dictionary_unigrams.csv.gz` (82,586 words), `bigrams.csv.gz` (239,710 pairs), `keywords.csv.gz` (65,677 keywords for Baber's variant) |
| Sources | SCOWL 2020.12.07, sizes 10 to 60, American English. Google Books Ngram, version 20200217, American books, 1950-1969. Word pairs of SymSpell (symspellpy 6.10.2) |
| Rule | Words made of letters only; A and I are the only one-letter words. Main model: frequency of each word in 1950-1969. Check: word pairs |
| Left out | Proper nouns, abbreviations, contractions, forms with an apostrophe, SCOWL sizes above 60 |
| Keywords | Words of the dictionary and first names, of at least 7 letters. ELIZABETH is among them |
| Rights | SCOWL: free use with notice. Google Books Ngram: CC BY 3.0. SymSpell: MIT |

- **Reservations.** The main model ignores word order: for an anagram, sets of words must be counted, not ordered phrases. The SymSpell pairs are not limited to the period, and LABOR DAY is not among them, which works against Ziraoui. Hence their role as a mere check. 304 words have no occurrence in 1950-1969.
- **Likely objection.** "A frequency in books does not measure what is convincing for the Zodiac." Fair. The criterion remains a convention; a conclusion is retained only if it holds with both models.

## 3. Numbers and wordings "radians and inches" (Baber and Foxon, Z32)

| | |
|---|---|
| Files | `radians_inches.json` (rule), `radians_inches_32.csv.gz` (48 phrases in the narrow setting, 89,230 in the wide one, 32 letters each) |
| Sources | Formulas published by Gray (in Grinell, 7 June 2020), Baber (ch. 3, p. 9), Foxon (§ 4.3, p. 8), and the letter of 26 July 1970 quoted by Foxon (p. 2) |
| Rule, narrow | The four published templates; whole angle from 0 to 6 (less than 2π); whole length from 0 to 12 (dial) |
| Rule, wide | One angle and one length in both orders, with optional verb, link and ending; angle from 0 to 12, length from 0 to 24, halves and quarters |
| Left out | Numbers written in digits, degrees, miles, abbreviations of units, spelling mistakes |
| Rights | List produced by us |

- **Reservation.** In the wide rule, seven verbs, four links and five endings are attested nowhere: this is our choice, kept apart in the file under `added`. Wrong agreements (ONE RADIANS) are allowed, like Baber's "FOUR RADIAN".
- **Likely objection.** "12 inches leave the map in most directions, and the wide rule is invented." Reply: Foxon uses 12, so it is allowed for all; the narrow rule contains only published formulas.

## 4. Schools, places and geomagnetic frame (Ziraoui and Foxon, Z32)

| | |
|---|---|
| Files | `schools.csv.gz` (7,438 schools, of which 2,375 on the map and 845 no longer existing), `map_places.csv.gz` (9,619 names, of which 163 of 32 letters), `geomagnetic.json` |
| Sources | Official GNIS database of the USGS, archive of 25 August 2021, California, Nevada and Oregon. IGRF-14 coefficients (DOI 10.5281/zenodo.14012302), through the package ppigrf 2.2.0 |
| Rule, schools | Class "School", in Ziraoui's zone (44 ± 3, 60 ± 3) for at least one of the years 1960, 1965 and 1970, or on the map |
| Rule, places | All GNIS names located within the frame of the Phillips 66 map, fitted on 23 landmarks (root mean square error of 4.4 pixels, about 0.2 mile) |
| Proposed frame | Centred dipole, spherical Earth, **year 1970**; checks in 1960 and 1965 |
| Left out | Names of streets and roads; places absent from GNIS; schools in other states |
| Rights | GNIS: U.S. federal data, public domain. ppigrf: MIT |

- **Reservation on dates.** GNIS does not say when a school opened. The list therefore contains schools later than 1970, which makes a coincidence easier and works against Ziraoui.
- **The published place is not found again.** Ziraoui puts the point at about 800 m from South Tahoe Middle School, without giving a model or a year. With our frame, the point falls 38 km from this school in 1970, 7.7 km in 1965, and at best 3.1 km (1964) among the whole years tested from 1960 to 1970, plus 1975 and 2020. A reader of the forum (urik, 14 July 2021) also found, for 1970, a point west of Lake Tahoe. This is a reading of Ziraoui's text, not a count.
- **Proposal.** Keep 1970, the year of the letter, and admit the published place from the start among the convincing places. To choose 1964 because that year suits Ziraoui would be an adjustment after the fact.
- **Likely objection.** "Your frame is not Ziraoui's." This cannot be known: Ziraoui does not give it. Hence the checks in 1960 and 1965.

## Checks against the official sources (29 December 2026)

- **1990 names:** the three files of the `names` package are identical, byte for byte, to those of the [Census Bureau](https://www2.census.gov/topics/genealogy/1990surnames/).
- **IGRF-14:** the 5,070 values compared, from 1900 to 2025, are equal to those of the [NOAA file](https://www.ngdc.noaa.gov/IAGA/vmod/coeffs/igrf14coeffs.txt).
