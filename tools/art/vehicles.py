"""The traffic, as models of this game's own: a Fusca, a hatchback, a Kombi, a pickup, the coach
of the coast road, and the beach buggy that crosses the sand.

They are made the way the people and their bicycles are (sdf.py: round shapes, colour ramps, an
outline in a dark tone of their own paint) and seen from the same camera (topdown.py), side on
and going the viewer's right. Whoever drives is one of the people (td_anims.PEOPLE), sitting in
it: seen through the glass of a car, and out in the open in the buggy.

    python3 tools/art/vehicles.py [name ...]     # a sheet of every frame into tools/art/out/mock/vehicles.png

They are toy cars for the people of this game, who are two heads tall: short, tall in the
cabin, with windows a head fits in. One unit is one game pixel, as for the people.

Model space: x is the way it goes, y is up with the road at 0, z is toward the viewer.
"""
import math
import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image

import adorninho as A
import td_anims
import topdown
from paint import text
from sdf import Scene, finish

R, _ = topdown.view_matrix(0.0, topdown.CAM)
SIN, COS = math.sin(math.radians(topdown.CAM)), math.cos(math.radians(topdown.CAM))

PAINT = {
    'blue': ['#16306e', '#2450a4', '#3c7cd8', '#6cacf4', '#b4dcff'],
    'yellow': ['#8a5200', '#c88000', '#f4ae10', '#ffd44a', '#fff2a4'],
    'white': ['#7c86a4', '#aab4cc', '#d4dcec', '#f0f4fc', '#ffffff'],
    'red': ['#5a0e16', '#901c22', '#c8342c', '#ec6448', '#ffa888'],
    'green': ['#0a4a2c', '#107a44', '#1eaa5c', '#52d480', '#a8f4b8'],
    'orange': ['#7a2c06', '#b84c0c', '#ec7818', '#ffa844', '#ffd89a'],
    'cream': ['#a89880', '#cfc2a8', '#ece2cc', '#fbf5e4', '#ffffff'],
    'teal': ['#06323a', '#0c5560', '#148a94', '#2cc0c0', '#8cf0e4'],
    'pearl': ['#6c7694', '#8c98b4', '#a8b4cc', '#bec8dc', '#d2daea'],
}
GLASS = ['#1c2c4c', '#2c4c74', '#4878a4', '#84b8d8', '#dcf4ff']


