"""Caramelo, the caramel dog of every Brazilian street, as a posable figure of this game's own.

He is modelled and lit the way the people are (sdf.py: spheres and cones, colour ramps, an
outline in a dark tone of his own coat and never in black) and seen from the same camera
(topdown.py), so he sits among them as one of them. He is a little dog next to chibi people:
a big head, drop ears with dark tips, a pale muzzle with a black nose, a tongue, white socks
and a tail that curls up over his back.

    python3 tools/art/caramelo.py      # a sheet of every frame into tools/art/out/mock/caramelo.png

Pose space: x is forward, y is up with the ground at 0, z is to his left. A pose is

  heading  degrees he faces to the viewer's right of straight at the viewer (90 is side on, going right)
  trot     0 to 1, where the legs are in a step; None stands still
  sit      True sits him down on his haunches
  wag      -1 to 1, where the tail is in a wag
  pant     True lets the tongue hang out
  look     degrees the head turns further than the body
"""
import math
import os

import numpy as np
from PIL import Image

import topdown
from adorninho import yaw
from sdf import Scene, finish

W, H, X0, Y0 = 56, 48, -28, -14
GROUND = H + Y0       # image row of the ground under the middle of him
FOOT = 5              # rows of a cut frame under that: his near paws are nearer the viewer than his middle (DOG_FOOT in src/scenes/GameScene.ts)
HEADING = 50.0        # how the game sees him: going the viewer's right and toward the viewer
SITTING = 25.0        # and sitting down he all but faces the viewer
SIZE = 0.93           # a little dog, next to the people

COAT = ['#8a4712', '#b5651a', '#d98a2b', '#f0aa42', '#ffc964', '#ffe08e']
PALE = ['#b88a5a', '#dcb684', '#f4d8ac', '#fff0d2', '#fffaf0']
EAR = ['#4a2408', '#6e3a10', '#935218', '#b56c22']
RUN, SIT = 6, 2       # frames of the trot, and of sitting with the tail going


