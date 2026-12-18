"""Continuous countershaded axial skin. All soft vertices share the neighboring joints' motion.
A rigid osteoderm is carried by the same weights as its root, to avoid rubbery spines.
"""
from metal import *
from dermis import shield,cord,tusk

def skin_world(m,p,weights):
    p.binding={}
    for bone,w in weights.items():
        w=np.broadcast_to(w,(len(p.pos),))
        if np.all(np.abs(w)<1.e-7):continue
        inv=np.linalg.inv(m.rest[bone])
        p.binding[bone]=[apply(inv,p.pos),w,p.n@inv[:3,:3].T]
    p.bone=next(iter(p.binding))
    return p

class Axial:
    def __init__(self,m):
        self.m=m
        self.k=m.kind
        self.chain=['Head','Neck3','Neck2','Neck1','BodyUpper','BodyLower','Tail1','Tail2','Tail3','Tail4','Tail5','Club']
        self.joints=[m.rest[b][:3,3] for b in self.chain]
        self.pivots=np.array([self.joints[i][2] for i in (0,1,2,3,5,6,7,8,9,10,11)])
        self.widths=np.array([1.4,2.04,2.1,1.98,2.31,2.52,2.71,2.92,2.63,2.62,2.78])
        h,neck,base=self.joints[:3]
        fat=1.05 if self.k=='fire' else 1 if self.k=='ice' else .93
        shape=np.array([
            [h[2]-1.41,h[1]+.19,1.7,1.84],[h[2]-.18,h[1]+.09,2.21,2.47],
            [h[2]+1.68,h[1]+.14,2.32,2.59],[neck[2],neck[1]+.19,2.59,2.81],
            [base[2],base[1]+.22,3.06,3.48],[-10.78,13.37,3.55,4.1],
            [-8.93,13.11,4.18,4.53],[-6.89,12.94,4.57,4.91],[-4.69,12.96,4.07,4.39],
            [-2.86,12.93,3.52,3.69],[-1.08,12.67,3.23,3.39],[1.24,12.42,3.68,3.48],
            [3.71,12.28,3.37,3.18],[6.27,12.07,2.59,2.43],[8.01,12.28,2.2,2.13],
            [11.34,13.04,1.98,1.91],[15.5,13.99,1.72,1.65],[20.35,14.65,1.41,1.34],[24.12,15.19,1.225,1.13],
            [28,15.69,1.04,.99],[31.64,16.18,.95,.88],[35.59,15.96,.85,.74],[39.23,15.65,.75,.65],
            [42.31,15.22,.66,.59],[45.93,14.57,.46,.42],[48.7,13.82,.19,.23],[49.84,13.21,.037,.036]])
        shape[:,2:]*=fat
        self.zone=shape
        self.spline=PchipInterpolator(shape[:,0],shape[:,1:])
    def center(self,z):
        return self.spline(np.clip(z,self.zone[0,0],self.zone[-1,0]))
    def surface(self,z,theta,r=1.):
        # Angle zero runs up the neural spines. PI runs down the soft throat.
        z,a=np.broadcast_arrays(z,theta)
        y,w,h=np.moveaxis(self.center(z),-1,0)
        def f(v):return np.sign(v)*np.abs(v)**.96
        s=f(np.sin(a)); c=f(np.cos(a))
        # Sternum keel and the paired run of long cervical muscles.
        breast=np.exp(-((z+7.61)/3.73)**2)
        cervical=smooth((-z-7)/4)*smooth((z+24)/3)
        caudal=smooth((z-8)/12)
        rad=r*(1+.016*np.cos(a*6+z*.5)+.011*np.sin(z*2.8+a*2)+.006*np.sin(z*5.1+a*5))
        rad+=.055*cervical*np.exp(-((np.abs(c)-.59)*4.5)**2)
        rad+=.081*breast*smooth(-c*1.5)*(1-smooth(np.abs(s)*2.1))
        rad+=.047*(1-caudal)*np.exp(-((np.abs(s)-.65)*5)**2)*smooth(c*2)
        return np.stack((w*s*rad,y-h*c*rad,z),-1)
    def weights(self,z):
        z=np.asarray(z)
        a={};prev=1
        for name,mid,rad in zip(self.chain,self.pivots,self.widths):
            t=smooth(.5+(z-mid)/rad*.5)
            a[name]=prev-t
            prev=t
        a['Club']=prev
        return a
    def bind(self,part,z=None):
        if part is None:return
        return skin_world(self.m,part,self.weights(part.pos[:,2] if z is None else z))
    def skin(self):
        m=self.m;k=m.kind
        m.name("Axial • countershaded hide")
        pieces=[(self.zone[0,0],-15.2,12),(-15.2,-7.25,13),(-7.25,.81,12),(.81,8.83,11),(8.83,17.72,10),
                (17.72,28.18,11),(28.18,39.24,11),(39.24,49.84,12)]
        # One joined skin, with matching normals and duplicated UV rows at changes of tile.
        zs=np.concatenate([np.linspace(lo,hi,n)[:-1] for lo,hi,n in pieces]+[np.array([pieces[-1][1]])])
        sides=32
        theta=np.linspace(-np.pi,np.pi,sides+1)
        z,a=np.meshgrid(zs,theta,indexing="ij")
        whole=self.surface(z,a)
        n=norm(np.cross(np.gradient(whole,axis=1),np.gradient(whole,axis=0)))
        n[:,0]=n[:,-1]=norm(n[:,0]+n[:,-1])
        # A gentle lengthwise shift prevents the same scales repeating in straight columns.
        start=0
        for zone,(lo,hi,rows) in enumerate(pieces):
            for seg,(j,end) in enumerate(((0,4),(4,16),(16,28),(28,32))):
                sl=np.s_[start:start+rows,j:end+1]
                p=whole[sl].reshape(-1,3)
                no=n[sl].reshape(-1,3)
                tt=a[sl].ravel()
                zz=z[sl].ravel()
                back=np.cos(tt)
                # Patterning is not bilaterally identical.
                f=.47+.26*np.sin(zz*2.12+tt*3.1)+.19*np.cos(4.41*tt-zz*1.09)
                pigment=palette(k,"flank","skin",f)
                armor=smooth((back-.29)/.56)
                pigment=between(pigment,color(k,"armor"),armor[:,None,None]*.91)
                abdomen=smooth((-back-.44)/.48)
                pigment=between(pigment,color(k,"pale"),abdomen[:,None,None]*.88)
                pigment*=1+.061*np.sin(2.93*zz[:,None,None]+5*tt[:,None,None])
                # Flame-darkened under-throat, glacial dewlap or indigo mantle.
                throat=np.exp(-((zz+16.06)/6.8)**2)*smooth((-back-.16)*2)
                pigment=between(pigment,color(k,"accent"),throat[:,None,None]*.37)
                tile='belly' if seg in (0,3) else 'skin'
                u,t=np.meshgrid(np.linspace(0,1,end-j+1),np.linspace(0,1,rows))
                if seg==0:u=.5+.5*u
                elif seg==3:u=.5*u
                if zone>=4:
                    u=u*(1-.116*(zone-3))
                st=UV(tile,np.stack((u,t),2).reshape(-1,2))
                patch=self.bind(m.make("BodyUpper",p,rect_grid(rows,end-j+1),st,pigment,no,mat=tile))
                patch.grid=(rows,end-j+1,False)
            start+=rows-1
    def plates(self):
        m=self.m;k=m.kind
        ice=k=='ice';storm=k=='lightning'
        m.name("Cervical plates")
        for s,_ in SIDES:
            for r in range(3):
                for j,z in enumerate(np.linspace(-21.3+r*.19,-9.03,10-r)):
                    a=s*(.59+r*.44+.054*np.sin(z*2))
                    y,w,h=self.center(z)
                    rr=.84+.27*j/9
                    center=self.surface(z,a,.965)
                    normal=[np.sin(a),-np.cos(a),-.12]
                    descend=-.24 if r<2 else .22
                    p=shield(m,"Neck2",center,normal,[s*.17,descend,1],rr,.53+w*.071,.37+.14*(r==0),
                             "flank" if r else "armor","horn" if r==0 else "armor",sz=6,sharp=.36,stage=1 if r<2 else 2)
                    self.bind(p,z)
                    if r==1 and j%2==0:
                        crest=self.surface(z,a,.91)
                        L=(1.07+.21*j)*(1.12 if ice else .82 if storm else 1.)
                        pts=[crest,crest+[s*.79,-.26,1.03],crest+[s*1.09,-.39,1.82],
                             crest+[s*(1.1+L*.21),-.49-L*.26,1.7+L]]
                        self.bind(prong(m,"Neck2",pts,[(.47,.61),(.49,.51),.29,.02],
                                        ("armor","horn","tip" if ice else "horn"),sides=7,stage=2),z)
            # Long cervical tendon turning into the shoulder, inlaid with short plates.
            z=np.linspace(-21.57,-8.61,15)
            t=s*(1.74+.19*np.sin(np.linspace(0,np.pi,15))+.14)
            pts=self.surface(z,t,.954)
            self.bind(cord(m,"Neck2",pts,[.18,.31,.32,.34,.44,.39,.21],("flank","skin","armor"),sides=7))
            # Gular fold. This is continuous with the throat when the animal looks upward.
            z=np.linspace(-21.5,-10.71,16)
            t=s*(2.58+.12*np.sin(z))
            pts=self.surface(z,t,.991)
            self.bind(cord(m,"Neck2",pts,[.13,.28,.31,.24,.19],("armor","pale","flank"),sides=6))
            for j,z in enumerate(np.arange(-7.5,31,1.65)):
                g=.79+.14*np.cos(.78*z)
                y,w,h=self.center(z)
                ax=self.surface(z,g*s,.95)
                radius=min(.83,w*.29)
                self.bind(shield(m,"BodyUpper",ax,[s*.74,-.75,0],[s*.17,-.23,1],1.32,radius,.57*radius,
                    "flank","armor",sz=6,sharp=.29,stage=2 if j%2==1 else 1),z)
        # A soft central throat pouch backed by a chain of short scutes.
        m.name("Gular folds")
        zs=np.linspace(-21.65,-10.42,18)
        path=self.surface(zs,np.pi,.91)
        path[:,1]+=np.sin(np.linspace(0,np.pi,len(zs)))*.49
        self.bind(hull(m,"Neck3",path,[(.47,.29),(.79,.59),(1.04,.84),(1.03,.69),(.83,.52),(.39,.32)],
                       ("flank","pale","pale","flank"),"wattle",sides=10,rough=.053,crease=.055))
        for j,z in enumerate(np.linspace(-20.78,-15.15,6)):
            c=self.surface(z,np.pi,.99)
            c[1]+=.42+.39*math.sin(j*.49)
            p=[c,c+[.07,.44,.33],c+[-.08,1.49-.12*j,1.64-.11*j]]
            self.bind(prong(m,"Neck3",p,[(.31,.48),(.26,.31),.018],
                ("flank","horn","tip" if ice else "horn"),sides=6,stage=2+(j%2)),z)
    def crest(self):
        m=self.m;k=m.kind
        ice=k=='ice';storm=k=='lightning'
        zs=[-21.6,-20.2,-18.81,-17.19,-15.37,-13.59,-11.78,-9.83,-7.68,-5.41,-3.71,-1.61, .41,2.52,4.91,7.22,
            9.53,11.97,14.11,16.5,18.69,20.77,22.69,24.55,26.44,28.24,29.99,31.66,33.44,35.21,37.03,38.7,40.28]
        heights=[1.83,2.96,3.92,3.42,4.19,3.63,3.1,2.35,1.12,.36,.47,.79,1.69,2.67,2.83,2.36,2.19,1.98,1.91,1.79,
                 1.72,1.57,1.54,1.55,1.38,1.42,1.27,1.23,1.08,1.12,1.01,.91,.89]
        fan=[]
        m.name("Nuchal ridge")
        for j,(z,L) in enumerate(zip(zs,heights)):
            if z>1:m.name("Caudal ridge")
            y,w,h=self.center(z)
            root=self.surface(z,0,.84 if z<7 else .8)
            L*=m.rng.uniform(.94,1.07)
            sign=.08*np.sin(321.1*z)
            long=1.36 if storm else .83 if ice else 1.04
            l=long*L
            width=min(.91,w*.32,L*.4)
            if -7.8<z<-1:
                p=shield(m,"BodyUpper",self.surface(z,0,.975),[0,-1,0],[0,0,1],1.31,1.08,.43,"flank","armor",sz=7)
                self.bind(p,z)
                fan.append((z,np.array([root,root,root])))
                continue
            r=root+[0,-.28*h,0]
            path=[root,r+[sign*.4,-L*.13,.17*l],r+[sign,-.53*L,.42*l],r+[sign*1.48,-.78*L,.77*l],r+[sign*1.81,-L,l]]
            fan.append((z,np.stack([root,path[1],(path[2]+path[3])/2])))
            if ice and j in (2,5,14,16,18,24):
                for s,_ in SIDES:
                    p=[pt+[s*(.21+i*.21),.37*i,.29] for i,pt in enumerate(path)]
                    self.bind(prong(m,"Neck1",p,[width*.61,width*.58,width*.36,width*.27,.024],
                             ("armor","horn","tip"),sides=7,stage=3),z)
            self.bind(prong(m,"Neck1",path,[(width,width*1.34),(width*.74,width*1.19),
                        (width*.46,width*.88),(width*.26,width*.43),(.026,.031)],
                        ("armor","horn","horn","tip" if ice or storm else "horn"),
                        sides=8 if j<17 else 6,rough=.049,rows=8 if j<18 else 5,stage=1+(j%3==1)),z)
            if j<8 or 12<j<19:
                for s,_ in SIDES:
                    a=s*.31
                    base=self.surface(z-.22,a,.87)
                    t=[base,base+[s*.31,-.33*L,.42*l],base+[s*.64,-.52*L,1.11*l]]
                    self.bind(prong(m,"Neck1",t,[.46,.31,.014],("armor","horn","tip" if ice else "armor"),sides=6,stage=3),z)
        # Flexible nuchal sail, shorter in the saddle channel and absent there on the fire species.
        for i in range(len(fan)-1):
            if 7<=i<=11 or (k=='fire' and i>16) or (i>22 and not storm):continue
            z0,lo=fan[i];z1,hi=fan[i+1]
            if k=='ice' and i>5:continue
            t,u=np.meshgrid(np.linspace(0,1,4),np.linspace(0,1,5),indexing='ij')
            droop=1-.47*np.sin(np.pi*u)
            r=t*droop
            p=between(lo[0],hi[0],u[...,None])*(1-r[...,None])+between(lo[2],hi[2],u[...,None])*r[...,None]
            c=palette(k,"armor","accent" if (storm or i<=6) else "horn",.57*r.ravel())
            a=m.make("Neck1",p.reshape(-1,3),rect_grid(4,5),UV("fin",np.stack((u,t),2).reshape(-1,2)),c,stage=2,mat='fin')
            self.bind(a,between(z0,z1,u.ravel()))
            a.flex=True

        # Keep the small longitudinal ridges but clear the rider's neck channel when mounted.
        for p in m.parts:
            if p.name in ("Nuchal ridge","Caudal ridge") and p.mat in ("horn","fin"):
                if np.min(p.pos[:,2])<-6 and np.max(p.pos[:,2])>-16.85:
                    p.rider_clearance=True
    def tip(self):
        m=self.m;k=m.kind
        m.name("Tail • apical spurs")
        for s,_ in SIDES:
            if k=='fire':
                # Shorter bony barbs ahead of two large flattened terminal thorns.
                for i,z in enumerate((34.9,37.31,39.42,41.69,43.08)):
                    p=self.surface(z,.94*s,.74)
                    length=[1.24,1.51,1.73,2.31,1.36][i]
                    q=[p,p+[s*length*.38,-.37,.81],p+[s*length*.69,-.71,1.66],
                       p+[s*length,-length*.57,1.38+length]]
                    self.bind(prong(m,"Club",q,[(.54,.59),(.34,.51),(.23,.31),.021],("armor","horn","tip"),
                                    ref=(0,1,0),sides=7,stage=1+i%2),z)
                for j,z in enumerate([40.81,42.42,44.68]):
                    p=self.surface(z,2.36*s,.68)
                    self.bind(prong(m,"Club",[p,p+[s*.6,.49,.7],p+[s*1.32,1.25,2.93-j*.39]],
                           [(.38,.51),(.27,.42),.02],("armor","horn","tip")),z)
            elif k=="ice":
                for i,z in enumerate((33.5,35.38,37.41,39.56,41.27,42.78,44.51)):
                    p=self.surface(z,1.23*s,.72)
                    h=[1.1,1.72,2.24,2.75,2.41,1.52,.86][i]
                    self.bind(prong(m,"Club",[p,p+[s*h*.51,-.44,.78],p+[s*h*.84,-h*.24,2.18],
                                       p+[s*h,-h*.16,2.54+h*.83]],
                                       [(.47,.58),(.39,.47),(.18,.28),.018],("armor","horn","tip","ivory"),sides=7),z)
            else:
                # Crested rudder with a second, smaller row underneath.
                roots=[]
                for j,z in enumerate((28.26,31.19,34.1,37.25,40.08,42.84,45.16)):
                    p=self.surface(z,1.43*s,.91)
                    L=[1.21,2.17,2.87,3.66,3.18,2.48,1.23][j]
                    t=[p,p+[s*.51*L,-.22*L,L*.41],p+[s*.84*L,-.14*L,.79*L+1.83],
                       p+[s*L,-.31*L,L+2.29]]
                    roots.append((z,np.array(t)))
                    self.bind(prong(m,"Club",t,[.31,.22,.14,.019],("flank","armor","tip"),sides=7),z)
                for (za,t0),(zb,t1) in zip(roots,roots[1:]):
                    t,u=np.meshgrid(np.linspace(0,1,5),np.linspace(0,1,5),indexing='ij')
                    v=t*(1-.25*np.sin(u*np.pi))
                    p=between(inter(t0,v.ravel()),inter(t1,v.ravel()),u.ravel()[:,None])
                    part=m.make("Club",p,rect_grid(5,5,s<0),UV("fin",np.stack([u,t],2).reshape(-1,2)),
                                palette(k,"sail","accent",v.ravel()**3*.58),mat="fin")
                    self.bind(part,between(za,zb,u.ravel()))
                    part.flex=True
        y=self.center(44.1)[0]
        t=[[0,y,44.1],[0,y-.09,45.8],[0,y-.68,48.19],[0,y-1.74,50.26],[0,y-2.72,51.28]]
        self.bind(tusk(m,"Club",t,[(.59,.61),(.48,.54),(.36,.47),(.16,.29),.019],rings=11,sides=8),45.3)
    def skeleton(self):
        m=self.m
        m.name("Bones • axial column",REMAINS)
        z=np.linspace(-23.2,48.71,95)
        y,w,h=self.center(z).T
        p=np.stack([z*0,y-h*.24,z],1)
        self.bind(hull(m,"BodyUpper",p,np.maximum(h*.248,.11),"bone","bone",sides=7))
        for i,z in enumerate(np.linspace(-21.94,46.88,40)):
            y,w,h=self.center(z)
            c=arr([0.,y-.24*h,z])
            wd=max(w*.34,.15)
            self.bind(hull(m,"BodyUpper",[c-[0,0,.56],c,c+[0,0,.49]],[wd*.88,wd*1.24,wd],"bone","bone",sides=6),z)
            self.bind(prong(m,"BodyUpper",[c,c+[0,-h*.54,.41],c+[0,-h*.87,.69]],[wd*.62,wd*.48,.05],"bone","bone",sides=5),z)
        m.name("Bones • costal arch",REMAINS)
        for s,_ in SIDES:
            for z in np.linspace(-10.44,-.03,9):
                y,w,h=self.center(z)
                c=arr([0,y-h*.24,z])
                pts=[c+[s*w*.09,-.33,0],c+[s*w*.58,-h*.14,.04],c+[s*w*.8,h*.21,.51],
                     c+[s*w*.71,h*.72,1.13],c+[s*w*.41,h*1.,1.73],c+[s*w*.057,h*1.12,2.38]]
                self.bind(hull(m,"BodyUpper",pts,[.47,.37,.32,.31,.23,.14],"bone","bone",sides=6,rows=9),z)
            self.bind(hull(m,"BodyLower",[[0,11.4,.04],[s*2.12,11.21,1.44],[s*3.36,12.33,2.61],[s*2.1,13.38,4.28]],
                        [(.81,1.04),(.81,.96),(.8,.91),(.37,.6)],"bone","bone",sides=7),1.15)
