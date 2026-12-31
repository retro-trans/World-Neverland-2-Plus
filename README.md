# World Neverland 2 Plus: The Waktic Republic of Pluto — translation project

An English translation of **World Neverland 2 Plus ~Pluto Kyouwakoku Monogatari~** (Sega Dreamcast, Riverhillsoft, 2000), and the
tools it is built with. It supports the Japanese release, **T5303M V1.001**.

You arrive in a small seafaring republic at the age of seven and live a life there: school, work, sword matches, love, family and old
age. The other residents go on with their own lives around you.

## Contribute

All the text is translated, but no human has proofread it yet, and only part of the game has been played in English.
To help with proofreading, playtesting or bug reports, on this project or the next one, please join the Discord:

**[discord.gg/nZBZfTDfCP](https://discord.gg/nZBZfTDfCP)**

The parts that most need a player are listed under [Status](#status).

## Play it

**[Download version 0.8.0](https://github.com/retro-trans/World-Neverland-2-Plus/releases/latest)**, the first public release. It covers:

- Dialogue, ceremonies, lessons, menus and items: 4,592 of 4,598 texts. The other six are leftovers in the program.
- 427 sentences that the game used to put together from fragments, and 3,223 names.
- 601 picture pages, redrawn in English: the guide, the library books, the constitution, the tour and the opening pages.
- Picture labels, the title screen, the calendar and the loading screens.
- Timed English subtitles in the opening and ending movies. The movies themselves are unchanged.
- The Impy program for the Visual Memory.

The Dream Passport web browser on the disc stays in Japanese. Its online services closed long ago.

### Apply

| Platform | Edition | Required input | Patch |
| --- | --- | --- | --- |
| Dreamcast | Japan, T5303M V1.001 | Original CUE with its three BIN tracks, or a GDI (**DCP** tab only) | [`WN2Plus-English-0.8.0.dcp`](https://github.com/retro-trans/World-Neverland-2-Plus/releases/download/v0.8.0/WN2Plus-English-0.8.0.dcp) |

**Automatic:** open [Retro Trans](https://github.com/retro-trans/retro-trans-tools/releases/latest), refresh the catalog and choose
**Automatic**. Select your original CUE, choose GDI or CUE/BIN and a new folder, and patch. The app downloads the patch itself.

**By hand:** download the `.dcp` file. In the **DCP** tab, choose your original disc, the file and a new folder, and patch.

Patching needs 12 GB of free space for a short time. The `.bin` tracks of the CUE set must match these values:

| Track | Size | SHA-256 |
| --- | --- | --- |
| 1 | 2,236,752 bytes | `861541524fcc40a47df5b5bc32533984f422ed6d2dc481f51c4f9f0fad1dafaf` |
| 2 | 2,302,608 bytes | `2fbbf984d3efb08c39cf18f14fc20d5fb599e04b0292e5db83dae83519da44a5` |
| 3 | 1,185,760,800 bytes | `6ff41033ec076990e410e9ac729b380ddf7530b2bfb7084d3e57e7b58e4d7a5b` |

**Start the patched game from a cold boot.** Emulator save states from the Japanese disc keep the old program in memory.

**Saves from the Japanese version load.** Back up your Visual Memory first. The first time, the date and name in the load prompt look
scrambled; saving again puts that right. A Japanese name shows in Latin letters. This was tried in Flycast with a save from the first day.

Passwords now use Latin letters. [docs/passwords.md](docs/passwords.md) shows how to write over a password from the Japanese version. This
has not been tried in the game yet.

## Check the translation

With your own disc extracted (the first three commands [below](#translate-it)), this prints the Japanese beside our English:

```sh
py -3.11 tools/dbg.py find "love calls"   # search the English
py -3.11 tools/dbg.py show 134c92         # one text: source, English and line widths
```

The English is stored by position on the disc. The Japanese script is not in this repository.

## Translate it

You can fix a line or take the game into another language. Put the three Japanese `.bin` tracks in this folder with their usual names,
ending in `(Track 1).bin` to `(Track 3).bin`. Then:

```sh
py -3.11 tools/gdfs.py extract work/source/disc   # extract the disc
py -3.11 tools/extract.py                         # find the Japanese text
py -3.11 tools/strip_jp.py restore                # make the working files from the English in this repository
#   edit work/translation/en/public/*.en.json
py -3.11 tools/strip_jp.py restore --force        # take your changes over
py -3.11 tools/merge.py                           # check codes and widths
py -3.11 tools/build.py                           # build the disc: work/output/WN2Plus-en.cue
py -3.11 tools/verify.py rebuilt                  # read the disc back and compare
```

Without changes this gives the exact disc behind 0.8.0. Its Track 3 has the SHA-256
`6a961662c338dec5b362dee0bcc33ee677f464ed994b01b60bec3270b0a353ab`. In the texts, `&a` starts a new line, `&0` to `&9` set the color and
`%s` is filled in by the game, so keep them. [docs/build.md](docs/build.md) explains the rest.

## What is here

| Path | Contents |
| --- | --- |
| [docs/build.md](docs/build.md) | **start here**: build steps and how the patch works |
| [docs/debug_tools.md](docs/debug_tools.md) | tools for finding a line, opening a screen and testing scenes |
| [docs/coverage.md](docs/coverage.md) | what is translated, and what was left in Japanese and why |
| [docs/playtest.md](docs/playtest.md) | what has been seen in the running game |
| [docs/hardware_notes.md](docs/hardware_notes.md) | changes that matter on a real console |
| [tools/](tools) | extraction, font, build, checking and playtest tools |
| [work/translation/en/public/](work/translation/en/public) | the English translation |
| [work/glossary/](work/glossary) | names and terms |
| [work/ui/](work/ui) | labelled screenshots and coordinates of the interface |
| [BASE_RULES.md](BASE_RULES.md) | general rules for a project like this |
| [CHANGELOG.md](CHANGELOG.md) | every version and what changed |
| [LICENSE.md](LICENSE.md) | what you may do with the tools and the translation |

## Using these tools

You need Python 3.11:

```sh
py -3.11 -m pip install numpy pillow capstone
```

The tools read the original tracks and never change them. The patched copy goes to `work/output`. On Linux or macOS, write `python3.11`
in place of `py -3.11`; only Windows has been tried. The playtest tools also need the
[headless Flycast fork](https://github.com/headless-emu/flycast/tree/headless), and `package.py` and `check_release.py` need
[Retro Trans](https://github.com/retro-trans/retro-trans-tools). You do not need either of them to build.

## Do not sell this

This patch is free. Do not sell it, and do not sell anything made with it: no pre-patched discs or images, no loaded memory cards or
consoles, no paywalled downloads.

You are welcome to fork it, fix it, or translate it into another language, for noncommercial use and with credit. The tools are under
[PolyForm Noncommercial 1.0.0](LICENSE-TOOLS.md). The English text, docs and patches are under [CC BY-NC 4.0](LICENSE-TEXT.txt).
[LICENSE.md](LICENSE.md) says what each one covers.

It is an unofficial fan translation. This repository has no disc image and no Japanese script. You need your own copy of the game.

## Credits

| Role | |
| --- | --- |
| Project lead | pow |

Translation, tools and reverse engineering were done with Claude (Anthropic), directed by pow. The translation is machine-produced and
then edited by machine passes.

The English fonts were drawn for this project. Patches are made with [Retro Trans](https://github.com/retro-trans/retro-trans-tools),
and testing was done in [Flycast](https://github.com/flyinghead/flycast).

## Status

| | |
| --- | --- |
| Translation | all text in scope, see [docs/coverage.md](docs/coverage.md) |
| Human proofreading | not started |
| Playtesting | partial, in a headless Flycast only, by Claude |

**Seen in English:** a new game, the first days on foot, shops, talks, work, saving and loading, the main yearly ceremonies, the New Year
council, league and cup matches, the Duel and Love party modes, and the ending with its credits. Some of these were reached by changing
game memory.

**Not seen yet:** weddings, births, elections, the Urg festival games, the dragon match, most talk lines and school lessons, playing on
as your child, moving a character by password, Impy on a Visual Memory, and anything on a real Dreamcast.

**Needs checking:** in the test match, **A** did not open the tactics panel. The test had taken over another resident, which is the likely
cause. Please tell us if it happens in a normal game.

Some staff names in the opening pages and the ending credits are best-guess readings.

[CHANGELOG.md](CHANGELOG.md) lists every version.
