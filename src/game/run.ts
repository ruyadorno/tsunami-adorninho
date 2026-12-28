import { BOUNCE, CARVE, FLIP, HOP, LEAP, LINE, PAYS, RUN, SPIN, STEP, STUMBLE, WAVE } from '../tuning';
import { VIEW } from '../config';
import type { Level, Thing } from './level';

/**
 * The rules of a run, with no picture in them: where he is, what he is doing, where the wave is,
 * who is behind him and what it has all paid. `step` moves it one sixtieth of a second on.
 */

/** What the three buttons are doing in one step. */
export interface Buttons {
  left: boolean;
  right: boolean;
  jump: boolean;
  /** True in the step a button went down. */
  pressed: { left: boolean; right: boolean; jump: boolean };
}

export const IDLE: Buttons = { left: false, right: false, jump: false, pressed: { left: false, right: false, jump: false } };

export type Mode = 'run' | 'air' | 'spin' | 'recover' | 'stumble' | 'caught' | 'safe';

/** Where he was at one step, which is where somebody behind him will be. */
export interface Trace {
  x: number;
  y: number;
  z: number;
  vx: number;
  vz: number;
  flip: number;
  air: boolean;
}

export type Happening =
  | { what: 'hop' | 'land' | 'spin' | 'leap' | 'flip-start' | 'stumble' | 'freeze' | 'caught' | 'safe' }
  | { what: 'trick'; trick: 'flip' | 'leap' | 'bounce' | 'dodge' | 'crate'; points: number; chain: number; x: number; y: number }
  | { what: 'pao'; thing: number; points: number }
  | { what: 'crate'; thing: number }
  | { what: 'wake'; thing: number; side: -1 | 1 }
  | { what: 'lost'; who: number; x: number; y: number };

export interface Run {
  level: Level;
  t: number;
  mode: Mode;
  x: number;
  y: number;
  /** How high he is off the ground. */
  z: number;
  vx: number;
  vz: number;
  /** Which way the spin or the leap goes. */
  side: -1 | 1;
  /** How long the mode he is in has left, where it has an end. */
  left: number;
  /** 0 with no flip on, else how far through the flip he is, up to 1. */
  flip: number;
  flipFor: number;
  leaping: boolean;
  /** True for a plain hop, which letting go of Jump cuts short. */
  short: boolean;
  /** Time since the spin ended, for a leap pressed a moment late. */
  sinceSpin: number;
  /** A jump pressed just before landing waits this long for the ground. */
  wantJump: number;
  /** When each side was last pressed, for the second press that makes a spin. */
  lastPress: { left: number; right: number };
  /** Until when nothing can trip him again. */
  mercy: number;
  waveY: number;
  frozen: number;
  /** Things that are gone: pão taken, crates opened, people woken. By index in `level.things`. */
  gone: boolean[];
  /** Where each moving thing is now, by index. */
  moverX: number[];
  /** What has paid its trick and will not pay it twice: a mover a spin went through, a parasol he bounced off. */
  dodged: boolean[];
  /** Who is behind him, first to last, by index in `level.things`. */
  line: number[];
  trace: Trace[];
  score: number;
  /** What tricks alone have paid. */
  tricks: number;
  chain: number;
  chainUntil: number;
  happened: Happening[];
}

export function begin(level: Level, score = 0): Run {
  const things = level.things;
  return {
    level,
    t: 0,
    mode: 'run',
    x: level.start.x,
    y: level.start.y,
    z: 0,
    vx: 0,
    vz: 0,
    side: 1,
    left: 0,
    flip: 0,
    flipFor: 1,
    leaping: false,
    short: false,
    sinceSpin: 9,
    wantJump: 0,
    lastPress: { left: -9, right: -9 },
    mercy: 0,
    waveY: level.start.y - level.gap * WAVE.metre,
    frozen: 0,
    gone: things.map(() => false),
    moverX: things.map((t) => (t.kind === 'mover' ? t.x : 0)),
    dodged: things.map(() => false),
    line: [],
    trace: [],
    score,
    tricks: 0,
    chain: 0,
    chainUntil: 0,
    happened: [],
  };
}

