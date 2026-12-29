# Sipe Global video skills

Two skills that teach an AI agent to plan and make the videos of Sipe Global's Kursus Retort class.
They work as a pair, in **any AI agent** that can read files and run commands: Codex, Gemini CLI, Claude
and others. They are plain Markdown and Python, in the open [Agent Skills](https://agentskills.io) format.

| Skill | What it does |
|---|---|
| [`sipe-class-video-workflow`](skills/sipe-class-video-workflow/SKILL.md) | Decides what to make: daily trend report, 4 short briefs after a class, approval, checking views |
| [`sipe-promo-video`](skills/sipe-promo-video/SKILL.md) | Makes the videos: 1080x1920 for Reels, TikTok and Shorts, from a folder of clips and photos |

In `sipe-promo-video`, Python draws every frame and ffmpeg encodes it. No editor app and no paid service.

## Install
Get the files first:
```bash
git clone https://github.com/aethanny/sipe-promo-video.git
```
No git? On this page choose Code, then Download ZIP, and unzip it.

Then copy **both** folders inside `skills` to the place where your agent looks for skills. Keep them side by side.

| Agent | Folder on Windows | Folder on Mac and Linux |
|---|---|---|
| Codex, Gemini CLI, and others that read `.agents/skills` | `%USERPROFILE%\.agents\skills` | `~/.agents/skills` |
| Claude Code | `%USERPROFILE%\.claude\skills` | `~/.claude/skills` |
| Claude app | Zip each folder inside `skills` on its own, and upload each zip where you manage your skills | The same |
| Any other agent | No install. Open this repo in the agent and say: "Read AGENTS.md and follow it" | The same |

If you cloned this repo straight into a skills folder before, move that old copy away first.

### Tools, once per computer
Do this inside the `sipe-promo-video` skill folder.
- **Windows 10 or 11:** double-click `install_windows.bat`. If Windows shows a warning, choose More info,
  then Run anyway. When it says Done, close and open your AI app.
- **Mac:** `bash install_mac.sh`
- **Linux:** Python 3.9+, ffmpeg 6+ and `python3 -m pip install -r requirements.txt`

The installers get Python, ffmpeg and the Python packages, and then check them. The media can be iPhone
.MOV and .HEIC files, or normal .mp4, .jpg and .png files. On Windows, copy iPhone files as originals: on
the iPhone, Settings > Apps > Photos > Transfer to Mac or PC > Keep Originals. The colour look needs them.

Every change is tested on real Windows and Mac computers by [GitHub Actions](.github/workflows/test.yml),
with made-up clips.

A chat-only AI that cannot run commands can still use the planning skill: paste its `SKILL.md` into the chat.

## Headline font
The house font, Wtf Horseland, is **not** in this repo because its licence does not allow sharing.
Put a copy you have a licence for at `skills/sipe-promo-video/assets/fonts/wtf-horseland.ttf`, or set
`HEADLINE_FONT` to a font file. Without it, headlines use Inter Black.

## Use
If your agent does not pick the skill by itself, name it: "Use sipe-promo-video to ..."

- "What is trending today for Sipe?"
- "The class folder is ready: <folder>. Give me 4 briefs."
- "Edit 4 videos from <folder>, like usual." Add a price or promo only if you want it shown.

To use the editing skill for another brand, change `references/brand.md`, `assets/logo.png` and `cta()`
in `scripts/kit.py`.

## Inside `skills/sipe-promo-video`
| Folder | What |
|---|---|
| `SKILL.md` | The steps the agent follows |
| `references/` | Brand facts, ideas, style, lessons, music, functions |
| `scripts/` | Media prep, drawing, render, blur and checks |
| `examples/` | Code of four finished videos |
| `music/` | Five CC0 tracks |

Rights to the name, logo, fonts and music: see [NOTICE.md](NOTICE.md).