class Car:
    """A vehicle being put together: its scene, what is painted onto its surfaces, and who sits in it."""

    def __init__(self, paint, trim='cream', lift=0.0, turn=0.0):
        S = self.S = Scene()
        S.mat('paint', PAINT[paint], spec=0.55, gamma=0.9, outline=PAINT[paint][0])
        S.mat('cabin', PAINT[paint], spec=0.55, gamma=0.9, outline=PAINT[paint][0])
        S.mat('trim', PAINT[trim], spec=0.4, gamma=0.9, outline=PAINT[trim][0])
        S.mat('seam', [PAINT[paint][0], PAINT[paint][1]], outline=PAINT[paint][0])
        S.mat('glass', GLASS, spec=1.0, gamma=1.15, outline='#101a30')
        S.mat('tyre', ['#0a0a12', '#16161f', '#26263a', '#3c3c58'], gamma=1.2, outline='#040408')
        S.mat('hub', ['#5a6478', '#8e9ab0', '#c4cede', '#f4f8ff'], spec=1.0, outline='#2a3040')
        S.mat('hole', ['#2a3040', '#4a546c'], outline='#2a3040')
        S.mat('steel', ['#5a6478', '#8e9ab0', '#c4cede', '#f4f8ff'], spec=1.0, outline='#2a3040')
        S.mat('dark', ['#0c0c16', '#1a1a28', '#2c2c40', '#44445e'], gamma=1.1, outline='#06060c')
        S.mat('lamp', ['#c89a30', '#f4d060', '#fff4b0', '#ffffff'], spec=1.0, gamma=0.6, outline='#7a5a10')
        S.mat('tail', ['#7a0c14', '#c01c20', '#f04434', '#ff9070'], spec=1.0, gamma=0.8, outline='#4a060c')
        S.mat('amber', ['#a85400', '#e88a10', '#ffc040'], gamma=0.8, outline='#6a3400')
        S.mat('seat', ['#3a1c14', '#5e3020', '#8a4c30', '#b06a44'], outline='#22100a')
        S.mat('board', ['#b8b0a0', '#e4dccc', '#fff8ec', '#ffffff'], gamma=0.8, outline='#6a6258')
        S.mat('stripe', PAINT['red'][1:], outline=PAINT['red'][0])
        S.mat('band', PAINT['teal'][1:], outline=PAINT['teal'][0])
        S.mat('gold', PAINT['yellow'][1:], outline=PAINT['yellow'][0])
        S.mat('coco', ['#1c5a14', '#2e8a20', '#52b838', '#8ae064'], gamma=0.9, outline='#0e3a0a')
        S.mat('wood', ['#6a4418', '#96682a', '#c08e44', '#e8bc70'], outline='#3e260a')
        self.lift, self.turn = lift, turn
        self.rules, self.hubs, self.riders, self.marks = [], [], [], []
        self.fixed = 0      # how many of the scene's shapes are wheels, which a bounce does not lift

    # ---- shapes
    def wheels(self, xs, z, r=8.0, wide=3.2, hub=None):
        """A wheel on each side at each of `xs`, `z` out from the middle: a tyre and a hub that shows how far it has turned."""
        hub = hub or r * 0.56
        for x in xs:
            for sg in (1, -1):
                self.S.wheel((x, r, sg * z), r, wide, 2.2, 'tyre', 'tyre%d%d' % (x, sg))
                self.S.wheel((x, r, sg * (z + 0.9)), hub, wide - 0.5, 0.8, 'hub', 'hub%d%d' % (x, sg))
            self.hubs.append((x, r, hub))
        self.fixed = len(self.S.prims)

    def settle(self):
        """The bounce of its springs: everything but the wheels (which are made first) rides `lift` higher."""
        up = np.array([0.0, self.lift, 0.0])
        for n, (kind, prm, mat, group, k) in enumerate(self.S.prims):
            if n < self.fixed or not self.lift:
                continue
            moved = (prm[0] + up, prm[1] + up) + prm[2:] if kind == 'c' else (prm[0] + up,) + prm[1:]
            self.S.prims[n] = (kind, moved, mat, group, k)
        self.riders = [(who, pose, (at[0], at[1] + self.lift, at[2]), inside) for who, pose, at, inside in self.riders]
        self.marks = [(s, x, y + self.lift, z, col) for s, x, y, z, col in self.marks]

    def rule(self, src, dst, where):
        """Whatever of `src` lies `where` (a test of x, y, z) is painted as `dst`. A later rule paints over an earlier one."""
        self.rules.append(((src,) if isinstance(src, str) else tuple(src), dst, where))

    def seat(self, who, at, pose, inside=True):
        """Somebody of the people sitting in it, the pelvis at `at`. `inside` is behind glass: seen through the windows and nowhere else."""
        self.riders.append((who, pose, at, inside))

    def write(self, s, x, y, z, col):
        """Lettering on its near side, its middle at x and the top of its capitals at y."""
        self.marks.append((s, x, y, z, col))

    def painter(self):
        hubs, turn, rules, lift = self.hubs, self.turn, self.rules, self.lift

        def over(p, mat, names):
            x, y, z = p[..., 0], p[..., 1], p[..., 2]
            m = mat.copy()
            # the holes of each hub, which go round with it
            hi = names.index('hub')
            for cx, cy, rad in hubs:
                dx, dy = x - cx, y - cy
                d = np.hypot(dx, dy)
                a = np.arctan2(dy, dx) - turn
                m = np.where((mat == hi) & (d > rad * 0.36) & (d < rad * 0.8) & (np.cos(a * 4) > 0.25), names.index('hole'), m)
            for srcs, dst, where in rules:
                m = np.where(np.isin(mat, [names.index(s) for s in srcs]) & where(x, y - lift, z), names.index(dst), m)
            return m
        return over


def between(v, a, b):
    return (v > a) & (v < b)


def glazed(c, half, front=0.0, back=0.0, tuck=0.0, band=(0, 0), posts=(), edge=2.6, ends=(True, True)):
    """
    The windows of a cabin that is a box (the same numbers as Scene.box): glass all round
    between the two heights of `band`, but for a post at each corner and at each (x, half its
    width) of `posts` along the sides. `ends` says whether the front and the back have glass.
    """
    def where(x, y, z):
        t = np.clip(y - (c[1] - half[1]), 0, 2 * half[1])
        lo, hi = c[0] - half[0] + back * t, c[0] + half[0] - front * t
        hz = half[2] - tuck * t
        side = between(x, lo + edge, hi - edge)
        for px, w in posts:
            side &= np.abs(x - px) > w
        end = (np.abs(z) < hz - edge) & ((ends[0] & (x > hi - edge)) | (ends[1] & (x < lo + edge)))
        return between(y, band[0], band[1]) & ((side & (np.abs(z) > hz - edge)) | end)
    return where


# ---------------------------------------------------------------- who sits in them
def sitting(look=-30.0, hands=None, arms=None, face='smile', pitch=-4.0):
    """Sat down, legs out in front: at a wheel (`hands`: where it is, from the pelvis) or with the arms where `arms` puts them."""
    p = dict(heading=90, look=look, lean=0, pitch=pitch, head_pitch=2, root=(0.0, 13.5), stance=3.4, face=face,
             near_foot=(9.5, 9.5, 20), far_foot=(9.5, 9.5, 20))
    if hands:
        hxx, hyy = hands
        for name, sg in (('near_arm', 1), ('far_arm', -1)):
            p[name] = [(0.2, 23.0, 5.9 * sg), (hxx * 0.55, 13.5 + hyy - 2.0, 7.0 * sg), (hxx, 13.5 + hyy, 3.6 * sg)]
    for name, spec in (arms or {}).items():
        p[name] = spec
    return p


