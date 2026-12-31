import { type Alley, type Hour, type Lesson, type Level, type Place, type Stretch, type Surge, type Thing, type Who, type Wind, flowersOf } from '../game/level';

/**
 * What levels are written with: one short word for each thing, with its size looked up here, so
 * that a level reads as a list of what is where.
 */

/** How much ground a thing takes (half its width and half its depth) and how high a jump has to be over it. */
const SIZE: Readonly<Record<string, readonly [rx: number, ry: number, h: number]>> = {
  // low things, to steer round or to jump
  'castle-big': [14, 4, 9],
  castle: [9, 3, 7],
  chair: [8, 3, 8],
  'chair-green': [8, 3, 8],
  'chair-blue': [8, 3, 8],
  lounger: [18, 4, 8],
  isopor: [8, 3, 8],
  'table-yellow': [18, 4, 10],
  'table-red': [18, 4, 10],
  bucket: [6, 3, 6],
  heap: [11, 3, 5],
  burrow: [6, 2, 3],
  boia: [11, 4, 6],
  canoa: [34, 5, 12],
  cone: [5, 3, 8],
  barrier: [14, 3, 15],
  hydrant: [6, 3, 14],
  'vendor-table': [30, 4, 14],
  'crates-1': [9, 4, 9],
  kite: [36, 1, 9],
  net: [40, 2, 10],
  varal: [34, 2, 18],
  plant: [8, 3, 16],
  'wet-sign': [5, 2, 12],
  'crates-2': [9, 4, 20],
  // tall things, which nothing gets over
  'kiosk-coco': [40, 8, 99],
  'kiosk-bar': [56, 8, 99],
  coqueiro: [4, 3, 99],
  posto: [22, 8, 99],
  'barraca-acai': [28, 7, 99],
  'barraca-milho': [28, 7, 99],
  'barraca-tapioca': [28, 7, 99],
  banca: [31, 8, 99],
  'bus-stop': [38, 8, 99],
  boards: [16, 5, 99],
  'stack-red': [10, 5, 99],
  lamp: [3, 2, 99],
  cart: [18, 6, 99],
  // what walks, rolls and drives
  crab: [7, 4, 6],
  bola: [5, 4, 6],
  orange: [3, 3, 4],
  chicken: [5, 3, 6],
  frescobol: [3, 3, 4],
  bike: [17, 4, 26],
  gush: [26, 5, 9],
  motoboy: [17, 5, 26],
  fusca: [37, 6, 26],
  buggy: [37, 6, 24],
  hatch: [37, 6, 26],
  kombi: [42, 7, 30],
  pickup: [50, 7, 28],
  coach: [88, 9, 60],
  // what the wave throws
  'parasol-loose': [15, 6, 13],
  colchao: [17, 5, 5],
  pedalinho: [20, 7, 12],
  // soft ground, which slows whoever runs through it
  sargaco: [30, 7, 0],
  'sargaco-big': [50, 9, 0],
  lama: [26, 7, 0],
  'lama-big': [44, 9, 0],
  // what is up in the air
  gull: [10, 5, 0],
  bandeirinhas: [60, 3, 0],
};

/** How high what is up in the air is: a hop gets there, and a tap of one only just. */
const FLY = 11;
const GULL_FRAMES = 4;

const size = (sprite: string): readonly [number, number, number] => {
  const s = SIZE[sprite];
  if (!s) throw new Error(`no size for ${sprite}`);
  return s;
};

export const pao = (...at: Array<[number, number]>): Thing[] => at.map(([x, y]) => ({ kind: 'pao', x, y }));

/** Pão de queijo in a line from one place to another, `n` of them. */
export function trail(x0: number, y0: number, x1: number, y1: number, n: number): Thing[] {
  return Array.from({ length: n }, (_, k) => {
    const f = n === 1 ? 0 : k / (n - 1);
    return { kind: 'pao', x: Math.round(x0 + (x1 - x0) * f), y: Math.round(y0 + (y1 - y0) * f) } as const;
  });
}

export function low(sprite: string, x: number, y: number): Thing {
  const [rx, ry, h] = size(sprite);
  return { kind: 'low', sprite, x, y, rx, ry, h };
}

/** Seaweed or mud: it slows whoever runs through it, and a jump goes over it. */
export function soft(sprite: string, x: number, y: number): Thing {
  const [rx, ry] = size(sprite);
  return { kind: 'soft', sprite, x, y, rx, ry };
}

/** Something hung across the way at the height of a jump: bunting. Under it is the way through. */
export function hung(sprite: string, x: number, y: number): Thing {
  const [rx, ry, h] = size(sprite);
  return { kind: 'low', sprite, x, y, rx, ry, h, fly: FLY };
}

export function tall(sprite: string, x: number, y: number): Thing {
  const [rx, ry] = size(sprite);
  return { kind: 'tall', sprite, x, y, rx, ry };
}

export const parasol = (colour: string, x: number, y: number): Thing => ({ kind: 'parasol', sprite: `parasol-${colour}`, x, y });

const COLOUR = { pao: 'wood', freeze: 'blue', push: 'red', life: 'heart' } as const;
export const crate = (x: number, y: number, holds: 'pao' | 'freeze' | 'push' | 'life' = 'pao'): Thing => ({ kind: 'crate', colour: COLOUR[holds], holds, x, y });

