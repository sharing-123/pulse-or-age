<p align="center"><a href="https://sharing-123.github.io/pulse-or-age/"><img src="assets/banner.webp" width="100%" alt="Pulse or Age, two numbers from one electrocardiogram, beside a beating heart inside a golden dial"></a></p>

<h1 align="center">Pulse <em>or</em> Age</h1>

<p align="center"><em>You can count a pulse with a watch. Reading an age from the same ECG takes a neural network.<br>We asked 43,193 patients which number knew more about death.</em></p>

<p align="center">
  <a href="https://sharing-123.github.io/pulse-or-age/"><img src="https://img.shields.io/badge/Walk_it-in_3D-ff5872?style=for-the-badge&labelColor=06070f" alt="Open the 3D walk"></a>
  <a href="https://colab.research.google.com/github/sharing-123/pulse-or-age/blob/main/pulse-or-age.ipynb"><img src="https://img.shields.io/badge/Open_in-Colab-d59a6c?style=for-the-badge&labelColor=06070f&logo=googlecolab&logoColor=d59a6c" alt="Open the notebook in Colab"></a>
  <a href="https://pypi.org/project/pulse-or-age/"><img src="https://img.shields.io/pypi/v/pulse-or-age?style=for-the-badge&labelColor=06070f&color=ff5872&label=PyPI" alt="The package on PyPI"></a>
  <a href="https://doi.org/10.5281/zenodo.25681369"><img src="https://img.shields.io/badge/DOI-10.5281%2Fzenodo.25681369-d59a6c?style=for-the-badge&labelColor=06070f" alt="The archive on Zenodo"></a>
  <a href="protocol"><img src="https://img.shields.io/badge/Protocol-locked-4a9fe0?style=for-the-badge&labelColor=06070f" alt="The locked protocol"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/Code-MIT-4d5578?style=for-the-badge&labelColor=06070f" alt="MIT licence for the code"></a>
  <a href="data"><img src="https://img.shields.io/badge/Data-CC_BY_4.0-4d5578?style=for-the-badge&labelColor=06070f" alt="CC BY 4.0 for the data"></a>
</p>

<p align="center"><a href="#the-short-answer">Answer</a> &nbsp;·&nbsp; <a href="https://sharing-123.github.io/pulse-or-age/">3D walk</a> &nbsp;·&nbsp; <a href="https://colab.research.google.com/github/sharing-123/pulse-or-age/blob/main/pulse-or-age.ipynb">Notebook</a> &nbsp;·&nbsp; <a href="#a-pulse-fades-the-gap-stays">Time</a> &nbsp;·&nbsp; <a href="#then-the-files-disagreed">Doubts</a> &nbsp;·&nbsp; <a href="#run-it">Run it</a> &nbsp;·&nbsp; <a href="#cite">Cite</a></p>

<picture>
  <source media="(prefers-color-scheme: light)" srcset="assets/stats-light.svg">
  <img src="assets/stats-dark.svg" width="100%" alt="43,193 patients tested, C-index 0.807 with heart rate, 0.801 with ECG age, a difference of 0.0062 where 0.0100 had been asked for">
</picture>

<p align="center"><img src="assets/journey.webp" width="100%" alt="A slow walk past nine instruments of gold, glass and light, each showing one result"></p>
<p align="center"><sub>Nine stops, all drawn from the numbers in <a href="docs/evidence.json">evidence.json</a>. <a href="https://sharing-123.github.io/pulse-or-age/">Take the walk yourself</a>, it works on a phone too.</sub></p>

## The short answer

Neither wins by a margin that matters.

In 41,585 Brazilian patients, a model with age, sex and heart rate ranked survival with a C-index of 0.807. Swap the heart rate for the ECG age and it is 0.801. We had written down beforehand that a difference under 0.010 would not matter, and this one is 0.0062 (95% CI 0.0001 to 0.0125). In 1,608 patients with Chagas cardiomyopathy the order was reversed and the result was inconclusive.

Put both in and the C-index rises to 0.813. They carry different information, so a study that reports ECG age would do well to report the pulse beside it.

<p align="center"><img src="assets/contest.webp" width="100%" alt="Four glass columns filling to the C-index of each model, with a bright ring at the margin that would have mattered"></p>

## One tracing, two numbers

<p align="center"><img src="assets/numbers.webp" width="100%" alt="A heartbeat feeding two golden dials, one for heart rate and one for ECG age"></p>

