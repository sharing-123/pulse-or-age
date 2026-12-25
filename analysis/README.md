# Analysis scripts

These are the scripts of the study, byte for byte, because their hashes are part of the locked plan. Comments and folder names are in Indonesian (`hasil` means results, `mentah` means raw, `skrip` means scripts), and two paths point to the computer they ran on. For reading, [`pulse_or_age.py`](../pulse_or_age.py) is the better place to start.

| Script | Step |
|:--|:--|
| `00_daya.py` | Sample size from the pilot |
| `01_unduh.py`, `03_ekstrak.py`, `ekg.py` | Download the tracings and measure heart rate |
| `02_gap.py` | Literature search for earlier comparisons |
| `04_latih.py`, `surv.py`, `data.py` | Fit and freeze the models |
| `05_uji.py`, `05b_sensitivitas.py` | Main test and sensitivity analyses |
| `06_validasi_denyut.py` | Check the heart rate |
| `07_samitrop.py`, `07b_duplikat.py` | External test |
| `08_gambar.py` | Figures of the manuscript |
| `09_posthoc.py`, `x_dobel.py` | Post hoc analyses |
