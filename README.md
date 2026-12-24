# sipe-promo-video

A Claude skill that turns a folder of class clips and photos into finished vertical promo videos
(1080x1920, for Reels, TikTok and Shorts) in the style of Sipe Global's Kursus Retort class.

Python draws every frame and ffmpeg encodes it. No editor app and no paid service.

## Install
**Claude Code**
```bash
git clone https://github.com/aethanny/sipe-promo-video.git ~/.claude/skills/sipe-promo-video
```
**Claude app:** on this page choose Code, then Download ZIP, and upload it where you manage your skills.

**Tools, once per computer (Mac):** `bash install_mac.sh`. Elsewhere: Python 3.9+, ffmpeg 6+ and
`pip install -r requirements.txt`. `prep_media.sh` expects iPhone .MOV and .HEIC files and was only
tested on a Mac.

## Headline font
The house font, Wtf Horseland, is **not** in this repo because its licence does not allow sharing.
Put a copy you have a licence for at `assets/fonts/wtf-horseland.ttf`, or set `HEADLINE_FONT` to a font
file. Without it, headlines use Inter Black.

## Use
Ask Claude: "Edit 4 videos from <folder>, like usual." Add a price or promo only if you want it shown.

To use it for another brand, change `references/brand.md`, `assets/logo.png` and `cta()` in
`scripts/kit.py`.

## Inside
| Folder | What |
|---|---|
| `SKILL.md` | The steps Claude follows |
| `references/` | Brand facts, ideas, style, lessons, music, functions |
| `scripts/` | Media prep, drawing, render, blur and checks |
| `examples/` | Code of four finished videos |
| `music/` | Five CC0 tracks |

Rights to the name, logo, fonts and music: see [NOTICE.md](NOTICE.md).
