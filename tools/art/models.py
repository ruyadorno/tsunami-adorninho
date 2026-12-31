"""The small things of this game's own: what flies, walks, rolls and floats across his way.

They are made the way the people, Caramelo and the traffic are (sdf.py: round shapes, colour
ramps, an outline in a dark tone of their own colour and never in black) and seen from the same
camera (topdown.py), so that they sit among them as things of one world. One unit is one game
pixel. What moves across the level goes to the viewer's right, and the game turns it round.

    python3 tools/art/models.py [name ...]     # a sheet of every frame into tools/art/out/mock/models.png

Model space: x is the way it goes, y is up with the ground at 0, z is across.
"""
import math
import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image

import topdown
from adorninho import yaw
from sdf import Scene, finish

R, _ = topdown.view_matrix(0.0, topdown.CAM)
WHITE = ['#8e9ab8', '#c2cce0', '#e8eef8', '#ffffff']


def turned(heading, size=1.0, at=(0.0, 0.0, 0.0)):
    """Pose space to model space for something that faces `heading` degrees to the viewer's right of straight at the viewer."""
    a = math.radians(90.0 - heading)
    o = np.array(at, float)
    return lambda x, y, z: o + yaw((x * size, y * size, z * size), a)


def shot(S, box, inner=4.0, ss=4, overrides=None, self_lines=None, cut=(), holes=(), view=None):
    """
    The scene as a sprite: `box` is (w, h, x0, y0) in view space, y up. Whatever is made of a
    material in `cut` is cut away before the outline is drawn, so that what is left has an edge
    (a flag cut from a square of cloth); whatever is made of one in `holes` is taken out after,
    and leaves no edge (the mesh of a net). `view` turns the whole model before the camera sees it.
    """
    w, h, x0, y0 = box
    S._box = box
    S.view, S.shift = (R if view is None else R @ view), np.zeros(3)
    out, matpx, dpx = S.render(w, h, x0, y0, ss=ss, overrides=overrides)
    for name in cut:
        gone = matpx == S.matnames.index(name)
        out[gone] = 0
        matpx[gone] = -1
    im = finish(S, out, matpx, dpx, inner=inner, self_lines=self_lines)
    if holes:
        a = np.array(im)
        for name in holes:
            a[matpx == S.matnames.index(name)] = 0
        im = Image.fromarray(a, 'RGBA')
    return im, matpx


def pitched(deg):
    """A turn about the axis that goes across the view: the top of the model tips `deg` degrees toward the viewer."""
    f = math.radians(deg)
    return np.array([[1, 0, 0], [0, math.cos(f), -math.sin(f)], [0, math.sin(f), math.cos(f)]])


def tipped(deg):
    """A turn about the axis that points at the viewer: the whole model leans `deg` degrees to the viewer's right."""
    g = math.radians(-deg)
    return np.array([[math.cos(g), -math.sin(g), 0], [math.sin(g), math.cos(g), 0], [0, 0, 1]])


def spot(im, matpx, S, p, col, on=None, size=(1, 1)):
    """A dot of paint where the point `p` of the model shows, if what shows there is made of `on`."""
    w, h = im.size
    x0, y0 = S._box[2], S._box[3]
    v = S.view @ np.array(p, float)
    x, y = int(math.floor(v[0] - x0)), int(math.floor((y0 + h) - v[1]))
    ok = None if on is None else {S.matnames.index(n) for n in on}
    for dy in range(size[1]):
        for dx in range(size[0]):
            xx, yy = x + dx, y + dy
            if 0 <= xx < w and 0 <= yy < h and (ok is None or matpx[yy, xx] in ok):
                im.putpixel((xx, yy), col + (255,))


# ---------------------------------------------------------------- the seagull
GULL_BOX = (56, 48, -28, -12)
GULL_FRAMES = 4
# A beat of its wings: how far up the wing goes at the shoulder and again at the wrist, in degrees.
GULL_BEAT = [(34, 10), (10, -6), (-20, -30), (8, -8)]


def gull(i=0, heading=64.0):
    """A seagull on the wing, going the viewer's right and a little toward the viewer: white, a grey back, black tips to its wings."""
    S = Scene()
    S.mat('white', WHITE, gamma=0.8, outline='#5a6688')
    S.mat('grey', ['#56647e', '#7e8eaa', '#a2b0c8', '#c0ccdc'], gamma=0.9, outline='#39445c')
    S.mat('tip', ['#16161f', '#2a2a3c', '#44445c'], outline='#0c0c14')
    S.mat('beak', ['#c06c08', '#f09a14', '#ffc83c'], gamma=0.8, outline='#7a4204')
    S.mat('eye', ['#14101c', '#14101c'], outline='#14101c')
    up1, up2 = GULL_BEAT[i % GULL_FRAMES]
    lift = 8.0 + (1.2, 0.2, -0.9, 0.0)[i % GULL_FRAMES]          # the body rides up as the wings come down
    G = turned(heading, at=(0, lift, 0))
    # the body: a deep white chest that runs back to a short tail, with a grey back
    S.sphere(G(2.4, 0, 0), 3.7, 'white', 'body', k=1.4)
    S.cone(G(1.6, 0.2, 0), G(-6.0, 0.6, 0), 3.5, 2.0, 'white', 'body', k=1.4)
    S.cone(G(-5.6, 0.8, 0), G(-11.6, 1.2, 0), 1.9, 1.5, 'white', 'body', k=1.4)
    S.cone(G(1.0, 2.2, 0), G(-5.4, 2.0, 0), 2.3, 1.4, 'grey', 'back', k=0.8)
    # the head, carried forward, and a stout yellow beak
    S.sphere(G(6.6, 1.9, 0), 3.0, 'white', 'body', k=1.4)
    S.cone(G(8.8, 1.5, 0), G(12.4, 0.7, 0), 1.25, 0.6, 'beak', 'beak')
    # long narrow wings: the arm goes out and up, the hand sweeps back, the tip is black
    for sg in (1, -1):
        a1, a2 = math.radians(up1), math.radians(up1 + up2)
        sh = np.array([1.4, 1.6, 2.2 * sg])
        el = sh + np.array([-0.6, 9.0 * math.sin(a1), 9.0 * math.cos(a1) * sg])
        wr = el + np.array([-3.4, 8.0 * math.sin(a2), 8.0 * math.cos(a2) * sg])
        tp = wr + np.array([-2.2, 3.4 * math.sin(a2), 3.4 * math.cos(a2) * sg])
        g = 'wing%d' % sg
        for chord, r0, r1, r2 in ((0.0, 1.5, 1.3, 0.9), (-2.6, 1.3, 1.1, 0.7), (-4.8, 0.9, 0.8, 0.5)):
            c = np.array([chord, 0, 0])
            S.cone(G(*(sh + c)), G(*(el + c)), r0, r1, 'grey', g, k=1.2)
            S.cone(G(*(el + c)), G(*(wr + c * 0.8)), r1, r2, 'grey', g, k=1.2)
        S.cone(G(*wr), G(*tp), 1.0, 0.6, 'tip', g + 't', k=0.6)
        S.cone(G(*(wr + np.array([-2.0, 0, 0]))), G(*(tp + np.array([-0.8, 0, 0]))), 0.8, 0.5, 'tip', g + 't', k=0.6)
    im, matpx = shot(S, GULL_BOX)
    for sg in (1, -1):
        spot(im, matpx, S, G(7.9, 2.7, 2.1 * sg), (20, 16, 28), on=('white',))
    return im


