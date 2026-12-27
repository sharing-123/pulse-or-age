"""Takes one still from every clip for the PyPI page, which cannot serve large animations.

python showcase/stills.py          # after record.py
"""

from pathlib import Path

from PIL import Image, ImageStat

ASSETS = Path(__file__).resolve().parent.parent / "assets"
(ASSETS / "pypi").mkdir(exist_ok=True)
for path in sorted(ASSETS.glob("*.webp")):
    clip, frames = Image.open(path), []
    for share in (0.15, 0.3, 0.45, 0.6, 0.75, 0.9):  # the frame with the strongest contrast
        clip.seek(int(clip.n_frames * share))
        frame = clip.convert("RGB")
        frames.append((ImageStat.Stat(frame.convert("L")).stddev[0], frame))
    max(frames, key=lambda f: f[0])[1].save(ASSETS / "pypi" / f"{path.stem}.jpg", quality=88, optimize=True, progressive=True)
