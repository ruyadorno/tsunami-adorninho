import Phaser from 'phaser';
import { DEBUG } from '../app';
import { STICKER_SIDE } from '../game/stickers';
import { LEVELS } from '../levels';
import { LANG, STR } from '../strings';
import { WASH_SHEET, WAVE_SHEET } from '../views/water';

/** Loads what every other scene needs, then hands over. */
export class BootScene extends Phaser.Scene {
  constructor() {
    super('Boot');
  }

  preload(): void {
    this.load.setPath('assets');
    this.load.bitmapFont('arcade', 'fonts/arcade.png', 'fonts/arcade.xml');
    this.load.bitmapFont('tiny', 'fonts/tiny.png', 'fonts/tiny.xml');
    this.load.atlas('adorninho', 'sprites/adorninho.png', 'sprites/adorninho.json');
    this.load.atlas('people', 'sprites/people.png', 'sprites/people.json');
    this.load.atlas('things', 'sprites/things.png', 'sprites/things.json');
    this.load.spritesheet('stickers', 'sprites/stickers.png', { frameWidth: STICKER_SIDE, frameHeight: STICKER_SIDE });
    this.load.spritesheet(WAVE_SHEET.key, 'sprites/wave.png', { frameWidth: WAVE_SHEET.w, frameHeight: WAVE_SHEET.h, spacing: WAVE_SHEET.gap });
    this.load.spritesheet(WASH_SHEET.key, 'sprites/wash.png', { frameWidth: WASH_SHEET.w, frameHeight: WASH_SHEET.h, spacing: WASH_SHEET.gap });
    this.load.image('sea', 'scenery/sea.png');
    this.load.image('rain', 'scenery/rain.png');
    this.load.image('wind', 'scenery/wind.png');
    this.load.image('beam', 'scenery/beam.png');
    this.load.image('farol', 'scenery/farol.png');
    this.load.image('farol-lights', 'scenery/farol-lights.png');
    STR.story.ending.forEach((_, k) => this.load.image(`ending-${k + 1}`, `scenery/ending-${k + 1}.png`));
    for (const level of LEVELS) this.load.image(`level-${level.n}`, `scenery/level-${level.n}.png`);
    // The title is lettered once for each language; English has the plain name.
    this.load.image('title-logo', LANG === 'en' ? 'scenery/title-logo.png' : `scenery/title-logo-${LANG}.png`);
  }

  create(): void {
    // `?level`, `?bot` and `?debug` go straight into a level.
    const params = new URLSearchParams(location.search);
    if (params.has('tip')) this.scene.start('Game', { tip: Number(params.get('tip')) || 0 });
    else if (DEBUG && params.has('scene')) this.scene.start(params.get('scene') ?? 'Title', { tale: params.get('tale') ?? 'intro', people: 8 });
    else if (params.has('level') || params.has('bot') || (DEBUG && !params.has('title'))) this.scene.start('Game', { level: Number(params.get('level')) || 1 });
    else this.scene.start('Title');
  }
}
