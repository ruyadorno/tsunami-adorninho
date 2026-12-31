"""What stands on the beach, along the seafront and in the market: this game's own, seen from its camera.

The parasols and chairs, the kiosks, the lifeguard post, the palm, the stalls of the market and
what the street is furnished with are made the way the people and the traffic are (sdf.py) and
seen from the same camera (topdown.py): a little from above, so that a roof, a table top and the
inside of a boat show. One unit is one game pixel across; what lies on the ground takes four
tenths of its depth in rows of the picture. Each stands with the front of its foot at the bottom
of its picture and its middle in the middle, which is how the game puts it down.

    python3 tools/art/furniture.py [name ...]     # a sheet of them into tools/art/out/mock/furniture.png

Model space: x is to the viewer's right, y is up with the ground at 0, z is toward the viewer.
"""
import math
import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image

import topdown
from models import R, WHITE
from paint import text
from sdf import Scene, finish, turn

SIN, COS = math.sin(math.radians(topdown.CAM)), math.cos(math.radians(topdown.CAM))

# Colours that more than one thing is made of: a ramp from dark to light, and how it is lit and outlined.
PAINTS = {
    'white': (WHITE, dict(gamma=0.8, outline='#5a6688')),
    'steel': (['#5a6478', '#8e9ab0', '#c4cede', '#f4f8ff'], dict(spec=0.8, outline='#2a3040')),
    'dark': (['#0c0c16', '#1a1a28', '#2c2c40', '#44445e'], dict(gamma=1.1, outline='#06060c')),
    'wood': (['#6a4418', '#96682a', '#c08e44', '#e8bc70'], dict(outline='#3e260a')),
    'bamboo': (['#7a5a1c', '#b08a34', '#d8b458', '#f4dc8c'], dict(outline='#4a360c')),
    'sand': (['#b88a48', '#dcb068', '#f0cc88', '#fce4ac'], dict(gamma=0.9, outline='#8a6430')),
    'red': (['#7a1016', '#c0242a', '#f04a40', '#ff9080'], dict(gamma=0.85, outline='#4a080c')),
    'blue': (['#123a8a', '#2060c8', '#4a90f0', '#9cc8ff'], dict(gamma=0.85, outline='#0a2258')),
    'yellow': (['#a8780a', '#e0aa14', '#ffd23c', '#fff0a0'], dict(gamma=0.85, outline='#6e4c04')),
    'pink': (['#9a1a54', '#de3c84', '#ff74ac', '#ffb8d4'], dict(gamma=0.85, outline='#5c0c30')),
    'orange': (['#a8400a', '#e06a12', '#ff9422', '#ffb850'], dict(gamma=0.85, outline='#6e2804')),
    'aqua': (['#0a6a74', '#16a4ac', '#40d4d0', '#a0f4e8'], dict(gamma=0.85, outline='#064248')),
    'green': (['#0e5a2a', '#1c8a40', '#3cb860', '#84e09a'], dict(gamma=0.85, outline='#083a1a')),
    'purple': (['#4a1a8a', '#7234c0', '#9c62e8', '#c8a4ff'], dict(gamma=0.85, outline='#2c0c58')),
    'cream': (['#b89a50', '#ecd07a', '#fff0a8', '#fffbe0'], dict(gamma=0.85, outline='#7a6226')),
    'leaf': (['#0e4a1c', '#1c7a2c', '#38a83c', '#74d458'], dict(gamma=0.9, outline='#08300f')),
    'coco': (['#1c5a14', '#2e8a20', '#52b838', '#8ae064'], dict(gamma=0.9, outline='#0e3a0a')),
    'gone': (['#000000', '#000000'], dict(outline='#3e260a')),
}


def between(v, a, b):
    return (v > a) & (v < b)


class Made:
    """Something being put together: its scene, what is painted onto its surfaces and what is written on it."""

    def __init__(self, *paints):
        self.S = Scene()
        self.rules, self.marks = [], []
        self.use(*paints)

    def use(self, *names, **named):
        """Materials: by their names in PAINTS, or `name='paint'` for another name of one of them."""
        for n in names:
            self.S.mat(n, PAINTS[n][0], **PAINTS[n][1])
        for n, p in named.items():
            self.S.mat(n, PAINTS[p][0], **PAINTS[p][1])

    def mat(self, name, ramp, **kw):
        self.S.mat(name, ramp, **kw)

    def rule(self, src, dst, where):
        """Whatever of `src` lies `where` (a test of x, y, z) is painted as `dst`. A later rule paints over what an earlier one painted."""
        self.rules.append(((src,) if isinstance(src, str) else tuple(src), dst, where))

    def write(self, s, x, y, z, col, on, font='tiny'):
        """Lettering on a face that looks at the viewer: its middle at x, the top of its capitals at y, on the materials `on`."""
        self.marks.append((s, x, y, z, col, (on,) if isinstance(on, str) else tuple(on), font))

    def shot(self, box, inner=3.2, lines=None, cut=('gone',), holes=(), ss=4, back=0.0):
        """
        The picture: `box` is (w, h, x0, y0) in view space, y up. What is made of a material in
        `cut` is cut away before the outline. `back` stands something tall further from the
        camera, which sees sixty units to either side of where the model's middle is.
        """
        S, rules = self.S, self.rules
        if 'gone' not in S.matnames:
            self.use('gone')

        def over(p, mat, names):
            x, y, z = p[..., 0], p[..., 1], p[..., 2]
            m = mat.copy()
            for srcs, dst, where in rules:
                m = np.where(np.isin(m, [names.index(s) for s in srcs]) & where(x, y, z), names.index(dst), m)
            return np.where(y < -0.05, names.index('gone'), m)        # nothing shows under the ground
        w, h, x0, y0 = box
        S.view, S.shift = R, np.array([0.0, 0.0, -back])
        out, matpx, dpx = S.render(w, h, x0, y0, ss=ss, overrides=over)
        for name in cut:
            gone = matpx == S.matnames.index(name)
            out[gone] = 0
            matpx[gone] = -1
        a = np.array(finish(S, out, matpx, dpx, inner=inner, self_lines=lines))
        for name in holes:
            a[matpx == S.matnames.index(name)] = 0
        for s, x, y, z, col, on, font in self.marks:
            layer = Image.new('RGBA', (w, h), (0, 0, 0, 0))
            text(layer, int(round(x - x0)), int(round((y0 + h) - (y * COS - z * SIN))), s, col, font, center=True)
            la = np.array(layer)
            ok = (la[..., 3] > 0) & np.isin(matpx, [S.matnames.index(n) for n in on])
            a[ok] = la[ok]
        return Image.fromarray(a, 'RGBA')


def legs(S, at, y, r, mat, splay=0.0, name='leg'):
    """A leg from the ground up to `y` under each (x, z) of `at`, its foot `splay` further out than its top."""
    for n, (x, z) in enumerate(at):
        S.cone((x + math.copysign(splay, x), 0.0 + r, z + math.copysign(splay, z)), (x, y, z), r, r, mat, '%s%d' % (name, n))


def gores(n, a, b, phase=0.0):
    """A rule for a round canopy: every other one of its `n` gores is `b`."""
    def where(x, y, z):
        return np.floor((np.arctan2(z, x) + math.pi + phase) / (2 * math.pi / n)) % 2 == 0
    return (a, b, where)


# ---------------------------------------------------------------- the beach
PARASOLS = ('red', 'blue', 'yellow', 'pink', 'orange', 'aqua')


def parasol(colour='red'):
    """A beach parasol: a wide canopy in eight gores, the colour and white by turns, seen a little from above."""
    m = Made('steel', 'white')
    m.use(a=colour)
    m.mat('under', PAINTS[colour][0][:2] + [PAINTS[colour][0][1]], outline=PAINTS[colour][1]['outline'])
    S, top = m.S, 37.0
    S.ell((0, top, 0), (24.0, 7.6, 24.0), 0.0, 'a', 'canopy')
    S.sphere((0, top + 7.8, 0), 1.5, 'steel', 'knob')
    S.cone((0, 0.8, 0), (0, top, 0), 1.1, 1.1, 'steel', 'pole')
    m.rule('a', 'white', gores(8, 'a', 'white', math.pi / 8)[2])
    m.rule(('a', 'white'), 'under', lambda x, y, z: y < top - 0.6)
    return m.shot((56, 56, -28, -12))


CHAIRS = {'chair': ('red', 'white'), 'chair-green': ('green', 'cream'), 'chair-blue': ('blue', 'white')}


