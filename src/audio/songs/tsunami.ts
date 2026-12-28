import type { Song } from '../notes';
import { KIT, arrange } from './band';

/**
 * This game's own tunes, five of them, each a rhythm of Brazil as the tunes of the other
 * Adorninho games are: a frevo for the title, a samba for the seafront, a baião for the street
 * market, a coco for the village and a maracatu for the lighthouse at night. Each is sixteen
 * bars, a first part and a second, written as a melody over a chord for each half bar and played
 * by the band of src/audio/songs/band.ts.
 */

/**
 * "Lá Vem a Onda": a frevo in B flat, the brass of a street band running ahead of its own
 * drums. Short runs up the chord that land on a held note, each one a step higher; the second
 * part is in G minor, a call on one note and its answer.
 */
export function buildFrevo(): Song {
  return arrange({
    name: 'Lá Vem a Onda',
    bpm: 152,
    lead: `
      . . F5 G5      Bb5 - D6 -     . Bb5 D6 -     F6 - - -       |
      Eb6 - - C6     - - A5 -       . C6 Eb6 -     C6 - - -       |
      . . F5 A5      C6 - Eb6 -     . C6 Eb6 -     G6 - - -       |
      F6 - - D6      - - Bb5 -      . D6 F6 -      D6 - - -       |
      . . F5 G5      Bb5 - D6 -     . D6 F6 -      Ab6 - - -      |
      G6 - - Eb6     - - Bb5 -      Gb6 - - Eb6    - - Bb5 -      |
      F6 - D6 -      Bb5 - D6 -     C6 - A5 -      F5 - A5 -      |
      Bb5 - - -      . . Bb5 Bb5    Bb5 - - -      . . . .        |
      D6 - D6 D6     - D6 - Bb5     - - G5 -       Bb5 - - -      |
      C6 - C6 C6     - C6 - A5      - - F#5 -      A5 - - -       |
      . . D5 F#5     A5 - C6 -      D6 - - C6      - - A5 -       |
      Bb5 - - G5     - - D5 -       G5 - - -       . . . .        |
      Eb6 - Eb6 Eb6  - Eb6 - C6     - - G5 -       C6 - - -       |
      D6 - D6 D6     - D6 - Bb5     - - G5 -       Bb5 - - -      |
      C#6 - - E6     - - G6 -       F#6 - - D6     - - A5 -       |
      G5 - - -       . . G5 A5      A5 - C6 -      Eb6 - - -      |
    `,
    chart: 'Bb Bb | F7 F7 | F7 F7 | Bb Bb | Bb Bb7 | Eb Ebm | Bb F7 | Bb Bb | Gm Gm | D7 D7 | D7 D7 | Gm Gm | Cm Cm | Gm Gm | A7 D7 | Gm F7',
    kit: KIT,
    groove: (half, bar) => {
      if (half === 15) return { bass: 'S... ....', strum: 'X... ....', drums: ['K... SsSS'] };
      if (half === 31) return { bass: 'S... G...', strum: 'X... X...', drums: ['K.K. SSSS', 'C... ....'] };
      // The surdo marches, and the caixa never stops talking.
      const drums = ['M... O...', bar % 2 === 0 ? 'S.ss S.sS' : 's.sS s.ss', 'x.X. x.X.'];
      return { bass: 'S..r G...', strum: '..x. ..xx', drums };
    },
  });
}

/**
 * "Acorda, Pessoal": a samba in C for the seafront in the morning, a cavaquinho and a
 * tamborim. The tune climbs a chord and comes down by step, and its second part starts on
 * the fourth degree, as a samba's second part likes to.
 */
