import Phaser from 'phaser';
import { music } from '../audio/music';
import { sfx } from '../audio/sfx';
import { THEME, songOf } from '../audio/songs';
import { VIEW } from '../config';
import { type Way, botButtons } from '../game/bot';
import { isoDay } from '../game/leaderboard';
import { type Lesson, type Level, type Thing, type Who, flowersFor, housesOf, peopleIn } from '../game/level';
import { frameOfFollower, frameOfHim } from '../game/pose';
import { type Standing, sideFor, standingOf } from '../game/afloat';
import { type Buttons, type Happening, IDLE, type Run, begin, follower, gapOf, spent, step, tally } from '../game/run';
import { forLevel } from '../game/stickers';
import { fill, points } from '../game/words';
import { intents } from '../input/intents';
import { LEVELS, levelByNumber } from '../levels';
import { TIPS } from '../levels/tips';
import { WAYS } from '../levels/ways';
import { storage } from '../storage';
import { STR } from '../strings';
import { AFLOAT, LIVES, PAYS, RUN, STEP, SURGE, WHISTLE } from '../tuning';
import { hud } from '../ui/hud';
import { type ViewCamera, fitCamera } from '../view';
import { DEPTH, FEET } from '../views/actor';
import type { Intent } from '../input/intents';
import { CHIP, INK, Layer } from '../views/ui';
import { StickerToast } from '../views/stickerToast';
import { Water } from '../views/water';
import type { InitialsData } from './InitialsScene';
import type { StoryData } from './StoryScene';

/** What a level is started with. */
export interface GameData {
  level?: number;
  lives?: number;
  score?: number;
  /** True when the level starts again after the wave got him: the card has been read. */
  again?: boolean;
  /** The level this game began at, the people it has brought to a deck so far, and whether it has lost no life yet. */
  from?: number;
  people?: number;
  flawless?: boolean;
  /** A page of TIPS, by its place in the list: the bot shows the move over and over, and nothing is kept. */
  tip?: number;
}

/** `card` before the run, `run` during it, and one of the others once it has ended. */
type Stage = 'card' | 'run' | 'caught' | 'over' | 'safe' | 'tally' | 'tip';

type Picture = Phaser.GameObjects.Image | Phaser.GameObjects.Sprite;

/** One thing of the level on the screen. */
interface Shown {
  thing: Thing;
  main: Picture;
  shadow?: Phaser.GameObjects.Image;
  /** The foam round the foot of what stays standing in the water. */
  foam?: Phaser.GameObjects.Image;
  /** What shines in a building: the light of the hour is not laid on it. */
  lights?: Phaser.GameObjects.Image;
  /** Where it was a moment ago, for what turns to face the way it goes. */
  was?: number;
}

/** Somebody in the line. `blend` is how much of the way from where they were found they still have to go. */
interface Behind {
  who: Who;
  sprite: Phaser.GameObjects.Sprite;
  wasX: number;
  shadow: Phaser.GameObjects.Image;
  fromX: number;
  fromY: number;
  blend: number;
  x: number;
  y: number;
}

/**
 * Somebody the water has taken along. They ride it on an air bed for a moment, then the current
 * carries them off to a side of the view, or back out to sea (src/game/afloat.ts): they are gone
 * long before the deck. Only he stays where the water got him, until the level starts again.
 */
interface Afloat {
  sprite: Picture;
  bed: Phaser.GameObjects.Image;
  x: number;
  /** How far behind the foam. */
  back: number;
  since: number;
  side?: -1 | 0 | 1;
  stays: boolean;
}

/** The light of each hour on whatever stands on the ground: the ground's own picture is painted in it already. */
const LIGHT: Readonly<Record<Level['hour'], number>> = { morning: 0xffffff, midday: 0xffffff, afternoon: 0xffeeda, sunset: 0xffd8cc, dusk: 0xd4bce8, night: 0x8c9cf0, dawn: 0xffe2e6 };
/** The same on the water, at the hours that colour it. */
const SEA_LIGHT: Readonly<Partial<Record<Level['hour'], number>>> = { dusk: 0xd2c4f2, night: 0x9cb0f4, dawn: 0xffeaf0 };
const RAINY = 0xc4d6e6;
/** How far over the ground what flies is drawn: the height of a jump. Its shadow stays under it. */
const LIFT = 14;
/** The buttons a lesson of the start card shows beside its words. */
const PRESSES: Readonly<Record<Lesson, readonly Intent[]>> = {
  steer: ['left', 'right'],
  hop: ['jump'],
  crate: ['jump'],
  bounce: ['jump'],
  spin: ['left', 'left'],
  flip: ['jump', 'jump'],
  leap: ['right', 'right', 'jump'],
  surge: [],
  wet: [],
  board: [],
  alley: [],
  weed: ['jump'],
  mud: ['jump'],
  gull: [],
  flags: [],
  wind: [],
  fast: [],
};
/** Caramelo is in the pictures of the things (tools/art/caramelo.py), going the viewer's right, and everybody else among the people. */
const DOG = 'caramelo';
/** Rows of his pictures under the ground at his middle: his near paws are nearer the viewer (FOOT in tools/art/caramelo.py). */
const DOG_FOOT = 5;
/** His pictures: a trot of this many frames, and sitting with his tail going, which has two. */
const DOG_TROT = 6;
const DOG_SITS = 'caramelo-sit-0';
/** The air beds people float off on, in the colours there are of them (tools/art/models.py). His own is the first. */
const BEDS = ['colchao', 'colchao-pink', 'colchao-aqua'] as const;
/** Below this many metres of gap he looks over his shoulder, and the alarm sounds once. */
const CLOSE = 6;
/** How long after the wave got him the level starts again. */
const AFTER_CAUGHT = 2.2;
/** How long the run to the middle of the deck takes, and how long after it the count comes up. */
const TO_DECK = 0.9;
const BEFORE_COUNT = 1.7;

