# Playtest report, 0.8.0

The table covers 0.1.0. The section after it covers what 0.1.1 added. 0.8.0 has the same game content as 0.1.1.

Run in headless Flycast without sound. This is about what was **seen in the game**; for translated text see `coverage.md`.

## Seen on the running game

| Area | What was checked |
|---|---|
| Start | Logos, opening movie with subtitles, title, demo mode, new game, name keyboard, questions, arrival |
| Screens | All 110 information screens opened one by one (53 distinct, about 180 distinct states) |
| Menus | Map, parameters, skills, Life Manual, options, save, password, Impy |
| Shops | Buying at Yarno Market, shop panels, betting panel |
| Talk | Strangers, children, officials; topics on work and combat |
| Ceremonies | Coming of age, school entrance, Shorg and Urg New Year, year-end ceremony, cup opening ceremony, closing ceremony |
| Matches | League and Kork Cup matches from the announcement to the result, a win by default |
| Year change | New Year announcement |
| Ending | Illness, last prayer, memorial card, funeral, life review, staff movie with subtitles, final screen |
| Saving | Save, cold start, load |
| Patch | Applied to a clean copy (GDI and CUE); all 560 files equal to the build; the patched copy was started and played to the ending |

Unattended runs hopped between 29 places for several game days in four worlds without a stop or crash.

Places were reached with the test tools (jumping to a map, a day, or the end of a life), so walking from map to map in between was tested much less.

## Added with 0.1.1

- Played on foot from a cold boot: Day 1, Day 2 ceremonies, and Kork Cup matches with the player in the ring, once won and once lost on purpose. Life went on normally after the loss.
- New Year council, Rim Urg's first day of work, fishing, Gaachi's Hearth, hot springs, home life, critical and death notices, Duel, Love party, wrong password.
- Nine faults (B01-B09) were fixed and seen fixed after a cold boot.
- To reach the ring early, the player was switched to a resident who was already entered, and that resident's abilities were raised or lowered.
- **Open:** in that match, A did not open the tactics panel until its control flag was set by hand. The code is identical to the original, and the switch of characters probably caused it, but it was not tried with a character who joined a Shorg normally.

## Not seen in the game

- Any run on a real Dreamcast.
- Wedding, birth, elections, Child of Ena contest result, Urg festival games, dragon match. Their text was checked by script and in part shown with `dbg.py say`.
- Most of the possible talk lines and school lessons.
- Playing on as a child after the coming-of-age ceremony, and moving a character by password.
- The Impy program on a Visual Memory.

## Same as in the original (not faults of the patch)

- The announcement box stays up while a critically ill player walks home.
- The whole funeral is tinted red when the player is the one who died.
- Opening a screen on a page it does not have crashes the game (only possible with the test tools).

## Notes

- Some staff credits stay on screen for only 2–3 seconds, as in the original, so their subtitles are quick.
- The readings of some staff names are best guesses: opening pages 7–9 and the ending credits.
- The mark ◎ before the year in the save list shows the state of the save and is original.

## Added with 0.8.0

Played on the GDI that Retro Trans Automatic rebuilt from the original disc.

- Cold boot, new game, arrival at Tara Harbor, pause menu, save, cold boot and load.
- A save made on the Japanese disc on day 1 loads. The load prompt shows its date scrambled, and the player's kana name shows in Latin letters. After overwriting the save in the English version, the prompt is correct. Older saves were not tried.
