"""Build the portable game and author its editable scene through Rubrix Studio's kit."""
import argparse
import json
import math
import os
from pathlib import Path
import random
import shutil
import subprocess

HERE = Path(__file__).resolve().parent

def run(kit, dest, *args):
    command = [kit, "--json", dest]
    payload = None
    if isinstance(args[0], dict):
        payload = json.dumps(args[0]).encode()
        args = ("run", "-")
    result = subprocess.run([*command, *args], input=payload, capture_output=True, timeout=150)
    if result.returncode:
        raise RuntimeError((result.stderr + result.stdout)[:2000].decode(errors="replace"))
    return json.loads(result.stdout)

def build(name, target):
    registry = Path(os.environ.get("CARGO_HOME", Path.home()/".cargo"))/"registry/src"
    flags = ["-Ctarget-feature=+simd128", "--remap-path-prefix="+str(Path.home())+"=~",
             "--remap-path-prefix="+str(registry)+"=registry", "--remap-path-prefix="+str(HERE.parent)+"=."]
    subprocess.run(["cargo", "build", "--locked", "--release", "-p", name, "--target",
                    "wasm32-unknown-unknown", "--target-dir", target],
                   cwd=HERE, env=dict(os.environ, CARGO_ENCODED_RUSTFLAGS=chr(31).join(flags)), check=True)
    return target/"wasm32-unknown-unknown/release"/(name+".wasm")

