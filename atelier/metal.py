"""Shared mesh data for the V2 sculpt, game skin and inspection renders.
The coordinate system is Citadel model pixels, down = +Y, nose = -Z.
No I&F triangles or texture coordinates are used in these assets.
"""
import os,sys,math,time,hashlib,pickle
from functools import lru_cache
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline,PchipInterpolator
from scipy.spatial.transform import Rotation
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from rig import pose,matrices,rot,KINDS
WORK=ROOT/".work"/"v2"
WORK.mkdir(parents=True,exist_ok=True)
RES=ROOT/"src/main/resources/assets/triunewyverns"
TEX=RES/"textures/entity"
SIDES=((-1,"R"),(1,"L"))
BASE,EYE,LID,MALE,HELM,COLLAR,BARD,TAIL,REMAINS,FEMALE,BOTH=range(11)
SIZE=2048
# All rectangles include an internal guard band. Disconnected surfaces never share a seam pixel.
RECT={
    "head": (0,0,1024,1024),
    "skin": (1024,0,512,512), "belly":(1536,0,512,512),
    "horn": (1024,512,256,512), "plate":(1280,512,256,512),
    "tooth":(1536,512,128,256), "iris":(1664,512,128,128),
    "wet":(1664,640,128,128),"gum":(1536,768,256,256),
    "sinew":(1792,512,256,512),
    "metal":(0,1024,256,256),"bone":(256,1024,256,256),"scales":(512,1024,256,256),
    "ear":(768,1024,256,256),"fin":(1024,1024,256,256),"flat":(1280,1024,256,256),
    "scar":(1536,1024,256,256),"wattle":(1792,1024,256,256),
    **{f"wing{i}":(408*i,1280,408,768) for i in range(5)}
}
def arr(x):return np.asarray(x,dtype=np.float64)
def norm(x,axis=-1):
    a=arr(x)
    return a/np.maximum(np.linalg.norm(a,axis=axis,keepdims=True),1e-10)
def smooth(x):
    t=np.clip(x,0,1)
    return t*t*(3-2*t)
def between(a,b,x):
    return a+(b-a)*x
def rgb(h):
    if isinstance(h,str):return np.array(tuple(bytes.fromhex(h)),float)/255
    return np.asarray(h,float)
def UV(key,uv):
    x,y,w,h=RECT[key]
    u=arr(uv)
    return (u*[w-6,h-6]+[x+3,y+3])/SIZE
def normals(p,t):
    f=p[t]
    n=np.cross(f[:,1]-f[:,0],f[:,2]-f[:,0])
    sums=np.zeros_like(p,dtype=float)
    for i in range(3):np.add.at(sums,t[:,i],n)
    return norm(sums)
def tri(q):
    q=np.asarray(q,np.int32)
    if q.shape[1]==3:return q
    return np.vstack((q[:,[0,1,2]],q[q[:,2]!=q[:,3]][:,[0,2,3]]))
def quads(t):
    t=np.asarray(t,np.int32)
    if t.shape[1]==4:return t
    return t[:,[0,1,2,2]]
def rect_grid(rows,columns,flip=False):
    a=(np.arange(rows-1)[:,None]*columns+np.arange(columns-1)[None,:]).ravel()
    q=np.stack([a,a+1,a+columns+1,a+columns],1)
    return q[:,::-1] if flip else q

def cache_key(*parts):
    return hashlib.sha1(pickle.dumps(parts,protocol=4)).hexdigest()[:16]
def relative(k,anchor,bone):
    t=matrices(pose(k))
    return np.linalg.inv(t[bone])@t[anchor]
def apply(T,p):
    return np.asarray(p)@T[:3,:3].T+T[:3,3]
def flip_for(p,q,normals_out):
    # Consistent orientation is important for normals in other DCC packages, even though
    # the game skin uses a two-sided render pass for the sails.
    samples=p[q[:,:3]]
    n=np.cross(samples[:,1]-samples[:,0],samples[:,2]-samples[:,0])
    if np.sum(n*normals_out[q[:,0]])<0:
        return q[:,::-1]
    return q