# ---------------------------------------------------------------- the crab
CRAB_BOX = (44, 34, -22, -4)
CRAB_FRAMES = 4
SHELL = ['#7a1c10', '#b83a18', '#e8642a', '#ff944a', '#ffc27c']


def crab(i=0):
    """A crab that goes sideways across the sand with its claws up, facing the viewer."""
    S = Scene()
    S.mat('shell', SHELL, gamma=0.85, spec=0.5, outline='#4e1008')
    S.mat('leg', ['#6a1a0e', '#a03216', '#cc5222', '#ee7a36'], gamma=1.0, outline='#4e1008')
    S.mat('claw', ['#a83010', '#e05a22', '#ff8c44', '#ffd2a0'], gamma=0.8, outline='#4e1008')
    S.mat('eye', ['#c8d0e0', '#ffffff'], outline='#4e1008')
    k = i % CRAB_FRAMES
    bob = (0.0, 0.6, 0.0, 0.6)[k]
    G = turned(0.0, at=(0, bob, 0))
    # the shell: broad and domed, wider at the front
    S.ell(G(0, 6.6, 0), (6.6, 4.0, 4.8), 0.0, 'shell', 'shell', k=0.8)
    S.ell(G(1.6, 5.6, 0), (5.6, 3.0, 4.2), 0.0, 'shell', 'shell', k=0.8)
    # eyes on stalks
    for sg in (1, -1):
        S.cone(G(3.4, 9.0, 2.4 * sg), G(3.8, 12.2, 2.7 * sg), 0.8, 0.75, 'leg', 'stalk%d' % sg)
        S.sphere(G(3.9, 13.0, 2.7 * sg), 1.6, 'eye', 'eye%d' % sg)
    # the claws, held up and out, one and then the other a little higher
    for sg in (1, -1):
        up = 1.6 if (k in (0, 1)) == (sg == 1) else 0.0
        S.cone(G(3.0, 6.0, 5.4 * sg), G(5.0, 8.0 + up * 0.5, 10.6 * sg), 1.4, 1.3, 'leg', 'arm%d' % sg, k=0.5)
        S.sphere(G(5.6, 10.6 + up, 11.6 * sg), 2.7, 'claw', 'claw%d' % sg, k=0.5)
        S.cone(G(5.8, 11.8 + up, 11.2 * sg), G(6.2, 15.2 + up, 9.6 * sg), 1.6, 0.6, 'claw', 'claw%d' % sg, k=0.5)
        S.cone(G(5.8, 11.6 + up, 12.6 * sg), G(6.4, 14.6 + up, 13.6 * sg), 1.1, 0.5, 'claw', 'pin%d' % sg)
    # three legs a side: they step in turn
    for sg in (1, -1):
        for n, fwd in enumerate((1.8, -0.6, -3.0)):
            step = math.sin(2 * math.pi * (k / CRAB_FRAMES + n / 3.0 + (0.5 if sg < 0 else 0)))
            out, lift = 10.6 + 1.4 * step + n * 0.9, max(0.0, -step) * 1.6
            S.cone(G(fwd, 5.4, 5.6 * sg), G(fwd, 7.0 + lift, (out - 1.6) * sg), 0.95, 0.85, 'leg', 'leg%d%d' % (sg, n), k=0.3)
            S.cone(G(fwd, 7.0 + lift, (out - 1.6) * sg), G(fwd + 0.6, 0.6 + lift, (out + 1.0) * sg), 0.85, 0.5, 'leg', 'leg%d%d' % (sg, n), k=0.3)
    im, matpx = shot(S, CRAB_BOX)
    for sg in (1, -1):
        spot(im, matpx, S, G(5.3, 13.2, 2.7 * sg), (20, 12, 24), on=('eye',), size=(1, 2))
    return im


# ---------------------------------------------------------------- the chicken
HEN_BOX = (40, 36, -20, -4)
HEN_FRAMES = 4


