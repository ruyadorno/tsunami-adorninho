"""The houses of the fishing village, painted onto the ground of a level.

A house is seen as everything in this game is, from in front and a little above: the front
slope of its roof of clay tiles, from the ridge down to the eaves, and under the eaves its
front wall, in a colour of its own, with a painted skirting, a door and a shuttered window.
A long wall of an alley is two or three houses side by side, each its own colour. What stands
on a roof says where this is: a blue water tank, a dish for the television.

    house(g, x0, y0, w, h, k)     # paints one block of houses into the picture `g` (rows, columns, RGB as floats)
"""
import numpy as np


def rgb(c):
    c = c.lstrip('#')
    return np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float64)


INK = rgb('#3a1c16')
# Clay tiles from the gutter between two rows of them up to the light on their backs, new and weathered.
TILES = [
    ['#7c2e1c', '#a8442a', '#c8603a', '#e07a4c', '#f4a06c'],
    ['#74301e', '#9c4a30', '#b86444', '#d08058', '#e8a47c'],
    ['#6c3424', '#8e4c38', '#a8644c', '#c07e62', '#d8a084'],
]
# A front wall, and the skirting, door and shutters that go with it.
FRONTS = [
    dict(wall='#f6d8a0', skirt='#c8683c', door='#2e6c9c', shut='#2e6c9c'),
    dict(wall='#f4b8a8', skirt='#a84a54', door='#6e4426', shut='#fff6e6'),
    dict(wall='#a8d8e8', skirt='#2e6c9c', door='#f4f0e6', shut='#2e6c9c'),
    dict(wall='#c8e6a8', skirt='#3e8a4a', door='#7a4a2a', shut='#3e8a4a'),
    dict(wall='#f4f0e2', skirt='#3a78c8', door='#3a78c8', shut='#3a78c8'),
    dict(wall='#e8c0e0', skirt='#8a4a9a', door='#5a3a6a', shut='#fff6e6'),
    dict(wall='#ffe08a', skirt='#d8842a', door='#2e7a5a', shut='#2e7a5a'),
    dict(wall='#f0a890', skirt='#8a3a2a', door='#f4f0e6', shut='#8a3a2a'),
]
WALL_H = 33           # how tall a front wall is drawn, under the eaves
DOOR = (12, 24)       # a door's width and height
WINDOW = (11, 11)


def _put(g, x, y, col):
    if 0 <= y < g.shape[0] and 0 <= x < g.shape[1]:
        g[y, x] = col


def _rect(g, x0, y0, x1, y1, col):
    """Fills the columns x0 to x1 and rows y0 to y1, both ends counted, as much of them as is in the picture."""
    X0, X1, Y0, Y1 = max(0, x0), min(g.shape[1] - 1, x1), max(0, y0), min(g.shape[0] - 1, y1)
    if X0 <= X1 and Y0 <= Y1:
        g[Y0:Y1 + 1, X0:X1 + 1] = col