_FIGURES = {}


def figure(who, pose, key):
    """One of the people in a pose: the picture, and how near the viewer each pixel of it is."""
    if key not in _FIGURES:
        P = dict(pose)
        P.update(td_anims.PEOPLE.get(who, {}))
        heading, look = P.pop('heading', 0.0), P.pop('look', 0.0)
        P.pop('lean', None)
        P['body_yaw'] = 90.0 - heading
        P['head_yaw'] = 90.0 - heading - look
        S, ov, info = A.build('aloha', P)
        S.view, S.shift = R, np.zeros(3)
        out, matpx, dpx = S.render(topdown.W, topdown.H, topdown.X0, topdown.Y0, ss=4, overrides=ov)
        im = finish(S, out, matpx, dpx, self_lines={'hair': 1.6})
        topdown.face(im, S, matpx, info, R, np.zeros(3))
        _FIGURES[key] = (np.array(im), lined(dpx, np.array(im)))
    return _FIGURES[key]


def lined(dpx, a):
    """Depths with the outline given the depth of what it goes round."""
    d = dpx.copy()
    h, w = d.shape
    for j in range(h):
        for i in range(w):
            if a[j, i, 3] and d[j, i] < -1e8:
                near = [dpx[jj, ii] for jj, ii in ((j, i + 1), (j + 1, i), (j, i - 1), (j - 1, i)) if 0 <= jj < h and 0 <= ii < w]
                d[j, i] = max(near) if near else -1e9
    return d


def render(car, box, ss=4):
    """
    The car and whoever sits in it, as one picture. `box` is (w, h, x0, y0): the window of view
    space it is seen through. Somebody behind glass shows through it; otherwise whatever is
    nearer the viewer hides the other.
    """
    W, H, X0, Y0 = box
    car.settle()
    S = car.S
    S.view, S.shift = R, np.zeros(3)
    out, matpx, dpx = S.render(W, H, X0, Y0, ss=ss, overrides=car.painter())
    # A flat roof falls away from this camera by two and a quarter units a row: a line is only drawn at a step deeper than that.
    a = np.array(finish(S, out, matpx, dpx, inner=3.2, self_lines={'paint': 3.4, 'trim': 3.4, 'dark': 3.4, 'steel': 3.4}))
    depth = lined(dpx, a)
    glass = S.matnames.index('glass')
    for who, pose, at, inside in car.riders:
        fig, fd = figure(who, pose, (who, repr(sorted(pose.items(), key=lambda kv: kv[0]))))
        v = R @ np.array([at[0], at[1] - 13.5, at[2]])
        ox = int(round(v[0] + topdown.X0 - X0))
        oy = int(round((Y0 + H) - (topdown.Y0 + topdown.H) - v[1]))
        for j in range(topdown.H):
            for i in range(topdown.W):
                if not fig[j, i, 3]:
                    continue
                x, y = i + ox, j + oy
                if not (0 <= x < W and 0 <= y < H):
                    continue
                d = fd[j, i] + v[2]
                if matpx[y, x] == glass and (inside or d <= depth[y, x]):      # behind a window: seen through it, a little bluer
                    a[y, x, :3] = (fig[j, i, :3] * 0.62 + a[y, x, :3] * 0.38).astype(np.uint8)
                elif not inside and (not a[y, x, 3] or d > depth[y, x]):
                    a[y, x] = fig[j, i]
                    depth[y, x] = d
                    matpx[y, x] = -2
    im = Image.fromarray(a, 'RGBA')
    for s, x, y, z, col in car.marks:
        # Lettering goes onto the paint only: a wheel or a window in its way stays as it is.
        layer = Image.new('RGBA', im.size, (0, 0, 0, 0))
        text(layer, int(round(x - X0)), int(round((Y0 + H) - (y * COS - z * SIN))), s, col, 'tiny', center=True)
        la = np.array(layer)
        ok = (la[..., 3] > 0) & np.isin(matpx, [S.matnames.index(m) for m in ('paint', 'trim', 'band', 'gold')])
        a = np.array(im)
        a[ok] = la[ok]
        im = Image.fromarray(a, 'RGBA')
    return im


# ---------------------------------------------------------------- the cars
def bolt_on(c, front, rear, lamps, tails, mirror=None, handles=(), bumper='steel', wide=13.5):
    """What every car has: a bumper at each end, two lamps in front and two behind, a mirror and its door handles."""
    S = c.S
    for sg in (1, -1):
        S.sphere((lamps[0], lamps[1], sg * lamps[2]), lamps[3], 'lamp')
        S.sphere((tails[0], tails[1], sg * tails[2]), tails[3], 'tail')
        if mirror:
            S.sphere((mirror[0], mirror[1], sg * mirror[2]), 1.7, 'steel' if bumper == 'steel' else 'dark')
        for hx_, hy_, hz_ in handles:
            S.cone((hx_ - 1.0, hy_, sg * hz_), (hx_ + 1.0, hy_, sg * hz_), 0.8, 0.8, 'steel')
    S.cone((front[0], front[1], -wide), (front[0], front[1], wide), 1.6, 1.6, bumper, 'front')
    S.cone((rear[0], rear[1], -wide), (rear[0], rear[1], wide), 1.6, 1.6, bumper, 'rear')


