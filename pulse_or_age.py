"""Heart rate and ECG age as predictors of death, in one readable file.

The study itself ran on the locked scripts in analysis/. This module repeats the
main steps in plain code, so that every headline number can be checked in seconds.
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.signal import butter, find_peaks, sosfiltfilt

HERE = Path(__file__).resolve().parent
RAW = "https://raw.githubusercontent.com/sharing-123/pulse-or-age/v1.0.0/"
MODELS = {"base": "M0", "heart rate": "M_HR", "ECG age": "M_AI", "both": "M_both"}


def _path(name):
    local = HERE / name
    return local if local.exists() else RAW + name


def load(which=None):
    """One row per patient. `which` is development, test or samitrop."""
    d = pd.read_csv(_path("data/patients.csv.gz"))
    d["gap"] = d.ecg_age - d.age
    return d if which is None else d[d.set == which].reset_index(drop=True)


def results(name):
    """A stored result file, for example test_code15 or test_samitrop."""
    source = _path(f"results/{name}.json")
    if isinstance(source, Path):
        return json.loads(source.read_text())
    from urllib.request import urlopen

    return json.loads(urlopen(source).read())


def spline(x, knots):
    """Restricted cubic spline. The first column is x itself."""
    x, k = np.asarray(x, float), np.asarray(knots, float)

    def cube(u):
        return np.maximum(u, 0) ** 3

    columns, last, before = [x], k[-1], k[-2]
    for knot in k[:-2]:
        bend = cube(x - knot) - cube(x - before) * (last - knot) / (last - before)
        columns.append((bend + cube(x - last) * (before - knot) / (last - before)) / (last - k[0]) ** 2)
    return np.stack(columns, 1)


class LockedModel:
    """A Cox model whose coefficients were frozen before any test patient was scored."""

    def __init__(self, name):
        m = results("locked_models")["model"][MODELS[name]]
        self.name, self.terms = name, m["spec"]
        self.mean, self.sd, self.beta = (np.array(m[k]) for k in ("m", "sd", "b"))
        self.baseline = {int(year): h for year, h in m["H0"].items()}

    def score(self, d):
        """The linear predictor. Higher means a higher risk of death."""
        source = {"age": d["age"], "sex": d["male"], "hr": d.get("heart_rate"), "gap": d.get("gap")}
        columns = [
            np.asarray(source[v], float)[:, None] if knots is None else spline(source[v], knots)
            for v, knots in self.terms
        ]
        return (np.hstack(columns) - self.mean) / self.sd @ self.beta

    def risk(self, d, years):
        """Predicted probability of death within 1, 2 or 5 years."""
        return 1 - np.exp(-self.baseline[years] * np.exp(self.score(d)))


class CIndex:
    """Harrell's C with optional bootstrap weights, in n log n steps."""

    def __init__(self, years, died, score):
        years, died = np.asarray(years, float), np.asarray(died, bool)
        self.n = len(years)
        self.latest_first = np.argsort(-years, kind="stable")
        self.years, self.died = years[self.latest_first], died[self.latest_first]
        values, rank = np.unique(np.asarray(score, float), return_inverse=True)
        self.rank, self.size = (rank + 1)[self.latest_first].tolist(), len(values)
        self.start = np.searchsorted(-self.years, -self.years, side="left").tolist()

    def __call__(self, weights=None):
        w = (np.ones(self.n) if weights is None else np.asarray(weights, float)[self.latest_first]).tolist()
        tree, total, better, pairs, done = [0.0] * (self.size + 1), 0.0, 0.0, 0.0, 0

        def below(k):
            s = 0.0
            while k > 0:
                s += tree[k]
                k -= k & -k
            return s

        for i in range(self.n):  # everyone who outlived patient i is already in the tree
            while done < self.start[i]:
                k = self.rank[done]
                total += w[done]
                while k <= self.size:
                    tree[k] += w[done]
                    k += k & -k
                done += 1
            if self.died[i] and w[i]:
                lower, upto = below(self.rank[i] - 1), below(self.rank[i])
                better += w[i] * (lower + (upto - lower) / 2)
                pairs += w[i] * total
        return better / pairs


