"""
The pictures the game itself loads, into public/assets.

    FUGA=../fuga-de-adorninho python3 tools/art/build_game.py

- sprites/adorninho.png, .json   every frame of his moves (td_anims.py), 72 by 72, feet at row 65
- sprites/people.png, .json      the people of the line: running, copying a jump and a flip, cheering, and as he finds them
- sprites/things.png, .json      what stands on a level. The beach's furniture is the Escape game's, as a stand-in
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

import td_anims
import topdown
from mock_levels import deck, promenade, towel
from mock_tsunami import (FRAMES, SEA, C, V, atlas, bubble, crate, footprints, icon_picole, label, logo, pickup, prop, rgb, sand,
                          shells, wave)

HERE = os.path.dirname(os.path.abspath(__file__))
PUBLIC = os.path.join(HERE, '..', '..', 'public', 'assets')
SIDE = 72

HIS = ['run-ll', 'run-l', 'run', 'run-r', 'run-rr', 'panic', 'jump', 'flip', 'spin-l', 'spin-r', 'leap-l', 'leap-r', 'tap-l', 'tap-r', 'hit', 'celebrate', 'idle']
WHO = ['banhista', 'turista']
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
    found = {'banhista': ('sleep', dict(td_anims.asleep(0), **td_anims.PEOPLE['banhista'])),
             'turista': ('selfie', dict(td_anims.idle(0), **td_anims.PEOPLE['turista'], heading=-30, look=20, near_arm=[(0.2, 23, 5.9), (4.5, 24.0, 9.0), (8.0, 29.5, 7.0)]))}
    for who, (doing, pose) in found.items():
        path = os.path.join(FRAMES, '%s-%s-0.png' % (who, doing))
        jobs.append((path, pose))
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


def things():
    got = {name: prop(name) for name in ('parasol-red', 'parasol-blue', 'parasol-yellow', 'parasol-pink', 'castle-big', 'chair-green', 'lounger', 'isopor',
                                         'kiosk-coco', 'coqueiro', 'table-yellow', 'posto', 'crab-0', 'crab-1', 'colchao')}
    # The flag of Brazil on its pole: the Escape game's pair of flags without the second one.
    got['flag'] = atlas('objects')['flag-pair'].crop((0, 0, 25, 94))
    got['crate-wood'] = crate('wood')
    got['crate-blue'] = crate('blue')
    got['pao'] = pickup('pao')
    got['hibiscus'] = pickup('hibiscus')
    got['life'] = pickup('life')
    got['picole'] = bubble(icon_picole(), '#7ae3d4')
    got['shadow'] = shadow(9, 3)
    got['shadow-big'] = shadow(20, 5)
    got['foam'] = foam(96)
    # a plank and a puff, for a crate that has just been opened
    bit = Image.new('RGBA', (7, 3), C('#b88440'))
    ImageDraw.Draw(bit).line([0, 0, 6, 0], fill=C('#f0cc88'))
    got['plank'] = bit
    drop = Image.new('RGBA', (3, 3), (0, 0, 0, 0))
    ImageDraw.Draw(drop).rectangle([0, 0, 2, 2], fill=(255, 255, 255, 255))
    got['drop'] = drop
    return shelves(got)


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


def wash_frames(h=112, gap=2, full=76, low=26, loop=8):
    """
    The wave breaking as it reaches high ground, and what is left of it: five frames in which the
    wall of water comes down, then eight of a low roll of white water with its thin sheet in front,
    which is all that goes on toward the deck. The front of the water is on the same row in every
    frame, as in wave.png, and the sea is painted behind each lower crest.
    """
    c = {k: rgb(v) for k, v in SEA.items()}
    heights = [64, 52, 42, 33, 28] + [low] * loop
    sheet = Image.new('RGBA', (V, (h + gap) * len(heights) - gap), (0, 0, 0, 0))
    for k, height in enumerate(heights):
        top = int(round(0.78 * (full - height)))
        t = 2 * math.pi * (k - 5) / loop if k >= 5 else 0.7 * k

        def paint(a, top=top, height=height, t=t):
            for y in range(top + 12):
                for x in range(V):
                    a[y, x] = c['deep'] if (y + int(2 * math.sin(x / 9.0))) % 5 else c['dark']
                    if (x * 7 + y * 13) % 97 == 0:
                        a[y, x] = c['lip']
            wave(a, top, height, t, seed=1, ground='stone')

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


def level_1():
    """The ground of level 1: sand, the mosaic of the promenade, and the deck with SALVO on it."""
    L = 1440
    g = sand(3, V, L)
    shells(g, 5, 30, (0, 110, V, L - 260))
    towel(g, 156, 356, '#e8409a')
    towel(g, 20, 1020, '#3a78e0')
    footprints(g, [(120, 110), (120, 150)])
    promenade(g, 1190, 1300)
    deck(g, 1300, L)
    im = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8), 'RGB').convert('RGBA')
    for i, ch in enumerate('SALVO'):
        label(im, 78 + i * 20, 1328, ch, '#fff6d2', 'arcade')
    return im.convert('RGB')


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
    want = sys.argv[1:] or ['him', 'people', 'things', 'wave', 'ground', 'title']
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
        save(level_1(), 'scenery', 'level-1.png')
    if 'title' in want:
        for lang in ('en', 'pt', 'fr'):
            save(logo(lang), 'scenery', 'title-logo.png' if lang == 'en' else 'title-logo-%s.png' % lang)
