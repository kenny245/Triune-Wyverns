"""Read joint transforms for local fitting only. No upstream geometry or UVs are exported."""
import os, io, json, zipfile
from pathlib import Path
from functools import lru_cache
import numpy as np

ROOT=Path(__file__).resolve().parent.parent
MC=Path(os.environ.get("MC_HOME",ROOT.parent/".minecraft")).resolve()
def profile_name():
    if os.environ.get("MC_PROFILE"):return os.environ["MC_PROFILE"]
    candidates=[p.parent.parent for p in sorted((MC/"versions").glob("1.18.2*/mods/iceandfire-2.1.13-1.18.2.jar"))
                if (p.parent/"citadel-1.11.3-1.18.2.jar").is_file()]
    return candidates[0].name if candidates else "1.18.2-Forge"
VERSION=profile_name()
PROFILE=MC/"versions"/VERSION
IAF=Path(os.environ.get("IAF_JAR", PROFILE/"mods/iceandfire-2.1.13-1.18.2.jar"))
CITADEL=Path(os.environ.get("CITADEL_JAR", PROFILE/"mods/citadel-1.11.3-1.18.2.jar"))
KINDS=("fire","ice","lightning")

@lru_cache(None)
def pose(kind="fire", name="Ground"):
    t=kind+"dragon"
    with zipfile.ZipFile(IAF) as jar:
        with zipfile.ZipFile(io.BytesIO(jar.read(f"assets/iceandfire/models/tabula/{t}/{t}_{name}.tbl"))) as tbl:
            js=json.loads(tbl.read("model.json"))
    rig={}
    def rec(nodes,parent):
        for c in nodes:
            key=c["name"]
            rig[key]=(parent,tuple(c["position"]),tuple(c["rotation"]))
            rec(c["children"],key)
    rec(js["cubes"],None)
    return rig

def rot(angles):
    x,y,z=np.radians(angles)
    cx,cy,cz=np.cos([x,y,z])
    sx,sy,sz=np.sin([x,y,z])
    return np.array([[cy*cz,sx*sy*cz-cx*sz,cx*sy*cz+sx*sz],
                     [cy*sz,sx*sy*sz+cx*cz,cx*sy*sz-sx*cz],
                     [-sy,sx*cy,cx*cy]])

def matrices(rig):
    m={}
    for bone,(parent,p,r) in rig.items():
        a=np.eye(4)
        a[:3,:3]=rot(r)
        a[:3,3]=p
        m[bone]=m[parent] @ a if parent else a
    return m

def at(m,key,pos=(0,0,0)):
    return (m[key] @ np.r_[pos,1])[:3]

if __name__=="__main__":
    keys=['BodyUpper','ThighL','ToeL2','Neck1','Neck2','Neck3','Head','Jaw','Tail1','Tail5','Club','armL1','armL2','fingerL1.1','fingerL1.2','fingerL2.2','fingerL3.2','fingerL4.2']
    for k in KINDS[1:]:
        print(k,[(i,pose(k)[i]) for i in keys if pose(k)[i]!=pose()[i]])
    for n in ['Ground','Flying','Flight1','Flight2','Flight3','Flight4','Flight5','Flight6','Sleeping','Sitting','EpicRoar2']:
        print(n)
        m=matrices(pose("fire",n))
        print(' '.join(f'{i} {np.round(at(m,i),1)}' for i in keys[:11]))
        print(' '.join(f'{i} {np.round(at(m,i),1)}' for i in keys[11:14]))
        print('tips',*[np.round(at(m,i,(0,17-j,0)),1) for j,i in enumerate(keys[14:])])