/** The gap to the water in metres, as the WAVE display shows it. */
export const gapOf = (run: Run): number => Math.max(0, (run.y - run.waveY) / WAVE.metre);

/** What everything he collects is multiplied by: one, and one more for each person behind him. */
export const multiplier = (run: Run): number => 1 + run.line.length;

/** Where the person in place `k` of the line is: where he was `k + 1` spacings ago. */
export function follower(run: Run, k: number): Trace {
  const back = Math.round(((k + 1) * LINE.spacing) / STEP);
  const i = Math.max(0, run.trace.length - 1 - back);
  return run.trace[i] ?? { x: run.x, y: run.y, z: 0, vx: 0, vz: 0, flip: 0, air: false };
}

const over = (t: { x: number; y: number }, rx: number, ry: number, x: number, y: number): boolean => {
  const dx = (x - t.x) / (rx + RUN.body.rx);
  const dy = (y - t.y) / (ry + RUN.body.ry);
  return dx * dx + dy * dy < 1;
};

function pay(run: Run, points: number): number {
  const got = points * multiplier(run);
  run.score += got;
  return got;
}

/** A trick pays more when it follows another closely. */
function trick(run: Run, name: 'flip' | 'leap' | 'bounce' | 'dodge' | 'crate', points: number): void {
  run.chain = run.t <= run.chainUntil ? Math.min(PAYS.chainMost, run.chain + 1) : 1;
  run.chainUntil = run.t + PAYS.chain;
  const got = pay(run, points * run.chain);
  run.tricks += got;
  run.happened.push({ what: 'trick', trick: name, points: got, chain: run.chain, x: run.x, y: run.y });
}

function stumble(run: Run, push = 0): void {
  if (run.t < run.mercy) return;
  run.mode = 'stumble';
  run.left = STUMBLE.time;
  run.mercy = run.t + STUMBLE.mercy;
  run.vx = push;
  run.vz = 0;
  run.z = 0;
  run.flip = 0;
  run.leaping = false;
  run.chain = 0;
  run.chainUntil = 0;
  run.happened.push({ what: 'stumble' });
}

function jump(run: Run, up: number, short = false): void {
  run.mode = 'air';
  run.short = short;
  run.vz = up;
  run.z = Math.max(run.z, 0.01);
  run.wantJump = 0;
}

function open(run: Run, i: number, t: Extract<Thing, { kind: 'crate' }>): void {
  run.gone[i] = true;
  run.happened.push({ what: 'crate', thing: i });
  trick(run, 'crate', PAYS.crate);
  if (t.holds === 'freeze') {
    run.frozen = WAVE.frozen;
    run.happened.push({ what: 'freeze' });
  }
}