/** A level: the run, what is around it, and the card and the count on either side of it. */
export class GameScene extends Phaser.Scene {
  private view!: ViewCamera;
  private level!: Level;
  private run!: Run;
  private lives = LIVES;
  private stage: Stage = 'card';
  /** Seconds in the stage it is in. */
  private since = 0;
  private acc = 0;
  private held: Buttons = IDLE;
  private bot = false;
  private water!: Water;
  /** Where the foam is drawn, which is the rules' line until the run ends and the scene's own after it. */
  private waveY = 0;
  private hero!: Phaser.GameObjects.Sprite;
  private heroShadow!: Phaser.GameObjects.Image;
  private shown: Array<Shown | undefined> = [];
  private behind = new Map<number, Behind>();
  private afloat: Afloat[] = [];
  /** Where the ground is in Caramelo's pictures, as the people's FEET is in theirs. */
  private dogFeet = 1;
  private standing: Standing[] = [];
  /** How long the last frame took, in seconds. */
  private tick = 0;
  private walls: Array<{ foot: number; foam: Phaser.GameObjects.Image }> = [];
  private ui!: Layer;
  private card?: Layer;
  private count?: Layer;
  private blink?: Phaser.GameObjects.BitmapText;
  private wasClose = false;
  /** The score he came into the level with: what he has again when the wave gets him. */
  private cameWith = 0;
  private from = 1;
  private peopleBefore = 0;
  private flawless = true;
  /** The page of TIPS being shown, when one is. */
  private tip?: number;
  private way: Way = { line: [] };
  private steps = 0;
  private chips: Phaser.GameObjects.Rectangle[] = [];
  private toast!: StickerToast;
  private song = THEME;
  /** The light of the hour, laid on everything that is not the ground. */
  private light = 0xffffff;
  private rain?: Phaser.GameObjects.TileSprite;
  /** The streaks of a gust, and how much of it is showing. */
  private gust?: Phaser.GameObjects.TileSprite;
  private blowing = 0;
  private gustWay = 1;
  private beam?: Phaser.GameObjects.Image;
  /** Where the lamp of the lighthouse is on the level, when the level has one. */
  private lamp = { x: VIEW / 2, y: Infinity };
  private night?: Phaser.GameObjects.Rectangle;
  private board?: Phaser.GameObjects.Image;
  private warning?: Layer;
  /** The points of this game that are on the displays: what RESTART and QUIT would lose. */
  atStake = 0;
  /** Where he stood when the run ended, for the walk to the middle of the deck. */
  private endFrom = { x: 0, y: 0 };

  constructor() {
    super('Game');
  }

  /** True while the run itself is on, which is when looking away pauses the game. */
  get playing(): boolean {
    return this.stage === 'run';
  }

  get levelNumber(): number {
    return this.level.n;
  }

  create(data: GameData): void {
    const tip = data.tip === undefined ? undefined : TIPS[((data.tip % TIPS.length) + TIPS.length) % TIPS.length];
    this.tip = tip ? TIPS.indexOf(tip) : undefined;
    this.level = tip ? tip.level : levelByNumber(data.level ?? 1);
    this.lives = data.lives ?? LIVES;
    this.cameWith = data.score ?? 0;
    this.from = data.from ?? this.level.n;
    this.peopleBefore = data.people ?? 0;
    this.flawless = data.flawless ?? this.from === 1;
    this.run = begin(this.level, this.cameWith);
    this.bot = tip !== undefined || new URLSearchParams(location.search).has('bot');
    this.way = tip ? tip.way : (WAYS[this.level.n] ?? { line: [] });
    this.steps = 0;
    this.chips = [];
    this.song = tip ? THEME : songOf(this.level);
    this.stage = tip ? 'tip' : data.again || this.bot ? 'run' : 'card';
    if (!tip) {
      // The game is kept as it stands at the start of each level, for RESUME on the title.
      storage.saveGame({ level: this.level.n, lives: this.lives, score: this.cameWith, from: this.from, people: this.peopleBefore, flawless: this.flawless });
      storage.saveReached(this.level.n);
    }
    this.since = 0;
    this.acc = 0;
    this.held = IDLE;
    this.shown = [];
    this.behind = new Map();
    this.afloat = [];
    this.dogFeet = 1 - DOG_FOOT / this.textures.getFrame('things', DOG_SITS).height;
    this.standing = standingOf(this.level);
    this.walls = [];
    this.card = undefined;
    this.count = undefined;
    this.blink = undefined;
    this.wasClose = false;
    this.warning = undefined;
    this.light = this.level.rain ? RAINY : LIGHT[this.level.hour];
    this.waveY = this.run.waveY;
    this.atStake = this.run.score;

    this.view = fitCamera(this).setBackgroundColor('#0b2a5c');
    this.add.image(0, 0, this.ground).setOrigin(0, 0).setDepth(DEPTH.ground);
    this.water = new Water(this, SEA_LIGHT[this.level.hour] ?? 0xffffff);
    this.level.things.forEach((thing, i) => (this.shown[i] = this.show(thing)));
    for (const s of this.shown) s?.main.setTint(this.light);
    this.houses();
    this.heroShadow = this.add.image(this.run.x, this.run.y, 'things', 'shadow');
    this.board = this.add.image(this.run.x, this.run.y, 'things', 'board-ride').setVisible(false);
    this.hero = this.add.sprite(this.run.x, this.run.y, 'adorninho', 'idle-0').setOrigin(0.5, FEET).setTint(this.light);
    this.weather();
    this.ui = new Layer(this, DEPTH.ui);
    this.toast = new StickerToast(this, DEPTH.ui + 20);
    if (this.stage === 'card') this.card = this.startCard();
    if (tip) this.tipPage(tip.id);

    intents.flush();
    music.play(this.song);
    this.draw(0);
  }

  /** The picture of the ground: a level's own, and for a page of TIPS the sand of level 1. */
  private get ground(): string {
    return this.tip === undefined ? `level-${this.level.n}` : 'level-1';
  }

  /** What RESTART LEVEL in the pause menu starts: this level again, with what he came into it with. */
  get restart(): GameData | undefined {
    if (this.tip !== undefined) return undefined;
    return { level: this.level.n, lives: this.lives, score: this.cameWith, from: this.from, people: this.peopleBefore, flawless: this.flawless, again: true };
  }

