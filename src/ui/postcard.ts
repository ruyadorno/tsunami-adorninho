import { SHOWN_ADDRESS } from '../config';
import { type GameEnd, LEVEL_COUNT, PER_PLACE, type Reached, reachedOf } from '../game/share';
import { STICKER_COLUMNS, STICKER_SIDE } from '../game/stickers';
import { points } from '../game/words';
import { levelByNumber } from '../levels';
import { LANG, STR } from '../strings';

/**
 * The pictures that get shared, painted on a plain canvas so that they can leave the page as a
 * file: the postcard of a game, the card of one sticker, the album, and the card of the game
 * itself. Pixel art is enlarged by whole numbers; the lettering is the frame's own fonts.
 */
const SIDE = 1080;
const PX = 4; // screen pixels of the card per game pixel
const PAPER = '#f7f1e3';
const INK = '#2a2340';
const FADED = '#8a7f6a';
const RED = '#cf3340';
/** One colour a place, for the row of levels: the seafront's sand, the street's lane, the village's roofs. */
const PLACE = ['#f0a020', '#c2503c', '#3f8ed0'] as const;
/** The level whose end each postcard is a picture of. */
const PHOTO: Readonly<Record<Reached, number>> = { seafront: 1, street: 9, village: 16, lighthouse: 21 };
const CROWD = ['banhista', 'turista', 'menina', 'salvavidas', 'vendedor', 'vovo', 'pescador', 'surfista'] as const;

const images = new Map<string, Promise<HTMLImageElement>>();

function load(path: string): Promise<HTMLImageElement> {
  let wait = images.get(path);
  if (!wait) {
    wait = new Promise((resolve, reject) => {
      const im = new Image();
      im.addEventListener('load', () => resolve(im), { once: true });
      im.addEventListener('error', () => reject(new Error(`no picture at ${path}`)), { once: true });
      im.src = import.meta.env.BASE_URL + path;
    });
    images.set(path, wait);
  }
  return wait;
}

interface Box {
  x: number;
  y: number;
  w: number;
  h: number;
}
const atlases = new Map<string, Promise<Record<string, Box>>>();

/** Where each picture of a sheet is on it. */
function frames(sheetName: string): Promise<Record<string, Box>> {
  let wait = atlases.get(sheetName);
  if (!wait) {
    wait = fetch(`${import.meta.env.BASE_URL}assets/sprites/${sheetName}.json`)
      .then((r) => r.json() as Promise<{ frames: Record<string, { frame: Box }> }>)
      .then((data) => Object.fromEntries(Object.entries(data.frames).map(([k, v]) => [k, v.frame])));
    atlases.set(sheetName, wait);
  }
  return wait;
}

/** The fonts are the frame's and may not have been used yet, so a canvas has to ask for them. */
async function fonts(): Promise<void> {
  try {
    await Promise.all([document.fonts.load('80px Lobster'), document.fonts.load('24px "Press Start 2P"')]);
  } catch {
    // the browser's own letters will do
  }
}

function sheet(): { canvas: HTMLCanvasElement; ctx: CanvasRenderingContext2D } {
  const canvas = document.createElement('canvas');
  canvas.width = SIDE;
  canvas.height = SIDE;
  const ctx = canvas.getContext('2d')!;
  ctx.imageSmoothingEnabled = false;
  ctx.fillStyle = PAPER;
  ctx.fillRect(0, 0, SIDE, SIDE);
  ctx.strokeStyle = '#e4dac3';
  ctx.lineWidth = 4;
  ctx.strokeRect(22, 22, SIDE - 44, SIDE - 44);
  ctx.textBaseline = 'alphabetic';
  return { canvas, ctx };
}

const script = (ctx: CanvasRenderingContext2D, size: number): void => void (ctx.font = `${size}px Lobster, cursive`);
const pixel = (ctx: CanvasRenderingContext2D, size: number): void => void (ctx.font = `${size}px "Press Start 2P", monospace`);

/** The game's name and its address along the bottom edge of every card. */
function footer(ctx: CanvasRenderingContext2D): void {
  pixel(ctx, 18);
  ctx.textAlign = 'left';
  ctx.fillStyle = INK;
  ctx.fillText(STR.name.toUpperCase(), 60, SIDE - 52);
  ctx.textAlign = 'right';
  ctx.fillStyle = FADED;
  ctx.fillText(SHOWN_ADDRESS, SIDE - 60, SIDE - 52);
}

/** One picture of a sheet, its feet on (x, y), enlarged as everything on a card is. */
function stamp(ctx: CanvasRenderingContext2D, im: HTMLImageElement, box: Box | undefined, x: number, y: number, feet = 1): void {
  if (!box) return;
  ctx.drawImage(im, box.x, box.y, box.w, box.h, Math.round(x - (box.w * PX) / 2), Math.round(y - box.h * feet * PX), box.w * PX, box.h * PX);
}

