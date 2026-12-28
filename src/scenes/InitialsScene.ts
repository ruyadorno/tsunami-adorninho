import Phaser from 'phaser';
import { music } from '../audio/music';
import { sfx } from '../audio/sfx';
import { THEME } from '../audio/songs';
import { VIEW } from '../config';
import { type Initials, LETTERS, initialsText, startInitials, stepInitials } from '../game/initials';
import { addScore, isoDay } from '../game/leaderboard';
import { intents } from '../input/intents';
import { storage } from '../storage';
import { STR } from '../strings';
import { fitCamera } from '../view';
import { DEPTH } from '../views/actor';
import { Shore } from '../views/shore';
import { INK, Layer } from '../views/ui';
import type { ScoresData } from './ScoresScene';

/** The game that has just ended: its score, how many levels it finished and how many people it brought. */
export interface InitialsData {
  score?: number;
  cleared?: number;
  people?: number;
}

/**
 * After every game: three initials for the board. Left and Right change the letter, Jump
 * confirms. Then the board, with the game's row on it.
 */
export class InitialsScene extends Phaser.Scene {
  private shore!: Shore;
  private score = 0;
  private cleared = 0;
  private people = 0;
  private state: Initials = startInitials();
  private letters: Phaser.GameObjects.BitmapText[] = [];
  private arrows: Phaser.GameObjects.BitmapText[] = [];

  constructor() {
    super('Initials');
  }

  create(data: InitialsData): void {
    this.score = data.score ?? 0;
    this.cleared = data.cleared ?? 0;
    this.people = data.people ?? 0;
    this.state = startInitials(storage.lastName());
    const view = fitCamera(this).setBackgroundColor('#0b2a5c');
    view.lookAt(0, Shore.top);
    this.shore = new Shore(this);
    const ui = new Layer(this, DEPTH.ui);
    ui.shade(0.76);
    ui.text(VIEW / 2, 36, STR.initials.title, INK.yellow);
    ui.text(VIEW / 2, 60, `${STR.initials.score} ${String(this.score).padStart(6, '0')}`);
    this.letters = [0, 1, 2].map((i) => ui.text(VIEW / 2 + (i - 1) * 40, 104, 'A').setScale(3));
    this.arrows = [ui.text(0, 90, '^', INK.yellow), ui.text(0, 136, 'v', INK.yellow)];
    ui.legend([
      { intents: ['left', 'right'], text: STR.initials.letter },
      { intents: ['jump'], text: STR.initials.ok },
    ]);
    ui.follow(0, Shore.top);
    this.paint();
    intents.flush();
  }

  /** The points that leaving now would lose: none once the score is on the board. */
  get atStake(): number {
    return this.state.done ? 0 : this.score;
  }

  override update(time: number): void {
    music.play(THEME);
    this.shore.update(time);
    for (const a of this.arrows) a.alpha = Math.floor(time / 240) % 2 === 0 ? 1 : 0.4;
    const tapped = intents.takeTap();
    if (intents.takePress('left')) this.act('prev');
    if (intents.takePress('right')) this.act('next');
    if (intents.takePress('jump') || tapped) this.act('confirm');
  }

  private act(action: 'prev' | 'next' | 'confirm'): void {
    if (this.state.done) return;
    this.state = stepInitials(this.state, action);
    sfx(action === 'confirm' ? 'confirm' : 'blip');
    this.paint();
    if (!this.state.done) return;
    const entry = { name: initialsText(this.state), score: this.score, date: isoDay() };
    const { board, rank } = addScore(storage.board(), entry);
    storage.saveBoard(board);
    storage.saveLastName(entry.name);
    this.scene.start('Scores', { rank, entry, cleared: this.cleared, people: this.people } satisfies ScoresData);
  }

  private paint(): void {
    this.letters.forEach((l, i) => {
      l.setText(LETTERS[this.state.letters[i]!]!);
      l.setTint(i === this.state.pos ? INK.yellow : i < this.state.pos ? INK.white : INK.dim);
    });
    const x = VIEW / 2 + (this.state.pos - 1) * 40;
    for (const a of this.arrows) a.x = x;
  }
}
