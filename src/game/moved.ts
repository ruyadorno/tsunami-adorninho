/**
 * The game had twelve levels before it had twenty-one, and the nine new ones went in among the
 * old: three after the first four of each place. What a browser kept from then is by the old
 * numbers. This says where each of those levels is now, and what that makes of what was kept.
 */

/** How many levels the game has now. What is kept says how many there were when it was kept. */
export const LEVEL_COUNT = 21;

/** The number each of the twelve levels has now. */
const NOW: Readonly<Record<number, number>> = { 1: 1, 2: 2, 3: 3, 4: 4, 5: 8, 6: 9, 7: 10, 8: 11, 9: 15, 10: 16, 11: 17, 12: 21 };
/** The first level nobody has played yet: whoever had got further than that starts from here. */
const FIRST_NEW = 5;

export const movedLevel = (old: number): number | undefined => NOW[old];

/** Something kept by level number (the hibiscus, the best scores), by the numbers the levels have now. */
export function movedByLevel(raw: unknown): Record<string, number> {
  const out: Record<string, number> = {};
  if (typeof raw !== 'object' || raw === null) return out;
  for (const [k, v] of Object.entries(raw as Record<string, unknown>)) {
    const now = NOW[Number(k)];
    if (now !== undefined && typeof v === 'number' && Number.isFinite(v)) out[String(now)] = v;
  }
  return out;
}

/** The furthest level that is open: what was open stays open, up to the first level that is new. */
export function movedReached(raw: unknown): number {
  return typeof raw === 'number' && Number.isInteger(raw) ? Math.max(1, Math.min(FIRST_NEW, raw)) : 1;
}

/**
 * A game that was not over: it goes on where it was if that is still one of the first four
 * levels, and is forgotten otherwise, since the levels after them are not the ones it was in.
 */
export function movedGame(raw: unknown): unknown {
  if (typeof raw !== 'object' || raw === null) return null;
  const level = (raw as Record<string, unknown>).level;
  return typeof level === 'number' && level < FIRST_NEW ? raw : null;
}