/**
 * The photograph of a postcard: the deck a place's levels end on, the last of the wave at the
 * top of it, and Adorninho on the planks with `crowd` people cheering round him.
 */
async function photo(ctx: CanvasRenderingContext2D, reached: Reached, crowd: number, x: number, y: number, w: number, h: number): Promise<void> {
  const where = { level: PHOTO[reached], finish: levelByNumber(PHOTO[reached]).finish };
  const [ground, wash, him, people, hisFrames, theirFrames] = await Promise.all([
    load(`assets/scenery/level-${where.level}.png`),
    load('assets/sprites/wash.png'),
    load('assets/sprites/adorninho.png'),
    load('assets/sprites/people.png'),
    frames('adorninho'),
    frames('people'),
  ]);
  const top = where.finish - 74;
  ctx.save();
  ctx.beginPath();
  ctx.rect(x, y, w * PX, h * PX);
  ctx.clip();
  ctx.drawImage(ground, 0, top, w, h, x, y, w * PX, h * PX);
  // The low water the wave leaves, short of the deck: the last frame of the wash, its front row 80.
  ctx.drawImage(wash, 0, 12 * 114, 240, 112, x, y + (where.finish - 16 - 80 - top) * PX, 240 * PX, 112 * PX);
  const feet = 65 / 72;
  const deck = y + (where.finish + 58 - top) * PX;
  for (let k = 0; k < Math.min(crowd, CROWD.length); k++) {
    const side = k % 2 === 0 ? -1 : 1;
    const px = x + (w / 2 + side * (26 + Math.floor(k / 2) * 22)) * PX;
    stamp(ctx, people, theirFrames[`${CROWD[k]}-cheer-${k % 2 === 0 ? 1 : 3}`], px, deck - Math.floor(k / 2) * 4 * PX + 7 * PX, feet);
  }
  stamp(ctx, him, hisFrames['celebrate-2'], x + (w / 2) * PX, deck + 10 * PX, feet);
  ctx.restore();
  ctx.strokeStyle = INK;
  ctx.lineWidth = 6;
  ctx.strokeRect(x, y, w * PX, h * PX);
}

/** The game's name in the script of its title, as a stamp across the corner of a photograph. */
function gameName(ctx: CanvasRenderingContext2D, x: number, y: number, size: number): void {
  script(ctx, size);
  ctx.textAlign = 'center';
  ctx.lineJoin = 'round';
  ctx.strokeStyle = '#ffffff';
  ctx.lineWidth = size / 5;
  ctx.strokeText(STR.name, x, y);
  ctx.fillStyle = RED;
  ctx.fillText(STR.name, x, y);
}

/** The twenty-one levels as boxes, a colour a place: filled for each one finished. */
function levels(ctx: CanvasRenderingContext2D, cleared: number, y: number): void {
  const box = 36;
  const gap = 6;
  const group = 20;
  const total = LEVEL_COUNT * box + (LEVEL_COUNT - 3) * gap + 2 * group;
  let x = (SIDE - total) / 2;
  pixel(ctx, 16);
  ctx.textAlign = 'center';
  for (let n = 0; n < LEVEL_COUNT; n++) {
    const colour = PLACE[Math.floor(n / PER_PLACE)]!;
    ctx.lineWidth = 4;
    ctx.strokeStyle = colour;
    ctx.fillStyle = n < cleared ? colour : PAPER;
    ctx.fillRect(x, y, box, box);
    ctx.strokeRect(x, y, box, box);
    ctx.fillStyle = n < cleared ? '#ffffff' : colour;
    ctx.fillText(String(n + 1), x + box / 2 + 1, y + box / 2 + 8);
    x += box + (n % PER_PLACE === PER_PLACE - 1 ? group : gap);
  }
}

/** A game's postcard: where it got to, who signed it, the points and the people. */
export async function paintRunCard(end: GameEnd): Promise<HTMLCanvasElement> {
  await fonts();
  const { canvas, ctx } = sheet();
  const reached = reachedOf(end.cleared);
  await photo(ctx, reached, Math.max(2, Math.min(8, end.people)), 60, 60, 240, 150);
  gameName(ctx, SIDE / 2, 150, 76);
  pixel(ctx, 30);
  ctx.textAlign = 'left';
  ctx.fillStyle = FADED;
  ctx.fillText(STR.share.card.score, 60, 730);
  ctx.textAlign = 'right';
  ctx.fillText(STR.share.card.people, SIDE - 60, 730);
  pixel(ctx, 64);
  ctx.textAlign = 'left';
  ctx.fillStyle = INK;
  ctx.fillText(points(end.score, STR.thousands), 60, 812);
  ctx.textAlign = 'right';
  ctx.fillStyle = RED;
  ctx.fillText(String(end.people), SIDE - 60, 812);
  pixel(ctx, 30);
  ctx.textAlign = 'center';
  ctx.fillStyle = INK;
  ctx.fillText(end.name, SIDE / 2, 800);
  levels(ctx, end.cleared, 870);
  footer(ctx);
  return canvas;
}

