import type { Thing } from '../game/level';
import { board, crate, driver, level, low, parasol, person, prop, tall, thrown, trail, walker } from './kit';

/**
 * Levels 5 to 8: across the beach, over the promenade, the red cycle lane and the two lanes of
 * the avenue, and into the street market on the far side, where the SALVO deck is the kerb of the
 * square. The street is the same in all four; the hour, the weather and the traffic are not.
 */

/** Where the kinds of ground begin, for a street that starts at `s`. */
const street = (s: number): Array<readonly ['sand' | 'promenade' | 'cyclelane' | 'road' | 'market', number]> => [
  ['sand', 0],
  ['promenade', s],
  ['cyclelane', s + 40],
  ['road', s + 80],
  ['market', s + 200],
];
/** The rows traffic keeps to, for a street that starts at `s`. */
const lanes = (s: number): { bikes: [number, number]; near: number; far: number } => ({ bikes: [s + 52, s + 68], near: s + 112, far: s + 168 });
/** What ends a street market level: the sign of the fair and a tall stall on the kerb. */
const fair = (finish: number): Thing[] => [prop('flag', 24, finish + 50, { tall: true }), prop('feira-sign', 200, finish + 62, { tall: true })];

/** Level 5, in the morning: the long leap, and the street for the first time. */
export const LEVEL_5 = level({
  n: 5,
  place: 'street',
  hour: 'morning',
  finish: 1760,
  wave: 59,
  teaches: ['leap'],
  ground: street(1180),
  things: [
    ...trail(120, 212, 120, 280, 4),
    // A long sandbank of castles: the leap carries him across it and along it at once.
    low('castle-big', 52, 380),
    low('castle', 84, 384),
    low('castle-big', 116, 380),
    low('castle', 148, 384),
    person('banhista', 'sleep', 40, 450),
    person('turista', 'selfie', 204, 478),
    ...trail(70, 470, 170, 470, 5),
    parasol('aqua', 120, 580),
    low('lounger', 52, 596),
    low('isopor', 190, 600),
    crate(100, 690),
    crate(124, 694),
    crate(148, 690),
    walker('crab', 780, 40, 200, 34),
    walker('crab', 800, 200, 40, 40),
    ...trail(60, 840, 60, 900, 4),
    person('menina', 'idle', 36, 950),
    low('table-red', 160, 960),
    low('chair', 120, 1010),
    person('surfista', 'idle', 206, 1060),
    ...trail(180, 1090, 120, 1150, 4),
    tall('coqueiro', 28, 1200),
    tall('coqueiro', 214, 1204),
    driver('bike', lanes(1180).bikes[0], 96),
    driver('bike', lanes(1180).bikes[1], -88, 120),
    driver('fusca', lanes(1180).near, 104, 0, 'fusca-blue'),
    driver('kombi', lanes(1180).far, -92, 60, 'kombi-green'),
    ...trail(120, 1400, 120, 1450, 3),
    crate(60, 1420, 'freeze'),
    tall('barraca-acai', 44, 1470),
    tall('barraca-milho', 196, 1560),
    low('crates-1', 120, 1540),
    ...trail(120, 1640, 120, 1720, 4),
    ...fair(1760),
  ],
});

/** Level 6, at midday: the stalls as a slalom, oranges rolling out of a tipped crate, the picolé vendor. */
export const LEVEL_6 = level({
  n: 6,
  place: 'street',
  hour: 'midday',
  finish: 1840,
  wave: 59,
  teaches: ['spin', 'leap'],
  ground: street(1000),
  things: [
    ...trail(120, 212, 80, 290, 4),
    parasol('orange', 64, 360),
    parasol('pink', 180, 372),
    low('chair-blue', 120, 380),
    person('banhista', 'sleep', 206, 460),
    walker('bola', 540, 40, 200, 64),
    ...trail(170, 500, 100, 590, 5),
    low('castle-big', 150, 650),
    low('bucket', 96, 656),
    crate(40, 720),
    crate(64, 724),
    // The picolé vendor: he pays double when the people are counted.
    person('vendedor', 'idle', 150, 800),
    prop('cart', 186, 806),
    ...trail(120, 840, 120, 900, 4),
    walker('crab', 940, 60, 180, 40),
    tall('coqueiro', 24, 1016),
    tall('coqueiro', 216, 1020),
    driver('bike', lanes(1000).bikes[0], -104),
    driver('bike', lanes(1000).bikes[1], 92, 90),
    driver('hatch', lanes(1000).near, 112, 0, 'hatch-white'),
    driver('fusca', lanes(1000).near, 112, 170, 'fusca-yellow'),
    driver('pickup', lanes(1000).far, -100, 40, 'pickup-red'),
    crate(120, 1215, 'push'),
    // The fair: stalls left and right in turn, and the way between them.
    tall('barraca-acai', 60, 1260),
    ...trail(150, 1240, 190, 1290, 3),
    tall('barraca-milho', 180, 1340),
    ...trail(90, 1320, 50, 1370, 3),
    person('vovo', 'idle', 30, 1400),
    tall('barraca-tapioca', 60, 1440),
    // The crate of oranges has tipped over.
    walker('orange', 1500, 110, 220, 60, 1),
    walker('orange', 1512, 100, 210, 76, 1),
    walker('orange', 1524, 120, 226, 52, 1),
    low('crates-1', 226, 1496),
    tall('banca', 176, 1600),
    person('menina', 'selfie', 60, 1630),
    low('vendor-table', 190, 1730),
    ...trail(120, 1740, 120, 1800, 3),
    ...fair(1840),
  ],
});