def roof(g, x0, y0, x1, y1, k):
    """The front slope of a tiled roof, from the ridge at its top to the eaves at its bottom."""
    t = [rgb(c) for c in TILES[k % len(TILES)]]
    for y in range(max(0, y0), min(g.shape[0], y1 + 1)):
        row = y - y0
        shade = 1.06 - 0.14 * row / max(1, y1 - y0)                 # the light falls off down the slope
        for x in range(max(0, x0), min(g.shape[1], x1 + 1)):
            col = (x - x0) % 4
            lap = (row + ((x - x0) // 4 % 2) * 3) % 6               # where one tile laps over the next, staggered from row to row
            if col == 0:
                c = t[0] if lap else t[0] * 0.8
            elif lap == 0:
                c = t[1]
            elif lap == 1 and col == 2:
                c = t[4]
            else:
                c = t[3] if col == 2 else t[2]
            if ((x - x0) // 4 * 7 + row // 6 * 13 + k * 5) % 11 == 0 and col:   # a tile here and there is older than the rest
                c = c * 0.86
            g[y, x] = np.clip(c * shade, 0, 255)
    # the ridge: a row of capping tiles, the light on them
    _rect(g, x0, y0, x1, y0, INK)
    for x in range(max(0, x0), min(g.shape[1], x1 + 1)):
        seam = (x - x0) % 6 == 5
        _put(g, x, y0 + 1, t[1] if seam else t[4])
        _put(g, x, y0 + 2, t[1] if seam else t[3])
        _put(g, x, y0 + 3, t[0])
    # the eaves: the ends of the tiles, and the dark under them
    for x in range(max(0, x0), min(g.shape[1], x1 + 1)):
        col = (x - x0) % 4
        _put(g, x, y1 - 1, t[0] if col == 0 else t[4] if col == 2 else t[3])
        _put(g, x, y1, t[0] * 0.75 if col == 0 else t[2])
    _rect(g, x0, y1 + 1, x1, y1 + 1, INK)


def tank(g, x, y):
    """A blue water tank on the roof, as every house here has: its lid, the light down its left side, its shadow on the tiles."""
    for dy in range(4, 12):
        for dx in range(2, 14):
            xx, yy = x + dx, y + dy
            if 0 <= yy < g.shape[0] and 0 <= xx < g.shape[1]:
                g[yy, xx] = g[yy, xx] * 0.72
    body = [rgb('#1e4c9a'), rgb('#2e68c0'), rgb('#4a8ae0'), rgb('#7ab0f4')]
    for dy in range(0, 10):
        for dx in range(0, 11):
            edge = dx in (0, 10) or dy == 9
            if dy < 2 and dx in (0, 10):
                continue
            c = rgb('#122c60') if edge else body[3] if dx in (2, 3) else body[2] if dx < 6 else body[1] if dx < 8 else body[0]
            _put(g, x + dx, y + dy, c)
    for dx in range(1, 10):
        _put(g, x + dx, y, rgb('#122c60'))
        _put(g, x + dx, y + 1, rgb('#a8d0ff') if dx < 7 else body[3])
        _put(g, x + dx, y + 2, body[3] if dx < 5 else body[2])
        _put(g, x + dx, y + 3, rgb('#122c60') if dx in (1, 9) else body[1])
    _put(g, x + 5, y - 1, rgb('#122c60'))


def dish(g, x, y):
    """A dish for the television, turned up to the sky, on its little mast."""
    for dy in range(6, 11):
        for dx in range(3, 12):
            xx, yy = x + dx, y + dy
            if 0 <= yy < g.shape[0] and 0 <= xx < g.shape[1]:
                g[yy, xx] = g[yy, xx] * 0.76
    rows = ['..oooooo..', '.o++++--o.', 'o++++----o', 'o+++--*--o', '.o-----=o.', '..oo==oo..', '....oo....', '....oo....', '...oooo...']
    cols = {'o': rgb('#3e4660'), '+': rgb('#f4f6fc'), '-': rgb('#c8cede'), '=': rgb('#98a2b8'), '*': rgb('#3e4660')}
    for dy, line in enumerate(rows):
        for dx, ch in enumerate(line):
            if ch != '.':
                _put(g, x + dx, y + dy, cols[ch])


def door(g, x, foot, paint, k):
    """A door of two leaves in a pale frame, a step under it."""
    w, h = DOOR
    c = rgb(paint)
    frame = rgb('#fff6e6') if paint != '#f4f0e6' else rgb('#8a6a4a')
    _rect(g, x - 1, foot - h - 1, x + w, foot, frame)
    _rect(g, x, foot - h, x + w - 1, foot, c)
    _rect(g, x, foot - h, x + w - 1, foot - h, c * 0.6)                 # the dark under the lintel
    _rect(g, x + w // 2, foot - h + 1, x + w // 2, foot, c * 0.6)       # where the leaves meet
    for xx in (x + 1, x + w // 2 + 2):                                  # a panel in each leaf
        _rect(g, xx, foot - h + 3, xx + 2, foot - h + 11, c * 0.8)
        _rect(g, xx, foot - 9, xx + 2, foot - 3, c * 0.8)
        _rect(g, xx, foot - h + 3, xx, foot - h + 11, np.clip(c * 1.25 + 14, 0, 255))
    _put(g, x + w // 2 - 2, foot - 11, rgb('#ffd83c') if k % 2 else rgb('#2a1c14'))
    _rect(g, x - 2, foot + 1, x + w + 1, foot + 1, rgb('#d8d0c0'))      # the step


def window(g, x, top, paint, flowers):
    """A window with its shutters open to either side, and now and then a box of flowers on its sill."""
    w, h = WINDOW
    c = rgb(paint)
    _rect(g, x - 4, top, x - 1, top + h - 1, c)                          # shutters
    _rect(g, x + w, top, x + w + 3, top + h - 1, c)
    for xx in (x - 4, x + w):
        _rect(g, xx, top, xx + 3, top, c * 0.6)
        for yy in range(top + 2, top + h - 1, 2):
            _rect(g, xx + 1, yy, xx + 2, yy, c * 0.78)
    _rect(g, x - 1, top - 1, x + w, top + h, rgb('#fff6e6'))
    _rect(g, x, top, x + w - 1, top + h - 1, rgb('#22365a'))
    _rect(g, x, top, x + w - 1, top + 1, rgb('#162440'))
    _rect(g, x + w // 2, top, x + w // 2, top + h - 1, rgb('#fff6e6'))
    _rect(g, x, top + h // 2, x + w - 1, top + h // 2, rgb('#fff6e6'))
    _rect(g, x + 1, top + 2, x + 2, top + 3, rgb('#8ac0e8'))             # the sky in a pane
    _put(g, x + w - 3, top + h - 3, rgb('#4a78a8'))
    _rect(g, x - 2, top + h + 1, x + w + 1, top + h + 1, rgb('#d8d0c0')) # the sill
    if flowers:
        _rect(g, x - 1, top + h - 1, x + w, top + h, rgb('#8a5a2a'))
        for xx in range(x - 1, x + w + 1):
            _put(g, xx, top + h - 2, rgb('#3e9a4a') if (xx + top) % 3 else rgb('#f04a5a') if (xx // 3) % 2 else rgb('#ffd04a'))
            if (xx + top) % 4 == 0:
                _put(g, xx, top + h - 3, rgb('#58b050'))


def front(g, x0, y0, x1, y1, k, edges):
    """One house's front wall between two columns: its colour, its skirting, and a door and a window where there is room for them."""
    look = FRONTS[k % len(FRONTS)]
    wall, skirt = rgb(look['wall']), rgb(look['skirt'])
    w = x1 - x0 + 1
    for y in range(max(0, y0), min(g.shape[0], y1 + 1)):
        for x in range(max(0, x0), min(g.shape[1], x1 + 1)):
            c = wall * (0.96 if (x * 7 + y * 13 + k) % 23 == 0 else 1.0)
            if y - y0 < 3:
                c = wall * 0.70                                           # the shadow of the eaves
            elif y - y0 < 4:
                c = wall * 0.86
            if y > y1 - 6:
                c = skirt if y > y1 - 5 else skirt * 0.7
            g[y, x] = c
    _rect(g, x0, y1, x1, y1, skirt * 0.62)
    if not edges[0]:
        _rect(g, x0, y0, x0, y1, wall * 0.62)                             # where it meets its neighbour
    if w < 20:
        return
    foot = y1 - 1
    # the door a little to one side, the window in what is left: which side depends on the house
    dw, ww = DOOR[0], WINDOW[0] + 8
    if w >= dw + ww + 12:
        gap = (w - dw - ww) // 3
        if k % 2:
            door(g, x0 + gap, foot, look['door'], k)
            window(g, x0 + gap * 2 + dw + 4, y0 + 9, look['shut'], k % 3 == 0)
        else:
            window(g, x0 + gap + 4, y0 + 9, look['shut'], k % 3 == 0)
            door(g, x0 + gap * 2 + ww, foot, look['door'], k)
    elif w >= ww + 8 and k % 2:
        window(g, x0 + (w - WINDOW[0]) // 2, y0 + 9, look['shut'], k % 3 == 0)
    else:
        door(g, x0 + (w - dw) // 2, foot, look['door'], k)


def house(g, x0, y0, w, h, k=0):
    """
    A block of the village from this camera, in the room x0 to x0 + w and y0 to y0 + h of the
    picture: a tiled roof, and under it the front of one house, or of two or three side by side
    when the block is long. A block that runs off the side of the picture is cut by it.
    """
    x1, y1 = x0 + w - 1, y0 + h - 1
    wall_h = min(WALL_H, h // 2)
    eaves = y1 - wall_h
    X0, X1 = max(0, x0), min(g.shape[1] - 1, x1)
    # the fronts first, then the roof over them
    n = 1 if w < 78 else 2 if w < 150 else 3
    cuts = [x0 + round(w * i / n) for i in range(n + 1)]
    for i in range(n):
        a, b = cuts[i], cuts[i + 1] - 1
        front(g, a, eaves + 2, b, y1, k * 3 + i * 5, (i == 0, i == n - 1))
        roof(g, a, y0, b, eaves, k + i)
        if i:
            _rect(g, a, y0, a, eaves + 1, INK)                            # the wall between two roofs
            _rect(g, a + 1, y0 + 1, a + 1, eaves, rgb(TILES[(k + i) % len(TILES)][4]))
        # what stands on the roof: on most, a tank or a dish
        room = b - a + 1
        pick = (k * 7 + i * 3) % 5
        if room >= 34 and eaves - y0 >= 22:
            at = a + 6 + (k * 11 + i * 17) % max(1, room - 26)
            if pick in (0, 3):
                tank(g, at, y0 + 7 + (k + i) % 6)
            elif pick == 1:
                dish(g, at, y0 + 6 + (k + i) % 6)
    # its outline, and its shadow on the ground at its foot
    for x in (X0, X1):
        if x in (x0, x1):
            g[max(0, y0):y1 + 1, x] = INK
    if y1 + 1 < g.shape[0]:
        g[y1 + 1, X0:X1 + 1] = g[y1 + 1, X0:X1 + 1] * 0.7