  // ------------------------------------------------------------------ the loop
  override update(time: number, delta: number): void {
    const dt = Math.min(delta, 100) / 1000;
    this.tick = dt;
    this.since += dt;
    const pressed = { left: intents.takePress('left'), jump: intents.takePress('jump'), right: intents.takePress('right') };
    const any = pressed.left || pressed.jump || pressed.right || intents.takeTap();
    music.play(this.song);
    this.toast.update(dt, this.cameras.main.scrollY);

    if (this.stage === 'tip') {
      this.showTip(dt, pressed, any);
    } else if (this.stage === 'card') {
      if (any && this.since > 0.25) {
        sfx('confirm');
        this.card?.destroy();
        this.card = undefined;
        this.blink = undefined;
        this.to('run');
      }
    } else if (this.stage === 'run') {
      this.acc += dt;
      let first = true;
      while (this.acc >= STEP && this.stage === 'run') {
        this.acc -= STEP;
        // A press belongs to one step only, however many steps this frame holds.
        const fresh = first ? pressed : IDLE.pressed;
        first = false;
        const buttons: Buttons = this.bot
          ? botButtons(this.run, this.way, this.held, this.steps++)
          : { left: intents.isDown('left'), right: intents.isDown('right'), jump: intents.isDown('jump'), pressed: fresh };
        this.held = buttons;
        step(this.run, buttons);
        this.waveY = this.run.waveY;
        for (const h of this.run.happened) this.hear(h);
      }
      this.atStake = this.run.score;
    } else if (this.stage === 'caught') {
      this.waveY += this.level.wave * dt;
      if (this.since > AFTER_CAUGHT) {
        if (this.lives > 0) this.scene.restart(this.restart);
        else this.gameOver();
      }
    } else if (this.stage === 'over') {
      if (any && this.since > 0.6) this.afterGame(this.level.n - 1, this.peopleBefore);
    } else if (this.stage === 'safe') {
      this.ebb(dt);
      if (this.since > BEFORE_COUNT) this.startCount();
    } else if (this.stage === 'tally') {
      this.ebb(dt);
      if (any && this.since > 3.4) this.onward();
    }

    this.draw(time);
  }

  /** The wave broke before he got here: what is left of it runs on, slower and slower, and stops short of the deck. */
  private ebb(dt: number): void {
    this.waveY = spent(this.waveY, this.level, this.level.finish, dt);
  }

  private to(stage: Stage): void {
    this.stage = stage;
    this.since = 0;
  }

  // ------------------------------------------------------------------ what the rules say happened
  private hear(h: Happening): void {
    const run = this.run;
    switch (h.what) {
      case 'hop':
        sfx('hop');
        break;
      case 'leap':
        sfx('jump');
        break;
      case 'flip-start':
        sfx('swing');
        break;
      case 'land':
        sfx('land');
        this.puff(run.x, run.y);
        break;
      case 'spin':
        sfx('slide');
        this.call(run.x, run.y - 34, STR.calls.spin, INK.white);
        break;
      case 'soft':
        sfx('door');
        this.call(run.x, run.y - 34, STR.calls.soft, INK.white);
        break;
      case 'wind':
        sfx('sprint');
        this.call(VIEW / 2 - Math.sign(h.push) * 60, run.y - 60, STR.calls.wind, INK.white, 'arcade');
        break;
      case 'stumble':
        sfx('hit');
        this.call(run.x, run.y - 34, STR.calls.ouch, INK.red, 'arcade');
        this.view.cam.shake(140, 0.006);
        break;
      case 'freeze':
        sfx('ding');
        this.call(VIEW / 2, this.waveY + 6, STR.calls.freeze, INK.aqua, 'arcade');
        break;
      case 'trick': {
        sfx(h.trick === 'bounce' ? 'bounce' : h.trick === 'flip' ? 'checkpoint' : 'confirm');
        const chain = h.chain > 1 ? ` x${h.chain}` : '';
        this.call(h.x, h.y - 40, `${STR.calls[h.trick]}${chain}`, INK.yellow, 'arcade');
        this.call(h.x, h.y - 30, `+${points(h.points, STR.thousands)}`, INK.white);
        if (h.trick === 'bounce') this.squash(h.x, h.y);
        break;
      }
      case 'pao': {
        sfx('pao');
        const s = this.shown[h.thing];
        if (s) {
          this.call(s.thing.x, s.thing.y - 12, `+${h.points}`, INK.white, 'tiny', 500);
          this.hide(h.thing);
        }
        break;
      }
      case 'crate': {
        const s = this.shown[h.thing];
        if (s && s.thing.kind === 'crate') this.burst(s.thing.x, s.thing.y, s.thing.colour);
        this.hide(h.thing);
        break;
      }
      case 'push':
        sfx('splash');
        this.call(VIEW / 2, this.waveY + 6, STR.calls.push, INK.red, 'arcade');
        this.view.cam.shake(160, 0.005);
        break;
      case 'life':
        sfx('sticker');
        if (this.tip === undefined) this.lives += 1;
        this.call(run.x, run.y - 40, STR.calls.life, INK.pink, 'arcade');
        break;
      case 'surge-warn':
        sfx('alarm');
        this.warn();
        break;
      case 'surge':
        sfx('roar');
        this.call(VIEW / 2, this.waveY + 10, STR.calls.surge, INK.aqua, 'arcade', 1100);
        this.view.cam.shake(SURGE.warn * 300, 0.004);
        break;
      case 'surge-end':
        this.warning?.destroy();
        this.warning = undefined;
        break;
      case 'board':
        this.hide(h.thing);
        break;
      case 'surf':
        sfx('checkpoint');
        this.call(run.x, run.y - 40, STR.calls.surf, INK.yellow, 'arcade', 1200);
        break;
      case 'surf-end':
        sfx('land');
        this.puff(run.x, run.y);
        break;
      case 'break':
        if (this.tip === undefined) this.water.break();
        break;
      case 'whistle':
        sfx('horn');
        this.call(run.x, run.y - 52, STR.calls.whistle, INK.white, 'arcade');
        break;
      case 'thrown':
        sfx('swing');
        break;
      case 'wake':
        sfx('hibiscus');
        this.wake(h.thing);
        break;
      case 'lost': {
        sfx('fall');
        const b = this.behind.get(h.who);
        if (b) {
          this.behind.delete(h.who);
          b.shadow.destroy();
          this.float(b.sprite, h.x);
          this.call(h.x, h.y - 30, STR.calls.lost, INK.aqua);
        }
        break;
      }
      case 'caught':
        if (this.tip !== undefined) break;
        sfx('splash');
        this.lives -= 1;
        this.flawless = false;
        this.warning?.destroy();
        this.warning = undefined;
        this.heroShadow.setVisible(false);
        this.float(this.hero, run.x, true);
        this.banner(STR.game.caught);
        this.view.cam.shake(200, 0.008);
        this.to('caught');
        break;
      case 'safe':
        if (this.tip !== undefined) break;
        sfx('clear');
        this.warning?.destroy();
        this.warning = undefined;
        this.water.break();
        this.endFrom = { x: run.x, y: run.y };
        for (const b of this.behind.values()) {
          b.fromX = b.x;
          b.fromY = b.y;
        }
        this.to('safe');
        break;
      default:
        break;
    }
  }

