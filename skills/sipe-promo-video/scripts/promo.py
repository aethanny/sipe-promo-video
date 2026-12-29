"""One command for every step, the same on Windows, Mac and Linux. Run it from the PROJECT folder.
<PY> is `py` on Windows and `python3` on Mac and Linux.

  <PY> <skill>/scripts/promo.py setup                              check that everything is installed
  <PY> <skill>/scripts/promo.py prep <shoot folder> [--ev 0.6] [--jobs 4]
  <PY> <skill>/scripts/promo.py inventory                          sheets of all clips and photos
  <PY> <skill>/scripts/promo.py preview videos/x.py 0,1,4,8        stills only  -> work/prev_x.jpg
  <PY> <skill>/scripts/promo.py render videos/x.py                 -> out/x_silent.mp4 + out/x_audio.wav
  <PY> <skill>/scripts/promo.py sound videos/x.py                  sound only
  <PY> <skill>/scripts/promo.py finish <render name> <final name> [--max-mb 22]   join, -14 LUFS, measure

Helpers, with the arguments shown in each file: bpm, grid, hide, certblur, qa_sheet."""
import argparse, os, subprocess, sys

S = os.path.dirname(os.path.abspath(__file__))
HELPERS = ("inventory", "bpm", "grid", "hide", "certblur", "qa_sheet")


def python(script, args=(), **env):
    """Run a Python file with the kit on the path, and with UTF-8 so that any file name works on Windows."""
    e = {**os.environ, "PYTHONUTF8": "1", "PROMO_ROOT": os.environ.get("PROMO_ROOT", os.getcwd())}
    for k in ("PREVIEW", "AUDIO_ONLY"): e.pop(k, None)
    e["PYTHONPATH"] = os.pathsep.join(filter(None, [S, e.get("PYTHONPATH")]))
    return subprocess.run([sys.executable, script, *args], env={**e, **env}).returncode


def setup():
    import importlib, shutil
    ok = sys.version_info >= (3, 9); print("OK  " if ok else "MISSING", "Python 3.9 or newer:", sys.version.split()[0])
    for m in ("numpy", "PIL", "scipy", "pillow_heif"):
        try: importlib.import_module(m); print("OK  ", m)
        except Exception as x: ok = False; print("MISSING", m, "->", x)
    for t in ("ffmpeg", "ffprobe"):
        p = shutil.which(t); ok = ok and bool(p); print("OK  " if p else "MISSING", t, p or "(open a new terminal after installing it)")
    print("Ready." if ok else "Not ready: run install_windows.bat or install_mac.sh, then try again."); return 0 if ok else 1


def main():
    for s in (sys.stdout, sys.stderr): s.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"): print(__doc__); return 0
    cmd, rest = sys.argv[1], sys.argv[2:]
    if cmd == "setup": return setup()
    if cmd in HELPERS: return python(os.path.join(S, cmd + ".py"), rest)
    a = argparse.ArgumentParser(prog=f"promo.py {cmd}")
    if cmd == "prep":
        a.add_argument("shoot"); a.add_argument("--ev", type=float, default=float(os.environ.get("LOOK_EV", 0.6)))
        a.add_argument("--jobs", type=int, default=int(os.environ.get("JOBS", 4))); o = a.parse_args(rest)
        import prep; return prep.main(o.shoot, o.ev, o.jobs)
    if cmd in ("preview", "render", "sound"):
        a.add_argument("video")
        if cmd == "preview": a.add_argument("times")
        o = a.parse_args(rest)
        return python(o.video, **({"PREVIEW": o.times} if cmd == "preview" else {"AUDIO_ONLY": "1"} if cmd == "sound" else {}))
    if cmd == "finish":
        a.add_argument("render"); a.add_argument("final"); a.add_argument("--max-mb", type=float, default=float(os.environ.get("MAX_MB", 22)))
        o = a.parse_args(rest); import finish; return finish.main(o.render, o.final, o.max_mb)
    print(__doc__); return 2


if __name__ == "__main__": sys.exit(main())
