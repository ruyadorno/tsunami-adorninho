"""The lighthouse, as tall as it is asked to be.

    python3 tools/art/farol.py [preview.png]

One painter for the tower at the end of the last level, which fills most of the view, and for
the pictures of the ending. It is seen as everything that stands in the game is seen: from in
front and a little above, so its bands sag in the middle as rings round a tower do. It gives two
pictures of the same size: the tower in daylight colours, for the game to lay the light of the
hour on, and what shines in it (the lamp, the windows, the open door), which the night leaves alone.
"""
import math
import sys

import numpy as np
from PIL import Image

BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0
INK = (26, 16, 36)


def rgb(c):
    c = c.lstrip('#')
    return np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], float)


WHITE = [rgb(c) for c in ('#6c7494', '#9aa4c0', '#c8d0e2', '#e8ecf6', '#ffffff')]
RED = [rgb(c) for c in ('#5a0e16', '#8c1a20', '#c02c28', '#e4503c', '#ff8a6a')]
STONE = [rgb(c) for c in ('#3a3a4c', '#56566c', '#78788e', '#9c9cb0', '#c0c0d0')]
IRON = [rgb(c) for c in ('#14141e', '#24242e', '#3a3a4a', '#585870')]
GLOW = [rgb(c) for c in ('#b06a10', '#f0a020', '#ffd04a', '#ffec96', '#fffbe0')]


def lit(t):
    """How bright the tower is across its width, t from -1 on the left to 1 on the right: the moon is up on the right."""
    v = 0.43 + 0.5 * math.cos((t - 0.38) * 1.75)
    if t > 0.86:
        v -= (t - 0.86) * 2.4      # the far edge turns away again
    return max(0.0, min(1.0, v))