# Each named material receives four vertex paint swatches. These are the four existing color variants.
# Low saturation under direct light, oxide stains and keratin tips painted into the maps.
SWATCHES={
"fire":[
    "a94a31 432f2d 67332a 241817 b0835e 574035 b99263 351e19 b04f2c e28232",
    "43614b 2f433e 394d3c 232d26 a59467 474338 98805e 2c2d21 97502f e18b40",
    "995e36 674631 795036 39251f c19661 5d4433 af8c64 462c1f b96330 ebab44",
    "605758 414046 514a4a 28242a 967a66 4e4141 a68c73 271f21 a64527 db793b"],
"ice":[
    "68899c 364d64 506980 293745 bdc7bd 738899 d5d2b4 223747 91bfcb c9f1fa",
    "bfccca 818e9c 9eafba 505864 e7dfc2 99a9ac ede1bd 586167 9fc5ce deffff",
    "355780 1c2f51 2e4568 192234 9baeb9 475b72 b6c2bc 172538 6a99c5 9ae8fc",
    "858b9e 494b61 62667d 2e3244 c9c4bc 7e8798 e0dac9 323849 94afd3 c4faff"],
"lightning":[
    "3c475e 26293b 3a394b 171622 978672 49414a ab9364 1c1925 a17a3e f4cb69",
    "61405d 3c2c44 49354e 24182a a58580 594354 b19670 281b2c b18346 ffd376",
    "985535 5b3832 6c4236 2f1e1d b99064 6e4d38 c0a16a 3a211c c88844 fee481",
    "333139 1e1c26 302c35 110f17 766856 39363e 998567 12121d 977642 f1c451"]
}
PAINT="skin armor flank night pale horn tip sail accent ember".split()
FIXED={
    "tooth":"c5aa7a","root":"653a20","socket":"180e0f","black":"0f0b0b","tongue":"a15355",
    "gum":"7f3935","gullet":"45212b","lid":"4c3433","bone":"c4ae86","cavity":"342920","ivory":"e5cfac",
    "iris":"ffffff","catch":"fff6ce","scar":"c59d85","silver":"c8c5b7","soot":"382f2e","white":"ffffff",
    "blood":"963b2d","brass":"cba865","strap":"5a3c29","etch":"ad8b54","steel":"f2f0ed"
}
@lru_cache(None)
def color(k,c):
    if c in FIXED:return np.tile(rgb(FIXED[c]),(4,1))
    ii=PAINT.index(c)
    return np.array([rgb(s.split()[ii]) for s in SWATCHES[k]])
def paint(k,c,n):
    if isinstance(c,str):return np.broadcast_to(color(k,c),(n,4,3)).copy()
    q=arr(c)
    if q.shape==(n,3):return np.repeat(q[:,None,:],4,axis=1)
    return np.broadcast_to(q,(n,4,3)).copy()
def palette(k,c1,c2,f):
    return between(color(k,c1),color(k,c2),np.array(f)[...,None,None])

class Part:
    """Per-point local coordinates with optional secondary, tertiary or skin weights."""
    def __init__(self,model,bone,positions,faces,uv,col,normal=None,light=0,rule=None,stage=None,mat='skin',name=None):
        self.name=model.group if name is None else name
        self.mat=mat
        self.bone=bone
        self.rule=model.rule if rule is None else rule
        self.stage=model.stage if stage is None else stage
        self.pos=arr(positions)
        self.faces=quads(faces)
        self.uv=arr(uv)
        self.rgb=paint(model.kind,col,len(self.pos))
        self.light=np.broadcast_to(light,(len(self.pos),)).astype(float).copy()
        self.n=normals(self.pos,tri(self.faces)) if normal is None else norm(normal)
        self.ao=np.ones(len(self.pos))
        self.binding={bone:[self.pos,np.ones(len(self.pos)),self.n]}
        self.flex=False
        n=len(self.pos)
        assert self.pos.shape==(n,3) and self.n.shape==(n,3) and self.uv.shape==(n,2) and self.rgb.shape==(n,4,3)
        assert np.isfinite(self.pos).all() and np.isfinite(self.uv).all() and np.isfinite(self.n).all()
        assert self.faces.max()<n and self.faces.min()>=0
        model.parts.append(self)
    def rebase(self,k,newbone):
        t=relative(k,self.bone,newbone)
        self.pos=apply(t,self.pos)
        self.n=self.n@t[:3,:3].T
        self.binding={newbone:[self.pos,np.ones(len(self.pos)),self.n]}
        self.bone=newbone
        return self
    def weights(self,mat,mix):
        src=mat[self.bone]
        b={}
        for joint,w in mix.items():
            t=np.linalg.inv(mat[joint])@src
            b[joint]=[apply(t,self.pos),arr(w),self.n@t[:3,:3].T]
        self.binding=b
        return self
    def deformed(self,m):
        p=0.;n=0.
        for bone,(a,w,no) in self.binding.items():
            p=p+apply(m[bone],a)*w[:,None]
            n=n+(no@m[bone][:3,:3].T)*w[:,None]
        return p,norm(n)

