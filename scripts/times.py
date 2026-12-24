"""Local capture times of clips, one "file,YYYY-MM-DDTHH:MM:SS" line per path read from stdin.
iPhones store a local time (creationdate) and a UTC time (creation_time). The UTC one is only a fallback and is
turned into this computer's time zone, so that clips and photos share one clock."""
import datetime as dt, json, os, subprocess, sys

def local(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format_tags", "-of", "json", path], capture_output=True, text=True)
    tags = json.loads(r.stdout or "{}").get("format", {}).get("tags", {})
    s = tags.get("com.apple.quicktime.creationdate")
    if s: return s[:19]
    u = tags.get("creation_time")
    if not u: return ""
    return dt.datetime.fromisoformat(u[:19]).replace(tzinfo=dt.timezone.utc).astimezone().strftime("%Y-%m-%dT%H:%M:%S")

for p in filter(None, (l.rstrip("\n") for l in sys.stdin)): print(f"{os.path.basename(p)},{local(p)}")
