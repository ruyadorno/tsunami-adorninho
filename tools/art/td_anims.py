"""Adorninho's moves for the tsunami game, as poses for topdown.py.

He runs toward the viewer with the wave behind him, so the run is built to read from the
front: elbows out, knees high, the shoulders twisting against the hips. A turn is the same
run with a heading and a lean, and the arm on the outside of the turn thrown out for balance.
"""
import math

import anims

# Steering states, from hard left to hard right (the viewer's left and right): heading, lean.
STEER = [(-44, -16), (-23, -8), (0, 0), (23, 8), (44, 16)]


def _arm(s, side, lift=0.0):
    """One arm of the front run. s is -1 (pulled back) to 1 (punched forward)."""
    f, b = max(s, 0.0), max(-s, 0.0)
    elbow = (1.2 * s - 0.5, 18.4 + 1.2 * b + lift * 3.0, (8.8 + lift * 3.4) * side)
    hand = (2.2 + 5.2 * f - 3.6 * b, 16.6 + 4.6 * f + 0.6 * b + lift * 7.0, (7.6 - 1.6 * f + lift * 7.0) * side)
    return [(0.2, 23.0, 5.9 * side), elbow, hand]


def run(i, steer=2, face='smile'):
    """Eight frames of the run toward the viewer, in one of the five steering states."""
    heading, lean = STEER[steer]
    c = math.cos(2 * math.pi * i / 8)
    turn = (steer - 2) / 2.0            # -1 hard left .. 1 hard right
    p = dict(pitch=10.0, head_tilt=-0.04, root=(0, 13.4 + anims.BOB[i % 4] * 1.3), stance=3.7,
             near_foot=anims.stride(i, 0.95, 1.25), far_foot=anims.stride(i + 4, 0.95, 1.25),
             # near is his right side, which the viewer sees on the left
             near_arm=_arm(-c, 1, lift=max(turn, 0.0) * 0.9), far_arm=_arm(c, -1, lift=max(-turn, 0.0) * 0.9),
             heading=heading + 7.0 * c, look=-7.0 * c - turn * 14.0, lean=lean + 2.0 * math.sin(2 * math.pi * i / 8),
             face=face)
    return p


def panic(i):
    """The wave is at his heels: arms in the air, eyes wide, glancing back."""
    c = math.cos(2 * math.pi * i / 8)
    up = lambda side, k: [(0.2, 23.0, 5.9 * side), (0.5, 26.5 + k, 10.8 * side), (2.0 + k, 32.0 + 2 * k, (11.5 + k) * side)]
    return dict(pitch=14.0, head_tilt=0.06, root=(0, 13.4 + anims.BOB[i % 4] * 1.5), stance=3.8,
                near_foot=anims.stride(i, 1.05, 1.35), far_foot=anims.stride(i + 4, 1.05, 1.35),
                near_arm=up(1, c), far_arm=up(-1, -c), heading=8.0 * c, look=(28.0 if i < 4 else -6.0) - 8.0 * c,
                lean=3.0 * c, face='panic')


def _wide(elbow, hand):
    """Both arms the same, out to the sides: points for the near arm, mirrored for the far one."""
    near = [(0.2, 23.0, 5.9), elbow, hand]
    far = [(x, y, -z) for x, y, z in near]
    return dict(near_arm=near, far_arm=far)


def _tuck(sg):
    return [(0, 13.5, 3.2 * sg), (4.5, 11.6, 6.6 * sg), (0.5, 8.0, 6.0 * sg), (4.0, 6.4, 6.8 * sg)]


JUMP = [
    # the crouch: arms thrown back and down
    dict(pitch=15, root=(0, 10.4), stance=4.2, near_foot=(0.6, 2.4, 0), far_foot=(0.6, 2.4, 0), face='grit', **_wide((-3.0, 19.0, 9.6), (-5.5, 15.4, 11.2))),
    # off the ground: stretched out, arms in a V
    dict(pitch=2, root=(0, 14.4), stance=3.4, head_tilt=0.08, near_foot=(-0.5, 3.0, -62), far_foot=(0.6, 3.8, -50), **_wide((1.0, 27.0, 10.6), (2.4, 32.6, 12.6))),
    # the top: knees up and out, arms wide
    dict(pitch=-2, root=(0, 13.5), head_tilt=0.10, near_foot=_tuck(1), far_foot=_tuck(-1), face='grin', **_wide((0.5, 23.6, 12.0), (1.6, 25.6, 17.0))),
    # coming down: legs reaching for the sand, arms left behind in the air
    dict(pitch=-4, root=(0, 13.5), stance=3.8, head_tilt=-0.06, near_foot=(1.5, 3.4, -30), far_foot=(-1.5, 4.8, -56), **_wide((0.0, 27.6, 10.0), (-1.0, 33.0, 11.6))),
    # the landing, and up out of it
    dict(pitch=22, head_pitch=8, root=(-1.0, 9.8), stance=4.4, near_foot=(3.0, 2.4, 0), far_foot=(-1.5, 2.4, 0), **_wide((1.0, 19.4, 11.0), (3.0, 16.4, 14.0))),
    dict(pitch=14, head_pitch=6, root=(-0.5, 11.9), stance=4.0, near_foot=(2.6, 2.4, 0), far_foot=(-1.8, 2.4, 0), **_wide((0.6, 19.0, 9.6), (2.6, 15.6, 10.6))),
]


