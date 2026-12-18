"""Read joint transforms for local fitting only. No upstream geometry or UVs are exported."""
import os, io, json, re, zipfile
from pathlib import Path
from functools import lru_cache

ROOT=Path(__file__).resolve().parent.parent
MC=Path(os.environ.get("MC_HOME",ROOT.parent/".minecraft")).resolve()
GAME="1.20.1"
IAF_PATTERN=f"iceandfire-2.1.13-{GAME}*.jar"
CITADEL_PATTERN=f"citadel-2.*-{GAME}.jar"

def profile_name():
    if os.environ.get("MC_PROFILE"):return os.environ["MC_PROFILE"]
    for directory in sorted((MC/"versions").glob(f"{GAME}*")):
        mods=directory/"mods"
        if any(mods.glob(IAF_PATTERN)) and any(mods.glob(CITADEL_PATTERN)):
            return directory.name
    return next((d.name for d in sorted((MC/"versions").glob(f"{GAME}-*"))
                 if "forge" in d.name.lower()), f"{GAME}-forge-47.4.28")

VERSION=profile_name()
PROFILE=MC/"versions"/VERSION

def mod_jar(variable, pattern):
    if os.environ.get(variable):
        return Path(os.environ[variable]).resolve()
    for base in (PROFILE,MC):
        matches=sorted((base/"mods").glob(pattern))
        if len(matches)>1:
            raise ValueError(f"Multiple matches for {pattern} in {base/'mods'}. Set {variable}.")
        if matches:
            return matches[0]
    return PROFILE/"mods"/pattern

IAF=mod_jar("IAF_JAR",IAF_PATTERN)
CITADEL=mod_jar("CITADEL_JAR",CITADEL_PATTERN)
KINDS=("fire","ice","lightning")

@lru_cache(None)
def pose(kind="fire", name="Ground"):
    t=kind+"dragon"
    # 1.20.1 uses snake_case, including epic_roar2 and wing_blast1.
    name=re.sub(r"(?<=[a-z])(?=[A-Z])", "_", name).lower()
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
    import numpy as np
    x,y,z=np.radians(angles)
    cx,cy,cz=np.cos([x,y,z])
    sx,sy,sz=np.sin([x,y,z])
    return np.array([[cy*cz,sx*sy*cz-cx*sz,cx*sy*cz+sx*sz],
                     [cy*sz,sx*sy*sz+cx*cz,cx*sy*sz-sx*cz],
                     [-sy,sx*cy,cx*cy]])

def matrices(rig):
    import numpy as np
    m={}
    for bone,(parent,p,r) in rig.items():
        a=np.eye(4)
        a[:3,:3]=rot(r)
        a[:3,3]=p
        m[bone]=m[parent] @ a if parent else a
    return m

def at(m,key,pos=(0,0,0)):
    import numpy as np
    return (m[key] @ np.r_[pos,1])[:3]

if __name__=="__main__":
    import numpy as np
    keys=['BodyUpper','ThighL','ToeL2','Neck1','Neck2','Neck3','Head','Jaw','Tail1','Tail5','Club','armL1','armL2','fingerL1.1','fingerL1.2','fingerL2.2','fingerL3.2','fingerL4.2']
    for k in KINDS[1:]:
        print(k,[(i,pose(k)[i]) for i in keys if pose(k)[i]!=pose()[i]])
    for n in ['Ground','Flying','Flight1','Flight2','Flight3','Flight4','Flight5','Flight6','Sleeping','Sitting','EpicRoar2']:
        print(n)
        m=matrices(pose("fire",n))
        print(' '.join(f'{i} {np.round(at(m,i),1)}' for i in keys[:11]))
        print(' '.join(f'{i} {np.round(at(m,i),1)}' for i in keys[11:14]))
        print('tips',*[np.round(at(m,i,(0,17-j,0)),1) for j,i in enumerate(keys[14:])])
