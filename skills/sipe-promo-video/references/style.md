# The approved style

## Colour
`promo.py prep` bakes the look into the clips: darker, muted whites, cool shadows, strong yellow.
The user approved it against a reference photo, so do not add another grade on top (`Feed` already
turns the engine's old boost off). Too dark in a dim room: rerun with `--ev 0.8` after removing
`work/px`. Photos are left as shot.

## Text
- **Wtf Horseland** (`title()`, `pill()`) for headlines, captions and descriptions. The font file is not
  in this repo (see README); without it, Inter Black is used and widths change, so preview again. It
  prints all caps and covers A-Z, 0-9 and `. , ? ! : - / + ' & ( ) %`. Preview any other sign.
- **Inter** (`text_img(..., "Bold"|"SemiBold")`) for small lines, the phone number and the website.
- On footage: white or yellow `YEL2` with `shadow=True` over `shade()`. Keep the shadow
  faint and skip thick outlines.
- Captions: yellow pill, ink text, size 66 to 72, centred at y 1400 to 1480, one line, 2 to 6 words.
- Headline: 2 lines, key line yellow and larger (170 to 190), other line 92 to 128.
- Keep text inside x 60 to 1020 and y 150 to 1650; app buttons cover the rest.
- `logo(80)` top right on footage, `logo(170)` on the end card.

Colours: `YEL` (247,194,27), `YEL2` (255,212,0), `INK` (27,24,21), `PAPER` (247,244,238), `WHITE`.
Flat card colours that sit well with them: red (206,62,40), green (24,112,74).

## Motion
- 30 fps. Every shot has a slow push in (zoom 1.02 to 1.08).
- Cut on the beat: `B = 60/BPM`, lengths in whole beats, a change every 2 to 4 s.
- A small zoom kick (8%, 0.14 s) on a cut is enough. No fancy wipes. The user does not want it to
  look over-edited, so each effect needs a job: show a step, mark a time, count, or reveal.
- The headline is there on frame 0 and settles from 105% to 100%. Never fade it in, because
  frame 0 is the thumbnail.

## Shape of a video (20 to 35 s)
1. **Hook, 0 to 3 s:** the strongest true frame, 3 to 7 words, readable without sound. No logo or
   mascot intro on a short video.
2. **Body:** one idea, and a reason to stay (a count, a list, a clock, a question).
3. **Payoff:** exactly what the hook promised.
4. **End card, 4 to 5 s:** `cta()` with a line tied to the idea ("RESIPI KE-9: ANDA PUNYA?").

## Sound
- One licensed track, bed level 0.17 in `cc0_bed`, started on its first strong beat.
- Small effects on real events only: whoosh on a cut, pop on a caption, shutter on a step, tick
  for typing or a clock, ding on the result.
- Final level -14 LUFS, peak about -1.5 dB. `promo.py finish` does this.

## When somebody speaks
Subtitle only what is really said; if a word is unclear, listen again or leave the clip out.
- Malay line in Horseland, white, key words larger and yellow. Smaller English line under it.
- The whole line fades in softly. No word-by-word animation: the user asked to remove it.
- Key points pop up beside the speaker as plain text with no card behind, timed to the word.
- Always keep the opening doa and selawat.
The subtitle tools are a separate job and are not in this skill.
