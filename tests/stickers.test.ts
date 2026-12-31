import { describe, expect, it } from 'vitest';
import { ASKS, type LevelEnd, STICKERS, cleanAlbum, countStickers, forLevel, paste } from '../src/game/stickers';
import { WORDS } from '../src/strings';

/** A level finished with nothing to tell: two of four people, a stumble, nothing else. */
const plain: LevelEnd = {
  level: 2, levels: 21, people: 2, peopleTotal: 4, bouquets: 1, flowersEver: 5, paoEver: 9, peopleEver: 2, stumbles: 1, lost: 0,
  closest: 8, surges: false, chain: 1, spinThrough: 0, flipLine: 0, overTraffic: 0, surfLine: 0, caramelo: false, whistled: 0, flawless: false,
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
    expect(forLevel({ ...plain, level: 4 })).toEqual([]);
    expect(forLevel({ ...plain, level: 7 })).toEqual(['seafront']);
    expect(forLevel({ ...plain, level: 14 })).toEqual(['street']);
    expect(forLevel({ ...plain, level: 20 })).toEqual(['village']);
    expect(forLevel({ ...plain, level: 21 })).toEqual(['lighthouse']);
  });

  it('asks more of a skill than doing it once', () => {
    expect(forLevel({ ...plain, flipLine: ASKS.flipLine - 1, spinThrough: ASKS.spinThrough - 1, chain: ASKS.chain - 1 })).toEqual([]);
    expect(forLevel({ ...plain, flipLine: ASKS.flipLine, spinThrough: ASKS.spinThrough, chain: ASKS.chain })).toEqual(['flip', 'spin', 'chain']);
    expect(forLevel({ ...plain, level: 9, overTraffic: ASKS.overTraffic - 1, surfLine: ASKS.surfLine - 1 })).toEqual([]);
    expect(forLevel({ ...plain, level: 9, overTraffic: ASKS.overTraffic, surfLine: ASKS.surfLine })).toEqual(['traffic', 'surfer']);
    expect(forLevel({ ...plain, whistled: ASKS.whistled })).toEqual(['lifeguard']);
  });

  it('keeps dry feet and the clean run for the later levels', () => {
    const dry = { ...plain, closest: ASKS.dry, surges: true };
    expect(forLevel(dry)).toEqual([]);
    expect(forLevel({ ...dry, level: ASKS.dryFrom })).toEqual(['dry']);
    expect(forLevel({ ...dry, level: ASKS.dryFrom, surges: false })).toEqual([]);
    expect(forLevel({ ...plain, stumbles: 0, level: ASKS.cleanFrom - 1 })).toEqual([]);
    expect(forLevel({ ...plain, stumbles: 0, level: ASKS.cleanFrom })).toEqual(['clean']);
  });

  it('gives by a hair only for a whole line brought home', () => {
    const close = { ...plain, closest: ASKS.close - 1, people: 4 };
    expect(forLevel(close)).toEqual(['close']);
    expect(forLevel({ ...close, lost: 1 })).toEqual([]);
    expect(forLevel({ ...close, people: 3 })).toEqual([]);
    expect(forLevel({ ...close, people: 3, peopleTotal: 3 })).toEqual([]);
  });

  it('counts the collections over many levels and many games', () => {
    expect(forLevel({ ...plain, bouquets: ASKS.bouquets })).toEqual(['bouquet']);
    expect(forLevel({ ...plain, flowersEver: 62 })).toEqual([]);
    expect(forLevel({ ...plain, flowersEver: 63 })).toEqual(['garden']);
    expect(forLevel({ ...plain, paoEver: ASKS.pao - 1, peopleEver: ASKS.people - 1 })).toEqual([]);
    expect(forLevel({ ...plain, paoEver: ASKS.pao, peopleEver: ASKS.people })).toEqual(['baker', 'crowd']);
  });

  it('keeps Caramelo and the olympic one for the lighthouse', () => {
    expect(forLevel({ ...plain, level: 21, flawless: true, caramelo: true })).toEqual(['lighthouse', 'caramelo', 'olympic']);
    expect(forLevel({ ...plain, level: 20, flawless: true, caramelo: true })).toEqual(['village']);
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