/** The card that shares the game itself: the beach, the wave and the name. */
export async function paintGameCard(): Promise<HTMLCanvasElement> {
  await fonts();
  const { canvas, ctx } = sheet();
  const [ground, wave, him, hisFrames, logo] = await Promise.all([
    load('assets/scenery/level-1.png'),
    load('assets/sprites/wave.png'),
    load('assets/sprites/adorninho.png'),
    frames('adorninho'),
    load(LANG === 'en' ? 'assets/scenery/title-logo.png' : `assets/scenery/title-logo-${LANG}.png`),
  ]);
  const x = 60;
  const y = 60;
  ctx.save();
  ctx.beginPath();
  ctx.rect(x, y, 240 * PX, 210 * PX);
  ctx.clip();
  ctx.drawImage(ground, 0, 200, 240, 210, x, y, 240 * PX, 210 * PX);
  ctx.fillStyle = '#063f8c';
  ctx.fillRect(x, y, 240 * PX, 40 * PX);
  ctx.drawImage(wave, 0, 0, 240, 112, x, y + 30 * PX, 240 * PX, 112 * PX);
  stamp(ctx, him, hisFrames['panic-2'], x + 120 * PX, y + 196 * PX, 65 / 72);
  ctx.drawImage(logo, 0, 0, logo.width, logo.height, Math.round(x + (240 * PX - logo.width * PX) / 2), y + 6 * PX, logo.width * PX, logo.height * PX);
  ctx.restore();
  ctx.strokeStyle = INK;
  ctx.lineWidth = 6;
  ctx.strokeRect(x, y, 240 * PX, 210 * PX);
  footer(ctx);
  return canvas;
}

/** One sticker, large, with its name and how it is earned. */
export async function paintStickerCard(card: { index: number; name: string; how: string; count: number; total: number }): Promise<HTMLCanvasElement> {
  await fonts();
  const { canvas, ctx } = sheet();
  const stickers = await load('assets/sprites/stickers.png');
  const big = 14;
  const side = STICKER_SIDE * big;
  ctx.drawImage(stickers, (card.index % STICKER_COLUMNS) * STICKER_SIDE, Math.floor(card.index / STICKER_COLUMNS) * STICKER_SIDE, STICKER_SIDE, STICKER_SIDE, (SIDE - side) / 2, 90, side, side);
  script(ctx, 84);
  ctx.textAlign = 'center';
  ctx.fillStyle = RED;
  ctx.fillText(card.name, SIDE / 2, 760);
  ctx.font = '600 34px Fredoka, system-ui, sans-serif';
  ctx.fillStyle = INK;
  ctx.fillText(card.how, SIDE / 2, 830, SIDE - 140);
  pixel(ctx, 24);
  ctx.fillStyle = FADED;
  ctx.fillText(`${STR.share.card.stickers} ${card.count}/${card.total}`, SIDE / 2, 920);
  footer(ctx);
  return canvas;
}

/** The whole album: every sticker in its place, the ones not earned yet as empty squares. */
export async function paintAlbumCard(have: readonly boolean[]): Promise<HTMLCanvasElement> {
  await fonts();
  const { canvas, ctx } = sheet();
  const stickers = await load('assets/sprites/stickers.png');
  const big = 4;
  const side = STICKER_SIDE * big;
  const gap = 24;
  const left = (SIDE - STICKER_COLUMNS * side - (STICKER_COLUMNS - 1) * gap) / 2;
  script(ctx, 84);
  ctx.textAlign = 'center';
  ctx.fillStyle = RED;
  ctx.fillText(STR.name, SIDE / 2, 140);
  have.forEach((earned, i) => {
    const x = left + (i % STICKER_COLUMNS) * (side + gap);
    const y = 200 + Math.floor(i / STICKER_COLUMNS) * (side + gap);
    if (earned) ctx.drawImage(stickers, (i % STICKER_COLUMNS) * STICKER_SIDE, Math.floor(i / STICKER_COLUMNS) * STICKER_SIDE, STICKER_SIDE, STICKER_SIDE, x, y, side, side);
    else {
      ctx.strokeStyle = '#d8cdb4';
      ctx.lineWidth = 4;
      ctx.setLineDash([12, 10]);
      ctx.strokeRect(x + 8, y + 8, side - 16, side - 16);
      ctx.setLineDash([]);
    }
  });
  pixel(ctx, 30);
  ctx.fillStyle = INK;
  ctx.fillText(`${STR.share.card.stickers} ${have.filter(Boolean).length}/${have.length}`, SIDE / 2, 960);
  footer(ctx);
  return canvas;
}