def chair(name='chair'):
    """A folding beach chair: a wooden frame that crosses, and a striped sling for a seat and a back. It looks at the viewer, turned a little."""
    a, b = CHAIRS[name]
    m = Made('wood')
    m.use(a=a, b=b)
    S = m.S
    yw = 28.0
    rot = turn(yaw=yw)
    ax, az = rot @ np.array([1.0, 0, 0]), rot @ np.array([0, 0, 1.0])
    P = lambda x, y, z: ax * x + np.array([0, y, 0]) + az * z       # across, up, toward the viewer
    for sg in (1, -1):
        S.cone(P(sg * 7.0, 0.8, 5.5), P(sg * 7.0, 17.6, -6.5), 0.9, 0.9, 'wood', 'back%d' % sg)      # from the front foot up to the top of the back
        S.cone(P(sg * 7.0, 0.8, -5.5), P(sg * 7.0, 8.8, 6.5), 0.9, 0.9, 'wood', 'front%d' % sg)      # from the back foot up to the front of the seat
    S.cone(P(-7.0, 8.8, 6.5), P(7.0, 8.8, 6.5), 0.8, 0.8, 'wood', 'rail1')
    S.cone(P(-7.0, 17.6, -6.5), P(7.0, 17.6, -6.5), 0.8, 0.8, 'wood', 'rail2')
    # the sling: down from the front rail into the seat, and up the back
    for n, xx in enumerate(np.linspace(-5.6, 5.6, 7)):
        S.cone(P(xx, 8.7, 6.2), P(xx, 5.6, -1.6), 1.0, 1.0, 'a', 'sling', k=0.6)
        S.cone(P(xx, 5.6, -1.6), P(xx, 17.2, -6.2), 1.0, 1.0, 'a', 'sling', k=0.6)
    m.rule('a', 'b', lambda x, y, z: np.floor((x * ax[0] + z * ax[2] + 6.0) / 2.4) % 2 == 1)
    return m.shot((30, 34, -15, -6), inner=2.4)


def lounger():
    """A sun lounger, side on: a white frame, a blue mattress with a yellow end, its back raised."""
    m = Made('white', 'blue', 'yellow')
    S = m.S
    legs(S, [(-15, 5.5), (-15, -5.5), (2, 5.5), (2, -5.5), (17, 5.5), (17, -5.5)], 6.0, 0.8, 'white')
    S.slab((6.0, 6.4, 0), (13.0, 1.0, 7.0), 0.8, 'white', 'frame')
    S.slab((6.0, 8.2, 0), (13.0, 1.3, 6.4), 1.2, 'blue', 'bed')
    back = turn(roll=-38.0)
    S.slab((-11.6, 12.2, 0), (7.4, 1.0, 7.0), 0.8, 'white', 'frame2', rot=back)
    S.slab((-10.8, 13.6, 0), (7.2, 1.3, 6.4), 1.2, 'blue', 'bed2', rot=back)
    S.cone((-16.0, 6.0, 6.0), (-16.5, 16.0, 6.0), 0.7, 0.7, 'white', 'prop')
    m.rule('blue', 'yellow', lambda x, y, z: x > 9.0)
    return m.shot((48, 30, -24, -5), inner=2.4)


def isopor():
    """A cooler of white foam with a blue lid and a blue band, turned a little."""
    m = Made('white', 'blue')
    S, rot = m.S, turn(yaw=0.0)
    S.slab((0, 5.4, 0), (8.2, 5.2, 5.6), 0.9, 'white', 'box', rot=rot)
    S.slab((0, 11.6, 0), (8.9, 1.5, 6.3), 0.9, 'blue', 'lid', rot=rot)
    m.rule('white', 'blue', lambda x, y, z: between(y, 4.0, 6.2))
    return m.shot((24, 22, -12, -5), inner=2.0)


def table(colour='yellow'):
    """A plastic table of the beach bars with a chair at each end of it, and a bottle left on it."""
    m = Made('coco')
    m.use(a=colour)
    S = m.S
    S.slab((0, 15.0, 0), (10.5, 1.0, 9.5), 0.9, 'a', 'top')
    legs(S, [(-8.5, 7.5), (-8.5, -7.5), (8.5, 7.5), (8.5, -7.5)], 14.5, 1.0, 'a', splay=1.0)
    for sg in (1, -1):
        x = sg * 19.0
        S.slab((x, 9.0, 0), (5.0, 0.9, 5.6), 0.8, 'a', 'seat%d' % sg)
        S.slab((x + sg * 5.4, 15.5, 0), (0.9, 6.4, 5.6), 0.8, 'a', 'back%d' % sg, rot=turn(roll=sg * 8.0))
        legs(S, [(x - 4.2, 4.8), (x - 4.2, -4.8), (x + 4.2, 4.8), (x + 4.2, -4.8)], 8.6, 0.9, 'a', splay=0.6, name='c%d' % sg)
        for zz in (5.6, -5.6):
            S.cone((x - sg * 4.0, 13.0, zz), (x + sg * 5.0, 13.4, zz), 0.8, 0.8, 'a', 'arm%d%d' % (sg, zz))
            S.cone((x - sg * 4.0, 13.0, zz), (x - sg * 4.2, 9.4, zz), 0.8, 0.8, 'a', 'arm%d%d' % (sg, zz))
    # the gaps between the slats of each back
    m.rule('a', 'gone', lambda x, y, z: (np.abs(np.abs(x) - 24.6) < 2.4) & between(y, 12.4, 19.0) & (np.abs(np.abs(z) - 2.0) < 0.7))
    S.cone((1.0, 16.6, 0.5), (1.0, 20.6, 0.5), 1.7, 1.7, 'coco', 'bottle')
    S.cone((1.0, 21.0, 0.5), (1.0, 25.0, 0.5), 1.2, 0.6, 'coco', 'bottle', k=0.8)
    return m.shot((60, 40, -30, -8), inner=2.4, lines={'a': 3.0})


def bucket():
    """A child's bucket full of sand, and the spade stood in the sand beside it."""
    m = Made('blue', 'yellow', 'red', 'sand')
    S = m.S
    S.cone((0, 3.2, 0), (0, 9.0, 0), 3.2, 4.4, 'blue', 'pail')
    S.ring((0, 10.4, 0), 4.3, 1.0, 'yellow', 'rim')
    S.ell((0, 10.6, 0), (3.8, 2.4, 3.8), 0.0, 'sand', 'fill')
    S.cone((8.0, 1.0, 1.0), (9.4, 12.0, -1.0), 0.7, 0.7, 'red', 'spade')
    S.ell((7.8, 2.2, 1.2), (2.0, 2.8, 0.8), 0.0, 'red', 'spade', k=0.4)
    S.cone((8.2, 12.2, -1.0), (10.6, 12.0, -1.0), 0.8, 0.8, 'red', 'spade')
    return m.shot((26, 26, -9, -5), inner=2.0)


def heap():
    """A heap of sand somebody has dug."""
    m = Made('sand')
    S = m.S
    S.ell((0, 0.4, 0), (12.6, 6.4, 7.6), 0.0, 'sand', 'heap', k=1.6)
    S.ell((-5.0, 0.6, 2.0), (6.4, 4.2, 4.6), 0.0, 'sand', 'heap', k=1.6)
    S.ell((6.2, 0.4, 2.6), (5.2, 3.2, 3.8), 0.0, 'sand', 'heap', k=1.6)
    return m.shot((32, 18, -16, -5), inner=2.0)


def burrow():
    """A crab's hole in the sand, with the rim of what it dug out, and its two eyes at the door."""
    m = Made('sand', 'dark')
    m.mat('shell', ['#b83a18', '#e8642a', '#ff944a'], outline='#4e1008')
    S = m.S
    S.ring((0, 0.4, 0), 5.2, 1.6, 'sand', 'rim', squash=0.7)
    S.ell((0, 0.2, 0), (4.4, 0.7, 4.4), 0.0, 'dark', 'hole')
    for sg in (1, -1):
        S.cone((sg * 1.5, 0.6, 1.4), (sg * 1.7, 2.6, 1.4), 0.5, 0.5, 'shell', 'eye%d' % sg)
        S.sphere((sg * 1.7, 3.0, 1.4), 0.8, 'dark', 'pupil%d' % sg)
    return m.shot((20, 14, -10, -5), inner=1.6)


def _flag(S, at, tall, mat='red'):
    x, y, z = at
    S.cone((x, y, z), (x, y + tall, z), 0.45, 0.45, 'wood', 'mast')
    S.slab((x + 2.4, y + tall - 1.6, z), (2.4, 1.5, 0.4), 0.3, mat, 'pennant')


