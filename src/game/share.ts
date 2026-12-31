import { STR } from '../strings';
import { LEVEL_COUNT } from './moved';
import { fill, points } from './words';

/**
 * What a game turns into when it is shared: a heading, a row of marks for each place, a
 * sentence, and a link that dares whoever opens it. Pure text in, pure text out; the picture is
 * painted elsewhere (src/ui/postcard.ts).
 */

/** The end of a game: who, how many points, and how far. */
export interface GameEnd {
  name: string;
  score: number;
  /** The levels finished, from none to all twenty-one. */
  cleared: number;
  /** The people brought to a deck, over the whole game. */
  people: number;
}

/** A friend's score, carried by the link they shared. */
export interface Dare {
  name: string;
  score: number;
}

export { LEVEL_COUNT };
/** Each of the three places has this many levels, the lighthouse being the last of the village's. */
export const PER_PLACE = 7;
/** The seafront, the street market, the village. */
const MARKS = ['🏖️', '🛍️', '🏘️'] as const;
/** A link is typed by hand sooner or later, so a score in one is kept within what the board can show. */
const MOST = 9999999;
const CLEARED = '✅';
const AHEAD = '⬜';

/** Where a game got to, as the postcards have it: one of the three places, or all the way. */
export type Reached = 'seafront' | 'street' | 'village' | 'lighthouse';
export function reachedOf(cleared: number): Reached {
  if (cleared >= LEVEL_COUNT) return 'lighthouse';
  return (['seafront', 'street', 'village'] as const)[Math.min(2, Math.floor(cleared / PER_PLACE))]!;
}

/**
 * The twenty-one levels, a place to a row: its mark, then a tick for each level finished and an
 * empty square for each one that is not.
 */
export function progressRows(cleared: number): string[] {
  return MARKS.map((mark, p) => mark + Array.from({ length: PER_PLACE }, (_, i) => (p * PER_PLACE + i < cleared ? CLEARED : AHEAD)).join(''));
}

/** The game's address with a dare in it. */
export function dareUrl(base: string, dare: Dare): string {
  return `${base}?beat=${Math.max(0, Math.floor(dare.score))}&by=${dare.name}`;
}

/** The dare in an address, if it has a good one: `?beat=48200&by=RUY`. */
export function parseDare(search: string): Dare | undefined {
  const params = new URLSearchParams(search);
  const name = params.get('by') ?? '';
  const raw = params.get('beat') ?? '';
  if (!/^[A-Z]{3}$/.test(name) || !/^\d{1,7}$/.test(raw)) return undefined;
  const score = Number(raw);
  return score > 0 && score <= MOST ? { name, score } : undefined;
}

/** The text that goes out with a game's postcard. `beaten` is the friend whose dare this game answered, when it did. */
export function gameEndText(end: GameEnd, base: string, beaten?: Dare): string {
  const line = fill(STR.share.run, { reached: STR.share.reached[reachedOf(end.cleared)], score: points(end.score, STR.thousands), people: end.people });
  const call = beaten ? fill(STR.share.beatYou, { name: beaten.name }) : STR.share.beat;
  return [STR.share.heading, ...progressRows(end.cleared), '', line, `${call} ${dareUrl(base, end)}`].join('\n');
}

/** The text that shares the game itself. */
export function gameText(base: string): string {
  return `${STR.share.game} ${base}`;
}

/** The text that goes out with one sticker, and with the album. */
export function stickerText(name: string, count: number, total: number, base: string): string {
  return `${fill(STR.share.sticker, { name, count, total })} ${STR.share.play} ${base}`;
}
