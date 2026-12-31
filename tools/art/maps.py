"""
Every level as one picture, its things on its ground, to look a level over before playing it.

    node tools/levels/export.mjs && python3 tools/art/maps.py [n ...]

Writes tools/art/out/maps/level-N.png. Nothing the game loads comes from here.
"""
import json
import os
import sys

from PIL import Image

import caramelo

HERE = os.path.dirname(os.path.abspath(__file__))
PUBLIC = os.path.join(HERE, '..', '..', 'public', 'assets')
FEET = 65


def sheet(name):
    im = Image.open(os.path.join(PUBLIC, 'sprites', name + '.png')).convert('RGBA')
    with open(os.path.join(PUBLIC, 'sprites', name + '.json')) as f:
        frames = json.load(f)['frames']
    return {k: im.crop((v['frame']['x'], v['frame']['y'], v['frame']['x'] + v['frame']['w'], v['frame']['y'] + v['frame']['h'])) for k, v in frames.items()}


def picture(level, things, people):
    im = Image.open(os.path.join(PUBLIC, 'scenery', 'level-%d.png' % level['n'])).convert('RGBA')
    for w in level.get('winds', []):          # where the wind blows, and which way: a pale band with an edge on the side it blows to
        band = Image.new('RGBA', (240, w['to'] - w['from']), (255, 255, 255, 46))
        im.alpha_composite(band, (0, w['from']))
        im.alpha_composite(Image.new('RGBA', (4, w['to'] - w['from']), (255, 255, 255, 150)), (236 if w['push'] > 0 else 0, w['from']))
    for t in sorted(level['things'], key=lambda t: t['y']):
        kind = t['kind']
        if kind == 'person':
            if t['who'] == 'caramelo':
                s = things['caramelo-sit-0']
                im.alpha_composite(s, (t['x'] - s.width // 2, t['y'] + caramelo.FOOT - s.height))
            else:
                s = people['%s-%s' % (t['who'], t['doing'])]
                im.alpha_composite(s, (t['x'] - 36, t['y'] - FEET))
            continue
        name = {'pao': 'pao', 'crate': 'crate-%s' % t.get('colour'), 'board': 'board'}.get(kind, t.get('sprite'))
        s = things.get(name) or things.get('%s-0' % name)
        if s is None:
            print('level', level['n'], 'has no picture for', name)
            continue
        foot = t['y'] + (t.get('ry', 0) if kind in ('low', 'tall', 'mover', 'thrown') else t['ry'] + 2 if kind == 'soft' else 4 if kind == 'pao' else 9 if kind == 'crate' else 2 if kind == 'parasol' else 0)
        if t.get('fly') is not None:          # what flies is drawn at the height of a jump (LIFT in src/scenes/GameScene.ts)
            foot = t['y'] - 14 + (t['ry'] if kind == 'mover' else 0)
        x = t['x'] if kind != 'mover' or not t.get('loop') else 120
        im.alpha_composite(s, (max(0, min(240 - s.width, x - s.width // 2)), max(0, foot - s.height)))
    return im


if __name__ == '__main__':
    with open(os.path.join(HERE, 'out', 'levels.json')) as f:
        levels = json.load(f)
    want = [int(a) for a in sys.argv[1:]]
    things, people = sheet('things'), sheet('people')
    os.makedirs(os.path.join(HERE, 'out', 'maps'), exist_ok=True)
    for level in levels:
        if want and level['n'] not in want:
            continue
        picture(level, things, people).save(os.path.join(HERE, 'out', 'maps', 'level-%d.png' % level['n']))
        print('wrote out/maps/level-%d.png' % level['n'])
