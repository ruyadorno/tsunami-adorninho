"""Renders every frame of td_anims.py into tools/art/out/frames/, one PNG each.

    python3 tools/art/build_topdown.py [name ...]

A frame that is already there is kept, so a second run only renders what changed its name.
"""
import os
import sys
from multiprocessing import Pool

import td_anims
import topdown

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'frames')


def job(a):
    name, i = a
    path = os.path.join(OUT, '%s-%d.png' % (name, i))
    if os.path.exists(path):
        return path
    if name.startswith('ride-'):
        pose = td_anims.rider(name[5:], i)
    elif name in td_anims.PEOPLE:
        pose = td_anims.person(name, i)
    else:
        pose = td_anims.ANIMS[name][1](i)
    topdown.sprite(pose).save(path)
    return path


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    want = sys.argv[1:]
    jobs = [(n, i) for n, (count, _) in td_anims.ANIMS.items() for i in range(count)]
    jobs += [(n, i) for n in td_anims.PEOPLE for i in range(8)]
    jobs += [('ride-' + paint, i) for paint in td_anims.RIDERS for i in range(td_anims.RIDE_FRAMES)]
    if want:
        jobs = [j for j in jobs if j[0] in want]
    with Pool(os.cpu_count()) as pool:
        for k, path in enumerate(pool.imap_unordered(job, jobs)):
            print('%d/%d %s' % (k + 1, len(jobs), os.path.basename(path)), flush=True)
