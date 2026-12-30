"""The pictures of the ending: four stills, 240 by 176, one for each line of the tale.

    python3 tools/art/ending.py [preview.png]

They are painted, not staged: the night at the lighthouse, everybody at its window with the sea
and the full moon in front of them, the air beds coming in, and the morning after. The tower is
farol.py's, the people in the third and fourth are the game's own pictures (public/assets/sprites),
and the people at the window are the same model seen from behind and drawn larger, as a picture
of a moment is (they are cached in out/frames as back-<who>.png, a little under half a minute each).
"""
import json
import math
import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image

import adorninho as A
import caramelo
import farol
import td_anims
import topdown
from sdf import finish

HERE = os.path.dirname(os.path.abspath(__file__))
PUBLIC = os.path.join(HERE, '..', '..', 'public', 'assets')
FRAMES = os.path.join(HERE, 'out', 'frames')
W, H = 240, 176
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0


def rgb(c):
    c = c.lstrip('#')
    return np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], float)


def ramp(names):
    return [rgb(c) for c in names]


NIGHT_SKY = ramp(['#050824', '#080e34', '#0c1848', '#122460', '#1a347c', '#264896', '#3860ac'])
NIGHT_SEA = ramp(['#040a2a', '#06103a', '#0a1a50', '#102868', '#183a82'])
DAWN_SKY = ramp(['#3a4a9c', '#6a62b4', '#a878c0', '#e08cae', '#ff9e8c', '#ffbc7c', '#ffd88a', '#ffeeb0'])
DAWN_SEA = ramp(['#1c5a9c', '#2a78b8', '#48a0d0', '#78c4e0', '#a8e0ec'])
MOON = ramp(['#c8b888', '#e6d8a8', '#fff6d2', '#fffdf0'])
STONE_IN = ramp(['#120a1c', '#1c1228', '#2a1c38', '#3c2a4c', '#524066'])
GRASS_NIGHT = ramp(['#0c2a3a', '#123a48', '#1a4c54', '#246060'])
GRASS_DAY = ramp(['#2f7a3c', '#3e8a3a', '#5aa84a', '#6cbc58', '#a8e078'])
WOOD = ramp(['#1e1420', '#2c1c28', '#3e2a30', '#56393a'])


def dith(colours, v, x, y, spread=1.0):
    """One of `colours` for v in 0..1, the steps between them broken up by an ordered pattern."""
    k = v * (len(colours) - 1) + (BAYER[y % 4, x % 4] - 0.5) * spread
    return colours[int(max(0, min(len(colours) - 1, round(k))))]


def rnd(x, y, seed=0):
    n = (x * 374761393 + y * 668265263 + seed * 2147483647) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535.0


# ------------------------------------------------------------------ the sky and the sea
def sky(a, y1, colours, bend=1.2):
    for y in range(y1):
        v = (y / float(max(1, y1 - 1))) ** bend
        for x in range(a.shape[1]):
            a[y, x] = dith(colours, v, x, y)


def stars(a, y1, seed=3, keep=None):
    for y in range(y1):
        for x in range(a.shape[1]):
            if keep and not keep(x, y):
                continue
            r = rnd(x, y, seed)
            if r > 0.9965:
                a[y, x] = rgb('#ffffff')
                if r > 0.9988:        # a bright one, with points
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        if 0 <= y + dy < y1 and 0 <= x + dx < a.shape[1]:
                            a[y + dy, x + dx] = rgb('#8aa8f0')
            elif r > 0.992:
                a[y, x] = rgb('#7c98e0')


