"""Turns the full-quality renders in originals/ into the small web images in assets/.

python source/3d/prepare_images.py
"""
from pathlib import Path

from PIL import Image, ImageFilter

HERE = Path(__file__).resolve().parent
ORIGINALS, ASSETS = HERE / 'originals', HERE.parents[1] / 'assets'

# s_*.png: the nine pedicure nails
for f in ORIGINALS.glob('s_*.png'):
    im = Image.open(f)
    im = im.crop(im.getbbox())
    im.thumbnail((260, 620), Image.LANCZOS)
    im.save(ASSETS / f'{f.stem[2:]}.webp', quality=86, method=6)

# f_*.png: the floating nails, blurred to look nearer or farther away
for name, blur in [('cherry', 9), ('french', 0), ('goldtip', 2), ('rose', 5)]:
    im = Image.open(ORIGINALS / f'f_{name}.png')
    if blur:
        im = im.filter(ImageFilter.GaussianBlur(blur))
    im = im.crop(im.getbbox())
    im.thumbnail((420, 420))
    im.save(ASSETS / f'float-{name}.webp', quality=84, method=6)

im = Image.open(ORIGINALS / 'closeup.png').convert('RGB')
im.save(ASSETS / 'macro.webp', quality=82, method=6)
im.resize((750, 850)).save(ASSETS / 'macro-750.webp', quality=80, method=6)
