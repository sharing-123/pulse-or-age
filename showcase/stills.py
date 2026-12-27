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

# The walk moves from stop to stop, so its still shows all nine of them.
clip = Image.open(ASSETS / "journey.webp")
width, height = 560, 560 * clip.height // clip.width
sheet = Image.new("RGB", (3 * width + 24, 3 * height + 24), "#06070f")
for i in range(9):
    clip.seek(int(clip.n_frames * min(i / 8, 0.94)))
    sheet.paste(clip.convert("RGB").resize((width, height), Image.LANCZOS), (i % 3 * (width + 12), i // 3 * (height + 12)))
sheet.save(ASSETS / "pypi" / "journey.jpg", quality=88, optimize=True, progressive=True)
