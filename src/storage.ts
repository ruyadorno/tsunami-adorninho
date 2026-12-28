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
