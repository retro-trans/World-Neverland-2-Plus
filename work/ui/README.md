# UI screens

Each screen has a screenshot of the running game (`.png`, four times the game's 320x240) and a list of what was drawn (`.json`), both made with `tools/uimap.py`.

- Blue boxes are text lines, red boxes are label pictures. The number is `no` in the list.
- `id` is the string id or sprite number, `x y w h` are game pixels, `caller` is the place in the program that draws it.
- `update` and `draw` reopen the screen with `tools/screen.py`.

`preview_vs_game_vwf.png` compares the font preview with the game.