/** One step of his own moves: the buttons, then where they take him. */
function move(run: Run, b: Buttons): void {
  const dt = STEP;
  run.sinceSpin += dt;
  run.wantJump = b.pressed.jump ? HOP.buffer : Math.max(0, run.wantJump - dt);
  let forward: number = RUN.speed;

  // A side pressed twice is a spin. The first press has already begun a carve, so nothing waited for the second.
  for (const [name, side] of [['left', -1], ['right', 1]] as const) {
    if (!b.pressed[name]) continue;
    const again = run.t - run.lastPress[name] <= SPIN.window;
    run.lastPress[name] = run.t;
    if (again && run.mode === 'run') {
      run.mode = 'spin';
      run.side = side;
      run.left = SPIN.time;
      run.lastPress[name] = -9;
      run.happened.push({ what: 'spin' });
    }
  }

  const steer = (b.right ? 1 : 0) - (b.left ? 1 : 0);
  const carve = (share: number): void => {
    if (steer !== 0) run.vx = Math.max(-CARVE.max, Math.min(CARVE.max, run.vx + steer * CARVE.accel * share * dt));
    else run.vx -= Math.sign(run.vx) * Math.min(Math.abs(run.vx), CARVE.brake * share * dt);
  };

  if (run.mode === 'run') {
    carve(1);
    if (run.wantJump > 0) {
      const late = run.sinceSpin <= LEAP.grace;
      if (late) leap(run);
      else {
        jump(run, HOP.up, true);
        run.happened.push({ what: 'hop' });
      }
    }
  } else if (run.mode === 'spin') {
    run.vx = run.side * SPIN.speed;
    run.left -= dt;
    if (b.pressed.jump) leap(run);
    else if (run.left <= 0) {
      run.mode = 'recover';
      run.left = SPIN.recover;
      run.sinceSpin = 0;
      run.vx = 0;
    }
  } else if (run.mode === 'recover') {
    run.vx = 0;
    run.left -= dt;
    if (b.pressed.jump) leap(run);
    else if (run.left <= 0) run.mode = 'run';
  } else if (run.mode === 'air') {
    if (run.leaping) run.vx = run.side * LEAP.side;
    else carve(CARVE.air);
    if (b.pressed.jump && run.flip === 0 && run.z >= FLIP.from) {
      // The flip turns once over the time the new jump will take to come down.
      run.vz = FLIP.up;
      run.short = false;
      run.flipFor = (FLIP.up + Math.sqrt(FLIP.up * FLIP.up + 2 * HOP.gravity * run.z)) / HOP.gravity;
      run.flip = 0.0001;
      run.wantJump = 0;
      run.happened.push({ what: 'flip-start' });
    }
    // A hop let go early is a short one. A flip, a leap and a bounce go all the way.
    if (run.short && !b.jump && run.vz > HOP.cut) run.vz = HOP.cut;
    run.vz -= HOP.gravity * dt;
    run.z += run.vz * dt;
    if (run.flip > 0) run.flip = Math.min(1, run.flip + dt / run.flipFor);
  } else if (run.mode === 'stumble') {
    forward = RUN.speed * STUMBLE.slow;
    run.vx *= 0.9;
    run.left -= dt;
    if (run.left <= 0) run.mode = 'run';
  }

  run.x = Math.max(RUN.edge, Math.min(VIEW - RUN.edge, run.x + run.vx * dt));
  if (run.x === RUN.edge || run.x === VIEW - RUN.edge) run.vx = run.mode === 'spin' || run.leaping ? run.vx : 0;
  run.y += forward * dt;
}

function leap(run: Run): void {
  jump(run, LEAP.up);
  run.leaping = true;
  run.vx = run.side * LEAP.side;
  run.happened.push({ what: 'leap' });
}

/** What he has come down on, if anything, and what that does. */
function land(run: Run): void {
  const things = run.level.things;
  const flipped = run.flip > 0;
  const leapt = run.leaping;
  run.z = 0;
  run.vz = 0;
  run.flip = 0;
  run.leaping = false;
  run.mode = 'run';
  run.happened.push({ what: 'land' });
  for (let i = 0; i < things.length; i++) {
    const t = things[i]!;
    if (run.gone[i]) continue;
    if (t.kind === 'crate' && over(t, 10, 8, run.x, run.y)) open(run, i, t);
    else if (t.kind === 'low' && over(t, t.rx, t.ry, run.x, run.y)) return stumble(run);
    else if (t.kind === 'tall' && over(t, t.rx, t.ry, run.x, run.y)) return stumble(run);
    else if (t.kind === 'mover' && over({ x: run.moverX[i]!, y: t.y }, t.rx, t.ry, run.x, run.y)) return stumble(run);
  }
  if (flipped) trick(run, 'flip', FLIP.pays);
  if (leapt) trick(run, 'leap', LEAP.pays);
  if (leapt) run.vx = run.side * CARVE.max * 0.5;
}