def moon(a, cx, cy, r, glow=2.3):
    """The full moon: its seas, and the light round it thinning out into the sky."""
    for y in range(max(0, int(cy - r * glow)), min(a.shape[0], int(cy + r * glow) + 1)):
        for x in range(max(0, int(cx - r * glow)), min(a.shape[1], int(cx + r * glow) + 1)):
            d = math.hypot(x - cx, y - cy)
            if d <= r:
                v = 0.78 - 0.3 * ((x - cx) * -0.5 + (y - cy) * 0.6) / r      # a little rounder for the shade low on its left
                for mx, my, mr in ((-0.3, -0.28, 0.3), (0.28, -0.05, 0.22), (-0.1, 0.38, 0.26), (0.42, 0.42, 0.13), (-0.52, 0.12, 0.12)):
                    if math.hypot(x - cx - mx * r, y - cy - my * r) < mr * r:
                        v -= 0.42
                a[y, x] = dith(MOON, max(0.0, min(1.0, v)), x, y, 0.8)
            elif d <= r + 1:
                a[y, x] = a[y, x] * 0.35 + MOON[2] * 0.65
            else:
                f = 1 - (d - r) / (r * (glow - 1))
                if f > 0 and f ** 1.7 * 0.95 > BAYER[y % 4, x % 4]:
                    a[y, x] = a[y, x] * 0.62 + rgb('#8aa8f0') * 0.38


def cloud(a, cx, cy, w, h, body, top, seed=1):
    """A long cloud lying along the horizon, lit along its top."""
    for x in range(int(cx - w), int(cx + w) + 1):
        if not 0 <= x < a.shape[1]:
            continue
        t = (x - cx) / float(w)
        up = h * (1 - t * t) * (0.55 + 0.45 * math.sin(x * 0.37 + seed) ** 2)
        for y in range(int(cy - up), int(cy + h * 0.3 * (1 - t * t)) + 1):
            if 0 <= y < a.shape[0]:
                a[y, x] = rgb(top) if y - (cy - up) < 1.2 else rgb(body)


