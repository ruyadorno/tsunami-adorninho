import Phaser from 'phaser';
import { music } from '../audio/music';
import { sfx } from '../audio/sfx';
import { THEME } from '../audio/songs';
import { VIEW } from '../config';
import { WHO } from '../game/level';
import { fill } from '../game/words';
import { intents } from '../input/intents';
import { levelByNumber } from '../levels';
import { storage } from '../storage';
import { STR } from '../strings';
import { type ViewCamera, fitCamera } from '../view';
import { DEPTH, FEET } from '../views/actor';
import { INK, Layer } from '../views/ui';
import { Water } from '../views/water';

export interface StoryData {
  tale?: 'intro' | 'ending';
  /** The scene that comes after the last picture, and what it is started with. */
  next?: string;
  nextData?: object;
  /** The people the game brought to a deck, for the ending. */
  people?: number;
}

/** How fast the words are written, in letters a second. */
const LETTERS = 38;
const NIGHT = 0x8c9cf0;

/**
 * The story, three pictures at a time, each staged with the game's own pictures: how the day
 * begins, before the first game, and how it ends at the lighthouse, after the last level.
 */
export class StoryScene extends Phaser.Scene {
  private view!: ViewCamera;
  private tale: 'intro' | 'ending' = 'intro';
  private next = 'Title';
  private nextData: object = {};
  private people = 0;
  private page = 0;
  private since = 0;
  private stage: Phaser.GameObjects.GameObject[] = [];
  private moving: Array<(time: number) => void> = [];
  private water?: Water;
  private waveY = 0;
  private camTop = 0;
  private ui!: Layer;
  private words!: Phaser.GameObjects.BitmapText;
  private line = '';

  constructor() {
    super('Story');
  }

  create(data: StoryData): void {
    this.tale = data.tale ?? 'intro';
    this.next = data.next ?? 'Title';
    this.nextData = data.nextData ?? {};
    this.people = data.people ?? 0;
    this.page = 0;
    this.stage = [];
    this.moving = [];
    this.water = undefined;
    this.view = fitCamera(this).setBackgroundColor('#0b2a5c');
    this.ui = new Layer(this, DEPTH.ui);
    this.ui.add(this.add.rectangle(0, 176, VIEW, 64, 0x0a0618, 0.86).setOrigin(0, 0));
    this.words = this.ui.text(12, 184, '', INK.white, 'tiny', 0).setMaxWidth(VIEW - 24);
    this.ui.legend([
      { intents: ['jump'], text: STR.story.next },
      { intents: ['left', 'right'], text: STR.story.skip },
    ]);
    this.show();
    intents.flush();
    if (this.tale === 'intro') storage.saveSeenStory();
  }

  override update(time: number, deltaMs: number): void {
    music.play(THEME);
    this.since += deltaMs / 1000;
    for (const move of this.moving) move(time);
    this.water?.place(this.camTop, this.waveY + Math.sin(time / 700) * 2, time);
    const shown = Math.min(this.line.length, Math.floor(this.since * LETTERS));
    if (this.words.text.length !== shown) {
      this.words.setText(this.line.slice(0, shown));
      if (shown % 3 === 0) sfx('say');
    }
    const skip = intents.takePress('left') || intents.takePress('right');
    const on = intents.takePress('jump') || intents.takeTap();
    if (skip && this.since > 0.3) this.leave();
    else if (on && this.since > 0.3) {
      // A press while the words are still being written writes them all; the next one turns the page.
      if (shown < this.line.length) this.since = this.line.length / LETTERS + 0.3;
      else {
        sfx('confirm');
        this.page += 1;
        if (this.page >= STR.story[this.tale].length) this.leave();
        else this.show();
      }
    }
  }

  private leave(): void {
    this.scene.start(this.next, this.nextData);
  }

  /** Clears the stage and sets it for the page it is on. */
  private show(): void {
    for (const o of this.stage) o.destroy();
    this.stage = [];
    this.moving = [];
    this.since = 0;
    const lines = STR.story[this.tale];
    this.line = lines[this.page] ?? '';
    if (this.tale === 'ending' && this.page === lines.length - 1) this.line += `\n${fill(STR.story.saved, { n: this.people })}`;
    this.words.setText('');
    if (this.tale === 'intro') this.intro(this.page);
    else this.ending(this.page);
    this.view.lookAt(0, this.camTop);
    this.ui.follow(0, this.camTop);
  }

  private put<T extends Phaser.GameObjects.GameObject>(o: T): T {
    this.stage.push(o);
    return o;
  }

  private thing(frame: string, x: number, y: number, key = 'things'): Phaser.GameObjects.Image {
    return this.put(this.add.image(x, y, key, frame).setOrigin(0.5, key === 'things' ? 1 : FEET).setDepth(DEPTH.over + y));
  }

  private sea(level: number, waveY: number, light = 0xffffff): void {
    this.put(this.add.image(0, 0, `level-${level}`).setOrigin(0, 0).setDepth(DEPTH.ground));
    // The water is the scene's own and is made once: a page only moves it.
    if (!this.water) this.water = new Water(this, light);
    this.waveY = waveY;
  }

