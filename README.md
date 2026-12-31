# Adorninho against the Tsunami 2

A remake of the 2007 Flash game, for the same three-button console as
[Adorninho's Escape](https://github.com/ruyadorno/fuga-de-adorninho), whose stack it shares:
Phaser 4, TypeScript and Vite. Adorninho runs down the beach toward you with the wave behind him,
wakes the people who have not noticed it, and leads them in a line to high ground.

Twenty-one short levels, each a run from the water to a SALVO deck: seven end at the seafront,
seven in the street market and seven in the fishing village, the last at the lighthouse at night.
The first four of each place teach the moves and what the place has. The last three ask for them
all at once and add their own trouble: seaweed and mud that slow whoever runs through them,
seagulls and bunting at the height of a jump, gusts of wind, and a wave as fast as he is, so that
only a crate wins any ground. Around them are a board of levels, the story, tips the game plays
for you, an album of twenty stickers that are not given for doing a thing once, the best runs
with three letters, and postcards to share.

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

In the address, `?level=4` goes straight into a level, `?bot` lets the test bot play it, `?debug`
hands the game to the console as `window.game` (and then `?title` shows the menu, `?tip=2` a page
of tips and `?scene=Story&tale=ending` a scene), and `?lang=pt` or `?lang=fr` picks a language.

- `src/game/` is the game with no picture in it: `run.ts` holds the rules of a run (his moves, the wave and its surges, the line, soft ground, what flies, the wind, what things do, what it all pays), `level.ts` what a level is made of, `pose.ts` which picture shows what he is doing, `bot.ts` a player that follows a written way through a level, and `stickers.ts`, `leaderboard.ts`, `initials.ts`, `share.ts` and `saved.ts` the album, the best runs, a shared game and the game to go on with. `moved.ts` says which number each of the twelve levels the game once had has now, for what a browser kept from then.
- `src/levels/` holds the levels as data, written with `kit.ts`: `seafront.ts`, `street.ts` and `village.ts` have four each, `tips.ts` the small ones the tips are played on, and `ways.ts` a way through each level that the tests play.
- `src/scenes/` and `src/views/` draw it with Phaser: the title and its menu, the board, the level with its start card and its count, the story, the initials, the best runs and the album.
- `src/ui/`, `src/input/`, `src/audio/` and `index.html` are the console: the frame, the displays, the three buttons, the pause menu, the share sheet and its postcards, and the synthesized sound, as in Escape. The tunes are this game's own (`src/audio/songs/tsunami.ts`): a frevo, a samba, a baião, a coco and a maracatu.
- `src/tuning.ts` has every speed, height and timing window, and `src/strings/` every word in English, Portuguese and French.
- `tools/art/build_game.py` paints what the game loads into `public/assets`.
- `public/manifest.webmanifest` and the icons beside it are what make the page an app a phone can install, as in the other Adorninho games: his smile for a browser tab, and all of him running with the wave behind him for a home screen (`tools/art/icons.py`).

## Making or changing a level

```sh
node tools/levels/solve.mjs 7          # finds a way through level 7 that wakes everybody, and writes it into src/levels/ways.ts
node tools/levels/trace.mjs level7     # prints that way step by step (or a tip's, by its name)
node tools/levels/export.mjs           # the levels as JSON for the painter (tools/art/out/levels.json)
FUGA=../fuga-de-adorninho python3 tools/art/build_game.py ground   # the ground of each level, painted from that
python3 tools/art/maps.py              # each level whole, as a picture, into tools/art/out/maps
```

A level that the solver cannot finish says how far it got and what stopped it. It takes half a
minute a level, and `SEE=120` before the command prints what it is keeping every two seconds of
the run, which is how to find the crate or the person that nobody reaches. In a level whose wave
is as fast as he is, the way has to open the crates: put the first one early, before a surge.

## The art study

Adorninho is the Escape game's own posable model (`tools/art/adorninho.py`, `sdf.py`, `anims.py`,
copied from that game), turned for this game's camera: in front of him and a little above, so
that he runs toward the viewer with the wave behind him.