def chicken(i=0, heading=58.0):
    """A white hen crossing the village at a trot, head forward."""
    S = Scene()
    S.mat('feather', ['#a8947c', '#d8cab0', '#f6eeda', '#ffffff'], gamma=0.8, outline='#6a563e')
    S.mat('wing', ['#9a866c', '#c8b898', '#eadfc6', '#fbf5e6'], gamma=0.9, outline='#6a563e')
    S.mat('comb', ['#8a1016', '#c8242a', '#f04a40'], outline='#560a0e')
    S.mat('beak', ['#b86a08', '#f0a018', '#ffd050'], outline='#6e3e04')
    S.mat('leg', ['#b86a08', '#f0a018'], outline='#6e3e04')
    k = i % HEN_FRAMES
    t = 2 * math.pi * k / HEN_FRAMES
    bob = 0.5 * abs(math.sin(t))
    nod = 1.1 * math.cos(t)                 # the head goes forward and back as she steps
    G = turned(heading, at=(0, bob, 0))
    S.sphere(G(0.6, 8.0, 0), 4.6, 'feather', 'body', k=1.5)
    S.sphere(G(-2.6, 8.4, 0), 4.2, 'feather', 'body', k=1.5)
    S.cone(G(-4.6, 9.6, 0), G(-8.2, 14.0, 0), 2.6, 1.3, 'feather', 'body', k=1.5)       # the tail, held up
    S.cone(G(-5.0, 10.0, 0), G(-9.4, 11.8, 0), 2.0, 1.0, 'feather', 'body', k=1.5)
    for sg in (1, -1):
        S.ell(G(-0.8, 8.6, 3.6 * sg), (4.4, 2.8, 1.6), math.radians(90.0 - heading), 'wing', 'wing%d' % sg)
    S.cone(G(3.0, 10.0, 0), G(5.2 + nod, 14.2, 0), 2.7, 2.1, 'feather', 'body', k=1.5)  # the neck
    S.sphere(G(5.8 + nod, 15.4, 0), 2.7, 'feather', 'head', k=0.5)
    S.cone(G(7.8 + nod, 15.2, 0), G(10.6 + nod, 14.5, 0), 1.1, 0.4, 'beak', 'beak')
    for dx, r in ((4.6, 1.1), (5.9, 1.4), (7.0, 1.0)):
        S.sphere(G(dx + nod, 18.0, 0), r, 'comb', 'comb', k=0.3)
    S.sphere(G(7.6 + nod, 13.2, 0), 1.0, 'comb', 'wattle')
    for sg in (1, -1):
        a = t + (0 if sg == 1 else math.pi)
        reach, lift = 3.0 * math.sin(a), 2.0 * max(0.0, math.cos(a))
        foot = (0.2 + reach, 0.5 + lift, 1.6 * sg)
        S.cone(G(-0.4, 5.0, 1.6 * sg), G(*foot), 0.75, 0.6, 'leg', 'leg%d' % sg)
        S.cone(G(*foot), G(foot[0] + 2.0, foot[1] - 0.1, foot[2]), 0.6, 0.5, 'leg', 'leg%d' % sg)
    im, matpx = shot(S, HEN_BOX)
    for sg in (1, -1):
        spot(im, matpx, S, G(6.9 + nod, 15.9, 2.0 * sg), (24, 14, 22), on=('feather',))
    return im


# ---------------------------------------------------------------- what rolls
_PHI = (1 + 5 ** 0.5) / 2
ICO = np.array([v for a in (1, -1) for b in (_PHI, -_PHI) for v in ((0, a, b), (a, b, 0), (b, 0, a))], float)
ICO /= np.linalg.norm(ICO, axis=1, keepdims=True)
ROLL_FRAMES = 4


def rolled(c, i, frames=ROLL_FRAMES):
    """Directions from the middle `c` of a ball, as they were before it rolled `i` frames of a turn to the viewer's right."""
    a = 2 * math.pi * i / frames
    ca, sa = math.cos(a), math.sin(a)

    def of(p):
        q = p - np.array(c, float)
        q = q / np.maximum(np.linalg.norm(q, axis=-1, keepdims=True), 1e-9)
        return np.stack([q[..., 0] * ca - q[..., 1] * sa, q[..., 0] * sa + q[..., 1] * ca, q[..., 2]], -1)
    return of


def football(i=0):
    """A football rolling over the sand: white, with its black patches going round."""
    S = Scene()
    S.mat('ball', ['#8a94b0', '#c6cee0', '#eef2fa', '#ffffff'], gamma=0.75, spec=0.6, outline='#4c5674')
    S.mat('patch', ['#14141e', '#2a2a3c', '#484860'], outline='#0a0a12')
    c = (0, 6.0, 0)
    S.sphere(c, 6.0, 'ball')
    of = rolled(c, i)

    def over(p, mat, names):
        n = of(p)
        return np.where((n @ ICO.T).max(axis=-1) > 0.915, names.index('patch'), mat)
    return shot(S, (20, 20, -10, -2), overrides=over)[0]


def orange(i=0):
    """An orange off a stall, rolling: its stalk end goes round."""
    S = Scene()
    S.mat('peel', ['#a84a04', '#e07a0c', '#ff9c1c', '#ffc04a', '#ffe08a'], gamma=0.8, spec=0.7, outline='#6e2e02')
    S.mat('stalk', ['#1e5a1a', '#3a8c2c'], outline='#123a10')
    c = (0, 4.2, 0)
    S.sphere(c, 4.2, 'peel')
    of = rolled(c, i)
    top = np.array([0.35, 0.6, 0.72])
    top /= np.linalg.norm(top)

    def over(p, mat, names):
        return np.where(of(p) @ top > 0.9, names.index('stalk'), mat)
    return shot(S, (16, 16, -8, -2), overrides=over)[0]


def frescobol():
    """The little rubber ball of a game of frescobol, in the air between two bats."""
    S = Scene()
    S.mat('rubber', ['#a01a4a', '#e23a6c', '#ff7a9c', '#ffc2d0'], gamma=0.8, spec=0.8, outline='#640c2c')
    S.sphere((0, 3.2, 0), 3.2, 'rubber')
    return shot(S, (12, 12, -6, -2))[0]