def _crown(S, at, r, mat='sand', name='crown'):
    """The top of a round tower: a cap a little wider than the tower."""
    x, y, z = at
    S.cone((x, y - 2.0, z), (x, y - 0.6, z), r + 1.3, r + 1.3, mat, name)


def castle():
    """A small sandcastle: one round tower on a mound, a paper flag on it."""
    m = Made('sand', 'wood', 'red', 'dark')
    S = m.S
    S.ell((0, 0.4, 0), (10.4, 5.0, 7.0), 0.0, 'sand', 'mound')
    S.cone((0, 4.0, 0), (0, 12.0, 0), 4.4, 3.8, 'sand', 'tower')
    _crown(S, (0, 15.0, 0), 3.4)
    m.rule('sand', 'dark', lambda x, y, z: (z > 3.0) & (np.abs(x) < 1.2) & between(y, 7.4, 11.0))
    _flag(S, (0, 15.4, 0), 7.0)
    return m.shot((26, 32, -13, -5), inner=2.0)


def castle_big():
    """A big sandcastle: a wall with a tower at each corner, a keep in the middle with a flag, a gate in front."""
    m = Made('sand', 'wood', 'red', 'dark')
    S = m.S
    S.ell((0, 0.2, 1.0), (21.0, 3.6, 11.0), 0.0, 'sand', 'mound')
    S.slab((0, 6.4, 0), (15.0, 6.0, 7.6), 1.0, 'sand', 'wall')
    for x in np.arange(-9.0, 9.1, 4.5):
        S.slab((x, 13.4, 7.0), (1.1, 1.1, 1.0), 0.4, 'sand', 'merlon%d' % x)
    for n, (x, z) in enumerate(((-15, 7), (15, 7), (-15, -7), (15, -7))):
        S.cone((x, 3.0, z), (x, 16.0, z), 4.4, 3.8, 'sand', 'tower%d' % n)
        _crown(S, (x, 19.2, z), 3.4, name='crown%d' % n)
    S.slab((0, 15.0, -1.5), (6.4, 7.0, 5.0), 1.0, 'sand', 'keep')
    for x in (-5.0, 0.0, 5.0):
        for z in (3.0, -5.6):
            S.slab((x, 23.0, z), (1.2, 1.1, 1.1), 0.4, 'sand', 'top%d%d' % (x, z))
    m.rule('sand', 'dark', lambda x, y, z: (z > 6.6) & (np.abs(x) < 3.2) & (y < 9.0 - np.abs(x) * 0.6) & (y > 0.8))
    m.rule('sand', 'dark', lambda x, y, z: (z > 3.0) & (np.abs(x) < 1.1) & between(y, 15.6, 19.4))
    _flag(S, (0, 22.6, -1.5), 9.0)
    return m.shot((46, 46, -23, -8), inner=2.4)


def canoa():
    """A fishing canoe pulled up on the sand, on its two chocks: LIBERDADE along her side, her benches and her boards seen from above."""
    m = Made('white', 'blue', 'red', 'wood')
    m.mat('inside', ['#7a5a34', '#a07c4c', '#c49c66'], outline='#4a3418')
    m.mat('bench', ['#b08a50', '#d8b070', '#f0d090'], outline='#4a3418')
    S = m.S
    for x in (-22, 22):
        S.slab((x, 1.6, 0), (2.6, 1.6, 9.0), 0.8, 'wood', 'chock%d' % x)
    S.box((0, 8.6, 0), (30.0, 5.6, 8.0), 3.0, 'white', 'hull', front=-0.75, back=-0.75, tuck=-0.3)
    top = 14.2
    # her side: a white rail, a blue band with her name, a red line, white under it
    m.rule('white', 'blue', lambda x, y, z: between(y, 5.0, 13.0))
    m.rule('white', 'red', lambda x, y, z: between(y, 2.8, 4.2))
    # seen from above: the inside of her, and three benches across it
    def well(x, y, z):
        t = np.clip(y - 3.0, 0, 11.2)
        return (y > top - 0.5) & (np.abs(x) < 30.0 + 0.75 * t - 3.4) & (np.abs(z) < 8.0 + 0.3 * t - 2.2)
    m.rule(('white', 'blue'), 'inside', well)
    m.rule('inside', 'bench', lambda x, y, z: (np.abs(x - 14.0) < 2.4) | (np.abs(x + 14.0) < 2.4) | (np.abs(x) < 2.4))
    m.write('LIBERDADE', 0.0, 12.3, 10.2, (255, 255, 255, 255), 'blue')
    return m.shot((84, 34, -42, -10), inner=3.0)


# ---------------------------------------------------------------- what stands tall on the beach
THATCH = ['#7a5a1c', '#a88430', '#cca850', '#e8cc7c']
SIGN = ['#c8c4b0', '#f0ecd8', '#fffef2']


def _thatch(m, src='thatch'):
    """Straw: darker strands down it."""
    m.rule(src, 'straw', lambda x, y, z: np.sin(x * 2.3 + np.sin(y * 0.9 + z * 0.4) * 1.6) + 0.5 * np.sin(x * 5.9 + z) > 0.72)


def kiosk_coco():
    """The coconut kiosk: a hip roof of thatch on bamboo posts, a teal counter with green coconuts on it, COCO GELADO on its board."""
    m = Made('bamboo', 'wood', 'coco', 'red')
    m.mat('teal', ['#0a5a5c', '#14888a', '#2cb4b0', '#70dcd0'], gamma=0.9, outline='#063a3c')
    m.mat('seam', ['#0a5a5c', '#0e6c6e'], outline='#063a3c')
    m.mat('inside', ['#06383c', '#0c5054', '#14686a'], outline='#042426')
    m.mat('shelf', ['#0e6c6e', '#18908c', '#34b0a8'], outline='#042426')
    m.mat('thatch', THATCH, gamma=0.9, outline='#4a360c')
    m.mat('straw', ['#5e4412', '#8a6a22', '#a88430'], outline='#4a360c')
    m.mat('sign', SIGN, outline='#5a5440')
    S = m.S
    # the back of it, with a shelf, and the counter in front
    S.slab((0, 21.0, -15.0), (35.0, 21.0, 2.0), 1.0, 'inside', 'wall')
    S.slab((0, 27.0, -11.6), (30.0, 1.0, 2.4), 0.6, 'shelf', 'shelf')
    for x in (-24, -17, -10, 14, 21):
        S.sphere((x, 30.6, -11.4), 3.0, 'coco', 'c%d' % x)
    S.slab((0, 9.0, 13.0), (35.0, 9.0, 5.4), 1.0, 'teal', 'counter')
    m.rule('teal', 'seam', lambda x, y, z: (np.abs(((x + 36.0) % 9.0) - 4.5) > 4.1) & (z > 17.0) & (y < 17.0))
    S.slab((0, 19.2, 13.0), (37.0, 1.2, 6.6), 0.8, 'wood', 'top')
    for n, (x, z) in enumerate(((-26, 12.5), (-19.5, 14.5), (-22.5, 9.5), (27, 13))):
        S.sphere((x, 23.2, z), 3.1, 'coco', 'n%d' % n)
    S.cone((27.0, 25.0, 13.0), (29.0, 30.0, 13.0), 0.5, 0.5, 'red', 'straw1')
    for n, (x, z) in enumerate(((-35, 17), (35, 17), (-35, -16), (35, -16))):
        S.cone((x, 1.0, z), (x, 45.0, z), 1.5, 1.5, 'bamboo', 'post%d' % n)
    # the roof: thatch, hipped, with a ragged eave
    S.box((0, 51.0, 0), (42.0, 7.0, 22.0), 2.0, 'thatch', 'roof', front=1.3, back=1.3, tuck=1.3)
    m.rule('thatch', 'gone', lambda x, y, z: y < 45.6 + 1.2 * np.sin(x * 1.9) * np.sin(x * 0.7 + 1.0) + 0.6 * np.sin(z * 2.1))
    _thatch(m)
    S.slab((0, 36.4, 18.4), (28.0, 4.4, 0.8), 0.6, 'sign', 'board')
    m.write('COCO GELADO', 0.0, 39.4, 19.2, (20, 110, 50, 255), 'sign')
    return m.shot((92, 76, -46, -12), inner=3.2, lines={'thatch': 3.4, 'inside': 3.4})