  // ------------------------------------------------------------------ the level's things
  private show(thing: Thing): Shown | undefined {
    const at = (frame: string, y: number, key = 'things'): Phaser.GameObjects.Image =>
      this.add.image(thing.x, y, key, frame).setOrigin(0.5, 1);
    switch (thing.kind) {
      case 'pao':
        return { thing, main: at('pao', thing.y + 4), shadow: this.add.image(thing.x, thing.y + 4, 'things', 'shadow').setScale(0.5) };
      case 'low':
        // What is hung at the height of a jump is drawn up there, with its shadow on the ground under it.
        if (thing.fly !== undefined) return { thing, main: at(thing.sprite, thing.y - LIFT), shadow: this.add.image(thing.x, thing.y + 1, 'things', 'shadow-big').setScale(thing.rx / 20, 0.5).setAlpha(0.7) };
        return { thing, main: at(thing.sprite, thing.y + thing.ry), shadow: this.under(thing.x, thing.y, thing.rx, thing.ry) };
      case 'soft':
        return { thing, main: at(thing.sprite, thing.y + thing.ry + 2) };
      case 'tall':
        return { thing, main: at(thing.sprite, thing.y + thing.ry), shadow: this.under(thing.x, thing.y, thing.rx, thing.ry), foam: this.foam(thing.x, thing.y + thing.ry - 1, Math.min(96, thing.rx * 2 + 8)) };
      case 'parasol':
        return { thing, main: at(thing.sprite, thing.y + 2), shadow: this.add.image(thing.x + 8, thing.y + 3, 'things', 'shadow-big') };
      case 'crate':
        return { thing, main: at(`crate-${thing.colour}`, thing.y + 9), shadow: this.add.image(thing.x, thing.y + 8, 'things', 'shadow-big').setScale(0.7, 0.8) };
      case 'board':
        return { thing, main: at('board', thing.y + 14), shadow: this.add.image(thing.x + 2, thing.y + 13, 'things', 'shadow').setScale(0.9, 1.6) };
      case 'person':
        if (thing.who === DOG) return { thing, main: this.add.image(thing.x, thing.y, 'things', DOG_SITS).setOrigin(0.5, this.dogFeet), shadow: this.add.image(thing.x, thing.y + 1, 'things', 'shadow') };
        return { thing, main: this.add.image(thing.x, thing.y, 'people', `${thing.who}-${thing.doing}`).setOrigin(0.5, FEET) };
      case 'mover': {
        const frame = (thing.frames ?? 2) > 1 ? `${thing.sprite}-0` : thing.sprite;
        const wide = thing.rx > 12;
        // A car is seen from a little above, as everybody is: its shadow lies under all four of its wheels.
        const car = thing.rx > 24;
        const shadow = this.add.image(thing.x, thing.y + (car ? 1 : thing.ry), 'things', wide ? 'shadow-big' : 'shadow').setScale(wide ? (thing.rx + (car ? 3 : 0)) / 20 : thing.rx / 9, car ? 1.5 : 1);
        return { thing, main: this.add.sprite(thing.x, thing.y + thing.ry - (thing.fly === undefined ? 0 : LIFT), 'things', frame).setOrigin(0.5, 1), shadow };
      }
      case 'thrown':
        // It is in the wave until the wave throws it.
        return { thing, main: at(thing.sprite, thing.y).setVisible(false), shadow: this.add.image(thing.x, thing.y, 'things', 'shadow-big').setVisible(false) };
      case 'prop': {
        if (thing.room) {
          const main = this.add.image(thing.x, thing.y, thing.sprite).setOrigin(0.5, 1);
          const lights = this.add.image(thing.x, thing.y, `${thing.sprite}-lights`).setOrigin(0.5, 1);
          return { thing, main, lights, foam: this.foam(thing.x, thing.y - 1, thing.room[0] - 8) };
        }
        const main = at(thing.sprite, thing.y);
        if (!thing.tall) return { thing, main };
        return { thing, main, foam: this.foam(thing.x, thing.y - 1, 40) };
      }
      default:
        return undefined;
    }
  }

  /** The shadow of something that stands on the ground, as wide and as deep as its foot. */
  private under(x: number, y: number, rx: number, ry: number): Phaser.GameObjects.Image {
    return this.add.image(x, y + ry * 0.5 + 1, 'things', 'shadow-big').setScale((rx + 3) / 20, (ry + 2) / 5);
  }

  /** A line of foam `wide` across, centred on `x`, for the foot of something that stands in the water. */
  private foam(x: number, y: number, wide: number): Phaser.GameObjects.Image {
    const foam = this.add.image(x, y, 'things', 'foam').setVisible(false);
    return foam.setCrop(0, 0, wide, 3).setOrigin(wide / 2 / foam.frame.width, 1);
  }

  /**
   * The houses of the alleys. They are painted on the ground's picture; each is shown again here,
   * cut out of it, to stand over the water and in front of whoever is further up the level.
   */
  private houses(): void {
    for (const h of housesOf(this.level)) {
      const foot = h.y + h.h;
      this.add.image(0, 0, this.ground).setOrigin(0, 0).setCrop(h.x, h.y, h.w, h.h).setDepth(DEPTH.over + foot);
      const foam = this.add.image(h.x, foot, 'things', 'foam').setOrigin(0, 1).setCrop(0, 0, h.w, 3).setVisible(false);
      this.walls.push({ foot, foam });
    }
  }

  /** Rain, and the night with the beam of the lighthouse going over it. */
  private weather(): void {
    this.rain = undefined;
    this.gust = undefined;
    this.blowing = 0;
    this.beam = undefined;
    this.night = undefined;
    if (this.level.rain) this.rain = this.add.tileSprite(0, 0, VIEW, VIEW, 'rain').setOrigin(0, 0).setDepth(DEPTH.calls - 20);
    if (this.level.winds) this.gust = this.add.tileSprite(0, 0, VIEW, VIEW, 'wind').setOrigin(0, 0).setDepth(DEPTH.calls - 19).setAlpha(0);
    this.lamp = { x: VIEW / 2, y: Infinity };
    for (const t of this.level.things) if (t.kind === 'prop' && t.room && t.lamp !== undefined) this.lamp = { x: t.x, y: t.y - t.room[1] + t.lamp };
    if (this.level.hour === 'night') {
      this.night = this.add.rectangle(0, 0, VIEW, VIEW, 0x060a30, 0.22).setOrigin(0, 0).setDepth(DEPTH.calls - 21);
      this.beam = this.add.image(VIEW / 2, 0, 'beam').setOrigin(0.5, 0).setDepth(DEPTH.calls - 20).setBlendMode(Phaser.BlendModes.ADD).setScale(1, 1.9);
    }
  }

