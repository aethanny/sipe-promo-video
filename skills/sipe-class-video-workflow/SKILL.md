---
name: sipe-class-video-workflow
description: "Use for Sipe Global's daily trend report, or to plan 4 videos from a kursus fizikal class folder: scan trends, find what gets views, send briefs, get the owner's ok, edit, check views."
compatibility: Any AI agent. Web search is needed for the trend report. Calendar access and scheduled runs are optional.
---

# Sipe Global: daily trends and class videos

This skill decides WHAT to make and when. The `sipe-promo-video` skill does the editing: its
instructions are in `../sipe-promo-video/SKILL.md`.

Write in simple words and short sentences. The goal is videos that people watch and engage with.

## Rules
- Make videos only for a "kursus fizikal" class.
- Send no briefs before the class folder exists. Build briefs only from the media in it.
- Do not edit before the owner clearly approves the briefs.
- Never make extra filming a condition. One optional tip before a class is fine.
- The original videos and photos are read only.
- Never promise that a video will go viral.

## If your agent cannot do a step
This skill works in any AI agent. Say what you could not do, and never invent the result.
- **Search the web or open TikTok:** ask the owner for links or screenshots.
- **View videos:** pull still frames with ffmpeg and view those. If you cannot view images either, ask
  the owner what each clip shows.
- **Hear speech:** use a speech-to-text tool, or ask the owner what is said. Do not guess the words.
- **Keep files between chats:** give the owner the updated notes to save, and ask for them next time.

## Private notes
Keep these in the owner's private project files, **never in this public repo**. Read them first and
update them after. If they are missing, create them.
- `log.md`: what was reported each day, briefs sent, their status
- `class-dates.md`: class dates and when they were last read
- `video-steps.md`: where class folders are kept and what they usually have
- `what-works.md`: view numbers and what they mean

## Part 1: Daily trend report
Run it when asked. If your agent can schedule tasks and the owner wants it daily, set up one, after
checking that none exists already.

1. **Class dates.** Read the "kursus fizikal" dates from the owner's calendar, if access is already
   allowed, and change nothing there. Otherwise use the saved dates and say when they were read.
2. **Scan**, Malaysia first, this week's sources:
   - Google Trends for Malaysia: trending now, and searches related to retort, sambal, resepi, bisnes
     and one seasonal word.
   - TikTok search for 4 to 6 niche or seasonal phrases. Check each post date yourself, because the
     date filter is not reliable.
   - Trending song charts.
   - Our own TikTok, @kursusretortsampaipandai.
   - Skip deaths, tragedies, politics and anything that does not fit.
   - Keep paid lookups modest.
3. **Report** only what is new: top 3 trends and how we can use each, keywords, songs, and one
   suggestion of what to do more. Give a link and views or date for each trend. If little changed, say
   so in two lines.
4. Update `log.md`.

## Part 2: Videos after a class
1. The owner puts all videos and photos of the class in one new folder, with `video` and `photo` inside.
2. When the owner says it is ready, look at every clip and photo. Note what really happens in each, and
   listen for people talking. If files are still being added, wait.
3. Send 4 very short briefs, 2 or 3 lines each: first words in Malay, clips and photos to use, why it
   should work, and the matching trend if one really fits. Mark guesses, such as a handwritten label
   that is hard to read.
4. Start from this mix. If the media cannot support one, say so and use a stronger idea from the folder:
   1. A student's real story with a real problem or number, in their own voice.
   2. Pak Aji answers one question or warns about one mistake, in his own voice.
   3. How the food helps daily life: travel, asrama, Raya.
   4. Simple steps from cooked food to finished pack, so people save it.
5. Start each video with a problem, a number or a question, not "Jom join kursus". End with an easy
   question for comments, then WhatsApp 019-262 4590.
6. Before editing, confirm offer details (see below). Ask everything in one message, together with the
   briefs.
7. After approval, read `../sipe-promo-video/SKILL.md` and edit. Follow its rules on facts, private details, music
   and checks. Copy a trend's format, never its song.
8. Send the videos with a short note on anything to check.

### Confirm offer details first
If a video mentions an offer, get a clear answer on:
- start and end dates
- exact machine model
- price, and exactly what is free
- class dates or places left, if shown

If one is missing, ask, or leave it off the screen. Do not guess or reuse an old offer.

### Check the file size before sending
A full-quality file can be too big to send in the chat. If it is, send a smaller copy, say clearly that
it is the smaller one, and ask where the full-quality file should go.

## Part 3: Check the views
About 3 days after a video is posted, compare its views, likes, comments, shares and saves with our
other recent videos. Many views with very few likes may be a paid boost: ask, do not count it as a win.
To learn why a video worked, check what is said in it and read the comments. Do not judge from the
caption alone.

Update `what-works.md`, tell the owner in one or two lines, and change the mix when the numbers say so.