def seams(c, xs, y0, y1, out):
    """The gaps round its doors: lines down its sides at each of `xs`."""
    for x0 in xs:
        c.rule(('paint', 'trim'), 'seam', lambda x, y, z, x0=x0: (np.abs(x - x0) < 0.5) & between(y, y0, y1) & (np.abs(z) > out))


def fusca(paint='blue', i=0, who='turista', rack=True):
    """A Fusca: a dome on a round body, a wing over each wheel, a running board between them."""
    c = Car(paint, turn=i * math.pi / 4)
    S = c.S
    c.wheels((-25, 25), 15.0)
    # the body: a tub, a round bonnet that falls away and the long slope of the engine lid
    S.box((0, 14.2, 0), (34, 8.2, 14.4), 6.5, 'paint', 'body', k=3.0)
    S.ell((26, 18.0, 0), (16, 8.4, 12.4), 0.0, 'paint', 'body', k=3.0)
    S.ell((-25, 20.5, 0), (18.5, 10.6, 13.0), 0.0, 'paint', 'body', k=3.0)
    # the wings, which leave the wheels in view
    for x in (-25, 25):
        for sg in (1, -1):
            S.ell((x, 14.6, sg * 12.8), (12.6, 9.2, 4.7), 0.0, 'paint', 'wing%d%d' % (x, sg))
    # the dome
    cab = (-4.0, 26.0)
    S.ell((cab[0], cab[1], 0), (24.5, 17.6, 14.8), 0.0, 'cabin', 'cabin')

    def windows(x, y, z):
        az = np.degrees(np.arctan2(z, x - cab[0]))
        post = np.zeros(x.shape, bool)
        for at, wide in ((30, 5), (-30, 5), (104, 4.5), (-104, 4.5), (152, 6), (-152, 6)):
            post |= np.abs(az - at) < wide
        return between(y, 26.6, 38.4) & ~post
    c.rule('cabin', 'glass', windows)
    bolt_on(c, front=(41.5, 9.4), rear=(-43.0, 9.4), lamps=(36.6, 18.4, 12.2, 3.3), tails=(-40.6, 17.0, 11.6, 2.0), mirror=(13.0, 27.4, 16.2), handles=[(-9.5, 22.4, 15.0)])
    for sg in (1, -1):
        S.cone((-13, 7.0, sg * 16.4), (13, 7.0, sg * 16.4), 1.3, 1.3, 'dark', 'step%d' % sg)   # the running board
    seams(c, (9.5,), 9.5, 25.0, 12.5)
    if rack:    # a surfboard on the roof, on two bars
        for x in (-16, 8):
            S.cone((x, 44.6, -11.5), (x, 44.6, 11.5), 0.8, 0.8, 'steel', 'bar%d' % x)
        S.ell((-5, 46.6, 0), (27, 1.3, 6.2), 0.0, 'board', 'surf')
        c.rule('board', 'stripe', lambda x, y, z: np.abs(z) < 1.0)
    c.seat(who, (2.0, 11.2, 4.0), sitting(hands=(8.5, 8.0)))
    return c, (100, 70, -50, -11)


def hatch(paint='white', i=0, who='menina'):
    """A small hatchback of these days: two boxes, black round its wheels, rails on its roof."""
    c = Car(paint, turn=i * math.pi / 4)
    S = c.S
    c.wheels((-26, 26), 14.6)
    S.box((0, 15.2, 0), (41, 9.4, 16.6), 5.5, 'paint', 'body', k=2.0)
    S.ell((30, 20.5, 0), (13, 6.0, 15.0), 0.0, 'paint', 'body', k=2.0)         # the bonnet
    cab = dict(c=(-6.5, 33.0, 0), half=(28.0, 10.6, 15.8), front=0.95, back=0.32, tuck=0.12)
    S.box(cab['c'], cab['half'], 4.0, 'cabin', 'cabin', front=cab['front'], back=cab['back'], tuck=cab['tuck'])
    c.rule('cabin', 'glass', glazed(band=(26.4, 39.4), posts=[(-8.0, 1.3)], **cab))
    # black plastic round the wheels and along the sills
    for x0 in (-26, 26):
        c.rule('paint', 'dark', lambda x, y, z, x0=x0: (np.hypot(x - x0, y - 8.0) < 11.2) & (np.abs(z) > 14.0))
    c.rule('paint', 'dark', lambda x, y, z: (y < 9.6) & (np.abs(z) > 14.0))
    bolt_on(c, front=(41.6, 10.2), rear=(-41.6, 10.2), lamps=(40.2, 19.6, 11.6, 2.9), tails=(-39.6, 21.0, 12.6, 2.2), mirror=(15.5, 27.2, 17.6),
            handles=[(1.5, 23.0, 16.9), (-19.5, 23.0, 16.9)], bumper='dark', wide=15.0)
    seams(c, (12.5, -8.0, -27.0), 11.0, 25.6, 15.0)
    for sg in (1, -1):      # the rails
        S.cone((-26, 44.6, sg * 11.5), (4, 44.6, sg * 11.5), 0.8, 0.8, 'dark', 'rail%d' % sg)
    c.seat(who, (2.5, 11.4, 4.0), sitting(hands=(8.5, 8.0)))
    return c, (100, 66, -50, -11)