def kiosk_bar():
    """The Bar do Caramelo: a long red counter with ONÇA on its panels, bottles on the shelf, the day's board, and a striped roof with its name across the front."""
    m = Made('white', 'wood', 'red', 'yellow', 'coco', 'steel')
    m.mat('inside', ['#3a1c14', '#5e3020', '#7a4430'], outline='#22100a')
    m.mat('shelf', ['#8a4c30', '#b06a44', '#d08a5c'], outline='#22100a')
    m.mat('board', ['#10162c', '#1a2240', '#263058'], outline='#080c1c')
    m.mat('panel', ['#8a0c14', '#b0141c', '#d02428'], outline='#4a080c')
    m.mat('sign', ['#e0a010', '#ffc828', '#ffe060'], outline='#6e4c04')
    for n, ramp in (('b1', ['#0e5a2a', '#3cb860', '#84e09a']), ('b2', ['#a8400a', '#ff9422', '#ffd080']), ('b3', ['#7a1016', '#f04a40', '#ffb0a0']), ('b4', ['#123a8a', '#4a90f0', '#b0d4ff'])):
        m.mat(n, ramp, spec=0.6, outline=ramp[0])
    S = m.S
    S.slab((0, 24.0, -16.0), (53.0, 24.0, 2.0), 1.0, 'inside', 'wall')
    # bottles on two shelves, on the left; the board on the right
    for row, y in enumerate((12.6, 21.0)):
        S.slab((-24.0, y, -12.4), (24.0, 0.8, 2.2), 0.5, 'shelf', 'shelf%d' % row)
        for k, x in enumerate(np.arange(-45.0, -3.0, 5.2)):
            mat = ('b1', 'b2', 'b3', 'b4')[(k + row * 2) % 4]
            S.cone((x, y + 1.6, -12.2), (x, y + 4.4, -12.2), 1.5, 1.5, mat, 'btl%d%d' % (row, k))
            S.cone((x, y + 4.8, -12.2), (x, y + 6.8, -12.2), 0.9, 0.6, mat, 'btl%d%d' % (row, k), k=0.5)
    S.slab((27.0, 20.6, -13.2), (22.5, 8.2, 0.8), 0.6, 'board', 'menu')
    m.write('CAIPIRINHA', 27.0, 27.2, -12.4, (255, 255, 255, 255), 'board')
    m.write('PASTEL', 27.0, 20.2, -12.4, (255, 216, 60, 255), 'board')
    S.slab((0, 9.0, 13.5), (53.0, 9.0, 5.2), 1.0, 'red', 'counter')
    for x in (-27.0, 27.0):
        S.slab((x, 8.6, 18.6), (17.0, 5.4, 0.6), 0.5, 'panel', 'panel%d' % x)
        m.write('ONÇA', x, 11.4, 19.2, (255, 255, 255, 255), 'panel')
    S.slab((0, 19.2, 13.5), (55.0, 1.2, 6.6), 0.8, 'wood', 'top')
    for n, (x, z) in enumerate(((-54, 18), (54, 18), (-54, -17), (54, -17))):
        S.cone((x, 1.0, z), (x, 50.0, z), 1.4, 1.4, 'white', 'post%d' % n)
    # the roof, in stripes, and the name on its front
    S.slab((0, 53.0, 0), (58.0, 2.4, 22.0), 1.2, 'yellow', 'roof')
    m.rule('yellow', 'red', lambda x, y, z: (np.floor((x + 58.0) / 8.0) % 2 == 1) & (y > 54.8))
    S.slab((0, 49.6, 22.0), (58.0, 4.4, 0.9), 0.7, 'sign', 'name')
    m.write('BAR DO CARAMELO', 0.0, 52.6, 22.9, (190, 30, 30, 255), 'sign')
    return m.shot((124, 80, -62, -14), inner=3.2, lines={'inside': 3.4})


def posto():
    """The lifeguards' post: a yellow cabin up on white stilts, a red roof with POSTO 4 on it, a life ring by its window."""
    m = Made('white', 'red', 'yellow', 'dark')
    m.mat('glass', ['#2a2440', '#3c3458', '#5a5078'], spec=0.6, outline='#16122a')
    m.mat('sign', ['#a0141c', '#d02428', '#f04a40'], outline='#4a080c')
    m.mat('deck', ['#a8a090', '#d4ccba', '#f0ead8'], outline='#5a5440')
    S = m.S
    feet = ((-17, 13), (17, 13), (-17, -13), (17, -13))
    for n, (x, z) in enumerate(feet):
        S.cone((x * 1.18, 1.0, z * 1.18), (x, 42.0, z), 1.3, 1.3, 'white', 'stilt%d' % n)
    # the braces, crossed, on the side that looks at the viewer
    S.cone((-19.5, 6.0, 15.0), (17.0, 38.0, 13.0), 0.8, 0.8, 'white', 'x1')
    S.cone((19.5, 6.0, 15.0), (-17.0, 38.0, 13.0), 0.8, 0.8, 'white', 'x2')
    S.cone((-19.0, 22.0, -14.0), (19.0, 22.0, -14.0), 0.8, 0.8, 'white', 'x3')
    S.slab((0, 43.4, 0), (22.0, 1.6, 17.0), 1.0, 'deck', 'floor')
    for n, (x, z) in enumerate(((-21, 16), (21, 16))):
        S.cone((x, 44.0, z), (x, 52.0, z), 0.7, 0.7, 'white', 'rail%d' % n)
    S.cone((-21, 52.0, 16), (21, 52.0, 16), 0.8, 0.8, 'red', 'handrail')
    S.slab((0, 58.0, -3.0), (16.0, 13.0, 11.0), 1.2, 'yellow', 'cabin')
    m.rule('yellow', 'red', lambda x, y, z: between(y, 47.5, 51.0))
    m.rule('yellow', 'glass', lambda x, y, z: (z > 7.4) & between(x, -11.0, 4.0) & between(y, 56.0, 66.0))
    S.ring((10.0, 59.0, 8.6), 3.2, 1.3, 'red', 'ring', tilt=math.pi / 2)
    S.slab((0, 74.6, -1.0), (21.0, 3.8, 15.0), 1.4, 'sign', 'roof')
    m.rule('sign', 'white', lambda x, y, z: (y > 77.6) & (np.abs(x) < 18.6) & (np.abs(z + 1.0) < 12.6) & (np.floor((x + 21.0) / 6.0) % 2 == 1))
    m.write('POSTO 4', 0.0, 77.4, 14.0, (255, 255, 255, 255), 'sign')
    return m.shot((60, 100, -30, -10), inner=3.2, lines={'yellow': 3.4}, back=14.0)


def coqueiro():
    """A coconut palm: a ringed trunk that leans, and a crown of fronds that hang all round it, with its coconuts."""
    m = Made('coco')
    m.mat('trunk', ['#5e4420', '#8a6a34', '#b08e50', '#d0b074'], outline='#3a280e')
    m.mat('ring', ['#4a3416', '#6e5226', '#8a6a34'], outline='#3a280e')
    m.mat('leaf', ['#0e4a1c', '#1c7a2c', '#38a83c', '#74d458'], gamma=0.9, outline='#08300f')
    m.mat('leaf2', ['#0a3c16', '#146424', '#2a8e30', '#5cc048'], gamma=0.9, outline='#08300f')
    S = m.S
    # the trunk: a slow curve to the viewer's right, thinner as it goes up
    pts = [(0.0, 0.0), (2.0, 22.0), (6.0, 44.0), (11.5, 66.0), (17.0, 88.0)]
    for n in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[n], pts[n + 1]
        S.cone((x0, y0, 0), (x1, y1, 0), 4.2 - n * 0.55, 3.65 - n * 0.55, 'trunk', 'trunk', k=1.0)
    S.sphere((0, 1.0, 0), 5.2, 'trunk', 'trunk', k=1.5)
    m.rule('trunk', 'ring', lambda x, y, z: (y % 5.0 < 1.1) & (y > 4.0))
    top = np.array([17.4, 89.0, 0.0])
    for n, (dx, dz) in enumerate(((1.6, 2.4), (-1.8, 2.6), (0.4, 3.2))):
        S.sphere(top + np.array([dx * 1.6, -3.4, dz]), 2.9, 'coco', 'nut%d' % n)
    # the fronds: each goes out and up a little, then over, then hangs; the ones between them stand higher
    N = 14
    for n in range(N):
        a = n * 360.0 / N + 8.0
        high = n % 2 == 1
        at, mat = top.copy(), 'leaf2' if high else 'leaf'
        bends = ((-32.0, 5.5, 3.0), (-8.0, 5.5, 3.4), (20.0, 5.0, 2.8), (48.0, 4.6, 1.6)) if high else ((-12.0, 6.5, 3.4), (14.0, 6.5, 3.8), (42.0, 6.0, 3.2), (68.0, 5.6, 1.8))
        for seg, (droop, half, wide) in enumerate(bends):
            rot = turn(yaw=a, roll=droop)
            step = rot @ np.array([half, 0.0, 0.0])
            S.slab(at + step, (half + 0.8, 0.6, wide), 0.55, mat, 'frond%d' % n, k=1.6, rot=rot)
            at = at + 2 * step

    def leaflets(x, y, z):
        dx, dz = x - top[0], z - top[2]
        d = np.hypot(dx, dz)
        ang = np.degrees(np.arctan2(-dz, dx)) - 8.0
        off = np.radians(ang - np.round(ang / (360.0 / N)) * (360.0 / N))
        along = d + np.maximum(0.0, top[1] - y) * 0.9
        return (along > 6.0) & (along % 2.8 < 0.9) & (np.abs(d * np.sin(off)) > 2.1)
    m.rule(('leaf', 'leaf2'), 'gone', leaflets)
    S.sphere(top, 3.4, 'leaf2', 'heart')
    return m.shot((108, 132, -40, -8), inner=3.2, lines={'leaf': 3.4, 'leaf2': 3.4}, back=22.0)


