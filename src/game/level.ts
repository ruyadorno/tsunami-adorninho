/**
 * What a level is made of. A level is a strip of ground 240 pixels wide that he runs down, from
 * the water at its top (y = 0) to the SALVO deck at its bottom. Everything on it has a place
 * (x across, y down the level) and the rules only ever see these, never a picture.
 */
export const WHO = ['banhista', 'turista', 'menina', 'salvavidas', 'vendedor', 'vovo', 'pescador', 'surfista'] as const;
/** Who can be woken. The lifeguard's whistle wakes everybody near, and the picolé vendor pays double at the end. */
export type Who = (typeof WHO)[number] | 'caramelo';

/** Something that only gets points when he touches it. */
export interface Pao {
  kind: 'pao';
  x: number;
  y: number;
}

/** Something low enough to jump: it trips whoever runs into it. `h` is how high a jump has to be over it. */
export interface Low {
  kind: 'low';
  sprite: string;
  x: number;
  y: number;
  rx: number;
  ry: number;
  h: number;
  /**
   * How high it hangs, when it hangs: bunting across the fair. Whoever runs under it is not
   * touched, and whoever is at least this high in the air when he gets to it is tripped.
   */
  fly?: number;
}

/**
 * Something soft underfoot: seaweed the tide left on the sand, mud in a street. It trips nobody.
 * Whoever runs through it is slowed for as long as he is in it, and whoever is in the air over it is not.
 */
export interface Soft {
  kind: 'soft';
  sprite: string;
  x: number;
  y: number;
  rx: number;
  ry: number;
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

/**
 * A crate: a wall on the ground, and broken open by whoever lands on it. Wood holds pão de
 * queijo, blue the picolé that freezes the wave, red the breakwater that throws it back, and the
 * one with a heart on it a life.
 */
export interface Crate {
  kind: 'crate';
  colour: 'wood' | 'blue' | 'red' | 'heart';
  holds: 'pao' | 'freeze' | 'push' | 'life';
  x: number;
  y: number;
}

/** A surfboard lying on the ground: whoever runs over it rides the wave for a while. */
export interface Board {
  kind: 'board';
  x: number;
  y: number;
}

/** Somebody who has not noticed the wave. Passed close, they join the line. `doing` names the picture they are found in. */
export interface Person {
  kind: 'person';
  who: Who;
  doing: string;
  x: number;
  y: number;
}

/**
 * Something that goes from side to side: it trips him, unless he is above it or in a spin.
 * A walker turns back at each end; with `loop` it drives one way and comes round again.
 */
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
  loop?: boolean;
  /** How many pictures its walk has, when it has more than one. */
  frames?: number;
  /** How high it flies, when it flies: a seagull. It is nothing to whoever is on the ground, and trips whoever is at least this high. */
  fly?: number;
}

/**
 * Something the wave throws ahead of itself: it leaves the foam when he passes `at` and slides
 * down the level faster than he runs, in a straight line.
 */
export interface Thrown {
  kind: 'thrown';
  sprite: string;
  x: number;
  /** Where he is when it is thrown. This is its `y` for everything that asks where a thing is. */
  y: number;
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
  /** True when it lies flat: everybody is drawn over it. */
  flat?: boolean;
  /**
   * The room a building takes, as how wide and how tall its picture is. A building has a picture
   * of its own, named as it is, and another of what shines in it (`-lights`), which the night leaves alone.
   */
  room?: readonly [wide: number, up: number];
  /** How far under the top of a building its lamp is, when it is a lighthouse: the beam of the night goes out from there. */
  lamp?: number;
}

export type Thing = Pao | Low | Soft | Tall | Parasol | Crate | Board | Person | Mover | Thrown | Prop;

export type Place = 'seafront' | 'street' | 'village' | 'lighthouse';
export type Hour = 'morning' | 'midday' | 'afternoon' | 'sunset' | 'dusk' | 'night' | 'dawn';
/** What is underfoot. Only the painter of the level's picture needs to know. */
export type Ground = 'sand' | 'promenade' | 'cyclelane' | 'road' | 'market' | 'pier' | 'cobble' | 'stairs' | 'grass' | 'deck';

export interface Stretch {
  ground: Ground;
  from: number;
  to: number;
}

/** The wave comes faster for a while once he passes `at`, and says so a moment before. */
export interface Surge {
  at: number;
  /** Seconds. */
  long: number;
}

/** A stretch of the level the wind blows across, in gusts: each pushes him to one side, to the right above zero, in pixels a second. */
export interface Wind {
  from: number;
  to: number;
  push: number;
}

/**
 * A stretch between houses: he can only be in one of its ways, each a gap from `left` to `right`.
 * Whoever arrives in front of a wall is turned into the nearest way, and trips.
 */
export interface Alley {
  from: number;
  to: number;
  ways: ReadonlyArray<readonly [left: number, right: number]>;
  /** True for the walled garden of the lighthouse: no houses stand on what is not a way, the tower does. */
  garden?: boolean;
}

/** What a level teaches on its start card. */
export type Lesson = 'steer' | 'hop' | 'crate' | 'bounce' | 'spin' | 'flip' | 'leap' | 'surge' | 'wet' | 'board' | 'alley' | 'weed' | 'mud' | 'gull' | 'flags' | 'wind' | 'fast';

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
  ground: readonly Stretch[];
  /** In the rain the ground is wet everywhere: turns go wide. */
  rain?: boolean;
  surges?: readonly Surge[];
  alleys?: readonly Alley[];
  winds?: readonly Wind[];
  /** What its start card shows as new, at most three. */
  teaches: readonly Lesson[];
}

export const peopleIn = (level: Level): number => level.things.filter((t) => t.kind === 'person').length;

/** The hibiscus a finished level gives for the people brought to its end. */
export function flowersFor(level: Level, people: number): number {
  return level.flowers.filter((need) => people >= need).length;
}

/** What each hibiscus of a level with this many people asks for: getting there, half of them, all of them. */
export function flowersOf(people: number): [number, number, number] {
  return [0, Math.max(1, Math.ceil(people / 2)), people];
}

/** A house beside an alley: what it covers of the strip, and which of the wall colours it has. */
export interface House {
  x: number;
  y: number;
  w: number;
  h: number;
  k: number;
}

/**
 * The houses of a level: whatever of an alley is not a way is built on, a house every sixty
 * pixels or so. The painter and the scene both ask here, so that a wall is where the rules say.
 */
export function housesOf(level: Level): House[] {
  const houses: House[] = [];
  (level.alleys ?? []).forEach((alley, a) => {
    if (alley.garden) return;
    const walls: Array<[number, number]> = [];
    let x = 0;
    for (const [left, right] of alley.ways) {
      if (left > x) walls.push([x, left]);
      x = right;
    }
    if (x < 240) walls.push([x, 240]);
    walls.forEach(([x0, x1], side) => {
      const deep = alley.to - alley.from;
      const n = Math.max(1, Math.round(deep / 64));
      for (let i = 0; i < n; i++) {
        const y0 = alley.from + Math.round((deep * i) / n);
        const y1 = alley.from + Math.round((deep * (i + 1)) / n);
        houses.push({ x: x0, y: y0, w: x1 - x0, h: y1 - y0, k: a * 5 + side * 3 + i });
      }
    });
  });
  return houses;
}
