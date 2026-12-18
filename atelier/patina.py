"""Procedural UV paint for scale boundaries, keratin striae, bone pores and wing tissue.
No reference pictures or game textures are sampled. The sculpt and the weathering are independent.
"""
from metal import *
from fossil import get,style
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter,distance_transform_edt,zoom,map_coordinates
import numba as nb
import random
nb.set_num_threads(min(6,nb.get_num_threads()))
@nb.njit(inline='always',cache=True)
def seed(x,y,z,t):
    a=(x*198491317+y*6542989+z*357239+t*1973)&0xffffffff
    a=((a^(a>>16))*0x7feb352d)&0xffffffff
    a=((a^(a>>15))*0x846ca68b)&0xffffffff
    return float((a^(a>>16))&0xffffff)/16777215
@nb.njit(cache=True)
def noise(x,y,z,t):
    i,j,k=math.floor(x),math.floor(y),math.floor(z)
    a=x-i;b=y-j;c=z-k
    a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c)
    ab0=(seed(i,j,k,t)*(1-a)+a*seed(i+1,j,k,t))*(1-b)+(seed(i,j+1,k,t)*(1-a)+a*seed(i+1,j+1,k,t))*b
    ab1=(seed(i,j,k+1,t)*(1-a)+a*seed(i+1,j,k+1,t))*(1-b)+(seed(i,j+1,k+1,t)*(1-a)+a*seed(i+1,j+1,k+1,t))*b
    return (ab0*(1-c)+ab1*c)*2-1
@nb.njit(cache=True)
def cells(x,y,z,t,jit):
    i,j,k=math.floor(x),math.floor(y),math.floor(z)
    f,g=100.,100.
    val=dx=dy=dz=0.
    for u in range(i-1,i+2):
        for v in range(j-1,j+2):
            for w in range(k-1,k+2):
                a=x-(u+.5+jit*(seed(u,v,w,t)-.5))
                b=y-(v+.5+jit*(seed(u,v,w,t+7)-.5))
                c=z-(w+.5+jit*(seed(u,v,w,t+179)-.5))
                l=a*a+b*b+c*c
                if l<f:
                    g=f;f=l;dx=a;dy=b;dz=c
                    val=seed(u,v,w,t+3)
                elif l<g:g=l
    return math.sqrt(f),math.sqrt(g)-math.sqrt(f),val,dx,dy,dz
@nb.njit(cache=True)
def raster(uv,pos,indices,img,mask):
    for a,b,c in indices:
        u0,v0=uv[a,0]-.5,uv[a,1]-.5
        u1,v1=uv[b,0]-.5,uv[b,1]-.5
        u2,v2=uv[c,0]-.5,uv[c,1]-.5
        den=(v1-v2)*(u0-u2)+(u2-u1)*(v0-v2)
        if abs(den)<1.e-9:continue
        for y in range(max(0,math.floor(min(v0,v1,v2))),min(len(mask),1+math.ceil(max(v0,v1,v2)))):
            for x in range(max(0,math.floor(min(u0,u1,u2))),min(len(mask[0]),1+math.ceil(max(u0,u1,u2)))):
                l=((v1-v2)*(x-u2)+(u2-u1)*(y-v2))/den
                m=((v2-v0)*(x-u2)+(u0-u2)*(y-v2))/den
                if l>=0 and m>=0 and l+m<=1:
                    for j in range(3):img[y,x,j]=l*pos[a,j]+m*pos[b,j]+(1-l-m)*pos[c,j]
                    mask[y,x]=1