Heart rate is sixty divided by the time between two beats. ECG age comes from a [published network](https://doi.org/10.1038/s41467-021-25351-7) that learned to guess birthdays from tracings. When it guesses too old, that gap is often read as a sign of ageing.

The two are nearly unrelated. Their Spearman correlation is 0.02, and risk climbs along both at once.

<p align="center"><img src="assets/terrain.webp" width="100%" alt="A landscape of columns where the risk of death climbs with a faster heart and with an older ECG"></p>

## A pulse fades, the gap stays

<p align="center"><img src="assets/fading.webp" width="100%" alt="Two glowing lines over time. The one for heart rate sinks to no effect after five years, the one for ECG age does not"></p>

| Time since the ECG | Deaths | Heart rate, HR per SD | ECG age gap, HR per SD |
|:--|--:|:--:|:--:|
| Year 1 | 500 | **1.46** (1.38 to 1.54) | 1.28 (1.16 to 1.41) |
| Year 2 | 358 | 1.25 (1.15 to 1.35) | **1.52** (1.35 to 1.71) |
| Years 3 to 5 | 582 | 1.16 (1.09 to 1.24) | **1.32** (1.20 to 1.45) |
| After year 5 | 108 | 1.02 (0.86 to 1.21) | **1.28** (1.04 to 1.59) |

<sub>HR is the hazard ratio with age, sex and the other marker in the model. Brackets hold 95% intervals.</sub>

## Then the files disagreed

<p align="center"><img src="assets/files.webp" width="100%" alt="Three pendulums, two hanging nearly still and one swung far to the side"></p>

The test patients came in three data files. Two of them show no clear difference, and the third shows a large one (P = 0.004 for heterogeneity, looked at after the main result). We found nothing unusual about the patients in that file. Without it the lead is gone.

<picture>
  <source media="(prefers-color-scheme: light)" srcset="assets/forest-light.svg">
  <img src="assets/forest-dark.svg" width="100%" alt="Difference in C-index for the full test set, for each file, without file 4, beyond year 1 and in SaMi-Trop">
</picture>

<p align="center"><img src="assets/chagas.webp" width="100%" alt="A golden balance that tilts towards ECG age but keeps swaying"></p>

SaMi-Trop has 103 deaths, too few to settle anything. The locked models also predicted at most half of the two-year mortality seen there, so nobody should use them on patients with Chagas disease without recalibration.

## A thousand people like this one

<p align="center"><img src="assets/thousand.webp" width="100%" alt="A golden ring of a thousand pearls, some of them red, with sliders for age, heart rate and ECG age"></p>

The [last stop of the walk](https://sharing-123.github.io/pulse-or-age/) runs the locked model in your browser. Move a slider and watch the red pearls. It illustrates the study. It is not medical advice and no regulator has seen it.

## Run it

The [notebook](https://colab.research.google.com/github/sharing-123/pulse-or-age/blob/main/pulse-or-age.ipynb) opens in Colab with every output already in place. It draws the figures, recomputes the C-indices and checks the hashes in about two minutes.

The module alone comes with `pip install pulse-or-age`. The whole study, with its tests, takes four lines.

```bash
git clone https://github.com/sharing-123/pulse-or-age
cd pulse-or-age
pip install -r requirements.txt pytest
python -m pytest
```

Or ask it something directly.

```python
import pulse_or_age as poa

test = poa.load("test")                     # 41,585 patients, one row each
poa.compare(test, "heart rate", "ECG age")  # both C-indices, the difference and its interval
```

| Folder | What is in it |
|:--|:--|
| [`pulse_or_age.py`](pulse_or_age.py) | The study in one readable file |
| [`data`](data) | Heart rate, ECG age and follow-up for 57,116 patients |
| [`results`](results) | Every stored result, including the ones we did not like |
| [`protocol`](protocol) | The locked plan, its hashes and two amendments |
| [`analysis`](analysis) | The scripts exactly as they were hashed |
| [`docs`](docs) | The 3D walk |
| [`showcase`](showcase) | What draws the pictures on this page and builds the notebook |

## What to keep in mind

The protocol was locked with hashes before the test patients were scored, but it was not deposited in a registry before the analysis. It was [registered on OSF](https://doi.org/10.17605/OSF.IO/KGQ3F) on 26 December 2026, after the results were known, so this is a retrospective registration and not a preregistration. The cohorts are Brazilian and the causes of death are unknown. Heart rate came from tracings of about ten seconds, and we had no information on drugs that slow the heart.

## Cite

Liastuti LD, Rafi MA, Suwana AG. *Heart rate and AI-derived ECG age as predictors of all-cause mortality from the same electrocardiogram in two Brazilian cohorts.* Manuscript, 2026. The code and data are archived at [doi.org/10.5281/zenodo.25681369](https://doi.org/10.5281/zenodo.25681369). GitHub turns [CITATION.cff](CITATION.cff) into other formats.

| Author | ORCID |
|:--|:--|
| Lies Dina Liastuti | [0000-0002-0489-3665](https://orcid.org/0000-0002-0489-3665) |
| Muhammad Allam Rafi | [0009-0000-3771-4486](https://orcid.org/0009-0000-3771-4486) |
| Averina Geffanie Suwana | [0000-0002-8514-7196](https://orcid.org/0000-0002-8514-7196) |

## Sources and licences

The code is under the [MIT licence](LICENSE). The patient table derives from [CODE-15%](https://doi.org/10.5281/zenodo.4916206) and [SaMi-Trop](https://doi.org/10.5281/zenodo.4905618), and like them it is under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The heart is the female heart of the [HuBMAP Human Reference Atlas](https://humanatlas.io/3d-reference-library), CC BY 4.0, recoloured and set beating. The typefaces Fraunces and Manrope are under the Open Font License.

<p align="center"><a href="https://sharing-123.github.io/pulse-or-age/"><img src="assets/heart.webp" width="100%" alt="The beating heart from the first stop of the walk"></a></p>