def kombi(paint='green', i=0, who='vovo', load='boards'):
    """A Kombi: one tall box in two colours, the pale one coming down to a point between its lamps, a row of windows, a rack on its roof."""
    c = Car(paint, turn=i * math.pi / 4)
    S = c.S
    c.wheels((-28, 28), 15.0)
    body = dict(c=(0, 30.0, 0), half=(46.0, 24.0, 17.0))
    S.box(body['c'], body['half'], 8.0, 'paint', 'body', front=0.05)
    belt = 29.0
    # the pale half: everything above the belt, and on its face a point that comes down between the lamps
    c.rule('paint', 'trim', lambda x, y, z: y > belt - np.where(x > 40.0, np.maximum(0.0, 10.0 - np.abs(z) * 1.0), 0.0))
    c.rule('paint', 'glass', glazed(band=(34.0, 45.5), posts=[(21.0, 1.4), (4.0, 1.2), (-13.0, 1.2), (-30.0, 1.2)], edge=3.4, front=0.05, **body))
    c.rule('paint', 'trim', lambda x, y, z: (x > 43.0) & (np.abs(z) < 1.0) & (y > 30.0))       # the post down the middle of its windscreen
    c.rule('paint', 'seam', lambda x, y, z: between(y, belt - 0.5, belt + 0.5) & (np.abs(z) > 16.0))
    bolt_on(c, front=(47.2, 10.0), rear=(-47.2, 10.0), lamps=(45.2, 21.5, 9.8, 3.4), tails=(-45.6, 19.0, 12.0, 2.2), mirror=(38.0, 33.0, 18.2),
            handles=[(18.0, 26.0, 17.3), (-4.0, 26.0, 17.3)], wide=15.0)
    for sg in (1, -1):
        S.sphere((45.8, 14.6, sg * 10.6), 1.5, 'amber')
    S.sphere((45.4, 28.0, 0), 2.6, 'steel')                                                  # its badge
    seams(c, (21.0, 4.0, -13.0), 9.0, 33.0, 15.5)
    # the rack, and what is tied onto it
    for sg in (1, -1):
        S.cone((-34, 56.4, sg * 12.5), (26, 56.4, sg * 12.5), 0.8, 0.8, 'steel', 'rail%d' % sg)
    for x in (-34, -14, 6, 26):
        S.cone((x, 54.0, -12.5), (x, 56.4, -12.5), 0.7, 0.7, 'steel', 'leg%d' % x)
        S.cone((x, 54.0, 12.5), (x, 56.4, 12.5), 0.7, 0.7, 'steel', 'leg%d' % x)
    if load == 'boards':
        S.ell((-6, 58.2, -4.5), (28, 1.2, 5.6), 0.0, 'board', 'surf1')
        S.ell((-2, 58.8, 5.0), (25, 1.2, 5.2), 0.0, 'gold', 'surf2')
        c.rule('board', 'stripe', lambda x, y, z: np.abs(z + 4.5) < 1.0)
    else:   # crates of the market, and a bunch of coconuts
        S.box((-22, 59.6, 0), (9, 3.6, 9), 1.0, 'wood', 'crate1')
        S.box((-2, 58.8, -2), (8, 2.8, 8), 1.0, 'wood', 'crate2')
        for x, z in ((14, -5), (19, 1), (13, 3), (18, -8), (16, 7)):
            S.sphere((x, 59.2, z), 3.3, 'coco', 'coco%d%d' % (x, z))
    c.seat(who, (29.0, 19.0, 4.0), sitting(hands=(8.5, 8.0)))
    c.seat('pescador' if who != 'pescador' else 'vovo', (-6.0, 19.0, 4.0), sitting(look=-55, face='smile'))
    return c, (108, 82, -54, -11)


