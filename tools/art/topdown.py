"""Adorninho seen from the tsunami game's camera: in front of him and a little above.

The figure is the Escape game's own (adorninho.py): the same spheres and cones, the same
colour ramps, the same painted face. Here the whole model is turned for a camera that looks
down on the beach, so one skeleton gives him running toward the viewer, turning to either
side, leaning into a turn and looking back over his shoulder.

A pose here is an Escape pose plus:
  heading  degrees he runs to the viewer's right of straight down the screen (0 faces the viewer)
  look     degrees his head turns further than his body
  lean     degrees his whole body tips to the viewer's right, pivoting on his feet
  flip     degrees his whole body has turned head over heels, forward, about his middle
"""
import math

import numpy as np

import adorninho as A
from sdf import finish

CAM = 24.0            # degrees the camera looks down
W, H, X0, Y0 = 72, 72, -36, -7
FEET_ROW = H + Y0     # image row of the ground under him


PIVOT = np.array([0.0, 17.0, 0.0])   # the middle of him, which a flip turns about


def view_matrix(lean=0.0, cam=CAM, flip=0.0):
    """Model space to view space: a rotation and where the model's origin lands."""
    g, f, t = math.radians(-lean), math.radians(cam), math.radians(flip)
    rz = np.array([[math.cos(g), -math.sin(g), 0], [math.sin(g), math.cos(g), 0], [0, 0, 1]])
    rx = np.array([[1, 0, 0], [0, math.cos(f), -math.sin(f)], [0, math.sin(f), math.cos(f)]])
    fl = np.array([[1, 0, 0], [0, math.cos(t), -math.sin(t)], [0, math.sin(t), math.cos(t)]])
    A = rx @ rz @ fl
    return A, rx @ rz @ (PIVOT - fl @ PIVOT)