def jump(i):
    return dict(JUMP[i])


FLIP_RISE = 8.0   # the flip's frames hold him this much higher, so that the ball he makes stays inside them


def flip(i):
    """The front flip, a second press of Jump in the air: off the ground stretched, round in a ball, open for the sand."""
    if i == 0:
        p = dict(JUMP[1]); p.update(flip=18, face='grit', rise=FLIP_RISE)
        return p
    if i == 7:
        p = dict(JUMP[3]); p.update(flip=338, face='grin', rise=FLIP_RISE)
        return p
    knee = lambda sg: [(0, 13.5, 3.0 * sg), (6.4, 16.6, 4.6 * sg), (5.4, 10.6, 4.3 * sg), (8.6, 9.2, 4.5 * sg)]
    return dict(pitch=28, head_pitch=44, root=(0, 13.5), near_foot=knee(1), far_foot=knee(-1), face='grit', flip=i * 48.0, rise=FLIP_RISE,
                **_wide((4.4, 19.4, 8.2), (7.2, 15.4, 5.6)))


def spin(i, side):
    """The sidestep, a double press of a side button: one turn on the spot while he slides across. side is -1 (left) or 1."""
    k = [0.0, 1.0, 1.6, 1.0, 0.0, 1.0, 1.6, 1.0][i]
    return dict(heading=side * 45.0 * i, lean=side * (15.0 - 5.0 * abs(4 - i) / 4), pitch=4, root=(0, 13.0 + k * 0.4), stance=3.2,
                near_foot=(0.6, 2.6, -8), far_foot=(-1.5, 6.4 + k, -42), face='grin',
                **_wide((0.4, 22.4, 12.0), (1.2, 23.6 + k, 17.0)))


def leap(i, side):
    """The long leap to one side, Jump at the end of a sidestep: stretched out flat, then tucking for the landing."""
    if i == 0:
        return dict(heading=side * 78.0, pitch=58, head_pitch=22, root=(0, 14.5), stance=2.6, lean=side * 4.0, face='grit',
                    near_foot=(-7.5, 4.8, -60), far_foot=(-9.5, 7.6, -72), near_arm=(128, 150), far_arm=(138, 160))
    return dict(heading=side * 70.0, pitch=34, head_pitch=14, root=(0, 13.0), stance=3.0, lean=side * 8.0, face='grin',
                near_foot=(5.5, 4.4, 20), far_foot=(1.5, 5.6, -10), near_arm=(96, 120), far_arm=(70, 110))


def tap(i, side):
    """Waking somebody as he runs past: the run, with the arm on their side thrown out to them."""
    p = run(i * 4 + 1, 2 + side)
    reach = [(0.2, 23.0, 5.9 * -side), (1.0, 22.4, 12.0 * -side), (2.6, 22.0, 17.4 * -side)]
    p['far_arm' if side > 0 else 'near_arm'] = reach
    p['look'] = p['look'] + side * 30.0
    p['face'] = 'grin'
    return p


def hit(i):
    p = dict(anims.HIT[i])
    p.update(stance=4.0, lean=[-10, 6][i])
    return p


def surf(i):
    """On a board: side on, knees bent, arms out, looking where the wave takes him."""
    k = [0.0, 0.6][i]
    return dict(heading=72, look=-52, lean=[-6, 4][i], pitch=14, root=(0, 10.6 + k), stance=3.0, face='smile',
                near_foot=(6.5, 2.4, 0), far_foot=(-6.0, 2.4, 0),
                near_arm=[(0.2, 23, 5.9), (4.5, 22.0 + k, 9.5), (9.5, 23.5 + k, 10.5)],
                far_arm=[(0.2, 23, -5.9), (-4.0, 21.5 - k, -9.0), (-9.0, 22.5 - k, -9.5)])