/** Level 7, in the afternoon rain: the ground is wet, turns go wide, and there is a surfboard. */
export const LEVEL_7 = level({
  n: 7,
  place: 'street',
  hour: 'afternoon',
  rain: true,
  finish: 1920,
  wave: 59,
  teaches: ['wet', 'board'],
  surges: [{ at: 800, long: 1.5 }],
  ground: street(1260),
  things: [
    ...trail(120, 212, 120, 300, 5),
    low('castle', 60, 370),
    low('lounger', 180, 380),
    person('banhista', 'idle', 120, 450),
    ...trail(120, 480, 170, 560, 4),
    parasol('blue', 60, 600),
    person('surfista', 'idle', 200, 640),
    low('isopor', 120, 700),
    low('chair', 160, 706),
    ...trail(80, 730, 80, 790, 4),
    crate(180, 860, 'freeze'),
    walker('crab', 900, 40, 200, 30),
    person('turista', 'idle', 40, 960),
    // The surfboard: run over it and the wave carries him, and everybody after him, past all of this.
    board(120, 1040),
    low('castle-big', 60, 1100),
    low('table-red', 170, 1110),
    low('chair-blue', 110, 1150),
    low('heap', 200, 1170),
    low('lounger', 60, 1200),
    ...trail(120, 1070, 120, 1230, 8),
    tall('coqueiro', 26, 1276),
    tall('coqueiro', 212, 1280),
    driver('bike', lanes(1260).bikes[0], 84),
    driver('bike', lanes(1260).bikes[1], -84, 100),
    driver('kombi', lanes(1260).near, 96, 0, 'kombi-red'),
    driver('hatch', lanes(1260).far, -104, 30, 'hatch-red'),
    driver('fusca', lanes(1260).far, -104, 200, 'fusca-blue'),
    tall('barraca-tapioca', 180, 1520),
    person('vendedor', 'idle', 60, 1560),
    low('crates-1', 120, 1620),
    tall('barraca-acai', 56, 1680),
    person('vovo', 'idle', 200, 1720),
    low('cone', 130, 1790),
    low('cone', 160, 1790),
    ...trail(90, 1800, 90, 1880, 4),
    ...fair(1920),
  ],
});

/**
 * Level 8, at sunset, the set piece of the street: the wave throws parasols and a pedal boat
 * ahead of itself, and a coach takes up both lanes.
 */
export const LEVEL_8 = level({
  n: 8,
  place: 'street',
  hour: 'sunset',
  finish: 2040,
  wave: 59,
  teaches: ['surge'],
  surges: [
    { at: 620, long: 1.5 },
    { at: 1560, long: 1.6 },
  ],
  ground: street(1300),
  things: [
    ...trail(120, 212, 150, 290, 4),
    person('menina', 'idle', 200, 340),
    low('kite', 120, 400),
    parasol('yellow', 50, 470),
    person('banhista', 'sleep', 30, 520),
    crate(150, 540),
    crate(174, 544),
    thrown('parasol-orange', 120, 640),
    thrown('colchao', 60, 700),
    ...trail(180, 620, 180, 720, 5),
    walker('bola', 790, 40, 200, 70),
    person('salvavidas', 'idle', 120, 860),
    person('surfista', 'sleep', 40, 920),
    person('turista', 'selfie', 204, 930),
    low('lounger', 120, 980),
    low('castle-big', 60, 1040),
    low('table-red', 186, 1050),
    thrown('pedalinho', 120, 1090, 120),
    crate(40, 1130, 'life'),
    ...trail(150, 1120, 120, 1220, 5),
    tall('coqueiro', 24, 1316),
    tall('coqueiro', 214, 1320),
    driver('bike', lanes(1300).bikes[0], 110),
    driver('bike', lanes(1300).bikes[0], 110, 150),
    driver('bike', lanes(1300).bikes[1], -100, 60),
    // The coach to the coast is as long as the street is wide: wait for it, or go through it in a spin.
    driver('coach', lanes(1300).near + 28, 70, 0, 'coach'),
    tall('barraca-milho', 60, 1580),
    thrown('parasol-orange', 190, 1600),
    person('vendedor', 'idle', 200, 1660),
    walker('orange', 1720, 30, 150, 70, 1),
    walker('orange', 1734, 40, 160, 56, 1),
    tall('barraca-acai', 180, 1800),
    crate(60, 1830, 'push'),
    low('vendor-table', 70, 1900),
    low('cone', 160, 1930),
    ...trail(120, 1950, 120, 2010, 3),
    ...fair(2040),
  ],
});
