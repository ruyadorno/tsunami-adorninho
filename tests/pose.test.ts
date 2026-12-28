import { describe, expect, it } from 'vitest';
import { frameOfFollower, frameOfHim } from '../src/game/pose';
import { IDLE, begin, step } from '../src/game/run';
import { LEVEL_1 } from '../src/levels/seafront';

const press = (name: 'left' | 'right' | 'jump') => ({ ...IDLE, [name]: true, pressed: { ...IDLE.pressed, [name]: true } });

describe('his picture', () => {
  it('runs straight with nothing held, and scared with the water close', () => {
    const run = step(begin(LEVEL_1), IDLE);
    expect(frameOfHim(run)).toMatch(/^run-\d$/);
    expect(frameOfHim(run, true)).toMatch(/^panic-\d$/);
  });

  it('leans the way he carves, and harder the faster he goes', () => {
    const run = begin(LEVEL_1);
    for (let i = 0; i < 3; i++) step(run, { ...IDLE, left: true });
    expect(frameOfHim(run)).toMatch(/^run-l-\d$/);
    for (let i = 0; i < 20; i++) step(run, { ...IDLE, left: true });
    expect(frameOfHim(run)).toMatch(/^run-ll-\d$/);
  });

  it('shows the jump, then the flip once Jump is pressed again', () => {
    const run = begin(LEVEL_1);
    step(run, press('jump'));
    expect(frameOfHim(run)).toBe('jump-1');
    for (let i = 0; i < 6; i++) step(run, { ...IDLE, jump: true });
    step(run, press('jump'));
    expect(frameOfHim(run)).toBe('flip-0');
  });

  it('spins to the side pressed twice', () => {
    const run = begin(LEVEL_1);
    step(run, press('right'));
    step(run, IDLE);
    step(run, press('right'));
    expect(frameOfHim(run)).toMatch(/^spin-r-\d$/);
  });
});

describe('the picture of somebody behind him', () => {
  it('does what he did where he did it', () => {
    const ground = { x: 0, y: 0, z: 0, vx: 0, vz: 0, flip: 0, air: false };
    expect(frameOfFollower('banhista', ground, 0, 0)).toBe('banhista-run-2');
    expect(frameOfFollower('turista', { ...ground, air: true, z: 9, vz: 120 }, 0, 0)).toBe('turista-jump-1');
    expect(frameOfFollower('turista', { ...ground, air: true, z: 9, flip: 0.5 }, 0, 0)).toBe('turista-flip-4');
  });
});
