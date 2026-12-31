import { STORY } from '../tuning';

export type Tale = 'intro' | 'ending';

/** What a press does to a page of the story: nothing, writes the rest of its words at once, turns it, or leaves the story. */
export type Turn = 'stay' | 'write' | 'next' | 'leave';

/**
 * What a press does to the page that has been up for `up` seconds, with its words all `written` or not.
 *
 * The opening can be skipped with a side button by whoever has seen it. The ending cannot: it is
 * what the game was played for, and he arrives at it with his thumbs still on the buttons. There
 * every button turns the page, one page at a time, and no sooner than a picture has been looked at.
 */
export function turn(tale: Tale, press: { side: boolean; jump: boolean }, up: number, written: boolean): Turn {
  if ((!press.side && !press.jump) || up <= STORY.guard) return 'stay';
  if (tale === 'intro') {
    if (press.side) return 'leave';
    return written ? 'next' : 'write';
  }
  if (!written) return 'write';
  return up < STORY.hold ? 'stay' : 'next';
}