export function buildSamba(): Song {
  return arrange({
    name: 'Acorda, Pessoal',
    bpm: 132,
    lead: `
      E5 - - G5      - - C6 -       - - B5 -       A5 - G5 -      |
      A5 - - C#6     - - E6 -       - - D6 -       C#6 - A5 -     |
      D6 - - F6      - - E6 -       D6 - - A5      - - F5 -       |
      G5 - - B5      - - D6 -       F6 - - -       . . D6 B5      |
      E5 - - G5      - - C6 -       - - B5 -       A5 - G5 -      |
      A5 - - C#6     - - E6 -       G6 - - E6      - - C#6 -      |
      F6 - - D6      - - A5 -       B5 - - D6      - - F6 -       |
      E6 - - C6      - - - -        . . . .        . . G5 G5      |
      A5 - A5 -      C6 - - A5      - - F5 -       A5 - - -       |
      A5 - A5 -      C6 - - Eb6     - - C6 -       A5 - - -       |
      G5 - G5 -      C6 - - E6      - - C6 -       G5 - - -       |
      G5 - A5 -      C#6 - - E6     - - G6 -       E6 - - -       |
      F6 - - D6      - - A5 -       F5 - A5 -      D6 - - -       |
      F6 - - D6      - - B5 -       G5 - B5 -      D6 - - -       |
      E6 - - C6      - - G5 -       E6 - - C#6     - - A5 -       |
      D6 - - F6      - - A5 -       B5 - - D6      - - . .        |
    `,
    chart: 'C C | A7 A7 | Dm Dm | G7 G7 | C C | A7 A7 | Dm G7 | C G7 | F F | F#dim F#dim | C/G C/G | A7 A7 | Dm Dm | G7 G7 | C A7 | Dm G7',
    kit: KIT,
    groove: (half, bar) => {
      const even = half % 2 === 0;
      if (half === 15) return { bass: 'S... ....', strum: 'X... ....', drums: ['K... ..TT'] };
      if (half === 31) return { bass: 'S... G.n.', strum: 'X... ....', drums: ['K... 1122'] };
      // The surdo on the second beat, the tamborim's teleco-teco, the ganzá, and a cuíca in the second part.
      const drums = ['M... O...', even ? 'T.tT .T.t' : '.T.t T.tT', 'XxxX XxxX'];
      if (bar >= 8 && !even) drums.push('.... q.Q.');
      return { bass: 'S..f S.G.', strum: even ? 'x.xx .x.x' : '.x.x x.xx', drums };
    },
  });
}

/**
 * "Feira Livre": a baião in E for the street market, the scale of the sanfona with its flat
 * seventh, a zabumba and a triangle. The tune runs up and hangs on the seventh; the second
 * part says one note three times before it moves, as a caller in a market does.
 */
export function buildBaiao(): Song {
  return arrange({
    name: 'Feira Livre',
    bpm: 126,
    lead: `
      E5 - G#5 B5    - B5 - D6      - D6 - B5      - G#5 B5 -     |
      D6 - - C#6     - - B5 -       G#5 - - -      . . . .        |
      A5 - C#6 E6    - E6 - G6      - G6 - E6      - C#6 E6 -     |
      D6 - - B5      - - G#5 -      E5 - - -       . . . .        |
      E5 - G#5 B5    - B5 - D6      - D6 - B5      - G#5 B5 -     |
      A5 - - F#5     - - D#5 -      F#5 - A5 -     B5 - - -       |
      C#6 - - A5     - - E5 -       D#6 - - B5     - - F#5 -      |
      E5 - - -       . . B5 B5      E6 - - -       . . . .        |
      C#6 C#6 - C#6  - E6 - C#6     - - A5 -       C#6 - - -      |
      B5 B5 - B5     - D6 - B5      - - G#5 -      B5 - - -       |
      C#6 C#6 - C#6  - E6 - C#6     - - A5 -       E6 - - -       |
      D6 - - B5      - - G#5 -      E5 - G#5 -     B5 - - -       |
      A5 - C#6 -     F#6 - - E6     - - C#6 -      A5 - - -       |
      A5 - B5 -      D#6 - - F#6    - - D#6 -      B5 - - -       |
      G#5 - B5 -     E6 - - -       F#5 - A5 -     D6 - - -       |
      E6 - - -       . . . .        B5 - A5 -      F#5 - D#5 -    |
    `,
    chart: 'E E | E E | A A | E E | E E | B7 B7 | A B7 | E E | A A | E E | A A | E E | F#m F#m | B7 B7 | E D | E B7',
    kit: KIT,
    groove: (half) => {
      if (half === 15) return { bass: 'S... ....', strum: 'X... ....', drums: ['K... ..K.', 'i.I. i.I.'] };
      if (half === 31) return { bass: 'S... G...', strum: '.... X...', drums: ['K..K K.K.', 'iiii I.I.'] };
      // The zabumba's two skins, and the triangle that never rests.
      return { bass: 'R..r ..G.', strum: '..x. .x.x', drums: ['K..K ..K.', '..s. ...s', 'i.Ii i.Ii'] };
    },
  });
}

/**
 * "Beco da Vila": a coco in A minor for the village, sung in a ring with a pandeiro and
 * hands clapping. Short phrases that end low; the second part goes to C major and looks up.
 */