def sea(a, y0, y1, colours, light_x=None, light='#fff6d2', wide=0.9, seed=5):
    """The sea from the horizon down: darker toward us, and the light of the moon (or the sun) lying on it in dashes."""
    for y in range(y0, y1):
        f = (y - y0) / float(max(1, y1 - y0 - 1))
        for x in range(a.shape[1]):
            v = 1 - f ** 0.7
            a[y, x] = dith(colours, v * 0.85 + 0.08, x, y)
            # the swell: thin lighter lines, further apart toward us
            if (y - y0) > 1 and rnd(x // (3 + int(f * 5)), y, seed) > 0.93 - 0.05 * (1 - f):
                a[y, x] = colours[min(len(colours) - 1, int(v * (len(colours) - 1)) + 1)]
            if light_x is not None:
                half = 3 + (y - y0) * wide
                dx = abs(x - light_x)
                if dx < half:
                    p = (1 - dx / half) ** 0.8 * (0.95 - 0.35 * f)
                    if rnd(x // (2 + int(f * 4)), y, seed + 9) < p and (y - y0) % 2 == 0 or (dx < half * 0.25 and rnd(x // 2, y, seed + 2) < 0.75):
                        a[y, x] = rgb(light) if rnd(x, y, seed + 4) < 0.6 + 0.3 * (1 - dx / half) else rgb('#a8c0ff')
    a[y0, :] = a[y0, :] * 0.6 + colours[-1] * 0.4


def beam(a, x0, y0, angle, spread, far, colour='#fff2b8', strength=0.55, keep=None):
    """The light of the lamp, going out from x0, y0 at `angle` (degrees, 0 to the right, 90 down)."""
    ca, sa = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    c = rgb(colour)
    for y in range(a.shape[0]):
        for x in range(a.shape[1]):
            if keep and not keep(x, y):
                continue
            dx, dy = x - x0, y - y0
            along = dx * ca + dy * sa
            if along <= 0 or along > far:
                continue
            across = abs(-dx * sa + dy * ca)
            half = 2 + along * math.tan(math.radians(spread))
            if across < half:
                v = (1 - across / half) ** 0.8 * (1 - along / far) ** 0.6
                if v * 1.25 > BAYER[y % 4, x % 4]:
                    a[y, x] = a[y, x] * (1 - strength) + c * strength


# ------------------------------------------------------------------ the game's own pictures
_sheets = {}


def frame(sheet, name):
    """One picture of the game's sheets (public/assets/sprites)."""
    if sheet not in _sheets:
        im = Image.open(os.path.join(PUBLIC, 'sprites', sheet + '.png')).convert('RGBA')
        with open(os.path.join(PUBLIC, 'sprites', sheet + '.json')) as f:
            _sheets[sheet] = (im, json.load(f)['frames'])
    im, frames = _sheets[sheet]
    b = frames[name]['frame']
    return im.crop((b['x'], b['y'], b['x'] + b['w'], b['y'] + b['h']))


def lit(im, k):
    """A picture with a light laid on it: each colour multiplied."""
    a = np.array(im.convert('RGBA')).astype(float)
    a[..., :3] *= np.array(k)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')


def rim(im, colour, side=1):
    """The moon on whoever stands with their back to us: a line of light along the top of the head and the shoulders, on the side it is."""
    a = np.array(im)
    out = a.copy()
    h, w = a.shape[:2]
    rows = [y for y in range(h) if a[y, :, 3].max() > 127]
    low = rows[0] + (rows[-1] - rows[0]) * 0.5
    for y in range(1, h - 1):
        for x in range(w):
            if a[y, x, 3] < 128 or y > low:
                continue
            if a[y - 1, x, 3] < 128 and side * (x - w / 2) > -w * 0.12:
                out[y, x, :3] = (a[y, x, :3] * 0.3 + rgb(colour) * 0.7).astype(np.uint8)
                out[y + 1, x, :3] = (a[y + 1, x, :3] * 0.6 + rgb(colour) * 0.4).astype(np.uint8)
    return Image.fromarray(out, 'RGBA')


def to_image(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGB').convert('RGBA')


def stand(im, pic, x, foot, feet_row=None):
    """A picture standing with the middle of its foot at x, foot. The people's pictures have their feet at FEET_ROW."""
    row = pic.height if feet_row is None else feet_row
    im.alpha_composite(pic, (int(x - pic.width // 2), int(foot - row)))


def someone(who, what, tint=None):
    pic = frame('adorninho', what) if who == 'adorninho' else frame('people', '%s-%s' % (who, what))
    return lit(pic, tint) if tint else pic


FEET = topdown.FEET_ROW
NIGHT = (0.55, 0.61, 0.94)        # the game's own light of the night
MOONLIT = (0.62, 0.68, 0.98)


# ------------------------------------------------------------------ everybody at the window, from behind
# Who stands at the window, left to right: how large, how far the head is turned to the moon, and what the arms do.
SILL = [(0, 23, 6.0), (3.0, 18.5, 8.4), (7.0, 19.0, 6.5)], [(0, 23, -6.0), (3.0, 18.5, -8.4), (7.0, 19.0, -6.5)]
DOWN = [(0, 23, 6.0), (0.2, 18.2, 7.6), (1.2, 14.0, 7.4)], [(0, 23, -6.0), (0.2, 18.2, -7.6), (1.2, 14.0, -7.4)]
AT_THE_WINDOW = {
    'pescador': dict(k=1.95, look=-24, up=10, arms=(DOWN[0], [(0, 23, -6.0), (2.5, 26.5, -9.5), (5.5, 29.5, -5.0)])),      # a hand over his eyes
    'menina': dict(k=1.6, look=-16, up=20, arms=(SILL[0], [(0, 23, -6.0), (4.0, 26.0, -8.0), (9.5, 30.5, -9.5)])),        # pointing at the moon
    'adorninho': dict(k=1.9, look=-10, up=14, arms=SILL),
    'vovo': dict(k=1.8, look=14, up=8, arms=DOWN),
    'banhista': dict(k=2.0, look=22, up=12, arms=([(0, 23, 6.0), (3.0, 18.5, 8.4), (7.0, 19.0, 6.5)], DOWN[1])),
}


def back(who):
    """One of them from behind, drawn `k` times the size of the game's pictures."""
    how = AT_THE_WINDOW[who]
    k = how['k']
    P = dict(td_anims.idle(0))
    if who != 'adorninho':
        P.update(td_anims.PEOPLE[who])
    P.update(near_arm=how['arms'][0], far_arm=how['arms'][1], head_pitch=how['up'])
    P['body_yaw'] = -90.0
    P['head_yaw'] = -90.0 - how['look']
    S, ov, _ = A.build('aloha', P)
    S.mats['hair']['spec'] = 0          # no shine on the back of a head: at this size it reads as a bald patch
    R, shift = topdown.view_matrix(0.0, 6.0, 0.0)
    S.view, S.shift = R / k, shift * k
    w = int(topdown.W * k)
    out, matpx, dpx = S.render(w, w, int(topdown.X0 * k), int(topdown.Y0 * k), ss=3, overrides=ov)
    return finish(S, out, matpx, dpx, inner=3.0 * k, self_lines={'hair': 1.6 * k})


def _back_job(who):
    path = os.path.join(FRAMES, 'back-%s.png' % who)
    if not os.path.exists(path):
        im = back(who)
        (im if isinstance(im, Image.Image) else Image.fromarray(im)).save(path)
    return path


def backs():
    os.makedirs(FRAMES, exist_ok=True)
    with Pool() as pool:
        paths = pool.map(_back_job, list(AT_THE_WINDOW))
    return {who: Image.open(p).convert('RGBA') for who, p in zip(AT_THE_WINDOW, paths)}


# ------------------------------------------------------------------ 1: the lighthouse in the night
def headland(a, top, colours, seed=2, path=None):
    """The hill the lighthouse stands on: `top(x)` is where the grass begins."""
    for x in range(a.shape[1]):
        y0 = int(top(x))
        for y in range(max(0, y0), a.shape[0]):
            d = y - y0
            v = 0.75 - d / 70.0 + (rnd(x // 3, y // 2, seed) - 0.5) * 0.5
            a[y, x] = dith(colours, max(0.0, min(1.0, v)), x, y)
            if d < 1:
                a[y, x] = colours[-1]
            elif rnd(x, y, seed + 1) > 0.975:
                a[y, x] = colours[-1]
            if path and path(x, y):
                a[y, x] = a[y, x] * 0.45 + rgb('#b8a8c8') * 0.4


def picture_1():
    """The lighthouse on its headland, the lamp lit and the beam going out over the sea, under the full moon."""
    a = np.zeros((H, W, 3))
    horizon = 104
    sky(a, horizon, NIGHT_SKY)
    stars(a, horizon - 6)
    moon(a, 52, 38, 19)
    cloud(a, 150, 92, 46, 5, '#16285e', '#5a78c8', 1)
    cloud(a, 20, 84, 30, 4, '#16285e', '#5a78c8', 4)
    sea(a, horizon, H, NIGHT_SEA, light_x=52, wide=0.55)
    tower, lights = farol.farol(height=166, base=64, top=38, bands=6, windows=3)
    tx, foot = 166, 170
    lamp = (tx, foot - 166 + int(166 * 0.085) + int(166 * 0.05))
    beam(a, lamp[0], lamp[1], 157, 7.0, 230, strength=0.5)
    beam(a, lamp[0], lamp[1], 8, 7.5, 120, strength=0.3)
    top = lambda x: 150 - 26 * math.exp(-((x - 172) / 80.0) ** 2) + (4 if x < 60 else 0) * (60 - x) / 60.0 + 14 * max(0.0, (110 - x) / 110.0) ** 1.5
    path = lambda x, y: abs(x - (tx - (y - foot + 4) * 1.6 - 2 * math.sin(y / 3.0))) < 3 + (y - foot) * 0.22 and y >= foot - 2
    headland(a, top, GRASS_NIGHT, path=path)
    im = to_image(a)
    stand(im, lit(tower, MOONLIT), tx, foot)
    stand(im, lights, tx, foot)
    # the light of the open door on the path
    a2 = np.array(im).astype(float)
    for y in range(foot, min(H, foot + 7)):
        for x in range(tx - 8 - (y - foot), tx + 9 + (y - foot)):
            if 0 <= x < W and (x + y) % 2 == 0:
                a2[y, x, :3] = a2[y, x, :3] * 0.4 + rgb('#ffd04a') * 0.6
    return Image.fromarray(a2.astype(np.uint8), 'RGBA')


# ------------------------------------------------------------------ 2: at the window
def picture_2(people):
    """Adorninho and his friends at the window of the lighthouse: the sea going back down, and the full moon over it."""
    a = np.zeros((H, W, 3))
    horizon = 70
    sky(a, horizon, NIGHT_SKY, bend=1.0)
    stars(a, horizon - 5, seed=8)
    moon(a, 146, 34, 22)
    cloud(a, 62, 62, 34, 5, '#16285e', '#5a78c8', 2)
    cloud(a, 206, 57, 28, 4, '#16285e', '#5a78c8', 5)
    sea(a, horizon, 150, NIGHT_SEA, light_x=146, wide=0.95)
    # the bay far below on the left: the beach the water is leaving, wet and shining, and the village's lights
    hills = lambda x: horizon - 9 * math.exp(-((x - 30) / 26.0) ** 2) - 5 * math.exp(-((x - 74) / 14.0) ** 2) + (0 if x < 96 else 40)
    for x in range(0, 100):                                      # the hills of the coast, against the sky
        for y in range(int(hills(x)), horizon + 4):
            a[y, x] = rgb('#0c143c') if y > hills(x) + 1 else rgb('#22306a')
    for y in range(horizon + 1, 150):
        edge = 92 + (y - horizon) * 0.5 - 30 * math.sin(min(math.pi / 2, (y - horizon) / 16.0)) - 7 * math.sin((y - horizon) / 9.0)
        for x in range(0, int(min(W, edge))):
            d = edge - x
            wide = 3 + (y - horizon) * 0.22
            if d < 1.5:
                a[y, x] = rgb('#e8f0ff')                       # the foam of the water going out
            elif d < 1.5 + wide * 0.6:
                a[y, x] = rgb('#4a6cc0') if (x + y) % 2 else rgb('#6c8cd8')     # the sand it has left wet, shining
            elif d < 1.5 + wide * 2.2:
                a[y, x] = dith(ramp(['#7684b8', '#909ccc', '#a8b4dc']), 0.5 + (rnd(x // 2, y, 4) - 0.5) * 0.8, x, y)   # the beach, pale under the moon
            else:
                a[y, x] = dith(ramp(['#0c143c', '#121c4a', '#1a285a']), 0.5 + (rnd(x // 3, y // 2, 4) - 0.5), x, y)
                if rnd(x // 2, y // 2, 12) > 0.955 and (x + y) % 2 == 0:
                    a[y, x] = rgb('#ffd04a')                   # a window lit
    beam(a, 60, -20, 28, 6.0, 230, strength=0.3)

    # the wall, with the arch of the window cut out of it
    sill, x0, x1 = 130, 20, 220
    cy, ry = 70, 62
    mid, rx = (x0 + x1) / 2.0, (x1 - x0) / 2.0

    def inside(x, y, grow=0.0):
        if not (x0 - grow <= x <= x1 + grow and y < sill):
            return False
        if y >= cy:
            return True
        u = (x - mid) / (rx + grow)
        return abs(u) <= 1 and y >= cy - (ry + grow) * math.sqrt(max(0.0, 1 - u * u))

    for y in range(H):
        for x in range(W):
            if inside(x, y):
                continue
            if inside(x, y, 7):
                # the reveal: the thickness of the wall, moonlit on the side that faces the moon
                u = (x - mid) / (rx + 7)
                v = 0.5 - u * 0.75 + (0.15 if not inside(x, y, 2) else -0.1)
                a[y, x] = dith(ramp(['#241a3a', '#34305c', '#4a5294', '#6a7ec4', '#94a8e4']), max(0.0, min(1.0, v)), x, y, 0.7)
                if not inside(x, y, 6) or (int(math.degrees(math.atan2(y - cy, x - mid)) / 15.0) != int(math.degrees(math.atan2(y - cy, x + 1 - mid)) / 15.0) and y < cy):
                    a[y, x] = STONE_IN[0]
                continue
            # stone blocks, lit warm from the lamp that hangs on the left
            row = y // 12
            bx = (x + (row % 2) * 13) % 26
            d = math.hypot(x - 14, (y - 40) * 0.9)
            v = max(0.0, 1 - d / 150.0) * 0.75 + (rnd((x + (row % 2) * 13) // 26, row, 6) - 0.5) * 0.3
            c = dith(STONE_IN, max(0.0, min(1.0, v)), x, y)
            if y % 12 == 0 or bx == 0:
                c = STONE_IN[0]
            warm = max(0.0, 1 - d / 60.0)
            a[y, x] = c * (1 - 0.5 * warm) + rgb('#e08a30') * 0.5 * warm * (0.6 + 0.4 * (c[0] / 82.0))
    for x in range(W):                                           # the sill: its top in the moonlight, its face in shade
        for y in range(sill, sill + 9):
            if x0 - 8 <= x <= x1 + 8:
                a[y, x] = dith(ramp(['#6a7ec4', '#8ea2e0', '#b4c4f4']), 0.5 + 0.5 * math.sin(x * 0.21), x, y) if y < sill + 4 else STONE_IN[1] if y < sill + 8 else STONE_IN[0]
    for y in range(160, H):                                      # the floor
        for x in range(W):
            a[y, x] = WOOD[2] if (x // 30 + (y - 160) // 6) % 2 else WOOD[1]
            if (y - 160) % 6 == 0:
                a[y, x] = WOOD[0]
    for y in range(158, 160):
        a[y, :] = STONE_IN[0]
    im = to_image(a)

    # the lamp on its hook, upper left
    d = np.array(im).astype(float)
    for y in range(20, 60):
        for x in range(0, 34):
            r = math.hypot(x - 13, y - 42)
            if r < 15 and (1 - r / 15.0) ** 1.4 > BAYER[y % 4, x % 4]:
                d[y, x, :3] = d[y, x, :3] * 0.5 + rgb('#ffb040') * 0.5
    for y in range(24, 37):
        d[y, 13, :3] = STONE_IN[0]
    for y in range(37, 48):
        for x in range(9, 18):
            edge = x in (9, 17) or y in (37, 47)
            d[y, x, :3] = rgb('#1a1024') if edge else rgb('#fffbe0') if abs(x - 13) < 2 and 40 < y < 46 else rgb('#ffd04a')
    im = Image.fromarray(np.clip(d, 0, 255).astype(np.uint8), 'RGBA')

    # everybody, from the far ones to the near ones
    where = {'pescador': (34, 198), 'menina': (78, 196), 'adorninho': (121, 201), 'vovo': (164, 198), 'banhista': (206, 200)}
    for who in ('pescador', 'vovo', 'menina', 'banhista', 'adorninho'):
        k = AT_THE_WINDOW[who]['k']
        pic = people[who]
        pic = rim(lit(pic, (0.62, 0.66, 0.94)), '#c4d4ff', 1 if where[who][0] < 146 else -1)
        stand(im, pic, where[who][0], where[who][1], int(FEET * k))
    return im


# ------------------------------------------------------------------ 3: the air beds come in
def picture_3():
    """At the foot of the lighthouse: the door open, everybody on the deck, and the ones the water took along arriving on it."""
    a = np.zeros((H, W, 3))
    horizon = 40
    sky(a, horizon, NIGHT_SKY[1:], bend=1.0)
    stars(a, horizon - 4, seed=21)
    moon(a, 70, 17, 13, glow=2.0)
    sea(a, horizon, 118, NIGHT_SEA[1:] + ramp(['#2450a0']), light_x=70, wide=0.55, seed=7)
    # calm water at the edge of the deck, and the foam where it stops
    for x in range(W):
        lap = 116 + int(2.5 * math.sin(x / 13.0) + 1.5 * math.sin(x / 5.0 + 1))
        for y in range(lap - 4, lap + 2):
            a[y, x] = rgb('#c8dcff') if y >= lap - 1 or (x + y) % 3 == 0 else rgb('#5a86d8')
        for y in range(lap + 2, H):
            k = (y - lap - 2)
            plank = rgb('#8a6844') if (x // 40 + k // 10) % 2 else rgb('#7c5c3a')
            if k % 10 == 0:
                plank = rgb('#4a3420')
            if k < 5:
                plank = plank * 0.7                             # wet where the water was
            a[y, x] = plank * np.array(NIGHT) * 1.05
    im = to_image(a)
    tower, lights = farol.farol()
    tx, foot = 182, 150
    stand(im, lit(tower, MOONLIT), tx, foot)
    stand(im, lights, tx, foot)
    # the light of the door, lying on the planks
    d = np.array(im).astype(float)
    for y in range(foot, H):
        half = 13 + (y - foot) * 0.9
        for x in range(int(tx - half), int(tx + half) + 1):
            if 0 <= x < W and (1 - abs(x - tx) / half) * (1 - (y - foot) / 40.0) * 1.3 > BAYER[y % 4, x % 4]:
                d[y, x, :3] = d[y, x, :3] * 0.55 + rgb('#ffc850') * 0.45
    im = Image.fromarray(np.clip(d, 0, 255).astype(np.uint8), 'RGBA')

    # the air beds, each with somebody waving on it
    bed = lit(frame('things', 'colchao'), NIGHT)
    for k, (x, y, who) in enumerate(((34, 70, 'turista'), (112, 88, 'surfista'), (28, 106, 'vendedor'))):
        stand(im, bed, x, y + 6)
        stand(im, someone(who, 'cheer-%d' % (k * 2 % 6), NIGHT), x, y + 3, FEET)
        for dx in range(-17, 18):                               # the ripple round it
            yy = y + 7 + (abs(dx) > 12)
            if (dx + k) % 3 and 0 <= x + dx < W:
                im.putpixel((x + dx, yy), (200, 220, 255, 255))
    # and everybody who walked, on the deck
    for x, y, who, what in ((70, 148, 'menina', 'cheer-1'), (104, 142, 'banhista', 'cheer-3'), (132, 152, 'vovo', 'cheer-0'), (214, 168, 'pescador', 'cheer-4'),
                            (50, 168, 'salvavidas', 'cheer-2')):
        stand(im, someone(who, what, NIGHT), x, y, FEET)
    stand(im, someone('adorninho', 'celebrate-2', (0.66, 0.7, 0.98)), 98, 172, FEET)
    stand(im, lit(frame('things', 'caramelo-sit-1'), NIGHT), 150, 172 + caramelo.FOOT)
    return im


# ------------------------------------------------------------------ 4: the morning after
def picture_4():
    """The morning: the sun coming up out of a quiet sea, the lighthouse with its lamp out, and pão de queijo for everybody."""
    a = np.zeros((H, W, 3))
    horizon = 92
    sky(a, horizon, DAWN_SKY, bend=0.9)
    sx = 66
    for y in range(horizon - 30, horizon):                      # the sun, half out of the sea
        for x in range(sx - 34, sx + 35):
            d = math.hypot(x - sx, y - horizon)
            if d < 17:
                a[y, x] = rgb('#fffbe0') if d < 13 else rgb('#fff0a0')
            elif d < 32 and (1 - (d - 17) / 15.0) > BAYER[y % 4, x % 4]:
                a[y, x] = a[y, x] * 0.4 + rgb('#fff0a0') * 0.6
    cloud(a, 150, 52, 40, 6, '#f8b0a0', '#fff0c8', 3)
    cloud(a, 214, 70, 30, 4, '#f0a0a8', '#ffe8c0', 6)
    cloud(a, 16, 40, 26, 4, '#f8b0a0', '#fff0c8', 9)
    sea(a, horizon, H, DAWN_SEA, light_x=sx, light='#fff0a0', wide=0.7, seed=11)
    top = lambda x: 132 - 18 * math.exp(-((x - 176) / 70.0) ** 2) + 10 * max(0.0, (90 - x) / 90.0) ** 1.4
    headland(a, top, GRASS_DAY[:4], seed=5)
    im = to_image(a)
    tower, _ = farol.farol(height=128, base=50, top=30, bands=6, windows=2)
    stand(im, lit(tower, (1.0, 0.95, 0.9)), 190, 122)
    # the beach far below, back as it was: parasols as dots of colour
    d = np.array(im).astype(float)
    for x in range(0, 60):
        for y in range(int(top(x)) - 5, int(top(x))):
            d[y, x, :3] = rgb('#f0d890') if y > int(top(x)) - 4 else rgb('#fff6d2')
    for x, c in ((8, '#e2386a'), (22, '#3a78e0'), (37, '#f0a020'), (50, '#34a854')):
        y = int(top(x)) - 5
        d[y - 2:y, x - 2:x + 3, :3] = rgb(c)
        d[y, x, :3] = rgb('#5a3e1c')
    im = Image.fromarray(np.clip(d, 0, 255).astype(np.uint8), 'RGBA')

    # the cloth on the grass and what is on it
    d = np.array(im).astype(float)
    for y in range(150, 168):
        for x in range(84 - (y - 150) // 3, 158 + (y - 150) // 3):
            d[y, x, :3] = rgb('#ffffff') if ((x + (y - 150) // 3) // 6 + (y // 5)) % 2 else rgb('#e2386a')
    im = Image.fromarray(np.clip(d, 0, 255).astype(np.uint8), 'RGBA')
    pao = frame('things', 'pao')
    for x, y in ((96, 159), (108, 163), (120, 157), (132, 164), (144, 159), (114, 152), (128, 151)):
        stand(im, pao, x, y)
    warm = (1.0, 0.96, 0.9)
    for x, y, who, what in ((40, 150, 'turista', 'cheer-0'), (66, 146, 'menina', 'cheer-2'), (176, 148, 'vovo', 'cheer-1'), (204, 154, 'pescador', 'cheer-3'),
                            (22, 170, 'surfista', 'cheer-4'), (226, 172, 'salvavidas', 'cheer-5'), (60, 174, 'banhista', 'cheer-1'), (188, 174, 'vendedor', 'cheer-2')):
        stand(im, someone(who, what, warm), x, y, FEET)
    stand(im, someone('adorninho', 'celebrate-2', warm), 121, 150, FEET)
    stand(im, lit(frame('things', 'caramelo-sit-0'), warm), 162, 168 + caramelo.FOOT)
    return im


def pictures():
    people = backs()
    return [picture_1(), picture_2(people), picture_3(), picture_4()]


if __name__ == '__main__':
    made = pictures()
    out = sys.argv[1] if len(sys.argv) > 1 else None
    if out:
        sheet = Image.new('RGBA', (W * 2 + 6, H * 2 + 6), (0, 0, 0, 255))
        for k, im in enumerate(made):
            sheet.paste(im, ((k % 2) * (W + 6), (k // 2) * (H + 6)))
        sheet.resize((sheet.width * 3, sheet.height * 3), Image.NEAREST).save(out)
    else:
        for k, im in enumerate(made):
            path = os.path.join(PUBLIC, 'scenery', 'ending-%d.png' % (k + 1))
            im.convert('RGB').save(path)
            print('wrote', os.path.normpath(path))
