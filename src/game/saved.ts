/**
 * The game that is not over yet, kept so that the title can offer to go on with it: the level it
 * is at, and what he has. It is kept at the start of every level and forgotten when the game ends.
 */
export interface SavedGame {
  level: number;
  lives: number;
  score: number;
  /** The level the game began at, and the people it has brought to a deck so far. */
  from: number;
  people: number;
  /** True while no life has been lost. */
  flawless: boolean;
}

const whole = (v: unknown, least: number, most: number): v is number => typeof v === 'number' && Number.isInteger(v) && v >= least && v <= most;

/** Whatever came out of storage, as a game to go on with, or nothing. */
export function cleanSaved(raw: unknown, levels: number): SavedGame | undefined {
  if (typeof raw !== 'object' || raw === null) return undefined;
  const g = raw as Record<string, unknown>;
  if (!whole(g.level, 1, levels) || !whole(g.lives, 1, 9) || !whole(g.score, 0, 9999999)) return undefined;
  const from = whole(g.from, 1, g.level) ? g.from : g.level;
  return { level: g.level, lives: g.lives, score: g.score, from, people: whole(g.people, 0, 999) ? g.people : 0, flawless: g.flawless === true };
}
