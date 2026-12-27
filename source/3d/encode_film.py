"""Turns rendered frames into the hero video and its still poster.

python source/3d/encode_film.py wide frames-wide
python source/3d/encode_film.py tall frames-tall
"""
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageChops, ImageStat

ASSETS = Path(__file__).resolve().parents[2] / 'assets'
shape, frames = sys.argv[1], Path(sys.argv[2])
if shape not in ('wide', 'tall') or len(list(frames.glob('*.png'))) != 144:
    raise SystemExit('Need "wide" or "tall", and a folder holding exactly 144 frames.')

subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-v', 'error', '-y', '-framerate', '24',
                '-i', str(frames / '%04d.png'),
                '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
                '-c:v', 'libx264', '-preset', 'veryslow', '-tune', 'animation', '-crf', '20', '-g', '48',
                '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                '-movflags', '+faststart', '-an', str(ASSETS / f'hero-{shape}.mp4')], check=True)


def frame(i):
    return Image.open(frames / f'{i:04d}.png').convert('RGB')


def change(a, b):
    return sum(ImageStat.Stat(ImageChops.difference(frame(a), frame(b))).mean) / 3


frame(0).save(ASSETS / f'poster-{shape}.webp', quality=82, method=6)
steps = [change(i, i + 1) for i in range(0, 143, 3)]
print(f'Loop join {change(143, 0):.2f}; normal frame changes {min(steps):.2f} to {max(steps):.2f} (should be close).')
