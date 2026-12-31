"""
The pictures the game itself loads, into public/assets.

    FUGA=../fuga-de-adorninho python3 tools/art/build_game.py

- sprites/adorninho.png, .json   every frame of his moves (td_anims.py), 72 by 72, feet at row 65
- sprites/people.png, .json      the people of the line: running, copying a jump and a flip, cheering, and as he finds them
- sprites/things.png, .json      what stands on a level and what drives across it. The beach's furniture is the Escape game's, as a stand-in
- sprites/wave.png               the wave, eight frames one under the other with a gap of two rows, see-through where the ground shows
- sprites/wash.png               the wave breaking at the end of a level, and the low water that goes on from there
- scenery/sea.png                the water behind the wave's crest, a tile
- scenery/level-1.png            the ground of level 1, the whole strip
- scenery/title-logo*.png        the title, lettered once for each language
"""
import json
import math
import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw

import caramelo
import farol
import minis
import models
import td_anims
import topdown
import vehicles
from houses import house
from mock_levels import cobble, cycle_lane, deck, pier, promenade, road, stairs, stone, tinted, towel
from mock_tsunami import (BAYER, FRAMES, SEA, C, V, atlas, bubble, crate, footprints, icon_picole, label, logo, noise, pickup, prop, rgb, sand,
                          shells, wave)

HERE = os.path.dirname(os.path.abspath(__file__))
PUBLIC = os.path.join(HERE, '..', '..', 'public', 'assets')
SIDE = 72

HIS = ['run-ll', 'run-l', 'run', 'run-r', 'run-rr', 'panic', 'jump', 'flip', 'spin-l', 'spin-r', 'leap-l', 'leap-r', 'tap-l', 'tap-r', 'hit', 'celebrate', 'idle']
WHO = ['banhista', 'turista', 'menina', 'salvavidas', 'vendedor', 'vovo', 'pescador', 'surfista']
# What somebody in the line does: run behind him, do the jump and the flip he did, cheer at the end.
THEIRS = {'run': (None, 8), 'jump': (td_anims.jump, 6), 'flip': (td_anims.flip, 8), 'cheer': (td_anims.celebrate, 6)}


def _render(job):
    path, pose = job
    if not os.path.exists(path):
        topdown.sprite(pose).save(path)
    return path


def frames_of_people():
    """Renders what is missing, on every core, and says which file is which frame."""
    jobs, names = [], []
    os.makedirs(FRAMES, exist_ok=True)
    for who in WHO:
        for move, (fn, n) in THEIRS.items():
            for i in range(n):
                # The run was rendered for the first pictures under the person's own name.
                path = os.path.join(FRAMES, '%s-%d.png' % (who, i) if move == 'run' else '%s-do-%s-%d.png' % (who, move, i))
                jobs.append((path, td_anims.person(who, i, move=fn)))
                names.append(('%s-%s-%d' % (who, move, i), path))
    # How each is found: standing about, and some of them lying in the sun or holding a phone up.
    selfie = dict(heading=-30, look=20, near_arm=[(0.2, 23, 5.9), (4.5, 24.0, 9.0), (8.0, 29.5, 7.0)])
    for who in WHO:
        found = {'idle': td_anims.idle(0)}
        if who in ('banhista', 'vovo', 'surfista'):
            found['sleep'] = td_anims.asleep(0)
        if who in ('turista', 'menina'):
            found['selfie'] = dict(td_anims.idle(0), **selfie)
        for doing, pose in found.items():
            path = os.path.join(FRAMES, '%s-%s-0.png' % (who, doing))
            jobs.append((path, dict(pose, **td_anims.PEOPLE[who])))
            names.append(('%s-%s' % (who, doing), path))
    with Pool() as pool:
        pool.map(_render, jobs)
    return names