def pickup(paint='red', i=0, who='pescador'):
    """A pickup with green coconuts and a crate in its bed: a long body, a cab toward the front."""
    c = Car(paint, turn=i * math.pi / 4)
    S = c.S
    c.wheels((-33, 34), 15.6, r=8.6)
    S.box((0, 16.2, 0), (54, 9.6, 17.4), 5.0, 'paint', 'body', k=2.0)
    S.box((38, 22.0, 0), (15.5, 4.4, 16.6), 3.6, 'paint', 'body', k=2.0, front=0.5)    # the bonnet
    cab = dict(c=(11.0, 35.5, 0), half=(21.0, 11.4, 16.4), front=0.85, back=0.08, tuck=0.12)
    S.box(cab['c'], cab['half'], 4.0, 'cabin', 'cabin', front=cab['front'], back=cab['back'], tuck=cab['tuck'])
    c.rule('cabin', 'glass', glazed(band=(27.6, 42.6), posts=[(6.0, 1.3)], **cab))
    # the bed: its walls, its dark floor, what it carries
    for sg in (1, -1):
        S.box((-31.5, 28.0, sg * 16.3), (21.5, 3.4, 1.2), 1.0, 'paint', 'wall%d' % sg)
    S.box((-52.6, 28.0, 0), (1.3, 3.4, 16.3), 1.0, 'paint', 'gate')
    c.rule('paint', 'dark', lambda x, y, z: (y > 24.8) & between(x, -51.5, -10.5) & (np.abs(z) < 15.0) & (y < 26.4))
    S.box((-19, 30.4, -4), (7.5, 5.0, 8.5), 1.0, 'wood', 'crate')
    for x, z, y in ((-34, -6, 29.4), (-40, 1, 29.4), (-33, 5, 29.4), (-44, -8, 29.4), (-45, 8, 29.4), (-38, 9, 29.2), (-38, -1, 34.0), (-42, 4, 33.6)):
        S.sphere((x, y, z), 3.7, 'coco', 'coco%d%d%d' % (x, z, int(y)))
    for x0 in (-33, 34):
        c.rule('paint', 'dark', lambda x, y, z, x0=x0: (np.hypot(x - x0, y - 8.6) < 11.6) & (np.abs(z) > 14.8))
    c.rule('paint', 'dark', lambda x, y, z: (y < 9.6) & (np.abs(z) > 14.8))
    bolt_on(c, front=(54.8, 11.0), rear=(-54.8, 11.0), lamps=(53.2, 20.6, 12.0, 3.0), tails=(-53.6, 21.0, 13.6, 2.2), mirror=(27.0, 29.6, 18.4),
            handles=[(1.0, 24.6, 17.7)], wide=15.6)
    seams(c, (22.5, -9.6), 11.0, 26.6, 15.8)
    c.rule('paint', 'steel', lambda x, y, z: (x > 53.4) & between(y, 14.0, 18.4) & (np.abs(z) < 8.0))     # the grille
    c.seat(who, (13.0, 13.0, 4.0), sitting(hands=(8.5, 8.0)))
    return c, (124, 70, -62, -11)


def coach(i=0):
    """The coach of the coast road: long and tall, a strip of windows with everybody at them, LITORAL along its side."""
    c = Car('white', trim='pearl', turn=i * math.pi / 4)
    S = c.S
    c.wheels((-70, -50, 60), 17.4, r=9.6, wide=3.6)
    body = dict(c=(0, 47.0, 0), half=(92.0, 39.0, 20.0))
    S.box(body['c'], body['half'], 7.0, 'paint', 'body', front=0.07)
    # a roof of another white, and a dark strip down each side that the windows are set in
    c.rule('paint', 'trim', lambda x, y, z: y > 83.6)
    c.rule('paint', 'dark', lambda x, y, z: between(y, 47.6, 72.4) & between(x, -89.0, 86.0) & (np.abs(z) > 17.0))
    # the windows: a row of them for whoever rides, a taller one beside the driver, the big windscreen
    c.rule('paint', 'glass', glazed(band=(50.0, 70.0), posts=[(x, 1.0) for x in (44, 20, -4, -28, -52)] + [(64.0, 1.6)], edge=4.0, front=0.07, ends=(False, False), **body))
    c.rule('paint', 'dark', lambda x, y, z: between(x, 64.0, 86.0) & between(y, 39.6, 50.0) & (np.abs(z) > 17.0))
    c.rule('paint', 'glass', lambda x, y, z: between(x, 66.0, 84.0) & between(y, 42.0, 70.0) & (np.abs(z) > 17.0))
    c.rule('paint', 'glass', lambda x, y, z: (x > 84.0) & between(y, 40.0, 71.0) & (np.abs(z) < 16.5))
    c.rule('paint', 'glass', lambda x, y, z: (x < -88.0) & between(y, 52.0, 70.0) & (np.abs(z) < 15.0))
    # its colours: a teal band that climbs toward the back, a gold line under it
    edge = lambda x: 30.0 + np.clip((20.0 - x) * 0.32, 0.0, 15.0)
    c.rule('paint', 'band', lambda x, y, z: between(y, edge(x), edge(x) + 5.0) & (np.abs(z) > 17.0))
    c.rule('paint', 'gold', lambda x, y, z: between(y, edge(x) - 3.4, edge(x) - 1.2) & (np.abs(z) > 17.0))
    c.rule('paint', 'dark', lambda x, y, z: (y < 12.0))                                                # the skirt
    for x0 in (-70, -50, 60):
        c.rule('paint', 'dark', lambda x, y, z, x0=x0: (np.hypot(x - x0, y - 9.6) < 12.4) & (np.abs(z) > 17.0))
    seams(c, (66.0, 80.0), 13.0, 50.0, 18.0)                                                           # its door
    seams(c, (-20.0, -4.0, 30.0), 13.0, 26.0, 18.0)                                                    # the hatches of the hold
    bolt_on(c, front=(93.0, 11.0), rear=(-93.0, 11.0), lamps=(90.8, 20.0, 13.5, 3.0), tails=(-91.8, 22.0, 15.0, 2.6), bumper='dark', wide=18.0)
    for sg in (1, -1):
        S.sphere((91.4, 27.0, sg * 14.5), 1.6, 'amber')
        # the mirrors, on arms that hang forward off its brow
        S.cone((89.0, 74.0, sg * 18.0), (97.0, 70.0, sg * 21.5), 0.8, 0.8, 'dark', 'arm%d' % sg)
        S.cone((97.0, 70.0, sg * 21.5), (97.0, 61.0, sg * 21.5), 1.5, 1.5, 'dark', 'arm%d' % sg)
    # what cools it, on its roof, and the hatches there
    S.box((-22, 87.0, 0), (24, 2.4, 11.5), 2.0, 'trim', 'air')
    S.box((44, 86.6, 0), (8, 1.4, 7), 1.2, 'trim', 'hatch')
    c.write('LITORAL', 22.0, 43.0, 20.0, (20, 70, 110, 255))
    c.seat('pescador', (73.0, 26.0, 5.0), sitting(hands=(8.5, 8.0)))
    for who, x, look in (('vovo', 52.0, -60), ('turista', 30.0, -20), ('menina', 6.0, -70), ('banhista', -18.0, -30), ('surfista', -41.0, -50), ('vendedor', -66.0, -15)):
        c.seat(who, (x, 39.0, 9.0), sitting(look=look))
    return c, (204, 116, -102, -13)


