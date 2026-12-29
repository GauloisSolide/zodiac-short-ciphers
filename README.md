# What do published solutions of the Zodiac's short ciphers prove?

**A common accounting of their freedoms.** Raphaël Djedai, independent researcher. Working paper, 29 December 2026.

> **This is a working paper. It has not been peer reviewed.** Comments, corrections and objections are welcome: please open an issue. No independent reader has checked the programs yet.

**Read the paper: [`paper/short_ciphers.pdf`](paper/short_ciphers.pdf)**

Two short ciphers attributed to the Zodiac, Z13 and Z32, remain unsolved, and several solutions have been published. The paper counts, in one unit, the choices that three authors left open: Ziraoui, Baber and Foxon. Foxon does not claim to have solved Z32. Each method is counted twice, as published and with the choices that its text leaves open, and a conclusion is kept only if it holds both times.

- Baber's method on Z13 does not single out the published name.
- Passing Foxon's conditions on Z32 proves little.
- Ziraoui's phrase for Z32 has rivals that score as well on word frequency.
- Of the three methods applied to Z32, Foxon's constrains a plaintext the least.
- The other results change from one count to the other, and the paper draws no conclusion from them.

This repository holds the paper, the data, the programs and the results.

## Comments

The most useful remarks concern an error in a transcription, a choice that a method allows and that we missed, an earlier work that we should cite, or a result that you cannot reproduce. The paper concerns the evidence contained in the ciphers. Please do not post accusations or names of suspects.

## Contents

| Folder | What it holds |
|---|---|
| `paper/` | The paper (PDF), its LaTeX source and its references |
| `data/` | Transcriptions of Z13 and Z32 (`z13.csv`, `z32.csv`), published keys of Z340 and Z408, and `PROVENANCE.md`: where each image was read, how, and what remains uncertain. The reading was not blind |
| `data/lists/` | Lists of plaintexts, frozen before the comparison was computed. `SHA256SUMS` holds their digests |
| `data/raw/` | Third-party files from which the lists are built, with their licences |
| `definitions/` | Models, and the settings of the five proposals (`claims_settings.json`) |
| `code/` | The programs |
| `results/bilan/` | Results of the paper, one JSON file for each program, and a report. `PER_ENTRY.md` gives the balance per entry for each format |
| `results/z13_counts/` | Earlier exploratory counts on Z13 (`code/z13_*.py`). One of them is read by `code/bilan_models.py`; the paper does not use the others |
| `results/biblio_checks/` | Check that the published name fits the grid of Baber's method (`code/check_boxperm_mm.py`) |
| `releves/replay.json` | Step-by-step replay of the published solutions |

The paper, the code comments and this page are in English. Three working documents were written in French and are given in translation:

| Translation | What it holds | French original |
|---|---|---|
| `data/PROVENANCE.md` | Images, transcription and its limits, constants, rights | `data/PROVENANCE.fr.md` |
| `definitions/definitions.md` | Models, settings and the objections that we raised against them | `definitions/definitions.fr.md` |
| `data/lists/LISTS.md` | Sources, rules and reservations of the lists | Not included, because one section discusses the withheld names |

If a translation and its original differ, the original prevails. The translations were made with Claude, like the rest (see "Use of AI").

Two reports remain in French. Section 5 of the paper gives the results of `results/bilan/REPORT.md`, and the paper does not use `results/z13_counts/REPORT.md`.

"Raph" in these files is the author.

## What is left out, and what this prevents

**The narrow list of names for Ziraoui on Z13.** It holds 15 surnames and aliases already attached to the case by others before 2021. Some belong to persons who were never charged, so the list is not reproduced. `data/lists/short_names_sources_public.json` gives its sources, the rule by which it was built and the number of names of each length. `SHA256SUMS` gives its digest.

| Result | Without the narrow list |
|---|---|
| Narrow balance of Ziraoui on Z13, total and per entry | Can be recomputed, from the number of names of each length |
| Narrow chance rate of Ziraoui on Z13, and the likelihoods of its names | Cannot be recomputed |
| Narrow count of keys that succeed on both ciphers | Cannot be recomputed |
| Checks by the second program (`bilan_verify*.py`) | Cannot be run |
| Everything on Baber and Foxon, and Ziraoui on Z32 | Can be recomputed |

A reader who rebuilds the list from its sources can save it as `data/lists/short_names_narrow.csv` (columns `token`, `source_ids`). It also completes the wide list. `code/bilan_run_all.py` then runs every step.

**The wide list of names** is given without the two forms that occur in no census file, and without any mark on the others. The wide chance rate on Z13 is the same with this list, 19.6 % (`results/bilan/ziraoui_z13_public.json`).

**Images.** The images of the letters and of the map are not included. `PROVENANCE.md` gives their addresses, with the full digest of the three images that were transcribed or read. The rights on the map are not established.

## Running the programs

Python 3.11 or later (tested with 3.11 and 3.13), `pip install -r code/requirements.txt`, and `g++` for three programs. Then:

    python3 code/bilan_run_all.py

This takes about 7 minutes and skips the four programs that need the withheld list. With that list, every step runs and it takes about 9 minutes. Both times were measured on 29 December 2026 on four cores of an Intel Xeon at 2.30 GHz, with Python 3.13 and g++ 13.3. More than half of the time goes to one program, `code/bilan_baber_z13.py`. The programs for Ziraoui then write `ziraoui_z13_public.json` and `ziraoui_z32_public.json` and leave the published results in place. The other programs write their results again. The numbers should come back the same, except for last digits (relative difference below 1e-10): three probabilities in `baber_z13.json`, where the order of a sum varies from one run to the next, and a few values elsewhere with another version of numpy.

**Network access is needed once.** On its first run, `code/bilan_ziraoui_z32.py` downloads the GNIS file for California (17 MB) from the archive of the U.S. Geological Survey, `https://prd-tnm.s3.amazonaws.com/StagedProducts/GeographicNames/Archive/MainDomestic/CA_Features_20210825.txt`. It keeps the file in the temporary folder of the system, and stops if the SHA-256 is not the one recorded in `code/build_lists.py`.

**The lists are given ready-made.** `code/build_lists.py` needs the withheld names. `code/build_unigrams.py` reads 8 GB of Google Books files online. Neither is needed to recompute the results.

To rebuild the paper from the results, with a TeX distribution:

    python3 code/paper_numbers.py
    python3 code/paper_figure.py
    cd paper && latexmk -pdf short_ciphers.tex

## Licences

The programs are under the MIT licence (`LICENSE`). The author's data and results are under CC BY 4.0. Files by others keep their own licences, and the paper itself is covered by neither. `LICENSE-DATA.md` gives the details file by file.

## Use of AI

The transcriptions, the programs and the results were produced with Claude Opus 5.6 (Anthropic), through Claude Code, under the direction of the author. The second programs that check the results were also written with Claude. The paper describes this use.

## Warning

These files concern the evidence contained in two ciphers. They say nothing about the identity or guilt of anyone.
