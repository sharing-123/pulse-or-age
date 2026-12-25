"""Draws the two SVG plates of the README from the stored results."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import pulse_or_age as poa

I, E, P = (poa.results(n) for n in ("test_code15", "test_samitrop", "post_hoc"))
SERIF, SANS = "Fraunces, Didot, 'Bodoni 72', Georgia, serif", "Manrope, 'Segoe UI', Helvetica, Arial, sans-serif"
THEMES = {"dark": dict(a="#12152c", b="#06070f", ink="#f1ece6", soft="#a4a9bd", gold="#d59a6c", pulse="#ff5872", ice="#5fb2f5", band="#d59a6c"),
          "light": dict(a="#ffffff", b="#f4f1f3", ink="#12152c", soft="#565c75", gold="#a8693c", pulse="#c8102e", ice="#1a6fb5", band="#c98a5c")}
num = lambda x, k=3: f"{x:.{k}f}".replace("-", "−")


def frame(w, h, t, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img"><defs><linearGradient id="g" x2="0.6" y2="1"><stop stop-color="{t["a"]}"/><stop offset="1" stop-color="{t["b"]}"/></linearGradient></defs>{body}</svg>')


def text(x, y, s, size, fill, family=SANS, anchor="start", extra=""):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-family="{family}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" {extra}>{s}</text>'


def stats(t):
    d = I["utama"]["delta"]["M_HR-M_AI"]
    cells = [(f"{I['n'] + E['n']:,}", ["patients tested on", "models that were frozen"], t["ink"]), (num(I["utama"]["C"]["M_HR"][0]), ["C-index with", "heart rate"], t["pulse"]),
             (num(I["utama"]["C"]["M_AI"][0]), ["C-index with", "ECG age"], t["ice"]), (num(d[0], 4), ["between them, and we", "had asked for 0.0100"], t["gold"])]
    body = ""
    for i, (v, words, color) in enumerate(cells):
        x = 8 + i * 298
        body += f'<rect x="{x}" y="8" width="282" height="184" rx="20" fill="url(#g)" stroke="{t["gold"]}" stroke-opacity=".45"/>' + text(x + 26, 92, v, 56, color, SERIF, extra='font-weight="300" style="font-variant-numeric:lining-nums"')
        body += f'<path d="M{x + 26} 116h46l4-6 6 13 7-22 5 15h{282 - 26 - 26 - 68}" fill="none" stroke="{color}" stroke-width="1.6" stroke-opacity=".8" stroke-linejoin="round"/>'
        body += "".join(text(x + 26, 148 + 22 * j, w, 16.5, t["soft"]) for j, w in enumerate(words))
    return frame(1200, 200, t, body)


def forest(t):
    pick = lambda r: r["delta"]["M_HR-M_AI"]
    rows = [("CODE-15%, all test files", pick(I["utama"]), "pulse"), *[(f"File {k}", pick(I["sub"][f"exams_part{k}"]), "soft") for k in (1, 3, 4)], ("Without file 4", P["tanpa_satu_bagian"]["exams_part4"], "soft"),
            ("Followed beyond year 1", pick(I["sub"]["landmark 1 tahun"]), "soft"), ("SaMi-Trop, Chagas disease", pick(E["utama"]), "ice")]
    X, y0, step = lambda v: 330 + (v + 0.07) / 0.105 * 560, 104, 50
    bottom = y0 + step * (len(rows) - 1) + 34
    body = f'<rect x="4" y="4" width="1192" height="{bottom + 78}" rx="22" fill="url(#g)" stroke="{t["gold"]}" stroke-opacity=".45"/>'
    body += f'<rect x="{X(-0.01):.1f}" y="62" width="{X(0.01) - X(-0.01):.1f}" height="{bottom - 62}" fill="{t["band"]}" fill-opacity=".12"/><path d="M{X(0):.1f} 62V{bottom}" stroke="{t["gold"]}"/>'
    body += text(X(0) - 14, 46, "ECG age better", 15, t["ice"], anchor="end") + text(X(0) + 14, 46, "heart rate better", 15, t["pulse"])
    for i, (name, (m, lo, hi, *_), c) in enumerate(rows):
        y, k = y0 + i * step, 4 if abs(m) < 0.001 else 3
        body += text(40, y + 6, name, 18, t["ink"]) + f'<path d="M{X(lo):.1f} {y}H{X(hi):.1f}" stroke="{t[c]}" stroke-width="12" stroke-opacity=".16" stroke-linecap="round"/><path d="M{X(lo):.1f} {y}H{X(hi):.1f}" stroke="{t[c]}" stroke-width="2.4"/><circle cx="{X(m):.1f}" cy="{y}" r="8.5" fill="{t[c]}" stroke="{t["b"]}" stroke-width="3"/>'
        body += text(1160, y + 6, f'<tspan font-family="{SERIF}" font-size="21">{num(m, k)}</tspan><tspan fill="{t["soft"]}" font-size="15" dx="10">{num(lo, k)} to {num(hi, k)}</tspan>', 21, t["ink"], anchor="end")
    for v in (-0.06, -0.04, -0.02, 0, 0.02):
        body += text(X(v), bottom + 26, num(v, 2) if v else "0", 14, t["soft"], anchor="middle")
    body += text(40, bottom + 56, "C-index of heart rate minus C-index of ECG age, with 95% intervals. The shaded band is the margin we had said would not matter.", 14.5, t["soft"])
    return frame(1200, bottom + 86, t, body)


for name, theme in THEMES.items():
    (ROOT / f"assets/stats-{name}.svg").write_text(stats(theme), encoding="utf8")
    (ROOT / f"assets/forest-{name}.svg").write_text(forest(theme), encoding="utf8")
