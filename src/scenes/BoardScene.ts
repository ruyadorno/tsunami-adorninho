import Phaser from 'phaser';
import { music } from '../audio/music';
import { sfx } from '../audio/sfx';
import { THEME } from '../audio/songs';
import { VIEW } from '../config';
import type { Level } from '../game/level';
import { fill, points } from '../game/words';
import { intents } from '../input/intents';
import { LEVELS } from '../levels';
import { storage } from '../storage';
import { STR } from '../strings';
import { LIVES } from '../tuning';
import { hud } from '../ui/hud';
import { fitCamera } from '../view';
import { DEPTH } from '../views/actor';
import { Shore } from '../views/shore';
import { INK, Layer } from '../views/ui';
import type { GameData } from './GameScene';

const COLUMNS = 7;
const TILE = { w: 30, h: 42, left: 9, top: 24, dx: 32, dy: 46 };
/** The sky of each hour and the ground of each place, as a tile shows them. */
const SKY: Readonly<Record<Level['hour'], number>> = { morning: 0x7ad0f0, midday: 0x3aa8e8, afternoon: 0xf0a850, sunset: 0xe86a78, dusk: 0x7a4ca8, night: 0x1c2468, dawn: 0xf4a8b8 };
const GROUND: Readonly<Record<Level['place'], number>> = { seafront: 0xf4d898, street: 0x6a687e, village: 0xc8603a, lighthouse: 0x5aa84a };
/** After the tiles, the cursor goes to the word under them. */
const BACK = LEVELS.length;

/**
 * The board: the twenty-one levels as tiles, a place to a row of seven, each with the sky of its
 * hour and the hibiscus it has given. A level opens when the one before it is finished, and
 * stays open.
 */
export class BoardScene extends Phaser.Scene {
  private shore!: Shore;
  private at = 0;
  private reached = 1;
  private frame!: Phaser.GameObjects.Rectangle;
  private where!: Phaser.GameObjects.BitmapText;
  private best!: Phaser.GameObjects.BitmapText;
  private back!: Phaser.GameObjects.BitmapText;

  constructor() {
    super('Board');
  }

  create(): void {
    const view = fitCamera(this).setBackgroundColor('#0b2a5c');
    view.lookAt(0, Shore.top);
    this.shore = new Shore(this);
    const ui = new Layer(this, DEPTH.ui);
    ui.shade(0.8);
    ui.text(VIEW / 2, 8, STR.board.title, INK.yellow);
    this.reached = storage.reached();
    this.at = Math.min(LEVELS.length, this.reached) - 1;

    LEVELS.forEach((level, i) => {
      const x = TILE.left + (i % COLUMNS) * TILE.dx;
      const y = TILE.top + Math.floor(i / COLUMNS) * TILE.dy;
      const open = level.n <= this.reached;
      ui.add(this.add.rectangle(x, y, TILE.w, TILE.h, INK.dark).setOrigin(0, 0));
      ui.add(this.add.rectangle(x + 1, y + 1, TILE.w - 2, 20, SKY[level.hour]).setOrigin(0, 0).setAlpha(open ? 1 : 0.3));
      ui.add(this.add.rectangle(x + 1, y + 21, TILE.w - 2, TILE.h - 22, GROUND[level.place]).setOrigin(0, 0).setAlpha(open ? 1 : 0.3));
      // The wave along the top of every tile, as it is along the top of every level.
      ui.add(this.add.rectangle(x + 1, y + 1, TILE.w - 2, 4, 0xffffff).setOrigin(0, 0).setAlpha(open ? 0.9 : 0.3));
      const n = ui.text(x + TILE.w / 2, y + 9, String(level.n), open ? INK.white : INK.dim);
      const ink = ui.text(x + TILE.w / 2 + 1, y + 10, String(level.n), INK.dark);
      ink.setDepth(n.depth - 0.05);
      const flowers = storage.flowers(level.n);
      for (let k = 0; k < 3; k++) {
        const f = ui.image(x + 6 + k * 9, y + 31, 'things', 'hibiscus').setScale(0.6);
        if (k >= flowers) f.setTint(0x2a2048).setAlpha(open ? 0.85 : 0.4);
      }
    });
    this.frame = ui.add(this.add.rectangle(0, 0, TILE.w + 2, TILE.h + 2).setOrigin(0, 0).setStrokeStyle(1, INK.yellow), DEPTH.ui + 1);
    const under = TILE.top + 3 * TILE.dy;
    this.where = ui.text(VIEW / 2, under + 2, '', INK.white, 'tiny');
    this.best = ui.text(VIEW / 2, under + 12, '', INK.dim, 'tiny');
    this.back = ui.text(VIEW / 2, under + 25, STR.board.back, INK.white);
    ui.legend([
      { intents: ['left', 'right'], text: STR.board.choose },
      { intents: ['jump'], text: STR.board.ok },
    ]);
    ui.follow(0, Shore.top);
    this.paint();
    intents.flush();
  }

  override update(time: number): void {
    music.play(THEME);
    this.shore.update(time);
    this.frame.setAlpha(Math.floor(time / 240) % 2 === 0 ? 1 : 0.45);
    const step = (intents.takePress('right') ? 1 : 0) - (intents.takePress('left') ? 1 : 0);
    if (step !== 0) {
      const places = LEVELS.length + 1;
      this.at = (this.at + step + places) % places;
      sfx('blip');
      this.paint();
    }
    intents.takeTap();
    if (intents.takePress('jump')) this.choose();
  }

  private paint(): void {
    const level = LEVELS[this.at];
    this.frame.setVisible(level !== undefined);
    this.back.setTint(this.at === BACK ? INK.yellow : INK.white);
    if (!level) {
      this.where.setText('');
      this.best.setText('');
      hud.set({ score: 0, lives: LIVES, stage: ' 1', wave: 0 });
      return;
    }
    const i = this.at;
    this.frame.setPosition(TILE.left + (i % COLUMNS) * TILE.dx - 1, Shore.top + TILE.top + Math.floor(i / COLUMNS) * TILE.dy - 1);
    const open = level.n <= this.reached;
    this.where.setText(fill(STR.levels.where, { place: STR.levels.places[level.place], hour: STR.levels.hours[level.hour] })).setTint(open ? INK.white : INK.dim);
    const best = storage.best(level.n);
    this.best.setText(!open ? STR.board.locked : best > 0 ? fill(STR.board.best, { score: points(best, STR.thousands) }) : '');
    hud.set({ score: 0, lives: LIVES, stage: String(level.n).padStart(2, ' '), wave: 0 });
  }

  private choose(): void {
    const level = LEVELS[this.at];
    if (!level) {
      sfx('confirm');
      this.scene.start('Title');
    } else if (level.n > this.reached) sfx('hit');
    else {
      sfx('confirm');
      this.scene.start('Game', { level: level.n, lives: LIVES, score: 0, from: level.n, people: 0, flawless: true } satisfies GameData);
    }
  }
}
