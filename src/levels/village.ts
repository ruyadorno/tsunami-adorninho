import type { Thing } from '../game/level';
import { board, crate, level, low, parasol, person, prop, thrown, trail, walker } from './kit';

/**
 * Levels 9 to 12: from the beach over the fishermen's plank deck and up through the village,
 * between houses that stay standing with the water round their doors. Level 12 goes on past the
 * last house, up the steps to the lighthouse, at night.
 */

/** What ends a village level: the flag and a pile of the fishermen's crates. */
const quay = (finish: number): Thing[] => [prop('flag', 24, finish + 50, { tall: true }), prop('stack-red', 206, finish + 62, { tall: true })];

/** Level 9, in the morning: narrow alleys for the first time, the steps, and Caramelo. */
export const LEVEL_9 = level({
  n: 9,
  place: 'village',
  hour: 'morning',
  finish: 1960,
  wave: 59,
  teaches: ['alley'],
  ground: [['sand', 0], ['pier', 1000], ['cobble', 1120], ['stairs', 1720]],
  alleys: [
    { from: 1180, to: 1400, ways: [[72, 168]] },
    { from: 1480, to: 1680, ways: [[24, 116]] },
  ],
  things: [
    ...trail(120, 212, 120, 290, 4),
    parasol('red', 180, 360),
    low('castle', 70, 370),
    person('banhista', 'sleep', 40, 450),
    ...trail(70, 480, 130, 560, 4),
    crate(160, 620),
    crate(184, 624),
    walker('crab', 700, 40, 200, 34),
    // Caramelo, asleep in the shade of a boat. In the line he fetches the pão de queijo that is near.
    low('canoa', 70, 790),
    person('caramelo', 'idle', 150, 800),
    ...trail(100, 840, 60, 900, 4),
    ...trail(140, 850, 180, 910, 4),
    low('boia', 120, 960),
    low('bucket', 60, 1050),
    low('crates-1', 190, 1060),
    person('pescador', 'idle', 120, 1090),
    ...trail(120, 1200, 120, 1380, 8),
    low('plant', 96, 1300),
    low('plant', 146, 1360),
    person('vovo', 'idle', 200, 1440),
    crate(40, 1440, 'freeze'),
    ...trail(70, 1500, 70, 1660, 7),
    low('bucket', 50, 1580),
    low('crates-1', 92, 1640),
    low('plant', 40, 1780),
    low('plant', 200, 1790),
    low('boia', 120, 1840),
    ...trail(120, 1870, 120, 1930, 3),
    ...quay(1960),
  ],
});

/** Level 10, at midday: a fork, a clothes line across the alley, and water coming out of a side alley. */
export const LEVEL_10 = level({
  n: 10,
  place: 'village',
  hour: 'midday',
  finish: 2080,
  wave: 59,
  teaches: ['alley', 'leap'],
  surges: [{ at: 1500, long: 1.4 }],
  ground: [['sand', 0], ['pier', 960], ['cobble', 1080], ['stairs', 1880]],
  alleys: [
    { from: 1140, to: 1330, ways: [[76, 164]] },
    { from: 1410, to: 1560, ways: [[14, 106], [134, 226]] },
    { from: 1630, to: 1820, ways: [[14, 106], [134, 226]] },
  ],
  things: [
    ...trail(120, 212, 90, 290, 4),
    low('lounger', 170, 350),
    person('turista', 'selfie', 50, 400),
    parasol('aqua', 130, 470),
    low('chair', 80, 490),
    walker('bola', 570, 40, 200, 66),
    ...trail(180, 540, 180, 640, 5),
    person('surfista', 'sleep', 206, 690),
    crate(60, 760),
    crate(84, 764),
    low('castle-big', 150, 830),
    walker('crab', 900, 50, 190, 38),
    low('canoa', 170, 1010),
    low('crates-1', 50, 1030),
    ...trail(120, 1160, 120, 1310, 6),
    // The clothes line: a held hop clears it, a tap does not.
    low('varal', 120, 1250),
    // The fork: somebody down each side of it, and a square between to change sides in.
    person('pescador', 'idle', 60, 1470),
    ...trail(180, 1430, 180, 1540, 5),
    walker('gush', 1594, -40, 280, 90, 2),
    person('vovo', 'idle', 180, 1700),
    ...trail(60, 1650, 60, 1800, 6),
    low('plant', 196, 1770),
    crate(60, 1850, 'push'),
    person('menina', 'idle', 190, 1900),
    low('boia', 120, 1960),
    low('plant', 50, 1990),
    ...trail(120, 2000, 120, 2050, 3),
    ...quay(2080),
  ],
});

