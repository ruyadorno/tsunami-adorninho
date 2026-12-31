import { crate, driver, gull, level, low, pao, parasol, person, salvo, soft, tall, thrown, trail, walker } from './kit';

/**
 * Levels 1 to 7: from the beach to the seafront, where the sand stops at the black and white
 * mosaic of the promenade and its kiosks. The day goes by from morning to sunset in the first
 * four, which teach the moves. The last three are the hard ones, from dusk to the next dawn: the
 * seaweed the tide left, the seagulls, the wind, and a wave that comes as fast as he runs.
 */

/**
 * Level 1, in the morning. It asks for a carve, a hop and two people woken, and has one of
 * everything else to try a trick on: two parasols to bounce off, a row of crates to land on, two
 * crabs to spin through.
 */
export const LEVEL_1 = level({
  n: 1,
  place: 'seafront',
  hour: 'morning',
  finish: 1312,
  wave: 59,
  teaches: ['steer', 'hop'],
  ground: [['sand', 0], ['promenade', 1190]],
  things: [
    ...pao([120, 214], [120, 232], [120, 250], [116, 268], [108, 284]),
    parasol('red', 60, 350),
    person('banhista', 'sleep', 172, 376),
    ...pao([160, 470], [172, 488], [176, 508], [170, 528]),
    low('castle-big', 118, 520),
    parasol('blue', 52, 660),
    parasol('yellow', 192, 664),
    low('chair-green', 30, 676),
    ...pao([122, 610], [122, 628], [122, 646], [122, 664], [122, 682]),
    person('turista', 'selfie', 52, 800),
    crate(160, 900),
    crate(184, 904, 'freeze'),
    walker('crab', 980, 56, 150, 26),
    walker('crab', 992, 96, 190, 30),
    low('lounger', 42, 1040),
    low('isopor', 84, 1044),
    ...pao([150, 1060], [150, 1078], [150, 1096], [146, 1114]),
    crate(30, 1130),
    tall('kiosk-coco', 56, 1262),
    low('table-yellow', 154, 1270),
    tall('coqueiro', 208, 1280),
    ...salvo(1312),
  ],
});

/** Level 2, at midday: crates to land on, the parasol that throws him up, and crabs. */
export const LEVEL_2 = level({
  n: 2,
  place: 'seafront',
  hour: 'midday',
  finish: 1480,
  wave: 59,
  teaches: ['crate', 'bounce'],
  ground: [['sand', 0], ['promenade', 1356]],
  things: [
    ...trail(120, 212, 88, 300, 5),
    crate(72, 356),
    crate(96, 360),
    person('banhista', 'sleep', 40, 440),
    ...trail(64, 480, 118, 540, 4),
    parasol('blue', 122, 590),
    low('chair-blue', 84, 606),
    low('bucket', 170, 600),
    walker('crab', 690, 40, 150, 28),
    walker('crab', 708, 200, 90, 32),
    ...trail(150, 750, 192, 800, 4),
    person('turista', 'selfie', 208, 830),
    low('lounger', 52, 910),
    low('table-red', 186, 916),
    ...trail(118, 884, 118, 950, 4),
    parasol('yellow', 190, 1010),
    parasol('pink', 50, 1016),
    low('castle', 120, 1024),
    crate(206, 1104, 'freeze'),
    crate(108, 1124),
    crate(132, 1128),
    person('menina', 'selfie', 52, 1200),
    walker('crab', 1262, 60, 190, 40),
    ...trail(140, 1290, 150, 1340, 3),
    tall('kiosk-bar', 62, 1424),
    low('table-yellow', 196, 1430),
    ...salvo(1480),
  ],
});

