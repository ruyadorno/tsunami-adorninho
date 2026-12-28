import Phaser from 'phaser';
import { music } from '../audio/music';
import { sfx } from '../audio/sfx';
import { THEME } from '../audio/songs';
import { GAME_URL, SHOWN_ADDRESS, VIEW } from '../config';
import type { SavedGame } from '../game/saved';
import { gameText } from '../game/share';
import { STICKERS, countStickers } from '../game/stickers';
import { fill, points } from '../game/words';
import { intents } from '../input/intents';
import { storage } from '../storage';
import { STR } from '../strings';
import { LIVES } from '../tuning';
import { hud } from '../ui/hud';
import { paintGameCard } from '../ui/postcard';
import { shareSheet } from '../ui/share';
import { type ViewCamera, fitCamera } from '../view';
import { DEPTH, FEET } from '../views/actor';
import { Shore } from '../views/shore';
import { INK, Layer } from '../views/ui';
import type { GameData } from './GameScene';

const ITEMS = ['play', 'story', 'tips', 'scores', 'album', 'share'] as const;
type Item = (typeof ITEMS)[number] | 'resume';
/** Where the menu's first line is, and its panel. With a game to go on with there is one line more in the same room. */
const TOP = 96;
const LINE = 13;
const CLOSE = 11;
const PANEL = { x: 50, y: 88, w: 140, h: 103 };

/** The title: the name over the water, Adorninho already running, and the menu. */
export class TitleScene extends Phaser.Scene {
  private view!: ViewCamera;
  private shore!: Shore;
  private ui!: Layer;
  private hero!: Phaser.GameObjects.Sprite;
  private logo!: Phaser.GameObjects.Image;
  private labels: Phaser.GameObjects.BitmapText[] = [];
  private cursor!: Phaser.GameObjects.BitmapText;
  private selected = 0;
  private items: readonly Item[] = ITEMS;
  private line = LINE;
  /** The game kept from before, if there is one: RESUME goes on with it. */
  private kept?: SavedGame;

  constructor() {
    super('Title');
  }

  create(): void {
    this.view = fitCamera(this).setBackgroundColor('#0b2a5c');
    this.view.lookAt(0, Shore.top);
    this.shore = new Shore(this);
    this.add.image(VIEW / 2 - 84, Shore.top + 214, 'things', 'shadow').setDepth(DEPTH.over);
    this.hero = this.add.sprite(VIEW / 2 - 84, Shore.top + 214, 'adorninho', 'panic-0').setOrigin(0.5, FEET).setDepth(DEPTH.over + 1);

    this.selected = 0;
    this.kept = storage.game();
    this.items = this.kept ? ['resume', ...ITEMS] : ITEMS;
    this.line = this.kept ? CLOSE : LINE;

    this.ui = new Layer(this, DEPTH.ui);
    this.logo = this.ui.image(VIEW / 2 + 4, 44, 'title-logo');
    this.ui.panel(PANEL.x, PANEL.y, PANEL.w, PANEL.h);
    const album = `${STR.title.album} ${countStickers(storage.album())}/${STICKERS.length}`;
    const word = (key: Item): string => (key === 'album' ? album : key === 'play' && this.kept ? STR.title.newGame : STR.title[key]);
    this.labels = this.items.map((key, i) => this.ui.text(72, TOP + i * this.line, word(key), INK.white, 'arcade', 0));
    this.cursor = this.ui.text(60, TOP, '>', INK.yellow, 'arcade', 0);
    // A friend's dare, when a shared link brought one, stands where the address otherwise does.
    const dare = storage.dare();
    if (dare) this.ui.text(VIEW / 2, 178, fill(STR.dare.open, { name: dare.name, score: points(dare.score, STR.thousands) }), INK.pink, 'tiny');
    else this.ui.text(VIEW / 2, 178, SHOWN_ADDRESS, INK.dim, 'tiny');
    this.ui.legend([
      { intents: ['left', 'right'], text: STR.title.choose },
      { intents: ['jump'], text: STR.title.ok },
    ]);
    this.ui.follow(0, Shore.top);
    this.paint();
    intents.flush();
    music.play(THEME);
    this.events.once(Phaser.Scenes.Events.SHUTDOWN, () => shareSheet.close());
  }

  override update(time: number): void {
    this.shore.update(time);
    this.hero.setFrame(`panic-${Math.floor(time / 70) % 8}`);
    this.logo.y = Shore.top + 44 + Math.round(Math.sin(time / 500) * 2);
    this.cursor.alpha = Math.floor(time / 240) % 2 === 0 ? 1 : 0.5;
    // The browser gives the sound only after a first press: the tune starts as soon as it can.
    music.play(THEME);
    if (shareSheet.isOpen) return;
    // Left goes up the list and Right goes down it.
    const step = (intents.takePress('right') ? 1 : 0) - (intents.takePress('left') ? 1 : 0);
    if (step !== 0) {
      this.selected = (this.selected + step + this.items.length) % this.items.length;
      sfx('blip');
      this.paint();
    }
    const tapped = intents.takeTap();
    if (intents.takePress('jump') || tapped) this.choose();
  }

  private paint(): void {
    this.labels.forEach((l, i) => l.setTint(i === this.selected ? INK.yellow : INK.white));
    this.cursor.y = Shore.top + TOP + this.selected * this.line;
    // The frame shows what RESUME would go on with: where he is, and what he has.
    const kept = this.items[this.selected] === 'resume' ? this.kept : undefined;
    hud.set(kept ? { score: kept.score, lives: kept.lives, stage: String(kept.level).padStart(2, ' '), wave: 0 } : { score: 0, lives: LIVES, stage: ' 1', wave: 0 });
  }

  private choose(): void {
    sfx('confirm');
    const item = this.items[this.selected];
    const kept = this.kept;
    if (item === 'resume' && kept) this.scene.start('Game', { level: kept.level, lives: kept.lives, score: kept.score, from: kept.from, people: kept.people, flawless: kept.flawless } satisfies GameData);
    else if (item === 'share') shareSheet.open({ picture: paintGameCard, text: gameText(GAME_URL), fileName: 'adorninho-tsunami' });
    else if (item === 'album') this.scene.start('Album');
    else if (item === 'tips') this.scene.start('Game', { tip: 0 } satisfies GameData);
    else if (item === 'scores') this.scene.start('Scores', {});
    else if (item === 'story') this.scene.start('Story', { tale: 'intro', next: 'Title' });
    else if (!storage.seenStory()) this.scene.start('Story', { tale: 'intro', next: 'Board' });
    else this.scene.start('Board');
  }
}