def face(im, S, matpx, info, R, shift):
    """The Escape game's face, painted where the turned head shows it."""
    px = im.load()
    Hd = info['Hd']
    mode = info['face']
    skin = {S.matnames.index('skin'), S.matnames.index('blush')}
    centre = R @ Hd((0, 0, 0)) + shift

    def proj(az, el):
        a, e = math.radians(az), math.radians(el)
        p = R @ Hd((A.RX * math.cos(e) * math.cos(a), A.RY * math.sin(e), A.RZ * math.cos(e) * math.sin(a))) + shift
        n = p - centre
        return p[0] - X0, (Y0 + H) - p[1], n[2] / np.linalg.norm(n)

    def put(x, y, col):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < W and 0 <= y < H and matpx[y, x] in skin:
            px[x, y] = col + (255,)

    DARK, HI, GLOSS = (22, 16, 34), (255, 255, 255), (70, 66, 130)
    for az in (27, -27):
        cx, cy, vis = proj(az, 1)
        if vis < 0.12:
            continue
        ex, _, _ = proj(az + 9, 1)
        wide = 3 if abs(ex - cx) > 1.0 else 2
        x0 = int(round(cx - wide / 2 + 0.01))
        y0 = int(round(cy - 2.5))
        if mode == 'ouch':
            left = cx < proj(0, 1)[0]
            pts = [(0, 1), (1, 2), (0, 3)] if left else [(wide - 1, 1), (wide - 2, 2), (wide - 1, 3)]
            if wide == 3:
                pts += [(2, 2)] if left else [(0, 2)]
            for i, j in pts:
                put(x0 + i, y0 + j, DARK)
            continue
        if mode in ('blink', 'grin'):
            for i in range(wide):
                put(x0 + i, y0 + (3 if mode == 'blink' else 1), DARK)
            if mode == 'grin':
                put(x0 - 1, y0 + 2, DARK)
                put(x0 + wide, y0 + 2, DARK)
            continue
        if mode == 'panic':     # eyes wide: a white ring round a small pupil
            for j in range(-1, 5):
                for i in range(-1, wide + 1):
                    if (i in (-1, wide)) and (j in (-1, 4)):
                        continue
                    put(x0 + i, y0 + j, HI)
            for j in (1, 2):
                for i in range(wide - 1):
                    put(x0 + i + (1 if wide == 3 else 0), y0 + j, DARK)
            continue
        for j in range(5):
            for i in range(wide):
                if wide == 3 and j in (0, 4) and i in (0, 2):
                    continue
                put(x0 + i, y0 + j, DARK)
        put(x0 if wide == 2 else x0 + 1, y0 + 1, HI)
        put(x0 + wide - 1, y0 + 3, GLOSS)
    nx, ny, vis = proj(5, -13)
    if vis > 0.1:
        nx, ny = int(round(nx)), int(round(ny))
        for dx, dy, col in A.NOSE:
            put(nx + dx, ny + dy, col)
    # The mouth: as much of it as the turned head shows.
    ends = [a for a in range(-21, 22, 3) if proj(a, -31.5)[2] > 0.15]
    if len(ends) < 4:
        return
    lx, ly, _ = proj(ends[-1], -31.5)
    rx, ry, _ = proj(ends[0], -31.5)
    x0, x1 = int(round(min(lx, rx))), int(round(max(lx, rx)))
    y0 = int(round((ly + ry) / 2)) - 1
    wd = x1 - x0 + 1
    RED, TONGUE = (110, 20, 30), (236, 110, 100)
    if mode in ('ouch', 'panic'):
        cx = (x0 + x1) // 2
        tall = 4 if mode == 'panic' else 3
        for j in range(tall):
            for i in range(3):
                put(cx - 1 + i, y0 + j, RED if not (i == 1 and 0 < j < tall - 1) else TONGUE)
        return
    if mode == 'grit':
        for i in range(1, wd - 1):
            put(x0 + i, y0 + 1, RED)
        put(x0, y0, RED)
        put(x1, y0, RED)
        return
    if mode == 'sad':
        cx = (x0 + x1) // 2
        for i in (-1, 0, 1):
            put(cx + i, y0 + 1, RED)
        return
    for j, (off, n, kind) in enumerate([(0, wd, 'teeth'), (0, wd, 'dark'), (1, wd - 2, 'tongue'), (2, wd - 4, 'dark2')]):
        for i in range(max(n, 0)):
            col = {'teeth': (255, 255, 255), 'dark': RED, 'dark2': (80, 12, 24)}.get(kind)
            if kind == 'tongue':
                col = TONGUE if 0 < i < n - 1 else RED
            put(x0 + off + i, y0 + j, col)
    put(x0 - 1, y0, (150, 70, 50))
    put(x1 + 1, y0, (150, 70, 50))


def sprite(pose=None, outfit='aloha', ss=4, cam=CAM):
    """
    One 72x72 frame of the figure from the tsunami camera. A pose may bring `with`, a function
    that puts more into the scene before it is rendered (a bicycle under him): it is given the
    scene and a function from pose space to model space.
    """
    P = dict(pose or {})
    more = P.pop('with', None)
    heading = P.pop('heading', 0.0)
    look = P.pop('look', 0.0)
    lean = P.pop('lean', 0.0)
    flip = P.pop('flip', 0.0)
    rise = P.pop('rise', 0.0)   # pixels the figure sits higher in its frame, for a move that needs room under him
    P['body_yaw'] = 90.0 - heading
    P['head_yaw'] = 90.0 - heading - look
    S, ov, info = A.build(outfit, P)
    if more:
        more(S, lambda x, y, z: A.yaw((x, y, z), math.radians(P['body_yaw'])))
    R, shift = view_matrix(lean, cam, flip)
    shift = shift + np.array([0.0, rise, 0.0])
    S.view, S.shift = R, shift
    out, matpx, dpx = S.render(W, H, X0, Y0, ss=ss, overrides=ov)
    im = finish(S, out, matpx, dpx, self_lines={'hair': 1.6})
    face(im, S, matpx, info, R, shift)
    return im