@nb.njit(cache=True,parallel=True)
def scale_field(p,mode):
    out=np.empty((len(p),4),dtype=np.float32)
    for i in nb.prange(len(p)):
        x,y,z=p[i,0],p[i,1],p[i,2]
        n=noise(x*.9,y*.85,z*.78,21)
        n2=noise(x*2.61,y*2.79,z*2.25,49)
        n3=noise(x*7.15,y*8.35,z*6.28,39)
        n4=noise(x*15.8,y*13.8,z*17.75,57)
        n5=noise(x*41.1,y*43.3,z*34,44)
        dust=noise(x*83.01,y*65.17,z*53.05,18)
        warp=.12*n3+.055*n4+.032*n5
        d,g,val,cx,cy,cz=cells(x*3.72+warp+.32*n,y*4.19+.28*n2+warp,z*2.84+.24*n-.23*n2-.71*y+.52*warp,133,.88)
        d2,g2,val2,u,v,w=cells(x*9.22+.17*n4,y*11.49+warp,z*8.2-.78*y+.13*n3,38,.96)
        # Borders are softer and more irregular on the thin skin wrapped around a joint.
        bevel=min(1,g*7.8)**.52
        large=1-.43*math.exp(-g*18)+.096*math.exp(-((g-.113)*14)**2)+.16*(val-.5)-.12*d-.087*cy+.13*cz
        small=1-.24*math.exp(-g2*14)+.065*math.exp(-((g2-.16)*9)**2)+.13*(val2-.5)-.09*d2-.08*v
        if mode==0:
            # Scalation fades into smaller pebbled tissue around the socket, lips and nasal pits.
            f=min(1,max(0,(y+.24)*1.31))*.65+.3*max(0,min(1,-z-8.8))
            orbit=math.exp(-((y+.81)**2+(z+4.36)**2*.77)*1.56)
            f=min(1,f+orbit*.88)
        else:f=.23 if mode==1 else .08
        color=large*(1-f)+small*f
        ridge=1-.24*math.exp(-abs(g-0.01)*11.2)
        color*=.84+.133*n+.064*n2+.075*n3+.095*n4+.095*n5+.055*dust
        color+=.087*max(0,n2-.18)+.11*max(0,val-.71)
        color*=1-.11*math.exp(-g2*16)
        if mode==0:
            stress=math.sin(y*20+z*2.6+n2*2.21+warp+x*3.0)
            color*=1-.24*max(0,stress)**6*f
            # Hairline old gouge through the left upper jaw. Not mirrored.
            sc=abs(z+6.21-(y+.23)*.44+.081*n3)
            band=math.exp(-((y+.67)/1.31)**4) if x>1.1 else 0.
            color+=band*(.23*math.exp(-sc*17)-.24*math.exp(-abs(sc-.11)*32))
            color*=1-.44*math.exp(-((y+.96)**2/.14+(z+9.49)**2/.36+(abs(x)-1.41)**2/.24))
        ox=.054*n2+.028*n
        out[i,0]=color*(1.02+ox)
        out[i,1]=color*(.99-.24*ox)
        out[i,2]=color*(.965-ox)
        out[i,3]=.28+.39*bevel*(1-f*.45)+.14*n3+.082*n4+.066*n5+.13*(1-d)
    return out

def head_map(k):
    mask=np.zeros((1024,1024),np.uint8)
    p=np.zeros((*mask.shape,3),np.float32)
    for xyz,f,n,uv in get(k)[:2]:
        raster(UV("head",uv)*SIZE,xyz/style(k),np.ascontiguousarray(f,np.int32),p,mask)
    ids=distance_transform_edt(mask==0,return_distances=False,return_indices=True)
    pix=scale_field(p[mask>0],0)
    tile=np.zeros((*mask.shape,4),np.float32)
    tile[mask>0]=pix
    return tile[ids[0],ids[1]]

class Field:
    def __init__(self,key,rng):
        self.rng=rng
        _,_,self.w,self.h=RECT[key]
        self.y,self.x=np.mgrid[0:self.h,0:self.w].astype("f4")
        self.x=(self.x+.5)/self.w
        self.y=(self.y+.5)/self.h
    def noise(self,fx,fy=None,warp=None):
        if fy is None:fy=fx
        data=self.rng.normal(0,1,(round(fy)+5,round(fx)+5)).astype("f4")
        u,v=self.x,self.y
        if warp is not None:u=u+warp
        return map_coordinates(data,[v*fy+2,u*fx+2],order=3,mode="wrap")
    def fbm(self,fx=4,fy=4,levels=6,g=.62):
        return sum(self.noise(fx*2**i,fy*2**i)*g**i for i in range(levels))
    def grain(self):
        return self.rng.normal(0,1,self.x.shape)
def gray(v,h=None,warm=0):
    if h is None:h=v*.69
    return np.stack([v*(1+warm),v,v*(1-warm),h],2)
