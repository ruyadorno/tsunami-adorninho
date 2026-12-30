import { VIEW } from '../config';
import { type Level, housesOf } from './level';

/**
 * Where the people the water has taken go. They ride it on an air bed, and whatever stands taller
 * than the water (a kiosk, a palm, a house) is drawn in front of them, so the current carries them
 * off to whichever side of the level has nothing standing in the way, or back out to sea when both
 * sides have: nobody is left bobbing behind a wall.
 */

/** Something that stands over the water, as the room its picture takes on the level. */
export interface Standing {
  x0: number;
  x1: number;
  /** Its top and its foot. */
  y0: number;
  y1: number;
}

/** How much taller and wider than its foot a tall thing's picture is taken to be. */
const TALL = { up: 72, wide: 8, prop: 14 } as const;
/** How far down the level the water carries somebody while they drift to a side. */
const AHEAD = 150;

/** Everything of a level that stands over the water. */
export function standingOf(level: Level): Standing[] {
  const out: Standing[] = [];
  for (const t of level.things) {
    if (t.kind === 'tall') out.push({ x0: t.x - t.rx - TALL.wide, x1: t.x + t.rx + TALL.wide, y0: t.y - TALL.up, y1: t.y + t.ry });
    else if (t.kind === 'prop' && t.room) out.push({ x0: t.x - t.room[0] / 2, x1: t.x + t.room[0] / 2, y0: t.y - t.room[1], y1: t.y });
    else if (t.kind === 'prop' && t.tall === true) out.push({ x0: t.x - TALL.prop, x1: t.x + TALL.prop, y0: t.y - TALL.up, y1: t.y });
  }
  for (const h of housesOf(level)) out.push({ x0: h.x, x1: h.x + h.w, y0: h.y, y1: h.y + h.h });
  return out;
}

/**
 * The side somebody afloat at `x`, `y` drifts to: -1 the left, 1 the right, the nearer one when it
 * is clear and the other when only that one is, and 0 when neither is: then they go back out to sea.
 */
export function sideFor(x: number, y: number, standing: readonly Standing[]): -1 | 0 | 1 {
  const blocked = (side: -1 | 1): boolean => {
    const x0 = side < 0 ? -VIEW : x;
    const x1 = side < 0 ? x : 2 * VIEW;
    return standing.some((s) => s.x1 > x0 && s.x0 < x1 && s.y1 > y - 8 && s.y0 < y + AHEAD);
  };
  const near: -1 | 1 = x < VIEW / 2 ? -1 : 1;
  const far: -1 | 1 = near < 0 ? 1 : -1;
  if (!blocked(near)) return near;
  if (!blocked(far)) return far;
  return 0;
}