def flag():
    """The flag of Brazil on a tall pole, stood in a little heap of sand. The pole is to the left of the middle of its picture, the cloth to the right."""
    m = Made('sand', 'steel')
    m.mat('green', ['#0a6a2c', '#12964a', '#2cb860'], outline='#06401a')
    m.mat('gold', ['#d8a810', '#ffd42c', '#ffe870'], outline='#06401a')
    m.mat('navy', ['#10308a', '#1c48b8', '#3468d8'], outline='#06401a')
    m.mat('band', ['#e8eef8', '#ffffff'], outline='#06401a')
    m.mat('pole', ['#6a4418', '#96682a', '#c08e44', '#e8bc70'], outline='#3e260a')
    S, px = m.S, -10.0
    S.ell((px, 0.2, 0), (5.0, 2.6, 3.6), 0.0, 'sand', 'heap')
    S.cone((px, 1.0, 0), (px, 100.0, 0), 1.0, 0.9, 'pole', 'pole')
    S.sphere((px, 101.4, 0), 1.6, 'gold', 'knob')
    cx, cy = px + 12.6, 91.0
    S.slab((cx, cy, 0), (11.6, 8.0, 0.5), 0.4, 'green', 'cloth')
    m.rule('green', 'gold', lambda x, y, z: np.abs(x - cx) / 9.6 + np.abs(y - cy) / 6.2 < 1.0)
    m.rule('gold', 'navy', lambda x, y, z: np.hypot(x - cx, y - cy) < 3.7)
    m.rule('navy', 'band', lambda x, y, z: np.abs((y - cy) - 0.9 + (x - cx) * 0.22 + (x - cx) ** 2 * 0.05) < 0.5)
    return m.shot((56, 112, -28, -6), inner=3.2, back=22.0)


def cart():
    """The ice lolly cart: a white box on two wheels with PICOLÉ on its blue band, a push bar, and a little parasol over it."""
    m = Made('white', 'steel', 'red', 'yellow', 'dark')
    m.mat('band', ['#123a8a', '#2060c8', '#4a90f0'], outline='#0a2258')
    m.mat('under', ['#7a1016', '#a01c20'], outline='#4a080c')
    S = m.S
    for z in (10.4, -10.4):
        S.wheel((-7.0, 5.0, z), 5.0, 1.6, 1.0, 'dark', 'tyre%d' % z)
        S.wheel((-7.0, 5.0, z + math.copysign(0.7, z)), 2.4, 1.4, 0.6, 'steel', 'hub%d' % z)
    S.cone((12.0, 1.0, 0), (12.0, 7.0, 0), 1.0, 1.0, 'steel', 'stand')
    S.slab((0, 14.6, 0), (16.0, 8.0, 9.0), 1.4, 'white', 'box')
    m.rule('white', 'band', lambda x, y, z: between(y, 8.6, 19.8) & (z > 8.4))
    m.write('PICOLÉ', 0.0, 16.4, 9.0, (255, 255, 255, 255), 'band')
    S.slab((-5.0, 23.0, 0), (6.0, 0.8, 6.0), 0.6, 'steel', 'lid')
    for z in (7.0, -7.0):
        S.cone((15.0, 19.0, z), (22.0, 24.0, z), 0.8, 0.8, 'steel', 'arm%d' % z)
    S.cone((22.0, 24.0, -7.0), (22.0, 24.0, 7.0), 0.9, 0.9, 'red', 'bar')
    top = 46.0
    S.cone((7.0, 22.0, -2.0), (7.0, top, -2.0), 0.8, 0.8, 'steel', 'pole')
    S.ell((7.0, top, -2.0), (15.0, 5.2, 15.0), 0.0, 'red', 'canopy')
    S.sphere((7.0, top + 5.4, -2.0), 1.1, 'steel', 'knob')
    m.rule('red', 'yellow', lambda x, y, z: (y > 30.0) & (np.floor((np.arctan2(z + 2.0, x - 7.0) + math.pi + math.pi / 8) / (math.pi / 4)) % 2 == 0))
    m.rule(('red', 'yellow'), 'under', lambda x, y, z: between(y, 38.0, top - 0.5))
    return m.shot((56, 68, -28, -10), inner=2.8)


# ---------------------------------------------------------------- the market and the street
STALLS = {
    'barraca-acai': ('AÇAÍ', 'purple', 'white', (110, 50, 190, 255)),
    'barraca-milho': ('MILHO', 'yellow', 'green', (200, 130, 10, 255)),
    'barraca-tapioca': ('TAPIOCA', 'orange', 'white', (220, 100, 20, 255)),
}


def barraca(name='barraca-acai'):
    """A stall of the street market: a striped awning that slopes to the front on four posts, a white counter with what it sells on it, and its name on a board."""
    word, a, b, ink = STALLS[name]
    m = Made('steel', 'white', 'wood', 'coco')
    m.use(a=a, b=b)
    m.mat('cloth', ['#8e9ab8', '#b4c0d6', '#d4dcec'], outline='#5a6688')
    m.mat('sign', SIGN, outline='#5a5440')
    m.mat('cup', ['#c8c4b0', '#f0ecd8', '#fffef2'], outline='#5a5440')
    m.mat('corn', ['#c88a0a', '#f4c020', '#ffe870'], outline='#7a5204')
    m.mat('acai', ['#3a1060', '#5e2496', '#8448c0'], outline='#22083c')
    S = m.S
    S.slab((0, 22.0, -15.4), (26.0, 22.0, 0.8), 0.6, 'cloth', 'backcloth')
    S.slab((0, 10.0, 11.0), (26.0, 10.0, 5.0), 1.0, 'white', 'counter')
    m.rule('white', 'a', lambda x, y, z: between(y, 3.0, 7.4) & (z > 14.0))
    S.slab((0, 20.6, 11.0), (27.4, 0.9, 6.0), 0.7, 'steel', 'top')
    # what it sells, in a row on the counter
    for k, x in enumerate(np.arange(-21.0, 21.1, 7.0)):
        if name == 'barraca-acai':
            S.cone((x, 22.4, 11.0), (x, 25.0, 11.0), 2.2, 2.8, 'cup', 'cup%d' % k)
            S.sphere((x, 26.4, 11.0), 2.4, 'acai', 'top%d' % k)
        elif name == 'barraca-milho':
            S.cone((x - 2.0, 23.0, 12.0), (x + 2.4, 23.4, 9.6), 1.5, 1.2, 'corn', 'cob%d' % k)
            S.cone((x - 2.2, 23.0, 12.2), (x - 4.0, 23.0, 13.2), 1.3, 0.5, 'coco', 'husk%d' % k)
        else:
            S.ell((x, 22.6, 11.0), (3.0, 0.9, 2.6), 0.0, 'cup', 'disc%d' % k)
            S.ell((x + 0.4, 23.4, 10.6), (2.0, 0.8, 1.7), 0.0, 'corn', 'fill%d' % k)
    for n, (x, z, tall) in enumerate(((-27, 16, 43.0), (27, 16, 43.0), (-27, -16, 50.0), (27, -16, 50.0))):
        S.cone((x, 1.0, z), (x, tall, z), 1.1, 1.1, 'steel', 'post%d' % n)
    # the awning: canvas that slopes to the front, and the scalloped edge that hangs from it
    S.slab((0, 48.0, 0), (30.0, 0.9, 19.6), 0.8, 'a', 'awning', rot=turn(pitch=11.0))
    S.slab((0, 41.6, 19.6), (30.0, 3.0, 0.6), 0.5, 'a', 'edge')
    m.rule('a', 'b', lambda x, y, z: (np.floor((x + 30.0) / 7.5) % 2 == 1) & (y > 36.0))
    m.rule(('a', 'b'), 'gone', lambda x, y, z: (z > 18.6) & between(y, 36.0, 40.6) & (y < 38.6 + 2.0 * np.abs(np.cos((x + 30.0) * math.pi / 7.5))))
    S.slab((0, 31.0, 16.4), (18.0, 5.4, 0.7), 0.5, 'sign', 'board')
    m.rule('sign', 'a', lambda x, y, z: (np.abs(x) > 16.8) | (np.abs(y - 31.0) > 4.5))
    m.write(word, 0.0, 32.9, 17.2, ink, 'sign')      # room over the capitals for the accent of AÇAÍ
    return m.shot((68, 72, -34, -12), inner=3.0, lines={'cloth': 3.4})