# ---------------------------------------------------------------- what the wave carries
def pedalinho(i=0, heading=62.0):
    """A swan pedal boat, loose on the wave: a white swan with a long neck, a red seat between its wings, an aqua keel."""
    S = Scene()
    S.mat('swan', WHITE, gamma=0.8, spec=0.4, outline='#5a6688')
    S.mat('keel', ['#0a6a74', '#16a4ac', '#40d4d0'], gamma=0.9, outline='#064a52')
    S.mat('beak', ['#b85a08', '#f08a14', '#ffb83c'], gamma=0.8, outline='#6e3404')
    S.mat('seat', ['#7a1024', '#c02a40', '#f05a68', '#ff9aa0'], outline='#4a0814')
    S.mat('mask', ['#14101c', '#2a2434'], outline='#14101c')
    G = turned(heading)
    yw = math.radians(90.0 - heading)
    S.ell(G(0, 5.0, 0), (17.0, 5.2, 9.4), yw, 'swan', 'hull', k=1.0)              # the hull
    S.cone(G(-13.0, 7.0, 0), G(-18.4, 12.6, 0), 3.4, 1.1, 'swan', 'hull', k=1.6)  # a tail that turns up
    for sg in (1, -1):                                                            # a wing each side of the seat
        S.ell(G(-5.0, 9.6, 8.2 * sg), (8.4, 4.8, 1.9), yw, 'swan', 'wing%d' % sg, k=0.6)
        S.cone(G(-9.6, 11.0, 8.2 * sg), G(-14.6, 15.0, 7.6 * sg), 2.2, 0.9, 'swan', 'wing%d' % sg, k=0.6)
    S.box(G(-4.6, 11.6, 0), (1.7, 4.6, 6.0), 1.2, 'seat', 'seat')                 # the seat's back, and the seat
    S.ell(G(1.2, 8.6, 0), (5.2, 1.8, 6.0), yw, 'seat', 'seat')
    # the neck: up from the bow in an S, and the head looks where it goes
    pts = [(13.6, 6.6), (18.0, 11.0), (18.4, 17.0), (16.0, 22.4), (15.4, 27.0)]
    rad = [3.6, 2.7, 2.2, 2.0, 2.1]
    for k in range(len(pts) - 1):
        S.cone(G(pts[k][0], pts[k][1], 0), G(pts[k + 1][0], pts[k + 1][1], 0), rad[k], rad[k + 1], 'swan', 'neck', k=1.0)
    S.sphere(G(16.8, 28.6, 0), 3.2, 'swan', 'neck', k=1.0)
    S.cone(G(19.2, 28.0, 0), G(23.6, 26.2, 0), 1.6, 0.7, 'beak', 'beak')
    S.sphere(G(19.2, 28.8, 0), 1.4, 'mask', 'mask')

    def over(p, mat, names):
        return np.where((mat == names.index('swan')) & (p[..., 1] < 3.4) & (np.abs(p[..., 0]) + np.abs(p[..., 2]) < 40), names.index('keel'), mat)
    im, matpx = shot(S, (64, 60, -32, -8), overrides=over)
    for sg in (1, -1):
        spot(im, matpx, S, G(17.4, 30.0, 2.6 * sg), (20, 16, 28), on=('swan',))
    return im


def parasol_loose():
    """A parasol the wave has pulled up and carries along, leaning: the orange one of the beach."""
    S = Scene()
    S.mat('a', ['#a8400a', '#e06a12', '#ff9422', '#ffb850'], gamma=0.85, outline='#6e2804')
    S.mat('b', ['#b89a50', '#ecd07a', '#fff0a8', '#fffbe0'], gamma=0.85, outline='#7a6226')
    S.mat('under', ['#5a2606', '#8a4210', '#b86220'], outline='#3e1a04')
    S.mat('pole', ['#7c86a0', '#b8c2d6', '#f0f4fc'], spec=0.8, outline='#444c64')
    top = 30.0
    S.ell((0, top, 0), (17.0, 6.4, 17.0), 0.0, 'a', 'canopy')
    S.sphere((0, top + 6.4, 0), 1.3, 'pole', 'knob')
    S.cone((0, 0, 0), (0, top, 0), 1.0, 1.0, 'pole', 'pole')

    def over(p, mat, names):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]
        m = mat.copy()
        canopy = mat == names.index('a')
        a = np.arctan2(z, x)
        m = np.where(canopy & (np.floor((a + math.pi) / (math.pi / 4) + 0.5) % 2 == 0), names.index('b'), m)
        return np.where(canopy & (y < top - 1.2), names.index('under'), m)
    return shot(S, (56, 56, -28, -4), overrides=over, view=tipped(16.0))[0]


# ---------------------------------------------------------------- what lies about
def swim_ring():
    """A life ring left on the planks, leaning: red and white by quarters."""
    S = Scene()
    S.mat('white', WHITE, gamma=0.8, spec=0.6, outline='#5a6688')
    S.mat('red', ['#7a1016', '#c0242a', '#f04a40', '#ff9080'], gamma=0.85, spec=0.6, outline='#4a080c')
    S.ring((0, 6.4, 0), 9.4, 3.0, 'white', tilt=math.radians(26.0))

    def over(p, mat, names):
        a = np.arctan2(p[..., 2], p[..., 0])
        return np.where(np.floor((a + math.pi) / (math.pi / 4)) % 2 == 0, names.index('red'), mat)
    return shot(S, (36, 30, -18, -3), overrides=over)[0]


BEDS = {
    'orange': (['#a8400a', '#e06a12', '#ff9422', '#ffc060'], ['#b8ae9a', '#e8e0cc', '#fffaf0']),
    'pink': (['#9a1a54', '#de3c84', '#ff74ac', '#ffb8d4'], ['#b8ae9a', '#e8e0cc', '#fffaf0']),
    'aqua': (['#0a6a74', '#16a4ac', '#40d4d0', '#a0f4e8'], ['#b89a30', '#f0d050', '#fff4a0']),
}


