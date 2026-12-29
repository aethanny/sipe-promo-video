# Music: licensed only

Allowed: **CC0** (on Freesound, filter "Creative Commons 0"), Pixabay Content License, Mixkit Stock
Music Free License, YouTube Audio Library "no attribution required", or a paid licence the user owns. Not allowed: trending or
copyrighted songs, NC or ND licences, "free" tracks with no clear licence. The company posts these
as adverts, so a trending song can get the video muted or claimed.

Open the track's own page and see the licence before using it. For every batch write
`out/final/MUSIC_CREDITS.txt`: video, title, author, link, licence, date checked.

## In music/ (all CC0 1.0, pages checked 23 Dec 2026)
All five are used already; they stay so the examples can run.

| File | Title and author | Tempo, first beat | Length |
|---|---|---|---|
| 841299_18297633.mp3 | "Upbeat Game Loop - Aurora Ride", Venus17 | 123, 0.444 | 31 s |
| 848396_8645255.mp3 | "joyful bells - 120bpm", solarpsychedelic | 120, see bpm.py | 60 s |
| 749377_4666799.mp3 | "live laugh love", LFsound42 | 92, 0.032 | 36 s |
| 595788_2282212.mp3 | "Old Car Lo-Fi", szegvari | 120, 0.234 | 71 s |
| 660875_7158091.mp3 | "Hip Hop BACKGROUND", NERDtasticBEATS | 135 or 90, see bpm.py | 75 s |

Page: `https://freesound.org/s/<first number>/`. Tempos are measured by script, so check that cuts
land on the beat.

## Used already: choose something else
Freesound 520192, 575759, 396765, 700098, 661782, 670819, 561190, 647695, 320089, 713517, 573973,
512340, 686610, 841299, 660875, 595788, 749377, 680134, 848396, 854314, 841822 (and crowd 752672).
Mixkit 158.

## Getting a new one
Preview files: `https://cdn.freesound.org/previews/<id without its last 3 digits>/<id>_<user id>-hq.mp3`
(the link is in the page source). Save it in the project's `music/` folder; it is found there first.
Decode it once with `ffmpeg -v error -i x.mp3 -f null -` to be sure that the download is complete.
