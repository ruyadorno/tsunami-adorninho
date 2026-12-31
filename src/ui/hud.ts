import { SevenSeg } from './sevenseg';

export interface HudValues {
  score: number;
  lives: number;
  stage: string; // " 1" to "21"
  /** The gap between him and the water, in metres. */
  wave: number;
}

/** Text for each display. Pure, so tests can check the formatting. */
export function formatHud(v: HudValues): { score: string; lives: string; stage: string; wave: string } {
  const clamp = (n: number, max: number): number => Math.max(0, Math.min(max, Math.floor(n)));
  return {
    score: String(clamp(v.score, 999999)).padStart(6, '0'),
    lives: String(clamp(v.lives, 99)).padStart(2, '0'),
    stage: v.stage,
    wave: String(clamp(v.wave, 999)).padStart(3, '0'),
  };
}

/** The four displays on the frame. The game calls set() and never touches the DOM. */
export class Hud {
  private readonly values: HudValues = { score: 0, lives: 3, stage: ' 1', wave: 0 };
  private displays?: { score: SevenSeg; lives: SevenSeg; stage: SevenSeg; wave: SevenSeg };

  attach(root: ParentNode): void {
    const seg = (id: string, n: number): SevenSeg => new SevenSeg(root.querySelector(`#${id} .seg`) as SVGSVGElement, n);
    this.displays = { score: seg('d-score', 6), lives: seg('d-lives', 2), stage: seg('d-stage', 3), wave: seg('d-wave', 3) };
    this.render();
  }

  set(patch: Partial<HudValues>): void {
    Object.assign(this.values, patch);
    this.render();
  }

  get(): Readonly<HudValues> {
    return this.values;
  }

  private render(): void {
    if (!this.displays) return;
    const t = formatHud(this.values);
    this.displays.score.set(t.score);
    this.displays.lives.set(t.lives);
    this.displays.stage.set(t.stage);
    this.displays.wave.set(t.wave);
  }
}

export const hud = new Hud();