# The bicycle, in pose space: x is the way it goes, y is up. Its wheels, its frame and where the rider touches it.
BIKE = dict(rear=(-11.5, 7.4), front=(13.5, 7.4), wheel=7.4, crank=(0.8, 7.2), arm=2.8, seat=(-3.6, 15.6), head=(10.0, 16.6), bar=(11.6, 21.0), grip=4.8, pedal=3.6)
BIKE_PAINT = {
    'red': ['#5a0e16', '#901c22', '#c8342c', '#ec6448', '#ffa888'],
    'teal': ['#06323a', '#0c5560', '#148a94', '#2cc0c0', '#8cf0e4'],
    'yellow': ['#8a5a00', '#c48a00', '#f0b810', '#ffd84a', '#fff09a'],
}


# Who rides which bicycle (see PEOPLE).
RIDERS = {'red': 'turista', 'teal': 'menina', 'yellow': 'banhista'}
RIDE_FRAMES = 4


def bicycle(i, paint='red', frames=4):
    """What ride() puts under the rider: two wheels, a frame, a saddle, the bars and the pedals where his feet are."""
    turn = -2 * math.pi * i / frames

    def add(S, G):
        S.mat('tyre', ['#0a0a12', '#16161f', '#26263a', '#3c3c58'], gamma=1.2, outline='#040408')
        S.mat('steel', ['#5a6478', '#8e9ab0', '#c4cede', '#f4f8ff'], spec=1.0, outline='#2a3040')
        S.mat('paint', BIKE_PAINT[paint], spec=0.6, outline=BIKE_PAINT[paint][0])
        r = BIKE['wheel']
        for cx, cy in (BIKE['rear'], BIKE['front']):
            n = 16
            ring = [G(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n), 0) for k in range(n + 1)]
            for a, b in zip(ring, ring[1:]):
                S.cone(a, b, 1.05, 1.05, 'tyre', 'tyre%d' % cx)
            for k in range(3):        # spokes that turn with the wheel
                a = turn * 1.0 + math.pi * k / 3
                S.cone(G(cx - (r - 1) * math.cos(a), cy - (r - 1) * math.sin(a), 0), G(cx + (r - 1) * math.cos(a), cy + (r - 1) * math.sin(a), 0), 0.32, 0.32, 'steel', 'spoke%d' % cx)
            S.sphere(G(cx, cy, 0), 1.1, 'steel')
        bb, seat, head = BIKE['crank'], BIKE['seat'], BIKE['head']
        tube = lambda a, b, w=0.85: S.cone(G(a[0], a[1], 0), G(b[0], b[1], 0), w, w, 'paint', 'frame')
        tube(bb, (seat[0] + 0.4, seat[1] - 1.0)); tube((seat[0] + 0.6, seat[1] - 2.0), (head[0], head[1] - 0.6)); tube(bb, (head[0], head[1] - 2.2))
        tube(bb, BIKE['rear'], 0.7); tube((seat[0] + 0.5, seat[1] - 2.0), BIKE['rear'], 0.7)
        tube((head[0], head[1] + 0.8), BIKE['front'], 0.8)
        S.cone(G(head[0], head[1], 0), G(BIKE['bar'][0], BIKE['bar'][1], 0), 0.6, 0.6, 'steel')
        S.cone(G(BIKE['bar'][0], BIKE['bar'][1], -BIKE['grip']), G(BIKE['bar'][0], BIKE['bar'][1], BIKE['grip']), 0.7, 0.7, 'tyre', 'bar')
        S.ell(G(seat[0] - 0.4, seat[1] + 0.3, 0), (3.0, 0.9, 1.6), 0.0, 'tyre', 'saddle')
        # the cranks and the pedals
        for sg in (1, -1):
            px, py = bb[0] + sg * BIKE['arm'] * math.cos(turn), bb[1] + sg * BIKE['arm'] * math.sin(turn)
            S.cone(G(bb[0], bb[1], sg * 1.4), G(px, py, sg * 2.2), 0.5, 0.5, 'steel')
            S.cone(G(px, py, sg * 2.0), G(px, py, sg * (BIKE['pedal'] + 1.6)), 0.75, 0.75, 'tyre', 'pedal%d' % sg)
    return add


