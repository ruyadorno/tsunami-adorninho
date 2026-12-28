import { CARVE, SPIN } from '../tuning';
import type { Who } from './level';
import type { Run, Trace } from './run';

/**
 * Which picture shows what he is doing. The pictures are named as `tools/art/td_anims.py` names
 * them: a move, a dash and a frame number.
 */

/** How many times a second the running pictures change: eight of them make two strides. */
const STRIDE = 14;

const upTo = (n: number, share: number): number => Math.max(0, Math.min(n - 1, Math.floor(share * n)));

/** The six pictures of a jump, by how fast he is going up or coming down. */
function ofJump(vz: number): number {
  if (vz > 90) return 1;
  if (vz > 30) return 2;
  if (vz > -30) return 3;
  if (vz > -90) return 4;
  return 5;
}

/** The five pictures of the run, from hard left to hard right, by how fast he is going sideways. */
function ofCarve(vx: number): string {
  const [some, hard] = CARVE.lean;
  const lean = Math.abs(vx);
  if (lean < some) return 'run';
  const side = vx < 0 ? 'l' : 'r';
  return lean < hard ? `run-${side}` : `run-${side}${side}`;
}

/** His picture in a run. `scared` is for the water at his heels. */
export function frameOfHim(run: Run, scared = false): string {
  const stride = Math.floor(run.t * STRIDE) % 8;
  const side = run.side < 0 ? 'l' : 'r';
  switch (run.mode) {
    case 'caught':
      return 'hit-1';
    case 'safe':
      return `celebrate-${Math.floor(run.t * 10) % 6}`;
    case 'stumble':
      return `hit-${run.left > 0.3 ? 0 : 1}`;
    case 'spin':
      // He turns away from the side he slides to, as a dancer does: the pictures of each side are drawn turning into it, so they play backwards.
      return `spin-${side}-${(8 - upTo(8, 1 - run.left / SPIN.time)) % 8}`;
    case 'air':
      if (run.flip > 0) return `flip-${upTo(8, run.flip)}`;
      if (run.leaping) return `leap-${side}-${run.vz > 0 ? 0 : 1}`;
      return `jump-${ofJump(run.vz)}`;
    default: {
      // On the board he holds one stride, leaning into the turn.
      if (run.surf > 0) return `${ofCarve(run.vx)}-1`;
      const lean = ofCarve(run.vx);
      return `${lean === 'run' && scared ? 'panic' : lean}-${stride}`;
    }
  }
}

/** The picture of somebody in the line, who is where he was a moment ago and doing what he did. */
export function frameOfFollower(who: Who, at: Trace, t: number, place: number): string {
  if (at.air && at.flip > 0) return `${who}-flip-${upTo(8, at.flip)}`;
  if (at.air) return `${who}-jump-${ofJump(at.vz)}`;
  // Nobody in the line is in step with anybody else.
  return `${who}-run-${(Math.floor(t * STRIDE) + place * 3 + 2) % 8}`;
}