/** Level 3, in the afternoon: the spin, for a frescobol ball and a football game. The first surge. */
export const LEVEL_3 = level({
  n: 3,
  place: 'seafront',
  hour: 'afternoon',
  finish: 1600,
  wave: 59,
  teaches: ['spin', 'surge'],
  surges: [{ at: 1010, long: 1.4 }],
  ground: [['sand', 0], ['promenade', 1476]],
  things: [
    ...trail(120, 212, 120, 290, 4),
    low('castle-big', 56, 340),
    parasol('red', 186, 336),
    // The frescobol pair: one run between them wakes both, and the ball is the first thing to spin through.
    person('banhista', 'idle', 90, 430),
    person('menina', 'idle', 150, 430),
    walker('frescobol', 430, 100, 140, 70, 1),
    ...trail(120, 470, 66, 540, 4),
    low('lounger', 164, 570),
    low('isopor', 116, 576),
    // The football game.
    walker('bola', 650, 30, 210, 70),
    walker('bola', 676, 210, 60, 56),
    ...trail(64, 610, 64, 700, 5),
    person('turista', 'selfie', 38, 770),
    parasol('blue', 122, 810),
    low('chair', 156, 826),
    crate(190, 890),
    crate(214, 894),
    ...trail(150, 920, 120, 990, 4),
    low('castle', 66, 1080),
    low('bucket', 98, 1086),
    low('table-red', 186, 1084),
    walker('crab', 1150, 40, 200, 36),
    walker('crab', 1170, 200, 40, 44),
    person('surfista', 'sleep', 202, 1250),
    crate(58, 1264, 'freeze'),
    walker('bola', 1340, 40, 200, 80),
    ...trail(120, 1380, 120, 1450, 4),
    tall('kiosk-coco', 182, 1546),
    tall('coqueiro', 22, 1556),
    low('table-yellow', 84, 1550),
    ...salvo(1600),
  ],
});

/**
 * Level 4, at sunset, the set piece of the seafront: the front flip, kite strings at knee height,
 * a beach buggy, the lifeguard whose whistle wakes three at once, and a surge that throws things.
 */
export const LEVEL_4 = level({
  n: 4,
  place: 'seafront',
  hour: 'sunset',
  finish: 1720,
  wave: 59,
  teaches: ['flip'],
  surges: [{ at: 1270, long: 1.6 }],
  ground: [['sand', 0], ['promenade', 1596]],
  things: [
    ...trail(120, 212, 120, 280, 4),
    low('kite', 76, 340),
    person('menina', 'idle', 206, 350),
    parasol('orange', 58, 430),
    person('banhista', 'sleep', 30, 470),
    ...trail(120, 480, 120, 520, 3),
    driver('buggy', 570, 74),
    ...trail(120, 620, 120, 660, 3),
    // A wall of crates: over it with a flip, or onto it.
    crate(62, 720),
    crate(86, 720),
    crate(110, 720),
    crate(134, 720),
    crate(158, 720),
    crate(182, 720),
    person('turista', 'selfie', 216, 790),
    low('kite', 150, 860),
    low('castle-big', 60, 866),
    ...trail(96, 900, 96, 960, 4),
    driver('buggy', 1010, -84),
    crate(226, 1056, 'life'),
    // The lifeguard: wake him and the two sunbathers near him get up too.
    person('salvavidas', 'idle', 130, 1120),
    person('vovo', 'sleep', 40, 1176),
    person('surfista', 'sleep', 206, 1186),
    low('lounger', 120, 1220),
    thrown('parasol-orange', 70, 1290),
    thrown('colchao', 176, 1330),
    walker('crab', 1400, 40, 200, 40),
    ...trail(120, 1440, 120, 1500, 4),
    low('table-red', 60, 1520),
    low('chair-blue', 190, 1524),
    tall('kiosk-coco', 60, 1664),
    tall('coqueiro', 214, 1676),
    low('table-yellow', 150, 1668),
    ...salvo(1720),
  ],
});

/**
 * Level 5, at dusk: the tide has left seaweed all over the beach. It trips nobody and slows
 * whoever runs through it, so each bank of it is a jump, and the last ones are two jumps in a row.
 */
