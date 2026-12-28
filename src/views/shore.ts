import type Phaser from 'phaser';
import { DEPTH } from './actor';
import { Water } from './water';

/** Where on the beach the screens around the game look, and where the foam stands in it. */
const TOP = 24;
const FOAM = 152;

/**
 * The beach behind the menu and every screen around the game: the sand of level 1 with the sea
 * standing at the top of it, breathing.
 */
export class Shore {
  static readonly top = TOP;
  private readonly water: Water;

  constructor(
    scene: Phaser.Scene,
    private readonly foam = FOAM,
  ) {
    scene.add.image(0, 0, 'level-1').setOrigin(0, 0).setDepth(DEPTH.ground);
    this.water = new Water(scene);
  }

  update(time: number): void {
    this.water.place(TOP, TOP + this.foam + Math.sin(time / 700) * 3, time);
  }
}
