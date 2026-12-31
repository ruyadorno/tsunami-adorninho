/**
 * The sticker album: the game's achievements. This file says which stickers there are and what
 * earns each one. It knows nothing of the screen; the scene tells it how a level ended.
 */
export type StickerKind = 'journey' | 'skill' | 'collection' | 'secret';

/** Every sticker, in the order of the album's page. Names and words are in src/strings/. */
export const STICKERS = [
  { id: 'morning', kind: 'journey' },
  { id: 'seafront', kind: 'journey' },
  { id: 'street', kind: 'journey' },
  { id: 'village', kind: 'journey' },
  { id: 'lighthouse', kind: 'journey' },
  { id: 'dry', kind: 'skill' },
  { id: 'clean', kind: 'skill' },
  { id: 'flip', kind: 'skill' },
  { id: 'spin', kind: 'skill' },
  { id: 'chain', kind: 'skill' },
  { id: 'traffic', kind: 'skill' },
  { id: 'surfer', kind: 'skill' },
  { id: 'bouquet', kind: 'collection' },
  { id: 'garden', kind: 'collection' },
  { id: 'baker', kind: 'collection' },
  { id: 'crowd', kind: 'collection' },
  { id: 'caramelo', kind: 'secret' },
  { id: 'lifeguard', kind: 'secret' },
  { id: 'olympic', kind: 'secret' },
  { id: 'close', kind: 'secret' },
] as const satisfies ReadonlyArray<{ id: string; kind: StickerKind }>;

export type StickerId = (typeof STICKERS)[number]['id'];

/** The side of one sticker on the sheet (tools/art/stickers.py), in game pixels, and how many stand in a row. */
export const STICKER_SIDE = 38;
export const STICKER_COLUMNS = 5;

export function stickerIndex(id: StickerId): number {
  return STICKERS.findIndex((s) => s.id === id);
}

export function isSticker(id: string): id is StickerId {
  return STICKERS.some((s) => s.id === id);
}

/** A secret sticker shows as a question mark until it is earned. */
export function isSecret(id: StickerId): boolean {
  return STICKERS.find((s) => s.id === id)?.kind === 'secret';
}

/** How a level ended, as the album needs to hear it. */
export interface LevelEnd {
  level: number;
  /** How many levels the game has. */
  levels: number;
  people: number;
  peopleTotal: number;
  /** How many levels have given all three hibiscus so far, and the hibiscus every level has given, this one counted in both. */
  bouquets: number;
  flowersEver: number;
  /** The pão de queijo taken and the people brought to a deck over every game there has been, this level counted. */
  paoEver: number;
  peopleEver: number;
  stumbles: number;
  /** People the wave took from the line. */
  lost: number;
  /** The smallest gap there was, in metres, and whether the level has big waves. */
  closest: number;
  surges: boolean;
  chain: number;
  spinThrough: number;
  flipLine: number;
  overTraffic: number;
  /** The most people behind him while he rode a surfboard. */
  surfLine: number;
  /** True with Caramelo in the line at the end. */
  caramelo: boolean;
  /** The people in the line at the end whom the lifeguard's whistle reached. */
  whistled: number;
  /** True for a game that began at level 1 and has not lost a life. */
  flawless: boolean;
}

/**
 * The last level of each place gives the sticker of the journey there, and the first level the
 * first of them: the one sticker that is given for turning up.
 */
const JOURNEY: Readonly<Record<number, StickerId>> = { 1: 'morning', 7: 'seafront', 14: 'street', 20: 'village', 21: 'lighthouse' };
/**
 * What the other stickers ask for. None of them is for doing a thing once on the first beach:
 * each wants a long line, a late level, a crate opened at the right moment, or many games.
 */
export const ASKS = {
  /** Dry feet: from this level on, with big waves in it, and the water never nearer than this. */
  dryFrom: 5,
  dry: 10,
  cleanFrom: 12,
  flipLine: 7,
  spinThrough: 3,
  chain: 5,
  overTraffic: 3,
  surfLine: 6,
  bouquets: 7,
  pao: 800,
  people: 150,
  whistled: 4,
  /** By a hair: everybody of at least so many brought home, though the water came nearer than this. */
  closeLine: 4,
  close: 6,
} as const;

/** The stickers a finished level earns. */
export function forLevel(e: LevelEnd): StickerId[] {
  const got: StickerId[] = [];
  const journey = JOURNEY[e.level];
  if (journey) got.push(journey);
  const last = e.level === e.levels;
  if (e.surges && e.level >= ASKS.dryFrom && e.closest >= ASKS.dry) got.push('dry');
  if (e.stumbles === 0 && e.level >= ASKS.cleanFrom) got.push('clean');
  if (e.flipLine >= ASKS.flipLine) got.push('flip');
  if (e.spinThrough >= ASKS.spinThrough) got.push('spin');
  if (e.chain >= ASKS.chain) got.push('chain');
  if (e.overTraffic >= ASKS.overTraffic) got.push('traffic');
  if (e.surfLine >= ASKS.surfLine) got.push('surfer');
  if (e.bouquets >= ASKS.bouquets) got.push('bouquet');
  if (e.flowersEver >= e.levels * 3) got.push('garden');
  if (e.paoEver >= ASKS.pao) got.push('baker');
  if (e.peopleEver >= ASKS.people) got.push('crowd');
  if (e.caramelo && last) got.push('caramelo');
  if (e.whistled >= ASKS.whistled) got.push('lifeguard');
  if (last && e.flawless) got.push('olympic');
  if (e.closest < ASKS.close && e.lost === 0 && e.people === e.peopleTotal && e.peopleTotal >= ASKS.closeLine) got.push('close');
  return got;
}

/** The stickers earned so far, each with the day it was earned (YYYY-MM-DD). */
export type Album = Readonly<Partial<Record<StickerId, string>>>;

/** Whatever came out of storage, as a clean album. */
export function cleanAlbum(raw: unknown): Album {
  const album: Partial<Record<StickerId, string>> = {};
  if (typeof raw !== 'object' || raw === null) return album;
  for (const [id, day] of Object.entries(raw as Record<string, unknown>)) {
    if (isSticker(id) && typeof day === 'string') album[id] = day;
  }
  return album;
}

/** Pastes stickers in. Returns the new album and the ones that were not there before, in the album's order. */
export function paste(album: Album, ids: readonly StickerId[], day: string): { album: Album; fresh: StickerId[] } {
  const fresh = STICKERS.map((s) => s.id).filter((id) => ids.includes(id) && album[id] === undefined);
  if (fresh.length === 0) return { album, fresh };
  const next: Partial<Record<StickerId, string>> = { ...album };
  for (const id of fresh) next[id] = day;
  return { album: next, fresh };
}

export function countStickers(album: Album): number {
  return STICKERS.filter((s) => album[s.id] !== undefined).length;
}