class Beast:
    def __init__(self,k):
        self.kind=k
        self.parts=[]
        self.name('skin')
        self.rng=np.random.default_rng(4146+KINDS.index(k))
        self.rest=matrices(pose(k))
    def name(self,s,rule=BASE,stage=1):
        self.group=s; self.rule=rule; self.stage=stage
    def make(self,*args,**kw):return Part(self,*args,**kw)
    def visible(self,stage=5,eye=True,male=True,bones=False,armor=(0,0,0,0)):
        for p in self.parts:
            if p.stage>stage:continue
            r=p.rule
            if r in (HELM,COLLAR,BARD,TAIL):
                if not armor[r-HELM]: continue
            elif r==BOTH:pass
            elif bones:
                if r!=REMAINS:continue
            elif r==REMAINS or (r==EYE and not eye) or (r==LID and eye) or (r==MALE and not male) or (r==FEMALE and male):
                continue
            yield p
    def ao(self,refresh=False):
        """Ray traced local ambient occlusion on the skin, without any changes to world lighting."""
        from embreex.rtcore_scene import EmbreeScene
        from embreex.mesh_construction import TriangleMesh
        for skeleton in [False,True]:
            parts=[p for p in self.parts if ((p.rule==REMAINS)==skeleton) and p.rule not in (LID,HELM,COLLAR,BARD,TAIL,FEMALE)]
            if not parts:continue
            xyz=[]; nn=[]; faces=[]; start=0
            for p in parts:
                x,n=p.deformed(self.rest)
                xyz.append(x)
                nn.append(n)
                if p.mat!='sail':faces.append(tri(p.faces)+start)
                start+=len(p.pos)
            if not faces:continue
            pts=np.concatenate(xyz).astype("f4")
            normals_in=np.concatenate(nn).astype('f4')
            ids=np.concatenate(faces).astype('i4')
            path=WORK/("ao_"+cache_key(3,pts,ids,normals_in)+".npy")
            if path.exists() and not refresh:
                ao=np.load(path)
            else:
                scene=EmbreeScene()
                mesh=TriangleMesh(scene,pts,ids)
                origin=pts+.034*normals_in
                ao=np.zeros(len(pts))
                # Uniform Fibonacci directions, reflected into each hemisphere.
                count=64
                for i in range(count):
                    t=(i+.5)/count
                    a=i*2.39996323
                    d=np.array([np.sqrt(1-t*t)*math.cos(a),t,np.sqrt(1-t*t)*math.sin(a)],np.float32)
                    w=np.sum(normals_in*d[None,:],axis=1)
                    ds=np.sign(w)[:,None]*d[None,:]
                    dist=scene.run(origin.copy(),np.ascontiguousarray(ds),query="DISTANCE")
                    ao+=np.abs(w)*np.exp(-np.minimum(dist,40)*.52)
                ao=np.clip(1-ao*1.55/count,.28,1)
                np.save(path,ao)
            start=0
            for p in parts:
                a=ao[start:start+len(p.pos)]
                p.ao=a if p.mat not in ('eye','sail','wet') else .76+.24*a
                start+=len(p.pos)
    def report(self):
        for state in [dict(),dict(bones=True),dict(armor=[1]*4)]:
            parts=list(self.visible(**state))
            print(self.kind,state,len(parts),'parts',sum(len(p.pos) for p in parts),'verts',sum(len(p.faces) for p in parts),'quads',flush=True)

