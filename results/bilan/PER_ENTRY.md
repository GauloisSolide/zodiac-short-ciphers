# Balance per entry, format by format

Written by `code/bilan_per_entry.py` from `per_entry.json`. Values in bits: what the cipher imposes on a single candidate, -log2(E/|X|), with E the expected number of accidental matches and |X| the size of the list. A lower value means a freer method.

For a list that mixes several formats, Table 2 of the paper gives the average over the list: minus log2 of the average probability of an entry, and not the average of the values below.

## Ziraoui, Z32

An entry is a place, written with digits, together with a phrase. The condition is that the digits give coordinates in the accepted zone. "none": no text of this format passes the condition. These formats stay in the list, with probability zero, when the average is taken.

**Narrow setting**

| Digits | Letters | Before the condition | After the condition |
|---|---|---|---|
| 10 | 20 | 65.9 | 70.2 |
| | **Lowest** | 65.9 | 70.2 |
| | **Highest** | 65.9 | 70.2 |
| | **Average over the list (Table 2)** | 65.9 | 70.2 |

**Wide setting**

| Digits | Letters | Before the condition | After the condition |
|---|---|---|---|
| 6 | 21 | 51.0 | none |
| 6 | 22 | 49.5 | 57.2 |
| 6 | 23 | 48.9 | 55.2 |
| 6 | 24 | 53.1 | 63.7 |
| 6 | 25 | 51.9 | 59.4 |
| 6 | 26 | 54.6 | none |
| 8 | 19 | 55.8 | 62.5 |
| 8 | 20 | 54.1 | 60.7 |
| 8 | 21 | 53.6 | 61.2 |
| 8 | 22 | 52.2 | 60.9 |
| 8 | 23 | 56.5 | 65.8 |
| 8 | 24 | 56.6 | 65.6 |
| 10 | 17 | 60.3 | 67.8 |
| 10 | 18 | 58.6 | 66.6 |
| 10 | 19 | 58.2 | 65.5 |
| 10 | 20 | 57.2 | 64.2 |
| 10 | 21 | 61.4 | none |
| 10 | 22 | 59.7 | 70.2 |
| | **Lowest** | 48.9 | 55.2 |
| | **Highest** | 61.4 | 70.2 |
| | **Average over the list (Table 2)** | 56.2 | 64.6 |

## Ziraoui, Z13

| Names | Number, narrow | Narrow | Number, wide | Wide |
|---|---|---|---|---|
| 3 letters | 3 | 11.6 | 973 | 7.7 |
| 4 letters | 12 | 15.4 | 5667 | 8.7 |
| **Average over the list (Table 2)** | | 13.5 | | 8.5 |

## Lists with a single format

| Proposal | Letters | Narrow | Wide |
|---|---|---|---|
| Baber, Z13 | 13 | 13.2 | 9.5 |
| Baber, Z32 | 32 | 14.1 | 14.1 |
| Foxon, Z32 | 32 | 2.3 | 0.0 |