def material(key,k,rng):
    a=Field(key,rng)
    x,y=a.x,a.y
    g=a.grain()
    n=a.fbm()
    streak=a.fbm(11,3,5,.68)
    grain=.032*g
    if key in ("skin","scales"):
        p=np.stack([a.noise(4)*.11,x*(8 if key=="skin" else 3.72),y*(11.25 if key=="skin" else 5.1)],2)
        return scale_field(p.reshape(-1,3),1 if key=="skin" else 2).reshape(*x.shape,4)
    if key=="horn":
        # Horn fibers grow longitudinally, over uneven annual rings with minute fissures.
        warp=.011*a.fbm(2,3,4)+.006*np.sin(21*y)
        f=a.noise(61,4,warp)*.073+a.noise(139,9,warp)*.063+a.noise(29,4,warp)*.064
        band=y*17+.21*np.sin(17*y)+.076*streak+.13*np.sin(x*12)+.047*n
        ring=np.exp(-np.abs(np.sin(np.pi*band))*3.36)*(1-smooth((y-.42)*1.6))
        lip=np.exp(-np.abs(np.sin(np.pi*(band-.17)))*4.21)*(1-smooth((y-.42)*1.6))
        scratches=np.maximum(0,a.noise(156,7,warp)-1.05)
        c=.81+f*(1-y*.48)+grain+.038*n-.24*ring+.108*lip-.123*scratches
        return gray(c,.54+f-.34*ring+.18*lip+grain,.024*n)
    if key=="plate":
        lateral=a.noise(46,3,.011*n)*.088+a.noise(112,6,.005*n)*.046
        flake=np.sin(57*y+2.18*np.sin(x*19)+.88*streak+n*.56)
        c=.73+.079*n+lateral+grain+.09*flake-.085*(flake>.76)+.13*y
        return gray(c,.51+.09*streak+.058*flake+.78*lateral+grain,.031*streak)
    if key=="tooth":
        bands=a.noise(39,3,.012*n)
        c=.89+.047*bands+.03*n+grain*.61-.24*np.exp(-y*4)
        return gray(c,.46+.039*bands,.1*(1-y)+.015*n)
    if key=="bone":
        pits=np.clip(a.noise(105)-.6,0,1.5)*np.clip(n+.5,0,1)
        return gray(.84+.065*n+.04*streak+grain-pits*.26,.52+.05*n-.31*pits,.065+.028*n)
    if key=="sinew":
        ripple=np.cos((y+.011*n-.064*np.sin(10*x))*67)
        cord=a.noise(46,6,.008*n)
        return gray(.78+.071*n+.087*cord+grain-.16*np.maximum(ripple,0)**3,.51+.061*cord-.083*ripple,.025*n)
    if key=="belly":
        # V-shaped scutes, interrupted by transverse folds.
        d=(y*10.31+.39*np.cos(6.28*x)+.065*n)%1
        r=1-.58*np.exp(-d*17)-.24*np.exp((d-1)*17)+.16*np.exp(-((d-.19)*9)**2)
        s=np.maximum(0,np.cos(29*x+2.*n))**6
        c=(.77+.066*n+.046*streak+.054*a.noise(83,48)+grain)*r-.098*s
        return gray(c,.68*r+.07*n-.076*s,.03*streak)
    if key in ("wet","gum","wattle","ear","fin","scar"):
        v=y+.014*n+.09*np.sin(6.28*x)
        crease=np.maximum(0,np.cos(v*62+1.3*streak))**4
        if key=="wattle":crease=np.maximum(np.sin(41*x+.72*n+.9*y),0)**3
        c=.81+.067*n+.068*streak+grain-.16*crease
        if key in ("ear","fin"):c+=.029*a.noise(95,8,.028*n)
        return gray(c,.53+.074*n-.15*crease,.027*streak)
    if key=="metal":
        pits=np.maximum(0,a.noise(95)-1.34)
        c=.81+.058*n+.036*streak+grain-.25*pits+.04*np.sin(18*x+17*y)
        return gray(c,.45+.09*n-.24*pits+grain,.031*n)
    if key=="iris":
        dx=(x-.5)*2;dy=(y-.5)*2
        rad=np.hypot(dx,dy)
        theta=np.arctan2(dy,dx)
        line=.56*np.sin(theta*79+.72*n)+.28*np.cos(theta*153)+.45*np.sin(theta*125+rad*2)
        v=.95+.18*line+.05*n+grain
        c=rgb({"fire":"ffc057","ice":"82f3fa","lightning":"f8d481"}[k])
        base=v[...,None]*c
        base*=1-.79*smooth((rad-.73)/.24)[...,None]
        slit=(1-smooth((np.hypot(dx*4.02,dy*.98)-.74)/.09))
        base=base*(1-slit[...,None])+.029*slit[...,None]
        reflection=np.exp(-((dx+.26)**2*86+(dy+.3)**2*152))
        base+=.78*reflection[...,None]
        return np.dstack((base,np.full((a.h,a.w),.51)))
    return gray(np.ones_like(x)*.98)