def scene(compare=False):
    edits = [dict(op="scene", name="Breakwater" if not compare else "Control")]
    total = 0

    def item(name, pos, size, colour, shape="block", rot=(0,0,0), solid=False, grid=None):
        nonlocal total
        parts = dict(visual=dict(shape=shape, colour=colour))
        if solid:
            parts["body"] = dict(shape=shape, friction=0.55, bounce=0.45)
        edit = dict(op="create", name=name, scene="1", parts=parts,
                    transform=dict(position=pos, scale=size, rotation=rot))
        if grid:
            counts, step = grid
            edit.update(op="grid", counts=counts, step=step)
            total += math.prod(counts)
        else:
            total += 1
        edits.append(edit)

    def camera(pos, target, fov):
        edits.append(dict(op="create", name="Broadcast", scene="1", transform=dict(position=pos),
                          parts=dict(camera=dict(target=target, fov=fov))))

    if compare:
        camera([0,44,124], [0,0,-12], 60)
        item("Tile",[-199.5,0,-124.5],[0.92,0.5,0.92],"#278faa",grid=([400,1,250],[1,0,1]))
        return edits
    camera([23,19,30],[0,2,0],54)
    edits.append(dict(op="environment",scene="1",values=dict(direction=[-0.6,0.88,0.33],
                      sun=[1.17,0.99,0.82],zenith=[0.06,0.31,0.61],horizon=[0.63,0.82,0.92],fog=0.0026)))
    ink, ivory, gold, sea = "#122e47","#fff5d5","#ffb522","#0b99b3"
    item("Sea",[0,-4,0],[1500,1,1500],sea,"plane")
    item("Hull",[0,-2.1,0],[32,3.8,46],ink)
    item("Pitch",[0,-0.28,0],[28,0.56,40],"#137e7c",solid=True)
    for i in range(10):
        item("Stripe",[0,0.004,i*4-18],[27.9,0.006,3.96],["#209988","#21897f"][i%2])
    item("Halfway",[0,0.016,0],[28,0.012,0.13],ivory)
    for i in range(72):
        t = i*math.tau/72
        item("Centre circle",[4*math.sin(t),0.018,4*math.cos(t)],[0.37,0.01,0.13],ivory,rot=[0,i*5,0])
    for s,colour in [(-1,"#0089ef"),(1,"#fa4c35")]:
        def side(name,x,y,z,w,h,d,c,solid=False):
            item(name,[x,y,z*s],[w,h,d],c,solid=solid)
        side("Goal lane",0,0.017,17.4,11.8,0.015,5,colour)
        side("Line",0,0.028,14.95,12,0.012,0.16,ivory)
        side("Rebound",0,1.5,20.2,28.5,3,0.4,ink,True)
        side("Net",0,2.4,19.93,11.9,4.8,0.12,colour,True)
        for x in range(-5,6):
            side("String",x,2.4,19.83,0.03,4.6,0.03,ivory)
        for y in range(1,5):
            side("String",0,y,19.83,12,0.03,0.03,ivory)
        for x in [-1,1]:
            side("Upright",x*6,2.38,18.55,0.44,4.76,0.5,ivory,True)
            side("Board",x*10,1.05,18.8,8,2.1,0.45,colour,True)
            side("Coping",x*10,2.12,18.8,8,0.12,0.56,ivory)
            side("Line",x*13.4,0.016,9.4,0.12,0.01,18.8,ivory)
            for k in range(3):
                side("Pip",x*(8+k*1.6),1,18.51,0.85,0.4,0.07,ivory)
            # Harbour signal towers and pennants.
            for j in range(6):
                item("Tower",[x*13,1.1+j*2,22*s],[3.3-j*0.23,2,3.3-j*0.23],
                     colour if j%2 else ivory,"cylinder")
            item("Gallery",[x*13,12.2,22*s],[3.2,0.48,3.2],ink,"cylinder")
            item("Fresnel",[x*13,13.2,22*s],[2,1.65,2],gold,"cylinder")
            item("Cap",[x*13,14.6,22*s],[3.1,1.6,3.1],colour,"cone")
            for j in range(5):
                side("Spar",x*(15.6+j*2),4,15,0.16,9,0.16,ink)
                side("Flag",x*(16.18+j*2),7.3,15,1.1,2.25,0.11,colour if j%2 else gold)
        side("Crossbar",0,4.9,18.55,12.5,0.48,0.54,ivory,True)
        side("Crown",0,5.55,18.72,13,0.95,0.6,colour)
        for i in [-1,0,1]:
            item("Buoy",[i*1.3,5.6,s*18.34],[0.54,0.54,0.54],gold if i==0 else ivory,"ball")
        item("Side wall",[14.2*s,1.05,0],[0.4,2.1,40],ink,solid=True)
        item("Rail",[14.2*s,2.13,0],[0.6,0.14,40],gold)
        for i in range(14):
            x = s*(15+i*0.95)
            item("Terrace",[x,i*0.49,0],[1,3,39],ink)
            for j in range(6):
                c = [ivory,colour,"#04678b",gold][(j+i//4)%4]
                item("Seats",[x,i*0.49+1.6,j*6.4-18.7],[0.77,0.52,0.62],c,grid=([1,1,8],[0,0,0.75]))
        for z in range(-18,20,3):
            item("Rail marker",[13.96*s,1,z],[0.08,0.7,1.75],ivory if z%2 else colour)
        # Each bank has an awning with a contrasting leading edge.
        for j in range(8):
            item("Stand roof",[s*26,11,j*5-17.5],[8,0.44,5],ivory if j%2 else colour,rot=[0,0,-s*12])
            item("Post",[s*28,5,j*5-17.5],[0.44,10,0.44],ink)
    rng = random.Random(730)
    for i in range(90):
        t = i*math.tau/90
        x,z = math.sin(t)*rng.uniform(72,136), math.cos(t)*rng.uniform(72,136)
        h = rng.uniform(10,32)
        item("Cliff",[x,h/2-5,z],[rng.uniform(8,21),h,17],rng.choice(["#3f7795","#33757d","#306584"]),"cylinder")
        item("Headland",[x,h-5,z],[14,2,17],"#59b98a","cylinder")
    # Real authored geometry around the floating court. No scenery injected by a host.
    for side in (-1,1):
        for row in range(90):
            item("Wave",[-108,-3.45+rng.random()*0.09,side*(24+row*0.51)],[0.32,0.064,0.108],
                 rng.choice(["#22b1c6","#54d4d8","#008aa6"]),grid=([480,1,1],[0.45,0,0]))
    count = 100000-total
    rows, rest = divmod(count, 240)
    item("Foam",[-60,-3.34,-74],[0.33,0.06,0.09],"#6cd4db",grid=([240,1,rows],[0.5,0,-0.35]))
    if rest:
        item("Wake",[-60,-3.31,74],[0.3,0.08,0.1],ivory,grid=([rest,1,1],[0.5,0,0]))
    assert total == 100000
    return edits

def make(kit, dest, compare=False):
    name = "regatta" if compare else "tideball"
    if dest.exists():
        raise FileExistsError("Choose a fresh project folder")
    module = build(name, dest.resolve().parent/"module-build")
    run(kit,dest,"init",name.title())
    shutil.copyfile(module, dest/module.name)
    edits = scene(compare)
    edits.append(dict(op="game",scene="1",module=module.name,argument=""))
    run(kit,dest,dict(version=0,label="Build "+name,edits=edits))
    run(kit,dest,"validate")
    result = run(kit,dest,"build","1")
    if result["objects"] != 100000:
        raise RuntimeError(result)
    print(json.dumps(result))

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kit",type=Path)
    parser.add_argument("dest",type=Path)
    parser.add_argument("--compare",action="store_true")
    make(**vars(parser.parse_args()))
