"""Run from the games repository. Preserve every completion interval in the results."""
from pathlib import Path
import math
import statistics
import json
import subprocess
import argparse

def summary(samples):
    if len(samples) < 1000 or not all(math.isfinite(x) and x > 0 for x in samples):
        raise ValueError("need at least 1000 positive frame intervals")
    ordered = sorted(samples)
    tail = math.ceil(len(samples)*0.01)
    return dict(mean_fps=1000/statistics.mean(ordered), low_1pct_fps=1000/statistics.mean(ordered[-tail:]),
                p50_ms=statistics.median(ordered), p99_ms=ordered[-tail-1])

def collect(render, project, dest):
    level, = (project/".studio-cache").glob("*.level")
    dest.mkdir(parents=True,exist_ok=False)
    for i in range(6):
        cmd = [render, project/"regatta.wasm", "--level", level, "--scenery", "none",
               "--backend","dx12","--folder",dest/"runtime","--size","1920x1080","--eye","0,44,124",
               "--look","0,0,-12","--ticks","60","--every","1","--frames","2041","--json",
               "--intervals","--out",dest/"last.png"]
        if i == 5:
            cmd.extend(["--pace", "8"])
        result = json.loads(subprocess.check_output(cmd,timeout=120))
        result.pop("pictures")
        result["pace_ms"] = 8 if i == 5 else 0
        if result["objects"]["all"] < 100016 or len(result["intervals_ms"]) != 2040:
            raise RuntimeError(result["objects"])
        result["sample"] = summary(result["intervals_ms"][240:])
        (dest/f"run-{i}.json").write_text(json.dumps(result,indent=2)+"\n")
        print(result["objects"],result["sample"],flush=True)

if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ["render","project","dest"]:
        parser.add_argument(key,type=Path)
    collect(**vars(parser.parse_args()))
