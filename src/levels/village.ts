import type { Thing } from '../game/level';
import { board, crate, gull, level, low, parasol, person, prop, soft, thrown, trail, walker } from './kit';

/**
 * Levels 15 to 21: from the beach over the fishermen's plank deck and up through the village,
 * between houses that stay standing with the water round their doors. Levels 18 to 20 are the
 * hard ones: mud in alleys that change sides, wind in the squares between them, and the village
 * at night. Level 21 goes on past the last house, up the steps to the lighthouse.
 */

/** What ends a village level: the flag and a pile of the fishermen's crates. */
const quay = (finish: number): Thing[] => [prop('flag', 24, finish + 50, { tall: true }), prop('stack-red', 206, finish + 62, { tall: true })];

/** Level 15, in the morning: narrow alleys for the first time, the steps, and Caramelo. */
export const LEVEL_15 = level({
  n: 15,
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

/** Level 16, at midday: a fork, a clothes line across the alley, and water coming out of a side alley. */
export const LEVEL_16 = level({
  n: 16,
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

/** Level 17, in the afternoon: a fishing net hauled across the alley, chickens, the grandmother in headphones. */
export const LEVEL_17 = level({
  n: 17,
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

/**
 * Level 18, at sunset: the alleys change sides, one on the left and the next on the right, and
 * the last tide has left mud in them from wall to wall. Each puddle is a jump, and each square
 * between two alleys is a dash across.
 */
export const LEVEL_18 = level({
  n: 18,
  place: 'village',
  hour: 'sunset',
  finish: 2260,
  wave: 60,
  teaches: ['mud'],
  surges: [{ at: 1500, long: 1.5 }],
  ground: [['sand', 0], ['pier', 940], ['cobble', 1060], ['stairs', 2040]],
  alleys: [
    { from: 1120, to: 1320, ways: [[20, 112]] },
    { from: 1400, to: 1600, ways: [[128, 220]] },
    { from: 1680, to: 1860, ways: [[20, 112]] },
    { from: 1930, to: 2030, ways: [[74, 166]] },
  ],
  things: [
    ...trail(120, 212, 120, 290, 4),
    parasol('red', 60, 350),
    low('castle', 150, 360),
    person('banhista', 'sleep', 200, 410),
    soft('sargaco-big', 62, 486),
    soft('sargaco-big', 180, 490),
    crate(150, 566),
    crate(174, 570),
    person('menina', 'idle', 40, 626),
    walker('crab', 700, 40, 200, 38),
    walker('crab', 718, 200, 40, 32),
    // A boat hauled up on the sand, and a gull over it.
    low('canoa', 70, 792),
    gull(790, 80),
    person('surfista', 'idle', 190, 856),
    crate(60, 906, 'freeze'),
    low('boia', 130, 960),
    // The day's catch on the planks, and the gulls that want it.
    low('crates-1', 50, 1004),
    low('crates-1', 86, 1008),
    low('bucket', 120, 1004),
    gull(1006, -84),
    gull(1006, -84, 200),
    person('pescador', 'idle', 190, 1040),
    ...trail(66, 1140, 66, 1300, 7),
    soft('lama', 66, 1196),
    walker('chicken', 1256, 34, 98, 44),
    person('vovo', 'idle', 120, 1360),
    walker('net', 1466, 146, 202, 38, 1),
    soft('lama-big', 174, 1540),
    ...trail(174, 1420, 174, 1580, 7),
    crate(128, 1640, 'push'),
    person('vendedor', 'idle', 66, 1660),
    // The clothes line: a held hop clears it, a tap does not.
    low('varal', 66, 1742),
    soft('lama', 66, 1808),
    ...trail(66, 1700, 66, 1840, 6),
    person('turista', 'selfie', 150, 1896),
    soft('lama', 120, 1984),
    low('plant', 50, 2080),
    low('plant', 190, 2090),
    low('boia', 120, 2140),
    walker('chicken', 2190, 60, 180, 50),
    ...trail(120, 2180, 120, 2236, 3),
    ...quay(2260),
  ],
});

/**
 * Level 19, at dusk: the wind comes up the alleys from the sea, and in every square it blows him
 * off the mouth of the next one. Caramelo is asleep under a boat again, a heart is down the
 * left of the first fork, and everybody else is down the right.
 */
export const LEVEL_19 = level({
  n: 19,
  place: 'village',
  hour: 'dusk',
  finish: 2240,
  wave: 60,
  teaches: ['wind'],
  surges: [
    { at: 760, long: 1.5 },
    { at: 1700, long: 1.5 },
  ],
  winds: [
    { from: 420, to: 640, push: 56 },
    { from: 900, to: 1076, push: -62 },
    { from: 1300, to: 1392, push: 64 },
    { from: 1580, to: 1664, push: -64 },
    { from: 2000, to: 2180, push: 60 },
  ],
  ground: [['sand', 0], ['pier', 900], ['cobble', 1020], ['stairs', 2000]],
  alleys: [
    { from: 1080, to: 1300, ways: [[72, 168]] },
    { from: 1390, to: 1580, ways: [[14, 106], [134, 226]] },
    { from: 1660, to: 1840, ways: [[14, 106], [134, 226]] },
    { from: 1900, to: 1990, ways: [[72, 168]] },
  ],
  things: [
    ...trail(120, 212, 90, 290, 4),
    person('banhista', 'sleep', 44, 350),
    low('lounger', 160, 380),
    crate(130, 480),
    crate(154, 484),
    low('kite', 80, 560),
    person('turista', 'selfie', 200, 600),
    gull(690, 84),
    gull(690, 84, 170),
    soft('sargaco-big', 62, 692),
    soft('sargaco', 176, 696),
    thrown('colchao', 120, 790),
    // Caramelo, asleep in the shade of a boat.
    low('canoa', 170, 850),
    person('caramelo', 'idle', 90, 860),
    crate(40, 930, 'freeze'),
    low('crates-1', 190, 960),
    gull(980, -90, 60),
    person('pescador', 'idle', 150, 1040),
    ...trail(120, 1100, 120, 1280, 7),
    walker('net', 1180, 92, 148, 40, 1),
    low('plant', 150, 1250),
    // The first fork: a heart down the left, and the way to everybody else down the right.
    crate(60, 1480, 'life'),
    walker('chicken', 1440, 24, 96, 46),
    ...trail(180, 1420, 180, 1560, 6),
    soft('lama', 180, 1500),
    walker('gush', 1620, -40, 280, 92, 2),
    person('vovo', 'idle', 190, 1640),
    low('varal', 180, 1740),
    ...trail(180, 1690, 180, 1820, 5),
    walker('chicken', 1790, 144, 216, 44),
    crate(60, 1760, 'push'),
    person('menina', 'idle', 60, 1870),
    person('surfista', 'idle', 180, 1880),
    soft('lama', 120, 1950),
    low('plant', 60, 2050),
    low('boia', 150, 2080),
    low('plant', 190, 2130),
    ...trail(120, 2190, 120, 2220, 2),
    ...quay(2240),
  ],
});

/**
 * Level 20, at night, the last of the village: everything at once, with a wave that gains on
 * him from the first step. The lifeguard is on the pier, and a surfboard in the second square
 * rides the third alley and the fork after it.
 */
export const LEVEL_20 = level({
  n: 20,
  place: 'village',
  hour: 'night',
  finish: 2400,
  wave: 60.5,
  gap: 15,
  teaches: ['fast', 'board'],
  surges: [
    { at: 640, long: 1.5 },
    { at: 1380, long: 1.5 },
    { at: 2080, long: 1.6 },
  ],
  winds: [
    { from: 300, to: 520, push: -58 },
    { from: 1240, to: 1324, push: -64 },
    { from: 2150, to: 2300, push: 60 },
  ],
  ground: [['sand', 0], ['pier', 880], ['cobble', 1000], ['stairs', 2140]],
  alleys: [
    { from: 1060, to: 1240, ways: [[72, 168]] },
    { from: 1320, to: 1500, ways: [[20, 112]] },
    { from: 1580, to: 1760, ways: [[128, 220]] },
    { from: 1840, to: 2000, ways: [[14, 106], [134, 226]] },
    { from: 2060, to: 2130, ways: [[74, 166]] },
  ],
  things: [
    ...trail(120, 212, 120, 280, 4),
    person('banhista', 'sleep', 200, 340),
    low('kite', 100, 420),
    parasol('yellow', 190, 470),
    crate(60, 540),
    crate(84, 544, 'freeze'),
    crate(108, 540),
    gull(540, 86),
    person('turista', 'selfie', 186, 630),
    thrown('parasol-orange', 150, 660),
    thrown('colchao', 60, 700),
    soft('sargaco-big', 62, 770),
    soft('sargaco-big', 180, 774),
    crate(120, 828, 'push'),
    // The lifeguard, at the foot of the pier: his whistle wakes the two on the sand.
    person('surfista', 'sleep', 40, 850),
    person('menina', 'idle', 204, 870),
    person('salvavidas', 'idle', 120, 930),
    low('crates-1', 50, 960),
    low('crates-1', 190, 964),
    gull(962, -88),
    gull(962, -88, 190),
    ...trail(120, 1080, 120, 1220, 6),
    walker('net', 1150, 92, 148, 44, 1),
    soft('lama', 120, 1210),
    person('pescador', 'idle', 150, 1280),
    walker('chicken', 1390, 30, 100, 48),
    soft('lama', 66, 1450),
    ...trail(66, 1340, 66, 1480, 6),
    // The surfboard: it rides the next alley and the fork after it.
    board(120, 1540),
    crate(40, 1546, 'life'),
    walker('net', 1650, 146, 202, 40, 1),
    soft('lama-big', 174, 1710),
    person('vovo', 'idle', 174, 1800),
    ...trail(60, 1860, 60, 1980, 5),
    walker('chicken', 1920, 140, 216, 50),
    low('varal', 180, 1950),
    crate(120, 2030, 'push'),
    person('vendedor', 'idle', 60, 2040),
    thrown('colchao', 120, 2100),
    low('plant', 60, 2200),
    low('plant', 180, 2230),
    low('boia', 120, 2290),
    low('varal', 120, 2340),
    ...trail(120, 2360, 120, 2380, 2),
    ...quay(2400),
  ],
});

/** The lighthouse: the size of its picture (`farol()` in tools/art/farol.py), how far past the finish its foot stands, and how far under its top the lamp is. */
export const FAROL = { wide: 139, tall: 300, foot: 8, x: 120, lamp: 40 } as const;
const LAMP = 2660;

/**
 * Level 21, at night, by the beam of the lighthouse: everything the others had, the gulls and
 * the wind of the headland with it, and the long climb to the lamp at the end of it. The tower fills the middle of the view from its roof down
 * as he comes to it, and the path forks round its walled garden to the door.
 */
export const LEVEL_21 = level({
  n: 21,
  place: 'lighthouse',
  hour: 'night',
  finish: LAMP,
  wave: 60,
  teaches: ['surge', 'board'],
  surges: [
    { at: 700, long: 1.4 },
    { at: 1500, long: 1.5 },
    { at: 2060, long: 1.6 },
  ],
  // The headland is open to the wind.
  winds: [{ from: 2030, to: 2270, push: 58 }],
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
    gull(950, 84),
    gull(950, 84, 180),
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
    gull(2290, -86),
    gull(2290, -86, 190),
    // The fork: the path goes round the lighthouse on either side.
    ...trail(98, 2296, 34, 2352, 3),
    ...trail(142, 2296, 206, 2352, 3),
    ...trail(27, 2400, 27, 2620, 7),
    ...trail(213, 2400, 213, 2620, 7),
    prop('farol', FAROL.x, LAMP + FAROL.foot, { tall: true, room: [FAROL.wide, FAROL.tall], lamp: FAROL.lamp }),
  ],
});