def ride(i, paint='red', frames=4):
    """On a bicycle, side on, going the viewer's right: leaning to the bars, the legs going round with the pedals."""
    turn = -2 * math.pi * i / frames
    pitch = 20.0
    root = (BIKE['seat'][0] + 0.6, BIKE['seat'][1] + 3.2 + 0.3 * math.sin(2 * turn))
    ct, st = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))

    def local(x, y, z):
        """A point of pose space as the body-local point an arm is given in."""
        dx, dy = x - root[0], y - root[1]
        return (dx * ct - dy * st, 13.5 + dx * st + dy * ct, z)

    bb = BIKE['crank']
    foot = lambda sg: (bb[0] + sg * BIKE['arm'] * math.cos(turn) - 1.2, bb[1] + sg * BIKE['arm'] * math.sin(turn) + 2.1, -8 + 14 * sg * math.sin(turn))
    arm = lambda sg: [(0.2, 23.0, 5.9 * sg), local(BIKE['bar'][0] - 5.2, BIKE['bar'][1] - 0.6, 7.8 * sg), local(BIKE['bar'][0] - 0.4, BIKE['bar'][1] + 0.9, BIKE['grip'] * sg)]
    p = dict(heading=90, look=-32, lean=0, pitch=pitch, head_pitch=4, root=root, stance=BIKE['pedal'], face='smile',
             near_foot=foot(1), far_foot=foot(-1), near_arm=arm(1), far_arm=arm(-1))
    p['with'] = bicycle(i, paint, frames)
    return p


def celebrate(i):
    p = dict(anims.celebrate(i))
    p.pop('body_yaw'); p.pop('head_yaw')
    return p


def idle(i):
    p = dict(anims.idle(i))
    p.pop('body_yaw'); p.pop('head_yaw')
    return p


def asleep(i):
    """Flat on a towel, feet to the viewer's right: somebody who has not noticed anything."""
    return dict(heading=90, pitch=-84, head_pitch=-78, root=(0, 4.4 + 0.2 * i), stance=3.4, face='blink',
                near_foot=(11.5, 2.6, 60), far_foot=(11.0, 2.6, 70), near_arm=(-150, -165), far_arm=(-40, -20))


def facing(k):
    """One frame of the run in each of eight directions, for menus and for wherever he is steered freely."""
    p = dict(anims.run(2 if k % 2 else 0))
    p.update(heading=k * 45, look=0, stance=3.4)
    return p


# name -> (frames, pose function)
ANIMS = {
    'run-ll': (8, lambda i: run(i, 0)),
    'run-l': (8, lambda i: run(i, 1)),
    'run': (8, lambda i: run(i, 2)),
    'run-r': (8, lambda i: run(i, 3)),
    'run-rr': (8, lambda i: run(i, 4)),
    'panic': (8, panic),
    'jump': (6, jump),
    'flip': (8, flip),
    'spin-l': (8, lambda i: spin(i, -1)),
    'spin-r': (8, lambda i: spin(i, 1)),
    'leap-l': (2, lambda i: leap(i, -1)),
    'leap-r': (2, lambda i: leap(i, 1)),
    'tap-l': (2, lambda i: tap(i, -1)),
    'tap-r': (2, lambda i: tap(i, 1)),
    'hit': (2, hit),
    'surf': (2, surf),
    'celebrate': (6, celebrate),
    'idle': (4, idle),
    'facing': (8, facing),
}

