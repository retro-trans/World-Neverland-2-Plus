# Changelog

## 0.8.0 (2026-12-31)

First public release. The game content is the same as in 0.1.1.

- The patch now carries its own check values, so Retro Trans can confirm the finished disc.
- Records for Retro Trans Automatic (`package.py`) and a test of every install route (`check_release.py`).
- Checked: saves from the Japanese version load. The load prompt shows a scrambled date until you save again.
- The repository alone is now enough to rebuild the disc (`strip_jp.py restore`).

## 0.1.1 (2026-12-31)

Fixes from a second playtest, played from a cold boot through the first days and two Kork Cup matches.

- Lines that filled a message box exactly could push the page marker off the box or move the last words to another page. Such lines now wrap early.
- Password warning when loading: now "Saved password: No save data." instead of two halves that contradicted each other.
- Match introductions no longer show a space before the colon ("Kork Shorg: Brook!").
- Love party: couples' names stay together on one line, and the closing "!" no longer stands alone.
- Calendar: a birthday mark no longer covers the event's name.
- Illness and death notices name the person correctly ("Burning Payne of Baha Ward W").
- Clearer line when last year's winner is absent from a cup opening, and "Son"/"Daughter" now match the other relation labels.
- Tools: `run.py` walks routes on foot; `dc.py` got `hold`/`release` and working triggers.

## 0.1.0 (2026-12-31)

First complete English build, for the Japanese release T5303M V1.001 (2000-02-07).

- Translated all in-scope text: dialogue, ceremonies, lessons, menus, items, names, tutorial and guide pages, library books, constitution, tour, disc web page and the "Impy" Visual Memory program.
- Added a proportional font with word wrap, message boxes that grow with their text, and name plates that fit the name.
- Redrew the labels, title, calendar, loading screens and speech bubbles that were part of pictures.
- Added timed subtitles to the opening and ending movies. The movies themselves are unchanged.
- Changed the name and password keyboards to Latin letters. Password data is unchanged (see `docs/passwords.md`).
- Playtest fixes: words that ran together in match announcements, shop titles wider than their panel, overlapping family names on the house board, label tables in National Records and Gossip Rankings, the "Day" markers of brackets and birthdays, prompts that were off centre, the title line of save files, and wording in the funeral and life review.
