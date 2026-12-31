"""Tiny SDF raymarcher that turns round primitives into shaded pixel-art sprites."""
import math

import numpy as np
from PIL import Image

def hx(c):
    c = c.lstrip('#'); return np.array([int(c[i:i+2], 16) for i in (0, 2, 4)], dtype=np.float64)

class Scene:
    def __init__(self):
        self.prims = []   # (kind, params, mat, group, k)
        self.mats = {}    # name -> dict(ramp=[colors], spec=float, gamma=float)
        self.matnames = []
        self.view = None  # 3x3 model-to-view rotation; None is the side view of the Escape game
        self.shift = np.zeros(3)  # and where the model's origin lands in view space
    def mat(self, name, ramp, spec=0.0, gamma=1.0, outline=None):
        self.mats[name] = dict(ramp=[hx(c) for c in ramp], spec=spec, gamma=gamma,
                               outline=hx(outline) if outline else None)
        self.matnames.append(name)
    def sphere(self, c, r, mat, group=None, k=0.0):
        self.prims.append(('s', (np.array(c, float), float(r)), mat, group or object(), k))
    def cone(self, a, b, r1, r2, mat, group=None, k=0.0):
        self.prims.append(('c', (np.array(a, float), np.array(b, float), float(r1), float(r2)), mat, group or object(), k))

    def ell(self, c, radii, yaw, mat, group=None, k=0.0):
        self.prims.append(('e', (np.array(c, float), np.array(radii, float), float(yaw)), mat, group or object(), k))

    def box(self, c, half, r, mat, group=None, k=0.0, front=0.0, back=0.0, tuck=0.0):
        """
        A box with round edges, its sides along the axes. `front` and `back` lean its two ends
        in as it goes up (units of x for each unit of y), and `tuck` leans both of its sides in:
        the cabin of a car.
        """
        self.prims.append(('b', (np.array(c, float), np.array(half, float), float(r), float(front), float(back), float(tuck)), mat, group or object(), k))

    def wheel(self, c, radius, half, r, mat, group=None, k=0.0):
        """A disc standing on its edge, its axle along z, with a round shoulder: a tyre, a hub."""
        self.prims.append(('w', (np.array(c, float), float(radius), float(half), float(r)), mat, group or object(), k))

    def ring(self, c, radius, r, mat, group=None, k=0.0, tilt=0.0, squash=1.0):
        """A ring lying flat, its hole up the y axis: a swim ring, a hoop. `tilt` (radians) tips its far side up, and `squash` flattens its tube."""
        self.prims.append(('t', (np.array(c, float), float(radius), float(r), float(tilt), float(squash)), mat, group or object(), k))

    def slab(self, c, half, r, mat, group=None, k=0.0, rot=None):
        """A box with round edges that is turned any way: `rot` takes its own axes to the model's (see `turn`). A table top, an awning, the back of a chair."""
        self.prims.append(('r', (np.array(c, float), np.array(half, float), float(r), np.eye(3) if rot is None else np.array(rot, float)), mat, group or object(), k))

    def _prim_d(self, prim, p):
        kind, prm = prim[0], prim[1]
        if kind == 'r':
            c, hf, r, rot = prm
            q = np.abs((p - c) @ rot) - (hf - r)
            return np.sqrt((np.maximum(q, 0) ** 2).sum(-1)) + np.minimum(q.max(-1), 0) - r
        if kind == 't':
            c, radius, r, tilt, squash = prm
            q = p - c
            ct, st = np.cos(tilt), np.sin(tilt)
            y = q[..., 1] * ct + q[..., 2] * st
            z = -q[..., 1] * st + q[..., 2] * ct
            a = np.sqrt(q[..., 0] ** 2 + z ** 2) - radius
            return (np.sqrt(a ** 2 + (y / squash) ** 2) - r) * min(1.0, squash)
        if kind == 'b':
            c, hf, r, front, back, tuck = prm
            q = p - c
            t = np.clip(q[..., 1] + hf[1], 0, 2 * hf[1])     # how far up the box
            lo, hi = -hf[0] + back * t, hf[0] - front * t
            qx = np.abs(q[..., 0] - (lo + hi) / 2) - ((hi - lo) / 2 - r)
            qy = np.abs(q[..., 1]) - (hf[1] - r)
            qz = np.abs(q[..., 2]) - (hf[2] - tuck * t - r)
            out = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2 + np.maximum(qz, 0) ** 2)
            d = out + np.minimum(np.maximum(qx, np.maximum(qy, qz)), 0) - r
            return d / np.sqrt(1 + max(abs(front), abs(back), abs(tuck)) ** 2)
        if kind == 'w':
            c, radius, hf, r = prm
            q = p - c
            a = np.sqrt(q[..., 0] ** 2 + q[..., 1] ** 2) - (radius - r)
            b = np.abs(q[..., 2]) - (hf - r)
            return np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2) + np.minimum(np.maximum(a, b), 0) - r
        if kind == 'e':
            c, r, a = prm
            q = p - c; ca, sa = np.cos(a), np.sin(a)
            x = q[..., 0] * ca + q[..., 2] * sa; z = -q[..., 0] * sa + q[..., 2] * ca
            kk = np.sqrt((x / r[0]) ** 2 + (q[..., 1] / r[1]) ** 2 + (z / r[2]) ** 2)
            return (kk - 1.0) * r.min()
        if kind == 's':
            c, r = prm
            return np.linalg.norm(p - c, axis=-1) - r
        a, b, r1, r2 = prm
        pa = p - a; ba = b - a
        h = np.clip((pa @ ba) / max(ba @ ba, 1e-9), 0, 1)
        return np.linalg.norm(pa - h[..., None] * ba, axis=-1) - (r1 + (r2 - r1) * h)

    def dist(self, p, want_mat=False):
        if self.view is not None:
            p = (p - self.shift) @ self.view   # view space back to model space
        groups = {}
        order = []
        for prim in self.prims:
            g = id(prim[3]) if not isinstance(prim[3], str) else prim[3]
            d = self._prim_d(prim, p)
            if g not in groups:
                groups[g] = [d, prim[2], prim[4]]; order.append(g)
            else:
                d0, m, k = groups[g]
                k = max(k, prim[4])
                if k > 0:
                    h = np.clip(0.5 + 0.5 * (d - d0) / k, 0, 1)
                    groups[g][0] = d * (1 - h) + d0 * h - k * h * (1 - h)
                else:
                    groups[g][0] = np.minimum(d0, d)
        best = None; bm = None
        for gi, g in enumerate(order):
            d, m, _ = groups[g]
            mi = self.matnames.index(m)
            if best is None:
                best = d.copy(); bm = np.full(d.shape, mi) if want_mat else None
            else:
                if want_mat:
                    closer = d < best
                    bm = np.where(closer, mi, bm)
                best = np.minimum(best, d)
        return (best, bm) if want_mat else best

    def render(self, w, h, x0, y0, ss=4, light=(-0.45, 0.75, 0.55), overrides=None):
        """Sprite of w x h pixels. World window: x in [x0, x0+w], y in [y0, y0+h] (y up)."""
        W, H = w * ss, h * ss
        xs = x0 + (np.arange(W) + 0.5) / ss
        ys = y0 + h - (np.arange(H) + 0.5) / ss
        X, Y = np.meshgrid(xs, ys)
        Z0 = 60.0
        t = np.zeros_like(X)
        hit = np.zeros(X.shape, bool)
        for _ in range(90):
            p = np.stack([X, Y, Z0 - t], -1)
            d = self.dist(p)
            hit = d < 0.04
            t = np.where(hit, t, t + d * 0.85)
            if (t > 120).all(): break
        hit &= t < 120
        p = np.stack([X, Y, Z0 - t], -1)
        _, mat = self.dist(p, want_mat=True)
        if overrides:
            mat = overrides((p - self.shift) @ self.view if self.view is not None else p, mat, self.matnames)
        e = 0.08
        n = np.stack([
            self.dist(p + [e, 0, 0]) - self.dist(p - [e, 0, 0]),
            self.dist(p + [0, e, 0]) - self.dist(p - [0, e, 0]),
            self.dist(p + [0, 0, e]) - self.dist(p - [0, 0, e])], -1)
        n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
        L = np.array(light, float); L /= np.linalg.norm(L)
        diff = np.clip((n @ L) * 0.5 + 0.5, 0, 1) ** 1.35              # wrapped diffuse
        ao = np.ones_like(t)
        for dist_, wgt in ((1.5, 0.45), (3.5, 0.3)):
            dd = self.dist(p + n * dist_)
            ao -= wgt * np.clip((dist_ - dd) / dist_, 0, 1)
        ao = np.clip(ao, 0.25, 1)
        Hh = L + np.array([0, 0, 1.0]); Hh /= np.linalg.norm(Hh)
        spec = np.clip(n @ Hh, 0, 1) ** 28
        rim = np.clip(1 - n[..., 2], 0, 1) ** 3 * np.clip(n[..., 0] * 0.6 + n[..., 1] * 0.4 + 0.3, 0, 1)
        lightv = np.clip(0.08 + 0.92 * diff * ao + 0.18 * rim, 0, 1)
        depth = Z0 - t
        # ---- downsample to pixel art
        out = np.zeros((h, w, 4), np.uint8)
        matpx = -np.ones((h, w), int); dpx = np.full((h, w), -1e9)
        nm = len(self.matnames)
        for j in range(h):
            for i in range(w):
                sl = (slice(j*ss, (j+1)*ss), slice(i*ss, (i+1)*ss))
                hs = hit[sl]
                if hs.mean() < 0.5: continue
                ms = mat[sl][hs]
                m = np.bincount(ms, minlength=nm).argmax()
                sel = hs & (mat[sl] == m)
                lv = lightv[sl][sel].mean(); sp = spec[sl][sel].mean()
                M = self.mats[self.matnames[m]]
                ramp = M['ramp']; nr = len(ramp)
                v = lv ** M['gamma']
                idx = int(np.clip(v * (nr - 0.001), 0, nr - 1))
                if M['spec'] > 0 and sp * M['spec'] > 0.35: idx = nr - 1
                out[j, i, :3] = ramp[idx]; out[j, i, 3] = 255
                matpx[j, i] = m; dpx[j, i] = depth[sl][sel].mean()
        return out, matpx, dpx

    def outline_color(self, m):
        M = self.mats[self.matnames[m]]
        return M['outline'] if M['outline'] is not None else M['ramp'][0] * 0.55

