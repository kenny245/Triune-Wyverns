"""Volumetric skull and soft-tissue sculpt. Work in head-local coordinates so both jaws
share one fitted dental arcade. The skeletal shell has actual orbital and temporal windows."""
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.interpolate import PchipInterpolator
from skimage.measure import marching_cubes
import fast_simplification
import xatlas
from metal import *

# Forehead, nasal bridge and parietal proportions. Not uniform scale variants.
STYLE={"fire":(1.,1.,1.),"ice":(.96,1.06,1.035),"lightning":(.91,.95,1.073)}
def style(k):
    return arr(STYLE[k])
def shape(k,x):
    return arr(x)*style(k)

def union(a,b,k):
    q=np.maximum(k-np.abs(a-b),0)
    return np.minimum(a,b)-q*q/(4*k)
def cut(a,b,k):return -union(-a,b,k)
def sign(r):return np.sign(r)*np.abs(r)

class Volume:
    def __init__(self,low,high,pitch):
        self.pitch=pitch
        self.p0=np.array(low)
        x,y,z=[np.arange(i,j+p*.51,p,dtype="f4") for i,j,p in zip(low,high,[pitch]*3)]
        self.xx=x[:,None,None];self.y=y[None,:,None];self.z=z[None,None,:]
        self.x=np.abs(self.xx)
        self.v=None
    def ell(self,center,radius,rx=0,ry=0,rz=0,n=2):
        x,y,z=center
        w,h,l=radius
        dx=self.x-x;dy=self.y-y;dz=self.z-z
        # Inverse local-to-head orientation.
        if rx or ry or rz:
            a=rot((rx,ry,rz)).T.astype("f4")
            dx,dy,dz=[sum(v*f for v,f in zip((dx,dy,dz),row) if f) for row in a]
        if n==2:r=np.sqrt((dx/w)**2+(dy/h)**2+(dz/l)**2)
        else:r=(np.abs(dx/w)**n+np.abs(dy/h)**n+np.abs(dz/l)**n)**(1/n)
        return (r-1)*min(w,h,l)
    def add(self,center,radius,k=.18,**kw):
        b=self.ell(center,radius,**kw)
        self.v=b if self.v is None else union(self.v,b,k)
    def sub(self,center,radius,k=.1,**kw):
        self.v=cut(self.v,self.ell(center,radius,**kw),k)
    def shape(self,curve,n=2.32):
        a=np.array(curve)
        z=self.z.ravel()
        w,top,bot=PchipInterpolator(a[:,0],a[:,1:])(np.clip(z,a[0,0],a[-1,0])).astype('f4').T
        h=(bot-top)*.5
        center=top+h
        dr=(np.abs(self.x/w)**n+np.abs((self.y-center)/h)**n)**(1/n)
        d=(dr-1)*np.minimum(w,h)
        self.v=np.maximum(d,np.maximum(a[0,0]-self.z,self.z-a[-1,0])).astype('f4')
    def mesh(self,kind,jaw,skeletal,target):
        # Subtle bilateral variation at the bony prominences, never a perfectly mirrored toy.
        a,b,c=self.xx,self.y,self.z
        w=np.sin(a*3.13+c*1.73)*np.sin(3*b+.68*c)+.66*np.cos(a*5.28+b*2.7-c*4.49)
        w+=.72*np.sin(c*6.03+a*.8+b*.9)*np.cos(a*6.57+b*2.13)
        w+=.37*np.cos(c*13+a*3.1-b*2.3)*np.sin(a*7.8+b*5.7)
        v=self.v+.024*w
        v=gaussian_filter(v,sigma=.61)
        verts,indices,_,_=marching_cubes(v,0,spacing=(self.pitch,)*3,gradient_direction="ascent",allow_degenerate=False)
        verts=(verts+self.p0)*style(kind)
        # Discard tiny inclusions before simplification.
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components
        rows=indices.ravel()
        cols=np.roll(indices,1,axis=1).ravel()
        g=coo_matrix((np.ones(len(rows)),(rows,cols)),shape=(len(verts),len(verts)))
        n,label=connected_components(g,directed=False)
        if n>1:
            keep=np.bincount(label)[label]>max(len(label)*.002,40)
            indices=indices[keep[indices[:,0]]]
            indices=np.cumsum(keep)[indices]-1
            verts=verts[keep]
        p,f=fast_simplification.simplify(verts.astype('f8'),indices.astype('i4'),target_count=target,agg=6.3)
        # Correct winding using signed volume, not assumptions about the marching-cubes backend.
        t=p[f]
        if np.sum(np.cross(t[:,1],t[:,2])*t[:,0])<0:f=f[:,::-1].copy()
        norm1=normals(p,f)
        # Preserve the smaller topology while using the high resolution derivative for shading.
        grads=np.gradient(v,self.pitch)
        orig=((p/style(kind)-self.p0)/self.pitch).T
        n0=norm(np.stack([map_coordinates(g,orig,order=1,mode='nearest') for g in grads],1)/style(kind))
        newnorm=norm(.39*norm1+.61*n0)
        return p,f,newnorm