def banca():
    """The newsstand: a green box with its front open on rows of magazines, a roof that juts out, BANCA over it."""
    m = Made('white')
    m.mat('green', ['#0a3a22', '#125a34', '#1c7a48', '#3ca068'], gamma=0.9, outline='#06241a')
    m.mat('rack', ['#06241a', '#0a3020', '#0e3c28'], outline='#06241a')
    m.mat('sign', SIGN, outline='#5a5440')
    mags = (['#a82418', '#e0503a'], ['#1c8a40', '#58c070'], ['#2060c8', '#6aa4f0'], ['#e0aa14', '#ffe070'], ['#c8c4b0', '#f4f0dc'], ['#7234c0', '#b088f0'], ['#e06a12', '#ffa850'])
    for k, ramp in enumerate(mags):
        m.mat('mag%d' % k, ramp, outline='#06241a')
    S = m.S
    S.slab((0, 21.0, -2.0), (30.0, 21.0, 15.0), 1.2, 'green', 'body')
    front = lambda x, y, z: (z > 12.4) & (np.abs(x) < 26.6) & between(y, 7.0, 38.6)
    m.rule('green', 'rack', front)
    for k in range(len(mags)):
        def cover(x, y, z, k=k):
            col, row = np.floor((x + 26.6) / 5.9), np.floor((y - 7.0) / 7.9)
            inx, iny = (x + 26.6) % 5.9, (y - 7.0) % 7.9
            return (((col * 3 + row * 5 + col * row) % len(mags)) == k) & between(inx, 0.9, 5.2) & between(iny, 1.4, 7.0)
        m.rule('rack', 'mag%d' % k, cover)
    S.slab((0, 45.0, 1.0), (33.0, 1.8, 19.6), 1.0, 'green', 'roof')
    S.slab((0, 48.6, 21.4), (17.0, 4.4, 0.7), 0.5, 'sign', 'name')
    m.write('BANCA', 0.0, 51.6, 22.2, (18, 90, 52, 255), 'sign')
    return m.shot((74, 72, -37, -12), inner=3.2, lines={'green': 3.4})


def bus_stop():
    """A bus shelter: a flat roof on four posts, a pane of glass behind with a poster of the beach on it, and a bench."""
    m = Made('steel', 'wood', 'white')
    m.mat('roof', ['#7c86a0', '#a8b2c8', '#d0d8e8', '#f0f4fc'], outline='#444c64')
    m.mat('glass', ['#8cc4dc', '#b4dcec', '#d8f0f8'], spec=0.5, outline='#4a7a94')
    m.mat('frame', ['#1a2240', '#263058'], outline='#10162c')
    m.mat('sky', ['#58b4e8', '#8cd0f4'], outline='#10162c')
    m.mat('sea', ['#1c78c0', '#3c9ce0'], outline='#10162c')
    m.mat('shore', ['#e8c880', '#f8e0a4'], outline='#10162c')
    m.mat('sun', ['#fff4b0', '#ffffe0'], outline='#10162c')
    m.mat('seat', ['#c08a14', '#e8b02c', '#ffd458'], outline='#6e4c04')
    S = m.S
    S.slab((0, 24.0, -14.6), (36.0, 17.0, 0.6), 0.4, 'glass', 'pane')
    S.slab((-17.0, 25.0, -13.6), (12.5, 12.0, 0.6), 0.4, 'frame', 'poster')
    inside = lambda x, y, z: (np.abs(x + 17.0) < 11.0) & (np.abs(y - 25.0) < 10.4)
    m.rule('frame', 'sky', inside)
    m.rule('sky', 'sea', lambda x, y, z: y < 26.0)
    m.rule('sea', 'shore', lambda x, y, z: y < 20.4 + 1.2 * np.sin(x * 0.5))
    m.rule('sky', 'sun', lambda x, y, z: np.hypot(x + 11.0, y - 31.6) < 2.6)
    S.slab((15.0, 9.4, -4.0), (15.0, 1.1, 4.4), 0.8, 'seat', 'bench')
    legs(S, [(3.0, -1.0), (3.0, -7.0), (27.0, -1.0), (27.0, -7.0)], 8.6, 1.0, 'steel', name='b')
    for n, (x, z) in enumerate(((-37, 14), (37, 14), (-37, -15), (37, -15))):
        S.cone((x, 1.0, z), (x, 45.0, z), 1.3, 1.3, 'steel', 'post%d' % n)
    S.slab((0, 46.6, 0), (40.0, 1.6, 17.6), 1.0, 'roof', 'roof')
    return m.shot((88, 72, -44, -12), inner=3.2, lines={'roof': 3.4})


BUNTING = ('red', 'yellow', 'aqua', 'pink', 'green')


def feira_sign():
    """The gate of the street market: FEIRA LIVRE on a board between two posts, and a string of little flags under it."""
    m = Made('steel', *BUNTING)
    m.mat('sign', ['#e8d070', '#fff0a0', '#fffbd8'], outline='#1c6a34')
    m.mat('edge', ['#12703a', '#1c9a50', '#3cc070'], outline='#0a4020')
    m.mat('cloth', ['#ffffff', '#ffffff'], outline='#5a6688')
    S = m.S
    for x in (-30.0, 30.0):
        S.cone((x, 1.0, 0), (x, 60.0, 0), 1.3, 1.3, 'steel', 'post%d' % x)
    S.slab((0, 55.0, 0.6), (32.0, 6.4, 1.0), 0.8, 'edge', 'board')
    m.rule('edge', 'sign', lambda x, y, z: (np.abs(x) < 30.2) & (np.abs(y - 55.0) < 4.7) & (z > 1.0))
    m.write('FEIRA LIVRE', 0.0, 57.6, 1.8, (22, 110, 56, 255), 'sign')
    S.slab((0, 42.4, 0), (29.0, 3.2, 0.4), 0.2, 'cloth', 'flags')
    S.cone((-30.0, 45.6, 0), (30.0, 45.6, 0), 0.4, 0.4, 'steel', 'string')
    u = lambda x: ((x + 29.0) % 7.25) - 3.625
    m.rule('cloth', 'gone', lambda x, y, z: np.abs(u(x)) > (y - 39.2) / 6.4 * 3.4)
    for k, colour in enumerate(BUNTING):
        m.rule('cloth', colour, lambda x, y, z, k=k: np.floor((x + 29.0) / 7.25) % len(BUNTING) == k)
    return m.shot((72, 74, -36, -6), inner=3.0, back=8.0)


def varal():
    """Beach towels on a line between two bamboo poles, across the way."""
    m = Made('bamboo', 'pink', 'yellow', 'green', 'white', 'aqua', 'blue', 'steel')
    m.mat('navy', ['#10308a', '#1c48b8', '#3468d8'], outline='#0a2258')
    S, line = m.S, 30.0
    for x in (-35.0, 35.0):
        S.cone((x, 1.0, 0), (x, 34.0, 0), 1.4, 1.2, 'bamboo', 'pole%d' % x)
    S.cone((-35.0, line, 0), (35.0, line, 0), 0.4, 0.4, 'steel', 'line')
    hang = (-23.5, -8.0, 7.5, 23.0)
    for k, (x, mat) in enumerate(zip(hang, ('pink', 'green', 'white', 'blue'))):
        S.slab((x, line - 10.6, 0.3), (6.9, 10.8, 0.45), 0.4, mat, 'towel%d' % k)
    cy = line - 10.6
    m.rule('pink', 'yellow', lambda x, y, z: between(np.hypot(x - hang[0], y - cy), 2.0, 4.4))
    m.rule('green', 'yellow', lambda x, y, z: np.abs(x - hang[1]) / 5.4 + np.abs(y - cy) / 7.6 < 1.0)
    m.rule('yellow', 'navy', lambda x, y, z: np.hypot(x - hang[1], y - cy) < 2.6)
    m.rule('white', 'aqua', lambda x, y, z: (np.abs(x - hang[2]) < 7.2) & (np.floor((y - cy + 11.0) / 3.1) % 3 == 0) & (y < line - 1.0))
    m.rule('white', 'yellow', lambda x, y, z: (np.abs(x - hang[2]) < 7.2) & (np.floor((y - cy + 11.0) / 3.1) % 3 == 1) & (y < line - 1.0))
    m.rule('blue', 'pink', lambda x, y, z: (np.hypot(((x - hang[3] + 7.0) % 7.0) - 3.5, ((y - cy + 10.5) % 7.0) - 3.5) < 1.9))
    return m.shot((84, 46, -42, -6), inner=3.0)