export const board = (x: number, y: number): Thing => ({ kind: 'board', x, y });

export const person = (who: Who, doing: string, x: number, y: number): Thing => ({ kind: 'person', who, doing, x, y });

/** How many pictures what walks, rolls or runs across has of itself (tools/art/models.py). What is not here has one. */
const STEPS: Readonly<Record<string, number>> = { crab: 4, chicken: 4, bola: 4, orange: 4, gush: 4 };

/** Something that walks back and forth across the level between two places. */
export function walker(sprite: string, y: number, from: number, to: number, speed: number): Thing {
  const [rx, ry, h] = size(sprite);
  return { kind: 'mover', sprite, x: from, y, from, to, speed, rx, ry, h, frames: STEPS[sprite] ?? 1 };
}

/** The people of the cycle lane: who is on which bicycle, by the colour of its frame. */
const BIKES = ['bike-red', 'bike-teal', 'bike-yellow'] as const;
/** The buggies of the sand, by their paint: one for each way across. */
const BUGGIES = ['buggy-green', 'buggy-orange'] as const;
/** How many pictures whatever drives has: pedals going round, a buggy bouncing on the sand, and for the rest their wheels turning. */
const DRIVING: Readonly<Record<string, number>> = { bike: 4, buggy: 4 };
const WHEELS = 2;

/**
 * Something that drives across and comes round again: to the right with a speed above zero, to
 * the left below it. `ahead` is how far along its lap it starts, so that two in a lane keep apart.
 * A bicycle with no `look` of its own gets a rider by where and how fast it goes, and a buggy its
 * paint by which way it goes.
 */
export function driver(sprite: string, y: number, speed: number, ahead = 0, look?: string): Thing {
  const [rx, ry, h] = size(sprite);
  const from = speed > 0 ? -rx - 10 : 250 + rx;
  const to = speed > 0 ? 250 + rx : -rx - 10;
  const own = sprite === 'bike' ? BIKES[Math.abs(Math.round(y / 16 + speed / 4 + ahead / 30)) % BIKES.length]! : sprite === 'buggy' ? BUGGIES[speed > 0 ? 0 : 1] : sprite;
  return { kind: 'mover', sprite: look ?? own, x: from + Math.sign(speed) * ahead, y, from, to, speed: Math.abs(speed), rx, ry, h, loop: true, frames: DRIVING[sprite] ?? WHEELS };
}

/**
 * A seagull that glides across at the height of a jump and comes round again: to the right with a
 * speed above zero. `ahead` is how far along its lap it starts, for a flock that keeps apart.
 */
export function gull(y: number, speed: number, ahead = 0): Thing {
  const [rx, ry, h] = size('gull');
  const from = speed > 0 ? -rx - 10 : 250 + rx;
  const to = speed > 0 ? 250 + rx : -rx - 10;
  return { kind: 'mover', sprite: 'gull', x: from + Math.sign(speed) * ahead, y, from, to, speed: Math.abs(speed), rx, ry, h, loop: true, frames: GULL_FRAMES, fly: FLY };
}

/** Something the wave throws down the level once he passes `at`. */
export function thrown(sprite: string, x: number, at: number, speed = 128): Thing {
  const [rx, ry, h] = size(sprite);
  return { kind: 'thrown', sprite, x, y: at, speed, rx, ry, h };
}

export const prop = (sprite: string, x: number, y: number, how: { tall?: boolean; flat?: boolean; room?: readonly [number, number]; lamp?: number } = {}): Thing => ({ kind: 'prop', sprite, x, y, ...how });

/** The deck every level ends on: the flag, the lifeguard's post, or whatever stands there instead. */
export const salvo = (finish: number, what = 'posto'): Thing[] => [prop('flag', 24, finish + 50, { tall: true }), prop(what, 204, finish + 60, { tall: true })];

interface Written {
  n: number;
  place: Place;
  hour: Hour;
  /** Where the high ground begins. The strip goes on for a deck's length after it. */
  finish: number;
  wave: number;
  gap?: number;
  teaches: readonly Lesson[];
  ground: ReadonlyArray<readonly [Stretch['ground'], number]>;
  things: readonly Thing[];
  rain?: boolean;
  surges?: readonly Surge[];
  alleys?: readonly Alley[];
  winds?: readonly Wind[];
}

/** A level from what was written: the ground as where each kind begins, and the deck added at the end. */
export function level(w: Written): Level {
  const length = w.finish + 128;
  // The planks begin a step before the line that makes him safe, so that he is seen to reach them.
  const starts = [...w.ground, ['deck', w.finish - 12] as const];
  const ground = starts.map(([kind, from], k) => ({ ground: kind, from, to: starts[k + 1]?.[1] ?? length }));
  const people = w.things.filter((t) => t.kind === 'person').length;
  return {
    n: w.n,
    place: w.place,
    hour: w.hour,
    length,
    finish: w.finish,
    start: { x: 120, y: 160 },
    gap: w.gap ?? 16,
    wave: w.wave,
    flowers: flowersOf(people),
    teaches: w.teaches,
    ground,
    things: w.things,
    ...(w.rain ? { rain: true } : {}),
    ...(w.surges ? { surges: w.surges } : {}),
    ...(w.alleys ? { alleys: w.alleys } : {}),
    ...(w.winds ? { winds: w.winds } : {}),
  };
}
