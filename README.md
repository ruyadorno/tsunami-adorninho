# Adorninho against the Tsunami 2

A remake of the 2007 Flash game, for the same three-button console as
[Adorninho's Escape](https://github.com/ruyadorno/fuga-de-adorninho), whose stack it shares:
Phaser 4, TypeScript and Vite. Adorninho runs down the beach toward you with the wave behind him,
wakes the people who have not noticed it, and leads them in a line to high ground.

The first level is playable. The other eleven, and what goes around them (the board of levels,
tips, the sticker album, sharing, the best runs), are still to be built.

<p align="center">
  <img src="docs/design/direction-a-beach.png" alt="Adorninho runs toward the viewer with a line of people behind him and the wave behind them" width="360">
  <img src="docs/design/adorninho-steering.gif" alt="Adorninho steering down the beach" width="360">
</p>

## Playing and building

```sh
npm install
npm run dev        # the game at http://localhost:5173
npm test           # the unit tests
npm run lint && npm run typecheck && npm test && npm run build   # before a commit
```

Left, Jump and Right are the blue, yellow and green buttons, or A, S, D, or the arrows and Space.
Hold a side to carve, press Jump to hop (hold it to go higher), press the same side twice to spin,
Jump again in the air for a front flip, and Jump during a spin for a long leap. Run close to
somebody to wake them: everything pays once more for each person behind you.

In the address, `?level` goes straight into the level, `?bot` lets the test bot play it, `?debug`
hands the game to the console as `window.game`, and `?lang=pt` or `?lang=fr` picks a language.

- `src/game/` is the game with no picture in it: `run.ts` holds the rules of a run (his moves, the wave, the line, what things do, what it all pays), `level.ts` what a level is made of, `pose.ts` which picture shows what he is doing, `bot.ts` a player that follows a written way through a level.
- `src/levels/` holds the levels as data, and in `ways.ts` a way through each that the tests play.
- `src/scenes/` and `src/views/` draw it with Phaser: the title, the level with its start card and its count, the wave.
- `src/ui/`, `src/input/`, `src/audio/` and `index.html` are the console: the frame, the displays, the three buttons, the pause menu and the synthesized sound, as in Escape.
- `src/tuning.ts` has every speed, height and timing window, and `src/strings/` every word in English, Portuguese and French.
- `tools/art/build_game.py` paints what the game loads into `public/assets`.

## The art study

Adorninho is the Escape game's own posable model (`tools/art/adorninho.py`, `sdf.py`, `anims.py`,
copied from that game), turned for this game's camera: in front of him and a little above, so
that he runs toward the viewer with the wave behind him.

```sh
python3 tools/art/build_topdown.py                 # every frame of td_anims.py into tools/art/out/frames (about three seconds a frame on four cores)
FUGA=../fuga-de-adorninho python3 tools/art/mock_tsunami.py   # the mock screens, the pose sheet and the steering GIF into tools/art/out/mock
FUGA=../fuga-de-adorninho python3 tools/art/mock_levels.py    # the moves card, three whole levels as maps, the board, the start card and the finish count
node tools/art/console_shots.cjs                   # each mock screen inside the Escape game's frame (needs that game's dev server on port 5199, and Playwright)
FUGA=../fuga-de-adorninho python3 tools/art/build_game.py     # what the game loads: the sprite sheets, the wave, the ground of each level, the title
```

- `tools/art/topdown.py` adds a heading, a head turn, a lean and a somersault to an Escape pose and renders it from the new camera.
- `tools/art/td_anims.py` holds his moves (the run in five steering states, the wave at his heels, the jump, the spin, the front flip, the long leap, eight ways, and more) and the people of the beach, who are the same model in other colours.
- `tools/art/mock_tsunami.py` paints the sand, the wave, the crates, the avenue and the title. The beach's furniture and the traffic in the mocks are the Escape game's sprites, read from a checkout of it (`FUGA`), as stand-ins.
- `tools/art/mock_levels.py` paints what the design settled on after the first round: six moves on three buttons, twelve short levels that all start on the beach and end at the seafront, the street market or the village, and the flood that leaves tall things standing.
- The pixel fonts come from `node_modules/@fontsource`, as in Escape.

`docs/design/` keeps the pictures that came out.

<p align="center">
  <img src="docs/design/skill-moves.gif" alt="The spin, the front flip and the long leap with the buttons that make them" width="720">
</p>

## License

The code is under the PolyForm Noncommercial License 1.0.0 and the content (art, music, levels,
texts and Adorninho) is all rights reserved, as in Escape. [`LICENSE.md`](LICENSE.md) says which
path is which.
