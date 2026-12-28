import type Phaser from 'phaser';
import { sfx } from '../audio/sfx';
import { VIEW } from '../config';
import { type StickerId, stickerIndex } from '../game/stickers';
import { STR } from '../strings';
import { STICKER } from '../tuning';
import { INK } from './ui';

const SLIDE = 0.22; // seconds to slide in, and to slide out

/**
 * A sticker just earned: it slides into the top right corner of the view with its name, stays
 * a moment and slides out. Several earned at once take turns.
 */
export class StickerToast {
  private queue: StickerId[] = [];
  private timer = 0;
  private readonly picture: Phaser.GameObjects.Image;
  private readonly plate: Phaser.GameObjects.Rectangle;
  private readonly title: Phaser.GameObjects.BitmapText;
  private readonly name: Phaser.GameObjects.BitmapText;

  constructor(scene: Phaser.Scene, depth: number) {
    this.plate = scene.add.rectangle(0, 0, 10, 22, INK.dark, 0.9).setOrigin(1, 0).setStrokeStyle(1, 0xffd23a, 1).setDepth(depth);
    this.picture = scene.add.image(0, 0, 'stickers', 0).setOrigin(1, 0).setDepth(depth + 0.1);
    this.title = scene.add.bitmapText(0, 0, 'tiny', STR.album.got).setOrigin(1, 0).setTint(INK.yellow).setDepth(depth + 0.1);
    this.name = scene.add.bitmapText(0, 0, 'tiny', '').setOrigin(1, 0).setTint(INK.white).setDepth(depth + 0.1);
    this.show(false);
  }

  /** Stickers to announce, in order. */
  push(ids: readonly StickerId[]): void {
    this.queue.push(...ids);
  }

  private show(on: boolean): void {
    for (const o of [this.plate, this.picture, this.title, this.name]) o.setVisible(on);
  }

  private next(): void {
    const id = this.queue.shift();
    if (!id) return;
    this.picture.setFrame(stickerIndex(id));
    this.name.setText(STR.stickers[id].name.toUpperCase());
    this.plate.setSize(Math.max(this.title.width, this.name.width) + 12 + this.picture.width / 2, 22);
    this.timer = STICKER.toast;
    this.show(true);
    sfx('sticker');
  }

  /** `camY` is the top of the view in the level, and `top` how far down the view the toast stands. */
  update(dt: number, camY: number, top = 148): void {
    if (this.timer <= 0) {
      if (this.queue.length === 0) return;
      this.next();
    } else {
      this.timer -= dt;
      if (this.timer <= 0) {
        this.show(false);
        return;
      }
    }
    // In from the right edge, and out the same way.
    const since = STICKER.toast - this.timer;
    const t = Math.min(1, since / SLIDE, this.timer / SLIDE);
    const off = (1 - t * t * (3 - 2 * t)) * 150;
    const right = VIEW - 3 + off;
    const y = camY + top;
    this.picture.setPosition(right, y - 6);
    this.plate.setPosition(right - this.picture.width / 2, y);
    this.title.setPosition(right - this.picture.width - 4, y + 3);
    this.name.setPosition(right - this.picture.width - 4, y + 12);
  }
}