# The people of the beach: the same build in other colours (see `mats` in adorninho.py).
SKIN_DARK = ['#3a1c14', '#5e3020', '#8a4c30', '#b06a44', '#cc8a5c', '#e6ac80']
SKIN_TAN = ['#7a3e2a', '#a85e3c', '#cc8454', '#e6a674', '#f6c698', '#ffe2bc']
PEOPLE = {
    # a swimmer in yellow trunks: the shirt is his own skin
    'banhista': dict(hair='curly', mats=dict(skin=SKIN_DARK, aloha=SKIN_DARK[1:], tee=SKIN_DARK[2:], flower=SKIN_DARK[2:],
                                               shorts=['#8a5a00', '#c48a00', '#f0b810', '#ffd84a', '#fff09a'], blush=['#a0583c', '#b06a44'],
                                               bead=SKIN_DARK[1:4])),
    # a tourist: green shirt, pale, slick hair
    'turista': dict(hair='slick', mats=dict(aloha=['#0e4a3a', '#147a56', '#1fa870', '#4ad08e', '#96f0b8'], flower=['#e8e8f0', '#ffffff', '#ffffff', '#ffffff'],
                                             shorts=['#5a4a3a', '#8a745a', '#b89c78', '#dcc49c', '#f4e4c4'], hair=['#3a1c08', '#5a2e10', '#7a4418', '#a05e24', '#c88038', '#f0b060'])),
    # a girl in a pink top
    'menina': dict(mats=dict(skin=SKIN_TAN, aloha=['#8a1456', '#c02078', '#e8409a', '#ff78bc', '#ffb4dc'], flower=['#ffe060', '#fff0a0', '#ffffff', '#ffffff'],
                              tee=['#8a1456', '#c02078', '#e8409a', '#ff78bc'], shorts=['#2a1a5a', '#44308a', '#6a50c0', '#9a80e8', '#c8b4ff'],
                              hair=['#1c0c04', '#341808', '#52280e', '#723c18', '#986028', '#c89048'], blush=['#e88a70', '#f09a84'])),
    # the lifeguard: red trunks and the yellow shirt of the post
    'salvavidas': dict(hair='slick', mats=dict(skin=SKIN_TAN, aloha=['#8a6a00', '#c49a00', '#f0c810', '#ffe04a', '#fff29a'], flower=['#d8342c', '#ec6448', '#ffffff', '#ffffff'],
                                                tee=['#8a6a00', '#c49a00', '#f0c810', '#ffe04a'], shorts=['#5a0e16', '#901c22', '#c8342c', '#ec6448', '#ffa888'],
                                                hair=['#0c0806', '#1c120c', '#2e1e14', '#44301e', '#5e442c', '#806040'], blush=['#e88a70', '#f09a84'])),
    # the picolé vendor: all in white, as the carts' sellers are
    'vendedor': dict(hair='curly', mats=dict(skin=SKIN_DARK, aloha=['#8a96a8', '#b4c0d0', '#dce4ee', '#f4f8fc', '#ffffff'], flower=['#3a78e0', '#6aa0f0', '#ffffff', '#ffffff'],
                                              tee=['#8a96a8', '#b4c0d0', '#dce4ee', '#f4f8fc'], shorts=['#0c2c6a', '#1c4c9c', '#3070cc', '#5c9cec', '#a4ccff'], blush=['#a0583c', '#b06a44'],
                                              bead=SKIN_DARK[1:4])),
    # the grandmother: grey hair, a lilac dress
    'vovo': dict(mats=dict(skin=SKIN_TAN, aloha=['#4a2a6a', '#6e449a', '#9668c8', '#be96e8', '#e2c8ff'], flower=['#ffe060', '#fff0a0', '#ffffff', '#ffffff'],
                            tee=['#4a2a6a', '#6e449a', '#9668c8', '#be96e8'], shorts=['#4a2a6a', '#6e449a', '#9668c8', '#be96e8', '#e2c8ff'],
                            hair=['#5a5a66', '#7c7c8a', '#a0a0ae', '#c4c4d0', '#e2e2ea', '#ffffff'], blush=['#e88a70', '#f09a84'])),
    # a fisherman of the village: a blue shirt faded by the sun, grey at the temples
    'pescador': dict(hair='slick', mats=dict(skin=SKIN_DARK, aloha=['#1c3a5a', '#2e5a86', '#4a82b4', '#78aad8', '#b0d2f4'], flower=['#e8e8f0', '#ffffff', '#ffffff', '#ffffff'],
                                              tee=['#1c3a5a', '#2e5a86', '#4a82b4', '#78aad8'], shorts=['#5a4a3a', '#8a745a', '#b89c78', '#dcc49c', '#f4e4c4'],
                                              hair=['#2a2a30', '#44444e', '#62626e', '#84848e', '#a8a8b2', '#d0d0d8'], blush=['#a0583c', '#b06a44'], bead=SKIN_DARK[1:4])),
    # a surfer: a wetsuit, and hair the sun bleached
    'surfista': dict(mats=dict(skin=SKIN_TAN, aloha=['#06222a', '#0c3a44', '#145866', '#1e7c8c', '#34a8b8'], flower=['#0c3a44', '#145866', '#1e7c8c', '#34a8b8'],
                                tee=['#06222a', '#0c3a44', '#145866', '#1e7c8c'], shorts=['#06222a', '#0c3a44', '#145866', '#1e7c8c', '#34a8b8'],
                                hair=['#6a4a10', '#94701c', '#c09a30', '#e4c450', '#f8e488', '#fff8c8'], blush=['#e88a70', '#f09a84'])),
}


def rider(paint, i):
    """One of the people of the cycle lane, on their bicycle."""
    p = ride(i, paint, RIDE_FRAMES)
    p.update(PEOPLE[RIDERS[paint]])
    return p


def person(who, i, move=None):
    """One of the people running in the line, or doing what he did a beat ago (move: a pose function)."""
    p = move(i) if move else run(i, 2, face='panic' if who == 'turista' else 'smile')
    p.update(PEOPLE[who])
    return p
