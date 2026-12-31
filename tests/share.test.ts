import { describe, expect, it } from 'vitest';
import { cleanSaved } from '../src/game/saved';
import { dareUrl, gameEndText, parseDare, progressRows, reachedOf } from '../src/game/share';

const BASE = 'https://ruyadorno.com/tsunami-adorninho/';

describe('sharing a game', () => {
  it('says where a game got to', () => {
    expect(reachedOf(0)).toBe('seafront');
    expect(reachedOf(6)).toBe('seafront');
    expect(reachedOf(7)).toBe('street');
    expect(reachedOf(14)).toBe('village');
    expect(reachedOf(20)).toBe('village');
    expect(reachedOf(21)).toBe('lighthouse');
  });

  it('writes a row for each place, with a tick for each level finished', () => {
    const rows = progressRows(5);
    expect(rows).toHaveLength(3);
    expect(rows.join('').split('✅')).toHaveLength(6);
    expect(rows.join('').split('⬜')).toHaveLength(17);
    expect(progressRows(21).join('').split('✅')).toHaveLength(22);
  });

  it('carries a dare in the link, and reads it back', () => {
    const url = dareUrl(BASE, { name: 'RUY', score: 48200 });
    expect(url.startsWith(BASE)).toBe(true);
    expect(parseDare(url.slice(BASE.length))).toEqual({ name: 'RUY', score: 48200 });
  });

  it('takes no dare from a link somebody made up', () => {
    for (const bad of ['?beat=10&by=ruy', '?beat=-4&by=RUY', '?beat=99999999&by=RUY', '?beat=1e3&by=RUY', '?by=RUY', '?beat=0&by=RUY', '?beat=10&by=<b>']) {
      expect(parseDare(bad), bad).toBeUndefined();
    }
  });

  it('ends the text with the link', () => {
    const text = gameEndText({ name: 'RUY', score: 48200, cleared: 5, people: 21 }, BASE);
    expect(text.endsWith(`${BASE}?beat=48200&by=RUY`)).toBe(true);
    expect(text).toContain('21');
  });
});

describe('a game to go on with', () => {
  const good = { level: 3, lives: 2, score: 4500, from: 1, people: 5, flawless: true };

  it('comes back from storage as it went in', () => {
    expect(cleanSaved(JSON.parse(JSON.stringify(good)), 21)).toEqual(good);
  });

  it('is nothing when storage holds rubbish', () => {
    for (const bad of [null, 'x', {}, { ...good, level: 22 }, { ...good, level: 0 }, { ...good, lives: 0 }, { ...good, score: -1 }, { ...good, score: 1.5 }]) {
      expect(cleanSaved(bad, 21)).toBeUndefined();
    }
  });

  it('mends what it can', () => {
    expect(cleanSaved({ level: 3, lives: 2, score: 10, from: 7 }, 21)).toEqual({ level: 3, lives: 2, score: 10, from: 3, people: 0, flawless: false });
  });
});