def air_bed(paint='orange'):
    """An air bed: five fat tubes side by side and a pillow across one end. Whoever the water reaches floats off on one."""
    a, b = BEDS[paint]
    S = Scene()
    S.mat('a', a, gamma=0.85, spec=0.5, outline=a[0])
    S.mat('b', b, gamma=0.85, spec=0.5, outline='#6e6654')
    for n in range(5):
        z = (n - 2) * 4.4
        S.cone((-17.0, 3.0, z), (15.0, 3.0, z), 2.9, 2.9, 'a' if n % 2 == 0 else 'b', 'tube%d' % n)
    S.cone((-19.0, 4.2, -8.6), (-19.0, 4.2, 8.6), 3.8, 3.8, 'a', 'pillow')
    return shot(S, (56, 40, -28, -14), inner=1.4, view=pitched(26.0))[0]


# ---------------------------------------------------------------- what is stretched across the way
BOWS = [['#9a1a44', '#e2386a', '#ff86a8'], ['#b88a10', '#ffd83c', '#fff4a8'], ['#1c4aa0', '#3a78e0', '#8ab8ff'], ['#167a3c', '#34b860', '#8ae8a4'], ['#b85a08', '#f08a1c', '#ffc070']]


def kite_line():
    """The line of a kite pegged across the sand at knee height, with the bows of its tail on it, and the kite at one end."""
    S = Scene()
    S.mat('wood', ['#5e3c14', '#8a5c26', '#b88440', '#e0b06a'], outline='#3a240a')
    S.mat('line', ['#b8a878', '#fff6d2'], outline='#7a6a44')
    for n, ramp in enumerate(BOWS):
        S.mat('bow%d' % n, ramp, gamma=0.85, outline=ramp[0])
    S.mat('kite', ['#9a1a44', '#e2386a', '#ff86a8'], gamma=0.85, outline='#5e0c28')
    S.mat('kite2', ['#b88a10', '#ffd83c', '#fff4a8'], gamma=0.85, outline='#7a5a08')
    x0, x1, y = -33.0, 33.0, 7.6
    for x in (x0, x1):
        S.cone((x, 0, 0), (x, y + 2.0, 0), 1.5, 1.2, 'wood', 'peg%d' % x)
    S.cone((x0, y, 0), (x1, y, 0), 0.62, 0.62, 'line', 'line')
    for n, x in enumerate(np.linspace(x0 + 8, x1 - 16, 6)):
        m = 'bow%d' % (n % len(BOWS))
        for sg in (1, -1):
            S.cone((x, y, 0), (x + 2.6 * sg, y + 1.9, 0), 0.5, 1.5, m, 'b%d%d' % (n, sg))
            S.cone((x, y, 0), (x + 2.6 * sg, y - 1.9, 0), 0.5, 1.5, m, 'b%d%d' % (n, sg))
    # the kite itself, a diamond, stuck in the sand by the far peg
    S.box((x1 - 6.0, 9.0, -3.0), (6.4, 6.4, 0.7), 0.5, 'kite', 'kite')

    def over(p, mat, names):
        x, yy = p[..., 0] - (x1 - 6.0), p[..., 1] - 9.0
        kite = mat == names.index('kite')
        m = np.where(kite & (np.abs(x) + np.abs(yy) > 6.4), names.index('gone'), mat)
        return np.where(kite & (np.abs(x) + np.abs(yy) <= 6.4) & ((x > 0) != (yy > 0)), names.index('kite2'), m)
    S.mat('gone', ['#000000', '#000000'])
    return shot(S, (80, 26, -40, -4), overrides=over, cut=('gone',), inner=2.0)[0]


def fishing_net():
    """A fishing net being hauled across the alley: floats along its top rope, weights along its foot, its ends gathered to the ropes that pull it."""
    S = Scene()
    S.mat('net', ['#1a4a3e', '#2a6a5a', '#3e8a76'], outline='#10302a')
    S.mat('rope', ['#8a7a50', '#c8b884', '#f0e4b8'], outline='#5a4c2c')
    S.mat('float', ['#a8400a', '#f07a20', '#ffb060'], spec=0.6, outline='#6e2804')
    S.mat('lead', ['#3a4254', '#687088', '#a0a8bc'], outline='#222838')
    S.mat('gone', ['#000000', '#000000'], outline='#10302a')
    x0, x1, top = -35.0, 35.0, 11.0
    S.box((0, top / 2 + 0.6, 0), (x1, top / 2 - 0.8, 0.6), 0.3, 'net', 'net')
    S.cone((x0, top, 0), (x1, top, 0), 0.8, 0.8, 'rope', 'rope')
    for sg in (1, -1):                                   # each end is gathered and tied to the rope that hauls it
        S.cone((x1 * sg, top, 0), ((x1 + 3.4) * sg, 5.0, 0), 0.9, 1.3, 'rope', 'end%d' % sg, k=0.4)
        S.cone((x1 * sg, 1.2, 0), ((x1 + 3.4) * sg, 5.0, 0), 0.9, 1.3, 'rope', 'end%d' % sg, k=0.4)
        S.sphere(((x1 + 3.8) * sg, 5.0, 0), 1.7, 'rope', 'end%d' % sg, k=0.4)
    for x in np.linspace(x0 + 4, x1 - 4, 8):
        S.sphere((x, top + 0.2, 0.4), 2.0, 'float', 'f%d' % x)
    for x in np.linspace(x0 + 8, x1 - 8, 7):
        S.sphere((x, 1.2, 0.4), 1.2, 'lead', 'l%d' % x)

    def over(p, mat, names):
        x, y = p[..., 0], p[..., 1]
        mesh = (np.mod(x + y, 5.0) < 1.2) | (np.mod(x - y, 5.0) < 1.2) | (y < 1.5)
        return np.where((mat == names.index('net')) & ~mesh, names.index('gone'), mat)
    return shot(S, (84, 30, -42, -4), overrides=over, holes=('gone',), inner=2.0)[0]