def boards():
    """Three surfboards stood in the sand against a bamboo rail."""
    m = Made('bamboo', 'yellow', 'aqua', 'pink', 'white')
    S = m.S
    for x in (-15.0, 15.0):
        S.cone((x, 1.0, -3.0), (x, 34.0, -3.0), 1.3, 1.2, 'bamboo', 'post%d' % x)
    S.cone((-16.0, 30.0, -3.0), (16.0, 30.0, -3.0), 1.1, 1.1, 'bamboo', 'rail')
    for k, (x, mat, lean) in enumerate(((-9.6, 'yellow', -3.0), (0.0, 'aqua', 1.0), (9.6, 'pink', 4.0))):
        rot = turn(roll=lean, pitch=-9.0)
        c = np.array([x, 27.0 + (k == 1) * -2.0, 0.6])
        S.slab(c, (4.9, 26.0 - (k == 1) * 2.0, 0.9), 0.9, mat, 'board%d' % k, rot=rot)
        # a board comes to a point at each end
        m.rule(mat, 'gone', lambda x_, y_, z_, c=c, tall=26.0 - (k == 1) * 2.0, rot=rot: _pointed(x_, y_, z_, c, rot, tall))
        m.rule(mat, 'white', lambda x_, y_, z_, c=c, rot=rot: np.abs(((np.stack([x_, y_, z_], -1) - c) @ rot)[..., 0]) < 0.75)
    return m.shot((44, 66, -22, -8), inner=3.0)


def _pointed(x, y, z, c, rot, tall):
    """Outside the outline of a surfboard: where a slab `tall` high and five wide has to be cut away."""
    q = (np.stack([x, y, z], -1) - c) @ rot
    t = np.clip(np.abs(q[..., 1]) / tall, 0, 1)
    return np.abs(q[..., 0]) > 4.9 * np.sqrt(np.clip(1 - t ** 2.6, 0, 1))


def stack_red():
    """Plastic chairs of the bar, red, stacked one in the other."""
    m = Made('red')
    S = m.S
    legs(S, [(-6.0, 5.6), (-6.0, -5.6), (6.4, 5.6), (6.4, -5.6)], 9.0, 0.9, 'red', splay=0.8)
    for k in range(5):
        y = 9.4 + 3.4 * k
        S.slab((0.4, y, 0), (6.6, 0.8, 6.4), 0.7, 'red', 'seat%d' % k)
        S.slab((-6.6 - 0.25 * k, y + 7.0, 0), (0.8, 6.6, 6.4), 0.7, 'red', 'back%d' % k, rot=turn(roll=-8.0))
        for z in (6.2, -6.2):
            S.cone((-6.0, y + 4.4, z), (5.6, y + 4.0, z), 0.75, 0.75, 'red', 'arm%d%d' % (k, z))
            S.cone((5.6, y + 4.0, z), (6.0, y + 0.6, z), 0.75, 0.75, 'red', 'arm%d%d' % (k, z))
    return m.shot((28, 50, -14, -8), inner=2.2, lines={'red': 2.6})


def crates(tall=1):
    """A crate of bottles from the bar, or two of them one on the other: yellow, and red, with the bottle tops showing."""
    m = Made('dark', 'steel')
    paints = ('yellow',) if tall == 1 else ('red', 'red')
    m.use(*set(paints))
    S = m.S
    for k, mat in enumerate(paints):
        y0 = k * 10.4
        S.slab((0, y0 + 5.4, 0), (9.6, 5.2, 7.4), 0.9, mat, 'crate%d' % k)
        m.rule(mat, 'dark', lambda x, y, z, y0=y0: (z > 6.6) & between(y, y0 + 4.2, y0 + 7.8) & (np.abs(((x + 9.0) % 6.0) - 3.0) < 2.0) & (np.abs(x) < 8.6))
    top = len(paints) * 10.4 - 0.2
    m.rule(paints[-1], 'dark', lambda x, y, z: (y > top - 0.4) & (np.abs(x) < 8.2) & (np.abs(z) < 6.0))
    m.rule('dark', 'steel', lambda x, y, z: (y > top - 0.4) & (np.hypot(((x + 8.2) % 4.1) - 2.05, ((z + 6.0) % 4.0) - 2.0) < 1.15))
    return m.shot((26, 36, -13, -6), inner=2.2)


def cone():
    """A traffic cone: orange, a white band round it."""
    m = Made('orange', 'white')
    S = m.S
    S.slab((0, 1.0, 0), (5.2, 1.0, 5.2), 0.7, 'orange', 'foot')
    S.cone((0, 2.4, 0), (0, 13.4, 0), 3.6, 0.9, 'orange', 'cone')
    m.rule('orange', 'white', lambda x, y, z: between(y, 6.6, 9.6))
    return m.shot((16, 22, -8, -5), inner=2.0)


def barrier():
    """A road barrier: two boards in orange and white stripes on trestle legs, a warning lamp on it."""
    m = Made('orange', 'white', 'dark')
    m.mat('lamp', ['#e88a10', '#ffc040', '#fff0a0'], spec=0.8, gamma=0.7, outline='#6a3400')
    S = m.S
    for x in (-12.0, 12.0):
        S.cone((x, 1.0, 5.0), (x, 23.0, 0.0), 1.0, 1.0, 'dark', 'leg%da' % x)
        S.cone((x, 1.0, -5.0), (x, 23.0, 0.0), 1.0, 1.0, 'dark', 'leg%db' % x)
    S.slab((0, 19.4, 0.8), (15.6, 3.6, 0.8), 0.6, 'white', 'board1')
    S.slab((0, 9.6, 3.0), (15.6, 2.8, 0.8), 0.6, 'white', 'board2')
    m.rule('white', 'orange', lambda x, y, z: np.floor((x + y) / 4.6) % 2 == 0)
    S.sphere((-9.0, 25.4, 0.4), 2.3, 'lamp', 'lamp')
    return m.shot((38, 36, -19, -7), inner=2.4)


def hydrant():
    """A fire hydrant: red, a round cap, an outlet on each side with a yellow cover."""
    m = Made('red', 'yellow')
    S = m.S
    S.cone((0, 1.2, 0), (0, 1.8, 0), 5.0, 5.0, 'red', 'foot')
    S.cone((0, 3.0, 0), (0, 13.0, 0), 3.7, 3.5, 'red', 'body')
    S.cone((0, 13.4, 0), (0, 13.8, 0), 4.6, 4.6, 'red', 'collar')
    S.sphere((0, 15.6, 0), 3.6, 'red', 'cap')
    S.cone((0, 19.0, 0), (0, 20.0, 0), 1.3, 1.3, 'yellow', 'nut')
    S.cone((-6.4, 10.0, 0), (6.4, 10.0, 0), 2.2, 2.2, 'red', 'arms')
    for sg in (1, -1):
        S.cone((sg * 7.0, 10.0, 0), (sg * 7.8, 10.0, 0), 2.4, 2.4, 'yellow', 'cover%d' % sg)
    S.cone((0, 9.0, 3.4), (0, 9.0, 4.6), 2.0, 2.0, 'yellow', 'front')
    return m.shot((22, 30, -11, -6), inner=2.2)


