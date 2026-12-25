"""The readable module must land on the published numbers."""

import hashlib
import re
from pathlib import Path

import numpy as np
import pytest

import pulse_or_age as poa

ROOT = Path(__file__).resolve().parent.parent


@pytest.mark.parametrize("which, stored, patients, deaths", [("test", "test_code15", 41585, 1548), ("samitrop", "test_samitrop", 1608, 103)])
def test_c_index(which, stored, patients, deaths):
    d, want = poa.load(which), poa.results(stored)["utama"]["C"]
    assert (len(d), d.died.sum()) == (patients, deaths)
    for name, key in poa.MODELS.items():
        assert poa.CIndex(d.years, d.died, poa.LockedModel(name).score(d))() == pytest.approx(want[key][0], abs=1e-4)


def test_c_index_by_hand():
    # Pairs that can be ordered are (1, 2), (1, 3) and (2, 3). The second patient ties with the third.
    assert poa.CIndex([1, 2, 3], [1, 1, 0], [5, 2, 2])() == pytest.approx(2.5 / 3)


def test_weights_equal_repeated_rows():
    d = poa.load("samitrop")
    score, w = poa.LockedModel("both").score(d), np.random.default_rng(0).integers(0, 3, len(d))
    i = np.repeat(np.arange(len(d)), w)
    assert poa.CIndex(d.years, d.died, score)(w) == pytest.approx(poa.CIndex(d.years[i], d.died[i], score[i])())


@pytest.mark.parametrize("rate", [45, 72, 110, 150])
def test_heart_rate(rate):
    assert poa.heart_rate(poa.synthetic_ecg(rate).values)[0] == pytest.approx(rate, abs=2)


def test_hashes():
    names = {"hasil/model_beku.json": "results/locked_models.json", "hasil/uji_internal.json": "results/test_code15.json", "hasil/uji_eksternal.json": "results/test_samitrop.json", "hasil/uji_eksternal_toleransi.json": "results/test_samitrop_original_rule.json", "PROTOKOL.md": "protocol/PROTOKOL.md", "AMANDEMEN.md": "protocol/AMANDEMEN.md"}
    seen = 0
    for digest, name in re.findall(r"^([0-9a-f]{64}) [ *](\S+)", (ROOT / "protocol/BEKU.txt").read_text(encoding="utf8"), re.M):
        path = ROOT / names.get(name, name.replace("skrip/", "analysis/"))
        if path.exists():
            content = path.read_bytes()
            if name == "AMANDEMEN.md":  # hashed when it held the first amendment, the second came later
                content = b"".join(content.splitlines(True)[:6])
            assert hashlib.sha256(content).hexdigest() == digest, name
            seen += 1
    assert seen == 16