def compare(d, first="heart rate", second="ECG age", repeats=200, seed=1):
    """C-index of both models and their difference with a paired bootstrap interval."""
    a, b = (CIndex(d.years, d.died, LockedModel(m).score(d)) for m in (first, second))
    rng, draws = np.random.default_rng(seed), []
    for _ in range(repeats):
        w = np.bincount(rng.integers(0, len(d), len(d)), minlength=len(d))
        draws.append(a(w) - b(w))
    low, high = np.quantile(draws, [0.025, 0.975])
    return {first: a(), second: b(), "difference": a() - b(), "low": low, "high": high}


def survival(years, died):
    """Kaplan-Meier curve as two arrays, time and share alive."""
    t, e = np.asarray(years, float), np.asarray(died, float)
    order = np.argsort(t, kind="stable")
    t, e = t[order], e[order]
    when, first = np.unique(t, return_index=True)
    return when, np.cumprod(1 - np.add.reduceat(e, first) / (len(t) - first))


def heart_rate(ecg, fs=400):
    """Beats per minute from an array of shape (samples, leads), plus the beat positions."""
    x = np.asarray(ecg, float)
    x = x[:, x.std(0) > 1e-6]
    band = sosfiltfilt(butter(2, [5, 25], "band", fs=fs, output="sos"), x, axis=0)
    slope = np.abs(np.diff(band, axis=0))
    slope = np.minimum(slope / np.quantile(slope, 0.98, axis=0), 3)
    envelope = np.convolve(np.median(slope, axis=1), np.ones(fs // 10) / (fs // 10), "same")
    pieces = np.array_split(envelope[20:-20], max(3, int(len(envelope) / (1.5 * fs))))
    top = np.median([p.max() for p in pieces])
    beats, _ = find_peaks(envelope, distance=fs // 4, height=0.4 * top, prominence=0.25 * top)
    if len(beats) < 3:
        return float("nan"), beats
    return 60 / np.median(np.diff(beats) / fs), beats


def synthetic_ecg(rate=72, seconds=10, fs=400, noise=0.02, seed=0):
    """A drawn 12-lead tracing for demonstrations. It belongs to nobody."""
    rng, t = np.random.default_rng(seed), np.arange(int(seconds * fs)) / fs
    beats = np.arange(0.35, seconds, 60 / rate) + rng.normal(0, 0.008, len(np.arange(0.35, seconds, 60 / rate)))
    waves = {"P": (-0.17, 0.022), "Q": (-0.032, 0.009), "R": (0, 0.011), "S": (0.034, 0.011), "T": (0.24, 0.045)}
    heights = {
        "I": (0.10, -0.05, 0.70, -0.12, 0.22), "II": (0.15, -0.08, 1.10, -0.18, 0.30), "III": (0.06, -0.04, 0.45, -0.10, 0.10),
        "aVR": (-0.12, 0.06, -0.90, 0.14, -0.26), "aVL": (0.04, -0.03, 0.30, -0.06, 0.10), "aVF": (0.10, -0.06, 0.78, -0.14, 0.20),
        "V1": (0.06, 0.0, 0.22, -0.85, -0.08), "V2": (0.07, 0.0, 0.45, -1.10, 0.38), "V3": (0.08, -0.02, 0.80, -0.75, 0.42),
        "V4": (0.09, -0.06, 1.25, -0.42, 0.40), "V5": (0.09, -0.08, 1.15, -0.20, 0.32), "V6": (0.09, -0.07, 0.90, -0.08, 0.25),
    }
    leads = {
        lead: sum(h * np.exp(-((t[:, None] - beats - shift) ** 2) / (2 * width**2)).sum(1) for h, (shift, width) in zip(size, waves.values()))
        for lead, size in heights.items()
    }
    return pd.DataFrame(leads) + rng.normal(0, noise, (len(t), 12))