def bunting(w=120):
    """Bandeirinhas: a string of little flags hung across the fair, as at a festa junina."""
    S = Scene()
    S.mat('cord', ['#5a4c3c', '#8a7a64'], outline='#3a3026')
    for n, ramp in enumerate(BOWS):
        S.mat('flag%d' % n, ramp, gamma=0.8, outline=ramp[0])
    S.mat('gone', ['#000000', '#000000'])
    half = w / 2.0 - 2.0
    sag = lambda x: 12.0 - 3.2 * math.cos(math.pi * x / (2 * half))
    xs = np.linspace(-half, half, 14)
    for a, b in zip(xs[:-1], xs[1:]):
        S.cone((a, sag(a), 0), (b, sag(b), 0), 0.62, 0.62, 'cord', 'cord')
    flags = []
    for n, (a, b) in enumerate(zip(xs[:-1], xs[1:])):
        cx, cy = (a + b) / 2, (sag(a) + sag(b)) / 2
        S.box((cx, cy - 4.4, 0.2), (3.4, 4.4, 0.5), 0.2, 'flag%d' % (n % len(BOWS)), 'flag%d' % n)
        flags.append((cx, cy))

    def over(p, mat, names):
        x, y = p[..., 0], p[..., 1]
        m = mat.copy()
        first = names.index('flag0')
        for cx, cy in flags:
            near = (np.abs(x - cx) < 4.2) & (mat >= first) & (mat < first + len(BOWS))
            m = np.where(near & (np.abs(x - cx) > 3.6 * (1.0 - (cy - y) / 9.0)), names.index('gone'), m)
        return m
    return shot(S, (w, 20, -w // 2, 0), overrides=over, cut=('gone',), inner=2.0)[0]


# ---------------------------------------------------------------- what lies soft on the ground
WEED = [['#1c3414', '#2c4e1e', '#40702a', '#5a9038'], ['#2a3a12', '#44581c', '#667c28', '#8ea23a'], ['#16301e', '#22502c', '#30743c', '#48984e']]


def seaweed(w=62, deep=17, seed=3):
    """Sargaço: a long wet heap of weed the tide left, strand over strand, with its little floats. `w` by `deep` is the ground it covers."""
    r = np.random.RandomState(seed)
    S = Scene()
    for n, ramp in enumerate(WEED):
        S.mat('weed%d' % n, ramp, gamma=0.9, spec=0.5, outline='#12240e')
    S.mat('float', ['#8a6a14', '#c8a02c', '#f0d060'], spec=0.8, outline='#4a3808')
    rx, rz = w / 2.0 - 3.0, deep / 2.0 / topdown_sin() - 2.0
    S.ell((0, 0.9, 0), (rx - 2.0, 1.5, rz - 2.0), 0.0, 'weed0', 'bed')
    for n in range(int(w * 0.62)):
        # a strand: three short lengths that wander, lying on the heap
        a = r.uniform(0, 2 * math.pi)
        d = r.uniform(0, 1) ** 0.6
        x, z = rx * 0.94 * d * math.cos(a), rz * 0.94 * d * math.sin(a)
        y = 1.2 + 2.4 * (1 - d) * r.uniform(0.3, 1.0)
        turn = r.uniform(-0.5, 0.5) + (0 if r.rand() < 0.75 else math.pi / 2)
        mat, g, rad = 'weed%d' % r.randint(len(WEED)), 'strand%d' % n, r.uniform(1.1, 1.7)
        p = np.array([x, y, z])
        for _ in range(3):
            q = p + np.array([math.cos(turn) * r.uniform(3.0, 5.5), r.uniform(-0.5, 0.5), math.sin(turn) * r.uniform(3.0, 5.5)])
            q[1] = max(0.9, q[1])
            S.cone(p, q, rad, rad * 0.8, mat, g, k=0.4)
            p, turn, rad = q, turn + r.uniform(-0.9, 0.9), rad * 0.8
        if n % 5 == 0:
            S.sphere(p + np.array([0, 0.9, 0]), 1.05, 'float', 'float%d' % n)
    h = deep + 10
    return shot(S, (w + 8, h, -(w + 8) // 2, -h // 2), inner=1.6)[0]


def topdown_sin():
    return math.sin(math.radians(topdown.CAM))


_BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0


def _hex(c, a=255):
    c = c.lstrip('#')
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), a)


def _smooth(w, h, cell, seed):
    """Noise between 0 and 1 that changes slowly: a value at each corner of a grid of `cell`, blended between."""
    r = np.random.RandomState(seed)
    g = r.rand(h // cell + 3, w // cell + 3)
    ys, xs = np.arange(h) / cell, np.arange(w) / cell
    y0, x0 = ys.astype(int), xs.astype(int)
    fy, fx = (ys - y0)[:, None], (xs - x0)[None, :]
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    a, b = g[y0][:, x0], g[y0][:, x0 + 1]
    c, d = g[y0 + 1][:, x0], g[y0 + 1][:, x0 + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def mud(w=54, h=17, seed=4):
    """
    A puddle of mud, as part of the ground: no line round it, a damp stain where it soaks into
    whatever it lies on, a dark wet edge, and the sky in it here and there.
    """
    r = np.random.RandomState(seed)
    W, H = w + 6, h + 6
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ph = r.uniform(0, 2 * math.pi, 4)
    wet = _smooth(W, H, 7, seed + 1)
    inside = np.zeros((H, W))
    for y in range(H):
        for x in range(W):
            dx, dy = (x - (W - 1) / 2.0) / (w / 2.0), (y - (H - 1) / 2.0) / (h / 2.0)
            a = math.atan2(dy, dx)
            edge = 1.0 + 0.10 * math.sin(3 * a + ph[0]) + 0.07 * math.sin(5 * a + ph[1]) + 0.05 * math.sin(9 * a + ph[2])
            inside[y, x] = (edge - math.hypot(dx, dy)) * (h / 2.0)     # about how many pixels inside the edge
    for y in range(H):
        for x in range(W):
            d = inside[y, x]
            if d < -2.6:
                continue
            if d < 0:                                                  # the stain round it
                if -d / 2.6 < 0.35 + _BAYER[y % 4][x % 4] * 0.75:
                    im.putpixel((x, y), _hex('#4a2c14', 96))
                continue
            lit = wet[y, x] + (0.5 - y / float(H)) * 0.5               # paler where it lies deeper, and toward the top where the sky is in it
            if d < 1.0:
                col = '#5a3a20'
            elif d < 2.2:
                col = '#70502c'
            elif lit > 0.66 and d > 3.0:
                col = '#a88458'
            elif lit > 0.5:
                col = '#96703f'
            else:
                col = '#84603a'
            im.putpixel((x, y), _hex(col))
    px = im.load()
    for k in range(max(2, w // 14)):                                   # the sky in it
        for _ in range(20):
            x, y = r.randint(5, W - 12), r.randint(4, H - 5)
            if inside[y, x] > 3.0 and inside[y, x + 6] > 2.6:
                n = r.randint(3, 6)
                for j in range(n):
                    px[x + j, y] = _hex('#dcecf2')
                for j in range(1, n - 1):
                    px[x + j, y + 1] = _hex('#b4cad6')
                px[x + n + 1, y] = _hex('#dcecf2')
                break
    for k in range(max(2, w // 16)):                                   # a lump or two, lit from the top left
        for _ in range(20):
            x, y = r.randint(5, W - 7), r.randint(4, H - 5)
            if inside[y, x] > 2.4 and px[x, y] != _hex('#dcecf2') and px[x + 1, y] != _hex('#dcecf2'):
                px[x, y], px[x + 1, y] = _hex('#b89468'), _hex('#70502c')
                px[x, y + 1], px[x + 1, y + 1] = _hex('#70502c'), _hex('#5a3a20')
                break
    return im


SEA = dict(deep='#063f8c', dark='#0a5cb0', mid='#1a8cc8', face='#2cb8d8', light='#6fdde6', lip='#b8f4f0', foam='#ffffff', fshade='#b4e4f0', wash='#a8ecdc')
GUSH_FRAMES = 4


def gush(i=0, w=62, h=25):
    """
    A tongue of water that sweeps across the street, going the viewer's right: the colours of the
    wave itself, foam at its front and along its edges, and a tail that thins to nothing.
    """
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    px = im.load()
    k = i % GUSH_FRAMES
    mid = (h - 1) / 2.0

    def half(x):
        u = x / float(w - 1)
        p = (u / 0.72) ** 0.75 if u < 0.72 else math.sqrt(max(0.0, 1.0 - ((u - 0.72) / 0.28) ** 2))
        return (h / 2.0 - 2.4) * p + 0.8 * math.sin(x / 5.0 + k * math.pi / 2) * min(1.0, u * 3)

    for x in range(w):
        u = x / float(w - 1)
        hh = half(x)
        if hh < 0.6:
            continue
        for y in range(h):
            v = (y - mid) / hh
            if abs(v) > 1.0:
                if 1.0 < v and (y - mid) - hh < 1.2 and u > 0.2:
                    px[x, y] = (8, 40, 96, 80)                     # its shadow on the ground
                continue
            if u < 0.3 and _BAYER[y % 4][(x + k) % 4] > u / 0.3:   # the tail thins out
                continue
            rim = 1.0 - abs(v)
            front = (w - 1 - x) / max(hh, 1.0)                     # how far behind the front edge, in its own half heights
            lace = (x * 3 + y * 5 + k * 4) % 11
            if rim * hh < 1.6 or front < 0.5 + 0.25 * math.sin(y * 1.3 + k):
                col = SEA['foam'] if lace % 3 else SEA['fshade']
            elif rim * hh < 2.8 or front < 1.0:
                col = SEA['lip'] if lace % 4 else SEA['foam']
            elif u < 0.3:
                col = SEA['wash']
            elif v < -0.15:
                col = SEA['light'] if (x + k * 3 + y * 2) % 9 > 1 else SEA['lip']
            elif v < 0.4:
                col = SEA['face'] if (x + k * 3 + y * 2) % 13 > 1 else SEA['light']
            else:
                col = SEA['mid'] if (x + k * 3) % 7 else SEA['face']
            px[x, y] = _hex(col)
    for n in range(3):                                              # spray thrown ahead of it
        x = w - 2 - (n * 2 + k) % 4
        y = int(mid) + (n - 1) * 4 + (k % 2)
        if 0 <= x < w and 0 <= y < h and px[x, y][3] == 0:
            px[x, y] = _hex(SEA['foam'])
    return im


# ---------------------------------------------------------------- small things for the album's stickers
def flip_flops():
    """A pair of rubber sandals left on the dry sand, seen from above: blue soles, yellow on top, green straps."""
    S = Scene()
    S.mat('sole', ['#16326e', '#1f4a9a', '#2c66c8', '#4a8ae8'], outline='#0c1c44')
    S.mat('top', ['#b88a10', '#f0c020', '#ffe04a', '#fff4a0'], gamma=0.8, outline='#0c1c44')
    S.mat('strap', ['#0e5a2a', '#1e9a48', '#4ad070'], outline='#083a1a')
    for sg, turn in ((-1, 14.0), (1, -10.0)):
        G = turned(90.0 + turn, at=(5.2 * sg, 0, 0.8 * sg))
        yw = math.radians(-turn)
        S.ell(G(0, 1.1, -1.0), (4.0, 1.2, 7.4), yw, 'sole', 'sole%d' % sg, k=0.8)
        S.ell(G(0, 1.1, 4.6), (4.4, 1.2, 4.6), yw, 'sole', 'sole%d' % sg, k=0.8)
        toe = G(0, 2.6, 5.4)
        for side in (1, -1):
            S.cone(toe, G(3.4 * side, 2.2, 0.2), 0.7, 0.7, 'strap', 'strap%d%d' % (sg, side))

    def over(p, mat, names):
        return np.where((mat == names.index('sole')) & (p[..., 1] > 1.5), names.index('top'), mat)
    im = shot(S, (36, 30, -18, -12), overrides=over, inner=1.2, view=pitched(34.0))[0]
    return im.crop(im.getbbox())


def toy_car(paint='yellow'):
    """A little round car going the viewer's right, as small as the stickers need it: the traffic of the avenue in one picture."""
    ramp = {'yellow': ['#8a5200', '#c88000', '#f4ae10', '#ffd44a', '#fff2a4'], 'blue': ['#16306e', '#2450a4', '#3c7cd8', '#6cacf4', '#b4dcff']}[paint]
    S = Scene()
    S.mat('paint', ramp, spec=0.55, gamma=0.9, outline=ramp[0])
    S.mat('glass', ['#1c2c4c', '#2c4c74', '#4878a4', '#84b8d8', '#dcf4ff'], spec=1.0, gamma=1.15, outline='#101a30')
    S.mat('tyre', ['#0a0a12', '#16161f', '#26263a', '#3c3c58'], gamma=1.2, outline='#040408')
    S.mat('hub', ['#8e9ab0', '#c4cede', '#f4f8ff'], spec=1.0, outline='#2a3040')
    S.mat('lamp', ['#f4d060', '#fff4b0', '#ffffff'], spec=1.0, outline='#7a5a10')
    S.ell((0, 5.6, 0), (14.0, 4.2, 6.2), 0.0, 'paint', 'body', k=1.6)
    S.ell((-1.0, 9.6, 0), (7.4, 4.4, 5.4), 0.0, 'paint', 'body', k=1.6)
    for x in (-8.0, 8.0):
        for sg in (1, -1):
            S.wheel((x, 3.2, 5.4 * sg), 3.2, 1.6, 1.0, 'tyre', 'tyre%d%d' % (x, sg))
        S.wheel((x, 3.2, 6.6), 1.5, 0.8, 0.4, 'hub', 'hub%d' % x)
    S.sphere((13.2, 6.2, 3.6), 1.3, 'lamp', 'lamp')

    def over(p, mat, names):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]
        cabin = (mat == names.index('paint')) & (y > 8.6) & (y < 12.4) & (np.abs(x + 1.0) < 6.0) & (np.abs(x + 0.6) > 0.7)
        return np.where(cabin, names.index('glass'), mat)
    im = shot(S, (40, 28, -20, -4), overrides=over, inner=2.0)[0]
    return im.crop(im.getbbox())


def board_under(paint=('#b88a10', '#ffd83c', '#fff4a8'), stripe=('#9a1a44', '#e2386a')):
    """A surfboard under somebody's feet, for a pose's `with`: it lies the way they face."""
    def add(S, G):
        S.mat('board', list(paint), gamma=0.8, spec=0.6, outline='#7a5a08')
        S.mat('stripe', list(stripe), outline='#5e0c28')
        yw = math.atan2(G(1, 0, 0)[2], G(1, 0, 0)[0])
        S.ell(G(0.4, 0.2, 0), (17.0, 1.3, 4.6), -yw, 'board', 'board')
        S.cone(G(-13.0, 1.2, 0), G(14.0, 1.2, 0), 0.7, 0.7, 'stripe', 'stripe')
    return add


def _still(fn):
    return lambda i: fn()


MODELS = {
    'gull': (GULL_FRAMES, gull),
    'crab': (CRAB_FRAMES, crab),
    'chicken': (HEN_FRAMES, chicken),
    'bola': (ROLL_FRAMES, football),
    'orange': (ROLL_FRAMES, orange),
    'frescobol': (1, _still(frescobol)),
    'pedalinho': (1, pedalinho),
    'parasol-loose': (1, _still(parasol_loose)),
    'boia': (1, _still(swim_ring)),
    'colchao': (1, lambda i: air_bed('orange')),
    'colchao-pink': (1, lambda i: air_bed('pink')),
    'colchao-aqua': (1, lambda i: air_bed('aqua')),
    'kite': (1, _still(kite_line)),
    'net': (1, _still(fishing_net)),
    'bandeirinhas': (1, _still(bunting)),
    'sargaco': (1, lambda i: seaweed(62, 17, 3)),
    'sargaco-big': (1, lambda i: seaweed(102, 21, 5)),
    'lama': (1, lambda i: mud(54, 17, 4)),
    'lama-big': (1, lambda i: mud(90, 21, 8)),
    'gush': (GUSH_FRAMES, gush),
}
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'frames')


def _one(job):
    name, i, path = job
    if not os.path.exists(path):
        MODELS[name][1](i).save(path)
    return path


def frames(folder=OUT, names=None):
    """
    Every frame of every model, each model cut to one box so that its frames stay in step.
    Rendered once into the folder and kept: delete `m-<name>-*.png` there after changing a model.
    """
    os.makedirs(folder, exist_ok=True)
    names = names or list(MODELS)
    jobs = [(name, i, os.path.join(folder, 'm-%s-%d.png' % (name, i))) for name in names for i in range(MODELS[name][0])]
    with Pool(os.cpu_count()) as pool:
        pool.map(_one, jobs, chunksize=1)
    got = {}
    for name in names:
        n = MODELS[name][0]
        full = [Image.open(os.path.join(folder, 'm-%s-%d.png' % (name, i))).convert('RGBA') for i in range(n)]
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
            path = os.path.join(OUT, 'm-%s-%d.png' % (name, i))
            if os.path.exists(path):
                os.remove(path)
    got = frames(names=want)
    pad, k = 4, 6
    w = sum(im.width + pad for im in got.values()) + pad
    h = max(im.height for im in got.values()) + pad * 2
    sheet = Image.new('RGBA', (w, h), (249, 228, 171, 255))
    x = pad
    for name, im in got.items():
        sheet.alpha_composite(im, (x, h - pad - im.height))
        print(name, im.size)
        x += im.width + pad
    out = os.path.join(here, 'out', 'mock', 'models.png')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sheet.resize((sheet.width * k, sheet.height * k), Image.NEAREST).save(out)
    print('wrote', out)
