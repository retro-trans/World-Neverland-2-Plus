# Debug tools

All commands run from the project folder with `py -3.11`. The emulator is the headless Flycast fork (`FLYCAST_HEADLESS` sets its path); it has no window and no sound. Sessions live in `DC_HOME`, by default a temp folder.

| Tool | Use |
|---|---|
| `tools/dc.py start NAME IMAGE` | Start a session (leave it running in the background) |
| `tools/dc.py NAME "adv 60; press A 8; shot; save 1; load 1; quit"` | Drive it: frames, buttons, screenshot, states, `r32`, `w32`, `break`, `reg` |
| `hold R` / `release R` in `dc.py` | Keep a button or trigger down while other commands run |
| `tools/run.py NAME STEPS…` | Walk on foot: `R L U D` (run through that exit), `gX,Y` (go to a spot), `eN` (watch N seconds, a picture and A for each message), or a quoted `dc.py` command |
| `tools/dbg.py find TEXT` / `show ID` | Which record holds a line; its source, places and widths |
| `tools/dbg.py say NAME ID…` | Show records in the running game's own message box, from the current translation files, without a rebuild |
| `tools/dbg.py names NAME` | Message boxes open now |
| `tools/screen.py NAME UPDATE DRAW` | Open any information screen |
| `tools/uimap.py NAME TITLE [UPDATE DRAW PAGE]` | Numbered screenshot and a list of every label and line drawn, to `work/ui/` |
| `tools/walk.py NAME who`, `talk`, `maps`, `warp MAP X Y` | People here, talk to someone, list of maps, jump to a map |
| `tools/event.py NAME DAY MAP X Y [HOUR] [SECONDS]` | Go to a place on a day and press through what happens |
| `tools/soak.py NAME SECONDS SEED [LIFE STEP DAY]` | Unattended run; LIFE 1 brings the ending |
| `tools/centre.py` | Prompts that were re-centred |
| `tools/vwf.py OUT.png WIDTH LINES SCALE "text"` | Preview with the game's font and wrapping |
| `tools/subs.py preview MOVIE OUT.png` | Subtitles on their movie frames |

`event.py`, `soak.py`, `walk.py warp` and `dbg.py say` need a session that stands in the world. The first two load save state 1.

`dbg.py say` shows only string text. Pictures, names, layout and hook changes need a rebuild. A save state fits only the build it was made with.

## Save states

Kept in `work/emulator/states/` (not in git). Copy one to `SESSION/profile/data/IMAGENAME_1.state`, then `load 1`.

| File | Place |
|---|---|
| `v010_day1_tara_harbor.state` | New game, Year 490 Day 1, Tara Harbor. Made with the patched GDI. |
| `v010_funeral.state` | The player's funeral, just before the ending |

## Addresses

The program loads at `8c010000`; a string id is its offset in `1ST_READ.BIN`. All offsets here are hexadecimal.

| Address | What |
|---|---|
| `8c014548` (x, y, text) | Draw a line of text |
| `8c014038` (x, y, text) | New message box that grows with its text |
| `8c12c91c` (sprite, x, y) | Draw a picture; sprite numbers in the tools are one higher |
| `8c01de98` (update, draw) | Open an information screen; page at `8c347070`, cursor at `8c347074` |
| `8c027138` (resident, map, x, y) | Put a resident on a map |
| `8c25e6a4` | Message boxes, `0x410` bytes each |
| `8c3629c8` | World: +13 day (0 = Day 1), +14 map, +15 player, +18 clock (420 an hour) |
| `8c3629c8 + 12ae3` | Control flags; bit 3 lets the player open match tactics (original logic) |
| `8c3629c8 + af0` | Residents, `0x1cc` bytes each: +2e days left to live, +52/+54 position, +6a/+6b/+6c speed/stamina/spirit, +83 map, +191 given name, +197 family name |
