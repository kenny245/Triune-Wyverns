"""Export the production mesh and two coarser index levels, without copies of the I&F rig."""
from metal import *
from animal import build
import struct
import json

def compiled(k):
    fingerprint=hashlib.sha256(b''.join(f.read_bytes() for f in sorted(Path(__file__).parent.glob("*.py")) if f.name not in ("scope.py","pack.py","export.py","blender_stage.py","inspect.py","viewer.py"))).hexdigest()[:12]
    path=WORK/(k+"_"+fingerprint+".pkl")
    if path.is_file():return pickle.loads(path.read_bytes())
    m=build(k)
    m.ao()
    path.write_bytes(pickle.dumps(m,pickle.HIGHEST_PROTOCOL))
    return m

def stitch(q):
    # Two adjacent triangles can share a quad when their exact vertex/UV indices agree.
    pending={}
    merged=[]
    abc=q[:,:3]
    for i,(a,b,c) in enumerate(abc.tolist()):
        for x,y,z in [(a,b,c),(b,c,a),(c,a,b)]:
            if (y,x) in pending:
                j,d=pending[y,x]
                if d==z:continue
                u,v,w=abc[j]
                for l,r in ((u,v),(v,w),(w,u)):pending.pop((l,r),None)
                merged.append((x,d,y,z))
                break
        else:
            pending[a,b]=(i,c)
            pending[b,c]=(i,a)
            pending[c,a]=(i,b)
    merged.extend(q[i].tolist() for i in sorted({r[0] for r in pending.values()}))
    return np.array(merged,'i4')

def simple_grid(p,step):
    rows,cols,cap=p.grid
    # Shared boundaries must remain exactly aligned between neighboring strips.
    if p.mat=="sail" and p.flex:
        return p.faces
    mini=5 if cap or p.mat in ("horn","bone","skin","tooth","sinew","scales") else 3
    rc=max(2,math.ceil((rows-1)/step)+1)
    cc=max(min(mini,cols),math.ceil((cols-1)/step)+1)
    select=lambda high,n: np.rint(np.linspace(0,high-1,n)).astype("i4")
    remap=(select(rows,rc)[:,None]*cols+select(cols,cc)[None,:]).ravel()
    q=rect_grid(rc,cc)
    if cap:
        caps=[]
        for i in [0,rc-1]:
            r=np.arange(cc-1)+i*cc
            if i==0:r=r[::-1]
            for j in range(1,len(r)-1,2):
                caps.append([r[0],r[j],r[j+1],r[min(j+2,len(r)-1)]])
        q=np.vstack((q,caps))
    return remap[q]

def quality(p):
    q0=stitch(p.faces) if p.mat=='head' or p.name in ("Skull","Dentary") else p.faces
    # Keep wet surfaces, eyes and join points. Suppress minor ornament only at distance.
    blank=np.empty((0,4),np.int32)
    medium=simple_grid(p,2) if hasattr(p,'grid') else q0
    low=simple_grid(p,3) if hasattr(p,'grid') else q0
    if p.mat=='plate' and p.rule not in (HELM,COLLAR,BARD,TAIL):
        low=blank
    if p.mat in ("sinew","scales","fin") and len(p.pos)<46 and p.rule==BASE and p.bone not in ("Head","Jaw"):
        low=blank
    if p.name.startswith(("Nasal scutes","Orbit • lacrimal","Jugal arch","Quadrate spur","Toe bones")):
        low=blank
    if p.stage>=3 and p.rule!=BOTH:
        low=blank
    return (q0,medium,low)

def gamepaint(part):
    v=part.ao**.72
    boost=1.13 if part.mat not in ('sail','iris','metal','eye','wet') else 1.035
    return np.clip(np.rint(part.rgb*v[:,None,None]*boost*255),0,255).astype('u1')

def write(m):
    k=m.kind
    names={k for p in m.parts for k in p.binding}
    rig=pose(k)
    for b in tuple(names):
        while (b:=rig[b][0]):names.add(b)
    bones=[b for b in rig if b in names]
    dest=RES/'meshes'/f"{k}.twm"
    dest.parent.mkdir(parents=True,exist_ok=True)
    counts=np.zeros(3,"i4")
    active=set(m.visible())
    stack=max(len(p.binding) for p in m.parts)
    with dest.open('wb') as f:
        def put(fmt,*v):f.write(struct.pack(">"+fmt,*v))
        put('4sBH',b'TWV2',len(bones),len(m.parts))
        for b in bones:
            data=b.encode('ascii')
            put('H',len(data))
            f.write(data)
        for p in m.parts:
            head=set(p.binding).issubset({"Head","Jaw"})
            flags=int(p.flex)|(int(p.mat=="metal")<<1)|(int(head)<<2)|(int(getattr(p,"rider_clearance",False))<<3)
            horn=getattr(p,"horn_side",0)
            if horn:flags|=(16 if horn==1 else 32)
            if p.name in ("Palate","Tongue","Suspensorium"):flags|=64
            elif p.name=="Gular folds" and p.mat=='wattle':flags|=128
            qs=quality(p)
            if p in active:counts+=np.asarray([len(q) for q in qs])
            put("BBBHHHH",p.rule,p.stage,flags,len(p.pos),*[len(q) for q in qs])
            col=gamepaint(p)
            uv=np.clip(np.rint(p.uv*65535),0,65535).astype(">u2")
            light=np.rint(p.light*15).astype('u1')
            attrs=[(bones.index(b),xyz,w,np.rint(np.clip(n,-1,1)*32767).astype('i2')) for b,(xyz,w,n) in p.binding.items()]
            for i in range(len(p.pos)):
                binding=[(b,xyz[i],w[i],n[i]) for b,xyz,w,n in attrs if abs(w[i])>1e-7]
                assert len(binding)>0 and abs(sum(record[2] for record in binding)-1)<1.e-5
                f.write(uv[i].tobytes())
                f.write(col[i].tobytes())
                put('BB',light[i],len(binding))
                for b,xyz,w,n in binding:
                    put("Bffffhhh",b,*xyz,w,*n)
            for q in qs:
                assert q.size==0 or (q.min()>=0 and q.max()<len(p.pos))
                f.write(q.astype(">u2").tobytes())
    stat=dict(kind=k,bones=len(bones),parts=len(m.parts),max_weights=stack,quads_by_distance=counts.tolist(),bytes=dest.stat().st_size)
    print(stat,flush=True)
    return stat
if __name__=="__main__":
    for k in sys.argv[1:] or KINDS:
        m=compiled(k)
        write(m)