  /** A big wave is on its way: a line across the top of the view that blinks until it has come and gone. */
  private warn(): void {
    this.warning?.destroy();
    const w = new Layer(this, DEPTH.ui - 1);
    w.add(this.add.rectangle(0, 20, VIEW, 16, 0x7a1020, 0.84).setOrigin(0, 0));
    w.text(VIEW / 2, 24, STR.game.surge, INK.yellow);
    this.warning = w;
  }

  /** After the count: the next level with what he has, or the story's ending after the last. */
  private onward(): void {
    const next = this.level.n + 1;
    const people = this.peopleBefore + this.run.line.length;
    if (next <= LEVELS.length) {
      this.scene.start('Game', { level: next, lives: this.lives, score: this.run.score, from: this.from, people, flawless: this.flawless } satisfies GameData);
      return;
    }
    storage.saveGame(undefined);
    const then: InitialsData = { score: this.run.score, cleared: LEVELS.length, people };
    this.scene.start('Story', { tale: 'ending', people, next: 'Initials', nextData: then } satisfies StoryData);
  }

  /** The game is over, one way or the other: its score goes to the board if it has one. */
  private afterGame(cleared: number, people: number): void {
    storage.saveGame(undefined);
    if (this.cameWith > 0) this.scene.start('Initials', { score: this.cameWith, cleared, people } satisfies InitialsData);
    else this.scene.start('Title');
  }

  // ------------------------------------------------------------------ a page of TIPS
  /** The words of a page, and the three buttons that light as the bot presses them. */
  private tipPage(id: (typeof TIPS)[number]['id']): void {
    const words = STR.tips.pages[id];
    this.ui.add(this.add.rectangle(0, 0, VIEW, 50, 0x0a0618, 0.84).setOrigin(0, 0));
    this.ui.text(VIEW / 2, 6, `${STR.tips.title} ${(this.tip ?? 0) + 1}/${TIPS.length}: ${words.name}`, INK.yellow);
    this.ui.text(VIEW / 2, 20, words.how, INK.white, 'tiny').setMaxWidth(VIEW - 20).setCenterAlign();
    const row: readonly Intent[] = ['left', 'jump', 'right'];
    this.ui.add(this.add.rectangle(VIEW / 2 - 37, 196, 74, 20, 0x0a0618, 0.84).setOrigin(0, 0));
    this.chips = row.map((intent, k) => this.ui.add(this.add.rectangle(VIEW / 2 - 32 + k * 23, 200, 18, 12, CHIP[intent]).setOrigin(0, 0).setStrokeStyle(1, 0xffffff, 0.6)));
    this.ui.legend([
      { intents: ['left', 'right'], text: STR.tips.next },
      { intents: ['jump'], text: STR.tips.back },
    ]);
  }

  /** One frame of a page of TIPS: the bot plays, and the buttons turn the pages. */
  private showTip(dt: number, pressed: { left: boolean; jump: boolean; right: boolean }, tapped: boolean): void {
    const tip = TIPS[this.tip ?? 0]!;
    if (pressed.jump || (tapped && !pressed.left && !pressed.right)) {
      sfx('confirm');
      this.scene.start('Title');
      return;
    }
    if (pressed.left || pressed.right) {
      sfx('blip');
      this.scene.restart({ tip: (this.tip ?? 0) + (pressed.right ? 1 : -1) } satisfies GameData);
      return;
    }
    this.acc += dt;
    while (this.acc >= STEP) {
      this.acc -= STEP;
      this.held = botButtons(this.run, this.way, this.held, this.steps++);
      step(this.run, this.held);
      this.waveY = this.run.waveY;
      for (const h of this.run.happened) this.hear(h);
    }
    const down = [this.held.left, this.held.jump, this.held.right];
    this.chips.forEach((chip, k) => chip.setAlpha(down[k] ? 1 : 0.28));
    // Shown to its end, the page starts over.
    if (this.run.t > tip.long || this.run.mode === 'caught' || this.run.mode === 'safe') this.scene.restart({ tip: this.tip } satisfies GameData);
  }

  private hide(i: number): void {
    const s = this.shown[i];
    if (!s) return;
    s.main.destroy();
    s.shadow?.destroy();
    s.foam?.destroy();
    s.lights?.destroy();
    this.shown[i] = undefined;
  }

  /** Somebody he ran past gets up and falls in behind him. */
  private wake(i: number): void {
    const s = this.shown[i];
    if (!s || s.thing.kind !== 'person') return;
    const { who, x, y } = s.thing;
    this.hide(i);
    const shadow = this.add.image(x, y, 'things', 'shadow');
    const sprite = who === DOG ? this.add.sprite(x, y, 'things', 'caramelo-0').setOrigin(0.5, this.dogFeet) : this.add.sprite(x, y, 'people', `${who}-run-0`).setOrigin(0.5, FEET);
    sprite.setTint(this.light);
    if (who === DOG) sfx('bark');
    this.behind.set(i, { who, sprite, shadow, wasX: x, fromX: x, fromY: y, blend: 1, x, y });
    this.call(x, y - 34, STR.calls.wake, INK.pink, 'arcade');
  }

  /** Puts somebody on an air bed on the water. `stays` is for him: nothing is drawn over him, and he does not drift off. */
  private float(sprite: Picture, x: number, stays = false): void {
    const depth = stays ? DEPTH.calls - 4 : DEPTH.afloat;
    const bed = this.add.image(x, 0, 'things', stays ? BEDS[0] : (BEDS[this.afloat.length % BEDS.length] ?? BEDS[0])).setDepth(depth);
    sprite.setDepth(depth + 1);
    this.afloat.push({ sprite, bed, x, back: stays ? 14 : 22 + (this.afloat.length % 3) * 14, since: 0, stays });
  }

  // ------------------------------------------------------------------ small effects
  /** Lettering that rises from a place in the level and fades: a call, or what something paid. */
  private call(x: number, y: number, s: string, tint: number, font: 'arcade' | 'tiny' = 'tiny', ms = 950): void {
    const t = this.add.bitmapText(x, y, font, s).setOrigin(0.5, 1).setTint(tint).setDepth(DEPTH.calls);
    const half = t.width / 2 + 2;
    t.x = Math.max(half, Math.min(VIEW - half, x));
    // A dark copy under it keeps it readable on sand and on foam alike.
    const ink = this.add.bitmapText(t.x + 1, y + 1, font, s).setOrigin(0.5, 1).setTint(INK.dark).setDepth(DEPTH.calls - 1);
    this.tweens.add({ targets: [t, ink], y: `-=${font === 'arcade' ? 20 : 14}`, duration: ms, ease: 'Cubic.easeOut' });
    this.tweens.add({ targets: [t, ink], alpha: 0, delay: ms * 0.65, duration: ms * 0.35, onComplete: () => (t.destroy(), ink.destroy()) });
  }

