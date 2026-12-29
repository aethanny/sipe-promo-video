# Sipe Global video skills

Two Claude skills for the videos of Sipe Global's Kursus Retort class. They work as a pair.

| Skill | What it does |
|---|---|
| [`sipe-class-video-workflow`](skills/sipe-class-video-workflow/SKILL.md) | Decides what to make: daily trend report, 4 short briefs after a class, approval, checking views |
| [`sipe-promo-video`](skills/sipe-promo-video/SKILL.md) | Makes the videos: 1080x1920 for Reels, TikTok and Shorts, from a folder of clips and photos |

In `sipe-promo-video`, Python draws every frame and ffmpeg encodes it. No editor app and no paid service.

## Install
**Claude Code**
```bash
git clone https://github.com/aethanny/sipe-promo-video.git
mkdir -p ~/.claude/skills
cp -R sipe-promo-video/skills/* ~/.claude/skills/
```
If you cloned this repo straight into `~/.claude/skills/sipe-promo-video` before, move that old folder
away first.

**Claude app:** on this page choose Code, then Download ZIP. Unzip it, zip each folder inside `skills/`
on its own, and upload each zip where you manage your skills.

**Tools, once per computer (Mac):** `bash ~/.claude/skills/sipe-promo-video/install_mac.sh`. Elsewhere:
Python 3.9+, ffmpeg 6+ and `pip install -r requirements.txt` from that folder. `prep_media.sh` expects
iPhone .MOV and .HEIC files and was only tested on a Mac.

## Headline font
The house font, Wtf Horseland, is **not** in this repo because its licence does not allow sharing.
Put a copy you have a licence for at `skills/sipe-promo-video/assets/fonts/wtf-horseland.ttf`, or set
`HEADLINE_FONT` to a font file. Without it, headlines use Inter Black.

## Use
- "What is trending today for Sipe?"
- "The class folder is ready: <folder>. Give me 4 briefs."
- "Edit 4 videos from <folder>, like usual." Add a price or promo only if you want it shown.

To use the editing skill for another brand, change `references/brand.md`, `assets/logo.png` and `cta()`
in `scripts/kit.py`.

## Inside `skills/sipe-promo-video`
| Folder | What |
|---|---|
| `SKILL.md` | The steps Claude follows |
| `references/` | Brand facts, ideas, style, lessons, music, functions |
| `scripts/` | Media prep, drawing, render, blur and checks |
| `examples/` | Code of four finished videos |
| `music/` | Five CC0 tracks |

Rights to the name, logo, fonts and music: see [NOTICE.md](NOTICE.md).
