"""Mock pictures of the levels and the skill moves of Adorninho against the Tsunami 2.

    FUGA=/path/to/fuga-de-adorninho python3 tools/art/mock_levels.py [moves maps grid card trick tally gif]

A level here is written as a list of things at places down a strip of ground, which is close
to how the game will hold one. The maps draw whole levels at game size, side by side, with
the screen marked beside them, so that their length and what is in them can be judged.
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

import caramelo
import td_anims
import topdown
from mock_tsunami import (BAYER, C, OUT, V, Screen, atlas, bubble, coins, crate, footprints, frame, icon_board, icon_chinelo,
                          icon_picole, label, noise, paste_clipped, pickup, prop, rgb, sand, save, shade, shells, text, tilt, wave, SEA)
from paint import text_width

INK = (26, 16, 36, 255)
BTN = {'L': '#3a78e0', 'J': '#f4c020', 'R': '#34b860'}


# ---------------------------------------------------------------- ground other than sand
def promenade(g, y0, y1):
    """Black and white stone in waves, as on every Brazilian seafront."""
    for y in range(y0, y1):
        for x in range(g.shape[1]):
            ph = (y - y0 + 5.0 * math.sin(x / 9.0)) % 14
            g[y, x] = rgb('#2a2632') if ph < 6 else rgb('#f4f0e6')
            if ph >= 6 and (x * 3 + y * 5) % 17 == 0:
                g[y, x] = rgb('#dcd6c8')
    g[y1 - 2:y1, :] = rgb('#b8b2a4')


def cycle_lane(g, y0, y1):
    g[y0:y1, :] = rgb('#c2503c')
    for y in range(y0, y1):
        for x in range(g.shape[1]):
            if (x * 7 + y * 3) % 23 == 0:
                g[y, x] = rgb('#a84030')
    g[y0:y0 + 1, :] = rgb('#eeeef4'); g[y1 - 1:y1, :] = rgb('#eeeef4')


def road(g, y0, y1, crossing=None):
    w = g.shape[1]
    n = noise(w, y1 - y0, 9, y0)
    for y in range(y0, y1):
        for x in range(w):
            g[y, x] = rgb('#4a4858') if n[y - y0, x] < 0.6 else rgb('#56546a')
            if (x * 11 + y * 7) % 37 == 0:
                g[y, x] = rgb('#3e3c4c')
    mid = (y0 + y1) // 2
    for x in range(0, w, 26):
        g[mid - 1:mid + 2, x:x + 14] = rgb('#f4e4a0')
    if crossing is not None:
        for x in range(crossing - 32, crossing + 32, 10):
            g[y0 + 3:mid - 4, x:x + 6] = rgb('#eeeef4'); g[mid + 5:y1 - 3, x:x + 6] = rgb('#eeeef4')
    g[y0:y0 + 2, :] = rgb('#8e887c'); g[y1 - 2:y1, :] = rgb('#b8b2a4')


def stone(g, y0, y1):
    """The pale paving of a square or a market street."""
    for y in range(y0, y1):
        for x in range(g.shape[1]):
            g[y, x] = rgb('#dcd6c8') if (x // 12 + y // 6) % 2 else rgb('#ebe6d8')
            if x % 12 == 0 or y % 6 == 0:
                g[y, x] = rgb('#c8c0ae')


def cobble(g, y0, y1):
    """The village's street: small dark stones."""
    n = noise(g.shape[1], y1 - y0, 6, y0 + 3)
    for y in range(y0, y1):
        for x in range(g.shape[1]):
            xx = x + (5 if (y // 5) % 2 else 0)
            g[y, x] = rgb('#9a8e86') if n[y - y0, x] < 0.5 else rgb('#a89c92')
            if xx % 10 == 0 or y % 5 == 0:
                g[y, x] = rgb('#786c68')
            elif xx % 10 == 1 and y % 5 == 1:
                g[y, x] = rgb('#beb2a6')


def stairs(g, y0, y1, x0=0, x1=None):
    """A flight of steps down toward the viewer: each tread lit, each riser in shade."""
    x1 = g.shape[1] if x1 is None else x1
    for y in range(y0, y1):
        s = (y - y0) % 10
        g[y, x0:x1] = rgb('#d8ccb8') if s < 6 else (rgb('#f0e6d2') if s == 6 else rgb('#8a7c70'))
    g[y0:y1, x0:x0 + 2] = rgb('#6a5e58'); g[y0:y1, x1 - 2:x1] = rgb('#6a5e58')


def deck(g, y0, y1):
    """High ground: the planks the 2007 game wrote SALVO on."""
    for y in range(y0, y1):
        for x in range(g.shape[1]):
            g[y, x] = rgb('#c89a5c') if (x // 40 + (y - y0) // 10) % 2 else rgb('#b88a4c')
            if (y - y0) % 10 == 0:
                g[y, x] = rgb('#7a5a2e')
    g[y0:y0 + 3, :] = rgb('#5a3e1c')
    g[y0 - 3:y0, :] = g[y0 - 3:y0, :] * 0.8


def pier(g, y0, y1):
    """The fishermen's deck between the beach and the village: old grey planks laid the way he runs, and a post at each corner."""
    for y in range(y0, y1):
        for x in range(g.shape[1]):
            k = x // 12
            g[y, x] = rgb('#a89a80') if (k + (y - y0) // 46) % 2 else rgb('#9a8c72')
            if x % 12 == 0:
                g[y, x] = rgb('#5e5444')
            elif x % 12 == 1:
                g[y, x] = rgb('#bcae92')
            if (y - y0 + k * 17) % 46 == 0:
                g[y, x] = rgb('#6e6452')
            if x % 12 == 6 and (y - y0 + k * 17) % 46 in (3, 43):
                g[y, x] = rgb('#4a4236')
    g[y0:y0 + 3, :] = rgb('#4e4638')
    g[y1 - 3:y1, :] = rgb('#4e4638')
    g[y0 - 3:y0, :] = g[y0 - 3:y0, :] * 0.8
    for x in (4, g.shape[1] - 12):
        for y in (y0 - 4, y1 - 8):
            g[y:y + 10, x:x + 8] = rgb('#5a4a34'); g[y:y + 3, x:x + 8] = rgb('#8a765a'); g[y + 10:y + 12, x + 1:x + 9] = g[y + 10:y + 12, x + 1:x + 9] * 0.7


def net(g, x, y, w=34, h=22):
    """A fishing net spread to dry."""
    for j in range(h):
        for i in range(w):
            if (i + j) % 5 == 0 or (i - j) % 5 == 0:
                g[y + j, x + i] = g[y + j, x + i] * 0.45 + rgb('#2a6a5a') * 0.55
    for i in range(0, w, 8):
        g[y - 1:y + 1, x + i:x + i + 3] = rgb('#f08030')


WALLS = ['#f6d8a0', '#f4b8a8', '#a8d8e8', '#c8e6a8', '#f0e0d0', '#e8c0e0']


def house(g, x0, y0, w, h, k=0):
    """A house from this camera: its tiled roof, and the front wall under it with a door and a window."""
    x1, y1 = x0 + w, y0 + h
    X0, X1 = max(0, x0), min(g.shape[1], x1)
    wall = rgb(WALLS[k % len(WALLS)])
    for y in range(y0, y1 - 16):
        for x in range(X0, X1):
            t = (y - y0) % 5
            g[y, x] = rgb('#c8603a') if t else rgb('#8a3a22')
            if t == 1 and (x + (y // 5) * 3) % 6 < 3:
                g[y, x] = rgb('#e07a4c')
    g[y1 - 16:y1, X0:X1] = wall
    g[y1 - 16:y1 - 14, X0:X1] = rgb('#6a2a18')
    g[y1 - 2:y1, X0:X1] = wall * 0.72
    for dx, kind in ((w // 4, 'door'), (w * 2 // 3, 'win')):
        x = x0 + dx
        if not (0 <= x and x + 8 <= g.shape[1]):
            continue
        if kind == 'door':
            g[y1 - 12:y1, x:x + 7] = rgb('#3a6a8a' if k % 2 else '#7a4a2a')
        else:
            g[y1 - 12:y1 - 5, x:x + 8] = rgb('#2a3a5a'); g[y1 - 11:y1 - 9, x + 1:x + 3] = rgb('#9ac8e8')
    for x in (X0, X1 - 1):
        g[y0:y1, x] = rgb('#3a2a2a')
    g[y0, X0:X1] = rgb('#3a2a2a'); g[min(y1, g.shape[0] - 1), X0:X1] = g[min(y1, g.shape[0] - 1), X0:X1] * 0.7


def side_water(g, y0, y1, x_from, reach):
    """The sea coming down a side alley, from the left (reach > 0) or the right (reach < 0)."""
    lace = noise(g.shape[1], g.shape[0], 4, 71)
    for y in range(y0, y1):
        e = abs(reach) * (0.75 + 0.25 * math.sin((y - y0) / max(y1 - y0, 1) * math.pi)) + 3 * math.sin(y / 5.0)
        for d in range(int(e) + 5):
            x = x_from + d if reach > 0 else x_from - d
            if not 0 <= x < g.shape[1]:
                continue
            if d < e - 8:
                g[y, x] = rgb('#2cb8d8') if lace[y, x] < 0.62 else rgb('#6fdde6')
            elif d < e:
                g[y, x] = rgb('#ffffff') if lace[y, x] < 0.7 else rgb('#b4e4f0')
            else:
                g[y, x] = g[y, x] * 0.45 + rgb('#a8ecdc') * 0.55


def lighthouse():
    im = Image.new('RGBA', (34, 96), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(8, 95), (25, 95), (22, 26), (11, 26)], fill=C('#f4f0e6'), outline=INK)
    for y0, y1 in ((38, 50), (64, 76)):
        d.polygon([(10 - (y0 - 26) * 3 // 69, y0), (23 + (y0 - 26) * 3 // 69, y0), (23 + (y1 - 26) * 3 // 69, y1), (10 - (y1 - 26) * 3 // 69, y1)], fill=C('#d8342c'))
    d.line([(20, 28), (22, 94)], fill=C('#c8c0ae'))
    d.rectangle([7, 22, 26, 26], fill=C('#3a3a4a'), outline=INK)
    d.rectangle([11, 10, 22, 22], fill=C('#ffe690'), outline=INK)
    d.line([(16, 10), (16, 22)], fill=C('#b07a10'))
    d.polygon([(9, 10), (24, 10), (16, 1)], fill=C('#d8342c'), outline=INK)
    d.rectangle([13, 84, 19, 95], fill=C('#5a3e1c'))
    return im


def pothole():
    pot = Image.new('RGBA', (26, 10), (0, 0, 0, 0))
    d = ImageDraw.Draw(pot)
    d.ellipse([0, 0, 25, 9], fill=INK); d.ellipse([2, 2, 23, 8], fill=(12, 10, 20, 255)); d.arc([1, 0, 24, 8], 180, 360, fill=(120, 116, 140, 255))
    return pot


def towel(g, x, y, col='#e8409a', w=30, h=13):
    g[y:y + h, x:x + w] = rgb(col)
    for i in range(x + 4, x + w, 7):
        g[y:y + h, i:i + 2] = rgb('#ffffff')
    g[y + h:y + h + 1, x + 1:x + w + 1] = g[y + h:y + h + 1, x + 1:x + w + 1] * 0.82


def ball():
    im = Image.new('RGBA', (11, 11), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([0, 0, 10, 10], fill=C('#ffffff'), outline=INK)
    d.pieslice([0, 0, 10, 10], 200, 300, fill=C('#e2386a')); d.pieslice([0, 0, 10, 10], 20, 110, fill=C('#3a78e0'))
    d.ellipse([0, 0, 10, 10], outline=INK)
    return im


def tinted(im, mode):
    """The same picture at another hour: a colour laid over everything, as the Escape game's beach has three lights."""
    a = np.array(im.convert('RGB')).astype(float)
    if mode == 'sunset':
        a = a * np.array([1.0, 0.86, 0.80]) + np.array([24, 6, 14])
    elif mode == 'afternoon':
        a = a * np.array([1.0, 0.93, 0.84]) + np.array([10, 4, 0])
    elif mode == 'dusk':
        g = a.mean(axis=2, keepdims=True)
        a = (g + (a - g) * 0.6) * np.array([0.80, 0.70, 0.90]) + np.array([14, 6, 30])
    elif mode == 'dawn':
        g = a.mean(axis=2, keepdims=True)
        a = (g + (a - g) * 0.85) * np.array([0.98, 0.90, 0.90]) + np.array([14, 10, 22])
    elif mode == 'night':
        a = a * np.array([0.46, 0.52, 0.86]) + np.array([4, 6, 30])
    elif mode == 'rain':
        g = a.mean(axis=2, keepdims=True)
        a = (g + (a - g) * 0.6) * np.array([0.8, 0.86, 0.92])
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGB').convert('RGBA')



# ---------------------------------------------------------------- what the water leaves standing
def flooded(g, y1, t=0.0, seed=5):
    """The ground the wave has already passed, above its crest: water over the street, and nothing else changed."""
    c = {k: rgb(v) for k, v in SEA.items()}
    lace = noise(g.shape[1], g.shape[0], 5, seed + 3)
    for y in range(0, min(y1, g.shape[0])):
        for x in range(g.shape[1]):
            g[y, x] = c['deep'] if (y + int(2 * math.sin(x / 9.0 + t))) % 5 else c['dark']
            if lace[y, x] > 0.80:
                g[y, x] = c['mid']
            if (x * 7 + y * 13) % 97 == 0:
                g[y, x] = c['lip']


def wade(im, depth, seed=0):
    """A tall thing the water has reached: what is under the waterline is out of sight, and foam rings what is left."""
    w, h = im.size
    out = Image.new('RGBA', (w + 4, h), (0, 0, 0, 0))
    out.alpha_composite(im.crop((0, 0, w, h - depth)), (2, 0))
    a = np.array(out)
    row = h - depth - 1
    solid = np.where(a[max(row - 2, 0):row + 1, :, 3].max(axis=0) > 0)[0]
    for x in solid:
        for dx in (-2, -1, 0, 1, 2):
            xx = x + dx
            if 0 <= xx < w + 4:
                a[row + 1, xx] = (255, 255, 255, 255)
                if row + 2 < h and (xx + seed) % 4:
                    a[row + 2, xx] = (180, 228, 240, 255) if (xx + seed) % 3 else (255, 255, 255, 255)
        if (x + seed) % 5 == 0:
            a[row, x] = (255, 255, 255, 255)
    return Image.fromarray(a, 'RGBA')


def house_in_water(g, x0, y0, w, h, k=0, depth=9):
    """A house the wave has reached: the roof and the wall stand as they were, the water is at the door."""
    house(g, x0, y0, w, h, k)
    c = {n: rgb(v) for n, v in SEA.items()}
    x1, y1 = x0 + w, y0 + h
    X0, X1 = max(0, x0), min(g.shape[1], x1)
    for y in range(max(0, y1 - depth), min(g.shape[0], y1 + 1)):
        for x in range(X0, X1):
            g[y, x] = c['deep'] if (y + int(2 * math.sin(x / 9.0))) % 5 else c['dark']
    yy = y1 - depth
    if 0 <= yy < g.shape[0]:
        for x in range(X0, X1):
            g[yy, x] = c['foam'] if (x + k) % 5 else c['fshade']
            if yy + 1 < g.shape[0] and (x + k) % 3 == 0:
                g[yy + 1, x] = c['fshade']
    for y in range(max(0, y0 + 2), min(g.shape[0], y1 - depth)):       # foam where the water runs along its sides
        for x, step in ((x0 - 1, -1), (x1, 1)):
            if 0 <= x < g.shape[1] and (y + k * 3) % 7 < 5:
                g[y, x] = c['foam']
                if 0 <= x + step < g.shape[1] and (y + k) % 7 < 2:
                    g[y, x + step] = c['fshade']


def followers(S, pts):
    for who, i, x, y in pts:
        S.who(who, i, x, y)


def flood_village():
    """The wave in the village: the streets are under water, the houses stand in it with their roofs dry."""
    O = 60                                   # room above and below the view, so that houses can run off it
    g = np.zeros((V + 160, V, 3))
    cobble(g, 0, V + 160)
    top = 46
    flooded(g, O + top + 2, 0.7)
    wave(g, O + top, 76, 0.7, seed=6, ground='stone')
    rows = [(-52, 0), (32, 1), (116, 2), (200, 3)]
    for y, k in rows:
        (house_in_water if y + 80 < top + 74 else house)(g, -6, O + y, 74, 80, k)
        (house_in_water if y + 94 < top + 74 else house)(g, 172, O + y + 14, 74, 80, k + 3)
    g = g[O:O + V].copy()
    S = Screen(g)
    S.top(prop('colchao'), 100, 16)
    S.top(tilt(prop('bodyboard'), 14), 132, 78)
    S.stand(wade(atlas('objects')['plant'], 5), 150, 32)
    followers(S, [('turista', 1, 104, 142), ('menina', 5, 132, 164)])
    S.who('panic', 2, 116, 198)
    coins(S, [(120, 226), (122, 240)])
    im = S.image()
    return im


def flood_seafront():
    """The wave over the promenade: the kiosks, the palm and the lifeguard post stand in the water as it goes by."""
    g = sand(23, V, V + 40)
    promenade(g, 0, 132)
    cycle_lane(g, 132, 150)
    road(g, 150, V + 30, crossing=120)
    top = 54
    flooded(g, top + 2, 0.3)
    wave(g, top, 76, 0.3, seed=9, ground='stone')
    g = g[:V].copy()
    S = Screen(g)
    S.stand(wade(prop('kiosk-coco'), 7, 1), 58, 50)
    S.stand(wade(prop('posto'), 12, 2), 204, 62)
    S.stand(wade(prop('coqueiro'), 8, 3), 132, 92)
    S.top(tilt(prop('parasol-yellow'), 24), 16, 70)
    S.top(prop('isopor'), 170, 84)
    S.top(prop('colchao'), 84, 78)
    followers(S, [('banhista', 3, 150, 146), ('turista', 6, 128, 168), ('menina', 2, 140, 190)])
    S.who('panic', 5, 112, 212)
    S.stand(atlas('vehicles-dawn')['kombi:green'], 40, 226, shadow=(38, 5))
    im = S.image()
    return im


# ---------------------------------------------------------------- people
def someone(who, kind='idle', i=0):
    """One of the people before he gets to them: standing about, on the phone or asleep."""
    if kind == 'sleep':
        pose = dict(td_anims.asleep(i), **td_anims.PEOPLE[who])
    elif kind == 'selfie':
        pose = dict(td_anims.idle(0), **td_anims.PEOPLE[who], heading=-30, look=20, near_arm=[(0.2, 23, 5.9), (4.5, 24.0, 9.0), (8.0, 29.5, 7.0)])
    elif kind == 'cheer':
        pose = td_anims.person(who, [2, 3, 2][i % 3], move=td_anims.celebrate)
    elif kind == 'copy-jump':
        pose = td_anims.person(who, i, move=td_anims.jump)
    elif kind == 'copy-flip':
        pose = td_anims.person(who, i, move=td_anims.flip)
    else:
        pose = dict(td_anims.idle(i), **td_anims.PEOPLE[who])
    return frame('%s-%s' % (who, kind), i, pose=pose)


def dog(name):
    """Caramelo, cut to what there is of him, his near paws on the bottom edge."""
    from mock_tsunami import FRAMES
    im = caramelo.frames(FRAMES)[name]
    return im.crop(im.getbbox())


def place(S, im, x, y, lift=0):
    shade(S.a, x, y - 1, 9 - min(lift, 12) / 4, 3.5 - min(lift, 12) / 8)
    S.things.append((y, im, int(round(x - 36)), int(round(y - topdown.FEET_ROW - lift))))


def mark(im, x, y):
    """The sign over somebody who can be woken."""
    label(im, x, y, '!', '#ffe690', 'arcade')


# ---------------------------------------------------------------- buttons, drawn small
def key(kind, hold=False):
    im = Image.new('RGBA', (15, 13), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, 12, 12], radius=3, fill=INK)
    d.rounded_rectangle([1, 1, 11, 11], radius=2, fill=C(BTN[kind]))
    d.line([2, 2, 10, 2], fill=(255, 255, 255, 120))
    ink = (20, 14, 40, 255)
    if kind == 'L':
        d.line([7, 3, 4, 6], fill=ink); d.line([4, 6, 7, 9], fill=ink); d.line([8, 3, 5, 6], fill=ink); d.line([5, 6, 8, 9], fill=ink)
    elif kind == 'R':
        d.line([5, 3, 8, 6], fill=ink); d.line([8, 6, 5, 9], fill=ink); d.line([4, 3, 7, 6], fill=ink); d.line([7, 6, 4, 9], fill=ink)
    else:
        d.line([3, 7, 6, 4], fill=ink); d.line([6, 4, 9, 7], fill=ink); d.line([3, 8, 6, 5], fill=ink); d.line([6, 5, 9, 8], fill=ink)
    if hold:
        d.rectangle([3, 14 - 3, 9, 14 - 3], fill=(0, 0, 0, 0))
    return im


def keys(im, x, y, seq):
    """A row of presses: 'L', 'J', 'R', lower case for held, '+' between a move and the next."""
    for ch in seq:
        if ch == '+':
            d = ImageDraw.Draw(im)
            d.rectangle([x, y + 5, x + 8, y + 9], fill=INK)
            d.rectangle([x + 2, y + 3, x + 6, y + 11], fill=INK)
            d.rectangle([x + 1, y + 6, x + 7, y + 8], fill=(255, 255, 255, 255))
            d.rectangle([x + 3, y + 4, x + 5, y + 10], fill=(255, 255, 255, 255))
            x += 11
            continue
        if ch == '/':
            text(im, x, y + 3, 'or', (255, 255, 255, 255), 'tiny', shadow=INK)
            x += 12
            continue
        k = key(ch.upper())
        im.alpha_composite(k, (x, y))
        if ch.islower():
            ImageDraw.Draw(im).rectangle([x + 1, y + 14, x + 11, y + 15], fill=(255, 255, 255, 255), outline=None)
        x += 15
    return x


# ---------------------------------------------------------------- the moves
MOVES = [
    ('CARVE', 'l/r', 'Hold a side. He leans into the turn.', [('run-ll', 0), ('run-ll', 2), ('run-l', 4), ('run', 6), ('run-r', 0), ('run-rr', 2), ('run-rr', 4)]),
    ('SPIN', 'LL/RR', 'Two presses of a side: a fast sidestep. Dodges what moves.', [('spin-l', i) for i in range(7)]),
    ('HOP', 'J', 'A press of Jump. Over what is low.', [('jump', i) for i in range(6)]),
    ('FLIP', 'JJ', 'Jump again in the air: higher, longer, and it pays.', [('flip', i) for i in range(8)][:7]),
    ('LONG LEAP', 'LL+J', 'Jump at the end of a spin: all the way across.', [('spin-l', 1), ('spin-l', 2), ('spin-l', 3), ('leap-l', 0), ('leap-l', 0), ('leap-l', 1), ('jump', 4)]),
    ('WAKE UP', '', 'Run past close. They join the line.', [('run-r', 0), ('tap-r', 0), ('tap-r', 1), ('run-r', 4), ('tap-l', 0), ('tap-l', 1), ('run-l', 2)]),
]
ARC = [0, 5, 10, 13, 13, 10, 5, 0]


def moves():
    """The moves on one card: the presses, what it is for, and its frames."""
    cw, rh, left = 54, 82, 4
    w, h = left + 7 * cw + 6, len(MOVES) * rh + 4
    im = Image.fromarray(np.clip(sand(41, w, h), 0, 255).astype(np.uint8), 'RGB').convert('RGBA')
    for j, (name, seq, words, frames) in enumerate(MOVES):
        y = 2 + j * rh
        for i, (nm, k) in enumerate(frames):
            f = frame(nm, k).crop((9, 6, 63, 68))
            lift = ARC[min(i + (0 if name == 'FLIP' else 1), 7)] if name in ('FLIP',) else 0
            cx, cy = left + i * cw + 27, y + 68
            shade_im(im, cx, cy, 8 - lift / 4, 3 - lift / 8)
            im.alpha_composite(f, (left + i * cw, y + 9 - (lift // 3 if name == 'FLIP' else 0)))
        label(im, left + 2, y + 1, name, '#ffe690', 'arcade', center=False)
        x = keys(im, left + 4 + text_width(name, 'arcade') + 6, y - 1, seq) if seq else left + 4 + text_width(name, 'arcade') + 6
        label(im, left + 2, y + rh - 9, words, '#ffffff', 'tiny', center=False)
    return im


def shade_im(im, cx, cy, rx, ry):
    a = np.array(im.convert('RGB')).astype(float)
    shade(a, cx, cy, rx, ry)
    im.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGB'))


def moves_gif():
    """The spin, the flip and the long leap, moving."""
    seqs = [('SPIN', [('spin-l', i) for i in range(8)], [(-4 * i, 0) for i in range(8)]),
            ('FLIP', [('flip', i) for i in range(8)] + [('jump', 4), ('jump', 5)], [(0, 3 * a) for a in ARC] + [(0, 0), (0, 0)]),
            ('LONG LEAP', [('spin-r', 1), ('spin-r', 2), ('spin-r', 3), ('leap-r', 0), ('leap-r', 0), ('leap-r', 0), ('leap-r', 1), ('jump', 4), ('jump', 5), ('run-r', 0)],
             [(2, 0), (6, 0), (10, 2), (18, 12), (28, 18), (38, 14), (46, 6), (50, 0), (50, 0), (50, 0)])]
    base = np.clip(sand(44, 3 * 96, 110), 0, 255)
    out = []
    for k in range(20):
        a = base.copy()
        layers = []
        for j, (name, fr, off) in enumerate(seqs):
            i = k % len(fr) if name != 'SPIN' else k % 8
            if name != 'SPIN' and k >= len(fr):
                i = k - len(fr)
            i = min(i, len(fr) - 1)
            dx, lift = off[i]
            cx = j * 96 + (62 if name == 'SPIN' else 48 if name == 'FLIP' else 22) + dx
            shade(a, cx, 91, 9 - lift / 5, 3.5 - lift / 10)
            layers.append((frame(*fr[i]), cx - 36, 92 - topdown.FEET_ROW - lift))
        im = Image.fromarray(a.astype(np.uint8), 'RGB').convert('RGBA')
        for f, x, y in layers:
            paste_clipped(im, f, int(x), int(y))
        for j, (name, _, _) in enumerate(seqs):
            label(im, j * 96 + 48, 4, name, '#ffe690', 'arcade')
        keys(im, 34, 96, 'LL'); keys(im, 96 + 34, 96, 'JJ'); keys(im, 192 + 22, 96, 'RR+J')
        out.append(im.convert('RGB').resize((im.width * 3, im.height * 3), Image.NEAREST))
    return out


# ---------------------------------------------------------------- levels, written down a strip
def salvo(S, y, what='posto'):
    """The end of a level: high ground with SALVO on it."""
    deck(S.a, y, S.a.shape[0])
    if what == 'posto':
        S.stand(prop('posto'), 204, y + 70)
    elif what == 'farol':
        S.stand(lighthouse(), 206, y + 84)
    else:
        S.stand(prop('coqueiro'), 214, y + 96)
    S.stand(atlas('objects')['flag-pair'], 30, y + 60)


def finish_words(im, y):
    for i, ch in enumerate('SALVO'):
        label(im, 78 + i * 20, y + 28, ch, '#fff6d2', 'arcade')


def level_1():
    L = 1440
    g = sand(3, V, L)
    shells(g, 5, 30, (0, 110, V, L - 260))
    towel(g, 156, 352, '#e8409a')
    towel(g, 20, 1010, '#3a78e0')
    footprints(g, [(120, 96), (120, 150)])
    promenade(g, 1190, 1300)
    wave(g, 0, 76, 0.0)
    S = Screen(g)
    S.who('run', 2, 120, 156)
    coins(S, [(120, 210), (120, 228), (120, 246), (116, 264), (108, 280)])
    S.stand(prop('parasol-red'), 60, 350, shadow=(20, 5))
    place(S, someone('banhista', 'sleep'), 172, 372)
    S.stand(prop('castle-big'), 118, 520, shadow=(18, 4))
    coins(S, [(160, 470), (172, 488), (176, 508), (170, 528)])
    S.stand(prop('parasol-blue'), 52, 660, shadow=(20, 5))
    S.stand(prop('parasol-yellow'), 192, 664, shadow=(20, 5))
    S.stand(prop('chair-green'), 30, 676, shadow=(9, 2))
    coins(S, [(122, 610), (122, 628), (122, 646), (122, 664), (122, 682)])
    place(S, someone('turista', 'selfie'), 52, 800)
    S.stand(crate('wood'), 160, 900, shadow=(12, 3))
    S.stand(crate('wood'), 184, 904, shadow=(12, 3))
    S.stand(prop('lounger'), 42, 1030, shadow=(20, 3))
    S.stand(prop('isopor'), 84, 1034, shadow=(9, 2))
    S.stand(pickup('hibiscus'), 26, 1120, shadow=(6, 2), lift=3)
    coins(S, [(150, 1050), (150, 1068), (150, 1086), (146, 1104)])
    S.stand(prop('kiosk-coco'), 56, 1262, shadow=(40, 5))
    S.stand(prop('coqueiro'), 208, 1280)
    S.stand(prop('table-yellow'), 150, 1270, shadow=(24, 4))
    salvo(S, 1300)
    im = S.image()
    label(im, 196, 352, 'Z', '#ffffff', 'arcade'); label(im, 206, 342, 'z', '#ffffff', 'tiny')
    mark(im, 53, 746)
    finish_words(im, 1300)
    notes = [(40, 'The wave, 20 m behind'), (156, 'START at the water, as every level does'), (372, 'WAKE: asleep on a towel'), (520, 'STEER round the castle'), (660, 'A GAP: the easy line is the middle'),
             (800, 'WAKE: the tourist, a detour to the left'), (900, 'CRATES: jump on one to open it'), (1110, 'HIBISCUS: off the easy line'),
             (1245, 'THE SEAFRONT: the promenade and its kiosk are where this level ends'), (1340, 'SALVO: everybody he brought is counted')]
    return im, notes, ('LEVEL 1', 'TO THE SEAFRONT, MORNING', '24 seconds, 2 people, no surge')


def level_6():
    L = 1920
    g = sand(9, V, L)
    shells(g, 9, 18, (0, 110, V, 700))
    towel(g, 30, 566, '#34b860')
    cycle_lane(g, 908, 928)
    road(g, 928, 1136, crossing=120)
    stone(g, 1136, 1780)
    wave(g, 0, 76, 0.5, seed=4)
    S = Screen(g)
    veh = atlas('vehicles-dawn')
    S.who('run-l', 2, 130, 156)
    S.stand(prop('parasol-brasil'), 60, 260, shadow=(20, 5))
    place(S, someone('menina', 'idle'), 190, 300)
    coins(S, [(120, 320), (118, 340), (118, 360), (120, 380)])
    for i, x in enumerate((64, 92, 120, 148, 176)):
        S.stand(prop('crab-%d' % (i % 2)), x, 452 + (i % 2) * 3, shadow=(8, 2))
    coins(S, [(120, 480), (116, 500), (108, 520)])
    place(S, someone('turista', 'selfie'), 66, 590)
    S.stand(prop('parasol-orange'), 176, 610, shadow=(20, 5))
    S.stand(prop('chair-blue'), 204, 622, shadow=(9, 2))
    S.stand(prop('parasol-aqua'), 112, 716, shadow=(20, 5))
    S.stand(bubble(icon_board(), '#7ae3d4'), 190, 730, shadow=(8, 2), lift=5)
    S.stand(crate('wood'), 40, 740, shadow=(12, 3)); S.stand(crate('green'), 64, 744, shadow=(12, 3))
    S.stand(prop('cart-0'), 196, 880, shadow=(18, 4))
    S.stand(prop('coqueiro'), 30, 900)
    S.stand(veh['kombi:green'], 58, 1016, shadow=(38, 5))
    S.stand(veh['motoboy:red'], 206, 1022, shadow=(18, 3))
    S.stand(pothole(), 120, 1046)
    S.stand(veh['fusca:yellow'].transpose(Image.FLIP_LEFT_RIGHT), 186, 1120, shadow=(34, 4))
    S.stand(veh['hatch:red'].transpose(Image.FLIP_LEFT_RIGHT), 40, 1116, shadow=(34, 4))
    for i, (x, y, nm) in enumerate([(44, 1220, 'barraca-acai'), (196, 1310, 'barraca-milho'), (44, 1400, 'barraca-tapioca'), (196, 1490, 'barraca-acai'), (44, 1580, 'barraca-milho')]):
        S.stand(prop(nm), x, y, shadow=(28, 5))
        S.stand(crate('wood'), 240 - x + (30 if x < 120 else -30), y - 18, shadow=(12, 3))
    place(S, someone('banhista', 'idle'), 150, 1420)
    coins(S, [(150, 1200), (164, 1218), (170, 1238), (160, 1258), (140, 1276), (110, 1292), (84, 1308), (70, 1328), (70, 1348), (84, 1366)])
    b = ball()
    for x, y in ((120, 1520), (150, 1532), (96, 1548), (170, 1560)):
        S.stand(b, x, y, shadow=(4, 1.5))
    S.stand(atlas('objects')['feira-sign'], 120, 1170)
    salvo(S, 1780, 'praca')
    im = S.image()
    mark(im, 190, 246); mark(im, 67, 536); mark(im, 150, 1366)
    finish_words(im, 1780)
    notes = [(156, 'START at the water'), (300, 'WAKE'), (452, 'CRABS: hop the row, or flip it for points'), (590, 'WAKE: a detour to the left'),
             (724, 'THE SURFBOARD, on the far side of a parasol'), (864, 'THE VENDOR joins with his cart'), (918, 'CYCLE LANE: where the sand ends, bikes cross both ways'),
             (1030, 'THE AVENUE: two lanes, each with its own speed, and a pothole to hop'),
             (1300, 'THE STREET MARKET, where this level ends: a slalom of stalls, a crate on the other side of each'), (1540, 'ORANGES rolling down the street: spin through them'), (1820, 'SALVO')]
    return im, notes, ('LEVEL 6', 'TO THE STREET MARKET, MIDDAY', '32 seconds, 4 people, 1 surge')


def level_10():
    L = 2160
    g = sand(15, V, L)
    shells(g, 11, 18, (0, 110, V, 720))
    towel(g, 150, 372, '#f4c020')
    pier(g, 850, 1000)
    net(g, 150, 880); net(g, 30, 950, 30, 20)
    cobble(g, 1000, L)
    # the alley, between two rows of houses
    for i, y in enumerate(range(1014, 1254, 84)):
        house(g, -6, y, 70, 80, i); house(g, 172, y + 14, 74, 80, i + 3)
    # a fork round a row of houses in the middle
    for i, y in enumerate(range(1294, 1544, 84)):
        house(g, 86, y, 62, 80, i + 2)
        house(g, -30, y + 12, 44, 76, i); house(g, 222, y + 24, 40, 76, i + 5)
    # a small square
    stone(g, 1580, 1700)
    # the side alley the sea comes down
    for i, y in enumerate((1706, 1880)):
        house(g, -6, y, 84, 88, i + 3); house(g, 160, y + 6, 86, 82, i)
    side_water(g, 1798, 1876, 0, 130)
    stairs(g, 1972, 2020)
    wave(g, 0, 76, 0.9, seed=8)
    S = Screen(g)
    obj = atlas('objects')
    S.who('run', 4, 120, 150)
    coins(S, [(120, 210), (120, 230), (120, 250), (120, 270)])
    S.stand(prop('parasol-yellow'), 70, 330, shadow=(20, 5))
    place(S, someone('banhista', 'sleep'), 166, 392)
    b = ball()
    S.stand(b, 110, 596, shadow=(4, 1.5))
    place(S, someone('menina', 'idle'), 66, 606)
    place(S, someone('turista', 'idle'), 182, 626)
    S.stand(prop('castle'), 30, 500, shadow=(10, 3))
    S.stand(prop('pipa-0'), 190, 500)
    for x, y, kind in ((60, 760, 'wood'), (104, 772, 'blue'), (150, 760, 'wood'), (194, 772, 'wood')):
        S.stand(crate(kind), x, y, shadow=(12, 3))
    coins(S, [(126, 690), (126, 708), (128, 800), (128, 818)])
    S.stand(prop('canoa'), 60, 916, shadow=(36, 4))
    S.stand(prop('canoa', flip=True), 184, 976, shadow=(36, 4))
    S.stand(prop('crates-3'), 214, 900, shadow=(10, 3))
    S.stand(prop('bucket'), 110, 890, shadow=(7, 2))
    coins(S, [(130, 920), (126, 940), (118, 958), (112, 976)])
    S.stand(dog('caramelo-sit-0'), 112, 1080, shadow=(9, 2))
    S.stand(prop('varal'), 122, 1206)
    S.stand(obj['plant'], 84, 1154, shadow=(6, 2)); S.stand(obj['plant'], 160, 1114, shadow=(6, 2))
    coins(S, [(120, 1034), (120, 1054), (122, 1244), (122, 1264)])
    # left of the fork: short and nasty; right: long and safe
    S.stand(crate('red'), 40, 1344, shadow=(12, 3)); S.stand(crate('wood'), 62, 1414, shadow=(12, 3)); S.stand(crate('wood'), 36, 1484, shadow=(12, 3))
    S.stand(pickup('hibiscus'), 50, 1524, shadow=(6, 2), lift=3)
    coins(S, [(186, 1324), (186, 1354), (186, 1384), (186, 1494), (186, 1524)])
    place(S, someone('menina', 'selfie'), 190, 1454)
    S.stand(prop('table-red'), 192, 1660, shadow=(24, 4))
    S.stand(dog('caramelo-sit-1'), 60, 1650, shadow=(9, 2))
    coins(S, [(124, 1610), (124, 1634), (124, 1658)])
    S.stand(prop('placa-mare'), 112, 1796)
    S.stand(bubble(icon_picole(), '#7ae3d4'), 126, 1930, shadow=(8, 2), lift=5)
    salvo(S, 2020, 'farol')
    im = S.image()
    label(im, 190, 372, 'Z', '#ffffff', 'arcade')
    mark(im, 66, 552); mark(im, 182, 572); mark(im, 191, 1400)
    finish_words(im, 2020)
    notes = [(150, 'START at the water'), (392, 'WAKE: asleep on a towel'), (610, 'A FOOTBALL GAME to spin through, 2 people'), (766, 'CRATES in a row: land on one'),
             (925, 'THE FISHING DECK: old planks, nets and canoes, and straight into the village'), (1080, 'THE VILLAGE, where this level ends: an alley too narrow to carve in, and Caramelo'),
             (1206, 'A CLOTHES LINE: the flip clears it'), (1424, 'A FORK: left is short with crates and a hibiscus, right is long and safe'), (1640, 'A SQUARE: room to breathe'),
             (1836, 'WATER FROM THE SIDE: a sign, a trickle, then the alley floods'), (1996, 'STEPS'), (2070, 'SALVO: the lighthouse')]
    return im, notes, ('LEVEL 10', 'TO THE VILLAGE, MIDDAY', '36 seconds, 5 people, 2 surges')


def maps():
    """Three levels at game size, side by side, with the screen marked beside the first."""
    lv = [level_1(), level_6(), level_10()]
    lv[1] = (lv[1][0], lv[1][1], lv[1][2])
    col, pad, top = V + 150, 34, 46
    H = max(im.height for im, _, _ in lv) + top + 10
    out = Image.new('RGBA', (pad + len(lv) * col, H), (30, 24, 52, 255))
    d = ImageDraw.Draw(out)
    for k, (im, notes, (name, where, facts)) in enumerate(lv):
        x = pad + k * col
        text(out, x, 6, name, C('#ffd83c'), 'arcade')
        text(out, x, 18, where, (255, 255, 255, 255), 'arcade')
        text(out, x, 32, facts, (190, 184, 230, 255), 'tiny')
        out.alpha_composite(im, (x, top))
        d.rectangle([x - 1, top - 1, x + V, top + im.height], outline=(122, 108, 214, 255))
        for n in range(0, im.height // V + 1):          # one tick a screen
            yy = top + n * V
            if yy <= top + im.height:
                d.line([x - 7, yy, x - 2, yy], fill=(122, 108, 214, 255))
                if n * V < im.height:
                    text(out, x - 8 - text_width(str(n + 1), 'tiny'), yy + V // 2 - 3, str(n + 1), (150, 140, 220, 255), 'tiny')
        for y, words in notes:
            yy = top + y
            d.line([x + V + 2, yy, x + V + 9, yy], fill=C('#ffd83c'))
            lines, cur = [], ''
            for wd in words.split(' '):
                if text_width((cur + ' ' + wd).strip(), 'tiny') > 126:
                    lines.append(cur); cur = wd
                else:
                    cur = (cur + ' ' + wd).strip()
            lines.append(cur)
            for i, ln in enumerate(lines):
                text(out, x + V + 12, yy - 3 + i * 8, ln, (255, 255, 255, 255) if i == 0 else (210, 206, 236, 255), 'tiny')
    text(out, 2, top - 12, 'screen', (150, 140, 220, 255), 'tiny')
    return out


SHORT = {1: ['THE WAVE', 'START', 'WAKE', 'STEER', 'A GAP', 'WAKE', 'CRATES', 'HIBISCUS', 'SEAFRONT', 'SALVO'],
         6: ['START', 'WAKE', 'CRABS', 'WAKE', 'SURFBOARD', 'VENDOR', 'CYCLE LANE', 'AVENUE', 'MARKET', 'ORANGES', 'SALVO'],
         10: ['START', 'WAKE', 'FOOTBALL', 'CRATES', 'THE DECK', 'VILLAGE', 'CLOTHES', 'A FORK', 'SQUARE', 'SIDE WATER', 'STEPS', 'LIGHTHOUSE']}


def single(n):
    """One level by itself, for a narrow screen: the strip, a tick a screen on its left, a word for each thing on its right."""
    im, notes, (name, where, facts) = {1: level_1, 6: level_6, 10: level_10}[n]()
    gut, top = 22, 44
    out = Image.new('RGBA', (gut + V + 100, im.height + top + 8), (30, 24, 52, 255))
    d = ImageDraw.Draw(out)
    text(out, gut, 6, name, C('#ffd83c'), 'arcade')
    text(out, gut, 18, where, (255, 255, 255, 255), 'arcade')
    text(out, gut, 32, facts, (190, 184, 230, 255), 'tiny')
    out.alpha_composite(im, (gut, top))
    d.rectangle([gut - 1, top - 1, gut + V, top + im.height], outline=(122, 108, 214, 255))
    for k in range(0, im.height // V + 1):
        yy = top + k * V
        d.line([gut - 8, yy, gut - 2, yy], fill=(122, 108, 214, 255))
        if k * V < im.height:
            text(out, gut - 10 - text_width(str(k + 1), 'arcade'), yy + V // 2 - 4, str(k + 1), (150, 140, 220, 255), 'arcade')
    for (y, _), word in zip(notes, SHORT[n]):
        yy = top + y
        d.line([gut + V + 2, yy, gut + V + 8, yy], fill=C('#ffd83c'))
        text(out, gut + V + 12, yy - 4, word, (255, 255, 255, 255), 'arcade')
    return out


# ---------------------------------------------------------------- screens
TIMES = [('MORNING', '#7ad0f0', '#fdefbf'), ('MIDDAY', '#3aa8e8', '#fff6d2'), ('AFTERNOON', '#f0a850', '#f8d898'), ('SUNSET', '#e86a78', '#f0b890')]
PLACES = [('TO THE SEAFRONT', 'ORLA'), ('TO THE STREET', 'RUA'), ('TO THE VILLAGE', 'VILA')]


def tile(n, state, flowers):
    """One level on the board: its number, its hour in its colours, and the hibiscus it has given."""
    sky, ground = TIMES[(n - 1) % 4][1:]
    if n == 12:
        sky, ground = '#1c2a6a', '#5a5a8a'
    im = Image.new('RGBA', (46, 44), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, 45, 43], radius=4, fill=INK)
    d.rounded_rectangle([1, 1, 44, 42], radius=3, fill=C(sky))
    d.rectangle([2, 22, 43, 41], fill=C(ground))
    for x in range(2, 44):                      # a little wave along the top of each
        yy = 7 + int(round(1.5 * math.sin(x / 3.0 + n)))
        d.line([x, 2, x, yy], fill=C('#2cb8d8')); d.point((x, yy + 1), fill=(255, 255, 255, 255))
    if state == 'locked':
        a = np.array(im).astype(float)
        g = a[..., :3].mean(axis=2, keepdims=True)
        a[..., :3] = g * 0.5 + 30
        im = Image.fromarray(a.astype(np.uint8), 'RGBA')
        text(im, 23, 18, str(n), (150, 146, 170, 255), 'arcade', center=True)
        return im
    if state == 'here':
        label(im, 23, 30, str(n), '#ffffff', 'arcade')
        d.rounded_rectangle([0, 0, 45, 43], radius=4, outline=C('#ffd83c'), width=2)
        return im
    label(im, 23, 14, str(n), '#ffffff', 'arcade')
    hib = pickup('hibiscus').resize((9, 9), Image.NEAREST)
    for i in range(3):
        if i < flowers:
            im.alpha_composite(hib, (8 + i * 11, 30))
        else:
            d.ellipse([10 + i * 11, 32, 14 + i * 11, 36], fill=(0, 0, 0, 70))
    if state == 'here':
        d.rounded_rectangle([0, 0, 45, 43], radius=4, outline=C('#ffd83c'), width=2)
    return im


def grid():
    """The board between levels: twelve of them, three places at four hours, and where he has got to."""
    im = Image.new('RGBA', (V, V), (24, 14, 56, 255))
    g = np.clip(sand(51), 0, 255)
    wave(g, 0, 60, 0.3, seed=3)
    im = Image.fromarray(g.astype(np.uint8), 'RGB').convert('RGBA')
    veil = Image.new('RGBA', (V, V), (24, 14, 56, 150))
    im.alpha_composite(veil)
    label(im, 120, 8, 'TWELVE LEVELS', '#ffd83c', 'arcade')
    done = {1: 3, 2: 2, 3: 3, 4: 1, 5: 2}
    for r, (place_, _) in enumerate(PLACES):
        y = 26 + r * 64
        label(im, 8, y, place_ if r < 2 else 'TO THE VILLAGE AND THE LIGHTHOUSE', '#ffffff', 'tiny', center=False)
        for c in range(4):
            n = r * 4 + c + 1
            state = 'done' if n in done else 'here' if n == 6 else 'locked'
            im.alpha_composite(tile(n, state, done.get(n, 0)), (10 + c * 56, y + 10))
    f = frame('run', 2).crop((14, 10, 58, 68))
    paste_clipped(im, f, 10 + 1 * 56 + 1, 26 + 64 + 10 - 36)
    bar = Image.new('RGBA', (V, 14), (16, 10, 36, 235))
    d = ImageDraw.Draw(bar)
    d.rectangle([70, 3, 77, 10], fill=C(BTN['J']))
    text(bar, 84, 4, 'PLAY LEVEL 6', (255, 255, 255, 255), 'tiny')
    im.alpha_composite(bar, (0, V - 14))
    return im


def card():
    """What a level opens with: its number, where and when, and the one new thing in it."""
    g = sand(3)
    shells(g, 5, 8, (0, 110, V, V))
    wave(g, 0, 76, 0.2)
    S = Screen(g)
    S.stand(prop('parasol-red'), 52, 214, shadow=(20, 5))
    S.stand(prop('lounger'), 196, 222, shadow=(20, 3))
    S.who('idle', 0, 120, 150)
    im = tinted(S.image(), 'sunset')
    band = Image.new('RGBA', (V, 96), (24, 14, 56, 226))
    d = ImageDraw.Draw(band)
    d.line([0, 0, V, 0], fill=(122, 108, 214, 255)); d.line([0, 95, V, 95], fill=(122, 108, 214, 255))
    text(band, 120, 10, 'LEVEL 4', C('#ffd83c'), 'arcade', shadow=INK, center=True, scale=2)
    text(band, 120, 34, 'TO THE SEAFRONT, SUNSET', (255, 255, 255, 255), 'arcade', center=True)
    text(band, 22, 54, 'NEW', C('#7ae3d4'), 'arcade')
    x = keys(band, 60, 50, 'JJ')
    text(band, x + 6, 54, 'FRONT FLIP', (255, 255, 255, 255), 'arcade')
    hib = pickup('hibiscus').resize((9, 9), Image.NEAREST)
    for i, (n, s) in enumerate(((1, '2 PEOPLE'), (2, '4 PEOPLE'), (3, 'EVERYBODY: 6'))):
        x0 = [14, 86, 150][i]
        for k in range(n):
            band.alpha_composite(hib, (x0 + k * 8, 74))
        text(band, x0 + n * 8 + 4, 76, s, (210, 206, 236, 255), 'tiny')
    im.alpha_composite(band, (0, 150))
    return im


def trick():
    """A flip over a line of crabs at sunset, and the line behind him doing what he did a beat ago."""
    g = sand(13)
    shells(g, 7, 6, (0, 150, V, V))
    footprints(g, [(52, 74), (70, 96), (92, 120), (124, 150)])
    towel(g, 22, 196, '#3a78e0')
    wave(g, 0, 76, 1.4)
    S = Screen(g)
    S.top(tilt(prop('parasol-pink'), -22), 128, 14)
    S.top(prop('bodyboard'), 190, 52)
    S.who('turista', 3, 58, 84)
    S.who('banhista', 6, 76, 106)
    place(S, someone('menina', 'copy-jump', 0), 98, 128)
    S.who('flip', 6, 138, 172, lift=26)
    for i, x in enumerate((82, 110, 138, 166, 194)):
        S.stand(prop('crab-%d' % (i % 2)), x, 176 + (i % 2) * 3, shadow=(8, 2))
    S.stand(prop('parasol-yellow'), 204, 232, shadow=(20, 5))
    S.stand(crate('blue'), 100, 232, shadow=(12, 3))
    place(S, someone('banhista', 'sleep'), 38, 214)
    coins(S, [(140, 204), (142, 220), (146, 236)])
    im = tinted(S.image(), 'sunset')
    label(im, 196, 104, 'FLIP!', '#ffe690', 'arcade')
    label(im, 196, 116, '+500 x3', '#ffffff')
    label(im, 62, 178, 'Z', '#ffffff', 'arcade')
    return im


def tally():
    """The end of a level: on the planks, the line beside him, the count."""
    g = sand(17)
    wave(g, -46, 76, 2.0)
    deck(g, 96, V)
    S = Screen(g)
    S.stand(prop('posto'), 208, 176)
    S.stand(atlas('objects')['flag-pair'], 26, 150)
    S.who('celebrate', 2, 120, 150, lift=6)
    place(S, someone('menina', 'cheer', 0), 84, 140, lift=3)
    place(S, someone('banhista', 'cheer', 1), 156, 142)
    place(S, someone('turista', 'cheer', 2), 52, 134)
    im = S.image()
    for i, ch in enumerate('SALVO!'):
        label(im, 70 + i * 20, 80, ch, '#fff6d2', 'arcade')
    panel = Image.new('RGBA', (188, 74), (24, 14, 56, 232))
    d = ImageDraw.Draw(panel)
    d.rectangle([0, 0, 187, 73], outline=(122, 108, 214, 255))
    rows = [('PEOPLE', '3 x 500', '1500'), ('WAVE', '14 m x 50', '700'), ('TRICKS', '', '2350'), ('LIVES', '3', '3000')]
    for i, (a, b, c) in enumerate(rows):
        y = 8 + i * 12
        text(panel, 10, y, a, (255, 255, 255, 255), 'arcade')
        text(panel, 76, y + 1, b, (190, 184, 230, 255), 'tiny')
        text(panel, 178 - text_width(c, 'arcade'), y, c, C('#ffd83c'), 'arcade')
    d.line([10, 57, 178, 57], fill=(122, 108, 214, 255))
    hib = pickup('hibiscus').resize((9, 9), Image.NEAREST)
    for k in range(3):
        if k < 2:
            panel.alpha_composite(hib, (10 + k * 11, 61))
        else:
            d.ellipse([12 + k * 11, 63, 17 + k * 11, 68], fill=(90, 80, 130, 255))
    text(panel, 178 - text_width('7550', 'arcade'), 62, '7550', (255, 255, 255, 255), 'arcade')
    im.alpha_composite(panel, (26, 160))
    return im


if __name__ == '__main__':
    want = sys.argv[1:] or ['moves', 'maps', 'grid', 'card', 'trick', 'flood', 'tally', 'gif']
    if 'moves' in want:
        save(moves(), 'moves', scale=2)
    if 'maps' in want:
        save(maps(), 'level-maps', scale=0)
        for n in (1, 6, 10):
            save(single(n), 'level-%d' % n, scale=2)
    if 'grid' in want:
        save(grid(), 'levels-board')
    if 'card' in want:
        save(card(), 'level-card')
    if 'trick' in want:
        save(trick(), 'a-trick')
    if 'flood' in want:
        save(flood_village(), 'a-flood-village')
        save(flood_seafront(), 'a-flood-seafront')
    if 'tally' in want:
        save(tally(), 'level-tally')
    if 'gif' in want:
        fr = moves_gif()
        fr[0].save(os.path.join(OUT, 'moves.gif'), save_all=True, append_images=fr[1:], duration=90, loop=0)
    print('levels:', ', '.join(want))
