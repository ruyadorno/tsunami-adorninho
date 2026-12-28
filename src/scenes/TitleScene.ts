import Phaser from 'phaser';
import { music } from '../audio/music';
import { sfx } from '../audio/sfx';
import { buildMarchinha } from '../audio/songs/marchinha';
import { VIEW } from '../config';
import { INTENTS, intents } from '../input/intents';
import { STR } from '../strings';
import { LIVES } from '../tuning';
import { hud } from '../ui/hud';
import { type ViewCamera, fitCamera } from '../view';
import { DEPTH, FEET } from '../views/actor';
import { INK, Layer } from '../views/ui';
import { Water } from '../views/water';

const THEME = buildMarchinha();
/** Where on the beach the title looks, and where the foam stands in it. */
const TOP = 24;
const FOAM = 152;

/** The title: the name over the water, Adorninho already running, and one thing to do. */
export class TitleScene extends Phaser.Scene {
  private view!: ViewCamera;
  private water!: Water;
  private ui!: Layer;
  private hero!: Phaser.GameObjects.Sprite;
  private go!: Phaser.GameObjects.BitmapText;

  constructor() {
    super('Title');
  }

  create(): void {
    this.view = fitCamera(this).setBackgroundColor('#0b2a5c');
    this.view.lookAt(0, TOP);
    this.add.image(0, 0, 'level-1').setOrigin(0, 0).setDepth(DEPTH.ground);
    this.water = new Water(this);
    this.add.image(VIEW / 2, TOP + 204, 'things', 'shadow').setDepth(DEPTH.over);
    this.hero = this.add.sprite(VIEW / 2, TOP + 204, 'adorninho', 'panic-0').setOrigin(0.5, FEET).setDepth(DEPTH.over + 1);

    this.ui = new Layer(this, DEPTH.ui);
    this.ui.image(VIEW / 2 + 4, 44, 'title-logo');
    this.ui.add(this.add.rectangle(0, 216, VIEW, 16, 0x0a0618, 0.72).setOrigin(0, 0));
    this.go = this.ui.text(VIEW / 2, 220, STR.title.play, INK.yellow);
    this.ui.follow(0, TOP);

    hud.set({ score: 0, lives: LIVES, stage: ' 1', wave: 0 });
    intents.flush();
    music.play(THEME);
  }

  override update(time: number): void {
    this.water.place(TOP, TOP + FOAM + Math.sin(time / 700) * 3, time);
    this.hero.setFrame(`panic-${Math.floor(time / 70) % 8}`);
    this.go.setVisible(Math.floor(time / 450) % 2 === 0);
    // The browser gives the sound only after a first press: the tune starts as soon as it can.
    music.play(THEME);
    const pressed = INTENTS.map((i) => intents.takePress(i)).some(Boolean);
    if (pressed || intents.takeTap()) {
      sfx('confirm');
      this.scene.start('Game', { level: 1, lives: LIVES, score: 0 });
    }
  }
}