export function buildCoco(): Song {
  return arrange({
    name: 'Beco da Vila',
    bpm: 138,
    lead: `
      A5 - C6 -      E6 - - E6      - - D6 -       C6 - A5 -      |
      C6 - - A5      - - E5 -       A5 - - -       . . . .        |
      D6 - F6 -      A6 - - A6      - - G6 -       F6 - D6 -      |
      E6 - - C6      - - A5 -       C6 - - -       . . . .        |
      A5 - C6 -      E6 - - E6      - - D6 -       C6 - A5 -      |
      B5 - - G#5     - - E5 -       G#5 - B5 -     D6 - - -       |
      F6 - - D6      - - A5 -       G#5 - - B5     - - E6 -       |
      A5 - - -       . . A5 A5      A5 - - -       . . . .        |
      E6 - E6 -      G6 - - E6      - - C6 -       E6 - - -       |
      D6 - D6 -      F6 - - D6      - - B5 -       D6 - - -       |
      E6 - E6 -      G6 - - E6      - - C6 -       G5 - - -       |
      G#5 - B5 -     D6 - - E6      - - D6 -       B5 - - -       |
      C6 - - A5      - - F5 -       A5 - C6 -      F6 - - -       |
      E6 - - C6      - - G5 -       C6 - E6 -      G6 - - -       |
      F6 - - D6      - - A5 -       E6 - - D6      - - B5 -       |
      A5 - - -       . . . .        E5 - G#5 -     B5 - D6 -      |
    `,
    chart: 'Am Am | Am Am | Dm Dm | Am Am | Am Am | E7 E7 | Dm E7 | Am Am | C C | G7 G7 | C C | E7 E7 | F F | C C | Dm E7 | Am E7',
    kit: KIT,
    groove: (half, bar) => {
      const even = half % 2 === 0;
      if (half === 15) return { bass: 'S... ....', strum: 'X... ....', drums: ['K... .B.B'] };
      if (half === 31) return { bass: 'S... G...', strum: '.... X...', drums: ['K.K. B.BB'] };
      // The bombo, the ganzá, and the clap of the ring on the last of each bar.
      const drums = ['K..k ..K.', 'XxXx XxXx', even ? '.... ....' : '..S. S...'];
      if (bar >= 8) drums.push(even ? 'H..L ..H.' : '.L.. H...');
      return { bass: 'S..r ..G.', strum: '..x. x..x', drums };
    },
  });
}

/**
 * "Farol": a maracatu in D minor for the last level, at night. The alfaias low and heavy,
 * the gonguê's one bell over them, and a tune of long notes that climbs like the steps to the
 * lamp. The second part is in F, three short notes and a leap, and it turns back to the minor
 * for the last push.
 */
export function buildMaracatu(): Song {
  return arrange({
    name: 'Farol',
    bpm: 124,
    lead: `
      D5 - - -       F5 - A5 -      D6 - - -       - - A5 -       |
      C6 - - A5      - - F5 -       A5 - - -       . . . .        |
      G5 - - -       Bb5 - D6 -     G6 - - -       - - D6 -       |
      F6 - - D6      - - A5 -       D6 - - -       . . . .        |
      Bb5 - - -      D6 - F6 -      Bb6 - - -      - - F6 -       |
      G6 - - E6      - - C#6 -      A5 - - -       . . A5 C#6     |
      D6 - - Bb5     - - G5 -       C#6 - - E6     - - G6 -       |
      F6 - - D6      - - - -        . . . .        . . . .        |
      A5 A5 - A5     - C6 - A5      - - F5 -       A5 - - -       |
      G5 G5 - G5     - C6 - G5      - - E5 -       G5 - - -       |
      F5 F5 - F5     - A5 - D6      - - A5 -       F5 - - -       |
      E5 - G5 -      A5 - C#6 -     E6 - - -       . . . .        |
      D6 D6 - D6     - F6 - D6      - - Bb5 -      D6 - - -       |
      C6 C6 - C6     - F6 - C6      - - A5 -       C6 - - -       |
      Bb5 - - D6     - - G6 -       E6 - - C#6     - - A5 -       |
      D6 - - -       . . . .        A5 - C#6 -     E6 - G6 -      |
    `,
    chart: 'Dm Dm | Dm Dm | Gm Gm | Dm Dm | Bb Bb | A7 A7 | Gm A7 | Dm Dm | F F | C C | Dm Dm | A7 A7 | Bb Bb | F F | Gm A7 | Dm A7',
    kit: KIT,
    groove: (half, bar) => {
      const even = half % 2 === 0;
      if (half === 15) return { bass: 'S... ....', drums: ['3... 3.33', 'g... ....'] };
      if (half === 31) return { bass: 'S... G...', strum: '.... X...', drums: ['3.33 3333', 'C... ....'] };
      // The alfaias, the caixa under them, and the gonguê.
      const drums = [even ? '3..3 ..3.' : '3.3. .3.3', 's.ss s.sS', even ? 'g.g. .g.g' : '.g.g g.g.'];
      if (bar >= 8) drums.push('y.Y. y.Y.');
      return { bass: even ? 'R... ..G.' : 'S..r G...', strum: bar >= 8 ? '..x. ..x.' : '.... x...', drums };
    },
  });
}
