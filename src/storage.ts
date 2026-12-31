import { type ScoreEntry, cleanBoard } from './game/leaderboard';
import { LEVEL_COUNT, movedByLevel, movedGame, movedReached } from './game/moved';
import { type SavedGame, cleanSaved } from './game/saved';
import type { Dare } from './game/share';
import { type Album, type StickerId, cleanAlbum, paste } from './game/stickers';

/** How many levels there are: a game kept from before is checked against it. */
const LEVELS = LEVEL_COUNT;

/**
 * What the game remembers between visits, in the browser's localStorage.
 * Every read and write is guarded: private browsing or a full disk must never stop a game.
 */
const PREFIX = 'adorninho-tsunami-2.';

function read(key: string): unknown {
  try {
    const raw = localStorage.getItem(PREFIX + key);
    return raw === null ? undefined : JSON.parse(raw);
  } catch {
    return undefined;
  }
}

function write(key: string, value: unknown): void {
  try {
    localStorage.setItem(PREFIX + key, JSON.stringify(value));
  } catch {
    // nothing to do: the game goes on without saving
  }
}

/**
 * What was kept when the game had twelve levels is moved, once, to the numbers its levels have
 * now (src/game/moved.ts). The album of then is left where it was and a new one begun: its
 * stickers were given for much less than they ask now.
 */
function moveOnce(): void {
  if (read('levels') === LEVEL_COUNT) return;
  const had = ['flowers', 'best', 'reached', 'game'].some((key) => read(key) !== undefined);
  if (had) {
    write('flowers', movedByLevel(read('flowers')));
    write('best', movedByLevel(read('best')));
    write('reached', movedReached(read('reached')));
    write('game', movedGame(read('game')));
  }
  write('levels', LEVEL_COUNT);
}
moveOnce();

/** Where the album is kept. The one of the game of twelve levels was under `album`. */
const ALBUM = 'stickers';

export const storage = {
  /** The language chosen in the menu, if one was: until then the browser's own decides (src/strings.ts). */
  lang: (): string | undefined => {
    const v = read('lang');
    return typeof v === 'string' ? v : undefined;
  },
  /** True when the choice was kept, which private browsing may refuse. */
  saveLang: (lang: string): boolean => {
    write('lang', lang);
    return read('lang') === lang;
  },

  board: (): ScoreEntry[] => cleanBoard(read('board')),
  saveBoard: (board: ScoreEntry[]): void => write('board', board),

  lastName: (): string => {
    const v = read('name');
    return typeof v === 'string' && /^[A-Z]{3}$/.test(v) ? v : 'AAA';
  },
  saveLastName: (name: string): void => write('name', name),

  seenStory: (): boolean => read('story') === true,
  saveSeenStory: (): void => write('story', true),

  /** The friend whose dare came with a shared link, until it is beaten. */
  dare: (): Dare | undefined => {
    const v = read('dare');
    if (typeof v !== 'object' || v === null) return undefined;
    const d = v as Record<string, unknown>;
    return typeof d.name === 'string' && /^[A-Z]{3}$/.test(d.name) && typeof d.score === 'number' && d.score > 0 ? { name: d.name, score: d.score } : undefined;
  },
  saveDare: (dare: Dare | undefined): void => write('dare', dare ?? null),

  /** The game that is not over yet, if there is one, for the title to offer (src/game/saved.ts). */
  game: (): SavedGame | undefined => cleanSaved(read('game'), LEVELS),
  /** Keeps a game to go on with, or forgets the one kept. */
  saveGame: (game: SavedGame | undefined): void => write('game', game ?? null),

  /** The furthest level that has been got to: it and every one before it are open on the board. */
  reached: (): number => {
    const v = read('reached');
    return typeof v === 'number' && Number.isInteger(v) ? Math.max(1, Math.min(LEVELS, v)) : 1;
  },
  saveReached: (level: number): void => {
    const now = Math.max(1, Math.min(LEVELS, level));
    const v = read('reached');
    if (typeof v !== 'number' || now > v) write('reached', now);
  },

  album: (): Album => cleanAlbum(read(ALBUM)),
  /** Pastes stickers into the album. Returns the ones that are new, which is what there is to celebrate. */
  pasteStickers: (ids: readonly StickerId[], day: string): StickerId[] => {
    if (ids.length === 0) return [];
    const { album, fresh } = paste(cleanAlbum(read(ALBUM)), ids, day);
    if (fresh.length > 0) write(ALBUM, album);
    return fresh;
  },

  /** What every game so far has added up to: the pão de queijo taken and the people brought to a deck. */
  totals: (): { pao: number; people: number } => {
    const v = read('totals');
    const t = typeof v === 'object' && v !== null ? (v as Record<string, unknown>) : {};
    const count = (n: unknown): number => (typeof n === 'number' && Number.isFinite(n) && n > 0 ? Math.floor(n) : 0);
    return { pao: count(t.pao), people: count(t.people) };
  },
  /** Adds a finished level to them, and returns what they come to. */
  addTotals: (pao: number, people: number): { pao: number; people: number } => {
    const had = storage.totals();
    const now = { pao: had.pao + pao, people: had.people + people };
    write('totals', now);
    return now;
  },

  sound: (): boolean => read('sound') !== false,
  saveSound: (on: boolean): void => write('sound', on),
  music: (): boolean => read('music') !== false,
  saveMusic: (on: boolean): void => write('music', on),

  /** The most hibiscus a level has given, by level number. */
  flowers: (level: number): number => {
    const v = read('flowers');
    const n = typeof v === 'object' && v !== null ? (v as Record<string, unknown>)[String(level)] : undefined;
    return typeof n === 'number' ? n : 0;
  },
  saveFlowers: (level: number, found: number): void => {
    const v = read('flowers');
    const all = typeof v === 'object' && v !== null ? (v as Record<string, number>) : {};
    if (found > (all[String(level)] ?? 0)) write('flowers', { ...all, [String(level)]: found });
  },

  /** The best score a level has been finished with, by level number. */
  best: (level: number): number => {
    const v = read('best');
    const n = typeof v === 'object' && v !== null ? (v as Record<string, unknown>)[String(level)] : undefined;
    return typeof n === 'number' ? n : 0;
  },
  saveBest: (level: number, score: number): void => {
    const v = read('best');
    const all = typeof v === 'object' && v !== null ? (v as Record<string, number>) : {};
    if (score > (all[String(level)] ?? 0)) write('best', { ...all, [String(level)]: score });
  },
};
