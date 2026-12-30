import Phaser from 'phaser';
import { music } from '../audio/music';
import { sfx } from '../audio/sfx';
import { THEME } from '../audio/songs';
import { VIEW } from '../config';
import { turn } from '../game/story';
import { fill } from '../game/words';
import { intents } from '../input/intents';
import { storage } from '../storage';
import { STR } from '../strings';
import { STORY } from '../tuning';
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

/**
 * The story, a picture a line: how the day begins, before the first game, staged with the game's
 * own pictures, and how it ends at the lighthouse, after the last level, in pictures painted for it.
 */
export class StoryScene extends Phaser.Scene {
  private view!: ViewCamera;
  private tale: 'intro' | 'ending' = 'intro';
  private next = 'Title';
  private nextData: object = {};
  private people = 0;
  private page = 0;
  /** How long the words of the page have been writing themselves, and how long the page has been up. */
  private since = 0;
  private up = 0;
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
    // The ending has no way round it: every button turns its pages.
    if (this.tale === 'ending') this.ui.legend([{ intents: ['left', 'jump', 'right'], text: STR.story.next }]);
    else {
      this.ui.legend([
        { intents: ['jump'], text: STR.story.next },
        { intents: ['left', 'right'], text: STR.story.skip },
      ]);
    }
    this.show();
    intents.flush();
    if (this.tale === 'intro') storage.saveSeenStory();
  }

  override update(time: number, deltaMs: number): void {
    music.play(THEME);
    this.since += deltaMs / 1000;
    this.up += deltaMs / 1000;
    for (const move of this.moving) move(time);
    this.water?.place(this.camTop, this.waveY + Math.sin(time / 700) * 2, time);
    const shown = Math.min(this.line.length, Math.floor(this.since * STORY.letters));
    if (this.words.text.length !== shown) {
      this.words.setText(this.line.slice(0, shown));
      if (shown % 3 === 0) sfx('say');
    }
    const side = [intents.takePress('left'), intents.takePress('right')].some(Boolean);
    const jump = [intents.takePress('jump'), intents.takeTap()].some(Boolean);
    const what = turn(this.tale, { side, jump }, this.up, shown >= this.line.length);
    if (what === 'leave') this.leave();
    else if (what === 'write') this.since = this.line.length / STORY.letters + 0.3;
    else if (what === 'next') {
      sfx('confirm');
      this.page += 1;
      if (this.page >= STR.story[this.tale].length) this.leave();
      else this.show();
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
    this.up = 0;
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
      this.thing('caramelo-sit-0', 206, 457);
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

  /** The ending is painted: a picture for each of its lines (tools/art/ending.py). */
  private ending(page: number): void {
    this.camTop = 0;
    this.put(this.add.image(0, 0, `ending-${page + 1}`).setOrigin(0, 0).setDepth(DEPTH.ground));
  }
}