def parallel_frames(path,ref):
    tangent=norm(np.gradient(path,axis=0))
    prev=norm(ref); u=[];v=[]
    for d in tangent:
        if abs(d@prev)>.993:prev=[0,1,0] if abs(d[1])<.99 else [0,0,1]
        side=norm(np.cross(d,prev))
        prev=norm(np.cross(side,d))
        u.append(prev);v.append(side)
    return np.array(u),np.array(v)
def inter(a,ts,cubic=True):
    s=arr(a)
    if len(s)==1:return np.repeat(s,len(ts),axis=0)
    if not cubic or len(s)==2:return PchipInterpolator(np.linspace(0,1,len(s)),s,axis=0)(ts)
    return CubicSpline(np.linspace(0,1,len(s)),s,axis=0,bc_type="natural")(ts)

def hull(m,bone,path,radii,col="skin",tile="skin",sides=9,rows=None,ref=(1,0,0),taper=0,
         offset=0,rough=.015,flute=0,crease=0,exponent=1,cap=True,uvspan=(0,0,1,1),basis=None,
         tint=None,jitter=.02,custom=None,**kw):
    """Rounded, fluted sweep. Interpolate the axis and transport a cross-section along its bends."""
    rows=rows or len(path)
    tt=np.linspace(0,1,rows)
    path=inter(path,tt)
    rr=inter([(r,r) if np.isscalar(r) else r for r in radii],tt,False)
    if basis is None:u,v=parallel_frames(path,ref)
    else:
        u=np.tile(basis[0],(rows,1));v=np.tile(basis[1],(rows,1))
    t,a=np.meshgrid(tt,np.linspace(0,np.pi*2,sides+1),indexing='ij')
    a=a+offset+taper*t
    def power(x):return np.sign(x)*np.abs(x)**exponent
    scale=1+rough*(np.cos(a*3.0+t*3.51)+.53*np.sin(a*5.0-t*4.2)) + flute*np.cos(a*6+t*.91)
    scale+=crease*np.sin(t*18.2+.62*np.sin(a*2.0+t))
    x=power(np.cos(a))*rr[:,0,None]*scale
    y=power(np.sin(a))*rr[:,1,None]*scale
    delta=u[:,None]*x[...,None]+v[:,None]*y[...,None]
    p=path[:,None,:]+delta
    if custom is not None:p=custom(p,t,a)
    p=p.reshape((-1,3))
    q=rect_grid(rows,sides+1)
    q=flip_for(p,q,delta.reshape((-1,3)))
    verts=len(p)
    if cap:
        ends=[]
        for i in (0,rows-1):
            r=np.arange(sides)+i*(sides+1)
            if (i==0)^(int(q[0,0])!=0):r=r[::-1]
            for j in range(1,len(r)-1,2):ends.append([r[0],r[j],r[j+1],r[min(j+2,len(r)-1)]])
        q=np.vstack((q,ends))
    n=normals(p,tri(q))
    rim=n.reshape(rows,sides+1,3)
    rim[:,0]=rim[:,-1]=norm(rim[:,0]+rim[:,-1])
    # Keep normals on the outside even on a very tight hook.
    n=np.where((n*delta.reshape(-1,3)).sum(axis=1)[:,None]<0,-n,n)
    u0,v0,us,vs=uvspan
    uu=u0+us*np.broadcast_to(np.linspace(0,1,sides+1),t.shape)
    vv=v0+t*vs
    uv=UV(tile,np.stack((uu,vv),2).reshape(-1,2))
    if isinstance(col,(tuple,list)) and isinstance(col[0],str):
        c=inter([color(m.kind,j) for j in col],tt,False)
        c=np.repeat(c,sides+1,axis=0)
    else:c=paint(m.kind,col,verts)
    if tint:c=tint(c,t.ravel(),a.ravel(),p)
    if jitter:
        vnoise=m.rng.normal(1,jitter,size=t.shape)
        vnoise[:,-1]=vnoise[:,0]
        c*=vnoise.reshape(-1,1,1)
    part=m.make(bone,p,q,uv,c,normal=n,mat=tile,**kw)
    part.grid=(rows,sides+1,cap)
    return part

def prong(m,bone,path,width,col=("night","horn","tip"),tile="horn",sides=7,**kw):
    if np.isscalar(width):
        width=[max(.013,width*(1-s)**.85) for s in np.linspace(0,1,len(path))]
    return hull(m,bone,path,width,col,tile,sides,**kw)
