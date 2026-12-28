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
  { id: 'nobody', kind: 'skill' },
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
  /** The hibiscus this run of the level gave. */
  flowers: number;
  /** The hibiscus every level has given so far, this one counted. */
  flowersEver: number;
  pao: number;
  paoTotal: number;
  stumbles: number;
  /** People the wave took from the line. */
  lost: number;
  /** The smallest gap there was, in metres. */
  closest: number;
  chain: number;
  spinThrough: number;
  flipLine: number;
  overTraffic: number;
  surfs: number;
  /** True with Caramelo in the line at the end, and with the lifeguard and two more his whistle woke. */
  caramelo: boolean;
  whistled: number;
  /** True for a game that began at level 1 and has not lost a life. */
  flawless: boolean;
}

/** Each place's last level gives the sticker of the journey there. */
const JOURNEY: Readonly<Record<number, StickerId>> = { 1: 'morning', 4: 'seafront', 8: 'street', 11: 'village', 12: 'lighthouse' };
/** What the skill stickers ask for. */
export const ASKS = { dry: 12, flipLine: 4, spinThrough: 2, chain: 5, close: 2, whistled: 2, cleanFrom: 5 } as const;

/** The stickers a finished level earns. */
export function forLevel(e: LevelEnd): StickerId[] {
  const got: StickerId[] = [];
  const journey = JOURNEY[e.level];
  if (journey) got.push(journey);
  const everybody = e.people === e.peopleTotal;
  if (everybody) got.push('nobody');
  if (e.stumbles === 0 && e.closest >= ASKS.dry) got.push('dry');
  if (e.stumbles === 0 && e.level >= ASKS.cleanFrom) got.push('clean');
  if (e.flipLine >= ASKS.flipLine) got.push('flip');
  if (e.spinThrough >= ASKS.spinThrough) got.push('spin');
  if (e.chain >= ASKS.chain) got.push('chain');
  if (e.overTraffic > 0) got.push('traffic');
  if (e.surfs > 0) got.push('surfer');
  if (e.flowers >= 3) got.push('bouquet');
  if (e.flowersEver >= e.levels * 3) got.push('garden');
  if (e.paoTotal > 0 && e.pao >= e.paoTotal) got.push('baker');
  if (e.caramelo) got.push('caramelo');
  if (e.whistled >= ASKS.whistled) got.push('lifeguard');
  if (e.level === e.levels && e.flawless) got.push('olympic');
  if (e.closest < ASKS.close && e.lost === 0) got.push('close');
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