  /** A line across the view for a moment: the wave got him. */
  private banner(s: string): void {
    this.ui.add(this.add.rectangle(0, 96, VIEW, 22, INK.dark, 0.86).setOrigin(0, 0));
    this.ui.text(VIEW / 2, 103, s, INK.yellow);
  }

  private puff(x: number, y: number): void {
    for (const side of [-1, 1]) {
      const d = this.add.image(x + side * 4, y, 'things', 'drop').setTint(0xf6e2b0).setDepth(DEPTH.over + y - 1);
      this.tweens.add({ targets: d, x: x + side * 13, y: y - 4, alpha: 0, duration: 260, onComplete: () => d.destroy() });
    }
  }

  /** A crate opened by landing on it: planks every way, and what was inside. */
  private burst(x: number, y: number, colour: 'wood' | 'blue' | 'red' | 'heart'): void {
    const blue = colour !== 'wood';
    for (let k = 0; k < 7; k++) {
      const a = (k / 7) * Math.PI * 2 + 0.4;
      const bit = this.add.image(x, y - 8, 'things', 'plank').setDepth(DEPTH.calls - 2).setRotation(a);
      if (colour !== 'wood') bit.setTint(colour === 'blue' ? 0x6aa8ff : 0xff7a6a);
      this.tweens.add({ targets: bit, x: x + Math.cos(a) * 26, y: y - 8 + Math.sin(a) * 16 - 8, rotation: a + 3, alpha: 0, duration: 520, ease: 'Cubic.easeOut', onComplete: () => bit.destroy() });
    }
    for (let k = 0; k < (blue ? 0 : 3); k++) {
      const p = this.add.image(x, y - 10, 'things', 'pao').setDepth(DEPTH.calls - 2);
      this.tweens.add({ targets: p, x: x + (k - 1) * 14, y: y - 34, alpha: 0, duration: 620, ease: 'Cubic.easeOut', onComplete: () => p.destroy() });
    }
  }

  /** The parasol he came down on gives and springs back. */
  private squash(x: number, y: number): void {
    const s = this.shown.find((v) => v?.thing.kind === 'parasol' && Math.abs(v.thing.x - x) < 30 && Math.abs(v.thing.y - y) < 20);
    if (!s) return;
    this.tweens.add({ targets: s.main, scaleY: 0.78, scaleX: 1.12, duration: 70, yoyo: true, ease: 'Sine.easeOut' });
  }

  // ------------------------------------------------------------------ the card before and the count after
  /** The card a level opens with: where it goes, what is new in it, and what each hibiscus asks for. */
  private startCard(): Layer {
    const card = new Layer(this, DEPTH.ui + 10);
    const level = this.level;
    card.shade(0.45);
    card.panel(22, 16, 196, 166);
    card.text(VIEW / 2, 26, fill(STR.levels.level, { n: level.n }), INK.yellow);
    card.text(VIEW / 2, 40, fill(STR.levels.where, { place: STR.levels.places[level.place], hour: STR.levels.hours[level.hour] }), INK.white, 'tiny');
    card.add(this.add.rectangle(34, 54, 172, 1, 0x8a7ad8, 0.7).setOrigin(0, 0));
    card.text(36, 62, STR.card.fresh, INK.pink, 'tiny', 0);
    level.teaches.slice(0, 2).forEach((lesson, row) => {
      const y = 76 + row * 14;
      const presses = PRESSES[lesson];
      presses.forEach((intent, k) => card.chip(36 + k * 9, y, intent));
      card.text(presses.length > 0 ? 40 + presses.length * 9 : 36, y, STR.card.moves[lesson], INK.white, 'tiny', 0);
    });
    card.add(this.add.rectangle(34, 104, 172, 1, 0x8a7ad8, 0.7).setOrigin(0, 0));
    const everybody = peopleIn(level);
    const asks = level.flowers.map((n) => (n === 0 ? STR.card.finish : n === everybody ? fill(STR.card.everybody, { n }) : n === 1 ? STR.card.person : fill(STR.card.people, { n })));
    asks.forEach((ask, row) => {
      const y = 120 + row * 21;
      for (let k = 0; k <= row; k++) card.image(44 + k * 16, y, 'things', 'hibiscus');
      card.text(98, y - 4, ask, INK.white, 'tiny', 0);
    });
    this.blink = card.text(VIEW / 2, 196, STR.card.go, INK.yellow);
    return card;
  }

  /** The count on the deck: what the people, the gap and the lives pay, and the hibiscus that earns. */
  private startCount(): void {
    const level = this.level;
    const run = this.run;
    const pays = tally(run, this.lives);
    const people = run.line.length;
    const flowers = flowersFor(level, people);
    const before = run.score;
    run.score += pays.total;
    this.atStake = 0;
    storage.saveFlowers(level.n, flowers);
    storage.saveBest(level.n, run.score - this.cameWith);
    storage.saveReached(level.n + 1);
    this.toast.push(storage.pasteStickers(this.stickers(), isoDay()));

    const count = new Layer(this, DEPTH.ui + 10);
    this.count = count;
    count.panel(28, 6, 184, 136);
    count.text(VIEW / 2, 14, fill(STR.levels.level, { n: level.n }), INK.yellow);
    const rows: Array<[string, string, number, boolean]> = [
      [STR.tally.people, `${people}/${peopleIn(level)}`, pays.people, true],
      [STR.tally.wave, fill(STR.tally.metres, { n: pays.wave / PAYS.metre }), pays.wave, true],
      [STR.tally.lives, String(this.lives), pays.lives, true],
      [STR.tally.tricks, '', pays.tricks, false],
    ];
    let shownScore = before;
    rows.forEach(([name, detail, worth, adds], k) => {
      const y = 32 + k * 13;
      const tint = adds ? INK.white : INK.dim;
      const parts = [count.text(40, y, name, tint, 'tiny', 0), count.text(132, y, detail, tint, 'tiny', 1), count.text(200, y, points(worth, STR.thousands), adds ? INK.yellow : INK.dim, 'tiny', 1)];
      for (const p of parts) p.setVisible(false);
      this.time.delayedCall(350 + k * 420, () => {
        for (const p of parts) p.setVisible(true);
        sfx('tick');
        if (adds) shownScore += worth;
        hud.set({ score: shownScore });
      });
    });
    count.add(this.add.rectangle(40, 86, 160, 1, 0x8a7ad8, 0.7).setOrigin(0, 0));
    const total = count.text(200, 93, points(run.score, STR.thousands), INK.white, 'arcade', 1).setVisible(false);
    const label = count.text(40, 94, STR.hud.score, INK.white, 'tiny', 0).setVisible(false);
    this.time.delayedCall(350 + rows.length * 420, () => {
      total.setVisible(true);
      label.setVisible(true);
      hud.set({ score: run.score });
      sfx('confirm');
    });
    for (let k = 0; k < 3; k++) {
      const flower = count.image(96 + k * 24, 122, 'things', 'hibiscus').setTint(0x2a2048);
      if (k >= flowers) continue;
      this.time.delayedCall(2400 + k * 300, () => {
        flower.clearTint().setScale(1.6);
        this.tweens.add({ targets: flower, scale: 1, duration: 220, ease: 'Back.easeOut' });
        sfx('hibiscus');
      });
    }
    count.add(this.add.rectangle(0, 200, VIEW, 34, 0x0a0618, 0.72).setOrigin(0, 0));
    this.blink = count.text(VIEW / 2, 212, level.n < LEVELS.length ? STR.tally.next : STR.tally.end, INK.yellow).setVisible(false);
    this.to('tally');
  }

