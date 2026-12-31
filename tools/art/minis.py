"""The figure drawn small, for the album's stickers: all of him in the room his head takes in the game.

It is the same model in the same light from the same camera (adorninho.py, topdown.py), made
smaller before it is rendered and not shrunk after, so that its lines stay a pixel wide. Only
the face is painted anew, in the few pixels a head this size has.

    mini(pose, scale)            # one picture of the figure, cut to what is drawn
"""
import math

import numpy as np

import adorninho as A
import topdown
from sdf import finish


def shrink(S, s, first=0):
    """Makes every shape of the scene from `first` on `s` times its size, about the origin."""
    for n, (kind, prm, mat, group, k) in enumerate(S.prims):
        if n < first:
            continue
        if kind == 's':
            prm = (prm[0] * s, prm[1] * s)
        elif kind == 'c':
            prm = (prm[0] * s, prm[1] * s, prm[2] * s, prm[3] * s)
        elif kind == 'e':
            prm = (prm[0] * s, prm[1] * s, prm[2])
        elif kind == 'b':
            prm = (prm[0] * s, prm[1] * s, prm[2] * s) + tuple(prm[3:])
        elif kind == 'w':
            prm = (prm[0] * s, prm[1] * s, prm[2] * s, prm[3] * s)
        elif kind == 't':
            prm = (prm[0] * s, prm[1] * s, prm[2] * s) + tuple(prm[3:])
        S.prims[n] = (kind, prm, mat, group, k * s)


def face(im, S, matpx, info, R, shift, s, x0, y0):
    """Two eyes and a mouth, where the turned head shows them."""
    px = im.load()
    w, h = im.size
    Hd = info['Hd']
    skin = {S.matnames.index('skin'), S.matnames.index('blush')}
    centre = R @ (Hd((0, 0, 0)) * s) + shift

    def proj(az, el):
        a, e = math.radians(az), math.radians(el)
        p = R @ (Hd((A.RX * math.cos(e) * math.cos(a), A.RY * math.sin(e), A.RZ * math.cos(e) * math.sin(a))) * s) + shift
        n = p - centre
        return p[0] - x0, (y0 + h) - p[1], n[2] / np.linalg.norm(n)

    def put(x, y, col):
        x, y = int(math.floor(x)), int(math.floor(y))
        if 0 <= x < w and 0 <= y < h and matpx[y, x] in skin:
            px[x, y] = col + (255,)

    dark, red = (22, 16, 34), (150, 36, 44)
    mode = info['face']
    for az in (27, -27):
        x, y, vis = proj(az, 2)
        if vis < 0.12:
            continue
        if mode in ('grin', 'blink'):
            put(x - 0.5, y, dark)
            put(x + 0.5, y, dark)
        else:
            put(x, y - 1, dark)
            put(x, y, dark)
    ends = [a for a in (-14, 0, 14) if proj(a, -32)[2] > 0.15]
    for a in ends:
        x, y, _ = proj(a, -32)
        put(x, y, red)
    if mode in ('grin', 'smile') and len(ends) == 3:
        x, y, _ = proj(0, -32)
        put(x, y, (255, 255, 255))
        put(x, y + 1, red)


def mini(pose, scale=0.58, outfit='aloha', box=(44, 44, -22, -6), ss=4, cam=topdown.CAM):
    """
    The figure in a pose of td_anims, `scale` times the size he has in the game. A pose may
    bring `with`, as for topdown.sprite: what it adds is made smaller with him.
    """
    P = dict(pose or {})
    more = P.pop('with', None)
    heading, look = P.pop('heading', 0.0), P.pop('look', 0.0)
    lean, flip, rise = P.pop('lean', 0.0), P.pop('flip', 0.0), P.pop('rise', 0.0)
    P['body_yaw'] = 90.0 - heading
    P['head_yaw'] = 90.0 - heading - look
    S, ov, info = A.build(outfit, P)
    if more:
        more(S, lambda x, y, z: A.yaw((x, y, z), math.radians(P['body_yaw'])))
    shrink(S, scale)
    R, shift = topdown.view_matrix(lean, cam, flip)
    shift = (shift + np.array([0.0, rise, 0.0])) * scale
    S.view, S.shift = R, shift
    w, h, x0, y0 = box
    out, matpx, dpx = S.render(w, h, x0, y0, ss=ss, overrides=lambda p, mat, names: ov(p / scale, mat, names))
    im = finish(S, out, matpx, dpx, inner=3.0 * scale + 0.6, self_lines={'hair': 1.6 * scale + 0.4})
    face(im, S, matpx, info, R, shift, scale, x0, y0)
    return im.crop(im.getbbox())
