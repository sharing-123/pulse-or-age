"""Collects the numbers that the page draws. Aggregates only, no patient ever leaves data/."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT))
import numpy as np, pandas as pd, pulse_or_age as poa
I, E, H, M = (poa.results(n) for n in ("test_code15", "test_samitrop", "post_hoc", "locked_models"))
both, hr, gap = poa.LockedModel("both"), np.linspace(45, 125, 22), np.linspace(-25, 30, 16)
grid = pd.DataFrame([dict(age=51, male=0, heart_rate=h, gap=g) for g in gap for h in hr])
flat = both.score(pd.DataFrame([dict(age=51, male=0, heart_rate=70, gap=0)]))[0]
out = dict(
    n={"development": [M["n"], M["d"]], "test": [I["n"], I["d"]], "samitrop": [E["n"], E["d"]]},
    c={k: {m: x["utama"]["C"][m] for m in poa.MODELS.values()} for k, x in (("test", I), ("samitrop", E))},
    delta={"test": I["utama"]["delta"]["M_HR-M_AI"], "samitrop": E["utama"]["delta"]["M_HR-M_AI"]},
    files=[I["sub"][f"exams_part{p}"]["delta"]["M_HR-M_AI"] for p in (1, 3, 4)], without4=H["tanpa_satu_bagian"]["exams_part4"], het=H["het"]["p"],
    period=[dict(years=k, deaths=v["d"], hr=v["hr"][:3], gap=v["gap"][:3]) for k, v in I["periode"].items()],
    rho=I["korelasi_hr_gap"], surface=dict(hr=hr.round(1).tolist(), gap=gap.round(1).tolist(), ratio=np.exp(both.score(grid) - flat).round(3).reshape(16, 22).tolist()),
    models={k: {a: M["model"][v][a] for a in ("spec", "m", "sd", "b", "H0")} for k, v in poa.MODELS.items()})
(ROOT / "docs/evidence.json").write_text(json.dumps(out)); print(out["files"], out["delta"], np.min(out["surface"]["ratio"]), np.max(out["surface"]["ratio"]))
