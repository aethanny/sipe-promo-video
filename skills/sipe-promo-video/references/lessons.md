# Lessons: check these before every delivery

1. **Hook invisible on frame 0.** back_out(0) = 0 hid the title on the thumbnail frame. Start
   at scale 1.15 and ease down to 1.
2. **Captions that overstate.** "Pek sendiri", "Buat sendiri" and "Kelas bermula" didn't
   match the footage. Check each caption against work/notes.md.
3. **Promo text in the wrong video.** Only one video of a batch carried the promo. The
   delivery message must describe each video exactly.
4. **Blur that looks like random patches.** Rejected by the user. Use certblur.py, or hide.py with
   corners that follow the paper's tilt, and look at it.
5. **"Same song" complaint.** Self-synthesised beds sounded alike. Use real, different
   licensed tracks per video.
6. **Timeline logic.** In the CCTV video a log time came before its grid shots. On-screen
   times must follow the real capture order.
7. **Text cut off at the edges.** Use maxw in text_img and test at the largest animation
   scale.
8. **Registration number on the office banner** can sneak in through photos and zooms. Crop
   or blur it.
9. **"Use all media" means all.** Count the files used against the inventory. If a file is
   unusable (blurred or duplicate), say so.
10. **Big files.** `promo.py finish` keeps each file under 22 MB (`--max-mb 40` changes that).
11. **Private numbers on small things.** A number was still readable on small items after the
    banner was blurred. Zoom in on bags, papers and posters at full size.
12. **Reframing did not hide it.** A crop can still show a detail on a paper behind. Changing the clip is
    often the right fix.
13. **A caption over the wrong person.** A joke line over a participant can read as mockery. Check who is in the shot behind every caption.
14. **Clock one or two minutes off.** Photos taken at 12:22 and 12:23 sat under 12:21. Read each
    shot's own time from the csv files.
15. **Guessed labels.** A handwritten product label can be misread. Mark guesses for the user.
16. **Loops.** The last frame must flow into the first; compare the two as images.
17. **Too many graphics.** Cards, cut-outs and slogans look machine-made. Real clips, real voices and
    simple cuts work better, with a few info pop-ups.
18. **Offer shown too late.** In a promo video, show the offer from the first second and again at the end.
19. **Cracked voice.** A clip recorded too loud gets worse in the mix. Check the source for clipping,
    choose a clean one, and keep the mix peak under -1 dB.
