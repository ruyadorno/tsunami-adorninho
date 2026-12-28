import type Phaser from 'phaser';
import { VIEW } from '../config';
import { WAVE } from '../tuning';

/** The wave's picture: eight frames, one under the other with two empty rows between them (tools/art/build_game.py). */
export const WAVE_SHEET = { key: 'wave', w: VIEW, h: 112, gap: 2, frames: 8 } as const;

/** Above everything that lies on the ground, and under everything that stands in front of the water. */
export const WATER_DEPTH = 4000;

/**
 * The wave and the sea behind it. The rules know the wave as one line across the level
 * (`run.waveY`); here it is the picture of a breaking wave with its foam on that line, and water
 * all the way back up the screen from its crest.
 */
export class Water {
  private readonly sea: Phaser.GameObjects.TileSprite;
  private readonly wave: Phaser.GameObjects.Sprite;
  private frozen = false;

  constructor(scene: Phaser.Scene) {
    if (!scene.anims.exists('wave')) {
      scene.anims.create({ key: 'wave', frames: scene.anims.generateFrameNumbers(WAVE_SHEET.key, { start: 0, end: WAVE_SHEET.frames - 1 }), frameRate: 9, repeat: -1 });
    }
    this.sea = scene.add.tileSprite(0, 0, VIEW, VIEW, 'sea').setOrigin(0, 0).setDepth(WATER_DEPTH);
    this.wave = scene.add.sprite(0, 0, WAVE_SHEET.key, 0).setOrigin(0, 0).setDepth(WATER_DEPTH + 1);
    this.wave.play('wave');
  }

  /** Puts the foam on the line `waveY`, for a view whose top is at `camTop`. */
  place(camTop: number, waveY: number, time: number, frozen = false): void {
    const top = Math.round(waveY - WAVE.front);
    this.wave.setPosition(0, top);
    // The sea fills what the view shows above the crest, and drifts with the wave so the two never slide apart.
    const height = Math.max(0, top - camTop + 2);
    this.sea.setVisible(height > 0);
    this.sea.setPosition(0, camTop);
    this.sea.setSize(VIEW, height);
    this.sea.setTilePosition(Math.round(Math.sin(time / 900) * 3), Math.round(camTop - top));
    if (frozen !== this.frozen) {
      this.frozen = frozen;
      // Frozen, it stands still and turns the colour of ice.
      if (frozen) this.wave.anims.pause();
      else this.wave.anims.resume();
      const tint = frozen ? 0xbfe8ff : 0xffffff;
      this.wave.setTint(tint);
      this.sea.setTint(tint);
    }
  }
}
