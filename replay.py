"""Verify scoring, the timer, rematch and a deterministic input replay through the public runner."""
import argparse
import json
from pathlib import Path
import subprocess as sp
from make import run

def replay(kit,project,out):
    out.mkdir(parents=True,exist_ok=False)
    scene=run(kit,project,"build","1")
    tape=out/"kick.txt"
    tape.write_text("seed 1\n1 1 4 0 1 0 -0.23\n55 1 4 0 0 0 -0.23\n5762 1 4 0 1 0 -0.23\n5816 1 4 0 0 0 -0.23\n")
    cmd=[kit.with_name("run-game.exe"),project/"tideball.wasm","--level",project/scene["file"],
         "--input",tape,"--folder",out/"runtime","--ticks","6000","--fast","--json"]
    def play():
        stream=sp.check_output(cmd,timeout=90)
        events=[json.loads(line) for line in stream.splitlines()]
        summary=next(e for e in events if e.get("event")=="summary")
        if summary["ticks"]!=6000 or summary["failures"]: raise AssertionError(summary)
        return [(e["tick"],e["text"]) for e in events if e.get("event")=="log"]
    first=play()
    print(first)
    if first!=play(): raise AssertionError("event replay mismatch")
    if len(first)!=3 or "Goal" not in first[0][1] or "Final Coral 2 Blue 0" not in first[1][1]:
        raise AssertionError("missed shot, goal farming or wrong result")
    if first[1][0]!=5401 or first[2][0]<5761 or "Coral 2 Blue 0" not in first[2][1]:
        raise AssertionError("the rematch must reset the scores after six seconds")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("kit","project","out"): p.add_argument(name,type=Path)
    replay(**vars(p.parse_args()))