  /** The stickers this level has earned, from how it went. */
  private stickers(): ReturnType<typeof forLevel> {
    const level = this.level;
    const run = this.run;
    const things = level.things;
    const inLine = (who: Who): boolean => run.line.some((i) => {
      const t = things[i];
      return t?.kind === 'person' && t.who === who;
    });
    // With the lifeguard in the line, whoever stood within his whistle and is in the line too was woken by it.
    const guard = things.find((t) => t.kind === 'person' && t.who === 'salvavidas');
    const whistled = guard && inLine('salvavidas') ? run.line.filter((i) => things[i] !== guard && Math.abs(things[i]!.y - guard.y) <= WHISTLE.reach).length : 0;
    const kept = LEVELS.map((l) => storage.flowers(l.n));
    const s = run.stats;
    const totals = storage.addTotals(s.pao, run.line.length);
    return forLevel({
      level: level.n,
      levels: LEVELS.length,
      people: run.line.length,
      peopleTotal: peopleIn(level),
      bouquets: kept.filter((n) => n >= 3).length,
      flowersEver: kept.reduce((sum, n) => sum + n, 0),
      paoEver: totals.pao,
      peopleEver: totals.people,
      stumbles: s.stumbles,
      lost: s.lost,
      closest: s.closest,
      surges: (level.surges ?? []).length > 0,
      chain: s.chain,
      spinThrough: s.spinThrough,
      flipLine: s.flipLine,
      overTraffic: s.overTraffic,
      surfLine: s.surfLine,
      caramelo: inLine(DOG),
      whistled,
      flawless: this.flawless && this.from === 1,
    });
  }

  private gameOver(): void {
    sfx('over');
    music.stop();
    this.ui.destroy();
    const over = new Layer(this, DEPTH.ui + 10);
    over.shade(0.5);
    over.panel(44, 84, 152, 56);
    over.text(VIEW / 2, 98, STR.game.gameOver, INK.yellow);
    this.blink = over.text(VIEW / 2, 118, STR.game.retry, INK.white, 'tiny');
    this.card = over;
    this.atStake = 0;
    this.to('over');
  }