export const LEVEL_5 = level({
  n: 5,
  place: 'seafront',
  hour: 'dusk',
  finish: 1840,
  wave: 59.5,
  teaches: ['weed'],
  surges: [{ at: 1130, long: 1.5 }],
  ground: [['sand', 0], ['promenade', 1716]],
  things: [
    ...trail(120, 212, 120, 300, 5),
    // The first of it lies in the middle of the way, with pão de queijo over it.
    soft('sargaco', 120, 352),
    ...pao([120, 340], [120, 364]),
    person('banhista', 'sleep', 196, 424),
    parasol('pink', 60, 444),
    // A bank across the beach, and one narrow way through it.
    soft('sargaco-big', 62, 524),
    soft('sargaco', 180, 528),
    ...trail(170, 566, 120, 626, 4),
    person('turista', 'selfie', 44, 664),
    crate(150, 724),
    crate(174, 728),
    walker('crab', 800, 40, 200, 34),
    // From side to side: there is no way round this one.
    soft('sargaco-big', 60, 872),
    soft('sargaco-big', 180, 876),
    person('menina', 'idle', 120, 936),
    low('castle-big', 56, 1004),
    low('lounger', 182, 1010),
    ...trail(120, 980, 120, 1040, 4),
    // The picolé is behind a bank: over the seaweed and onto the crate in one jump.
    soft('sargaco', 196, 1080),
    crate(196, 1110, 'freeze'),
    walker('crab', 1186, 60, 200, 40),
    person('surfista', 'sleep', 40, 1254),
    // Two banks one after the other, with room for his feet between them and no more.
    soft('sargaco-big', 62, 1330),
    soft('sargaco-big', 180, 1334),
    soft('sargaco-big', 60, 1376),
    soft('sargaco-big', 178, 1372),
    ...trail(120, 1304, 120, 1404, 5),
    person('vovo', 'sleep', 198, 1450),
    low('kite', 86, 1510),
    crate(40, 1552),
    crate(64, 1556),
    soft('sargaco', 150, 1590),
    walker('bola', 1636, 40, 200, 70),
    person('pescador', 'idle', 206, 1668),
    ...trail(120, 1660, 120, 1704, 3),
    tall('kiosk-bar', 62, 1784),
    low('table-yellow', 196, 1790),
    ...salvo(1840),
  ],
});

/**
 * Level 6, at night: the seagulls are out after what the wave has washed up. They glide across
 * at the height of a jump, so every jump waits for a gap in them, or finds a way round.
 */
export const LEVEL_6 = level({
  n: 6,
  place: 'seafront',
  hour: 'night',
  finish: 1900,
  wave: 60,
  teaches: ['gull', 'fast'],
  surges: [
    { at: 1050, long: 1.4 },
    { at: 1590, long: 1.5 },
  ],
  ground: [['sand', 0], ['promenade', 1776]],
  things: [
    ...trail(120, 212, 120, 300, 5),
    // One gull over open sand, to have a look at.
    gull(336, 70, 60),
    low('castle', 120, 404),
    gull(404, -80, 40),
    person('banhista', 'sleep', 40, 456),
    // A row of castles from side to side but for a way round on the right, and two gulls over it.
    low('castle-big', 40, 560),
    low('castle', 76, 564),
    low('castle-big', 112, 560),
    low('castle', 148, 564),
    low('castle-big', 184, 560),
    gull(560, 76),
    gull(560, 76, 190),
    ...trail(120, 500, 214, 540, 4),
    person('turista', 'selfie', 206, 622),
    // A wall of crates under a gull: he has to come down on them while it is somewhere else.
    crate(84, 724),
    crate(108, 724),
    crate(132, 724),
    crate(156, 724),
    gull(718, -92),
    ...trail(120, 660, 120, 700, 3),
    // The football game goes on. A spin never leaves the ground.
    walker('bola', 812, 30, 210, 72),
    walker('bola', 836, 210, 60, 58),
    gull(824, 84, 120),
    person('menina', 'idle', 90, 900),
    person('surfista', 'idle', 150, 900),
    parasol('aqua', 200, 962),
    low('chair-green', 164, 978),
    ...trail(60, 940, 60, 1020, 4),
    thrown('colchao', 60, 1070),
    thrown('parasol-orange', 170, 1110),
    crate(120, 1160, 'freeze'),
    gull(1154, 88, 80),
    low('lounger', 44, 1236),
    low('isopor', 88, 1240),
    low('table-red', 196, 1240),
    person('vovo', 'sleep', 200, 1304),
    low('kite', 120, 1384),
    gull(1384, -70),
    gull(1384, -70, 130),
    gull(1384, -70, 260),
    ...trail(40, 1350, 40, 1420, 4),
    // From side to side, and the gulls over it: the jump has to be timed.
    low('lounger', 30, 1486),
    low('table-yellow', 78, 1490),
    low('lounger', 126, 1486),
    low('table-red', 174, 1490),
    low('chair-blue', 214, 1486),
    gull(1488, 96),
    gull(1488, 96, 200),
    crate(60, 1556, 'push'),
    thrown('colchao', 150, 1610),
    person('pescador', 'idle', 190, 1660),
    walker('crab', 1716, 40, 200, 44),
    ...trail(120, 1700, 120, 1760, 4),
    tall('kiosk-coco', 182, 1846),
    tall('coqueiro', 22, 1856),
    low('table-yellow', 84, 1850),
    ...salvo(1900),
  ],
});

