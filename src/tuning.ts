/**
 * Every speed, height and timing window of the game. Distances are game pixels, times are
 * seconds, and speeds are pixels a second, unless a line says otherwise.
 */

/**
 * How much further than it looks a button hears a thumb, in design pixels of the frame (1080
 * wide): above the row, beside it and under it.
 */
export const TOUCH = { reach: { up: 20, side: 60, down: 60 } } as const;

/**
 * The browser lets the sound start only once the first press is over, so the sound of that press
 * is kept and played when it does. `keep` is how old it may be by then, in milliseconds.
 * `patience` is how long after a press asked for it the sound may still be starting.
 */
export const SOUND = { keep: 500, patience: 1500 } as const;

/** The rules run at this many steps a second, whatever the screen does. */
export const STEP = 1 / 60;

/** The run itself: he never stops and never turns back. */
export const RUN = {
  /** Down the level, toward the viewer. */
  speed: 60,
  /** Where his feet are in the view, from its top: the wave has the room above, the way ahead the room below. */
  feet: 124,
  /** How near the sides of the view he may go. */
  edge: 10,
  /** His own size on the ground: half his width and half his depth. */
  body: { rx: 5, ry: 3 },
} as const;

/** CARVE: a side button held. He leans in and keeps a little of the turn after letting go. */
export const CARVE = {
  max: 100,
  accel: 720,
  /** How fast a turn dies once the button is let go. */
  brake: 560,
  /** In the air a turn can only be nudged. */
  air: 0.45,
  /** The sideways speeds at which he leans, and leans hard, for the five steering pictures. */
  lean: [22, 66],
} as const;

/** HOP and the high jump: a press of Jump, and how long it is held. */
export const HOP = {
  up: 165,
  gravity: 560,
  /** Letting go while still rising cuts the jump down to this speed: a tap still clears a sandcastle, with little to spare. */
  cut: 125,
  /** A press this long before landing still jumps as he lands. */
  buffer: 0.1,
} as const;

/** FLIP: Jump again in the air. Higher, further, and it pays if he lands on clear ground. */
export const FLIP = {
  up: 168,
  /** He has to be at least this high for the second press to count. */
  from: 3,
  pays: 500,
} as const;

/** SPIN: the same side pressed twice. A fast sidestep that cannot be steered. */
export const SPIN = {
  /** The second press has to come this soon after the first. */
  window: 0.26,
  speed: 196,
  time: 0.3,
  /** The beat after it in which he finds his feet. */
  recover: 0.1,
  /** What a moving thing pays when a spin lets it through. */
  dodge: 100,
} as const;

/** LONG LEAP: Jump during a spin, or just after it. */
export const LEAP = {
  /** How long after the spin ends the press still counts. */
  grace: 0.12,
  up: 150,
  side: 205,
  pays: 150,
} as const;

/** A parasol under a falling Adorninho throws him back up. */
export const BOUNCE = { up: 236, reach: 17, pays: 200 } as const;

/**
 * What happens when he runs into something. He all but stops, and the wave does not: a stumble
 * costs about seven and a half metres of the twenty he can have, and running wins hardly any of
 * it back (see `WAVE`). Two he can afford. The third is one too many.
 */
export const STUMBLE = {
  time: 0.6,
  /** The share of his speed he keeps while he stumbles. */
  slow: 0.15,
  /** After one, nothing else can trip him for this long. */
  mercy: 1.1,
} as const;

/**
 * The wave. Its front is a line across the level that comes down it after him, at each level's
 * own pace: a breath slower than he runs, so that the ground a stumble loses stays lost unless a
 * crate wins it back.
 */
export const WAVE = {
  /** Pixels to a metre, for the WAVE display. */
  metre: 4,
  /** It never lets him get further ahead than this, in metres. */
  far: 20,
  /** How fast it comes when it is falling behind. */
  catchUp: 96,
  /** A frozen wave stands still for this long. */
  frozen: 3,
  /** Where the front of the water is in its picture, from the picture's top. */
  front: 80,
  /** It breaks when he is this far from the deck: from there on it can reach nobody. */
  breaks: 150,
  /** What is left of it stops this far short of the finish, */
  short: 26,
  /** and gets there slower and slower: the share of what is left to go that it covers in a second. */
  spent: 1.1,
} as const;

/** A surge: for a while the wave comes faster than he runs. When it is over the water draws back what it took. */
export const SURGE = {
  speed: 84,
  /** How long before it the alarm goes. */
  warn: 1,
  /** How fast it gives the ground back. */
  back: 18,
} as const;

/** People the water has taken ride it for a moment, then the current carries them off to a side of the view. */
export const AFLOAT = {
  /** How long they bob behind the foam before they go. */
  rest: 0.7,
  /** How fast they go, and how much faster once the wave has broken. */
  drift: 70,
  hurry: 2,
  /** Past the side of the view by this much, they are gone. */
  out: 24,
} as const;

/** Wet ground: the share of his grip that is left, so turns start late and end late. */
export const WET = { grip: 0.42 } as const;

/** Soft ground (seaweed, mud): the share of his speed he keeps while he is in it. In the air it is nothing to him. */
export const SOFT = { slow: 0.65 } as const;

/**
 * Wind pushes him sideways at each stretch's own speed, and this much harder while he is in the
 * air. It comes in gusts: it blows for so long, then drops for so long, from the moment he runs into it.
 */
export const WIND = { air: 1.6, blow: 1.1, lull: 1 } as const;

/** The breakwater in a red crate throws the wave back this many metres. */
export const PUSH = { metres: 9 } as const;

/** The surfboard: for a while the wave carries him, nothing trips him, and it sets him down ahead of it. */
export const SURF = {
  time: 4.5,
  speed: 92,
  /** How far ahead of the foam he rides, in pixels. */
  heels: 10,
  /** The gap it leaves him with, in metres. */
  after: 13,
} as const;

/** The lifeguard's whistle wakes everybody this far up and down the level from him. */
export const WHISTLE = { reach: 130 } as const;

/** Between houses he keeps this far from the walls. */
export const ALLEY = { edge: 7, shove: 210 } as const;

/** With Caramelo in the line, pão de queijo this far from him is fetched. */
export const FETCH = { reach: 17 } as const;

/** The line of people behind him: two abreast, row after row. */
export const LINE = {
  /** Each row follows the one in front this far behind in time. */
  spacing: 0.32,
  /** With the water close they close up, to no less than this between rows, in seconds. */
  tight: 0.11,
  /** The room the last row keeps from the foam while it can, in pixels. */
  heels: 6,
  /** How far to each side of his path the two of a row run. */
  aside: 8,
  /** How near he has to pass to wake somebody: across and along. */
  reach: { rx: 28, ry: 12 },
} as const;

/** Points. */
export const PAYS = {
  pao: 20,
  crate: 200,
  /** Tricks this close together chain: the second pays double, the third triple. */
  chain: 2,
  chainMost: 5,
  /** At the end of a level. */
  person: 500,
  metre: 50,
  life: 1000,
} as const;

export const LIVES = 3;

/** A sticker just earned stays on the screen this long, in seconds. */
export const STICKER = { toast: 2.4 } as const;

/** The story's pages, in seconds: how fast the words are written (letters a second), how long a new page ignores a press, and how long a picture of the ending stays up before a press can turn it. */
export const STORY = { letters: 38, guard: 0.3, hold: 1.8 } as const;
