"""Replay a route through the installed flycast-ai controller in a fresh profile."""
import argparse
from datetime import datetime
from pathlib import Path
import subprocess
import sys

from disc import WORK

ROOT = WORK / "emulator" / "headless"
CONTROLLER = Path.home() / ".codex/skills/flycast-ai/scripts/play.py"

def run(image, commands, seeds):
    target = WORK / "emulator" / "runs" / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    command = [sys.executable, "-B", "-u", str(CONTROLLER), str(image.resolve()),
               "--root", str(ROOT), "--out", str(target)]
    for seed in seeds:
        command.extend(["--seed", str(seed.resolve())])
    print("Run", target, flush=True)
    subprocess.run(command, input=commands, text=True, check=True)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("image",type=Path)
    parser.add_argument("route",type=Path)
    parser.add_argument("--seed",action="append",type=Path,default=[])
    args = parser.parse_args()
    run(args.image,args.route.read_text(encoding="utf8"),args.seed)
