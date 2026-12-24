"""Collect paired 16-player studio sessions. No external ports."""
from pathlib import Path
import argparse
import json
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from make import run

def record(kit,project,out):
    out.mkdir(parents=True,exist_ok=False)
    for i in range(3):
        for lag in ((0,100) if i%2==0 else (100,0)):
            data=run(kit,project,dict(op="multiplayer",scene="1",players=16,ticks=900,
                                      lag=lag,jitter=0,loss=2 if lag else 0))
            (out/f"room-{lag}-{i}.json").write_text(json.dumps(data,indent=2)+"\n")
            room=data["room"]
            if room["last_live"]!=16 or room["restarts"] or data["build"]["objects"]!=100000:
                raise RuntimeError(room)
            print(lag,i,room["tick_us"],max(room["kbit_s"]),flush=True)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("kit","project","out"):
        parser.add_argument(name,type=Path)
    record(**vars(parser.parse_args()))
