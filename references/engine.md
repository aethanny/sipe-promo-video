# Functions (all come with `from kit import *`)

## Kit: use these first
- `title(text, size, fill, maxw, shadow)` headline. `pill(text, size, bg, fg, maxw)` label.
- `caption(frame, text, age, y=1400, size=62, ...)` yellow pill that pops in. `age` = seconds since it appeared.
- `shade(frame, top, bot)` dark fade behind text. `full(array)` array to picture.
- `Feed([(source, in, seconds, options), ...], w, h, t0)` joins shots; `.get(t)` gives the frame.
  Source `"4155"` is a clip, `"P:4228"` a photo. Options: `z0 z1 dx dy speed focus`. Use w, h for a
  small window, and t0 for the time at which the window starts.
- `cta(frame, age, [lines], sub, bg, y0)` end card with the right contact details.
- `run(name, total, make, audio)` preview, 4-part render or audio only. `make` and `audio` must be
  top-level functions, and `draw(frame, t)` may depend only on `t`, because each part starts midway.

# Engine underneath

Paths: `SKILL` (skill folder), `ROOT` (project = cwd or $PROMO_ROOT), `MUSIC`, `PX` = work/px,
`PHOTO`, `SAFE` = work/photo_safe. Bundled Inter weights: Medium, SemiBold, Bold, ExtraBold, Black; mono: Medium, Bold, ExtraBold.
Constants: `W, H, FPS` = 1080, 1920, 30; colours `YEL YEL2
INK PAPER WHITE RED GREEN`.

## Sources (generators of RGB uint8 frames; wrap in a lambda for shots)
- `clip_reader(clip, tin, dur, z0=1, z1=1.06, dx=0, dy=0, grade=True, w=W, h=H, extra="", speed=1)`
  (pass `grade=False` with prepared clips; `Feed` does)
  reads a proxy (`clip` = "3050" or a full name). dx and dy shift the crop (-1 to 1).
  `speed` > 1 fast-forwards. tin is clamped to the clip.
- `frame_reader(clip, tin, dur, w, h, speed)` returns frames at any window size (picture-in-layout).
- `photo_reader(path, dur, z0, z1, focus=(x,y))`: Ken Burns.
- `photo_fit_reader(path, dur, top=None)`: the whole photo over a blurred copy of itself.
- `photo_path(n)` prefers the blurred copy. `solid(color, dur)`. `clip_dur(clip)`.
- `nat_audio(clip, tin, dur, speed)`: the clip's own sound, for talking or real SFX.

## Drawing (PIL RGBA, cached)
- `text_img(text, font, size, fill, stroke=0, stroke_fill=INK, maxw=None, shadow=False)`.
  Font is "horse" or an Inter weight ("ExtraBold", "Bold", "SemiBold", ...).
- `mtext(text, weight, size, fill)`: JetBrains Mono.
- `box(im, fill, padx, pady, radius)` makes a pill or card. `stack(imgs, gap, align)` and
  `hstack` combine images.
- `place(frame, im, x, y, scale, alpha, anchor="tl"|"c"|"tc"|"tr", rot)`.
- `logo(size)`, `check_icon(size)`, `circle_crop`, `rounded(im, r)`, `gradient(top, height, strength)`.
- Easing: `clamp`, `ease_out`, `ease_in_out`, `back_out`.

## Render
- `render(path, shots, overlay)`: shots are `(factory, dur, "cut"|"punch"|"flash"|"dip")`.
  `overlay(frame_rgba, t, shot_index, t_in_shot)` draws on each frame. Returns
  `(starts, total)`.
- For custom layouts (receipt or CCTV style) use `Writer(path)`, `.write(rgba)`, `.close()`
  with your own frame loop.

## Audio
- `Mix(seconds)` then `.add(x, at, gain)` and `.out(seconds)` (peak normalise + 0.4 s fade).
- `write_wav`, `read_wav`, `mux(video, wav, out)`.
- SFX: `whoosh pop hit cash tick blip(f) buzz ding printer(dur) shutter`.
- `cc0_bed(mp3, seconds, ref_wav, offset, fade)`.
