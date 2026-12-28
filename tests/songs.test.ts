import { describe, expect, it } from 'vitest';
import { PITCHED } from '../src/audio/notes';
import { PLACE_SONG, THEME } from '../src/audio/songs';
import { BAR } from '../src/audio/songs/kit';

const SONGS = [THEME, ...Object.values(PLACE_SONG)];

describe('the tunes', () => {
  it('has one for the title and one for each place, each with its own name', () => {
    expect(new Set(SONGS.map((s) => s.name)).size).toBe(5);
  });

  it.each(SONGS.map((s) => [s.name, s] as const))('%s is sixteen bars that loop, every note in its place', (_name, song) => {
    expect(song.steps).toBe(16 * BAR);
    expect(song.bpm).toBeGreaterThan(100);
    for (const e of song.events) {
      expect(e.step).toBeGreaterThanOrEqual(0);
      expect(e.step).toBeLessThan(song.steps);
      if (PITCHED.has(e.voice)) expect(e.freq, `${e.voice} at ${e.step}`).toBeGreaterThan(30);
    }
    // A melody, a bass under it and drums: nobody is left out of the band.
    for (const voice of ['lead', 'bass', 'chord'] as const) expect(song.events.some((e) => e.voice === voice)).toBe(true);
  });
});
