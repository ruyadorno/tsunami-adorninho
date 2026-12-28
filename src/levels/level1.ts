import type { Level, Thing } from '../game/level';

const pao = (...at: Array<[number, number]>): Thing[] => at.map(([x, y]) => ({ kind: 'pao', x, y }));

/**
 * Level 1, to the seafront in the morning. Five screens of beach and then the promenade with its
 * kiosk. It asks for a carve, a hop and two people woken, and has one of everything else to try a
 * trick on: two parasols to bounce off, a row of crates to land on, two crabs to spin through.
 */
export const LEVEL_1: Level = {
  n: 1,
  place: 'seafront',
  hour: 'morning',
  length: 1440,
  finish: 1312,
  start: { x: 120, y: 160 },
  gap: 16,
  wave: 54,
  flowers: [0, 1, 2],
  teaches: ['steer', 'hop'],
  ground: [
    { ground: 'sand', from: 0, to: 1190 },
    { ground: 'promenade', from: 1190, to: 1300 },
    { ground: 'deck', from: 1300, to: 1440 },
  ],
  things: [
    ...pao([120, 214], [120, 232], [120, 250], [116, 268], [108, 284]),
    { kind: 'parasol', sprite: 'parasol-red', x: 60, y: 350 },
    { kind: 'person', who: 'banhista', doing: 'sleep', x: 172, y: 376 },
    ...pao([160, 470], [172, 488], [176, 508], [170, 528]),
    { kind: 'low', sprite: 'castle-big', x: 118, y: 520, rx: 14, ry: 4, h: 9 },
    { kind: 'parasol', sprite: 'parasol-blue', x: 52, y: 660 },
    { kind: 'parasol', sprite: 'parasol-yellow', x: 192, y: 664 },
    { kind: 'low', sprite: 'chair-green', x: 30, y: 676, rx: 8, ry: 3, h: 8 },
    ...pao([122, 610], [122, 628], [122, 646], [122, 664], [122, 682]),
    { kind: 'person', who: 'turista', doing: 'selfie', x: 52, y: 800 },
    { kind: 'crate', colour: 'wood', holds: 'pao', x: 160, y: 900 },
    { kind: 'crate', colour: 'wood', holds: 'pao', x: 184, y: 904 },
    { kind: 'mover', sprite: 'crab', x: 70, y: 980, from: 56, to: 150, speed: 26, rx: 7, ry: 4, h: 6 },
    { kind: 'mover', sprite: 'crab', x: 150, y: 992, from: 96, to: 190, speed: 30, rx: 7, ry: 4, h: 6 },
    { kind: 'low', sprite: 'lounger', x: 42, y: 1040, rx: 18, ry: 4, h: 8 },
    { kind: 'low', sprite: 'isopor', x: 84, y: 1044, rx: 8, ry: 3, h: 8 },
    ...pao([150, 1060], [150, 1078], [150, 1096], [146, 1114]),
    { kind: 'crate', colour: 'blue', holds: 'freeze', x: 30, y: 1130 },
    { kind: 'tall', sprite: 'kiosk-coco', x: 56, y: 1262, rx: 40, ry: 8 },
    { kind: 'low', sprite: 'table-yellow', x: 150, y: 1270, rx: 14, ry: 4, h: 10 },
    { kind: 'tall', sprite: 'coqueiro', x: 208, y: 1280, rx: 4, ry: 3 },
    { kind: 'prop', sprite: 'flag', x: 24, y: 1362, tall: true },
    { kind: 'prop', sprite: 'posto', x: 204, y: 1372, tall: true },
  ],
};