def carve_cranium(k,skeletal=False):
    v=Volume((-4.6,-4.33,-11.4),(4.6,2.92,2.53),.072 if not skeletal else .082)
    # A deep temporal box and a short overhanging premaxilla.
    v.shape([
        (-10.72,.18,.73,1.04),(-10.58,.84,.15,1.19),(-10.27,1.43,-.64,1.17),
        (-9.71,1.77,-1.16,1.04),(-8.9,1.87,-1.29,.85),(-7.86,1.77,-1.16,.76),
        (-6.77,1.92,-1.31,.86),(-5.56,2.16,-1.56,.71),(-4.55,2.43,-2.12,.83),
        (-3.42,2.81,-2.61,1.18),(-2.34,3.08,-2.74,1.62),(-1.06,3.02,-2.54,1.79),
        (.17,2.62,-2.13,1.61),(1.24,1.87,-1.41,1.22),(1.88,.58,-.68,.24),(1.97,.12,-.3,-.05)])
    # A raised bridge with a shallow groove between the nasal ridges.
    v.add((.63,-1.13,-7.42),(.62,.37,2.44),k=.37,rx=5.7,ry=.8)
    v.add((1.18,-1.63,-5.43),(.58,.56,1.86),k=.42,rx=21,ry=18)
    v.add((1.4,-.76,-9.18),(.61,.64,.94),k=.31,rx=15,ry=5)
    v.add((.18,-.38,-10.07),(.73,.67,.51),k=.19,rx=-18)
    v.add((0,.55,-10.28),(.76,.78,.48),k=.19,rx=-24)
    # The low temporal arch wraps the socket before turning into the masseter.
    v.add((2.11,.14,-4.38),(.55,.52,1.8),k=.35,ry=18,rx=-3)
    v.add((2.63,.24,-3.12),(.72,.67,1.81),k=.31,ry=17,rx=2)
    v.add((2.65,-.26,-1.87),(.91,1.59,1.98),k=.55,rx=15,ry=8,rz=-6)
    v.add((2.13,.91,-1.41),(.82,1.14,1.33),k=.38,rx=34)
    v.add((1.91,-2.06,-1.38),(1.07,1.02,1.95),k=.31,rx=15,ry=21)
    # A continuous, forward-sloping supraorbital ridge.
    v.add((2.09,-1.55,-4.35),(.79,.59,1.92),k=.32,rx=20,ry=18)
    v.add((2.62,-1.9,-3.0),(.73,.83,1.09),k=.25,rx=11,ry=19)
    v.add((1.94,-1.16,-5.5),(.45,.41,1.22),k=.25,rx=13,ry=14)
    v.add((.12,-2.46,-3.22),(.71,.45,1.46),k=.32,rx=10)
    if k=="fire":
        v.add((.37,-2.04,-4.87),(.61,.63,1.15),k=.31,rx=19)
        v.add((2.64,-.82,-2.12),(.85,1.06,1.37),k=.47,rx=9)
    elif k=="ice":
        v.add((.38,-2.42,-4.12),(.6,.79,1.25),k=.32,rx=23)
        v.add((1.18,-1.19,-8.37),(.57,.57,1.07),k=.25,rx=6)
    else:
        v.add((.0,-1.35,-8.04),(.53,.44,2.48),k=.29,rx=4)
        v.add((.05,-2.35,-4.16),(.54,.51,2.42),k=.3,rx=21)
    # Carve a distinct mouth line and connective hollow below each arch.
    v.sub((2.95,.96,-4.57),(1.06,.39,1.74),k=.14,rx=-7,ry=20)
    v.sub((.0,1.12,-6.63),(1.53,.56,3.93),k=.16,rx=1)
    v.sub((1.97,-.36,-6.97),(.29,.34,.97),k=.12,rx=9,ry=13)
    # Elliptical orbital cavity facing out and slightly forward.
    v.sub((2.52,-.81,-4.39),(.83,.86,1.25),k=.16,rx=13,ry=24)
    v.sub((3.25,-1.02,-1.81),(.31,.39,.91),k=.16,rx=18,ry=8)
    # Two inclined nares run into the ridge rather than being painted black dots.
    v.sub((1.72,-1.03,-9.5),(.44,.38,.72),k=.079,rx=27,ry=24,rz=12)
    v.sub((1.43,-.86,-9.55),(.39,.32,.57),k=.085,rx=17,ry=24)
    if skeletal:
        # Through-openings at the orbit, preorbital fenestra and jaw-muscle attachment.
        v.sub((1.99,-.72,-4.28),(2.14,1.11,1.33),k=.1,ry=11,rx=14)
        v.sub((1.36,-.43,-7.16),(2.26,.73,1.11),k=.1,rx=8)
        v.sub((1.63,-.22,-9.21),(2.15,.71,.78),k=.12,rx=12)
        v.sub((1.63,-.68,-1.67),(2.39,1.03,1.03),k=.14,rx=12)
        v.sub((.08,-.25,.7),(1.53,1.21,1.81),k=.12,rx=-6)
        v.sub((1.11,1.,-6.28),(.9,.41,2.13),k=.11)
        v.sub((.12,-2.65,-5.38),(.34,.56,1.81),k=.13)
    return v.mesh(k,False,skeletal,4200 if not skeletal else 2150)