def build(pose):
    P = dict(heading=HEADING, trot=None, sit=False, wag=0.0, pant=True, look=0.0)
    P.update(pose or {})
    S = Scene()
    S.mat('coat', COAT, gamma=0.9, outline='#6b3410')
    S.mat('pale', PALE, gamma=0.85, outline='#8a5a2e')
    S.mat('ear', EAR, gamma=1.0, outline='#3a1c06')
    S.mat('nose', ['#140c10', '#241820', '#4a3a48'], spec=1.0, outline='#0c0608')
    S.mat('tongue', ['#c8485a', '#f0788a', '#ff9eaa'], outline='#8a2a3a')
    by = math.radians(90.0 - P['heading'])
    hy = math.radians(90.0 - P['heading'] - P['look'])

    def G(x, y, z):
        return yaw((x * SIZE, y * SIZE, z * SIZE), by)

    t = P['trot']
    step = 2 * math.pi * t if t is not None else None
    bob = 0.7 * math.sin(2 * step) if t is not None else 0.0
    sit = P['sit']

    # ---- the trunk: a chest and a rump with a barrel between them
    if sit:
        chest, rump = (3.2, 13.0 + bob), (-3.6, 5.6)
    else:
        chest, rump = (5.0, 11.2 + bob), (-5.6, 10.6 - bob * 0.5)
    S.sphere(G(chest[0], chest[1], 0), 5.5 * SIZE, 'coat', 'trunk', k=1.5)
    S.sphere(G(rump[0], rump[1], 0), 5.0 * SIZE, 'coat', 'trunk', k=1.5)
    S.cone(G(chest[0], chest[1], 0), G(rump[0], rump[1], 0), 5.2 * SIZE, 4.7 * SIZE, 'coat', 'trunk', k=1.5)
    # the pale bib on his chest
    bib = (chest[0] + 2.6, chest[1] - 1.6) if not sit else (chest[0] + 2.9, chest[1] - 2.4)
    S.sphere(G(bib[0], bib[1], 0), 3.5 * SIZE, 'pale', 'bib')

    # ---- the head on its neck
    neck = (chest[0] + 2.6, chest[1] + 4.6)
    hc = (neck[0] + 2.6, neck[1] + 4.4 + (0.4 * math.sin(step + 1.0) if t is not None else 0.0))
    HC = G(hc[0], hc[1], 0)

    def Hd(x, y, z):
        return HC + yaw((x * SIZE, y * SIZE, z * SIZE), hy)

    S.cone(G(chest[0] + 0.8, chest[1] + 1.6, 0), G(neck[0], neck[1], 0), 4.2 * SIZE, 3.6 * SIZE, 'coat', 'trunk', k=1.5)
    S.sphere(HC, 6.0 * SIZE, 'coat', 'head', k=1.0)
    S.sphere(Hd(-0.8, 1.2, 0), 5.7 * SIZE, 'coat', 'head', k=1.0)                    # the brow and the back of the skull
    S.cone(Hd(3.4, -1.9, 0), Hd(8.2, -2.5, 0), 3.3 * SIZE, 2.5 * SIZE, 'pale', 'muzzle', k=0.6)
    S.sphere(Hd(9.9, -1.5, 0), 1.55 * SIZE, 'nose')
    if P['pant']:
        S.cone(Hd(6.6, -4.4, 0.5), Hd(7.2, -6.9, 0.9), 1.5 * SIZE, 1.15 * SIZE, 'tongue')
    # drop ears: up from the skull, folded over and hanging beside the cheeks. In a trot they fly.
    fly = 1.6 * math.sin(2 * step + 0.6) if t is not None else 0.0
    for sg in (1, -1):
        root, fold, tip = (-0.6, 4.6, 3.9 * sg), (-1.4, 4.2 + fly * 0.4, 6.6 * sg), (-1.0, -0.8 + fly, 7.4 * sg + abs(fly) * 0.3 * sg)
        S.cone(Hd(*root), Hd(*fold), 2.0 * SIZE, 2.3 * SIZE, 'ear', 'ear%d' % sg, k=0.8)
        S.cone(Hd(*fold), Hd(*tip), 2.3 * SIZE, 1.3 * SIZE, 'ear', 'ear%d' % sg, k=0.8)

    # ---- the legs, with white socks
    def leg(top, paw, side, knee=None, group='leg'):
        g = '%s%d%d' % (group, side, int(top[0] > 0))
        mid = knee or ((top[0] + paw[0]) / 2, (top[1] + paw[1]) / 2)
        z = 3.2 * side
        S.cone(G(top[0], top[1], z), G(mid[0], mid[1], z), 2.3 * SIZE, 1.9 * SIZE, 'coat', g, k=0.6)
        S.cone(G(mid[0], mid[1], z), G(paw[0], paw[1] + 0.9, z), 1.9 * SIZE, 1.6 * SIZE, 'coat', g, k=0.6)
        S.sphere(G(paw[0] + 0.5, paw[1], z), 1.95 * SIZE, 'pale', g + 'sock')
        S.sphere(G(paw[0] + 1.3, paw[1] - 0.1, z), 1.7 * SIZE, 'pale', g + 'sock')

    if sit:
        for sg in (1, -1):
            leg((chest[0] + 0.6, chest[1] - 3.0), (chest[0] + 1.8, 1.6), sg)
            # a haunch folded under him, the hind paw forward on the ground beside it
            S.sphere(G(rump[0] + 2.4, rump[1] - 0.6, 4.0 * sg), 3.7 * SIZE, 'coat', 'trunk', k=1.5)
            S.sphere(G(rump[0] + 5.0, 1.5, 4.3 * sg), 1.9 * SIZE, 'pale', 'hind%d' % sg)
            S.sphere(G(rump[0] + 6.0, 1.4, 4.3 * sg), 1.6 * SIZE, 'pale', 'hind%d' % sg)
    else:
        for sg in (1, -1):
            for front in (True, False):
                # a trot: the legs of a diagonal move together
                a = (step + (0 if (sg == 1) == front else math.pi)) if t is not None else None
                reach = 4.6 * math.sin(a) if a is not None else (0.6 if front else -0.4)
                lift = 2.6 * max(0.0, math.cos(a)) if a is not None else 0.0
                if front:
                    top = (chest[0] + 0.4, chest[1] - 2.6)
                    paw = (top[0] + 0.4 + reach, 1.6 + lift)
                    leg(top, paw, sg, knee=((top[0] + paw[0]) / 2 + 0.5 + 0.6 * lift, (top[1] + paw[1]) / 2))
                else:
                    top = (rump[0] + 0.2, rump[1] - 2.2)
                    paw = (top[0] - 0.8 + reach, 1.6 + lift)
                    leg(top, paw, sg, knee=((top[0] + paw[0]) / 2 - 1.6, (top[1] + paw[1]) / 2 + 0.4))

    # ---- the tail: up and curled over his back, its tip pale, and it wags from side to side
    w = P['wag']
    if sit:
        pts = [(rump[0] - 3.4, rump[1] - 0.4, 0), (rump[0] - 6.4, rump[1] + 1.4, 2.0 * w), (rump[0] - 7.6, rump[1] + 4.6, 4.4 * w), (rump[0] - 6.6, rump[1] + 7.6, 6.4 * w)]
    else:
        pts = [(rump[0] - 3.4, rump[1] + 2.4, 0), (rump[0] - 6.2, rump[1] + 5.6, 1.6 * w), (rump[0] - 6.4, rump[1] + 9.4, 3.6 * w), (rump[0] - 4.4, rump[1] + 12.0, 5.0 * w)]
    radii = [1.9, 1.7, 1.5, 1.2]
    for k in range(3):
        S.cone(G(*pts[k]), G(*pts[k + 1]), radii[k] * SIZE, radii[k + 1] * SIZE, 'coat' if k < 2 else 'pale', 'tail' if k < 2 else 'tip', k=0.5)
    return S, dict(Hd=Hd, HC=HC)