def buggy(paint='green', i=0, crew=('surfista', 'menina')):
    """
    The beach buggy: a low open tub between four fat wheels that stand clear of it, wings that
    arch over them, lamps on stalks on its nose, a windscreen in a frame, a roll bar behind the
    driver, and up on the engine deck a passenger who holds on to it with one arm in the air.
    It bounces on the sand.
    """
    step = i % 4
    c = Car(paint, trim='white', lift=(0.0, 1.0, 0.0, -0.8)[step], turn=step * math.pi / 8)
    S = c.S
    c.wheels((-27, 27), 15.8, r=9.4, wide=4.2, hub=5.6)
    # the tub: low in the middle where they climb in, a nose that falls away, a deck over the engine, a wing over each wheel
    S.box((0, 15.0, 0), (34, 6.4, 12.6), 5.0, 'paint', 'body', k=2.5)
    S.ell((27, 16.5, 0), (15.5, 6.4, 11.8), 0.0, 'paint', 'body', k=2.5)
    S.ell((-27, 20.0, 0), (13.5, 7.6, 12.2), 0.0, 'paint', 'body', k=2.5)
    for sg in (1, -1):
        S.ell((27, 16.4, sg * 13.6), (13.6, 7.4, 5.8), 0.0, 'paint', 'body', k=2.5)
        S.ell((-27, 17.4, sg * 13.6), (14.0, 8.4, 5.9), 0.0, 'paint', 'body', k=2.5)
    # the cockpit, dark inside, the backs of its two seats, the wheel he steers with
    c.rule('paint', 'dark', lambda x, y, z: (y > 19.4) & between(x, -15.0, 12.0) & (np.abs(z) < 10.2))
    for sg in (1, -1):
        S.box((-11.0, 25.0, sg * 5.6), (1.8, 6.0, 4.4), 1.6, 'seat', 'back%d' % sg)
    S.cone((13.0, 21.0, 1.5), (9.0, 25.0, 1.5), 0.7, 0.7, 'dark', 'column')
    S.ell((8.6, 25.4, 1.5), (1.0, 3.4, 3.4), 0.0, 'dark', 'steer')
    # a pale line down each side, as buggies have
    c.rule('paint', 'trim', lambda x, y, z: between(y - 0.005 * x * x, 12.6, 14.2) & (np.abs(z) > 10.5) & (np.abs(x) < 15))
    # the windscreen: a pane that leans back, in a black frame
    S.box((16.0, 29.0, 0), (0.5, 7.0, 10.8), 0.4, 'glass', 'pane', front=0.26, back=-0.26)
    for sg in (1, -1):
        S.cone((18.0, 21.5, sg * 11.4), (14.2, 36.4, sg * 11.4), 0.9, 0.9, 'dark', 'frame')
    S.cone((14.2, 36.4, -11.4), (14.2, 36.4, 11.4), 0.9, 0.9, 'dark', 'frame')
    # the roll bar
    for sg in (1, -1):
        S.cone((-14.5, 21.0, sg * 11.6), (-14.5, 45.0, sg * 11.0), 1.3, 1.3, 'dark', 'bar')
        S.cone((-14.5, 40.0, sg * 11.0), (-24.0, 24.0, sg * 11.4), 1.0, 1.0, 'dark', 'bar')
    S.cone((-14.5, 45.0, -11.0), (-14.5, 45.0, 11.0), 1.3, 1.3, 'dark', 'bar')
    # lamps on stalks, a tube for a bumper at each end, the pipes of the engine
    for sg in (1, -1):
        S.cone((32.0, 20.0, sg * 6.6), (32.0, 22.6, sg * 6.6), 0.8, 0.8, 'steel')
        S.sphere((32.4, 24.0, sg * 6.6), 2.4, 'lamp')
        S.sphere((-39.4, 19.0, sg * 9.6), 1.9, 'tail')
        S.cone((-38.0, 14.0, sg * 4.0), (-43.5, 21.5, sg * 4.0), 1.2, 1.2, 'steel', 'pipe%d' % sg)
        S.cone((40.0, 12.0, sg * 8.0), (44.0, 12.0, sg * 8.0), 0.9, 0.9, 'steel', 'stay%d' % sg)
    S.cone((44.0, 12.0, -11.0), (44.0, 12.0, 11.0), 1.4, 1.4, 'steel', 'front')
    S.cone((-43.0, 11.5, -11.0), (-43.0, 11.5, 11.0), 1.4, 1.4, 'steel', 'rear')
    # who is in it: the passenger's arm goes up and down with the bumps
    up = (0.0, 1.4, 0.0, -1.2)[step]
    hold = {'near_arm': [(0.2, 23.0, 5.9), (2.5, 29.0 + up, 9.8), (0.5, 35.5 + up * 2, 11.0)], 'far_arm': [(0.2, 23.0, -5.9), (5.0, 20.5, -7.0), (9.5, 19.5, -6.0)]}
    c.seat(crew[0], (-5.0, 12.6, 1.5), sitting(hands=(10.5, 9.5), look=-24), inside=False)
    c.seat(crew[1], (-27.5, 23.0, 1.0), sitting(look=-44, arms=hold, face='smile', pitch=-2), inside=False)
    return c, (108, 84, -54, -12)


