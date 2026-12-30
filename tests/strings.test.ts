import { existsSync, readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { WORDS } from '../src/strings';
import { LANGS } from '../src/game/lang';

/** Every text of a language, with the path of its key. */
function texts(node: unknown, path = ''): Array<[string, string]> {
  if (typeof node === 'string') return [[path, node]];
  return Object.entries(node as Record<string, unknown>).flatMap(([k, v]) => texts(v, path ? `${path}.${k}` : k));
}

const letters = (font: string): Set<number> =>
  new Set([...readFileSync(new URL(`../public/assets/fonts/${font}.xml`, import.meta.url), 'utf8').matchAll(/<char id="(\d+)"/g)].map((m) => Number(m[1])));

describe('the words of the interface', () => {
  it('has every key of English in every language', () => {
    const keys = texts(WORDS.en).map(([k]) => k);
    for (const lang of LANGS) expect(texts(WORDS[lang]).map(([k]) => k), lang).toEqual(keys);
  });

  it('uses only letters the two pixel fonts have', () => {
    const have = [letters('arcade'), letters('tiny')];
    for (const lang of LANGS) {
      for (const [key, text] of texts(WORDS[lang])) {
        for (const ch of text) for (const font of have) expect(font.has(ch.codePointAt(0)!), `${lang} ${key}: ${ch}`).toBe(true);
      }
    }
  });

  it('has a picture for each line of the ending', () => {
    for (const lang of LANGS) {
      WORDS[lang].story.ending.forEach((_, k) => expect(existsSync(new URL(`../public/assets/scenery/ending-${k + 1}.png`, import.meta.url)), `${lang} ${k + 1}`).toBe(true));
    }
    expect(existsSync(new URL(`../public/assets/scenery/ending-${WORDS.en.story.ending.length + 1}.png`, import.meta.url))).toBe(false);
  });

  it('fits the card, the calls and the count', () => {
    for (const lang of LANGS) {
      const w = WORDS[lang];
      // The card's lines are 22 letters at most, and its heading has the place and the hour on one line.
      for (const [key, text] of texts(w.card)) expect(text.length, `${lang} card.${key}`).toBeLessThanOrEqual(22);
      for (const place of Object.values(w.levels.places)) {
        for (const hour of Object.values(w.levels.hours)) expect(`${place}, ${hour}`.length, `${lang} ${place}`).toBeLessThanOrEqual(30);
      }
      // A call is lettered in the big font over a view 240 pixels wide, with what it chained after it.
      for (const [key, text] of texts(w.calls)) expect(text.length, `${lang} calls.${key}`).toBeLessThanOrEqual(12);
      for (const text of [w.game.caught, w.game.gameOver, w.game.surge, w.tally.next, w.tally.end, w.title.press, w.card.go]) expect(text.length, `${lang} ${text}`).toBeLessThanOrEqual(26);
      for (const text of [w.tally.people, w.tally.wave, w.tally.lives, w.tally.tricks]) expect(text.length, `${lang} ${text}`).toBeLessThanOrEqual(12);
    }
  });
});