  private intro(page: number): void {
    if (page === 0) {
      // The beach before anybody knows: parasols, and everybody asleep under them.
      this.camTop = 300;
      this.sea(2, 200);
      this.thing('parasol-red', 60, 356);
      this.thing('parasol-yellow', 186, 400);
      this.thing('banhista-sleep', 86, 378, 'people');
      this.thing('surfista-sleep', 160, 420, 'people');
      this.thing('castle-big', 120, 446);
      this.thing('turista-selfie', 40, 440, 'people');
      this.thing('caramelo-0', 206, 452);
      const him = this.thing('idle-0', 120, 404, 'adorninho');
      this.moving.push((time) => him.setFrame(`idle-${Math.floor(time / 180) % 4}`));
    } else if (page === 1) {
      // The sea has gone out: bare sand where the water was, and he is the one looking that way.
      this.camTop = 0;
      this.sea(1, 22);
      this.thing('parasol-blue', 190, 120);
      this.thing('banhista-sleep', 170, 150, 'people');
      this.thing('boia', 60, 70);
      this.thing('crab-0', 150, 60);
      this.thing('idle-0', 120, 140, 'adorninho');
      const mark = this.put(this.add.bitmapText(120, 84, 'arcade', '?').setOrigin(0.5, 0).setTint(INK.yellow).setDepth(DEPTH.calls));
      this.moving.push((time) => mark.setY(84 + Math.round(Math.sin(time / 200) * 2)));
    } else {
      // And here it comes.
      this.camTop = 40;
      this.sea(1, 150);
      const him = this.thing('panic-0', 120, 214, 'adorninho');
      const mark = this.put(this.add.bitmapText(120, 152, 'arcade', '!').setOrigin(0.5, 0).setTint(INK.red).setDepth(DEPTH.calls));
      this.moving.push((time) => {
        him.setFrame(`panic-${Math.floor(time / 70) % 8}`);
        mark.setVisible(Math.floor(time / 200) % 2 === 0);
        this.waveY = 150 + Math.min(18, this.since * 6);
      });
    }
  }

  private ending(page: number): void {
    const level = levelByNumber(12);
    const deck = level.finish + 62;
    this.camTop = level.finish - 96;
    this.sea(12, level.finish - 20 + page * 2, 0x9cb0f4);
    this.thing('farol', 196, level.finish + 70).setTint(0xdfe4ff);
    this.thing('flag', 24, level.finish + 50).setTint(NIGHT);
    const crowd = Math.max(2, Math.min(WHO.length, this.people));
    for (let k = 0; k < crowd; k++) {
      const side = k % 2 === 0 ? -1 : 1;
      const x = VIEW / 2 + side * (24 + Math.floor(k / 2) * 21) - 14;
      const y = deck - Math.floor(k / 2) * 4;
      const who = WHO[k]!;
      const one = this.thing(`${who}-cheer-0`, x, y, 'people').setTint(NIGHT);
      this.moving.push((time) => one.setFrame(page === 0 ? `${who}-idle` : `${who}-cheer-${(Math.floor(time / 110) + k * 2) % 6}`));
    }
    const him = this.thing('celebrate-0', VIEW / 2 - 14, deck + 6, 'adorninho').setTint(NIGHT);
    this.moving.push((time) => him.setFrame(page === 0 ? `idle-${Math.floor(time / 180) % 4}` : `celebrate-${Math.floor(time / 110) % 6}`));
    this.thing('caramelo-0', 60, deck + 10).setTint(NIGHT);
    if (page >= 1) {
      // Whoever the water took along arrives on it, none the worse.
      for (const [k, x] of [48, 120, 182].entries()) {
        const bed = this.put(this.add.image(x, 0, 'things', 'colchao').setDepth(DEPTH.afloat).setTint(NIGHT));
        const who = WHO[(k * 3 + 1) % WHO.length]!;
        const rider = this.put(this.add.image(x, 0, 'people', `${who}-cheer-0`).setOrigin(0.5, FEET).setDepth(DEPTH.afloat + 1).setTint(NIGHT));
        this.moving.push((time) => {
          const y = this.waveY - 24 - k * 6 + Math.sin(time / 260 + x) * 2;
          bed.setY(Math.round(y));
          rider.setY(Math.round(y + 3)).setFrame(`${who}-cheer-${(Math.floor(time / 130) + k) % 6}`);
        });
      }
    }
    if (page >= 2) {
      for (let k = 0; k < 7; k++) {
        const pao = this.put(this.add.image(40 + k * 27, 0, 'things', 'pao').setDepth(DEPTH.calls));
        this.moving.push((time) => pao.setY(deck - 44 + Math.round(Math.sin(time / 240 + k) * 3) - (k % 2) * 8));
      }
    }
    this.put(this.add.rectangle(0, this.camTop, VIEW, VIEW, 0x060a30, 0.22).setOrigin(0, 0).setDepth(DEPTH.calls - 21));
  }
}
