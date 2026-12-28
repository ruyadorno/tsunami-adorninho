/**
 * What a level is made of. A level is a strip of ground 240 pixels wide that he runs down, from
 * the water at its top (y = 0) to the SALVO deck at its bottom. Everything on it has a place
 * (x across, y down the level) and the rules only ever see these, never a picture.
 */
export type Who = 'banhista' | 'turista' | 'menina';

/** Something that only gets points when he touches it. */
export interface Pao {
  kind: 'pao';
  x: number;
  y: number;
}

/** Something low enough to hop: it trips whoever runs into it. `h` is how high a jump has to be over it. */
export interface Low {
  kind: 'low';
  sprite: string;
  x: number;
  y: number;
  rx: number;
  ry: number;
  h: number;
}

/** Something too tall to jump: a kiosk, a palm. It stays standing when the water gets to it. */
export interface Tall {
  kind: 'tall';
  sprite: string;
  x: number;
  y: number;
  rx: number;
  ry: number;
}

/** A parasol: its pole trips him on the ground, its canopy throws him up when he comes down on it. */
export interface Parasol {
  kind: 'parasol';
  sprite: string;
  x: number;
  y: number;
}

/** A crate: a wall on the ground, and broken open by whoever lands on it. */
export interface Crate {
  kind: 'crate';
  colour: 'wood' | 'blue';
  holds: 'pao' | 'freeze';
  x: number;
  y: number;
}

/** Somebody who has not noticed the wave. Passed close, they join the line. */
export interface Person {
  kind: 'person';
  who: Who;
  doing: 'sleep' | 'selfie' | 'idle';
  x: number;
  y: number;
}

/** Something that walks from side to side: it trips him, unless he is in the air or in a spin. */
export interface Mover {
  kind: 'mover';
  sprite: string;
  x: number;
  y: number;
  from: number;
  to: number;
  speed: number;
  rx: number;
  ry: number;
  h: number;
}

/** Something to look at and nothing else. */
export interface Prop {
  kind: 'prop';
  sprite: string;
  x: number;
  y: number;
  /** True when it stands tall enough to stay in view once the water has gone by. */
  tall?: boolean;
}

export type Thing = Pao | Low | Tall | Parasol | Crate | Person | Mover | Prop;

export type Place = 'seafront' | 'street' | 'village' | 'lighthouse';
export type Hour = 'morning' | 'midday' | 'afternoon' | 'sunset' | 'night';

export interface Level {
  n: number;
  place: Place;
  hour: Hour;
  /** How long the strip is. */
  length: number;
  /** Where the high ground begins: past this line he is safe. */
  finish: number;
  start: { x: number; y: number };
  /** How far behind the wave starts, in metres. */
  gap: number;
  /** How fast the wave comes, in pixels a second. He runs at `RUN.speed`. */
  wave: number;
  /** How many people each hibiscus asks for: one, two and three of them. */
  flowers: readonly [number, number, number];
  things: readonly Thing[];
}

export const peopleIn = (level: Level): number => level.things.filter((t) => t.kind === 'person').length;

/** The hibiscus a finished level gives for the people brought to its end. */
export function flowersFor(level: Level, people: number): number {
  return level.flowers.filter((need) => people >= need).length;
}
