---
name: sipe-promo-video
description: Make finished vertical promo videos (Reels, TikTok, Shorts) for Sipe Global and its Kursus Retort class from a folder of raw clips and photos, in the approved Sipe style. Use when the user points at a shoot or date folder and says "edit 4 video", "like usual" or "buat video promo", or asks for a class recap, Reel, TikTok or machine promo for Sipe or Pak Aji, even without naming the skill.
compatibility: Any AI agent that can run commands and view images, on Windows, Mac or Linux. Needs Python 3.9+, ffmpeg and internet access.
---

# Sipe Global promo videos

Turn a class-day folder (iPhone .MOV and .HEIC) into 1080x1920 videos that are ready to post.
Python draws each frame and ffmpeg encodes it.

In every command below:
- `<S>` is the full kit: the folder that holds this file, `scripts/kit.py` and `references/`. Write its
  full path, in quotes if it has spaces.
- `<PY>` is `py` on Windows and `python3` on Mac and Linux.
- `promo` is short for `<PY> <S>/scripts/promo.py`. The commands are the same on every system.

These steps work in any AI agent. If yours cannot do one of them:
- **View images:** ask the user to look at the contact sheets and still previews, and wait for the answer.
  Never report a picture check that nobody did.
- **Search the web:** ask the user for trend links, or say that no trend was checked.
- **Run commands:** give the user the plan, the code and the commands to run.

Work in a **project folder** such as `<shoot>/out/_work`, and run every command from there. The
shoot's own media folders are the user's originals: read them only.

## Read what the step needs
| File | When |
|---|---|
| `references/brand.md` | Always. Facts, allowed claims, private details to hide |
| `references/formats.md` | Before choosing ideas. Lists ideas already used |
| `references/style.md` | Before coding. The look, text, motion, sound |
| `references/lessons.md` | Before delivery. Mistakes already made once |
| `references/music.md` | When choosing tracks. Lists tracks already used |
| `references/engine.md` | When a function's arguments are needed |
| `examples/*.py` | Read the one nearest to your idea |

## Setup, once per computer
- **Windows 10 or 11:** run `<S>\install_windows.bat`, then open a new terminal.
- **Mac:** `bash <S>/install_mac.sh`.
- **Linux:** Python 3.9+, ffmpeg 6+ and `python3 -m pip install -r <S>/requirements.txt`.

`promo setup` checks that everything is there.

## Steps

1. **Prepare.** `promo prep <shoot folder>` makes graded copies in
   `work/px`, upright photos in `work/photo`, and real capture times. It takes minutes: if you can
   run it in the background, do step 2 meanwhile. Check that the counts it prints are full.
2. **Research trends.** Search again for every batch, for sources dated this month, Malaysian ones
   first. Keep the link and date for each trend you use, and tell the user if nothing Malaysian was
   found. Take the *format* of a trend, never its song.
3. **Look at the footage.** `promo inventory`, then view the sheets in
   `work/inventory/`. Write `work/notes.md`: one line per useful clip with what really happens,
   the time, and any private detail in view. Plan from the notes.
4. **Choose ideas.** One new idea per video, following `formats.md`.
5. **Write the plan.** For each video: hook, shots (clip, in-point, beats), captions, ending.
   For every caption and number, note its source (which clip, banner or web page). Drop what has
   no source: the user treats an unsupported detail as a mistake.
6. **Hide private details** listed in `brand.md`, and any other name or number in view: zoom in on
   banners, posters, bags, wall papers and certificates. Prefer another shot or a crop. For photos, put
   corners in `work/hide.json` and run `promo hide` (`promo grid` helps to read
   coordinates), or `promo certblur` for cream certificate paper. View `work/hide_check.jpg`.
7. **Choose music.** A new licensed track per video. Get tempo and first beat with
   `promo bpm music/*.mp3`.
8. **Code it.** Copy `<S>/scripts/template_video.py` to `videos/<name>.py`. Draw the idea in
   `make()`, sounds in `audio()`.
9. **Preview stills first.** `promo preview videos/<name>.py 0,1,4,8`, then
   view `work/prev_<name>.jpg`. Include frame 0, each new layout, each caption and the ending.
   Fix everything here, because a full render is the slow part.
10. **Render, finish, check.** `promo render videos/<name>.py`, then
    `promo finish <name> <final-name>`. All lines must say PASS, and `LOOK` lines need
    an explanation. View `work/qa_<final-name>.jpg` against the list below.
11. **Deliver** `out/final/*.mp4` and `out/final/MUSIC_CREDITS.txt`.

## Check on the contact sheet
- Hook readable on frame 0, nothing cut off, no text over a face.
- Malay spelling, `019-262 4590`, `sipeglobal.com`.
- Each caption matches its shot. Each time on screen matches `vtimes.csv` or `ptimes.csv`.
- No registration number, no names on certificates, nobody else's phone number. Judge this on the full-size frame, because a small sheet hides it.
- No price, promo, next class date or slot count, unless the user gave it for this batch.

## Tell the user
Keep it short: each video's idea, length, and trend source with date; music credits; and what you
could not check, such as how it sounds by ear or a product label you guessed. Then add this batch's
ideas and tracks to the used lists in `formats.md` and `music.md`.
