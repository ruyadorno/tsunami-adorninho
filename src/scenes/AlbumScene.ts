import Phaser from 'phaser';
import { music } from '../audio/music';
import { sfx } from '../audio/sfx';
import { THEME } from '../audio/songs';
import { GAME_URL, VIEW } from '../config';
import { stickerText } from '../game/share';
import { type Album, STICKERS, STICKER_COLUMNS, STICKER_SIDE, countStickers, isSecret } from '../game/stickers';
import { fill } from '../game/words';
import { intents } from '../input/intents';
import { storage } from '../storage';
import { STR } from '../strings';
import { paintAlbumCard, paintStickerCard } from '../ui/postcard';
import { shareSheet } from '../ui/share';
import { fitCamera } from '../view';
import { DEPTH } from '../views/actor';
import { Shore } from '../views/shore';
import { INK, Layer } from '../views/ui';

const LEFT = 19;
const TOP = 19;
const STEP = STICKER_SIDE + 3;
const ROWS = Math.ceil(STICKERS.length / STICKER_COLUMNS);
/** After the stickers, the cursor goes to the two words under them. */
const SHARE = STICKERS.length;
const BACK = STICKERS.length + 1;
const PLACES = STICKERS.length + 2;

/**
 * The sticker album: every sticker of the game on one page. One that is not earned yet is a
 * dark outline, a secret one a question mark. Left and Right move, Jump shows the sticker to
 * share it.
 */
export class AlbumScene extends Phaser.Scene {
  private shore!: Shore;
  private album: Album = {};
  private at = 0;
  private frame!: Phaser.GameObjects.Rectangle;
  private name!: Phaser.GameObjects.BitmapText;
  private how!: Phaser.GameObjects.BitmapText;
  private words: Phaser.GameObjects.BitmapText[] = [];

  constructor() {
    super('Album');
  }

  create(): void {
    const view = fitCamera(this).setBackgroundColor('#0b2a5c');
    view.lookAt(0, Shore.top);
    this.shore = new Shore(this);
    const ui = new Layer(this, DEPTH.ui);
    ui.shade(0.86);
    this.album = storage.album();
    this.at = 0;
    ui.text(VIEW / 2, 6, `${STR.album.title} ${countStickers(this.album)}/${STICKERS.length}`, INK.yellow);

    STICKERS.forEach((s, i) => {
      const x = LEFT + (i % STICKER_COLUMNS) * STEP;
      const y = TOP + Math.floor(i / STICKER_COLUMNS) * STEP;
      if (this.album[s.id] !== undefined) {
        ui.add(this.add.image(x, y, 'stickers', i).setOrigin(0, 0));
      } else if (isSecret(s.id)) {
        ui.add(this.add.rectangle(x + 1, y + 1, STICKER_SIDE - 2, STICKER_SIDE - 2, 0x1c1440).setOrigin(0, 0).setStrokeStyle(1, 0x4a3a98));
        ui.text(x + STICKER_SIDE / 2, y + 15, '?', 0x6a5ab8);
      } else {
        // Not earned yet: the sticker's place in the album, with its picture as a shadow.
        ui.add(this.add.image(x, y, 'stickers', i).setOrigin(0, 0).setTint(0x2a2058).setTintMode(Phaser.TintModes.FILL).setAlpha(0.9));
        ui.add(this.add.image(x, y, 'stickers', i).setOrigin(0, 0).setAlpha(0.14));
      }
    });
    this.frame = ui.add(this.add.rectangle(0, 0, STICKER_SIDE + 2, STICKER_SIDE + 2).setOrigin(0, 0).setStrokeStyle(1, INK.yellow), DEPTH.ui + 1);

    const under = TOP + ROWS * STEP;
    this.name = ui.text(VIEW / 2, under + 1, '', INK.white);
    this.how = ui.text(VIEW / 2, under + 12, '', INK.dim, 'tiny').setMaxWidth(VIEW - 24).setCenterAlign();
    this.words = [ui.text(LEFT, 212, STR.title.share, INK.white, 'arcade', 0), ui.text(VIEW - LEFT, 212, STR.album.back, INK.white, 'arcade', 1)];
    ui.legend([
      { intents: ['left', 'right'], text: STR.album.choose },
      { intents: ['jump'], text: STR.album.ok },
    ]);
    ui.follow(0, Shore.top);
    this.paint();
    intents.flush();
    this.events.once(Phaser.Scenes.Events.SHUTDOWN, () => shareSheet.close());
  }

  override update(time: number): void {
    music.play(THEME);
    this.shore.update(time);
    this.frame.setAlpha(Math.floor(time / 240) % 2 === 0 ? 1 : 0.45);
    if (shareSheet.isOpen) return;
    const step = (intents.takePress('right') ? 1 : 0) - (intents.takePress('left') ? 1 : 0);
    if (step !== 0) {
      this.at = (this.at + step + PLACES) % PLACES;
      sfx('blip');
      this.paint();
    }
    if (intents.takePress('jump')) this.choose();
    intents.takeTap();
  }

  private paint(): void {
    const sticker = STICKERS[this.at];
    this.frame.setVisible(sticker !== undefined);
    this.words.forEach((w, i) => w.setTint(this.at === SHARE + i ? INK.yellow : INK.white));
    if (!sticker) {
      this.name.setText('');
      this.how.setText('');
      return;
    }
    this.frame.setPosition(LEFT + (this.at % STICKER_COLUMNS) * STEP - 1, Shore.top + TOP + Math.floor(this.at / STICKER_COLUMNS) * STEP - 1);
    const earned = this.album[sticker.id] !== undefined;
    const hidden = !earned && isSecret(sticker.id);
    this.name.setText(hidden ? STR.album.secret : STR.stickers[sticker.id].name.toUpperCase()).setTint(earned ? INK.yellow : INK.white);
    this.how.setText(hidden ? STR.album.secretHow : STR.stickers[sticker.id].how.toUpperCase());
  }

  private choose(): void {
    const count = countStickers(this.album);
    if (this.at === BACK) {
      sfx('confirm');
      this.scene.start('Title');
    } else if (this.at === SHARE) {
      sfx('confirm');
      shareSheet.open({
        picture: () => paintAlbumCard(STICKERS.map((s) => this.album[s.id] !== undefined)),
        text: `${fill(STR.share.album, { count, total: STICKERS.length })} ${STR.share.play} ${GAME_URL}`,
        fileName: 'adorninho-album',
      });
    } else {
      const sticker = STICKERS[this.at]!;
      // A sticker that is not in the album yet has nothing to show.
      if (this.album[sticker.id] === undefined) return;
      sfx('confirm');
      const words = STR.stickers[sticker.id];
      shareSheet.open({
        // A secret sticker keeps its secret when it is shown to somebody else.
        picture: () => paintStickerCard({ index: this.at, name: words.name, how: isSecret(sticker.id) ? STR.album.secretHow : words.how, count, total: STICKERS.length }),
        text: stickerText(words.name, count, STICKERS.length, GAME_URL),
        fileName: `adorninho-sticker-${sticker.id}`,
      });
    }
  }
}
