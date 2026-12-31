# *Klebsiella pneumoniae* in two ICUs in Hanoi

A Fieldwork worked example, for teaching: an antibiogram read again against today's breakpoints. It uses 357
*K. pneumoniae* isolates from patients in the intensive care units of Bach Mai Hospital and the National Hospital for
Tropical Diseases, Hanoi, June 2017 to January 2018, and from their bed spaces. The study kept each isolate's MIC beside
the panel's own call, so the MICs can be read again against EUCAST's breakpoints for 2027 (version 17.0).

| File | What it holds |
| --- | --- |
| `data/mmc2.xlsx` | The article's appendix 2, byte for byte: five sheets, two of them used here |
| `data/eucast-v17-breakpoints.csv` | The EUCAST v17 breakpoints for the panel's 20 drugs, each with the row of the table it comes from |
| `fieldwork-project.json.gz` | The Fieldwork project, one workflow (below) |
| `manual.json` | The steps that build the project from an empty canvas, as the Manual tab shows them |
| `scripts/make-manual.py` | Writes `manual.json` |
| `check/reference.py`, `check/reference.json` | The same counts computed again in Python, without Fieldwork, and its output |
| `NOTICE.txt`, `provenance.json` | Where the data come from, their terms, and what was done |

**Terms.** The article is open access under CC BY 4.0. Its appendices are posted "as supplied by the authors" and state
no licence of their own. The breakpoints are © EUCAST: the CSV quotes the numbers used, with their source, and the
table itself is not carried. `LICENSE` (CC0) covers this repository's own files.

**What the appendix holds.** One row per isolate, linked by `laneid`. The sheets used:

- `phenotypic data`: each isolate's MIC for 20 drugs, written as the panel wrote it, with its bound in the cell (`<=2`,
  `>=32`, `16`), and the panel's own call (S, I or R) beside it. `NA` means the drug was not tested.
- `genotypic data`: the patient (`BM…` Bach Mai, `ND…` the Tropical Diseases hospital), the round of sampling (`T1` to
  `T10`), the specimen (`ST` stool, `SP` sputum, `UR` urine, `PS` pus, `ENV` a bed space), the plate it grew on
  (`cre_esbl_vre`), and the patient's dates and outcome as the authors published them.

Every swab was grown on two selective plates, one for ESBL producers and one for carbapenem-resistant organisms. These
are surveillance isolates, not a clinical laboratory's isolates, and the antibiogram describes what the patients carried.

## The workflow

**Which drugs still work on *K. pneumoniae* from two ICUs in Hanoi, read against EUCAST v17?**

1. Three **Tabular data** steps read the two sheets and the breakpoints.
2. **Query tables with SQL** makes one row per test: the bound split from its number, beside its drug's breakpoints.
   Trimethoprim-sulfamethoxazole's MIC is divided by 20: EUCAST gives its breakpoints as trimethoprim, in the ratio 1:19,
   and the panel writes both drugs together.
3. **Apply ruleset** reads each test by its bound alone: an exact reading is S at or below the S breakpoint, R above the R
   breakpoint, I between; `<=x` is S only where x is at or below the S breakpoint; `>=x` is R only where x is above the R
   breakpoint. Anything else could lie on either side of a breakpoint and is not interpretable (NI). NI is counted and
   left out of the share resistant.
4. **Query tables** counts each drug's readings for every isolate, and a **Chart** sets the share resistant beside the
   panel's own.
5. Each patient's first isolate: the bed spaces are left out, each isolate is ranked by the earliest round, then
   sputum, urine and pus before stool, then the ESBL plate before the carbapenem plate, and **Select rows** keeps the
   lowest rank in each patient. The rank looks at nothing the test found. No two isolates of one patient share a rank.
6. **Query tables** counts each drug's readings for those 69 isolates, by hospital.

The figures are Fieldwork's. `check/reference.py` gives every count the same.

### Every isolate