/** Level 11, in the afternoon: a fishing net hauled across the alley, chickens, the grandmother in headphones. */
export const LEVEL_11 = level({
  n: 11,
  place: 'village',
  hour: 'afternoon',
  finish: 2200,
  wave: 59,
  teaches: ['spin', 'flip'],
  surges: [{ at: 1700, long: 1.5 }],
  ground: [['sand', 0], ['pier', 900], ['cobble', 1020], ['stairs', 1960]],
  alleys: [
    { from: 1080, to: 1300, ways: [[70, 170]] },
    { from: 1380, to: 1600, ways: [[130, 226]] },
    { from: 1680, to: 1900, ways: [[14, 110], [136, 226]] },
  ],
  things: [
    ...trail(120, 212, 150, 290, 4),
    person('banhista', 'sleep', 200, 350),
    low('kite', 90, 420),
    parasol('pink', 60, 500),
    person('menina', 'selfie', 30, 540),
    crate(150, 600),
    crate(174, 604),
    crate(198, 600),
    walker('crab', 690, 40, 200, 40),
    walker('crab', 706, 200, 40, 34),
    ...trail(120, 740, 120, 800, 4),
    person('surfista', 'idle', 190, 850),
    low('canoa', 60, 950),
    low('boia', 180, 980),
    // The net, hauled across the alley from one doorway to the other and back.
    walker('net', 1160, 90, 150, 36, 1),
    ...trail(120, 1110, 120, 1280, 7),
    walker('chicken', 1240, 80, 160, 44),
    person('pescador', 'idle', 60, 1340),
    crate(200, 1340, 'life'),
    walker('chicken', 1440, 140, 216, 50),
    walker('chicken', 1470, 216, 140, 40),
    low('crates-1', 150, 1530),
    ...trail(200, 1400, 200, 1580, 7),
    // The grandmother has her headphones on and her back to the sea.
    person('vovo', 'idle', 120, 1640),
    walker('net', 1760, 150, 210, 40, 1),
    person('vendedor', 'idle', 60, 1800),
    ...trail(180, 1700, 180, 1880, 7),
    thrown('colchao', 120, 1940),
    low('plant', 60, 2020),
    low('plant', 180, 2060),
    low('varal', 120, 2120),
    ...trail(120, 2140, 120, 2180, 2),
    ...quay(2200),
  ],
});

/** The lighthouse: the size of its picture (`farol()` in tools/art/farol.py), how far past the finish its foot stands, and how far under its top the lamp is. */
export const FAROL = { wide: 139, tall: 300, foot: 8, x: 120, lamp: 40 } as const;
const LAMP = 2660;

/**
 * Level 12, at night, by the beam of the lighthouse: everything the others had, and the long
 * climb to the lamp at the end of it. The tower fills the middle of the view from its roof down
 * as he comes to it, and the path forks round its walled garden to the door.
 */
export const LEVEL_12 = level({
  n: 12,
  place: 'lighthouse',
  hour: 'night',
  finish: LAMP,
  wave: 59.5,
  teaches: ['surge', 'board'],
  surges: [
    { at: 700, long: 1.4 },
    { at: 1500, long: 1.5 },
    { at: 2060, long: 1.6 },
  ],
  ground: [['sand', 0], ['pier', 880], ['cobble', 1000], ['stairs', 1700], ['grass', 2020]],
  alleys: [
    { from: 1060, to: 1240, ways: [[72, 168]] },
    { from: 1320, to: 1480, ways: [[14, 106], [134, 226]] },
    { from: 1540, to: 1680, ways: [[72, 168]] },
    // Nobody runs behind the tower: its garden is walled from where its roof shows down to its door.
    { from: LAMP + FAROL.foot - FAROL.tall - 8, to: LAMP - 12, ways: [[0, 54], [186, 240]], garden: true },
  ],
  things: [
    ...trail(120, 212, 120, 280, 4),
    person('banhista', 'sleep', 50, 340),
    parasol('yellow', 170, 400),
    low('lounger', 100, 430),
    walker('crab', 500, 40, 200, 40),
    person('turista', 'selfie', 200, 560),
    crate(60, 620),
    crate(84, 624),
    thrown('parasol-orange', 150, 720),
    ...trail(60, 700, 60, 800, 5),
    person('salvavidas', 'idle', 120, 860),
    person('surfista', 'sleep', 40, 930),
    person('menina', 'idle', 200, 940),
    low('canoa', 170, 1010),
    crate(60, 1010, 'freeze'),
    ...trail(120, 1080, 120, 1220, 6),
    walker('net', 1150, 92, 148, 40, 1),
    person('caramelo', 'idle', 120, 1280),
    ...trail(60, 1340, 60, 1460, 5),
    person('pescador', 'idle', 180, 1400),
    walker('chicken', 1440, 20, 100, 44),
    thrown('colchao', 120, 1520),
    low('varal', 120, 1620),
    ...trail(120, 1560, 120, 1670, 5),
    // The long climb: the steps, then the grass of the headland.
    board(120, 1740),
    low('plant', 60, 1800),
    low('plant', 180, 1830),
    low('boia', 120, 1870),
    low('crates-1', 70, 1920),
    low('plant', 170, 1960),
    ...trail(120, 1770, 120, 1990, 10),
    person('vovo', 'idle', 60, 2080),
    thrown('pedalinho', 150, 2100, 120),
    crate(200, 2170, 'life'),
    walker('chicken', 2220, 40, 200, 56),
    low('kite', 120, 2290),
    // The fork: the path goes round the lighthouse on either side.
    ...trail(98, 2296, 34, 2352, 3),
    ...trail(142, 2296, 206, 2352, 3),
    ...trail(27, 2400, 27, 2620, 7),
    ...trail(213, 2400, 213, 2620, 7),
    prop('farol', FAROL.x, LAMP + FAROL.foot, { tall: true, room: [FAROL.wide, FAROL.tall], lamp: FAROL.lamp }),
  ],
});
