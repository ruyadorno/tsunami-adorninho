import { describe, expect, it } from 'vitest';
import { ASKS, type LevelEnd, STICKERS, cleanAlbum, countStickers, forLevel, paste } from '../src/game/stickers';
import { WORDS } from '../src/strings';

/** A level finished with nothing to tell: two of four people, a stumble, nothing else. */
const plain: LevelEnd = {
  level: 2, levels: 12, people: 2, peopleTotal: 4, flowers: 2, flowersEver: 5, pao: 3, paoTotal: 9, stumbles: 1, lost: 0,
  closest: 8, chain: 1, spinThrough: 0, flipLine: 0, overTraffic: 0, surfs: 0, caramelo: false, whistled: 0, flawless: false,
};

describe('the sticker album', () => {
  it('has twenty stickers, each with a name and a way to earn it in every language', () => {
    expect(STICKERS).toHaveLength(20);
    expect(new Set(STICKERS.map((s) => s.id)).size).toBe(20);
    for (const [lang, words] of Object.entries(WORDS)) for (const s of STICKERS) expect(words.stickers[s.id].name && words.stickers[s.id].how, `${lang} ${s.id}`).toBeTruthy();
  });

  it('gives nothing for a level with nothing to tell', () => {
    expect(forLevel(plain)).toEqual([]);
  });

  it('gives the journey sticker at the end of each place', () => {
    expect(forLevel({ ...plain, level: 1 })).toEqual(['morning']);
    expect(forLevel({ ...plain, level: 4 })).toEqual(['seafront']);
    expect(forLevel({ ...plain, level: 8 })).toEqual(['street']);
    expect(forLevel({ ...plain, level: 12 })).toContain('lighthouse');
  });

  it('gives each skill its sticker', () => {
    expect(forLevel({ ...plain, people: 4, flowers: 3 })).toEqual(['nobody', 'bouquet']);
    expect(forLevel({ ...plain, stumbles: 0, closest: ASKS.dry })).toEqual(['dry']);
    expect(forLevel({ ...plain, flipLine: ASKS.flipLine, spinThrough: ASKS.spinThrough, chain: ASKS.chain })).toEqual(['flip', 'spin', 'chain']);
    expect(forLevel({ ...plain, level: 6, overTraffic: 1, surfs: 1 })).toEqual(['traffic', 'surfer']);
    expect(forLevel({ ...plain, pao: 9 })).toEqual(['baker']);
    expect(forLevel({ ...plain, closest: 1 })).toEqual(['close']);
    expect(forLevel({ ...plain, closest: 1, lost: 1 })).toEqual([]);
  });

  it('keeps the garden and the olympic one for a whole game', () => {
    expect(forLevel({ ...plain, flowersEver: 36 })).toEqual(['garden']);
    expect(forLevel({ ...plain, level: 12, flawless: true })).toEqual(['lighthouse', 'olympic']);
    expect(forLevel({ ...plain, level: 11, flawless: true })).toEqual(['village']);
  });

  it('pastes a sticker once, with its day', () => {
    const first = paste({}, ['flip', 'morning'], '2026-12-28');
    expect(first.fresh).toEqual(['morning', 'flip']);
    const again = paste(first.album, ['flip', 'spin'], '2026-12-29');
    expect(again.fresh).toEqual(['spin']);
    expect(again.album.flip).toBe('2026-12-28');
    expect(countStickers(again.album)).toBe(3);
  });

  it('survives rubbish in storage', () => {
    expect(cleanAlbum(null)).toEqual({});
    expect(cleanAlbum({ flip: '2026-12-28', nope: 'x', spin: 3 })).toEqual({ flip: '2026-12-28' });
  });
});
