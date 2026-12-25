"""Writes pulse-or-age.ipynb and runs it, so that every output is already on the page."""
from pathlib import Path
import nbformat as nbf
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parent.parent
RAW = "https://raw.githubusercontent.com/sharing-123/pulse-or-age/main/assets/"
md, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell


def chapter(number, title, text, picture=None):
    show = f'\n\n<img src="{RAW}{picture}.webp" width="100%" alt="{title}">' if picture else ""
    return md(f'<h2><font color="#c98a5c">{number}</font>&nbsp;&nbsp;{title}</h2>\n\n{text}{show}')


cells = [
    md(f'''<a href="https://sharing-123.github.io/pulse-or-age/"><img src="{RAW}banner.webp" width="100%" alt="Pulse or Age, two numbers from one electrocardiogram"></a>

<h1 align="center">Pulse <em>or</em> Age</h1>

<p align="center"><em>An electrocardiogram gives you a heart rate for free. A neural network can also read an age from it.<br>Which of the two knows more about who will die?</em></p>

<p align="center"><a href="https://sharing-123.github.io/pulse-or-age/">3D walk</a> &nbsp;·&nbsp; <a href="https://github.com/sharing-123/pulse-or-age">Repository</a> &nbsp;·&nbsp; <a href="https://github.com/sharing-123/pulse-or-age/tree/main/protocol">Locked protocol</a></p>

Every cell below has already been run, so you can simply read. To run it again choose **Runtime, Run all**. It takes about two minutes and needs no download beyond this repository.'''),
    code('''#@title Open the study
import logging, os, sys
if not os.path.exists("pulse_or_age.py"):
    !git clone -q --depth 1 https://github.com/sharing-123/pulse-or-age
    os.chdir("pulse-or-age")
sys.path.insert(0, os.getcwd())

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import font_manager
from matplotlib.colors import LinearSegmentedColormap
from IPython.display import HTML, IFrame, display

import pulse_or_age as poa

for font in ("Fraunces-Light", "Fraunces-LightItalic", "Manrope-Medium"):
    font_manager.fontManager.addfont(f"assets/fonts/{font}.ttf")
logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
NIGHT, PEARL, MIST, PULSE, ICE, GOLD = "#06070f", "#f1ece6", "#a4a9bd", "#e8405a", "#4a9fe0", "#d59a6c"
plt.rcParams.update({
    "figure.facecolor": NIGHT, "axes.facecolor": NIGHT, "savefig.facecolor": NIGHT, "figure.dpi": 110,
    "font.family": "Manrope ExtraLight", "font.weight": 500, "font.size": 12, "text.color": PEARL, "axes.labelcolor": MIST, "axes.edgecolor": "#2b2f45",
    "xtick.color": MIST, "ytick.color": MIST, "axes.spines.top": False, "axes.spines.right": False,
    "axes.titlelocation": "left", "axes.titlesize": 23, "axes.titlepad": 18, "axes.unicode_minus": True,
    "grid.color": "#171a2b", "legend.frameon": False,
})
SERIF = {"fontfamily": "Fraunces", "fontweight": 300}

def cards(*items):
    """A row of numbers."""
    box = "".join(f\'<div style="flex:1;padding:22px 26px;border:1px solid #d59a6c55;border-radius:14px;background:linear-gradient(160deg,#141733,#06070f)"><div style="font:300 38px Georgia,serif;color:{c}">{v}</div><div style="color:#a4a9bd;font:14px sans-serif;margin-top:6px">{t}</div></div>\' for v, t, c in items)
    display(HTML(f\'<div style="display:flex;gap:14px;flex-wrap:wrap;background:#06070f;padding:16px;border-radius:18px">{box}</div>\'))

patients = poa.load()
test, chagas = poa.load("test"), poa.load("samitrop")
cards((f"{len(test):,}", "patients in the main test", PEARL), (f"{test.died.sum():,}", "of them died", PULSE),
      (f"{len(chagas):,}", "patients with Chagas cardiomyopathy", PEARL), (f"{chagas.died.sum()}", "of them died", PULSE))'''),
    chapter("I", "Walk through the results", "Nine scenes, all drawn from the numbers in this repository. Scroll inside the frame, or [open it full size](https://sharing-123.github.io/pulse-or-age/)."),
    code('''IFrame("https://sharing-123.github.io/pulse-or-age/", width="100%", height=640)'''),
    chapter("II", "Read one heartbeat", "The study used real recordings. This one is drawn by a formula, so it belongs to nobody. The function that counts its beats does what the study code did.", "leads"),
    code('''#@title { run: "auto" }
true_rate = 84 #@param {type:"slider", min:45, max:150, step:1}

ecg = poa.synthetic_ecg(true_rate, seed=3)
rate, beats = poa.heart_rate(ecg.values)

fig, ax = plt.subplots(figsize=(15, 8.4))
t, shades = np.arange(len(ecg)) / 400, LinearSegmentedColormap.from_list("", [PULSE, "#c89ad0", ICE])
for i, lead in enumerate(ecg):
    base = -i * 1.55
    for width, alpha in ((7, 0.06), (3.5, 0.14), (1.3, 1)):
        ax.plot(t, ecg[lead] + base, color=shades(i / 11), lw=width, alpha=alpha, solid_joinstyle="round")
    ax.text(-0.18, base, lead, ha="right", va="center", fontsize=14, color=PEARL, **SERIF)
for b in beats:
    ax.axvline(b / 400, color=GOLD, lw=0.8, alpha=0.45, zorder=0)
ax.set(xlim=(-0.6, 10), ylim=(-18.9, 1.9), yticks=[], xlabel="seconds")
ax.spines["left"].set_visible(False)
ax.set_title(f"{len(beats)} beats found, {rate:.0f} beats/min", **SERIF)
plt.show()'''),
    chapter("III", "Meet the patients", "Everyone here had an ECG in Brazil. For each one we know the age, the sex, the heart rate, the age that a published network read from the tracing, and whether the person was still alive at the end of follow-up.\n\nThe survival curves are limited to people aged 60 to 79. Networks tend to guess too young for old people and too old for young people, so without that limit the two groups would differ in true age."),
    code('''names = {"development": "CODE-15%, development", "test": "CODE-15%, test", "samitrop": "SaMi-Trop, Chagas"}
table = patients.groupby("set").agg(
    patients=("died", "size"), deaths=("died", "sum"), age=("age", "mean"), men=("male", "mean"),
    heart_rate=("heart_rate", "mean"), ecg_age=("ecg_age", "mean"), years=("years", "median")).loc[list(names)].rename(index=names)
table.index.name = None
display(table.style.format({"patients": "{:,}", "deaths": "{:,}", "age": "{:.1f}", "men": "{:.0%}", "heart_rate": "{:.1f}", "ecg_age": "{:.1f}", "years": "{:.1f}"})
        .set_table_styles([{"selector": "th", "props": "color:#d59a6c;background:#06070f;padding:12px 18px;font-weight:500"},
                           {"selector": "td", "props": "color:#f1ece6;background:#0d1022;padding:12px 18px;font-size:15px"}]))'''),
    code('''older = test[(test.age >= 60) & (test.age < 80)]
fig, axes = plt.subplots(1, 2, figsize=(15, 6.6), sharey=True)
for ax, column, edges, words, ramp in (
    (axes[0], "heart_rate", [0, 60, 70, 80, 100, 400], ["under 60", "60 to 70", "70 to 80", "80 to 100", "over 100"], ["#5e4a5c", "#8c4a5f", "#b8465c", "#e8405a", "#ff8a98"]),
    (axes[1], "gap", [-99, -8, 0, 8, 99], ["8 or more younger", "up to 8 younger", "up to 8 older", "8 or more older"], ["#40566f", "#4478a8", "#4a9fe0", "#9fd2ff"])):
    ends = []
    for low, high, word, color in zip(edges, edges[1:], words, ramp):
        d = older[(older[column] >= low) & (older[column] < high)]
        x, y = poa.survival(d.years, d.died)
        keep = x <= 5
        ax.step(x[keep], 100 * y[keep], where="post", color=color, lw=2.4)
        ends.append([100 * y[keep][-1], word, color])
    ends.sort()
    spots = [e[0] for e in ends]
    for i in range(1, len(spots)):
        spots[i] = max(spots[i], spots[i - 1] + 0.95)
    for spot, (_, word, color) in zip(spots, ends):
        ax.text(5.08, spot, word, color=color, va="center", fontsize=12)
    ax.set(xlim=(0, 6.5), ylim=(76, 100.4), xticks=range(6), xlabel="years after the ECG")
    ax.grid(axis="y")
axes[0].set_ylabel("alive, %")
axes[0].set_title("Survival by heart rate, beats/min", **SERIF)
axes[1].set_title("Survival by ECG age against true age", **SERIF)
fig.text(0.01, -0.03, "Patients aged 60 to 79 only, not adjusted further. The vertical axis starts at 76%.", color=MIST, fontsize=11)
plt.tight_layout()
plt.show()'''),
    chapter("IV", "Two slopes on one hill", "The locked model with both markers, for a woman of 51. Height is the hazard of death relative to a heart rate of 70 beats/min and an ECG age equal to her own.", "terrain"),
    code('''rate, gap = np.meshgrid(np.linspace(45, 125, 90), np.linspace(-25, 30, 90))
person = pd.DataFrame({"age": 51, "male": 0, "heart_rate": rate.ravel(), "gap": gap.ravel()})
both = poa.LockedModel("both")
reference = both.score(pd.DataFrame({"age": [51], "male": [0], "heart_rate": [70], "gap": [0]}))[0]
ratio = np.exp(both.score(person) - reference).reshape(rate.shape)

fig = plt.figure(figsize=(15, 8.6))
ax = fig.add_subplot(projection="3d", computed_zorder=False)
glow = LinearSegmentedColormap.from_list("", ["#123a63", ICE, PEARL, GOLD, PULSE, "#7d0518"])
ax.plot_surface(rate, gap, np.log2(ratio), cmap=glow, rcount=90, ccount=90, linewidth=0, antialiased=True, alpha=0.98)
ax.contour(rate, gap, np.log2(ratio), levels=np.arange(-1, 4.1, 0.5), colors=NIGHT, linewidths=0.6, alpha=0.6)
ticks = [0.5, 1, 2, 4, 8, 16]
ax.set(xlabel="heart rate, beats/min", ylabel="ECG age minus true age, years", zticks=np.log2(ticks))
ax.set_zticklabels(ticks)
ax.set_zlabel("relative hazard")
for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
    axis.pane.set_facecolor("#0b0e1e")
    axis.pane.set_edgecolor("#2b2f45")
    axis._axinfo["grid"]["color"] = "#1d2136"
    axis.labelpad = 12
ax.view_init(24, -126)
ax.set_box_aspect((1.5, 1.25, 0.78), zoom=1.08)
fig.suptitle("Risk climbs along both edges", x=0.12, y=0.92, ha="left", fontsize=25, **SERIF)
plt.show()'''),
    chapter("V", "The contest", "The C-index is the share of patient pairs that a model puts in the right order. We froze the four models, wrote down what would count as a win, and only then opened the test patients. A difference below 0.010 was not going to matter.", "contest"),
    code('''def contest(d, title, floor):
    c = {m: poa.CIndex(d.years, d.died, poa.LockedModel(m).score(d))() for m in poa.MODELS}
    fig, ax = plt.subplots(figsize=(15, 4.6))
    for i, ((m, v), color) in enumerate(zip(c.items(), (MIST, PULSE, ICE, GOLD))):
        for width, alpha in ((17, 0.10), (9, 0.22), (3, 1)):
            ax.plot([floor, v], [-i, -i], color=color, lw=width, alpha=alpha, solid_capstyle="round")
        ax.scatter(v, -i, s=230, color=color, edgecolor=NIGHT, lw=2, zorder=3)
        ax.text(v + 0.0011, -i, f"{v:.3f}", va="center", fontsize=21, color=PEARL, **SERIF)
        ax.text(floor - 0.0008, -i, "age and sex" if m == "base" else f"plus {m}", va="center", ha="right", color=PEARL, fontsize=13)
    ax.set(yticks=[], xlim=(floor, max(c.values()) + 0.008), ylim=(-3.6, 0.6), xlabel=f"C-index, axis starts at {floor}")
    ax.spines["left"].set_visible(False)
    ax.set_title(title, **SERIF)
    plt.show()
    return c

c_test = contest(test, "Heart rate finishes just ahead", 0.78)'''),
    code('''duel = poa.compare(test, repeats=100)
stored = poa.results("test_code15")["utama"]["delta"]["M_HR-M_AI"]
sign = lambda x, k=4: f"{x:.{k}f}".replace("-", "\\u2212")
cards((sign(duel["difference"]), "C-index of heart rate minus ECG age", PULSE),
      (f"{sign(duel['low'])} to {sign(duel['high'])}", "95% interval from 100 resamples, just now", PEARL),
      (f"{sign(stored[1])} to {sign(stored[2])}", "the study interval, from 2,000 resamples", PEARL),
      ("0.0100", "the difference we had said would matter", GOLD))'''),
    chapter("VI", "Then the files disagreed", "The test patients arrived in three files. We looked at them one by one after seeing the main result, so this part is post hoc, except for the row on patients followed beyond the first year, which we had planned. Nearly all of the lead comes from one file, and the patients in it do not look unusual.", "files"),
    code('''main, post, chagas_result = poa.results("test_code15"), poa.results("post_hoc"), poa.results("test_samitrop")
rows = [("All three files", stored, PULSE), *[(f"File {k} only", main["sub"][f"exams_part{k}"]["delta"]["M_HR-M_AI"], MIST) for k in (1, 3, 4)],
        ("Without file 4", post["tanpa_satu_bagian"]["exams_part4"], MIST), ("Followed beyond year 1", main["sub"]["landmark 1 tahun"]["delta"]["M_HR-M_AI"], MIST),
        ("SaMi-Trop, Chagas disease", chagas_result["utama"]["delta"]["M_HR-M_AI"], ICE)]
fig, ax = plt.subplots(figsize=(15, 6.4))
ax.axvspan(-0.01, 0.01, color=GOLD, alpha=0.07, lw=0)
ax.axvline(0, color=GOLD, lw=1)
for i, (name, (mid, low, high, *_), color) in enumerate(rows):
    ax.plot([low, high], [-i, -i], color=color, lw=9, alpha=0.18, solid_capstyle="round")
    ax.plot([low, high], [-i, -i], color=color, lw=2.2, solid_capstyle="round")
    ax.scatter(mid, -i, s=190, color=color, edgecolor=NIGHT, lw=2, zorder=3)
    ax.text(-0.074, -i, name, va="center", ha="right", color=PEARL, fontsize=13)
    ax.text(0.037, -i, f"{sign(mid)}  ({sign(low)} to {sign(high)})", va="center", color=PEARL)
ax.set(yticks=[], xlim=(-0.072, 0.036), ylim=(-len(rows) + 0.4, 0.7), xlabel="ECG age better     C-index of heart rate minus ECG age     heart rate better")
ax.spines["left"].set_visible(False)
ax.set_title("One small win, several disagreements", **SERIF)
fig.text(0.13, -0.04, "The gold band marks differences below 0.010, which we had decided would not matter.", color=MIST, fontsize=11)
plt.show()'''),
    chapter("VII", "A pulse fades, the gap stays", "A fast heart rate says most about the first year. The ECG age gap still means something after five. Both hazard ratios are for one standard deviation, with age, sex and the other marker in the model.", "fading"),
    code('''periods = main["periode"]
fig, ax = plt.subplots(figsize=(15, 6.6))
for key, name, color, shift in (("hr", "heart rate", PULSE, -0.05), ("gap", "ECG age gap", ICE, 0.05)):
    mid, low, high = np.array([p[key][:3] for p in periods.values()]).T
    x = np.arange(4) + shift
    ax.plot(x, mid, color=color, lw=10, alpha=0.12)
    ax.plot(x, mid, color=color, lw=2.4)
    ax.vlines(x, low, high, color=color, lw=2, alpha=0.75)
    ax.scatter(x, mid, s=230, color=color, edgecolor=NIGHT, lw=2, zorder=3)
    for i in (0, 3):
        ax.annotate(f"{mid[i]:.2f}", (x[i], mid[i]), xytext=(-18 if i == 0 else 18, 0), textcoords="offset points", ha="right" if i == 0 else "left", va="center", fontsize=20, color=PEARL, **SERIF)
    ax.text(3.45, mid[3], name, color=color, va="center", fontsize=14)
ax.axhline(1, color=GOLD, lw=1)
ax.set_yscale("log")
ax.set(xlim=(-0.4, 4.1), xticks=range(4), yticks=[0.8, 1, 1.25, 1.5, 1.75], ylabel="hazard ratio per SD")
ax.set_yticklabels(["0.80", "1.00", "1.25", "1.50", "1.75"])
ax.minorticks_off()
ax.set_xticklabels([f"{word}\\n{p['d']} deaths" for word, p in zip(("year 1", "year 2", "years 3 to 5", "after year 5"), periods.values())])
ax.set_title("What each marker is worth as the years pass", **SERIF)
plt.show()'''),
    chapter("VIII", "In Chagas disease the scale leaned back", "The same frozen models met patients with a different disease and about three times the mortality. With 103 deaths the interval covers a win for either side, so we call it inconclusive.", "chagas"),
    code('''c_chagas = contest(chagas, "SaMi-Trop, where ECG age scored higher", 0.66)
away = poa.compare(chagas, repeats=400)
cards((sign(away["difference"], 3), "heart rate minus ECG age", ICE), (f"{sign(away['low'], 3)} to {sign(away['high'], 3)}", "95% interval from 400 resamples", PEARL), ("inconclusive", "our verdict", GOLD))'''),
    code('''fig, axes = plt.subplots(1, 2, figsize=(15, 6.6))
for ax, d, title, top in ((axes[0], test, "CODE-15%, about right", 14), (axes[1], chagas, "SaMi-Trop, far too low", 26)):
    predicted = both.risk(d, 2)
    groups = pd.qcut(predicted, 10 if len(d) > 5000 else 5, labels=False)
    points = []
    for g in np.unique(groups):
        x, y = poa.survival(d.years[groups == g], d.died[groups == g])
        points.append((100 * predicted[groups == g].mean(), 100 * (1 - y[x <= 2][-1])))
    points = np.array(points)
    ax.plot([0, top], [0, top], color=GOLD, lw=1)
    ax.plot(*points.T, color=PULSE, lw=9, alpha=0.13)
    ax.plot(*points.T, color=PULSE, lw=2)
    ax.scatter(*points.T, s=150, color=PULSE, edgecolor=NIGHT, lw=2, zorder=3)
    ax.set(xlim=(0, top), ylim=(0, top), xlabel="predicted two-year mortality, %", ylabel="observed, %")
    ax.set_aspect("equal")
    ax.grid()
    ax.set_title(title, **SERIF)
plt.tight_layout()
plt.show()'''),
    chapter("IX", "A thousand people like this one", "Move the sliders and run the cell. The red dots are the deaths the locked model would expect within five years. This is an illustration of the study model. It is not medical advice, and in SaMi-Trop the same model predicted far too few deaths.", "thousand"),
    code('''#@title { run: "auto" }
age = 72 #@param {type:"slider", min:20, max:90, step:1}
sex = "man" #@param ["woman", "man"]
heart_rate = 96 #@param {type:"slider", min:45, max:130, step:1}
ecg_age = 80 #@param {type:"slider", min:20, max:95, step:1}

someone = pd.DataFrame({"age": [age], "male": [int(sex == "man")], "heart_rate": [heart_rate], "gap": [ecg_age - age]})
expected = round(1000 * both.risk(someone, 5)[0])
order, i = np.random.default_rng(4).permutation(1000), np.arange(1000)
r, a, hit = np.sqrt(i + 0.5), i * 2.39996, order < expected
fig, ax = plt.subplots(figsize=(15, 9))
ax.scatter((r * np.cos(a))[~hit], (r * np.sin(a))[~hit], s=62, color="#8b93b5", alpha=0.85, lw=0)
ax.scatter((r * np.cos(a))[hit], (r * np.sin(a))[hit], s=260, color=PULSE, alpha=0.18, lw=0)
ax.scatter((r * np.cos(a))[hit], (r * np.sin(a))[hit], s=84, color=PULSE, lw=0)
ring = np.linspace(0, 2 * np.pi, 400)
for radius, w in ((33.6, 2.2), (35.2, 0.7)):
    ax.plot(radius * np.cos(ring), radius * np.sin(ring), color=GOLD, lw=w)
ax.set(xlim=(-37, 100), ylim=(-37, 37), aspect="equal")
ax.axis("off")
ax.text(45, 6, str(expected), fontsize=96, color=PULSE, va="center", **SERIF)
ax.text(45, -10, f"of 1,000 expected to die within five years", fontsize=16, color=PEARL)
ax.text(45, -16, f"{sex}, {age} years, {heart_rate} beats/min, ECG age {ecg_age}", fontsize=13, color=MIST)
plt.show()'''),
    chapter("X", "Check our homework", "The protocol, the scripts, the models and the results were hashed as they were made. The cell below hashes the files again and compares. The protocol was never deposited in a registry before the analysis, so the hashes show that nothing changed afterwards but cannot prove when they were written."),
    code('''!python -m pytest -q tests --color=no -p no:cacheprovider 2>&1 | tail -3'''),
    md('''<h2><font color="#c98a5c">Sources</font></h2>

ECG age and follow-up come from [CODE-15%](https://doi.org/10.5281/zenodo.4916206) and [SaMi-Trop](https://doi.org/10.5281/zenodo.4905618), both CC BY 4.0. The network is described by [Lima and colleagues, 2021](https://doi.org/10.1038/s41467-021-25351-7). The heart in the banner is from the [HuBMAP Human Reference Atlas](https://humanatlas.io/3d-reference-library), CC BY 4.0, recoloured and animated.

<p align="center"><a href="https://sharing-123.github.io/pulse-or-age/">Back to the 3D walk</a></p>'''),
]

if __name__ == "__main__":
    book = nbf.v4.new_notebook(cells=cells, metadata={"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}, "language_info": {"name": "python"}, "colab": {"provenance": [], "toc_visible": True}})
    for n, cell in enumerate(book.cells):
        cell["id"] = f"cell-{n:02d}"
        if cell.cell_type == "code":
            cell.metadata = {"cellView": "form"} if cell.source.startswith("#@title Open") else {}
    NotebookClient(book, timeout=300, resources={"metadata": {"path": str(ROOT)}}).execute()
    for cell in book.cells:
        cell.metadata.pop("execution", None)
    nbf.write(book, ROOT / "pulse-or-age.ipynb")
    print(len(book.cells), "cells")