def membrane(k,idx,rng):
    a=Field('wing'+str(idx),rng)
    x,y=a.x,a.y
    sheet=Image.new('L',(a.w,a.h),0)
    pen=ImageDraw.Draw(sheet)
    # Fanning, tapering vascular tree. Secondary veins bend away from the knuckle.
    def branch(u,v,dx,dy,thickness,depth):
        p=np.array([u,v])
        v0=arr([dx,dy])
        pts=[p]
        for i in range(8):
            v0+=np.array([rng.normal()*.023,rng.normal()*.012])*max(.36,depth*.41)
            p=p+v0/8
            pts.append(p)
            if depth and i in (1,3,6):
                f=rng.choice([-1,1])
                branch(*p,v0[0]*.3+f*v0[1]*rng.uniform(.21,.74),v0[1]*rng.uniform(.34,.66),thickness*.57,depth-1)
        for j,(q,r) in enumerate(zip(pts,pts[1:])):
            pen.line([(float(s[0])*a.w,float(s[1])*a.h) for s in (q,r)],
                     fill=int((.55+.45*depth/3)*max(0,213-13*j)),width=max(1,int(round(thickness*(1-j*.1)))))
    for s in (-1,1):
        for j in range(4):
            u=.017 if s==1 else .98
            v=.025+j*.187
            branch(u,v,s*rng.uniform(.16,.45),rng.uniform(.23,.49),rng.uniform(3.2,5.4),3)
    pix=np.asarray(sheet,dtype='f4')/255.
    n=a.fbm(3,7)
    nl=a.fbm(22,7,4,.68)
    flow=.018*a.fbm(4,4,4)+.033*np.sin(4.21*y)
    threads=a.noise(166,18,flow)
    veins=map_coordinates(pix,[a.y*a.h+n*1.4,a.x*a.w+nl*1.04],order=1,mode='nearest')
    veins=gaussian_filter(veins,.72)+gaussian_filter(veins,3)*1.27
    edge=np.minimum(x,1-x)
    tension=np.exp(-edge*13)
    taut=np.sin((x+flow*.56)*46)*(.05+.087*tension)
    c=.828+n*.072+nl*.035+threads*.041+taut+.022*a.grain()
    c*=1-.5*tension-.16*(1-y)**3
    c-=veins*.23
    margin=(1-y)+.006*n
    c*=.61+.39*smooth(margin*31)
    c+=.079*np.maximum(0,np.sin(21*x+.62*n+11*y))**3*smooth((y-.72)*6.)
    alpha=np.ones_like(x)
    fray=0.
    if idx<4:
        for _ in range(9+idx%2):
            u=rng.uniform(.06,.97)
            ll=rng.uniform(.023,.22)
            dx=x-u+(1-y)*rng.uniform(-.53,.53)+.0029*nl
            fray=np.maximum(fray,(1-smooth(np.abs(dx)*rng.uniform(62,170)))*smooth((ll-margin)*40))
        for _ in range(9):
            u=rng.uniform(.065,.97)
            v=rng.uniform(.58,.95)
            l=rng.uniform(.012,.047)
            d=np.hypot((x-u+.004*n)/rng.uniform(.008,.026),(y-v)/l)
            fray=np.maximum(fray,smooth((.96-d+.08*nl)*5))
        alpha[fray>.37]=0
        c*=1-.32*smooth(fray*5)
    if k=="fire":
        rgb1=np.stack([c*(1+.079*n),c*(1-.058*n)-.093*veins,c*(.92-.062*n)-.078*veins],2)
    elif k=="ice":
        rgb1=np.stack([c*(.93+.05*n),c,c*(1.04+.06*nl)],2)
    else:
        glint=np.maximum(0,veins-.8)*.23
        rgb1=np.stack([c+.07*n+glint,c+.045*nl+glint*.8,c*(1-.034*n)-.06*veins],2)
    return rgb1,alpha,.445+.068*n+.065*threads+.18*veins+taut
def atlas(k):
    print("Baking",k,flush=True)
    rng=np.random.default_rng(8761+KINDS.index(k))
    diffuse=np.ones((SIZE,SIZE,4),np.uint8)*255
    height=np.full((SIZE,SIZE),127,'u1')
    for name,(x,y,w,h) in RECT.items():
        if name=="head":tex=head_map(k)
        elif name.startswith("wing"):
            d,alpha,bump=membrane(k,int(name[-1]),rng)
            tex=np.dstack([d,bump])
            diffuse[y:y+h,x:x+w,3]=alpha*255
        else:tex=material(name,k,rng)
        diffuse[y:y+h,x:x+w,:3]=np.clip(tex[:,:,:3]*255,0,255).astype('u1')
        height[y:y+h,x:x+w]=np.clip(tex[:,:,3]*255,0,255).astype('u1')
    TEX.mkdir(parents=True,exist_ok=True)
    out=ROOT/"models"/"maps"
    out.mkdir(parents=True,exist_ok=True)
    Image.fromarray(diffuse).save(TEX/f"{k}.png",compress_level=3)
    Image.fromarray(height).save(out/f"{k}_height.png",compress_level=3)
    print("Finished",k,flush=True)

if __name__=="__main__":
    for k in sys.argv[1:] or KINDS:atlas(k)
