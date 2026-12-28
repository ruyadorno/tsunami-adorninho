# Adorninho against the Tsunami 2

A remake of the 2007 Flash game, for the same three-button console as
[Adorninho's Escape](https://github.com/ruyadorno/fuga-de-adorninho). Nothing of the game is
built yet: this branch holds the art study that came first.

<p align="center">
  <img src="docs/design/direction-a-beach.png" alt="Adorninho runs toward the viewer with a line of people behind him and the wave behind them" width="360">
  <img src="docs/design/adorninho-steering.gif" alt="Adorninho steering down the beach" width="360">
</p>

## The art study

Adorninho is the Escape game's own posable model (`tools/art/adorninho.py`, `sdf.py`, `anims.py`,
copied from that game), turned for this game's camera: in front of him and a little above, so
that he runs toward the viewer with the wave behind him.

```sh
python3 tools/art/build_topdown.py                 # every frame of td_anims.py into tools/art/out/frames (about three seconds a frame on four cores)
FUGA=../fuga-de-adorninho python3 tools/art/mock_tsunami.py   # the mock screens, the pose sheet and the steering GIF into tools/art/out/mock
FUGA=../fuga-de-adorninho python3 tools/art/mock_levels.py    # the moves card, three whole levels as maps, the board, the start card and the finish count
node tools/art/console_shots.cjs                   # each mock screen inside the Escape game's frame (needs that game's dev server on port 5199, and Playwright)
```

- `tools/art/topdown.py` adds a heading, a head turn, a lean and a somersault to an Escape pose and renders it from the new camera.
- `tools/art/td_anims.py` holds his moves (the run in five steering states, the wave at his heels, the jump, the spin, the front flip, the long leap, eight ways, and more) and the people of the beach, who are the same model in other colours.
- `tools/art/mock_tsunami.py` paints the sand, the wave, the crates, the avenue and the title. The beach's furniture and the traffic in the mocks are the Escape game's sprites, read from a checkout of it (`FUGA`), as stand-ins.
- `tools/art/mock_levels.py` paints what the design settled on after the first round: six moves on three buttons, twelve short levels that all start on the beach and end at the seafront, the street market or the village, and the flood that leaves tall things standing.
- The pixel fonts come from `node_modules/@fontsource`, as in Escape: until this repository has its own `package.json`, link that game's `node_modules` here.

`docs/design/` keeps the pictures that came out.

<p align="center">
  <img src="docs/design/skill-moves.gif" alt="The spin, the front flip and the long leap with the buttons that make them" width="720">
</p>