/**
 * Level 7, at dawn, the last of the seafront: the wind blows across the beach, one way and then
 * the other, and takes a jump further than it takes a run. Kites, a buggy, the seaweed and the
 * gulls again, and a heart for whoever lands on it against the wind.
 */
export const LEVEL_7 = level({
  n: 7,
  place: 'seafront',
  hour: 'dawn',
  finish: 2000,
  wave: 60,
  gap: 14,
  teaches: ['wind'],
  surges: [
    { at: 940, long: 1.5 },
    { at: 1520, long: 1.6 },
  ],
  winds: [
    { from: 330, to: 580, push: 56 },
    { from: 700, to: 920, push: -60 },
    { from: 1090, to: 1320, push: 64 },
    { from: 1470, to: 1720, push: -68 },
  ],
  ground: [['sand', 0], ['promenade', 1876]],
  things: [
    ...trail(120, 212, 120, 300, 5),
    // The first gust, from the left: a kite string to hop, and somebody on the side it blows from.
    low('kite', 150, 400),
    person('menina', 'idle', 40, 470),
    ...trail(120, 430, 60, 500, 4),
    parasol('yellow', 180, 540),
    crate(96, 630),
    crate(120, 634),
    crate(144, 630),
    // From the right now.
    person('banhista', 'sleep', 204, 740),
    low('castle-big', 110, 790),
    low('castle', 60, 796),
    soft('sargaco-big', 70, 870),
    soft('sargaco', 180, 874),
    ...trail(150, 800, 150, 850, 3),
    thrown('parasol-orange', 120, 960),
    driver('buggy', 1016, 80),
    crate(124, 1068, 'freeze'),
    // Against the gust and onto the heart.
    person('turista', 'selfie', 84, 1150),
    crate(28, 1214, 'life'),
    low('kite', 160, 1236),
    low('lounger', 70, 1290),
    gull(1292, 80),
    gull(1292, 80, 180),
    person('surfista', 'sleep', 200, 1320),
    ...trail(120, 1360, 120, 1420, 4),
    walker('crab', 1404, 40, 200, 40),
    crate(110, 1446, 'push'),
    // The last gust, with everything in it.
    low('kite', 90, 1540),
    thrown('colchao', 180, 1560),
    person('vovo', 'sleep', 186, 1612),
    soft('sargaco-big', 60, 1660),
    soft('sargaco-big', 180, 1664),
    gull(1700, -84, 90),
    person('salvavidas', 'idle', 60, 1760),
    person('pescador', 'idle', 196, 1810),
    low('chair', 120, 1800),
    ...trail(120, 1830, 120, 1866, 3),
    tall('kiosk-coco', 60, 1944),
    tall('coqueiro', 214, 1956),
    low('table-yellow', 150, 1948),
    ...salvo(2000),
  ],
});
