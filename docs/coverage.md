# Coverage inventory

Made by `tools/coverage.py` from the rebuilt disc.  Translation coverage only; for what was seen in the game see `playtest.md`.

| Text | Records | Translated |
|---|---|---|
| Program strings (dialogue, ceremonies, lessons, menus, items) | 4598 (10204 places) | 4592 |
| Talk sentences built from fragments (speech table) | 427 | 427 |
| Names | 3223 | 3223 |
| Tutorial and guide pages (pictures, redrawn) | 163 | 163 |
| Library book pages (pictures, redrawn) | 319 | 319 |
| Constitution pages (pictures, redrawn) | 59 | 59 |
| Tour pages (pictures, redrawn) | 50 | 50 |
| Opening and staff pages (pictures, redrawn) | 10 | 10 |
| Picture labels, title, calendar, loading screens | 124 sprites + 15 pictures | all |
| Movies (OPEN01, OPEN02, END01, others checked) | see `movies.tsv` | timed subtitles |
| Disc web page (DPWWW/INDEX.HTM) | 10 lines | 10 |
| Impy mini program for the Visual Memory (PLUTODC/WN2PLUTO._VM) | 11 bubbles, title, name | all |

Records found by the extractor and left as they are:

- `134200` (64 characters)
- `134281` (18 characters)
- `1342a6` (18 characters)
- `1342cb` (18 characters)
- `1342f0` (18 characters)
- `154010` (2 characters)

## Japanese still in the rebuilt program

- 337 runs: talk fragments: no longer used, the 20-byte rows point at whole English sentences (speech.tsv)
- 29 runs: keyboard and password tables: codes, drawn as Latin letters
- 7 runs: character set table (which picture each code draws)
- 1 runs: machine code that happens to look like text

## Files with Japanese text that were left alone

| File | Runs before | Runs after | Why |
|---|---|---|---|
| 2_DP.BIN | 4441 | 4441 | Dream Passport browser program (Sega) |
| DP2.INI | 13 | 13 | browser settings, comments only |
| DPETC/CHAT.DPS | 21 | 21 | browser |
| DPETC/MESSAGE.INI | 928 | 928 | browser messages |
| DPETC/SOFTKEY.DPS | 80 | 80 | browser keyboard |
| DPTEX/JYOUCYU0.PVR | 119 | 119 | browser picture |

The Dream Passport browser is a separate Sega program that starts from the game's menu.  Its Japanese dial-up services closed long ago, so it is out of scope.

Picture, sound and video files give random hits (before / after): DPETC/DP2SOUND.MLT 1/1, DPTEX/TAG_SU.PVR 1/1, DPTEX/WALLPAPER.PVR 1/1, DPWWW/CARD/BACK/AT_MC03.JPG 1/1, DPWWW/CARD/BACK/NS_R01.JPG 1/1, DPWWW/CARD/BACK/PLUTO012.JPG 2/2, DPWWW/CARD/VIEW/NS_03.JPG 1/1, DPWWW/CARD/VIEW/NS_M01.JPG 1/1, DPWWW/CARD/VIEW/PLUTO028.JPG 1/1, DPWWW/CARD/VIEW/PLUTO029.JPG 1/1, DPWWW/INDEX.HTM 9/0, PLUTODC/BOOK.DAT 35/39, PLUTODC/FACE.DAT 40/40, PLUTODC/GUIDE.DAT 1/13, PLUTODC/MAP030.TIM 3/3, PLUTODC/MAPTIM.DAT 5/5, PLUTODC/TOUR.DAT 1/0, PLUTODC/WN2PLUTO._VM 1/0.