# name -> (frames, what builds frame i and the window it is seen through)
VEHICLES = {
    'fusca-blue': (2, lambda i: fusca('blue', i, 'turista', rack=True)),
    'fusca-yellow': (2, lambda i: fusca('yellow', i, 'menina', rack=False)),
    'hatch-white': (2, lambda i: hatch('white', i, 'banhista')),
    'hatch-red': (2, lambda i: hatch('red', i, 'vovo')),
    'kombi-green': (2, lambda i: kombi('green', i, 'surfista', load='boards')),
    'kombi-red': (2, lambda i: kombi('red', i, 'vendedor', load='market')),
    'pickup-red': (2, lambda i: pickup('red', i, 'pescador')),
    'coach': (2, coach),
    'buggy-green': (4, lambda i: buggy('green', i, ('surfista', 'menina'))),
    'buggy-orange': (4, lambda i: buggy('orange', i, ('banhista', 'turista'))),
}

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'frames')


def _one(job):
    name, i, path = job
    if not os.path.exists(path):
        car, box = VEHICLES[name][1](i)
        render(car, box).save(path)
    return path


def frames(folder=OUT, names=None):
    """
    Every frame of every vehicle, each vehicle cut to one box so that its frames stay in step:
    the box is as wide to either side of its middle, and its bottom edge is the near wheels' foot.
    Rendered once into the folder and kept.
    """
    os.makedirs(folder, exist_ok=True)
    names = names or list(VEHICLES)
    jobs = [(name, i, os.path.join(folder, 'car-%s-%d.png' % (name, i))) for name in names for i in range(VEHICLES[name][0])]
    with Pool(os.cpu_count()) as pool:
        pool.map(_one, jobs, chunksize=1)
    got = {}
    for name in names:
        n = VEHICLES[name][0]
        full = [Image.open(os.path.join(folder, 'car-%s-%d.png' % (name, i))).convert('RGBA') for i in range(n)]
        boxes = [im.getbbox() for im in full]
        mid = full[0].width // 2
        half = max(max(mid - b[0], b[2] - mid) for b in boxes)
        box = (mid - half, min(b[1] for b in boxes), mid + half, max(b[3] for b in boxes))
        for i, im in enumerate(full):
            got['%s-%d' % (name, i)] = im.crop(box)
    return got


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    want = sys.argv[1:] or None
    got = frames(names=want)
    pad, k = 4, 4
    w = sum(im.width + pad for im in got.values()) + pad
    h = max(im.height for im in got.values()) + pad * 2
    sheet = Image.new('RGBA', (w, h), (240, 214, 160, 255))
    x = pad
    for name, im in got.items():
        sheet.alpha_composite(im, (x, h - pad - im.height))
        print(name, im.size)
        x += im.width + pad
    out = os.path.join(here, 'out', 'mock', 'vehicles.png')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sheet.resize((sheet.width * k, sheet.height * k), Image.NEAREST).save(out)
    print('wrote', out)