  // ------------------------------------------------------------------ the picture of it all
  private draw(time: number): void {
    const run = this.run;
    const level = this.level;
    const ended = this.stage === 'safe' || this.stage === 'tally';
    // Once he is safe he trots to the middle of the deck, and the people after him to either side.
    const walk = ended ? Math.min(1, (this.stage === 'tally' ? 9 : this.since) / TO_DECK) : 0;
    const ease = walk * walk * (3 - 2 * walk);
    const heroX = ended ? this.endFrom.x + (VIEW / 2 - this.endFrom.x) * ease : run.x;
    const heroY = ended ? this.endFrom.y + (level.finish + 62 - this.endFrom.y) * ease : run.y;
    const camTop = Math.round(Math.max(0, Math.min(level.length - VIEW, (ended ? this.endFrom.y : run.y) - RUN.feet)));
    this.view.lookAt(0, camTop);

    const frozen = this.stage === 'run' && run.frozen > 0;
    this.water.place(camTop, this.waveY, time, frozen);

    // Him.
    const caught = this.stage === 'caught' || this.stage === 'over';
    if (!caught) {
      const close = this.stage === 'run' && gapOf(run) < CLOSE;
      if (close && !this.wasClose) sfx('alarm');
      this.wasClose = close;
      let frame = frameOfHim(run, close);
      if (this.stage === 'card') frame = `idle-${Math.floor(time / 180) % 4}`;
      else if (ended) frame = walk < 1 ? `run-${Math.floor(time / 70) % 8}` : `celebrate-${Math.floor(time / 110) % 6}`;
      const surfing = this.stage === 'run' && run.surf > 0;
      const lift = surfing ? 5 + Math.round(Math.sin(time / 130) * 1.5) : 0;
      this.board?.setVisible(surfing).setPosition(Math.round(heroX), Math.round(heroY - lift + 3)).setDepth(DEPTH.over + heroY - 0.2);
      this.hero.setFrame(frame).setPosition(Math.round(heroX), Math.round(heroY - run.z - lift)).setDepth(DEPTH.over + heroY);
      this.heroShadow.setPosition(Math.round(heroX), Math.round(heroY)).setDepth(DEPTH.over + heroY - 0.5).setScale(Math.max(0.5, 1 - run.z / 60));
    }

    // The line behind him.
    run.line.forEach((i, k) => {
      const b = this.behind.get(i);
      if (!b) return;
      const at = follower(run, k);
      let x = at.x;
      let y = at.y;
      const dog = b.who === DOG;
      let frame = dog ? `caramelo-${(Math.floor(time / 70) + k) % DOG_TROT}` : frameOfFollower(b.who, at, run.t, k);
      if (ended) {
        const side = k % 2 === 0 ? -1 : 1;
        const spot = { x: VIEW / 2 + side * (26 + Math.floor(k / 2) * 22), y: level.finish + 56 - Math.floor(k / 2) * 4 };
        x = b.fromX + (spot.x - b.fromX) * ease;
        y = b.fromY + (spot.y - b.fromY) * ease;
        if (!dog) frame = walk < 1 ? `${b.who}-run-${(Math.floor(time / 70) + k * 3) % 8}` : `${b.who}-cheer-${(Math.floor(time / 110) + k * 2) % 6}`;
        else if (walk >= 1) frame = `caramelo-sit-${Math.floor(time / 220) % 2}`;
      } else {
        // Whoever has just got up runs in from where they were.
        b.blend = Math.max(0, b.blend - STEP * 3);
        x += (b.fromX - x) * b.blend;
        y += (b.fromY - y) * b.blend;
        b.x = x;
        b.y = y;
      }
      if (dog && Math.abs(x - b.wasX) > 0.4) b.sprite.setFlipX(x < b.wasX);
      b.wasX = x;
      b.sprite.setFrame(frame).setPosition(Math.round(x), Math.round(y - (ended ? 0 : at.z))).setDepth(DEPTH.over + y);
      b.shadow.setPosition(Math.round(x), Math.round(y)).setDepth(DEPTH.over + y - 0.5);
    });

    // Whoever the water has taken along bobs on it a moment, a little behind the foam, and then the current carries them off.
    const hurry = run.broken || ended ? AFLOAT.hurry : 1;
    this.afloat = this.afloat.filter((a) => {
      a.since += this.tick;
      if (!a.stays && (a.since > AFLOAT.rest || hurry > 1)) {
        a.side ??= sideFor(a.x, this.waveY - a.back, this.standing);
        // They are slow to start, as anything adrift is.
        const far = AFLOAT.drift * hurry * Math.max(0.3, Math.min(1, (a.since - AFLOAT.rest) * 2 + 0.3)) * this.tick;
        if (a.side === 0) a.back += far;
        else a.x += a.side * far;
      }
      const y = this.waveY - a.back + Math.sin(time / 260 + a.since * 3) * 2;
      if (a.x < -AFLOAT.out || a.x > VIEW + AFLOAT.out || y < camTop - AFLOAT.out) {
        a.sprite.destroy();
        a.bed.destroy();
        return false;
      }
      a.bed.setPosition(Math.round(a.x), Math.round(y));
      a.sprite.setPosition(Math.round(a.x), Math.round(y + 3));
      if (a.sprite === this.hero) this.hero.setFrame(`hit-${Math.floor(time / 300) % 2}`);
      return true;
    });

    // The things of the level.
    this.shown.forEach((s, i) => {
      if (!s) return;
      const t = s.thing;
      const stands = t.kind === 'tall' || (t.kind === 'prop' && t.tall === true);
      const wet = this.waveY > t.y + 2;
      const band = stands || !wet ? DEPTH.over : DEPTH.under;
      let x = t.x;
      if (t.kind === 'mover') {
        x = run.moverX[i] ?? t.x;
        const frames = t.frames ?? 2;
        if (frames > 1) (s.main as Phaser.GameObjects.Sprite).setFrame(`${t.sprite}-${Math.floor(time / 140) % frames}`);
        // The pictures face right: whatever goes left is turned round.
        if (s.was !== undefined && Math.abs(x - s.was) > 0.01 && Math.abs(x - s.was) < 40) s.main.setFlipX(x < s.was);
        s.was = x;
        s.main.x = Math.round(x);
        if (s.shadow) s.shadow.x = Math.round(x);
      } else if (t.kind === 'thrown') {
        const y = run.thrownY[i] ?? Number.NaN;
        if (run.gone[i]) {
          this.hide(i);
          return;
        }
        if (Number.isNaN(y)) return;
        s.main.setVisible(true).setPosition(t.x, Math.round(y + t.ry)).setDepth(DEPTH.over + y);
        s.main.setRotation(Math.sin(time / 90 + i) * 0.18);
        s.shadow?.setVisible(true).setPosition(t.x, Math.round(y + t.ry)).setDepth(DEPTH.over + y - 0.5);
        return;
      } else if (t.kind === 'pao') {
        s.main.y = t.y + 4 + Math.round(Math.sin(time / 240 + t.y / 9) * 1.5) - 2;
      } else if (t.kind === 'person' && wet) {
        // Nobody is left behind: whoever he did not wake is picked up by the water.
        const sprite = t.who === DOG ? this.add.image(t.x, t.y, 'things', DOG_SITS).setOrigin(0.5, this.dogFeet) : this.add.image(t.x, t.y, 'people', `${t.who}-cheer-0`).setOrigin(0.5, FEET);
        sprite.setTint(this.light);
        this.hide(i);
        this.float(sprite, t.x);
        return;
      }
      // Seaweed and mud lie flat: everybody is drawn over them, and so is the water. What flies is over everybody near it.
      const flying = (t.kind === 'low' || t.kind === 'mover') && t.fly !== undefined;
      s.main.setDepth(t.kind === 'soft' ? DEPTH.under + t.y : flying ? DEPTH.over + t.y + 30 : band + t.y);
      // The shadow of what stands still lies on the ground under everybody, so that nobody's feet go dark in it.
      const still = t.kind === 'tall' || (t.kind === 'low' && t.fly === undefined);
      s.shadow?.setDepth((still ? DEPTH.under : band) + t.y - 0.5).setVisible(!wet);
      s.foam?.setDepth(DEPTH.over + t.y + 0.5).setVisible(wet);
      s.lights?.setDepth(band + t.y + 0.2);
    });

    for (const w of this.walls) w.foam.setDepth(DEPTH.over + w.foot + 0.5).setVisible(this.waveY > w.foot);
    this.rain?.setPosition(0, camTop).setTilePosition(Math.round(time / 22), Math.round(-time / 3));
    // A gust shows as long as it blows, and goes the way it pushes.
    if (this.gust) {
      const push = this.stage === 'run' || this.stage === 'tip' ? run.wind : 0;
      this.blowing += ((push === 0 ? 0 : 1) - this.blowing) * Math.min(1, this.tick * 9);
      if (push !== 0) this.gustWay = Math.sign(push);
      this.gust.setPosition(0, camTop).setAlpha(this.blowing).tilePositionX -= this.gustWay * this.tick * 260;
    }
    this.night?.setPosition(0, camTop);
    // The beam comes up the level from the lamp, and from under the view for as long as the lamp is further off than that.
    this.beam?.setPosition(this.lamp.x, Math.min(this.lamp.y, camTop + VIEW + 30)).setRotation(Math.PI + Math.sin(time / 1700) * 0.7);
    this.warning?.follow(0, camTop);
    this.warning?.setVisible(Math.floor(time / 160) % 2 === 0);

    if (this.blink) this.blink.setVisible((this.stage !== 'tally' || this.since > 3.4) && Math.floor(time / 450) % 2 === 0);
    this.ui.follow(0, camTop);
    this.card?.follow(0, camTop);
    this.count?.follow(0, camTop);
    if (this.stage !== 'tally' && this.tip === undefined) hud.set({ score: run.score, lives: this.lives, stage: String(level.n).padStart(2, ' '), wave: caught ? 0 : run.broken ? run.kept : gapOf(run) });
  }
}
