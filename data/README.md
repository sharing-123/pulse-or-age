# Patient table

`patients.csv.gz` has one row for each patient in the analysis.

| Column | Meaning |
|:--|:--|
| `set` | `development`, `test` or `samitrop` |
| `file` | Number of the CODE-15% file, or -1 for SaMi-Trop |
| `exam_id` | Identifier of the ECG in the public source |
| `age` | Age in years at the ECG |
| `male` | 1 for men, 0 for women |
| `heart_rate` | Beats per minute, measured by us from the tracing |
| `ecg_age` | Age estimated by the network, as published in the source |
| `years` | Follow-up in years |
| `died` | 1 if the patient died during follow-up |

Everything except `heart_rate` is copied from [CODE-15%](https://doi.org/10.5281/zenodo.4916206) and [SaMi-Trop](https://doi.org/10.5281/zenodo.4905618). Both are de-identified and published under CC BY 4.0, which also applies to this table. Please do not try to identify anyone.
