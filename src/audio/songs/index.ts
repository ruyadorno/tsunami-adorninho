import type { Level } from '../../game/level';
import type { Song } from '../notes';
import { buildBaiao, buildCoco, buildFrevo, buildMaracatu, buildSamba } from './tsunami';

/** The tune of the title and of every screen around the game. */
export const THEME: Song = buildFrevo();

/** The tune of each place a level can end in. */
export const PLACE_SONG: Readonly<Record<Level['place'], Song>> = {
  seafront: buildSamba(),
  street: buildBaiao(),
  village: buildCoco(),
  lighthouse: buildMaracatu(),
};

/** The tune of a level, which goes by where the level ends. */
export function songOf(level: Level): Song {
  return PLACE_SONG[level.place];
}
