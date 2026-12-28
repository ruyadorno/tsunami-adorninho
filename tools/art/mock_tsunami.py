"""Mock screens of Adorninho against the Tsunami 2, for approving the art before the game is built.

    FUGA=/path/to/fuga-de-adorninho python3 tools/art/mock_tsunami.py

Each screen is the 240 by 240 play view. Adorninho and the people are topdown.py's renders
(tools/art/out/frames, made by build_topdown.py); the sand, the wave, the road and the crates
are painted here; the beach's furniture and the traffic are the Escape game's own sprites,
read from a checkout of that game (FUGA), until this game paints its own.
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import paint
import td_anims
import topdown
from paint import C, Painter, pixels, text, text_width

HERE = os.path.dirname(os.path.abspath(__file__))
FRAMES = os.path.join(HERE, 'out', 'frames')
OUT = os.path.join(HERE, 'out', 'mock')
FUGA = os.environ.get('FUGA', os.path.join(HERE, '..', '..', '..', 'ref', 'fuga-de-adorninho'))
V = 240
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0


def rgb(h):
    return np.array(C(h)[:3], dtype=np.float64)


# ---------------------------------------------------------------- sprites from the Escape game
_ATLAS = {}


def atlas(name):
    if name not in _ATLAS:
        base = os.path.join(FUGA, 'public', 'assets', 'sprites', name)
        im = Image.open(base + '.png').convert('RGBA')
        fr = json.load(open(base + '.json'))['frames']
        items = fr.items() if isinstance(fr, dict) else [(f['filename'], f) for f in fr]
        _ATLAS[name] = {k: im.crop((v['frame']['x'], v['frame']['y'], v['frame']['x'] + v['frame']['w'], v['frame']['y'] + v['frame']['h'])) for k, v in items}
    return _ATLAS[name]


def prop(name, sheet='beach-noon', flip=False):
    im = atlas(sheet)[name]
    return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im


def pickup(name):
    return Image.open(os.path.join(FUGA, 'public', 'assets', 'sprites', name + '.png')).convert('RGBA')


def frame(name, i=0, pose=None):
    """A rendered frame of Adorninho or of one of the people, from the cache or rendered now."""
    path = os.path.join(FRAMES, '%s-%d.png' % (name, i))
    if not os.path.exists(path):
        os.makedirs(FRAMES, exist_ok=True)
        if pose is None:
            pose = td_anims.person(name, i) if name in td_anims.PEOPLE else td_anims.ANIMS[name][1](i)
        topdown.sprite(pose).save(path)
    return Image.open(path).convert('RGBA')


# ---------------------------------------------------------------- noise
def noise(w, h, cell, seed):
    r = np.random.RandomState(seed)
    gw, gh = w // cell + 3, h // cell + 3
    g = r.rand(gh, gw)
    ys, xs = np.arange(h) / cell, np.arange(w) / cell
    y0, x0 = ys.astype(int), xs.astype(int)
    fy, fx = ys - y0, xs - x0
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    a = g[np.ix_(y0, x0)] * (1 - fx) + g[np.ix_(y0, x0 + 1)] * fx
    b = g[np.ix_(y0 + 1, x0)] * (1 - fx) + g[np.ix_(y0 + 1, x0 + 1)] * fx
    return a * (1 - fy[:, None]) + b * fy[:, None]


def dither(v, levels):
    """v in 0..1 to an index 0..levels-1, with an ordered dither between neighbours."""
    h, w = v.shape
    t = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]
    return np.clip(np.floor(v * (levels - 1) + t), 0, levels - 1).astype(int)


# ---------------------------------------------------------------- ground
SAND = ['#eccb88', '#f4d898', '#f9e4ab', '#fdefbf', '#fff6d2']


def sand(seed=3, w=V, h=V):
    n = noise(w, h, 46, seed) * 0.6 + noise(w, h, 17, seed + 1) * 0.3 + noise(w, h, 5, seed + 2) * 0.1
    idx = dither(np.clip((n - 0.3) * 1.6, 0, 1) * 0.6 + 0.3, len(SAND))
    pal = np.array([rgb(c) for c in SAND])
    a = pal[idx]
    r = np.random.RandomState(seed)
    for _ in range(w * h // 90):            # grains
        x, y = r.randint(w), r.randint(h)
        a[y, x] = rgb('#e2bd78') if r.rand() < 0.6 else rgb('#fffbe6')
    for _ in range(w * h // 1500):          # ripples the wind left
        x, y, n_ = r.randint(w - 12), r.randint(h - 3), r.randint(5, 11)
        for i in range(n_):
            yy = y + int(round(1.2 * math.sin(i / n_ * math.pi)))
            a[yy, x + i] = rgb('#e8c684')
            if yy + 1 < h:
                a[yy + 1, x + i] = rgb('#fff6d2')
    return a


def shells(a, seed=5, n=7, box=(0, 80, V, V)):
    r = np.random.RandomState(seed)
    for _ in range(n):
        x, y = r.randint(box[0] + 2, box[2] - 4), r.randint(box[1] + 2, box[3] - 4)
        kind = r.randint(3)
        if kind == 0:      # a shell
            for dx, dy, c in ((0, 0, '#fff4ea'), (1, 0, '#f6c8c0'), (0, 1, '#d89a98'), (1, 1, '#f6c8c0'), (2, 1, '#b87474')):
                a[y + dy, x + dx] = rgb(c)
        elif kind == 1:    # a starfish
            for dx, dy in ((1, 0), (0, 1), (1, 1), (2, 1), (0, 2), (2, 2)):
                a[y + dy, x + dx] = rgb('#f08a3c')
            a[y + 1, x + 1] = rgb('#ffc070')
        else:              # a pebble
            a[y, x] = rgb('#c8b494'); a[y, x + 1] = rgb('#a89478'); a[y + 1, x] = rgb('#a89478'); a[y + 1, x + 1] = rgb('#8a785e')


def footprints(a, path, every=9.0):
    """Bare feet along a path of (x, y) points, left and right in turn."""
    pts = [np.array(p, float) for p in path]
    d, left, k = 0.0, True, 0
    for p, q in zip(pts, pts[1:]):
        seg = np.linalg.norm(q - p)
        u = (q - p) / max(seg, 1e-6)
        nrm = np.array([-u[1], u[0]])
        t = (every - d) if d else 0.0
        while t < seg:
            c = p + u * t + nrm * (2.5 if left else -2.5)
            x, y = int(round(c[0])), int(round(c[1]))
            for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1), (0, 2)):
                if 0 <= y + dy < a.shape[0] and 0 <= x + dx < a.shape[1]:
                    a[y + dy, x + dx] = a[y + dy, x + dx] * 0.86
            left = not left
            t += every
            k += 1
        d = (seg - (t - every)) % every


def shade(a, cx, cy, rx, ry, k=0.8):
    """A flat shadow on the ground."""
    h, w = a.shape[:2]
    y0, y1, x0, x1 = max(0, int(cy - ry)), min(h, int(cy + ry + 1)), max(0, int(cx - rx)), min(w, int(cx + rx + 1))
    if y1 <= y0 or x1 <= x0:
        return
    ys, xs = np.mgrid[y0:y1, x0:x1]
    m = ((xs - cx) / rx) ** 2 + ((ys - cy) / ry) ** 2 <= 1.0
    sub = a[y0:y1, x0:x1]
    sub[m] = sub[m] * np.array([k, k * 0.95, k * 1.02])


# ---------------------------------------------------------------- the wave
SEA = dict(deep='#063f8c', dark='#0a5cb0', mid='#1a8cc8', face='#2cb8d8', light='#6fdde6', lip='#b8f4f0',
           foam='#ffffff', fshade='#b4e4f0', fdark='#7fcfe6', wash='#a8ecdc', wet='#d8b676', wet2='#e4c486')


def wave(a, top=0, height=76, t=0.0, seed=1, ground='sand'):
    """
    The tsunami as the camera sees it: a wall of water coming down the screen. From the top:
    a strip of the sea behind it, the mane of foam on its crest, the shadow under the lip, the
    hollow face, the white water at its foot, the thin sheet running up the sand and the sand
    it has wet.
    """
    h, w = a.shape[:2]
    c = {k: rgb(v) for k, v in SEA.items()}
    r = np.random.RandomState(seed)
    lace = noise(w, h, 4, seed + 11)
    puff = noise(w, h, 7, seed + 13)
    ramp = [c['light'], c['face'], c['face'], c['mid'], c['dark'], c['deep']]
    line = {}
    for x in range(w):
        crest = top + height * 0.17 + 3.0 * math.sin(x / 21.0 + 0.5 + t) + 1.6 * math.sin(x / 8.3 + 2 + t * 2)
        foot = top + height * 0.78 + 2.5 * math.sin(x / 27.0 + 1 + t) + 1.5 * math.sin(x / 11.0 - t)
        tuft = 6.0 + 3.0 * abs(math.sin(x / 5.3 + 1.3 + t * 3)) + 2.0 * math.sin(x / 13.0 + t)
        white_top = foot - 5 - 4.0 * abs(math.sin(x / 7.5 + 0.4 + t * 2)) - 1.5 * math.sin(x / 15.0)
        white_bot = foot + 7 + 3.5 * math.sin(x / 13.0 + 2 - t) + 2.0 * math.sin(x / 5.0 + t)
        edge = white_bot + 10 + 5 * math.sin(x / 19.0 + 2 + t) + 3 * math.sin(x / 7.0 - t)
        line[x] = (crest, white_top)
        for y in range(top, min(h, int(edge) + 9)):
            if y < crest - tuft:                                   # the sea behind the crest
                a[y, x] = c['deep'] if (y + int(2 * math.sin(x / 9.0))) % 5 else c['dark']
            elif y < crest + 2:                                    # the mane of foam on the crest
                g = (y - (crest - tuft)) / (tuft + 2)
                a[y, x] = c['foam']
                if g > 0.62 or (g > 0.35 and puff[y, x] > 0.6):
                    a[y, x] = c['fshade']
                if g > 0.85 and puff[y, x] > 0.5:
                    a[y, x] = c['fdark']
            elif y < crest + 4:                                    # the shadow under the lip
                a[y, x] = c['dark'] if y < crest + 3 else c['mid']
            elif y < white_top - 4 * min(max((puff[y, x] - 0.45) * 6, 0), 1):   # the face
                f = (y - crest - 4) / max(white_top - crest - 4, 1)
                v = f * (len(ramp) - 0.6) + (BAYER[y % 4, x % 4] - 0.5) * 0.8 + 0.5 * math.sin(x / 16.0 + t)
                a[y, x] = ramp[int(np.clip(v, 0, len(ramp) - 1))]
            elif y < white_bot:                                    # white water at its foot
                g = (y - white_top) / max(white_bot - white_top, 1)
                a[y, x] = c['foam']
                if g < 0.12 and puff[y, x] <= 0.55:
                    a[y, x] = c['fshade']
                if g > 0.7:
                    a[y, x] = c['fshade'] if lace[y, x] < 0.7 else c['fdark']
                elif lace[y, x] > 0.74 and g > 0.3:
                    a[y, x] = c['fshade']
            elif y < edge:                                         # the sheet of water on the sand
                g = (y - white_bot) / max(edge - white_bot, 1)
                k = 0.74 - 0.3 * g
                a[y, x] = a[y, x] * (1 - k) + c['wash'] * k
                if lace[y, x] > 0.76 - 0.12 * (1 - g):
                    a[y, x] = c['foam']
                if y >= edge - 1.2:
                    a[y, x] = c['foam'] if (x + int(t * 9)) % 9 else c['fshade']
            else:                                                  # sand the last wave wet
                g = (y - edge) / 8.0
                if BAYER[y % 4, x % 4] > g * 0.9:
                    if ground == 'sand':
                        a[y, x] = c['wet'] if g < 0.35 else c['wet2']
                    else:                                          # paving and tarmac only darken where they are wet
                        a[y, x] = a[y, x] * (0.72 if g < 0.35 else 0.84)
    for _ in range(w // 9):                                         # foam drawn up the face in thin lines
        x0 = r.randint(w)
        crest, white_top = line[x0]
        y0 = int(white_top - 2)
        n = int((white_top - crest - 6) * (0.45 + 0.5 * r.rand()))
        ph = r.rand() * 6
        for i in range(n):
            x = int(x0 + 1.6 * math.sin(i / 4.0 + ph + t * 2)) % w
            y = y0 - i
            if y < crest + 5 or (i + int(ph * 3)) % 6 == 5:
                continue
            a[y, x] = c['lip'] if i > 5 else c['foam']
            if i < 4:
                a[y, (x + 1) % w] = c['foam']
    for _ in range(w // 2):                                         # spray off the crest and off the foot
        x = r.randint(w)
        crest = line[x][0]
        y = int(crest - 8 - r.rand() * 7)
        if top <= y < h and r.rand() < 0.6:
            a[y, x] = c['foam']
        y = int(top + height * 0.78 + 12 + r.rand() * 12)
        if 0 <= y < h and r.rand() < 0.35:
            a[y, x] = c['foam']


def wave_side(a, x_edge=70, t=0.0, seed=2):
    """The wave of the 2007 game, kept for the arena: water from the left, its foam leading."""
    h, w = a.shape[:2]
    c = {k: rgb(v) for k, v in SEA.items()}
    lace = noise(w, h, 4, seed)
    ramp = [c['deep'], c['dark'], c['mid'], c['face'], c['light']]
    for y in range(h):
        e = x_edge + 5 * math.sin(y / 17.0 + t) + 3 * math.sin(y / 6.0 + 1 - t) + 2 * math.sin(y / 31.0)
        for x in range(0, min(w, int(e) + 20)):
            if x < e - 26:
                f = x / max(e - 26, 1)
                v = f * (len(ramp) - 1.2) + (BAYER[y % 4, x % 4] - 0.5) * 0.9 + 0.4 * math.sin(y / 12.0 + x / 30.0)
                a[y, x] = ramp[int(np.clip(v, 0, len(ramp) - 1))]
                if (x * 5 + y * 11) % 53 == 0:
                    a[y, x] = c['lip']
            elif x < e - 6:
                g = (x - (e - 26)) / 20.0
                a[y, x] = c['foam'] if lace[y, x] < 0.72 or g > 0.7 else c['fshade']
                if g < 0.25 and lace[y, x] > 0.5:
                    a[y, x] = c['light']
            elif x < e + 4:
                k = 0.6
                a[y, x] = a[y, x] * (1 - k) + c['wash'] * k
                if lace[y, x] > 0.66 or x >= e + 2.6:
                    a[y, x] = c['foam']
            else:
                g = (x - e - 4) / 14.0
                if BAYER[y % 4, x % 4] > g:
                    a[y, x] = c['wet'] if g < 0.4 else c['wet2']


# ---------------------------------------------------------------- things painted here
CRATES = {
    'wood': ['#5a3a16', '#8a5c26', '#b88440', '#d8a85c', '#f0cc88'],
    'green': ['#0e4a26', '#1c7a3c', '#34a854', '#62d07a', '#a8f0b0'],
    'blue': ['#0c2c6a', '#1c4c9c', '#3070cc', '#5c9cec', '#a4ccff'],
    'red': ['#5a0e16', '#901c22', '#c8342c', '#ec6448', '#ffa888'],
}


def crate(kind='wood', mark=None):
    """The 2007 game's crate from this game's camera: its lid and its front."""
    d, s, m, l, hl = [C(c) for c in CRATES[kind]]
    ink = (26, 16, 36, 255)
    im = Image.new('RGBA', (22, 23), (0, 0, 0, 0))
    g = ImageDraw.Draw(im)
    g.rectangle([0, 0, 21, 22], fill=ink)
    g.rectangle([1, 1, 20, 7], fill=l)          # lid
    g.rectangle([1, 1, 20, 1], fill=hl)
    g.rectangle([3, 3, 18, 5], fill=m)
    g.line([3, 4, 18, 4], fill=l)
    g.rectangle([1, 9, 20, 21], fill=m)         # front
    g.rectangle([1, 9, 20, 10], fill=l)
    g.rectangle([1, 20, 20, 21], fill=s)
    g.rectangle([1, 9, 2, 21], fill=l)
    g.rectangle([19, 9, 20, 21], fill=s)
    for x in (6, 10, 14):
        g.line([x, 11, x, 19], fill=s)
    g.line([1, 8, 20, 8], fill=d)
    if mark == 'x':
        g.line([4, 11, 17, 19], fill=d); g.line([17, 11, 4, 19], fill=d)
    elif mark:
        text(im, 11, 12, mark, hl, 'tiny', shadow=d, center=True)
    return im


def bubble(icon, ring='#ffe690'):
    """A power-up: the thing itself in a ring of light."""
    im = Image.new('RGBA', (24, 24), (0, 0, 0, 0))
    g = ImageDraw.Draw(im)
    g.ellipse([0, 0, 23, 23], fill=(26, 16, 36, 255))
    g.ellipse([1, 1, 22, 22], fill=C(ring))
    g.ellipse([3, 3, 20, 20], fill=(40, 28, 84, 255))
    g.arc([4, 4, 19, 19], 200, 290, fill=(255, 255, 255, 255))
    im.alpha_composite(icon, ((24 - icon.width) // 2, (24 - icon.height) // 2))
    return im


def icon_picole():
    im = Image.new('RGBA', (8, 14), (0, 0, 0, 0))
    g = ImageDraw.Draw(im)
    g.rectangle([1, 0, 6, 8], fill=C('#6fdde6')); g.rectangle([1, 0, 2, 7], fill=C('#d8fbff')); g.rectangle([1, 8, 6, 9], fill=C('#2cb8d8'))
    g.rectangle([3, 10, 4, 13], fill=C('#e8c084'))
    return im


def icon_board():
    im = Image.new('RGBA', (8, 16), (0, 0, 0, 0))
    g = ImageDraw.Draw(im)
    g.ellipse([0, 0, 7, 15], fill=C('#ffd83c')); g.line([4, 1, 4, 14], fill=C('#e2386a')); g.line([3, 1, 3, 14], fill=C('#fff6c0'))
    return im


def icon_chinelo():
    im = Image.new('RGBA', (14, 10), (0, 0, 0, 0))
    g = ImageDraw.Draw(im)
    for x in (0, 7):
        g.rounded_rectangle([x, 0, x + 5, 9], radius=2, fill=C('#34a854'))
        g.line([x + 1, 4, x + 3, 1], fill=C('#fff6c0')); g.line([x + 4, 4, x + 3, 1], fill=C('#fff6c0'))
    return im


def label(im, x, y, s, col='#ffffff', font='tiny', center=True):
    """Lettering with a dark edge all round, for points and calls over the play view."""
    ink = (26, 16, 36, 255)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if dx or dy:
                text(im, x + dx, y + dy, s, ink, font, center=center)
    text(im, x, y, s, C(col), font, center=center)


# ---------------------------------------------------------------- putting a screen together
class Screen:
    def __init__(self, ground):
        self.a = ground
        self.things = []     # (depth, image, x, y)
        self.over = []       # drawn last, in order

    def stand(self, im, x, y, shadow=None, feet=None, lift=0):
        """An image with its feet (bottom centre unless `feet` says the row) at x, y on the ground."""
        fy = im.height if feet is None else feet
        if shadow:
            shade(self.a, x + shadow[2] if len(shadow) > 2 else x, y - 1, shadow[0], shadow[1])
        self.things.append((y, im, int(round(x - im.width / 2)), int(round(y - fy - lift))))

    def who(self, name, i, x, y, lift=0, **kw):
        im = frame(name, i, **kw)
        shade(self.a, x, y - 1, 9 - min(lift, 12) / 4, 3.5 - min(lift, 12) / 8)
        self.things.append((y, im, int(round(x - 36)), int(round(y - topdown.FEET_ROW - lift))))

    def top(self, im, x, y):
        self.over.append((im, int(x), int(y)))

    def image(self):
        im = Image.fromarray(np.clip(self.a, 0, 255).astype(np.uint8), 'RGB').convert('RGBA')
        for _, s, x, y in sorted(self.things, key=lambda t: t[0]):
            im.alpha_composite(s, (x, y)) if 0 <= x and 0 <= y and x + s.width <= im.width and y + s.height <= im.height else paste_clipped(im, s, x, y)
        for s, x, y in self.over:
            paste_clipped(im, s, x, y)
        return im


def paste_clipped(im, s, x, y):
    x0, y0 = max(0, -x), max(0, -y)
    x1, y1 = min(s.width, im.width - x), min(s.height, im.height - y)
    if x1 > x0 and y1 > y0:
        im.alpha_composite(s.crop((x0, y0, x1, y1)), (x + x0, y + y0))


def tilt(im, deg):
    return im.rotate(deg, resample=Image.NEAREST, expand=True)


def coins(S, pts):
    pao = pickup('pao')
    for x, y in pts:
        S.stand(pao, x, y, shadow=(4, 1.5), lift=3)


# ---------------------------------------------------------------- the screens
def beach(t=0.0, frame_i=2):
    """Direction A, the beach: he runs toward the viewer, the people he woke up behind him, the wave behind them."""
    g = sand(3)
    shells(g, 5, 8, (0, 110, V, V))
    footprints(g, [(84, 70), (88, 88), (100, 104), (116, 118), (132, 132)])
    wave(g, 0, 76, t)
    S = Screen(g)
    # what the wave has already taken
    S.top(tilt(prop('parasol-yellow'), 24), 156, 24)
    S.top(prop('bodyboard-aqua'), 26, 50)
    S.top(prop('cast-ride-1'), 206, 3)
    # the line behind him, the last of them with the foam at his heels
    S.who('turista', (frame_i + 5) % 8, 84, 80)
    S.who('banhista', (frame_i + 3) % 8, 96, 99)
    S.who('menina', (frame_i + 6) % 8, 113, 117)
    S.who('run-r', frame_i, 134, 135)
    # ahead of him
    S.stand(crate('wood'), 30, 150, shadow=(12, 3))
    S.stand(crate('wood'), 53, 146, shadow=(12, 3))
    S.stand(crate('green', '>>'), 41, 167, shadow=(12, 3))
    S.stand(prop('parasol-red'), 104, 212, shadow=(20, 5))
    S.stand(prop('lounger'), 80, 220, shadow=(20, 3))
    S.stand(prop('isopor'), 127, 218, shadow=(9, 2))
    S.stand(prop('cart-0'), 210, 188, shadow=(18, 4))
    S.stand(prop('crab-0'), 180, 230, shadow=(8, 2))
    S.stand(prop('castle'), 22, 232, shadow=(11, 3))
    S.stand(pickup('hibiscus'), 224, 232, shadow=(6, 2), lift=3)
    coins(S, [(150, 150), (161, 161), (168, 174), (170, 189), (166, 204), (158, 217)])
    # someone still to be woken up, with the sign that says so
    S.who('turista-selfie', 0, 204, 138, pose=dict(td_anims.idle(0), **td_anims.PEOPLE['turista'], heading=-30, look=20,
                                                   near_arm=[(0.2, 23, 5.9), (4.5, 24.0, 9.0), (8.0, 29.5, 7.0)]))
    im = S.image()
    label(im, 205, 84, '!', '#ffe690', 'arcade')
    label(im, 132, 80, '+300', '#ffffff')
    return im


def avenue(t=0.4, frame_i=5):
    """Direction A, the avenue: the promenade, then two lanes of traffic that will not stop for anybody."""
    g = sand(8)
    c = {k: rgb(v) for k, v in dict(stone='#f4f0e6', stone2='#dcd6c8', black='#2a2632', kerb='#b8b2a4', kerb2='#8e887c',
                                    road='#4a4858', road2='#56546a', road3='#3e3c4c', paint='#f4e4a0', white='#eeeef4', bike='#c2503c', bike2='#a84030').items()}
    # the promenade: black and white stone in waves, as on every Brazilian seafront
    for y in range(70, 112):
        for x in range(V):
            ph = (y - 70 + 5.0 * math.sin(x / 9.0)) % 14
            g[y, x] = c['black'] if ph < 6 else c['stone']
            if ph >= 6 and (x * 3 + y * 5) % 17 == 0:
                g[y, x] = c['stone2']
    g[110:112, :] = c['kerb']; g[112:114, :] = c['kerb2']
    # the cycle lane
    g[114:128, :] = c['bike']
    for x in range(V):
        for y in range(114, 128):
            if (x * 7 + y * 3) % 23 == 0:
                g[y, x] = c['bike2']
    g[127:128, :] = c['white']
    # the road
    n = noise(V, V, 9, 4)
    for y in range(128, 226):
        for x in range(V):
            g[y, x] = c['road'] if n[y, x] < 0.6 else c['road2']
            if (x * 11 + y * 7) % 37 == 0:
                g[y, x] = c['road3']
    for x in range(0, V, 26):                       # the line between the lanes
        g[175:178, x:x + 14] = c['paint']
    for x in range(88, 152, 10):                    # a crossing nobody respects
        g[130:172, x:x + 6] = c['white']; g[181:224, x:x + 6] = c['white']
    g[226:228, :] = c['kerb']; g[228:230, :] = c['kerb2']
    for y in range(230, V):
        for x in range(V):
            g[y, x] = c['stone2'] if (x // 12 + y // 6) % 2 else c['stone']
    wave(g, 0, 62, t, seed=4)
    S = Screen(g)
    S.top(prop('placa-praia'), 14, 22)
    S.top(prop('colchao'), 168, 40)
    S.top(tilt(prop('table-yellow'), 14), 84, 14)
    S.who('banhista', (frame_i + 3) % 8, 152, 98)
    S.who('menina', (frame_i + 6) % 8, 138, 116)
    veh = atlas('vehicles-dawn')
    S.stand(veh['kombi:green'], 62, 170, shadow=(38, 5))
    S.stand(veh['fusca:yellow'].transpose(Image.FLIP_LEFT_RIGHT), 196, 222, shadow=(34, 4))
    S.stand(veh['motoboy:red'], 214, 168, shadow=(18, 3))
    pot = Image.new('RGBA', (26, 10), (0, 0, 0, 0))
    d = ImageDraw.Draw(pot)
    d.ellipse([0, 0, 25, 9], fill=(26, 16, 36, 255)); d.ellipse([2, 2, 23, 8], fill=(12, 10, 20, 255)); d.arc([1, 0, 24, 8], 180, 360, fill=(120, 116, 140, 255))
    S.stand(pot, 122, 152)
    S.who('jump', 2, 122, 150, lift=14)
    S.stand(prop('stack-yellow'), 20, 108, shadow=(10, 3))
    S.stand(prop('cart-1'), 206, 108, shadow=(18, 4))
    coins(S, [(122, 186), (120, 200), (116, 214)])
    S.stand(bubble(icon_board(), '#7ae3d4'), 40, 216, shadow=(8, 2), lift=5)
    im = S.image()
    label(im, 60, 116, 'BIBI!', '#ffe690')
    label(im, 176, 62, '+200', '#ffffff')
    return im


def arena(t=0.0):
    """Direction B, the 2007 game as it was: one screen, the wave from the left, crates to run round, SALVO on the right."""
    g = sand(11)
    shells(g, 6, 5, (90, 10, 200, 230))
    # high ground on the right: the boardwalk the old game called SALVO
    c = {k: rgb(v) for k, v in dict(plank='#c89a5c', plank2='#b08448', gap='#7a5a2e', edge='#5a3e1c', post='#8a6434').items()}
    for y in range(V):
        for x in range(206, V):
            g[y, x] = c['plank'] if (y // 10 + (x - 206) // 40) % 2 else c['plank2']
            if y % 10 == 0:
                g[y, x] = c['gap']
        g[y, 204:206] = c['edge']
        g[y, 202:204] = g[y, 202:204] * 0.8
    footprints(g, [(40, 132), (70, 140), (96, 158), (118, 150), (124, 128), (106, 112), (92, 122), (100, 146), (128, 160), (150, 152)], every=8)
    wave_side(g, 62, t)
    S = Screen(g)
    rows = [(96, 60, 'wood'), (120, 58, 'wood'), (144, 62, 'wood'), (176, 70, 'blue'),
            (108, 138, 'wood'), (170, 120, 'wood'), (176, 144, 'wood'), (182, 168, 'wood'),
            (92, 206, 'wood'), (118, 210, 'red'), (144, 204, 'wood'), (40, 96, 'wood'), (30, 190, 'green')]
    for x, y, k in rows:
        S.stand(crate(k), x, y, shadow=(12, 3))
    S.who('facing', 2, 152, 156)
    S.stand(bubble(icon_picole(), '#7ae3d4'), 150, 106, shadow=(8, 2), lift=5)
    S.stand(bubble(icon_chinelo(), '#ffe690'), 132, 228, shadow=(8, 2), lift=5)
    S.stand(prop('placa-praia'), 216, 60)
    S.stand(prop('coqueiro'), 236, 236)
    im = S.image()
    # the lap he has just run round a crate
    d = ImageDraw.Draw(im)
    for k in range(0, 360, 20):
        x, y = 108 + 22 * math.cos(math.radians(k)), 132 + 13 * math.sin(math.radians(k))
        d.point((x, y), fill=(255, 255, 255, 255)); d.point((x + 1, y), fill=(255, 255, 255, 255))
    label(im, 108, 100, 'VOLTA x2', '#ffe690')
    label(im, 108, 110, '+400', '#ffffff')
    for i, ch in enumerate('SALVO'):
        label(im, 223, 96 + i * 16, ch, '#fff6d2', 'arcade')
    return im


LOB = os.path.join(paint.ROOT, 'node_modules', '@fontsource', 'lobster', 'files', 'lobster-latin-400-normal.woff')
TITLES = {
    'en': ('Adorninho', 'AGAINST THE TSUNAMI'),
    'pt': ('Adorninho', 'CONTRA O TSUNAMI'),
    'fr': ('Adorninho', 'CONTRE LE TSUNAMI'),
}


def logo(lang='en'):
    """The title: the name in the Escape game's script and sunrise, the rest under it, and a 2 the colour of the wave."""
    txt, word = TITLES[lang]
    Sx = 4
    f = ImageFont.truetype(LOB, 40 * Sx)
    f2 = ImageFont.truetype(LOB, 34 * Sx)
    box = f.getbbox(txt)
    w, h = (box[2] - box[0]) // Sx + 40, 78
    mask = Image.new('L', (w * Sx, h * Sx), 0)
    ImageDraw.Draw(mask).text((6 * Sx - box[0], 4 * Sx - box[1]), txt, font=f, fill=255)
    P = Painter(w, h)
    P.grad(0, 2, w, 46, [(0, C('#fffbd0')), (0.45, C('#ffd23a')), (0.8, C('#ff7a2a')), (1, C('#e2386a'))], mask=mask)
    two = Image.new('L', (w * Sx, h * Sx), 0)
    b2 = f2.getbbox('2')
    ImageDraw.Draw(two).text(((w - 30) * Sx - b2[0], 36 * Sx - b2[1]), '2', font=f2, fill=255)
    P.grad(0, 34, w, 74, [(0, C('#ffffff')), (0.4, C('#fff6a0')), (0.75, C('#ffd23a')), (1, C('#ff9a2a'))], mask=two)
    letters = pixels(P, colors=24)
    fat = paint.outline(paint.outline(letters, 0.0), 0.0).copy()
    a = fat.load()
    for y in range(fat.height):
        for x in range(fat.width):
            if a[x, y][3] and not letters.getpixel((x, y))[3]:
                a[x, y] = (58, 16, 56, 255)
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    sh = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    sh.paste((20, 8, 50, 170), (0, 0), fat.getchannel('A'))
    out.alpha_composite(sh, (2, 3))
    out.alpha_composite(fat)
    step = min(9, (w - 52) // len(word))
    x = 10 + ((w - 46) - len(word) * step) // 2
    for i, ch in enumerate(word):
        text(out, x + i * step, 56, ch, (255, 255, 255, 255), 'arcade', shadow=(58, 16, 56, 255), tall=True)
    return out


def title(lang='en'):
    g = sand(21)
    shells(g, 9, 5, (0, 150, V, V))
    footprints(g, [(40, 150), (48, 176), (58, 200)])
    wave(g, 0, 132, 0.8, seed=6)
    S = Screen(g)
    S.top(tilt(prop('parasol-brasil'), 20), 26, 86)
    S.top(prop('bodyboard-aqua'), 70, 122)
    S.who('panic', 1, 58, 214)
    S.stand(prop('crab-1'), 86, 222, shadow=(8, 2))
    S.stand(crate('wood'), 22, 196, shadow=(12, 3))
    im = S.image()
    lg = logo(lang)
    im.alpha_composite(lg, ((V - lg.width) // 2 + 4, 6))
    # the menu, as the Escape game's title has it
    items = {'en': ['PLAY', 'STORY', 'TIPS', 'BEST RUNS', 'ALBUM 0/20', 'SHARE'],
             'pt': ['JOGAR', 'HISTÓRIA', 'DICAS', 'RECORDES', 'ÁLBUM 0/20', 'ENVIAR'],
             'fr': ['JOUER', 'HISTOIRE', 'ASTUCES', 'RECORDS', 'ALBUM 0/20', 'PARTAGER']}[lang]
    panel = Image.new('RGBA', (124, 16 + 13 * len(items) + 14), (24, 14, 56, 226))
    d = ImageDraw.Draw(panel)
    d.rectangle([0, 0, panel.width - 1, panel.height - 1], outline=(122, 108, 214, 255))
    for i, s in enumerate(items):
        text(panel, 22, 10 + i * 13, s, C('#ffd83c') if i == 0 else (255, 255, 255, 255), 'arcade', tall=True)
    text(panel, 9, 10, '>', C('#ffd83c'), 'arcade')
    text(panel, panel.width // 2, panel.height - 12, 'adorninho.com', (150, 140, 220, 255), 'tiny', center=True)
    im.alpha_composite(panel, (104, 100))
    bar = Image.new('RGBA', (V, 14), (16, 10, 36, 235))
    d = ImageDraw.Draw(bar)
    d.rectangle([62, 3, 69, 10], fill=C('#f4c020')); d.rectangle([72, 3, 79, 10], fill=C('#34b860'))
    text(bar, 86, 4, {'en': 'CHOOSE', 'pt': 'ESCOLHER', 'fr': 'CHOISIR'}[lang], (255, 255, 255, 255), 'tiny')
    d.rectangle([142, 3, 149, 10], fill=C('#3a78e0'))
    text(bar, 156, 4, 'OK', (255, 255, 255, 255), 'tiny')
    im.alpha_composite(bar, (0, V - 14))
    return im


def poses():
    """Every pose rendered so far, on one sheet."""
    lines = [[('run-ll', 8, 'RUN, HARD LEFT')], [('run-l', 8, 'RUN, LEFT')], [('run', 8, 'RUN')], [('run-r', 8, 'RUN, RIGHT')], [('run-rr', 8, 'RUN, HARD RIGHT')],
             [('panic', 8, 'THE WAVE AT HIS HEELS')], [('jump', 6, 'JUMP AND LAND'), ('hit', 2, 'OUCH')], [('facing', 8, 'EIGHT WAYS')],
             [('celebrate', 6, 'SAFE!'), ('surf', 2, 'SURF')], [('idle', 4, 'IDLE')],
             [('banhista', 4, 'PEOPLE: SWIMMER'), ('turista', 4, 'PEOPLE: TOURIST')], [('menina', 4, 'PEOPLE: GIRL')]]
    cw, ch, cols = 56, 64, 8
    sheet = Image.fromarray(np.clip(sand(31, cols * cw + 8, len(lines) * ch + 6), 0, 255).astype(np.uint8), 'RGB').convert('RGBA')
    for j, line in enumerate(lines):
        x = 4
        y = 4 + j * ch
        for name, n, words in line:
            for i in range(n):
                f = frame(name, i if name not in td_anims.PEOPLE else i * 2).crop((8, 10, 64, 68))
                sheet.alpha_composite(f, (x + i * cw, y))
            label(sheet, x + 2, y + ch - 7, words, '#ffffff', 'tiny', center=False)
            x += n * cw
    return sheet


def weave(n=48):
    """A few seconds of him steering down the beach, for a GIF: the run in all five states."""
    frames = []
    for k in range(n):
        ph = 2 * math.pi * k / n
        s = math.sin(ph)
        steer = int(round(2 + 2 * math.cos(ph)))           # where he is turning
        if k == 0:
            half = sand(3, V, V // 2)
            g = np.concatenate([half, half[::-1]], axis=0)   # a strip that meets itself top and bottom
        ground = np.roll(g, -(k * 5) % V, axis=0).copy()
        wave(ground, 0, 58, k * 2 * math.pi / n)
        S = Screen(ground)
        x = 120 + 52 * s
        back = lambda d: 120 + 52 * math.sin(ph - d)
        S.who('turista', (k + 5) % 8, back(1.05), 78)
        S.who('banhista', (k + 3) % 8, back(0.7), 97)
        S.who('menina', (k + 6) % 8, back(0.35), 116)
        S.who(['run-ll', 'run-l', 'run', 'run-r', 'run-rr'][steer], k % 8, x, 135)
        for px_, py_, nm in [(34, 60, 'parasol-red'), (206, 180, 'parasol-blue'), (120, 20, 'castle'), (60, 150, 'chair-green'), (150, 110, 'isopor')]:
            yy = (py_ - k * 5) % V + 62
            if yy > 78:
                S.stand(prop(nm), px_, yy, shadow=(14, 4))
        frames.append(S.image())
    return frames


def save(im, name, scale=3):
    os.makedirs(OUT, exist_ok=True)
    im.convert('RGB').save(os.path.join(OUT, name + '.png'))
    if scale:
        im.convert('RGB').resize((im.width * scale, im.height * scale), Image.NEAREST).save(os.path.join(OUT, name + '@%dx.png' % scale))


if __name__ == '__main__':
    want = sys.argv[1:] or ['beach', 'avenue', 'arena', 'title', 'poses', 'weave']
    if 'beach' in want:
        save(beach(), 'a-beach')
    if 'avenue' in want:
        save(avenue(), 'a-avenue')
    if 'arena' in want:
        save(arena(), 'b-arena')
    if 'title' in want:
        for lang in TITLES:
            save(title(lang), 'title-' + lang)
    if 'poses' in want:
        save(poses(), 'poses', scale=2)
    if 'weave' in want:
        fr = [f.convert('RGB').resize((V * 2, V * 2), Image.NEAREST) for f in weave()]
        os.makedirs(OUT, exist_ok=True)
        fr[0].save(os.path.join(OUT, 'weave.gif'), save_all=True, append_images=fr[1:], duration=66, loop=0)
    print('mock:', ', '.join(want))
