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


def person(who, i, move=None):
    """One of the people running in the line, or doing what he did a beat ago (move: a pose function)."""
    p = move(i) if move else run(i, 2, face='panic' if who == 'turista' else 'smile')
    p.update(PEOPLE[who])
    return p