```sh
python3 tools/art/build_topdown.py                 # every frame of td_anims.py into tools/art/out/frames (about three seconds a frame on four cores)
FUGA=../fuga-de-adorninho python3 tools/art/mock_tsunami.py   # the mock screens, the pose sheet and the steering GIF into tools/art/out/mock
FUGA=../fuga-de-adorninho python3 tools/art/mock_levels.py    # the moves card, three whole levels as maps, the board, the start card and the finish count
node tools/art/console_shots.cjs                   # each mock screen inside the Escape game's frame (needs that game's dev server on port 5199, and Playwright)
FUGA=../fuga-de-adorninho python3 tools/art/build_game.py     # what the game loads: the sprite sheets, the wave, the ground of each level, the title, the ending
python3 tools/art/icons.py                         # the page's icons, from his sheet and the wave's painter: run it again after he or the wave changes
```

- `tools/art/topdown.py` adds a heading, a head turn, a lean and a somersault to an Escape pose and renders it from the new camera.
- `tools/art/td_anims.py` holds his moves (the run in five steering states, the wave at his heels, the jump, the spin, the front flip, the long leap, eight ways, and more) and the people of the beach, who are the same model in other colours.
- `tools/art/caramelo.py` is Caramelo, the caramel dog: a model of this game's own, made, lit and outlined the way the people are and seen from the same camera, trotting and sitting. `python3 tools/art/caramelo.py` writes a sheet of his frames.
- `tools/art/mock_tsunami.py` paints the sand, the wave, the crates, the avenue and the title. In the mocks the beach's furniture and the traffic are the Escape game's sprites, read from a checkout of it (`FUGA`); in the game they are its own (`furniture.py`, `vehicles.py`), and only the pão de queijo, the hibiscus and the heart are still read from there.
- `tools/art/vehicles.py` models the traffic the way the people are modelled (`sdf.py`, which has a box and a wheel for them) and from the same camera: a Fusca, a hatchback, a Kombi, a pickup, the coach and the beach buggy, each with its wheels turning and somebody of the people at the wheel. `python3 tools/art/vehicles.py` renders them all into a sheet to look at (about four minutes on four cores).
- `tools/art/models.py` models the small things of this game's own the same way: the seagull, the crab, the chicken, the balls and the oranges that cross his way, the swan pedal boat, the loose parasol, the air beds in three colours, the swim ring, the kite on its line, the hauled net, the bunting, the seaweed, and it paints the mud and the hydrant's water. `python3 tools/art/models.py [name ...]` renders them into a sheet to look at. `minis.py` is the people's model made small enough to stand whole in a sticker.
- `tools/art/furniture.py` models what stands on the beach, along the seafront and in the market, from the same camera: parasols, chairs, the lounger, tables, sandcastles, the canoe, the two kiosks, the lifeguard post, the palm, the flag, the ice lolly cart, the stalls, the newsstand, the bus shelter, the market's gate, and the street's cones, barriers and crates. A roof, a table top and the inside of the boat show. `python3 tools/art/furniture.py [name ...]` renders them into a sheet to look at; `sdf.py` has a box that can be turned any way (`slab`) for them.
- `tools/art/houses.py` paints a house of the village from the game's camera: the tiled slope of its roof, then its front with a door, shuttered windows, a water tank or a dish.
- `tools/art/farol.py` paints the lighthouse as tall as it is asked to be: the tower at the end of the last level, which fills most of the view, and the ones in the ending. It gives the tower and, apart, what shines in it, which the night leaves alone.
- `tools/art/ending.py` paints the four pictures of the ending (`build_game.py ending`), a picture a line as in the Escape game: the lighthouse in the night, everybody at its window with the sea and the full moon in front of them, the air beds coming in, the morning after. The people at the window are the model from behind, drawn larger.
- `tools/art/mock_levels.py` paints what the design settled on after the first round: six moves on three buttons, twelve short levels (the game has twenty-one now) that all start on the beach and end at the seafront, the street market or the village, and the flood that leaves tall things standing.
- The pixel fonts come from `node_modules/@fontsource`, as in Escape.

`docs/design/` keeps the pictures that came out.

<p align="center">
  <img src="docs/design/skill-moves.gif" alt="The spin, the front flip and the long leap with the buttons that make them" width="720">
</p>

## License

The code is under the PolyForm Noncommercial License 1.0.0 and the content (art, music, levels,
texts and Adorninho) is all rights reserved, as in Escape. [`LICENSE.md`](LICENSE.md) says which
path is which.