| Drug | EUCAST v17 (S ≤ / R >, mg/L) | Tested | S | I | R | NI | % R, EUCAST v17 | % R, the panel |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Amikacin | 8 / 8 | 357 | 206 | 0 | 151 | 0 | 42.3 | 15.7 |
| Amoxicillin-clavulanic acid | 8 / 8 | 357 | 4 | 0 | 353 | 0 | 98.9 | 98.9 |
| Ampicillin | 8 / 8 | 357 | 0 | 0 | 357 | 0 | 100.0 | 100.0 |
| Aztreonam | 1 / 4 | 357 | 25 | 12 | 320 | 0 | 89.6 | 89.6 |
| Cefepime | 1 / 4 | 357 | 4 | 12 | 341 | 0 | 95.5 | 95.5 |
| Cefotaxime | 1 / 2 | 357 | 2 | 0 | 355 | 0 | 99.4 | 99.4 |
| Ceftazidime | 1 / 4 | 357 | 13 | 3 | 341 | 0 | 95.5 | 95.5 |
| Cefuroxime iv | 0.001 / 8 | 357 | 0 | 1 | 356 | 0 | 99.7 | 99.7 |
| Cefuroxime oral | 8 / 8 | 357 | 1 | 0 | 356 | 0 | 99.7 | 99.7 |
| Ciprofloxacin | 0.25 / 0.5 | 357 | 3 | 1 | 353 | 0 | 98.9 | 95.5 |
| Ertapenem | 0.25 / 0.25 | 357 | 23 | 0 | 330 | 4 | 93.5 | 92.2 |
| Gentamicin | 2 / 2 | 357 | 175 | 0 | 182 | 0 | 51.0 | 49.3 |
| Meropenem | 1 / 4 | 357 | 30 | 4 | 323 | 0 | 90.5 | 90.2 |
| Piperacillin-tazobactam | 8 / 8 | 357 | 9 | 0 | 348 | 0 | 97.5 | 96.6 |
| Tobramycin | 2 / 2 | 357 | 29 | 0 | 328 | 0 | 91.9 | 91.9 |
| Trimethoprim | 2 / 2 | 64 | 18 | 0 | 46 | 0 | 71.9 | 71.9 |
| Trimethoprim-sulfamethoxazole | 0.5 / 0.5 | 293 | 0 | 0 | 218 | 75 | 100.0 | 71.0 |

Where the two shares differ:

- **Amikacin:** 95 isolates at 16 mg/L, which the panel called I. EUCAST v17 has no I for amikacin (S ≤ 8, R > 8).
- **Trimethoprim-sulfamethoxazole:** 75 isolates read `<=20`, at most 1 mg/L of trimethoprim, which cannot be placed
  against 0.5. The 10 read `40`, 2 mg/L of trimethoprim, which the panel called S, are R.
- **Ciprofloxacin, gentamicin, piperacillin-tazobactam:** 12, 6 and 3 calls of I that v17 reads as R.

Cefalotin, cefoxitin and tigecycline are left out: EUCAST gives no breakpoint for cefalotin, cefoxitin is a screen only,
and tigecycline's is for *E. coli* and *C. koseri*. The panel called 60 isolates resistant to tigecycline all the same.

### Each patient's first isolate

% R under EUCAST v17:

| Drug | Both hospitals (69 patients) | Bach Mai (37) | Tropical Diseases (32) |
| --- | --- | --- | --- |
| Amikacin | 47.8 | 51.4 | 43.8 |
| Amoxicillin-clavulanic acid | 95.7 | 97.3 | 93.8 |
| Ampicillin | 100.0 | 100.0 | 100.0 |
| Aztreonam | 85.5 | 86.5 | 84.4 |
| Cefepime | 89.9 | 91.9 | 87.5 |
| Cefotaxime | 98.6 | 97.3 | 100.0 |
| Ceftazidime | 88.4 | 91.9 | 84.4 |
| Cefuroxime iv | 98.6 | 100.0 | 96.9 |
| Cefuroxime oral | 98.6 | 100.0 | 96.9 |
| Ciprofloxacin | 94.2 | 100.0 | 87.5 |
| Ertapenem | 89.6 | 97.1 | 81.2 |
| Gentamicin | 49.3 | 54.1 | 43.8 |
| Meropenem | 87.0 | 91.9 | 81.2 |
| Piperacillin-tazobactam | 92.8 | 100.0 | 84.4 |
| Tobramycin | 88.4 | 91.9 | 84.4 |
| Trimethoprim | 69.2 | 69.2 | not tested |
| Trimethoprim-sulfamethoxazole | 100.0 | 100.0 | 100.0 |

**Why the order is stated first.** 46 of the 69 patients have more than one isolate on their first day, nearly all one
colony from each plate of one swab. The carbapenem plate selects for resistance, so a rule that looked at the result
would raise the share resistant by construction. Resolving every tie the least resistant way and then the most
resistant way, amikacin's share runs from 36.2% to 55.1%, and gentamicin's from 39.1% to 50.7%. The rank here was set
before any count was seen.

## What this does not establish

- **It is not a clinical antibiogram.** Every isolate grew on a selective plate, so susceptible strains that neither
  plate admits are missing.
- **The panel's calls were not made from these breakpoints.** They came from the VITEK 2 expert system, which can
  overrule a reading from the MIC alone, at the time of the study.
- **Some breakpoints fit only some infections.** Amikacin, gentamicin and tobramycin are quoted from the rows for
  infections originating from the urinary tract; for systemic infections EUCAST gives the same numbers in brackets, for
  use with other active therapy only. Oral cefuroxime and trimethoprim are for uncomplicated urinary tract infection only.
- **69 patients is few.** One patient is 1.4 points of a share resistant for both hospitals together, and about 3 at
  either hospital alone.

## Rebuilding it

Open Fieldwork, then the Manual tab, and follow the steps; the files are this repository's. `check/reference.py`
recomputes every count from the same two files:

    python check/reference.py > check/reference.json