def grid(names, cols=12):
    """Frames of one size side by side, and where each one is."""
    rows = math.ceil(len(names) / cols)
    sheet = Image.new('RGBA', (cols * SIDE, rows * SIDE), (0, 0, 0, 0))
    where = {}
    for k, (name, path) in enumerate(names):
        x, y = (k % cols) * SIDE, (k // cols) * SIDE
        sheet.alpha_composite(Image.open(path).convert('RGBA'), (x, y))
        where[name] = {'frame': {'x': x, 'y': y, 'w': SIDE, 'h': SIDE}}
    return sheet, {'frames': where, 'meta': {'feet': topdown.FEET_ROW, 'side': SIDE}}


def shelves(pictures, width=512, gap=1):
    """Pictures of any size packed in rows, tallest first."""
    x = y = row = 0
    where, placed = {}, []
    for name, im in sorted(pictures.items(), key=lambda p: -p[1].height):
        if x + im.width > width:
            x, y, row = 0, y + row + gap, 0
        placed.append((im, x, y))
        where[name] = {'frame': {'x': x, 'y': y, 'w': im.width, 'h': im.height}}
        x += im.width + gap
        row = max(row, im.height)
    sheet = Image.new('RGBA', (width, y + row), (0, 0, 0, 0))
    for im, px, py in placed:
        sheet.alpha_composite(im, (px, py))
    return sheet, {'frames': where}


def shadow(rx, ry):
    im = Image.new('RGBA', (rx * 2 + 1, ry * 2 + 1), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse([0, 0, rx * 2, ry * 2], fill=(40, 24, 10, 70))
    return im


def foam(w):
    """The line of foam round the foot of something tall that stands in the water."""
    im = Image.new('RGBA', (w, 3), (0, 0, 0, 0))
    a = np.array(im)
    for x in range(w):
        a[0, x] = (255, 255, 255, 255) if x % 5 else (180, 228, 240, 255)
        if x % 3:
            a[1, x] = (180, 228, 240, 255) if x % 4 else (255, 255, 255, 255)
        if x % 7 == 2:
            a[2, x] = (255, 255, 255, 255)
    return Image.fromarray(a, 'RGBA')


INK = (26, 16, 36, 255)


def blank(w, h):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


# The room a rider on a bicycle takes in a frame of the model (tools/art/td_anims.py: ride).
RIDER_BOX = (13, 11, 61, 68)


def bike(paint, k):
    """Somebody on a bicycle, seen from the side, going right: one of the people, the size of the rest of them."""
    return Image.open(os.path.join(FRAMES, 'ride-%s-%d.png' % (paint, k))).convert('RGBA').crop(RIDER_BOX)


def surfboard(ride=False):
    """A surfboard lying on the sand, nose to the sea; and the same one under his feet."""
    if ride:
        im, d = blank(34, 11)
        d.ellipse([0, 1, 33, 9], fill=C('#ffd83c'), outline=INK)
        d.line([3, 5, 30, 5], fill=C('#e2386a')); d.line([6, 3, 27, 3], fill=C('#fff6c0'))
        return im
    im, d = blank(13, 30)
    d.ellipse([0, 0, 12, 29], fill=C('#ffd83c'), outline=INK)
    d.line([6, 2, 6, 27], fill=C('#e2386a')); d.line([4, 4, 4, 24], fill=C('#fff6c0'))
    d.rectangle([5, 24, 7, 26], fill=C('#3a78e0'))
    return im


def heart_crate():
    im = crate('red')
    d = ImageDraw.Draw(im)
    for x, y in ((8, 12), (9, 12), (12, 12), (13, 12), (7, 13), (8, 13), (9, 13), (10, 13), (11, 13), (12, 13), (13, 13), (14, 13), (7, 14), (8, 14), (9, 14), (10, 14),
                 (11, 14), (12, 14), (13, 14), (14, 14), (8, 15), (9, 15), (10, 15), (11, 15), (12, 15), (13, 15), (9, 16), (10, 16), (11, 16), (12, 16), (10, 17), (11, 17)):
        im.putpixel((x, y), C('#ffffff'))
    return im


def red_crate():
    """The breakwater's crate: red, with a white wave on its front."""
    im = crate('red')
    d = ImageDraw.Draw(im)
    d.line([4, 16, 7, 13, 10, 16, 13, 13, 16, 16], fill=C('#ffffff'))
    return im


def wind(w=96, h=64):
    """A tile of wind: streaks of spray blown level across the view, each with a thin shadow under
    it so that it shows on pale sand as well as on tarmac at night."""
    im, d = blank(w, h)
    r = np.random.RandomState(11)
    for k in range(11):
        x, y, n = r.randint(w), (k * 6 + r.randint(3)) % h, r.randint(14, 34)
        for j in range(n):
            ends = j < 3 or j >= n - 4
            im.putpixel(((x + j) % w, y), (255, 255, 255, 120 if ends else 235))
            if not ends:
                im.putpixel(((x + j) % w, (y + 1) % h), (96, 78, 96, 70))
        # A lighter second streak that trails the first.
        for j in range(n // 3):
            im.putpixel(((x - 6 + j) % w, (y + 3) % h), (255, 255, 255, 130))
    return im


def rain(w=64, h=64):
    """A tile of rain, falling a little aslant."""
    im, d = blank(w, h)
    for k in range(26):
        x = (k * 37) % w
        y = (k * 23 + (k * k) % 11) % h
        for j in range(5):
            im.putpixel(((x - j // 2) % w, (y + j) % h), (214, 236, 255, 150 if j < 4 else 80))
    return im


def beam(w=240, h=150):
    """The light of the lighthouse: a cone that is brightest along its middle."""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    a = np.array(im)
    for y in range(h):
        half = 6 + y * 0.42
        for x in range(w):
            dx = abs(x - w / 2)
            if dx < half:
                v = (1 - dx / half) * (1 - y / h * 0.5)
                if v * 3.2 > BAYER4[y % 4][x % 4]:
                    a[y, x] = (255, 244, 190, 70)
    return Image.fromarray(a, 'RGBA')


BAYER4 = [[v / 16.0 for v in row] for row in ([0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5])]


def things():
    got = {name: prop(name) for name in ('parasol-red', 'parasol-blue', 'parasol-yellow', 'parasol-pink', 'parasol-orange', 'parasol-aqua', 'castle-big', 'castle',
                                         'chair', 'chair-green', 'chair-blue', 'lounger', 'isopor', 'kiosk-coco', 'kiosk-bar', 'coqueiro', 'table-yellow', 'table-red',
                                         'posto', 'bucket', 'heap', 'burrow', 'canoa', 'barraca-acai', 'barraca-milho',
                                         'barraca-tapioca', 'boards', 'stack-red', 'crates-1', 'crates-2', 'varal')}
    got['cart'] = prop('cart-0')
    for name in ('cone', 'barrier', 'hydrant', 'vendor-table', 'plant', 'wet-sign', 'banca', 'bus-stop', 'feira-sign'):
        got[name] = atlas('objects')[name]
    got.update(caramelo.frames(FRAMES))   # the dog is this game's own (caramelo.py): his trot, and sitting
    got.update(vehicles.frames(FRAMES))   # the traffic is this game's own too (vehicles.py): wheels that go round, somebody at the wheel
    # The flag of Brazil on its pole: the Escape game's pair of flags without the second one.
    got['flag'] = atlas('objects')['flag-pair'].crop((0, 0, 25, 94))
    got['crate-wood'] = crate('wood')
    got['crate-blue'] = crate('blue')
    got['crate-red'] = red_crate()
    got['crate-heart'] = heart_crate()
    for paint in td_anims.RIDERS:
        for k in range(td_anims.RIDE_FRAMES):
            got['bike-%s-%d' % (paint, k)] = bike(paint, k)
    # What flies, walks, rolls and floats across his way, the weed and the mud, and what is stretched across it, are this game's own (models.py).
    got.update(models.frames(FRAMES))
    got['board'] = surfboard()
    got['board-ride'] = surfboard(True)
    got['pao'] = pickup('pao')
    got['hibiscus'] = pickup('hibiscus')
    got['life'] = pickup('life')
    got['picole'] = bubble(icon_picole(), '#7ae3d4')
    got['shadow'] = shadow(9, 3)
    got['shadow-big'] = shadow(20, 5)
    got['foam'] = foam(240)
    # a plank and a puff, for a crate that has just been opened
    bit = Image.new('RGBA', (7, 3), C('#b88440'))
    ImageDraw.Draw(bit).line([0, 0, 6, 0], fill=C('#f0cc88'))
    got['plank'] = bit
    drop = Image.new('RGBA', (3, 3), (0, 0, 0, 0))
    ImageDraw.Draw(drop).rectangle([0, 0, 2, 2], fill=(255, 255, 255, 255))
    got['drop'] = drop
    return shelves(got, 768)


def wave_frames(n=8, h=112, gap=2):
    """
    The wave over nothing: painted once over white and once over black, and what differs between
    the two is where the ground shows through (the sheet of water on the sand, the wet edge).
    The frames have a gap between them (WAVE_SHEET in src/views/water.ts), or the sea at the top of
    one shows as a line under the one before it.
    """
    sheet = Image.new('RGBA', (V, (h + gap) * n - gap), (0, 0, 0, 0))
    for k in range(n):
        t = 2 * math.pi * k / n
        on = []
        for base in (255.0, 0.0):
            a = np.full((h, V, 3), base)
            wave(a, 0, 76, t, seed=1, ground='stone')
            on.append(np.clip(a, 0, 255))
        white, black = on
        alpha = np.clip(1 - (white - black).mean(axis=2) / 255.0, 0, 1)
        colour = np.where(alpha[..., None] > 0.01, black / np.maximum(alpha[..., None], 0.01), 0)
        rgba = np.dstack([np.clip(colour, 0, 255), alpha * 255]).astype(np.uint8)
        sheet.alpha_composite(Image.fromarray(rgba, 'RGBA'), (0, k * (h + gap)))
    return sheet


def alpha_of(paint, h):
    """What `paint` draws over nothing, as a picture with the ground showing through where it should (see wave_frames)."""
    on = []
    for base in (255.0, 0.0):
        a = np.full((h, V, 3), base)
        paint(a)
        on.append(np.clip(a, 0, 255))
    white, black = on
    alpha = np.clip(1 - (white - black).mean(axis=2) / 255.0, 0, 1)
    colour = np.where(alpha[..., None] > 0.01, black / np.maximum(alpha[..., None], 0.01), 0)
    return Image.fromarray(np.dstack([np.clip(colour, 0, 255), alpha * 255]).astype(np.uint8), 'RGBA')


def calm(a, t, front=77):
    """
    Water with no wave left in it: the sea, a band where it shallows, and a thin line of foam that
    laps at its edge. `front` is the row the edge keeps to, the one the wave's own front is on.
    """
    c = {k: rgb(v) for k, v in SEA.items()}
    h, w = a.shape[:2]
    lace = noise(w, h, 4, 23)
    ramp = [c['deep'], c['dark'], c['dark'], c['mid'], c['face'], c['light']]
    for x in range(w):
        edge = front + 1.5 * math.sin(t) + 2.5 * math.sin(x / 23.0 + 1 + t) + 1.5 * math.sin(x / 9.0 - t)
        shallow = edge - 16 - 2 * math.sin(x / 31.0 + t)
        for y in range(0, min(h, int(edge) + 8)):
            if y < shallow:                                        # the sea
                a[y, x] = c['deep'] if (y + int(2 * math.sin(x / 9.0))) % 5 else c['dark']
                if (x * 7 + y * 13) % 97 == 0:
                    a[y, x] = c['lip']
            elif y < edge - 3:                                     # where it shallows
                f = (y - shallow) / max(edge - 3 - shallow, 1)
                v = f * (len(ramp) - 1) + (BAYER[y % 4, x % 4] - 0.5) * 1.1
                a[y, x] = ramp[int(np.clip(v, 0, len(ramp) - 1))]
                if lace[y, x] > 0.8 and f > 0.5:
                    a[y, x] = c['lip']
            elif y < edge:                                         # the last of it, thin on the ground, and its line of foam
                a[y, x] = a[y, x] * 0.3 + c['wash'] * 0.7
                if y >= edge - 1.3:
                    a[y, x] = c['foam'] if (x + int(t * 5)) % 11 else c['fshade']
            else:                                                  # the ground it has wet
                g = (y - edge) / 7.0
                if BAYER[y % 4, x % 4] > g * 0.9:
                    a[y, x] = a[y, x] * (0.74 if g < 0.4 else 0.86)


# The wave breaking: how tall it is frame by frame, how many frames the low roll that is left then
# melts into calm water over, and how many frames that water laps in (WASH_SHEET in src/views/water.ts).
WASH = dict(heights=[64, 52, 42, 33, 28, 26, 26], melt=5, calm=8)


def wash_frames(h=112, gap=2, full=76):
    """
    The wave breaking as it nears high ground, and what is left of it: the wall of water comes
    down to a low roll of white water, the roll melts away, and then there is only calm blue water
    with a thin line of foam at its edge, lapping. The front of the water is on the same row in
    every frame, as in wave.png, and the sea is painted behind each lower crest.
    """
    c = {k: rgb(v) for k, v in SEA.items()}
    heights, melt, loop = WASH['heights'], WASH['melt'], WASH['calm']
    n = len(heights) + melt + loop
    sheet = Image.new('RGBA', (V, (h + gap) * n - gap), (0, 0, 0, 0))
    for k in range(n):
        height = heights[min(k, len(heights) - 1)]
        top = int(round(0.78 * (full - height)))
        t = 0.7 * k
        # How much of the frame is already calm water: none while it breaks, all of it at the end.
        gone = min(1.0, max(0.0, (k - len(heights) + 1) / float(melt + 1)))
        lap = 2 * math.pi * (k - len(heights) - melt) / loop if gone >= 1 else 0.0

        def paint(a, top=top, height=height, t=t, gone=gone, lap=lap):
            still = a.copy()
            if gone < 1:
                for y in range(top + 12):
                    for x in range(V):
                        a[y, x] = c['deep'] if (y + int(2 * math.sin(x / 9.0))) % 5 else c['dark']
                        if (x * 7 + y * 13) % 97 == 0:
                            a[y, x] = c['lip']
                wave(a, top, height, t, seed=1, ground='stone')
            if gone > 0:
                calm(still, lap)
                # The roll melts from its crest down: the calm water shows through a little more each frame.
                for y in range(h):
                    for x in range(V):
                        if gone >= 1 or BAYER[y % 4, x % 4] < gone * 1.15 - 0.05 * (y / float(h)):
                            a[y, x] = still[y, x]

        sheet.alpha_composite(alpha_of(paint, h), (0, k * (h + gap)))
    return sheet


def sea(h=60):
    """The water behind the crest: it tiles down the screen."""
    c = {k: rgb(v) for k, v in SEA.items()}
    a = np.zeros((h, V, 3))
    for y in range(h):
        for x in range(V):
            a[y, x] = c['deep'] if (y + int(2 * math.sin(x / 9.0))) % 5 else c['dark']
            if (x * 7 + y * 13) % 97 == 0:
                a[y, x] = c['lip']
    return Image.fromarray(a.astype(np.uint8), 'RGB')


FORK = 64        # how far before a garden the path begins to part


def grass(g, y0, y1, gardens=()):
    """The headland under the lighthouse: short grass, and a path worn up the middle of it, which parts to go round a walled garden."""
    w = g.shape[1]
    n = noise(w, y1 - y0, 7, y0 + 11)

    def paths(y):
        mid = w / 2 - 6 * math.sin(y / 23.0)
        for a in gardens:
            sides = [(lo + hi) / 2.0 for lo, hi in a['ways']]
            if a['from'] - FORK <= y < a['from']:
                f = (y - a['from'] + FORK) / float(FORK)
                f = f * f * (3 - 2 * f)
                return [(mid + (s - mid) * f, 13 - 3 * f) for s in sides]
            if a['from'] <= y:
                return [(s + 2 * math.sin(y / 19.0 + s), 10) for s in sides]
        return [(mid, 13)]

    for y in range(y0, y1):
        ways = paths(y)
        for x in range(w):
            g[y, x] = rgb('#5aa84a') if n[y - y0, x] < 0.55 else rgb('#6cbc58')
            if (x * 13 + y * 7) % 41 == 0:
                g[y, x] = rgb('#3e8a3a')
            elif (x * 5 + y * 11) % 67 == 0:
                g[y, x] = rgb('#a8e078')
            if any(abs(x - c) < r for c, r in ways) and n[y - y0, x] < 0.8:
                g[y, x] = rgb('#d8c088') if (x + y) % 3 else rgb('#c4a870')
    g[y0:y0 + 2, :] = rgb('#3e8a3a')


def garden(g, a):
    """The garden of the lighthouse: a low stone wall round it, and beds of hibiscus inside. The tower stands in the middle of it."""
    ways = sorted(a['ways'])
    x0, x1 = ways[0][1], ways[1][0]
    y0, y1 = a['from'], min(g.shape[0], a['to'])
    n = noise(x1 - x0, y1 - y0, 5, 31)
    for y in range(y0, y1):
        for x in range(x0, x1):
            g[y, x] = rgb('#3f8f44') if n[y - y0, x - x0] < 0.5 else rgb('#4c9c4c')

    def bush(cx, cy, r, flowers):
        """A round bush seen from this camera: dark underneath, lit on top, and its shadow on the ground."""
        for y in range(cy - r, cy + r + 3):
            for x in range(cx - r - 1, cx + r + 2):
                if not (0 <= x < g.shape[1] and 0 <= y < g.shape[0]):
                    continue
                d = math.hypot(x - cx, (y - cy) * 1.15)
                if d > r + 0.5:
                    if y > cy and math.hypot(x - cx, (y - cy - 2) * 1.15) <= r + 0.5:
                        g[y, x] = g[y, x] * 0.7
                    continue
                if d > r - 0.6:
                    g[y, x] = rgb('#143c28')
                    continue
                up = (cy - y) / float(r) + (x - cx) / float(r) * 0.35
                g[y, x] = rgb('#58b050') if up > 0.45 else rgb('#3a8c44') if up > -0.2 else rgb('#236a38')
                k = (x * 7 + y * 13 + cx) % 19
                if flowers and d < r - 2 and k in (0, 7):
                    g[y, x] = rgb(flowers[(x + y + cx) % len(flowers)])

    # a hedge all round it, and hibiscus in beds inside
    for x in range(x0 + 6, x1 - 2, 9):
        bush(x, y0 + 6, 6, ())
    for y in range(y0 + 14, y1 - 2, 9):
        bush(x0 + 6, y, 6, ())
        bush(x1 - 7, y, 6, ())
    k = 0
    for y in range(y0 + 26, y1 - 8, 24):
        for x in range(x0 + 24 + (12 if (y - y0) // 24 % 2 else 0), x1 - 20, 24):
            bush(x, y, 5, (('#f04a5a', '#ff9ab0'), ('#ffd04a', '#fff0a0'), ('#f04a5a', '#ffd04a'))[k % 3])
            k += 1


def market(g, y0, y1):
    """The square of the street market: pale paving, and the kerb it begins with."""
    stone(g, y0, y1)
    g[y0:y0 + 3, :] = rgb('#b8b2a4')


GROUND = {'promenade': promenade, 'cyclelane': cycle_lane, 'road': road, 'market': market, 'pier': pier, 'cobble': cobble, 'stairs': stairs, 'grass': grass, 'deck': deck}
TOWELS = ['#e8409a', '#3a78e0', '#34b860', '#f08a1c']
# The sand, the shells and the towels of a level are drawn from its number. The levels that had
# another number when the game had twelve keep the look they had then.
LOOK = {8: 5, 9: 6, 10: 7, 11: 8, 15: 9, 16: 10, 17: 11, 21: 12}


def ground_of(level):
    """The ground of a level, from its data: what is underfoot, the houses of its alleys, a towel under whoever sleeps, and SALVO on the deck."""
    L = level['length']
    look = LOOK.get(level['n'], level['n'])
    g = sand(3 + look, V, L)
    first = min(s['from'] for s in level['ground'] if s['ground'] != 'sand')
    shells(g, 5 + look, 30, (0, 110, V, first - 20))
    for k, t in enumerate(level['things']):
        if t['kind'] == 'person' and t.get('doing') == 'sleep':
            towel(g, t['x'] - 15, t['y'] - 9, TOWELS[(k + look) % len(TOWELS)])
    footprints(g, [(120, 110), (120, 150)])
    gardens = [a for a in level.get('alleys', []) if a.get('garden')]
    for s in level['ground']:
        if s['ground'] == 'grass':
            grass(g, s['from'], min(L, s['to']), gardens)
        elif s['ground'] != 'sand':
            GROUND[s['ground']](g, s['from'], min(L, s['to']))
    for a in gardens:
        garden(g, a)
    for h in level['houses']:
        house(g, h['x'], h['y'], h['w'], h['h'], h['k'])
    im = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8), 'RGB').convert('RGBA')
    for i, ch in enumerate('SALVO'):
        label(im, 78 + i * 20, level['finish'] + 16, ch, '#fff6d2', 'arcade')
    if level.get('rain'):
        im = tinted(im, 'rain')
    if level['hour'] in ('afternoon', 'sunset', 'dusk', 'night', 'dawn'):
        im = tinted(im, level['hour'])
    return im.convert('RGB')


STICKER = 38
# Each sticker: the colour of its disc, and what stands on it (a picture's name, or a function that makes one).
RIMS = {'journey': '#f0a020', 'skill': '#e2386a', 'collection': '#34a854', 'secret': '#7a4ad8'}


def badge(kind, disc, pieces):
    """A round sticker: a white edge, a rim the colour of its kind, a disc, and its picture cut to the disc."""
    S = STICKER
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([0, 0, S - 1, S - 1], fill=(255, 255, 255, 255), outline=INK)
    d.ellipse([2, 2, S - 3, S - 3], fill=C(RIMS[kind]))
    d.ellipse([4, 4, S - 5, S - 5], fill=C(disc))
    inside = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    for piece, x, y in pieces:
        inside.alpha_composite(piece, (x, y)) if 0 <= x and 0 <= y and x + piece.width <= S and y + piece.height <= S else inside.paste(piece, (x, y), piece)
    mask = Image.new('L', (S, S), 0)
    ImageDraw.Draw(mask).ellipse([4, 4, S - 5, S - 5], fill=255)
    cut = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    cut.paste(inside, (0, 0), mask)
    im.alpha_composite(cut)
    d.arc([5, 5, S - 6, S - 6], 200, 250, fill=(255, 255, 255, 200))
    return im


def stickers():
    """The album's sheet: twenty stickers, five to a row, in the order of src/game/stickers.ts."""
    sheets = {}
    for which in ('adorninho', 'people'):
        im = Image.open(os.path.join(PUBLIC, 'sprites', which + '.png')).convert('RGBA')
        with open(os.path.join(PUBLIC, 'sprites', which + '.json')) as f:
            for k, v in json.load(f)['frames'].items():
                sheets[k] = im.crop((v['frame']['x'], v['frame']['y'], v['frame']['x'] + v['frame']['w'], v['frame']['y'] + v['frame']['h']))

    def body(name, box=(18, 12, 54, 48)):
        return sheets[name].crop(box)

    def head(name):
        return sheets[name].crop((22, 22, 50, 50))

    def word(s, col='#ffffff'):
        im = Image.new('RGBA', (STICKER, 12), (0, 0, 0, 0))
        label(im, STICKER // 2, 2, s, col, 'arcade')
        return im

    t = {name: prop(name) for name in ('parasol-red', 'kiosk-coco', 'barraca-acai', 'coqueiro')}
    hib, pao, life = pickup('hibiscus'), pickup('pao'), pickup('life')
    # the village: the front of one of its houses, under the eaves
    g = np.zeros((48, 30, 3))
    house(g, 0, 0, 30, 46, 2)
    home = Image.fromarray(g.astype(np.uint8), 'RGB').convert('RGBA').crop((0, 0, 30, 46))
    far = farol.lantern(34, 40)
    wave_bit = wave_frames().crop((90, 40, 128, 84))
    dog = caramelo.frames(FRAMES)['caramelo-sit-1']
    dog = dog.crop(dog.getbbox())
    bed = models.frames(FRAMES, ['colchao'])['colchao']

    # ---- the stickers of the moves have pictures of their own: all of him, drawn small (minis.py), and what the move is about
    S = STICKER

    def sheet_of():
        im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
        return im, ImageDraw.Draw(im)

    def sparkle(d, x, y, col='#ffffff', arm=2):
        d.line([x - arm, y, x + arm, y], fill=C(col))
        d.line([x, y - arm, x, y + arm], fill=C(col))

    def footprints():
        """Bare feet up the dry sand, one after the other and none out of place, and a star for it."""
        im, d = sheet_of()
        dark, deep = C('#b88a4c'), C('#8e6430')
        for k, (x, y) in enumerate(((10, 25), (17, 20), (11, 14), (18, 9))):
            left = k % 2 == 0
            for dx, dy in ((0, 0), (2, -1), (4, 0)) if left else ((0, 0), (2, -1), (4, 0)):
                d.point([(x + dx, y + dy)], fill=dark)
            d.ellipse([x, y + 1, x + 4, y + 4], fill=dark)
            d.rectangle([x + (1 if left else 0), y + 5, x + (4 if left else 3), y + 5], fill=dark)
            d.ellipse([x + (1 if left else 0), y + 5, x + (4 if left else 3), y + 8], fill=dark)
            d.line([x + 4, y + 2, x + 4, y + 3], fill=deep)
            d.point([(x + (4 if left else 3), y + 7)], fill=deep)
        for x, y, arm, col in ((27, 13, 3, '#ffd83c'), (27, 25, 2, '#ffffff'), (8, 9, 1, '#ffffff')):
            if arm == 3:
                sparkle(d, x, y, '#b07a10', 4)
                d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=C('#ffd83c'))
            sparkle(d, x, y, col, arm)
        d.point([(27, 13)], fill=C('#ffffff'))
        return im

    def turning(col='#ffffff', shade='#3a8cc0', around=(18, 18), r=13, start=200, end=330, head=True):
        """The line a move draws in the air: an arc, with an arrow's head at its end."""
        im, d = sheet_of()
        cx, cy = around
        d.arc([cx - r, cy - r + 1, cx + r, cy + r + 1], start, end, fill=C(shade))
        d.arc([cx - r, cy - r, cx + r, cy + r], start, end, fill=C(col))
        if head:
            a = math.radians(end)
            x, y = cx + r * math.cos(a), cy + r * math.sin(a)
            for da, back in ((0.5, 3.0), (-0.9, 3.0)):
                d.line([x, y, x - back * math.cos(a + math.pi / 2 + da), y - back * math.sin(a + math.pi / 2 + da)], fill=C(col))
        return im

    def burst(a='#3c2c80', b='#2a2058', rays=12):
        """Rays out from the middle, as behind the word of a comic."""
        im = Image.new('RGBA', (S, S), C(b))
        for y in range(S):
            for x in range(S):
                if int((math.atan2(y - 18.5, x - 18.5) + math.pi) / (2 * math.pi) * rays * 2) % 2 == 0:
                    im.putpixel((x, y), C(a))
        return im

    def big(sv, col, k=2):
        im = Image.new('RGBA', (20, 12), (0, 0, 0, 0))
        label(im, 10, 2, sv, col, 'arcade')
        im = im.crop(im.getbbox())
        return im.resize((im.width * k, im.height * k), Image.NEAREST)

    def road():
        im, d = sheet_of()
        d.rectangle([0, 0, S, 14], fill=C('#7ad0f0'))
        d.rectangle([0, 15, S, 16], fill=C('#d8d0c0'))
        for x in range(3, S, 9):
            d.line([x, 30, x + 4, 30], fill=C('#f4e6a0'))
        return im

    def swell():
        """The face of a wave behind whoever rides it: light along its top, and foam."""
        im, d = sheet_of()
        d.rectangle([0, 0, S, 13], fill=C('#7ad0f0'))
        for x in range(S):
            top = 13 - int(round(3 * math.sin(x / 6.0)))
            for y in range(top, S):
                im.putpixel((x, y), C('#b8f4f0' if y - top < 1 else '#6fdde6' if y - top < 3 else '#2cb8d8' if (y + x // 3) % 6 else '#1a8cc8'))
            if x % 4 != 1:
                im.putpixel((x, top - 1), C('#ffffff'))
        for x, y in ((6, 28), (9, 29), (27, 26), (30, 27), (16, 31)):
            d.point([(x, y), (x + 1, y)], fill=C('#b8f4f0'))
        return im

    sandals = models.flip_flops()
    car = models.toy_car('yellow')
    upside = minis.mini(dict(td_anims.jump(2), flip=160, heading=180, face='grin'))
    whirl = minis.mini(td_anims.spin(1, 1))
    over = minis.mini(dict(td_anims.jump(2), flip=160, heading=180, face='grin'), 0.46)
    rider = minis.mini(dict(td_anims.surf(0), **{'with': models.board_under()}))
    times, five = big('x', '#ffffff', 1), big('5', '#ffd23a')
    made = [
        ('journey', '#fdefbf', [(body('run-2'), 1, 3)]),
        ('journey', '#7ad0f0', [(t['kiosk-coco'].crop((0, 0, 44, 46)), -2, 2)]),
        ('journey', '#ebe6d8', [(t['barraca-acai'].crop((8, 0, 52, 46)), -3, 0)]),
        ('journey', '#a89c92', [(home, 4, -3)]),
        ('journey', '#1c2468', [(far, 2, 6)]),
        ('skill', '#f9e4ab', [(wave_bit.crop((0, 30, 38, 44)), 0, 0), (sandals, (S - sandals.width) // 2, 14)]),
        ('skill', '#f9e4ab', [(footprints(), 0, 0)]),
        ('skill', '#7ad0f0', [(turning(start=150, end=320), 0, 0), (upside, (S - upside.width) // 2, 8)]),
        ('skill', '#ffd83c', [(turning('#ffffff', '#d89a10', r=13, start=200, end=290), 0, 0), (turning('#ffffff', '#d89a10', r=13, start=20, end=110), 0, 0),
                              (whirl, (S - whirl.width) // 2, 5)]),
        ('skill', '#2a2058', [(burst(), 0, 0), (times, 6, 18), (five, 14, (S - five.height) // 2)]),
        ('skill', '#56546a', [(road(), 0, 0), (turning('#ffffff', '#3a8cc0', around=(19, 20), r=13, start=205, end=335), 0, 0), (car, (S - car.width) // 2, 18),
                              (over, (S - over.width) // 2, 3)]),
        ('skill', '#2cb8d8', [(swell(), 0, 0), (rider, (S - rider.width) // 2 - 1, 4)]),
        ('collection', '#fdefbf', [(hib, 3, 15), (hib, 19, 15), (hib, 11, 4)]),
        ('collection', '#6cbc58', [(hib, 2, 2), (hib, 20, 2), (hib, 11, 11), (hib, 2, 20), (hib, 20, 20)]),
        ('collection', '#f4d898', [(pao.resize((pao.width * 2, pao.height * 2), Image.NEAREST), 19 - pao.width, 19 - pao.height)]),
        ('collection', '#7ad0f0', [(head('banhista-cheer-1'), -2, 8), (head('menina-cheer-2'), 12, 8), (head('vovo-cheer-1'), 5, 12), (head('celebrate-2'), 5, 2)]),
        ('secret', '#fdefbf', [(dog, (STICKER - dog.width) // 2, (STICKER - dog.height) // 2 + 1)]),
        ('secret', '#f0c810', [(body('salvavidas-idle'), 1, 2)]),
        ('secret', '#34b860', [(atlas('objects')['flag-pair'].crop((0, 0, 25, 30)), 8, 4), (life, 19 - life.width // 2, 22)]),
        ('secret', '#2cb8d8', [(wave_bit, 0, -6), (bed.crop((6, 0, 44, bed.height)), 0, 21)]),
    ]
    sheet = Image.new('RGBA', (STICKER * 5, STICKER * 4), (0, 0, 0, 0))
    for i, (kind, disc, pieces) in enumerate(made):
        sheet.alpha_composite(badge(kind, disc, pieces), ((i % 5) * STICKER, (i // 5) * STICKER))
    return sheet


def save(im, *path):
    full = os.path.join(PUBLIC, *path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    im.save(full)
    print('wrote', os.path.relpath(full, os.path.join(HERE, '..', '..')), im.size)


def save_atlas(sheet, data, name):
    save(sheet, 'sprites', name + '.png')
    with open(os.path.join(PUBLIC, 'sprites', name + '.json'), 'w') as f:
        json.dump(data, f, separators=(',', ':'))


if __name__ == '__main__':
    want = sys.argv[1:] or ['him', 'people', 'things', 'wave', 'ground', 'stickers', 'title', 'ending']
    if 'him' in want:
        names = [('%s-%d' % (a, i), os.path.join(FRAMES, '%s-%d.png' % (a, i))) for a in HIS for i in range(td_anims.ANIMS[a][0])]
        save_atlas(*grid(names), 'adorninho')
    if 'people' in want:
        save_atlas(*grid(frames_of_people()), 'people')
    if 'things' in want:
        save_atlas(*things(), 'things')
    if 'wave' in want:
        save(wave_frames(), 'sprites', 'wave.png')
        save(wash_frames(), 'sprites', 'wash.png')
        save(sea(), 'scenery', 'sea.png')
    if 'ground' in want:
        # node tools/levels/export.mjs writes what the levels are
        with open(os.path.join(HERE, 'out', 'levels.json')) as f:
            for level in json.load(f):
                save(ground_of(level), 'scenery', 'level-%d.png' % level['n'])
        save(rain(), 'scenery', 'rain.png')
        save(wind(), 'scenery', 'wind.png')
        save(beam(), 'scenery', 'beam.png')
        tower, lights = farol.farol()
        save(tower, 'scenery', 'farol.png')
        save(lights, 'scenery', 'farol-lights.png')
    if 'stickers' in want:
        save(stickers(), 'sprites', 'stickers.png')
    if 'ending' in want:
        # after the sheets: the pictures of the ending have the game's people in them
        import ending
        for k, im in enumerate(ending.pictures()):
            save(im.convert('RGB'), 'scenery', 'ending-%d.png' % (k + 1))
    if 'title' in want:
        for lang in ('en', 'pt', 'fr'):
            save(logo(lang), 'scenery', 'title-logo.png' if lang == 'en' else 'title-logo-%s.png' % lang)