def carve_mandible(k,skeletal=False):
    v=Volume((-3.82,-.67,-11.04),(3.82,3.91,.84),.075 if not skeletal else .092)
    v.shape([(-10.26,.23,1.29,1.68),(-10.,1.16,1.17,1.91),(-9.48,1.64,1.22,2.31),
        (-8.61,1.71,1.19,2.44),(-7.65,1.67,1.1,2.24),(-6.51,1.82,1.16,2.29),
        (-5.59,1.98,1.02,2.25),(-4.59,2.04,1.06,2.21),(-3.46,2.31,1.04,2.67),
        (-2.14,2.57,.71,2.99),(-1.17,2.31,.54,2.31),(-.75,1.22,.86,1.82),(-.57,.2,1.23,1.6)])
    v.add((2.24,1.4,-2.41),(.77,1.17,1.09),k=.28,rx=24,ry=19)
    v.add((1.86,1.61,-4.03),(.43,.63,1.37),k=.27,rx=-6,ry=13)
    v.add((.83,2.01,-9.1),(.63,.53,.92),k=.22,ry=24)
    v.sub((.03,1.22,-6.02),(1.57,.49,3.9),k=.14)
    v.sub((1.83,1.85,-6.79),(.27,.25,1.34),k=.16,rx=2,ry=10)
    if skeletal:
        v.sub((.01,1.4,-4.34),(1.57,2.48,4.86),k=.2)
        v.sub((1.24,1.82,-3.66),(2.37,.39,.89),k=.11,rx=-14)
    return v.mesh(k,True,skeletal,1720 if not skeletal else 896)

def get(k):
    tag=hashlib.sha1(Path(__file__).read_bytes()).hexdigest()[:10]
    path=WORK/("volume_"+k+"_"+tag+".bin")
    if path.exists():return pickle.loads(path.read_bytes())
    print("Carving",k,"skull",flush=True)
    pieces=[carve_cranium(k),carve_mandible(k),carve_cranium(k,True),carve_mandible(k,True)]
    print("Packing head charts",flush=True)
    atlas=xatlas.Atlas()
    for p,f,n in pieces[:2]:
        atlas.add_mesh(p.astype("f4"),f.astype("u4"),n.astype("f4"))
    opts=xatlas.PackOptions()
    opts.resolution=1024
    opts.padding=5
    opts.bilinear=True
    chart=xatlas.ChartOptions()
    chart.max_iterations=3
    atlas.generate(chart,opts)
    results=[]
    for i,(p,f,n) in enumerate(pieces):
        if i<2:
            ids,newf,uv=atlas[i]
            results.append((p[ids],newf.astype('i4'),n[ids],uv))
        else:
            # Planar mineral mapping on the bone surfaces.
            u=(p[:,2]+11.5)/14.5
            v=(p[:,1]+.26*p[:,0]+4.62)/9.2
            results.append((p,f,n,np.clip(np.column_stack((u,v)),0,1)))
    path.write_bytes(pickle.dumps(results,protocol=4))
    return results
if __name__=="__main__":
    for k in sys.argv[1:] or KINDS:print(k,[len(p[0]) for p in get(k)],flush=True)
