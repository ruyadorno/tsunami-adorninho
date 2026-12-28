import Phaser from 'phaser';
import { music } from '../audio/music';
import { sfx } from '../audio/sfx';
import { THEME } from '../audio/songs';
import { GAME_URL, VIEW } from '../config';
import { BOARD_SHOWN, type ScoreEntry, shortDate } from '../game/leaderboard';
import { type Dare, type GameEnd, gameEndText } from '../game/share';
import { fill, points } from '../game/words';
import { intents } from '../input/intents';
import { storage } from '../storage';
import { STR } from '../strings';
import { paintRunCard } from '../ui/postcard';
import { shareSheet } from '../ui/share';
import { fitCamera } from '../view';
import { DEPTH } from '../views/actor';
import { Shore } from '../views/shore';
import { INK, Layer } from '../views/ui';

export interface ScoresData {
  rank?: number;
  entry?: ScoreEntry;
  /** How far the game that just ended got, and how many people it brought, for its postcard. */
  cleared?: number;
  people?: number;
}

/**
 * The board: the ten best games on this device. A game outside the ten is shown below with its
 * rank. Straight after a game, it can be shared from here as a postcard.
 */
export class ScoresScene extends Phaser.Scene {
  private shore!: Shore;
  private mine: Phaser.GameObjects.BitmapText[] = [];
  private age = 0;
  /** The game that just ended, when the board is shown after one. */
  private end?: GameEnd;
  /** The friend's dare this game answered. */
  private beaten?: Dare;

  constructor() {
    super('Scores');
  }

  create(data: ScoresData): void {
    const view = fitCamera(this).setBackgroundColor('#0b2a5c');
    view.lookAt(0, Shore.top);
    this.shore = new Shore(this);
    const ui = new Layer(this, DEPTH.ui);
    ui.shade(0.8);
    ui.text(VIEW / 2, 12, STR.scores.title, INK.yellow);
    this.mine = [];
    this.age = 0;
    this.end = data.entry ? { name: data.entry.name, score: data.entry.score, cleared: data.cleared ?? 0, people: data.people ?? 0 } : undefined;

    // A friend's dare stands over the board until a game beats it.
    const dare = storage.dare();
    this.beaten = dare && this.end && this.end.score > dare.score ? dare : undefined;
    if (this.beaten) storage.saveDare(undefined);
    if (dare) {
      const line = this.beaten ? fill(STR.dare.beaten, { name: dare.name }) : fill(STR.dare.open, { name: dare.name, score: points(dare.score, STR.thousands) });
      ui.text(VIEW / 2, 25, line, this.beaten ? INK.yellow : INK.pink, 'tiny');
    }

    const row = (y: number, rank: number, e: ScoreEntry, highlight: boolean): void => {
      const tint = highlight ? INK.yellow : rank <= 3 ? INK.white : INK.dim;
      const cells = [
        ui.text(42, y, String(rank), tint, 'arcade', 1),
        ui.text(52, y, e.name, tint, 'arcade', 0),
        ui.text(88, y, String(e.score).padStart(6, '0'), tint, 'arcade', 0),
        ui.text(150, y, shortDate(e.date, STR.months), tint, 'arcade', 0),
      ];
      if (highlight) this.mine.push(...cells);
    };

    const board = storage.board();
    if (board.length === 0) ui.text(VIEW / 2, 100, STR.scores.empty, INK.dim);
    board.slice(0, BOARD_SHOWN).forEach((e, i) => row(38 + i * 15, i + 1, e, data.rank === i + 1));
    if (data.entry && data.rank !== undefined && data.rank > BOARD_SHOWN) {
      ui.text(VIEW / 2, 38 + BOARD_SHOWN * 15 - 2, '. . .', INK.dim, 'tiny');
      row(38 + BOARD_SHOWN * 15 + 8, data.rank, data.entry, true);
    }
    ui.legend(
      this.end
        ? [
            { intents: ['left'], text: STR.scores.share },
            { intents: ['jump'], text: STR.scores.back },
          ]
        : [{ intents: ['jump'], text: STR.scores.back }],
    );
    ui.follow(0, Shore.top);
    intents.flush();
    this.events.once(Phaser.Scenes.Events.SHUTDOWN, () => shareSheet.close());
  }

  override update(time: number, deltaMs: number): void {
    music.play(THEME);
    this.shore.update(time);
    this.age += deltaMs / 1000;
    for (const t of this.mine) t.alpha = Math.floor(time / 200) % 2 === 0 ? 1 : 0.55;
    if (shareSheet.isOpen) return;
    const tapped = intents.takeTap();
    const left = intents.takePress('left');
    const leave = [intents.takePress('jump'), intents.takePress('right')].some(Boolean) || tapped || (left && !this.end);
    if (this.age <= 0.4) return;
    if (left && this.end) {
      sfx('confirm');
      const end = this.end;
      shareSheet.open({ picture: () => paintRunCard(end), text: gameEndText(end, GAME_URL, this.beaten), fileName: `adorninho-${end.name.toLowerCase()}-${end.score}` });
    } else if (leave) {
      sfx('confirm');
      this.scene.start('Title');
    }
  }
}
