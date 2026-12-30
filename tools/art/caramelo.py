"""Caramelo, the caramel dog of every Brazilian street, as a posable figure of this game's own.

He is modelled and lit the way the people are (sdf.py: spheres and cones, colour ramps, an
outline in a dark tone of his own coat and never in black) and seen from the same camera
(topdown.py), so he sits among them as one of them. He is the vira-lata caramelo as the
street knows him: of medium size and lean, long in the leg, one short coat between yellow
and brown all over, a muzzle of some length that darkens to a black nose, ears that stand
with their tips broken over, and a long thin tail carried up in a sickle.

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

W, H, X0, Y0 = 56, 52, -28, -14
GROUND = H + Y0       # image row of the ground under the middle of him
FOOT = 5              # rows of a cut frame under that: his near paws are nearer the viewer than his middle (DOG_FOOT in src/scenes/GameScene.ts)
HEADING = 52.0        # how the game sees him: going the viewer's right and toward the viewer
SITTING = 54.0        # and sitting down he is seen the same way
SIZE = 0.86           # a dog of medium size, next to the people

# One coat all over, between yellow and brown, short and smooth. Under him it is a shade paler, and round the nose a shade darker.
COAT = ['#84440f', '#ad6018', '#cf8026', '#e89c3a', '#f8b852', '#ffd27a']
UNDER = ['#a8702e', '#cf9448', '#eab468', '#fbcf8c', '#ffe4b0']
EAR = ['#683408', '#8c4c12', '#ae661c', '#ca802a', '#e0983a']
MASK = ['#3a2010', '#5a3418', '#7c4c22', '#a06a30']
RUN, SIT = 6, 2       # frames of the trot, and of sitting with the tail going


def build(pose):
    P = dict(heading=HEADING, trot=None, sit=False, wag=0.0, pant=True, look=0.0)
    P.update(pose or {})
    S = Scene()
    S.mat('coat', COAT, gamma=0.9, outline='#6b3410')
    S.mat('under', UNDER, gamma=0.9, outline='#7a4a1c')
    S.mat('ear', EAR, gamma=0.95, outline='#4a2408')
    S.mat('mask', MASK, gamma=1.0, outline='#2a1608')
    S.mat('nose', ['#140c10', '#241820', '#4a3a48'], spec=1.0, outline='#0c0608')
    S.mat('tongue', ['#c8485a', '#f0788a', '#ff9eaa'], outline='#8a2a3a')
    by = math.radians(90.0 - P['heading'])
    hy = math.radians(90.0 - P['heading'] - P['look'])

    def G(x, y, z):
        return yaw((x * SIZE, y * SIZE, z * SIZE), by)

    t = P['trot']
    step = 2 * math.pi * t if t is not None else None
    bob = 0.6 * math.sin(2 * step) if t is not None else 0.0
    sit = P['sit']

    # ---- the trunk: a deep chest, a waist that tucks up, lean haunches
    if sit:
        chest, rump = (2.6, 15.6 + bob), (-3.4, 6.0)
    else:
        chest, rump = (5.2, 14.6 + bob), (-6.6, 14.6 - bob * 0.5)
    S.sphere(G(chest[0], chest[1], 0), 4.7 * SIZE, 'coat', 'trunk', k=1.6)
    S.cone(G(chest[0] - 1.0, chest[1] + 0.3, 0), G(rump[0] + 1.0, rump[1] + 1.3, 0), 4.2 * SIZE, 2.9 * SIZE, 'coat', 'trunk', k=1.6)
    S.sphere(G(rump[0], rump[1] + 0.7, 0), 3.5 * SIZE, 'coat', 'trunk', k=1.6)
    # paler under the chest
    if sit:
        S.sphere(G(chest[0] + 1.9, chest[1] - 2.6, 0), 3.3 * SIZE, 'under', 'bib')
    else:
        S.sphere(G(chest[0] + 1.2, chest[1] - 2.2, 0), 3.2 * SIZE, 'under', 'bib')

    # ---- the head, carried high on a longish neck
    neck = (chest[0] + 3.4, chest[1] + 5.4)
    hc = (neck[0] + 2.2, neck[1] + 2.6 + (0.4 * math.sin(step + 1.0) if t is not None else 0.0))
    HC = G(hc[0], hc[1], 0)

    def Hd(x, y, z):
        return HC + yaw((x * SIZE, y * SIZE, z * SIZE), hy)

    S.cone(G(chest[0] + 1.2, chest[1] + 1.6, 0), G(neck[0], neck[1], 0), 3.4 * SIZE, 2.7 * SIZE, 'coat', 'trunk', k=1.6)
    S.sphere(HC, 4.8 * SIZE, 'coat', 'head', k=1.0)
    S.sphere(Hd(-0.9, 0.8, 0), 4.5 * SIZE, 'coat', 'head', k=1.0)                    # the back of the skull
    # a muzzle of some length, darker toward the nose, as so many of them have it
    S.cone(Hd(2.6, -1.3, 0), Hd(6.2, -1.9, 0), 2.9 * SIZE, 2.2 * SIZE, 'coat', 'head', k=1.0)
    S.cone(Hd(5.9, -1.9, 0), Hd(8.4, -2.2, 0), 2.3 * SIZE, 1.85 * SIZE, 'mask', 'mask')
    S.sphere(Hd(9.6, -1.5, 0), 1.4 * SIZE, 'nose')
    if P['pant']:
        S.cone(Hd(6.4, -3.9, 0.4), Hd(6.9, -6.0, 0.8), 1.35 * SIZE, 1.05 * SIZE, 'tongue')
    # ears that stand, set wide, with the tips broken over forward. In a trot the tips bounce.
    fly = 0.9 * math.sin(2 * step + 0.6) if t is not None else 0.0
    for sg in (1, -1):
        root, mid, tip = (-1.0, 3.2, 2.9 * sg), (-1.6, 7.0, 4.2 * sg), (1.3, 6.3 + fly, 5.0 * sg)
        S.cone(Hd(*root), Hd(*mid), 2.3 * SIZE, 1.5 * SIZE, 'ear', 'ear%d' % sg, k=0.6)
        S.cone(Hd(*mid), Hd(*tip), 1.5 * SIZE, 0.9 * SIZE, 'ear', 'ear%d' % sg, k=0.6)

    # ---- long lean legs
    def leg(top, paw, side, knee):
        g = 'leg%d%d' % (side, int(top[0] > 0))
        z = 2.7 * side
        S.cone(G(top[0], top[1], z), G(knee[0], knee[1], z), 2.0 * SIZE, 1.35 * SIZE, 'coat', g, k=0.6)
        S.cone(G(knee[0], knee[1], z), G(paw[0], paw[1] + 0.6, z), 1.35 * SIZE, 1.1 * SIZE, 'coat', g, k=0.6)
        S.sphere(G(paw[0] + 0.5, paw[1], z), 1.4 * SIZE, 'under', g + 'paw')
        S.sphere(G(paw[0] + 1.3, paw[1] - 0.1, z), 1.2 * SIZE, 'under', g + 'paw')

    if sit:
        for sg in (1, -1):
            top = (chest[0] + 0.8, chest[1] - 2.8)
            leg(top, (chest[0] + 2.4, 1.3), sg, ((top[0] + chest[0] + 2.4) / 2 + 0.2, (top[1] + 1.3) / 2))
            # a haunch folded under him, the hind paw forward on the ground beside it
            S.sphere(G(rump[0] + 2.2, rump[1] - 0.8, 3.3 * sg), 3.3 * SIZE, 'coat', 'trunk', k=1.6)
            S.sphere(G(rump[0] + 5.0, 1.3, 3.8 * sg), 1.5 * SIZE, 'under', 'hind%d' % sg)
            S.sphere(G(rump[0] + 6.0, 1.2, 3.8 * sg), 1.3 * SIZE, 'under', 'hind%d' % sg)
    else:
        for sg in (1, -1):
            for front in (True, False):
                # a trot: the legs of a diagonal move together
                a = (step + (0 if (sg == 1) == front else math.pi)) if t is not None else None
                reach = 5.2 * math.sin(a) if a is not None else (0.5 if front else -0.6)
                lift = 3.0 * max(0.0, math.cos(a)) if a is not None else 0.0
                if front:
                    top = (chest[0] + 0.6, chest[1] - 2.4)
                    paw = (top[0] + 0.2 + reach, 1.3 + lift)
                    leg(top, paw, sg, ((top[0] + paw[0]) / 2 + 0.4 + 0.7 * lift, (top[1] + paw[1]) / 2))
                else:
                    top = (rump[0] + 0.4, rump[1] - 1.6)
                    paw = (top[0] - 1.6 + reach, 1.3 + lift)
                    # the hock: a hind leg bends back before it comes down
                    leg(top, paw, sg, ((top[0] + paw[0]) / 2 - 2.2, (top[1] + paw[1]) / 2 - 0.6))

    # ---- the tail: long and thin, carried up in a sickle, and it wags from side to side
    w = P['wag']
    if sit:
        pts = [(rump[0] - 2.8, rump[1] - 0.6, 0), (rump[0] - 6.2, rump[1] - 1.0, 2.0 * w), (rump[0] - 9.0, rump[1] + 0.6, 4.6 * w), (rump[0] - 10.4, rump[1] + 3.4, 7.2 * w)]
    else:
        pts = [(rump[0] - 2.8, rump[1] + 1.6, 0), (rump[0] - 6.0, rump[1] + 3.6, 1.4 * w), (rump[0] - 7.8, rump[1] + 7.2, 3.4 * w), (rump[0] - 6.6, rump[1] + 10.8, 5.2 * w)]
    radii = [1.55, 1.35, 1.15, 0.95]
    for k in range(3):
        S.cone(G(*pts[k]), G(*pts[k + 1]), radii[k] * SIZE, radii[k + 1] * SIZE, 'coat', 'tail', k=0.5)
    return S, dict(Hd=Hd, HC=HC)


def face(im, S, matpx, info, R, shift):
    """His eyes, painted where the turned head shows them: dark, with a glint."""
    px = im.load()
    centre = R @ info['HC'] + shift
    head = {S.matnames.index('coat'), S.matnames.index('under')}
    for sg in (1, -1):
        p = R @ info['Hd'](3.5, 1.0, 2.3 * sg) + shift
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
    """One frame of him, 56 by 52, the ground under his middle at row GROUND."""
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
