# Building the English disc

Needs: the original disc as BIN/CUE in the project folder (Track 3 SHA-256 `6ff41033ec076990e410e9ac729b380ddf7530b2bfb7084d3e57e7b58e4d7a5b`), Python 3.11 with Pillow and numpy.

| Step | Command |
|---|---|
| Extract the files and strings (once) | `py -3.11 tools/gdfs.py`, `py -3.11 tools/extract.py` (see the header of each) |
| Collect the translation batches and check them | `py -3.11 tools/merge.py` |
| Build | `py -3.11 tools/build.py` → `work/output/WN2Plus-en.cue` (about 10 seconds) |
| Compare with the source | `py -3.11 tools/verify.py baseline`, then `rebuilt` |
| Other checks | `coverage.py`, `namecheck.py`, `bufcheck.py`, `images.py check`, `subs.py check`, `qa.py numbers|terms|negation|words|style` |
| Patch | `py -3.11 tools/package.py 0.8.0 FOLDER COMMIT` → `work/output/WN2Plus-English-0.8.0.dcp` and the release files in `FOLDER/ready` (a new folder with about 7 GB) |
| Check the patch | `py -3.11 tools/check_release.py FOLDER auto-gdi`, then `auto-cue`, `manual-gdi` and `finish` |
| Before a commit | `py -3.11 tools/strip_jp.py`, then `strip_jp.py check` |

**From a fresh clone:** the working files in `work/translation/en/` are not in git. After extracting, `strip_jp.py restore` makes them from `public/`. If you edit `public/*.en.json`, run `strip_jp.py restore --force` to take the changes over. It replaces the working files, so do not mix it with edits in `batches/`.

Text lives in `work/translation/en/`. Change a line in `batches/*.tsv`, then run `merge.py`; `build.py` alone does not read the batches. `overrides.json` is for one single place where a string is used, `strings.json` for all of them.

## How it works

- Every string is replaced in place by a short token. The English text sits in a pack of 199,680 bytes behind the program.
- A stub at the start of the program copies the pack to `8c543240`; the heap starts 200 KB later than before.
- Hooks (`tools/hooks.s`) draw the proportional font, wrap lines, size boxes and expand tokens. `tools/subs.s` draws the subtitles.
- The program file has grown, so it moves to free space near the end of the data track. All other files keep their size and place.

The font (`tools/font/make_font.py`) and the small label font (`tools/tagfont.py`) were drawn for this project and are CC0.