def face(im, S, matpx, info, R, shift):
    """His eyes, painted where the turned head shows them: dark, with a glint."""
    px = im.load()
    centre = R @ info['HC'] + shift
    head = {S.matnames.index('coat'), S.matnames.index('pale')}
    for sg in (1, -1):
        p = R @ info['Hd'](4.3, 1.5, 2.7 * sg) + shift
        n = p - centre
        if n[2] / np.linalg.norm(n) < 0.05:
            continue
        x, y = int(round(p[0] - X0 - 0.5)), int(round((Y0 + H) - p[1] - 0.5))
        for dy in (0, 1):
            if 0 <= x < W and 0 <= y + dy < H and matpx[y + dy, x] in head:
                px[x, y + dy] = (30, 18, 22, 255)
        if 0 <= x < W and 0 <= y - 1 < H and matpx[y - 1, x] in head:   # a brow over it, one tone down
            r, g, b, _ = px[x, y - 1]
            px[x, y - 1] = (int(r * 0.86), int(g * 0.8), int(b * 0.74), 255)


def sprite(pose=None, ss=4, cam=topdown.CAM):
    """One frame of him, 56 by 48, the ground under his middle at row GROUND."""
    S, info = build(pose)
    R, shift = topdown.view_matrix(0.0, cam)
    S.view, S.shift = R, shift
    out, matpx, dpx = S.render(W, H, X0, Y0, ss=ss)
    im = finish(S, out, matpx, dpx, inner=2.2)
    face(im, S, matpx, info, R, shift)
    return im


def trot(i):
    """One frame of his trot: tongue out, ears flying, the tail going."""
    return dict(trot=i / RUN, wag=math.sin(2 * math.pi * i / RUN))


def seated(i):
    """Sitting and waiting, or sitting and pleased: the tail sweeps the ground behind him."""
    return dict(sit=True, heading=SITTING, wag=(-1.0, 1.0)[i % 2])


# name -> pose, for every picture of him the game has
FRAMES = dict([('caramelo-%d' % i, trot(i)) for i in range(RUN)] + [('caramelo-sit-%d' % i, seated(i)) for i in range(SIT)])


def frames(folder):
    """
    Every frame of him, cut to one box so that they stay in step: the ground under his middle
    is FOOT rows above the middle of the box's bottom edge. Rendered once into the folder and kept.
    """
    os.makedirs(folder, exist_ok=True)
    full = {}
    for name, pose in FRAMES.items():
        path = os.path.join(folder, name + '.png')
        if not os.path.exists(path):
            sprite(pose).save(path)
        full[name] = Image.open(path).convert('RGBA')
    boxes = [im.getbbox() for im in full.values()]
    half = max(max(-X0 - b[0], b[2] + X0) for b in boxes)
    assert max(b[3] for b in boxes) <= GROUND + FOOT, 'a paw reaches under the box: FOOT is too small'
    box = (-X0 - half, min(b[1] for b in boxes), -X0 + half, GROUND + FOOT)
    return {name: im.crop(box) for name, im in full.items()}


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    got = frames(os.path.join(here, 'out', 'frames'))
    pad, k = 4, 6
    w = max(im.width for im in got.values())
    h = max(im.height for im in got.values())
    sheet = Image.new('RGBA', ((w + pad) * len(got) + pad, h + pad * 2), (240, 214, 160, 255))
    for n, im in enumerate(got.values()):
        sheet.alpha_composite(im, (pad + n * (w + pad), pad))
    out = os.path.join(here, 'out', 'mock', 'caramelo.png')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sheet.resize((sheet.width * k, sheet.height * k), Image.NEAREST).save(out)
    print('wrote', out, (w, h))
