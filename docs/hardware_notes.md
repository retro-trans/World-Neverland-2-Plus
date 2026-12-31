# Real hardware

**The build has only been run in an emulator (Flycast). It has not been tried on a Dreamcast.** Everything uses the console's normal memory and drawing paths, but these are the changes to look at first if something goes wrong on a console.

| Change | Effect | If it goes wrong |
|---|---|---|
| The heap starts about 200 KB later | Less free memory. No allocation failed in the playtest, including movies, matches and crowded ceremonies. | A hang when a movie or a full map loads |
| The boot stub copies 200 KB through uncached memory | A fraction of a second at start | No start after the licence screen |
| Subtitles are copied into the picture every frame of a movie | Estimated 1–2 ms a frame, not measured on a console. It uses the unused end of the frame buffer. | Dropped frames or noise at the bottom of movies |
| Lowest subtitle row is 229 of 240 | Inside the picture area of most televisions | Subtitles cut off by overscan |
| `1ST_READ.BIN` is larger and moved near the end of the track | A longer seek at start only | – |
| Save files | Same size (154 blocks), layout and title length. A saved game was loaded again after a cold start. | – |

One label buffer (`8c354450`, league name) is short in the original too. League names are kept to a few letters for that reason ("Low League" for the unranked group).
