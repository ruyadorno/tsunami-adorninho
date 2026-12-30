"""
The page's icons, into public: what a browser tab shows and what a phone's home screen shows
once the game is installed.

    python3 tools/art/icons.py     # under a second

As in the other Adorninho games they are put together from the game's own pictures, so they
change when he does: the sand and the wave are painted by the game's painters at the icon's
size, and he is a frame of his sheet (public/assets/sprites/adorninho.png, build_game.py him).

- favicon.png             his smile with the wave behind it, 32 game pixels shown at 64
- apple-touch-icon.png    him running, happy, with the wave behind him, 64 game pixels shown at 180
- icon-192.png, icon-512.png   the same, for manifest.webmanifest
"""
import json
import os

import numpy as np
from PIL import Image

from mock_tsunami import sand, wave

HERE = os.path.dirname(os.path.abspath(__file__))
PUBLIC = os.path.join(HERE, '..', '..', 'public')
SPRITES = os.path.join(PUBLIC, 'assets', 'sprites')
APP = 64
# The frame of his sheet on both icons: the run straight at the viewer, both eyes and the smile in view.
POSE = 'run-0'


def him(name):
    """A frame of his sheet, whole: 72 by 72 with his feet at row 65."""
    meta = json.load(open(os.path.join(SPRITES, 'adorninho.json')))['frames']
    f = meta[name]['frame']
    sheet = Image.open(os.path.join(SPRITES, 'adorninho.png')).convert('RGBA')
    return sheet.crop((f['x'], f['y'], f['x'] + f['w'], f['y'] + f['h']))


def beach(side, top, height, t, seed):
    """A square of sand with the wave coming down it: `top` and `height` are the wave's, as in the game."""
    lift = max(0, -top)                                           # the painter starts at a row of the picture: paint taller, then cut
    a = sand(seed=seed, w=side, h=side + lift)
    wave(a, top + lift, height, t, seed=seed, ground='sand')
    return Image.fromarray(np.clip(a[lift:], 0, 255).astype(np.uint8), 'RGB').convert('RGBA')


def app_icon():
    """
    The app's icon, 64 pixels square: Adorninho at the size he has in the game, running towards
    whoever holds the phone with a smile, and the wave right behind him. He is happy on it, as on
    the icons of the other games: Ruy did not want the wide eyes of the wave at his heels there.
    The wave is half as tall as the game's, so that its face, the white water and the sand he
    runs on all fit behind him.
    """
    icon = beach(APP, -14, 54, 4.0, 1)
    hero = him(POSE)
    box = hero.getbbox()
    hero = hero.crop(box)
    feet = 60
    x0 = (APP - hero.width) // 2
    # His shadow on the sand.
    shadow = Image.new('RGBA', (APP, APP))
    px = shadow.load()
    for y in range(feet - 3, feet + 2):
        half = 11 if y in (feet - 2, feet - 1) else 9 if y == feet else 8
        for x in range(APP // 2 - half, APP // 2 + half):
            px[x, y] = (120, 84, 44, 96)
    icon.alpha_composite(shadow)
    icon.alpha_composite(hero, (x0, feet - hero.height))
    return icon


def face():
    """His smile, head and shoulders, with the wave's face and its foam behind them, 32 pixels square."""
    icon = beach(32, -30, 70, 0.3, 2)
    hero = him(POSE)
    x0, y0, x1, _ = hero.getbbox()
    left = (x0 + x1) // 2 - 16
    icon.alpha_composite(hero.crop((left, y0 - 2, left + 32, y0 + 30)))
    return icon


def icons():
    """The browser tab shows his face; a phone's home screen shows him whole, running from the wave."""
    face().resize((64, 64), Image.NEAREST).convert('RGB').save(os.path.join(PUBLIC, 'favicon.png'))
    app = app_icon()
    for name, size in (('apple-touch-icon.png', 180), ('icon-192.png', 192), ('icon-512.png', 512)):
        k = -(-size // APP)                                       # whole game pixels, then trimmed evenly
        im = app.resize((APP * k, APP * k), Image.NEAREST)
        cut = (APP * k - size) // 2
        im.crop((cut, cut, cut + size, cut + size)).convert('RGB').save(os.path.join(PUBLIC, name))
    return app


if __name__ == '__main__':
    icons()
    print('icons: favicon.png, apple-touch-icon.png, icon-192.png, icon-512.png')