def turn(yaw=0.0, pitch=0.0, roll=0.0):
    """
    The turn of a slab, in degrees: `roll` tips its top toward +x, then `pitch` tips its top
    toward the viewer (+z), then `yaw` swings its +x end toward the viewer.
    """
    a, b, g = math.radians(yaw), math.radians(pitch), math.radians(roll)
    ry = np.array([[math.cos(a), 0, -math.sin(a)], [0, 1, 0], [math.sin(a), 0, math.cos(a)]])
    rx = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]])
    rz = np.array([[math.cos(g), math.sin(g), 0], [-math.sin(g), math.cos(g), 0], [0, 0, 1]])
    return ry @ rx @ rz


def finish(scene, out, matpx, dpx, inner=3.0, outer=True, self_lines=None):
    """Selective outline: silhouette outline in a dark tone of the nearest material, inner lines at depth jumps."""
    h, w = matpx.shape
    res = out.copy()
    for j in range(h):
        for i in range(w):
            if matpx[j, i] >= 0:
                # inner line: a much nearer neighbour of another material sits right or below
                for dj, di in ((0, 1), (1, 0), (0, -1), (-1, 0)):
                    jj, ii = j + dj, i + di
                    if not (0 <= jj < h and 0 <= ii < w and matpx[jj, ii] >= 0): continue
                    same = matpx[jj, ii] == matpx[j, i]
                    nm = scene.matnames[matpx[j, i]]
                    if same and self_lines and nm in self_lines and dpx[jj, ii] - dpx[j, i] > self_lines[nm]:
                        res[j, i, :3] = scene.outline_color(matpx[j, i]); break
                    if dpx[jj, ii] - dpx[j, i] > inner and not same:
                        res[j, i, :3] = (out[j, i, :3] * 0.45 + scene.outline_color(matpx[j, i]) * 0.55).astype(np.uint8)
                        break
            elif outer:
                best = None
                for dj, di in ((0, 1), (1, 0), (0, -1), (-1, 0)):
                    jj, ii = j + dj, i + di
                    if 0 <= jj < h and 0 <= ii < w and matpx[jj, ii] >= 0:
                        if best is None or dpx[jj, ii] > best[0]: best = (dpx[jj, ii], matpx[jj, ii])
                if best:
                    res[j, i, :3] = scene.outline_color(best[1]); res[j, i, 3] = 255
    return Image.fromarray(res, 'RGBA').copy()