def vendor_table():
    """A table of the market under a red cloth: cabbages and oranges in a row on it."""
    m = Made('red', 'yellow', 'dark', 'orange')
    m.mat('cabbage', ['#1c6a24', '#2e9a34', '#58c450', '#98e880'], gamma=0.9, outline='#0e3a12')
    m.mat('vein', ['#58c450', '#b8f0a0'], outline='#0e3a12')
    S = m.S
    legs(S, [(-29.0, 6.0), (29.0, 6.0), (-29.0, -6.0), (29.0, -6.0)], 4.0, 1.2, 'dark')
    S.slab((0, 9.4, 0), (32.0, 6.4, 7.6), 1.0, 'red', 'cloth')
    m.rule('red', 'yellow', lambda x, y, z: between(y, 12.6, 13.8) | (between(y, 2.8, 4.0) & (z > 6.8)))
    for k, x in enumerate((-24.0, -8.0, 8.0, 24.0)):
        S.sphere((x, 19.2, -0.6), 4.6, 'cabbage', 'cab%d' % k)
        m.rule('cabbage', 'vein', lambda x_, y_, z_, x=x: (np.abs(np.sin(np.arctan2(z_ + 0.6, x_ - x) * 2.5 + (y_ - 19.0) * 0.5)) < 0.16) & (y_ > 17.0))
    for k, x in enumerate((-16.0, 0.0, 16.0)):
        S.sphere((x - 1.6, 17.8, 2.6), 2.3, 'orange', 'or%da' % k)
        S.sphere((x + 1.8, 17.8, 1.4), 2.3, 'orange', 'or%db' % k)
        S.sphere((x, 18.0, -2.6), 2.3, 'orange', 'or%dc' % k)
    return m.shot((72, 36, -36, -8), inner=2.4)


def plant():
    """A plant in a clay pot: long leaves that stand up and fall outward."""
    m = Made()
    m.mat('clay', ['#8a3c1c', '#b85a2c', '#dc7c44', '#f4a470'], outline='#5a240e')
    m.mat('earth', ['#3a2414', '#4e3220'], outline='#22140a')
    m.mat('leaf', ['#0e4a1c', '#1c7a2c', '#38a83c', '#74d458'], gamma=0.9, outline='#08300f')
    m.mat('leaf2', ['#145a20', '#249434', '#4cc04c', '#90e070'], gamma=0.9, outline='#08300f')
    S = m.S
    S.cone((0, 4.8, 0), (0, 10.4, 0), 4.8, 5.6, 'clay', 'pot')
    S.ring((0, 11.6, 0), 5.6, 1.2, 'clay', 'rim')
    S.ell((0, 11.8, 0), (5.0, 1.4, 5.0), 0.0, 'earth', 'earth')
    for k in range(11):
        a = math.radians(k * 360.0 / 11 + 12.0)
        out = 4.0 + 5.4 * ((k * 7) % 4) / 3.0
        tall = 30.0 - out * 1.0
        tip = (math.cos(a) * out * 1.5, tall, -math.sin(a) * out * 1.1)
        mid = (math.cos(a) * out * 0.6, 12.0 + (tall - 12.0) * 0.6, -math.sin(a) * out * 0.45)
        mat = 'leaf' if k % 2 else 'leaf2'
        S.cone((math.cos(a) * 1.4, 12.0, -math.sin(a) * 1.4), mid, 1.5, 1.7, mat, 'l%d' % k, k=0.5)
        S.cone(mid, tip, 1.7, 0.4, mat, 'l%d' % k, k=0.5)
    return m.shot((30, 42, -15, -6), inner=2.4, lines={'leaf': 3.0, 'leaf2': 3.0})


def wet_sign():
    """A yellow board that stands open on the pavement: mind the wet floor."""
    m = Made('yellow', 'dark')
    S = m.S
    S.slab((0, 8.6, 2.0), (5.2, 8.6, 0.6), 0.5, 'yellow', 'front', rot=turn(pitch=-13.0))
    S.slab((0, 8.6, -2.0), (5.2, 8.6, 0.6), 0.5, 'yellow', 'rear', rot=turn(pitch=13.0))
    S.cone((-3.0, 17.4, 0), (3.0, 17.4, 0), 1.0, 1.0, 'yellow', 'top')
    m.rule('yellow', 'dark', lambda x, y, z: (z > 0.6) & (np.abs(x) < 0.9) & (between(y, 7.4, 13.0) | between(y, 4.2, 6.0)))
    m.rule('yellow', 'gone', lambda x, y, z: (y < 2.4) & (np.abs(x) < 2.6))
    return m.shot((18, 26, -9, -6), inner=2.0)


MODELS = {
    'castle': (1, lambda i: castle()),
    'castle-big': (1, lambda i: castle_big()),
    'lounger': (1, lambda i: lounger()),
    'isopor': (1, lambda i: isopor()),
    'table-yellow': (1, lambda i: table('yellow')),
    'table-red': (1, lambda i: table('red')),
    'bucket': (1, lambda i: bucket()),
    'heap': (1, lambda i: heap()),
    'burrow': (1, lambda i: burrow()),
    'canoa': (1, lambda i: canoa()),
    'kiosk-coco': (1, lambda i: kiosk_coco()),
    'kiosk-bar': (1, lambda i: kiosk_bar()),
    'posto': (1, lambda i: posto()),
    'coqueiro': (1, lambda i: coqueiro()),
    'flag': (1, lambda i: flag()),
    'cart': (1, lambda i: cart()),
    'banca': (1, lambda i: banca()),
    'bus-stop': (1, lambda i: bus_stop()),
    'feira-sign': (1, lambda i: feira_sign()),
    'varal': (1, lambda i: varal()),
    'boards': (1, lambda i: boards()),
    'stack-red': (1, lambda i: stack_red()),
    'crates-1': (1, lambda i: crates(1)),
    'crates-2': (1, lambda i: crates(2)),
    'cone': (1, lambda i: cone()),
    'barrier': (1, lambda i: barrier()),
    'hydrant': (1, lambda i: hydrant()),
    'vendor-table': (1, lambda i: vendor_table()),
    'plant': (1, lambda i: plant()),
    'wet-sign': (1, lambda i: wet_sign()),
}
for _n in STALLS:
    MODELS[_n] = (1, lambda i, n=_n: barraca(n))
for _c in PARASOLS:
    MODELS['parasol-' + _c] = (1, lambda i, c=_c: parasol(c))
for _n in CHAIRS:
    MODELS[_n] = (1, lambda i, n=_n: chair(n))
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'frames')


def _one(job):
    name, i, path = job
    if not os.path.exists(path):
        MODELS[name][1](i).save(path)
    return path


def frames(folder=OUT, names=None):
    """
    Every one of them, cut to its picture: the middle of the model stays in the middle, and the
    bottom row is the front of its foot. Rendered once into the folder and kept: delete
    `f-<name>-*.png` there after changing a model.
    """
    os.makedirs(folder, exist_ok=True)
    names = names or list(MODELS)
    jobs = [(name, i, os.path.join(folder, 'f-%s-%d.png' % (name, i))) for name in names for i in range(MODELS[name][0])]
    with Pool(os.cpu_count()) as pool:
        pool.map(_one, jobs, chunksize=1)
    got = {}
    for name in names:
        n = MODELS[name][0]
        full = [Image.open(os.path.join(folder, 'f-%s-%d.png' % (name, i))).convert('RGBA') for i in range(n)]
        boxes = [im.getbbox() for im in full]
        mid = full[0].width // 2
        half = max(max(mid - b[0], b[2] - mid) for b in boxes)
        box = (mid - half, min(b[1] for b in boxes), mid + half, max(b[3] for b in boxes))
        for i, im in enumerate(full):
            got['%s-%d' % (name, i) if n > 1 else name] = im.crop(box)
    return got


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    want = sys.argv[1:] or None
    for name in (want or list(MODELS)):
        for i in range(MODELS[name][0]):
            path = os.path.join(OUT, 'f-%s-%d.png' % (name, i))
            if os.path.exists(path):
                os.remove(path)
    got = frames(names=want)
    pad, k, wide = 4, 4, 470
    rows, row, x = [], [], pad
    for name, im in got.items():
        print(name, im.size)
        if row and x + im.width + pad > wide:
            rows.append(row)
            row, x = [], pad
        row.append(im)
        x += im.width + pad
    rows.append(row)
    h = sum(max(im.height for im in r) + pad for r in rows) + pad
    sheet = Image.new('RGBA', (wide, h), (249, 228, 171, 255))
    y = pad
    for r in rows:
        tall = max(im.height for im in r)
        x = pad
        for im in r:
            sheet.alpha_composite(im, (x, y + tall - im.height))
            x += im.width + pad
        y += tall + pad
    out = os.path.join(here, 'out', 'mock', 'furniture.png')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sheet.resize((sheet.width * k, sheet.height * k), Image.NEAREST).save(out)
