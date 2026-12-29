"""Collect silent stills for locating captions on the source disc."""
import json
import subprocess
from disc import SOURCE, WORK

def inspect(write):
    files = {}
    for path in sorted((SOURCE/"disc/STREAM").glob("*.SFD")):
        meta = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
            "stream=codec_name,codec_type,duration,width,height", "-of", "json", str(path)])
        streams = json.loads(meta)["streams"]
        video = next(item for item in streams if item["codec_type"] == "video")
        seconds = float(video["duration"])
        print(path.name,seconds,video["width"],video["height"])
        files[path.name] = streams
        if write:
            folder = WORK / "ui" / "movies"
            folder.mkdir(exist_ok=True)
            frame = folder / (path.stem + ".png")
            if not frame.exists():
                subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-an",
                    "-vf", f"fps=12/{seconds},scale=220:165,tile=4x3", "-frames:v", "1", str(frame)],check=True)
    if write:
        (WORK / "ui/movies/index.json").write_text(json.dumps(files,indent=2),encoding="utf8")

if __name__ == "__main__":
    import sys
    inspect("--write" in sys.argv)