/** One step of everything he can touch. */
function touch(run: Run): void {
  const things = run.level.things;
  const onGround = run.mode === 'run' || run.mode === 'spin' || run.mode === 'recover' || run.mode === 'stumble';
  for (let i = 0; i < things.length; i++) {
    const t = things[i]!;
    if (t.kind === 'mover') {
      // Movers walk whether he is near or not, back and forth between their two ends.
      const span = t.to - t.from;
      const phase = ((run.t * t.speed) / span) % 2;
      run.moverX[i] = t.from + span * (phase < 1 ? phase : 2 - phase);
    }
    if (run.gone[i] || Math.abs(t.y - run.y) > 40) continue;
    switch (t.kind) {
      case 'pao':
        if (over(t, 6, 6, run.x, run.y)) {
          run.gone[i] = true;
          run.happened.push({ what: 'pao', thing: i, points: pay(run, PAYS.pao) });
        }
        break;
      case 'person':
        if (run.mode !== 'stumble' && over(t, LINE.reach.rx, LINE.reach.ry, run.x, run.y)) {
          run.gone[i] = true;
          run.line.push(i);
          run.happened.push({ what: 'wake', thing: i, side: t.x < run.x ? -1 : 1 });
        }
        break;
      case 'low':
        if (run.z < t.h && over(t, t.rx, t.ry, run.x, run.y)) stumble(run, Math.sign(run.x - t.x) * 30);
        break;
      case 'tall':
        // Too tall to get over and too solid to get through: he is turned aside as well as tripped.
        if (over(t, t.rx, t.ry, run.x, run.y)) {
          stumble(run);
          run.x += (run.x < t.x ? -1 : 1) * 150 * STEP;
        }
        break;
      case 'crate':
        if (onGround && over(t, 10, 8, run.x, run.y)) stumble(run, Math.sign(run.x - t.x) * 40);
        break;
      case 'parasol':
        // One parasol throws him up once: at the top of that bounce he is still over its far edge.
        if (run.mode === 'air' && run.vz < 0 && !run.dodged[i] && over(t, BOUNCE.reach, BOUNCE.reach * 0.6, run.x, run.y)) {
          run.dodged[i] = true;
          run.vz = BOUNCE.up;
          run.short = false;
          run.flip = 0;
          trick(run, 'bounce', BOUNCE.pays);
        } else if (onGround && over(t, 3, 2, run.x, run.y)) stumble(run, Math.sign(run.x - t.x) * 50);
        break;
      case 'mover': {
        const at = { x: run.moverX[i]!, y: t.y };
        if (!over(at, t.rx, t.ry, run.x, run.y)) break;
        if (run.mode === 'spin') {
          if (!run.dodged[i]) {
            run.dodged[i] = true;
            trick(run, 'dodge', SPIN.dodge);
          }
        } else if (run.z < t.h) stumble(run);
        break;
      }
      default:
        break;
    }
  }
}

/** One step of the wave, and of whoever it reaches. */
function chase(run: Run): void {
  const dt = STEP;
  if (run.frozen > 0) run.frozen = Math.max(0, run.frozen - dt);
  else {
    const far = gapOf(run) > WAVE.far;
    run.waveY += (far ? WAVE.catchUp : run.level.wave) * dt;
  }
  // It takes the last of the line first: they float off, and what he collects is worth less.
  while (run.line.length > 0) {
    const last = follower(run, run.line.length - 1);
    if (last.y > run.waveY) break;
    const who = run.line.pop()!;
    run.happened.push({ what: 'lost', who, x: last.x, y: last.y });
  }
  if (run.waveY >= run.y) {
    run.mode = 'caught';
    run.happened.push({ what: 'caught' });
  }
}

/** Moves the run on by one step. What happened in it is in `run.happened` until the next step. */
export function step(run: Run, buttons: Buttons): Run {
  run.happened = [];
  if (run.mode === 'caught' || run.mode === 'safe') return run;
  run.t += STEP;
  const wasAir = run.mode === 'air';
  move(run, buttons);
  if (wasAir && run.mode === 'air' && run.z <= 0) land(run);
  touch(run);
  run.trace.push({ x: run.x, y: run.y, z: run.z, vx: run.vx, vz: run.vz, flip: run.flip, air: run.mode === 'air' });
  if (run.y >= run.level.finish && run.mode !== 'air') {
    run.mode = 'safe';
    run.happened.push({ what: 'safe' });
    return run;
  }
  chase(run);
  return run;
}

/** What the end of a level pays, line by line. Tricks were paid as they were done and are only shown. */
export function tally(run: Run, lives: number): { people: number; wave: number; tricks: number; lives: number; total: number } {
  const people = run.line.length * PAYS.person;
  const wave = Math.floor(gapOf(run)) * PAYS.metre;
  const forLives = lives * PAYS.life;
  return { people, wave, tricks: run.tricks, lives: forLives, total: people + wave + forLives };
}
