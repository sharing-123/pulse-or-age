# The locked plan

`PROTOKOL.md` and `AMANDEMEN.md` are the original Indonesian documents. They stay as they were, because their hashes are listed in `BEKU.txt`. This page gives their content in English.

It was not a preregistration. Nothing was deposited in a registry before the analysis. The plan was [registered on OSF](https://doi.org/10.17605/OSF.IO/KGQ3F) on 26 December 2026, after the results were known. The hashes show that the files did not change afterwards, and they cannot prove the date on their own.

## What was fixed before the test

| Item | Decision |
|:--|:--|
| Development | CODE-15% file 0 |
| Main test | CODE-15% files 1, 3 and 4, scored once |
| External test | SaMi-Trop, scored once, after the models were frozen |
| Left out | File 2, used in a pilot, and file 17, used to try the pipeline |
| Models | Cox models with age and sex, plus heart rate, plus the ECG age gap, or plus both, with four-knot splines |
| Main measure | C-index with heart rate minus C-index with ECG age, with 2,000 paired resamples and seed 20261225 |
| Win | Lower limit of the 95% interval above 0 |
| Margin that matters | 0.010 |
| Known beforehand | Death counts per file, but no link between heart rate and death outside file 2 |

## Amendments

1. The locked code treated near matches as duplicates and would have dropped 64 SaMi-Trop patients. The protocol had said identical. We kept to the protocol and dropped 4. This was decided after the CODE-15% result and before any SaMi-Trop result. The version with 64 dropped is in `results/test_samitrop_original_rule.json`.
2. After both results were known we added post hoc analyses. They cover heterogeneity between files, leaving one file out, ten other seeds, the first year alone and 29 test recordings that also belonged to another patient.

## Names in the hash list

| In `BEKU.txt` | Here |
|:--|:--|
| `skrip/` | `analysis/` |
| `hasil/model_beku.json` | `results/locked_models.json` |
| `hasil/uji_internal.json` | `results/test_code15.json` |
| `hasil/uji_eksternal.json` | `results/test_samitrop.json` |
| `hasil/uji_eksternal_toleransi.json` | `results/test_samitrop_original_rule.json` |

The test in `tests` compares all of them. `AMANDEMEN.md` was hashed when it held only the first amendment, so its first six lines are compared. The second amendment was added below them later.
