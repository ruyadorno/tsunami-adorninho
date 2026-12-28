import Phaser from 'phaser';
import { audio } from './audio/engine';
import { GAME_TITLE, HOME_URL } from './config';
import { bindInputs } from './input/bind';
import { intents } from './input/intents';
import { parseDare } from './game/share';
import { AlbumScene } from './scenes/AlbumScene';
import { BoardScene } from './scenes/BoardScene';
import { BootScene } from './scenes/BootScene';
import { GameScene } from './scenes/GameScene';
import { InitialsScene } from './scenes/InitialsScene';
import { ScoresScene } from './scenes/ScoresScene';
import { StoryScene } from './scenes/StoryScene';
import { TitleScene } from './scenes/TitleScene';
import { DEBUG, app } from './app';
import { storage } from './storage';
import { setupFrame } from './ui/frame';
import { setupOverlay } from './ui/overlay';
import { setupShareSheet } from './ui/share';
import { viewSizeInDevicePixels, watchViewSize } from './view';

const frame = setupFrame();
bindInputs(intents, frame);
setupOverlay(frame.view);
setupShareSheet(frame.view, intents);
// A friend's score in the address is a dare: it is kept until a game beats it.
const dare = parseDare(location.search);
if (dare) storage.saveDare(dare);
app.soundOn = storage.sound();
app.musicOn = storage.music();

const size = viewSizeInDevicePixels(frame.view);

const game = new Phaser.Game({
  type: Phaser.AUTO,
  title: GAME_TITLE,
  url: HOME_URL,
  backgroundColor: '#000000',
  render: { smoothPixelArt: true },
  input: { activePointers: 3 },
  audio: { noAudio: true }, // sound is synthesized in src/audio, not played by Phaser
  scale: {
    parent: frame.view,
    mode: Phaser.Scale.NONE,
    width: size,
    height: size,
    zoom: 1 / (window.devicePixelRatio || 1),
  },
  scene: [BootScene, TitleScene, BoardScene, GameScene, StoryScene, InitialsScene, ScoresScene, AlbumScene],
});

watchViewSize(game, frame.view);
// `?debug` hands the game to the console, and to scripts that drive it for a picture or a check.
if (DEBUG) (window as unknown as { game?: Phaser.Game }).game = game;

frame.pause.addEventListener('click', () => app.setPaused(!app.paused));
frame.options.addEventListener('click', () => app.setPaused(!app.paused));
frame.sound.addEventListener('click', () => app.setSound(!app.soundOn));

const playing = (): GameScene | undefined => (game.scene.isActive('Game') ? (game.scene.getScene('Game') as GameScene) : undefined);
const signing = (): InitialsScene | undefined => (game.scene.isActive('Initials') ? (game.scene.getScene('Initials') as InitialsScene) : undefined);
app.atStake = () => playing()?.atStake ?? signing()?.atStake ?? 0;
app.inPhase = () => playing()?.restart !== undefined;

let wasPaused = false;
const sync = (): void => {
  frame.setPauseIcon(app.paused);
  frame.setSoundIcon(app.soundOn);
  audio.setSound(app.soundOn);
  audio.setMusic(app.musicOn);
  audio.setDucked(app.paused);
  storage.saveSound(app.soundOn);
  storage.saveMusic(app.musicOn);
  if (app.paused) {
    intents.releaseAll();
    game.pause();
  } else {
    // What was pressed while the menu was up was not meant for him.
    if (wasPaused) intents.flush();
    game.resume();
  }
  wasPaused = app.paused;
};
app.onChange(sync);
frame.setSoundIcon(app.soundOn);

// Browsers only allow sound after a tap or a key press, so the first one switches it on. A finger
// landing is not yet a tap to them, only a finger lifting is, so both ends of a press ask: on a
// phone the sound comes on as the first press ends, and with a mouse or a key as it begins. Every
// press asks, because a phone can take the sound away again (`src/audio/engine.ts`).
const unlock = (e: Event): void => {
  const landing = e.type === 'pointerdown' && (e as PointerEvent).pointerType !== 'mouse';
  const made = audio.ctx;
  audio.unlock(!landing);
  if (audio.ctx !== made) {
    audio.setSound(app.soundOn);
    audio.setMusic(app.musicOn);
  }
};
for (const type of ['pointerdown', 'pointerup', 'touchend', 'click', 'keydown'] as const) {
  window.addEventListener(type, unlock, { capture: true, passive: true });
}
// Out of sight, the sound stops; back in sight, it starts again, or at the next press.
const seen = (): void => {
  if (document.hidden) audio.away();
  else audio.returned();
};
document.addEventListener('visibilitychange', seen);
window.addEventListener('pageshow', seen);

// Nobody plays a game they cannot see: a hidden page or another window pauses a run, and the
// menu is there when the player comes back.
const lookAway = (): void => {
  if (playing()?.playing) app.setPaused(true);
};
document.addEventListener('visibilitychange', () => {
  if (document.hidden) lookAway();
});
window.addEventListener('blur', lookAway);

// The pause menu can restart the level or go back to the title, whatever scene is up.
app.onCommand((c) => {
  const again = playing()?.restart;
  // Stopped through the manager, at once: a scene's own `stop` waits for the next frame, and would
  // stop the level that RESTART has only just started.
  for (const s of game.scene.getScenes(true)) game.scene.stop(s.scene.key);
  intents.flush();
  if (c === 'restart' && again) game.scene.start('Game', again);
  else game.scene.start('Title');
});
window.addEventListener('keydown', (e) => {
  if (e.code === 'KeyP' || e.code === 'Escape') app.setPaused(!app.paused);
});

if (import.meta.hot) {
  import.meta.hot.dispose(() => game.destroy(true));
}
