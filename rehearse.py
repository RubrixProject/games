"""Exercise kit, a constrained MCP edit, offscreen Studio, Launcher and two installed revisions."""
from pathlib import Path
import argparse
import json
import os
import shutil
import subprocess as sp
import tempfile
from threading import Timer

from make import run

def edit(kit, project):
    # No export or network permission given to the editor.
    with sp.Popen([kit,project,"mcp","--allow","edit"],stdin=sp.PIPE,stdout=sp.PIPE) as proc:
        limit=Timer(45,proc.kill)
        limit.start()
        def request(n,method,**params):
            msg=dict(jsonrpc="2.0",method=method,params=params)
            if n: msg.update(id=n)
            proc.stdin.write(json.dumps(msg).encode()+b"\n")
            proc.stdin.flush()
            if n: return json.loads(proc.stdout.readline())["result"]
        def operation(n,op):
            result=request(n,"tools/call",name="run",arguments={"request":op})
            if result.get("isError"): raise RuntimeError(result["content"])
            return result["structuredContent"]
        try:
            request(1,"initialize",protocolVersion="2025-06-18",capabilities={},clientInfo={"name":"Tideball","version":"1"})
            request(0,"notifications/initialized")
            summary = operation(2,{"op":"summary"})
            batch=dict(version=0,expected=summary["revision"],label="Hang the festival pennants",edits=[
                dict(op="grid",scene="1",name="Pennant",counts=[21,1,1],step=[1,0,0],
                     transform=dict(position=[-10,8.5,z],scale=[0.6,1.3,0.12]),
                     parts=dict(visual=dict(shape="wedge",colour="#ffb622"))) for z in (-19,19)])
            operation(3,dict(batch,preview=True))
            operation(4,batch)
        finally:
            proc.stdin.close()
            proc.wait(timeout=10)
            limit.cancel()

def rehearse(kit,act,player,source,out):
    out.mkdir(parents=True,exist_ok=False)
    kit,act,player,source,out=[p.resolve() for p in (kit,act,player,source,out)]
    project=out/"editable"
    project.mkdir()
    for name in ("project.json","tideball.wasm"):
        shutil.copyfile(source/name,project/name)
    def export(version):
        reply=run(kit,project,dict(op="export",scene="1",slug="tideball",title="Tideball",creator="Rubrix Project",
              description="Kick three balls into the other net. Gold counts twice. First to seven or lead after 90 seconds.",
              version=version))
        dest=out/f"Tideball-{version}.rbix"
        shutil.copyfile(project/reply["file"],dest)
        print(dest.name,reply["bytes"],flush=True)
        return dest
    def cli(*args,home="host"):
        return [player,*args,"--data",out/home]
    def invoke(*args,**kwargs):
        result=sp.run(cli(*args,**kwargs),capture_output=True,timeout=100)
        if result.returncode: raise RuntimeError(result.stderr[:800])
        return [json.loads(v) for v in result.stdout.splitlines()]
    first=export(1)
    original=run(kit,project,"build","1")
    one=invoke("install",first,"--yes")[-1]["installed"]
    facts={}
    with sp.Popen(cli("host",one,"--seats","16","--quiet","--seconds","120"),stdout=sp.PIPE) as host:
        deadline=Timer(145,host.kill)
        deadline.start()
        try:
            invite=json.loads(host.stdout.readline())["link"]
            with sp.Popen(cli("join",invite,"--yes","--ticks","2200"),stdout=sp.PIPE) as guest:
                try:
                    edit(kit,project)
                    changed=run(kit,project,"build","1")
                    if changed["objects"]!=100042: raise AssertionError(changed)
                    tape=out/"inspect.txt"
                    tape.write_text(f'open "{project}"\nsettle\nwait 0.3\nsay\npicture changed.png\nrun Undo\nsettle\nwait 0.7\nsay\npicture studio.png\n')
                    sp.run([act,tape,"--into",out,"--size","1440x810"],check=True,timeout=55)
                    if run(kit,project,"build","1")["hash"]!=original["hash"]: raise AssertionError("Studio undo")
                    run(kit,project,"redo")
                    if run(kit,project,"build","1")["hash"]!=changed["hash"]: raise AssertionError("redo")
                    second=export(2)
                    if len(invoke("list"))!=1: raise AssertionError("implicit adoption")
                    for i in range(2):
                        opts=["--capture",out/"game.rgba"] if i==0 else ["--away"]
                        records=invoke("join",invite,"--yes","--ticks",str(390 if i==0 else 75),*opts,home="visitor")
                        status=records[-1]["events"]
                        remote=max(e.get("remote_frames",0) for e in status)
                        if not remote or bool(records[1]["fetched"])!=(i==0): raise AssertionError(status)
                        facts[("fresh","cached")[i]]=dict(transfer=records[1],remote=remote,
                            before_play_ms=records[-1]["before_play_ms"],control=next(e["control"] for e in status if "control" in e))
                    if host.poll()!=None or guest.poll()!=None: raise RuntimeError("session interrupted")
                finally:
                    if guest.poll() is None: guest.terminate()
                    guest.wait(timeout=10)
        finally:
            if host.poll() is None: host.terminate()
            host.wait(timeout=10)
            deadline.cancel()
    two=invoke("install",second,"--yes")[-1]["installed"]
    if one==two or len(invoke("list"))!=2: raise AssertionError("side-by-side")
    for slot in (one,two):
        events=invoke("play",slot,"--ticks","60","--away")[-1]["events"]
        if not any(e.get("ticks")==60 and e.get("failures")==0 for e in events): raise AssertionError(events)
    facts.update(undo_verified=True,old_and_new_playable=True)
    (out/"joins.json").write_text(json.dumps(facts,indent=2)+"\n")
    print(facts)
    sp.run(["ffmpeg","-v","error","-f","rawvideo","-s","1280x720","-pix_fmt","rgba","-framerate","30","-i",
            out/"game.rgba","-an","-c:v","libx264","-pix_fmt","yuv420p","-preset","veryfast","-crf","17",
            "-movflags","+faststart",out/"Tideball.mp4"],check=True,timeout=75)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("kit","act","player","source","out"):
        parser.add_argument(name,type=Path)
    with tempfile.TemporaryDirectory() as test_identity:
        os.environ["RUBRIX_SIGNING_DIR"]=test_identity
        rehearse(**vars(parser.parse_args()))