def farol(height=300, base=124, top=74, bands=6, door=True, windows=3, halo=True):
    """The tower `height` pixels tall, `base` wide at its foot and `top` wide under the gallery: (tower, lights)."""
    w = int(base * 1.12) | 1
    cx = w // 2
    a = np.zeros((height, w, 4), np.uint8)
    g = np.zeros((height, w, 4), np.uint8)

    def put(y, x, col, layer=a):
        if 0 <= y < height and 0 <= x < w:
            layer[y, x, :3] = np.clip(col, 0, 255)
            layer[y, x, 3] = 255

    def shade(ramp, v, y, x):
        k = v * (len(ramp) - 1) + (BAYER[y % 4, x % 4] - 0.5) * 0.9
        return ramp[int(max(0, min(len(ramp) - 1, round(k))))]

    roof = int(height * 0.085)                 # the dome and its finial
    room = int(height * 0.10)                  # the lantern
    rail = max(7 if height >= 100 else 4, int(height * 0.045))    # the gallery's railing, standing in front of the lantern's foot
    deck = max(4, int(height * 0.022))         # the gallery itself
    plinth = max(8, int(height * 0.06))        # the stone course it stands on
    shaft0 = roof + room + deck                # where the tower proper begins
    shaft1 = height - plinth
    half = lambda y: (top + (base - top) * (y - shaft0) / float(shaft1 - shaft0)) / 2.0
    sag = lambda y: 0.085 * 2 * half(y)        # how far a ring round the tower hangs in the middle

    # ---- the shaft, in bands
    for y in range(shaft0, shaft1):
        r = half(y)
        for x in range(int(cx - r), int(cx + r) + 1):
            t = (x - cx) / r
            if abs(t) > 1:
                continue
            # which band: measured along the ring through this pixel
            ring = y - sag(y) * math.sqrt(max(0.0, 1 - t * t))
            k = int((ring - shaft0 + sag(shaft0)) / ((shaft1 - shaft0) / float(bands)))
            ramp = RED if k % 2 == 0 else WHITE
            v = lit(t)
            # a soft shadow under the gallery
            under = (y - shaft0) / (height * 0.05)
            if under < 1:
                v *= 0.55 + 0.45 * under
            put(y, x, shade(ramp, v, y, x))
        put(y, int(cx - r) - 1, INK); put(y, int(cx + r) + 1, INK)

    # ---- the plinth: stone, a little wider, in courses
    for y in range(shaft1, height):
        r = base / 2.0 + 3
        for x in range(int(cx - r), int(cx + r) + 1):
            t = (x - cx) / r
            ring = y - 0.07 * 2 * r * math.sqrt(max(0.0, 1 - t * t))
            v = lit(t) * 0.9
            col = shade(STONE, v, y, x)
            course = int(ring - shaft1 + 20) % 5 == 0
            joint = (x + (int(ring - shaft1 + 20) // 5) * 5) % 11 == 0
            if course or joint:
                col = col * 0.72
            put(y, x, col)
        put(y, int(cx - r) - 1, INK); put(y, int(cx + r) + 1, INK)
    for x in range(int(cx - base / 2.0 - 3), int(cx + base / 2.0 + 4)):
        put(height - 1, x, INK)
        t = (x - cx) / (base / 2.0 + 3)
        put(shaft1 - int(0.02 * base * math.sqrt(max(0.0, 1 - t * t))), x, STONE[4] if t > -0.2 else STONE[2])

    # ---- windows up the shaft, and the door
    def arch(x0, y0, ww, hh, layer, ramp, frame=True):
        for y in range(y0, y0 + hh):
            for x in range(x0, x0 + ww):
                u = (x - x0 - (ww - 1) / 2.0) / (ww / 2.0)
                top_ = y0 + (ww / 2.0) * (1 - math.sqrt(max(0.0, 1 - u * u)))
                if y < top_:
                    continue
                f = (y - y0) / float(hh)
                put(y, x, ramp[int(max(0, min(len(ramp) - 1, (1 - abs(u) * 0.7) * (len(ramp) - 1) - f * 1.2 + 0.5)))], layer)
                if frame and (x in (x0, x0 + ww - 1) or y - top_ < 1.2):
                    put(y, x, INK)

    span = shaft1 - shaft0
    for k in range(windows):
        y = int(shaft0 + span * (0.16 + 0.26 * k))
        off = (-0.34, 0.3, -0.12)[k % 3]
        ww = max(5, int(half(y) * 0.16)) | 1
        x0 = int(cx + off * half(y)) - ww // 2
        arch(x0, y, ww, int(ww * 1.7), a, STONE[:2])
        arch(x0 + 1, y + 1, ww - 2, int(ww * 1.7) - 2, g, GLOW[1:], frame=False)
    if door:
        dw = max(15, int(base * 0.2)) | 1
        dh = int(dw * 1.75)
        x0, y0 = cx - dw // 2, height - 3 - dh
        arch(x0 - 3, y0 - 3, dw + 6, dh + 3, a, STONE[2:])           # the stone round it
        arch(x0, y0, dw, dh, a, IRON[:2])
        arch(x0 + 1, y0 + 1, dw - 2, dh - 1, g, GLOW[1:], frame=False)
        for x in range(x0 - 5, x0 + dw + 5):                          # the step
            for y in range(height - 3, height):
                put(y, x, STONE[3] if y == height - 3 else STONE[1])

    # ---- the gallery: its deck, the brackets under it and the railing
    gw = top / 2.0 * 1.34
    for y in range(shaft0 - deck, shaft0 + 2):
        for x in range(int(cx - gw), int(cx + gw) + 1):
            t = (x - cx) / gw
            ring = y - 0.07 * 2 * gw * math.sqrt(max(0.0, 1 - t * t))
            if shaft0 - deck <= ring + 0.07 * 2 * gw < shaft0 + 2:
                put(int(y), x, shade(IRON, lit(t) * 0.8 + 0.2, y, x))
    for y in range(shaft0 - deck - rail, shaft0 - deck + 4):
        for x in range(int(cx - gw), int(cx + gw) + 1):
            t = (x - cx) / gw
            drop = int(0.07 * 2 * gw * math.sqrt(max(0.0, 1 - t * t)))
            yy = y + drop - int(0.07 * 2 * gw)
            top_rail = y == shaft0 - deck - rail
            post = (x - cx) % 6 == 0
            if top_rail or (post and y > shaft0 - deck - rail):
                put(yy + 3, x, IRON[3] if t > 0 else IRON[2])

    # ---- the lantern: glass with the lamp in it, behind the railing
    lw = top / 2.0 * 0.66
    y0 = roof
    for y in range(y0, y0 + room):
        for x in range(int(cx - lw), int(cx + lw) + 1):
            t = (x - cx) / lw
            mullion = abs(((x - cx) + 300) % max(6, int(lw * 0.5)) - 0) < 1 or y in (y0, y0 + room - 1)
            if a[y, x, 3] and not mullion:
                pass
            if mullion:
                put(y, x, IRON[1] if t < 0.2 else IRON[3])
            else:
                d = math.hypot(t * 0.9, (y - y0 - room * 0.5) / (room * 0.6))
                put(y, x, GLOW[int(max(0, min(4, 4.6 - d * 3.4 + (BAYER[y % 4, x % 4] - 0.5))))], g)
                put(y, x, rgb('#2a3a5a'))
        put(y, int(cx - lw) - 1, INK); put(y, int(cx + lw) + 1, INK)

    # ---- the light round the lamp, thinning out from it
    ly = y0 + room * 0.5
    for y in range(0, int(ly + lw * 2.4) if halo else 0):
        for x in range(w):
            d = math.hypot(x - cx, (y - ly) * 1.1) / (lw * 2.3)
            if d < 1 and not g[y, x, 3] and (1 - d) ** 1.6 * 0.9 > BAYER[y % 4, x % 4]:
                g[y, x] = (255, 236, 150, 120)

    # ---- the roof: a red dome with a ball on top
    rw = lw + 4
    for y in range(0, roof):
        f = y / float(roof)
        if f < 0.22:
            r = 1.6 if f > 0.08 else 0.8
        else:
            r = rw * math.sin(min(1.0, (f - 0.22) / 0.78) * math.pi / 2) ** 0.8
        for x in range(int(cx - r), int(cx + r) + 1):
            t = (x - cx) / max(r, 1)
            put(y, x, shade(RED, lit(t) * (0.75 + 0.25 * f), y, x) if f >= 0.22 else IRON[3])
        if f >= 0.22:
            put(y, int(cx - r) - 1, INK); put(y, int(cx + r) + 1, INK)
    for x in range(int(cx - rw - 2), int(cx + rw + 3)):
        put(roof - 1, x, INK)
    return Image.fromarray(a, 'RGBA'), Image.fromarray(g, 'RGBA')


def lantern(w, h):
    """The top of a small lighthouse with its lamp lit, cut to `w` by `h`: for a sticker."""
    tower, lights = farol(height=60, base=24, top=15, bands=4, windows=0, door=False, halo=False)
    tower.alpha_composite(lights)
    x = (tower.width - w) // 2
    return tower.crop((x, 0, x + w, h))


def night(im, k=(0.5, 0.57, 0.86)):
    """A picture by moonlight."""
    a = np.array(im.convert('RGBA')).astype(float)
    a[..., :3] *= np.array(k)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else 'farol-preview.png'
    sheet = Image.new('RGBA', (460, 320), (20, 26, 70, 255))
    x = 10
    for h, b, t in ((300, 124, 74), (168, 72, 44)):
        body, lights = farol(h, b, t)
        day = body.copy(); day.alpha_composite(lights)
        nt = night(body); nt.alpha_composite(lights)
        sheet.alpha_composite(day, (x, 310 - h)); x += day.width + 8
        sheet.alpha_composite(nt, (x, 310 - h)); x += day.width + 8
    sheet.resize((sheet.width * 3, sheet.height * 3), Image.NEAREST).save(out)
