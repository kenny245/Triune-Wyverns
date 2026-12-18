"""Sculpted keratin, osteoderms and furrows shared across the three species."""
from metal import *

class Surface:
    def __init__(self,points,faces):
        from embreex.rtcore_scene import EmbreeScene
        from embreex.mesh_construction import TriangleMesh
        self.sc=EmbreeScene()
        self.mesh=TriangleMesh(self.sc,points.astype('f4'),tri(faces).astype('i4'))
    def cast(self,guess,normal,distance=2.8):
        p=arr(guess).reshape(-1,3)
        n=np.broadcast_to(norm(normal),p.shape)
        a=np.ascontiguousarray(p+n*distance,dtype="f4")
        b=np.ascontiguousarray(-n,dtype="f4")
        d=self.sc.run(a,b,query="DISTANCE")
        good=d<distance*1.83
        return np.where(good[:,None],a+b*d[:,None],p)

def shield(m,bone,center,outward,axis,radius,width,height,shade="armor",edge="horn",cast=None,sz=7,sharp=.18,**kw):
    """A slightly asymmetric, pointed dermal plate with buried roots and a raised keel."""
    x=norm(outward)
    z=norm(arr(axis)-x*(x@axis))
    if np.linalg.norm(z)<.55:return
    y=norm(np.cross(x,z))
    a=np.arange(sz)*2*math.pi/sz
    r=m.rng.uniform(.90,1.1,sz)
    u=np.cos(a)*r
    v=np.sin(a)*r*(.94-.32*u)
    u[0]=1.+sharp
    c=arr(center)
    plane=np.outer(u,z*radius)+np.outer(v,y*width)
    base=c+plane
    if cast:
        loc=cast.cast(np.vstack((base,c)),x)
        base=loc[:-1]
        c=loc[-1]
    p=np.vstack((base,base*.76+c*.24+z*radius*.106,c+z*radius*.23))
    p[:sz]+=(np.clip((u-.63)*1.35,0,.69)[:,None]*height-.073)*x
    p[sz:sz*2]+=height*(.39+np.clip(u,0,1)*.24)[:,None]*x
    p[-1]+=x*height
    j=np.arange(sz);l=(j+1)%sz
    q=np.vstack((np.stack([j,l,l+sz,j+sz],1),np.stack([j+sz,l+sz,j*0+2*sz,j*0+2*sz],1)))
    q=flip_for(p,q,np.broadcast_to(x,p.shape))
    puv=np.column_stack((.5+v*.43,.465+u*.36))
    uv=UV("plate",np.vstack((puv,puv*.72+.14,[.5,.57])))
    c=palette(m.kind,shade,edge,np.r_[.08+np.maximum(0,u)*.12,.33+np.maximum(0,u)*.25,.79])
    c[:sz]*=.71
    c*=m.rng.uniform(.87,1.105)
    n=norm(normals(p,tri(q))+.28*x)
    return m.make(bone,p,q,uv,c,n,mat="plate",**kw)

def tusk(m,bone,path,widths,base="night",body="horn",tip="tip",rings=22,sides=11,ridge=.08,ref=(1,0,0),**kw):
    # Alternating shed growth sheaths and an irregular tip. The teeth use a separate enamel material.
    r=m.rng.random()
    def contour(p,t,a):
        center=p[:,:-1].mean(1,keepdims=True)
        relief=(np.sin(2*np.pi*(t*rings*.36+.15*np.sin(a*2+t*3+r)))+.61*np.sin(a*5+t*2.1))*(1.-t)
        return center+(p-center)*(1+relief[...,None]*ridge)
    def hue(c,t,a,p):
        ring=np.cos(2*math.pi*(t*rings*.36+.15*np.sin(a*2+t*3+r)))
        f=1+.053*ring*(1-t)+.085*np.sin(a*2+t*3.7)+.054*np.cos(a*3-4*t)
        return c*f[:,None,None]
    return hull(m,bone,path,widths,(base,body,body,tip),"horn",sides=sides,rows=rings,
                ref=ref,custom=contour,tint=hue,rough=.032,flute=.036,taper=.54,**kw)

def cord(m,bone,xyz,w,col="flank",**kw):
    radii=w if not np.isscalar(w) else [max(w*.18,w*math.sin(math.pi*t)**.56) for t in np.linspace(0,1,len(xyz))]
    return hull(m,bone,xyz,radii,col,'sinew',**kw)
