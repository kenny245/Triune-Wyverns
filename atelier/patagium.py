"""Skin and interpolate the bat-like propatagium, four digit webs and flank.
Coordinates of a flexible membrane vertex may belong to several different local joint spaces.
"""
from metal import *
from dermis import cord,tusk,shield

def point(b,xyz):return {b:(arr(xyz),1.)}
def weighted(*terms):
    output={}
    for p,w in terms:
        if abs(w)<1e-8:continue
        for bone,(xyz,bw) in p.items():
            a=w*bw
            if bone in output:
                ox,ow=output[bone]
                output[bone]=(ox+xyz*a,ow+a)
            else:output[bone]=(xyz*a,a)
    return {b:(v/w,w) for b,(v,w) in output.items() if abs(w)>1e-7}
def mix(p,q,t):return weighted((p,1-t),(q,t))
def offset(p,d):return {b:(v+d,w) for b,(v,w) in p.items()}
def web_patch(m,grid,uv,c,rev=False,mat="sail",stage=1):
    rows=len(grid);cols=len(grid[0])
    loc=[p for row in grid for p in row]
    n=len(loc)
    bkeys=sorted(set(b for p in loc for b in p))
    wmap={}
    rest=np.zeros((n,3))
    for b in bkeys:
        w=np.array([p[b][1] if b in p else 0 for p in loc])
        xyz=np.array([p[b][0] if b in p else [0,0,0] for p in loc])
        rest+=apply(m.rest[b],xyz)*w[:,None]
        wmap[b]=[xyz,w,None]
    quads=rect_grid(rows,cols,rev)
    # At a fan apex use one triangle instead of a quad with a collapsed first edge.
    fixed=[]
    for qa in quads:
        l=[]
        for a in qa:
            if not l or np.linalg.norm(rest[a]-rest[l[-1]])>.0002:l.append(a)
        if len(l)>2 and np.linalg.norm(rest[l[0]]-rest[l[-1]])<.0002:l.pop()
        if len(l)==3:l.append(l[-1])
        if len(l)==4:fixed.append(l)
    q=np.array(fixed,np.int32)
    no=normals(rest,tri(q))
    # A zero-area duplicate on one corner is never indexed but must remain finite.
    no[np.linalg.norm(no,axis=1)<.5]=[0,-1,0]
    for b in wmap:wmap[b][2]=no@m.rest[b][:3,:3]
    part=m.make(bkeys[0],rest,q,uv,c,normal=no,mat=mat,stage=stage)
    part.grid=(rows,cols,False)
    part.binding=wmap
    part.flex=True
    return part

def arm(m,s,side):
    k=m.kind;ice=k=="ice";storm=k=="lightning"
    def pt(*p):return arr(p)*[s,1,1]
    b="arm"+side+"1";fore="arm"+side+"2"
    m.name("Scapula • "+side)
    hull(m,b,pt((-.17,-2.32,-.08),(.13,-.68,-.21),(.07,1.09,-.06),(.17,3.26,.09),(.07,6.03,.09),(-.16,8.99,.13),(-.09,11.58,-.09)),
         [(1.68,1.98),(2.11,2.41),(2.32,2.79),(1.96,2.56),(1.65,2.27),(1.31,1.81),(1.39,1.68)],
         ("flank","skin","flank","armor"),"skin",sides=14,rows=15,rough=.029)
    hull(m,b,pt((.21,-1.57,-.48),(.39,.47,-1.48),(.36,3.47,-1.68),(.31,6.46,-1.39),(.04,8.64,-.79)),
         [(1.29,.98),(1.78,1.61),(1.54,1.14),(1.21,1.02),(.61,.51)],("flank","skin","flank"),"skin",sides=9,rows=9)
    cord(m,b,pt((1.12,-.74,.73),(1.71,1.13,1.09),(1.59,3.93,1.18),(1.42,6.45,.87),(.91,10.49,.21)),
         [.43,.87,.68,.44,.25],("armor","skin","flank"),sides=7)
    for j,y in enumerate((.22,1.82,3.5,5.36,7.03,8.67)):
        x=(2.01,2.1,1.94,1.64,1.44,1.23)[j]
        shield(m,b,[s*x,y,.21],[s,.17,.17],[0,1,.61],1.42,1.13-j*.07,.56-j*.035,"armor","horn",sz=8)
        if j<4:
            prong(m,b,pt((x*.81,y,.69),(x+.17,y+.41,1.48),(x+.63,y+1.21,2.76),(x+.61,y+1.6,3.8-j*.22)),
                 [(.57,.68),(.48,.59),(.32,.34),.022],("flank","armor","tip" if ice else "horn"),sides=7,stage=2 if j%2 else 1)
    m.name("Wing bones • humerus "+side,REMAINS)
    hull(m,b,pt((0,-.97,0),(0,1.41,0),(0,6.49,.14),(0,10.48,.11),(0,11.75,-.08)),
         [1.12,.89,.55,.78,.97],"bone","bone",sides=8)
    b=fore
    m.name("Wing • forearm "+side)
    hull(m,b,pt((0,-1.33,-.07),(.03,.24,.11),(.05,2.44,.26),(.01,5.03,.34),(-.16,9.88,.24),(-.21,14.57,.17),(-.32,17.82,-.03),(-.27,19.45,-.21),(-.24,19.93,-.29)),
         [(1.08,1.13),(1.58,1.91),(1.59,2.21),(1.26,2.11),(.99,1.49),(.97,1.33),(1.31,1.68),(1.22,1.31),(.77,.82)],
         ("armor","skin","flank","flank","armor"),"skin",sides=12,rows=18,rough=.026)
    cord(m,b,pt((.81,.36,-.74),(.87,2.23,-1.34),(.68,5.26,-1.17),(.51,9.27,-1.12),(.35,12.71,-1.08),(.34,15.26,-1.01),(.41,18.2,-1.28)),
         [.48,.74,.63,.47,.33,.32,.51],("armor","flank","skin","armor"),sides=8,rows=12)
    cord(m,b,pt((1.0,1.01,.21),(1.41,2.89,.19),(1.23,5.21,.12),(.88,9.34,-.11),(.71,14.65,-.07),(.91,17.81,.04)),
         [.61,.54,.41,.26,.24,.33],("flank","skin","armor"),sides=6,rows=10)
    m.name("Wing • elbow spur "+side)
    tusk(m,b,pt((.21,1.57,.15),(.14,-.11,.31),(.36,-1.86,.98),(.83,-3.06,1.86),(.95,-4.63,3.06)),
          [(1.18,1.61),(1.35,1.46),(.91,1.04),(.59,.63),.017],body="armor" if not ice else "horn",tip="tip",rings=15,sides=10)
    if ice or storm:
        tusk(m,b,pt((-.11,.43,-.44),(.43,-.89,-.68),(.79,-2.16,-.52),(.89,-3.15,.13)),
             [.78,.65,.31,.04],rings=9,sides=8,stage=3)
    for j in range(9):
        y=1.44+j*1.87
        z=1.76-.44*smooth((y-4)/6)+.19*smooth((y-13)/4)
        shield(m,b,[s*.34,y,-z+.18],[s*.31,.04,-1],[s*.12,-1,-.24],1.51,1.04-.034*j,.51-.025*j,"flank","armor",sz=7)
        if j in (1,3,4,6):
            L=[.85,1.48,1.15,1.31,.81,1.01,.76,.67,.42][j]
            prong(m,b,pt((.41,y,-z+.39),(.56,y-.73,-z-.34*L),(.69,y-1.73,-z-L),(.82,y-2.13,-z-L*1.16)),
                  [.52,.46,.24,.024],("flank","horn","tip" if ice else "horn"),sides=7,stage=1+j%3)
    m.name("Wing bones • radius "+side,REMAINS)
    for j in (-1,1):
        hull(m,b,pt((0,-.35,0),(0,1.05,j*.63),(0,8.81,j*.81),(0,16.55,j*.54),(-.1,18.6,j*.19)),
             [.71,.53,.34,.49,.79],"bone","bone",sides=7)
    # The thumb and two smaller opposing hooks sit on the wing carpus.
    m.name("Wing • carpus "+side)
    hull(m,b,pt((-.24,16.39,.09),(-.16,17.88,-.19),(-.23,19.52,-.34),(-.29,20.17,-.55),(-.29,20.64,-.73),(-.31,20.84,-.84)),
         [(1.01,1.25),(1.37,1.77),(1.68,1.68),(1.48,1.33),(1.06,.92),(.54,.44)],("armor","flank","armor"),"scales",sides=11,rows=7)
    shield(m,b,[-s*.24,20.67,-.59],[0,1,.18],[s*.08,-.02,1],1.09,1.19,.41,"flank","horn",sz=9)
    for j in (-1,0,1):
        x=j*.87-.2
        size=(1. if j==0 else .79)
        path=pt((x,18.67,-.36),(x*1.17,19.4,-1.42),(x*1.29,20.12,-2.01),(x*1.34,20.68,-2.51))
        hull(m,b,path,[.75*size,.77*size,.68*size,.54*size],("flank","armor","horn"),"scales",sides=8,rows=7)
        blade=pt((x*1.31,20.17,-2.18),(x*1.48,20.51,-2.89),(x*1.52,21.17,-3.73*size),
                 (x*1.48,22.13,-4.19*size),(x*1.39,23.12-.19*abs(j),-4.36*size),(x*1.31,23.73-.14*abs(j),-3.88*size))
        tusk(m,b,blade,[.51*size,.61*size,.51*size,.37*size,.17*size,.016],rings=10,sides=8,rule=BOTH)
    tusk(m,b,pt((.37,17.01,.04),(1.37,18.05,.61),(2.29,18.51,1.17),(2.93,18.62,1.81),(3.58,18.37,2.88)),
         [1.02,.88,.65,.39,.017],rings=10,sides=8,stage=2)
    hull(m,b,pt((0,18.39,0),(-.02,19.59,-.74),(0,20.65,-2.26)),[1.16,.97,.71],"bone","bone",sides=6,rule=REMAINS)

class Finger:
    def __init__(self,m,s,side,i):
        k=m.kind
        self.i=i;self.s=s
        n=i+1
        self.a=f"finger{side}{n}.1"
        self.b="fingerR.2" if side=="R" and i==0 else f"finger{side}{n}.2"
        self.h=pose(k)[self.b][1][1]
        self.end={"fire":[22.3,18.87,16.31,13.87],"ice":[23.6,19.76,17.83,14.68],
                  "lightning":[25.67,18.72,16.31,13.87]}[k][i]
        self.curve=([4.76,2.04,1.34,.57] if k!="lightning" else [5.31,2.19,1.64,.51])[i]
        self.sw=(1.,.79,.7,.63)[i]
        m.name("Wing • digit "+side+" "+str(n))
        for j,b in enumerate((self.a,self.b)):
            t=np.linspace(0,1,10)
            p=np.array([self.xyz(j,v) for v in t])
            w=self.sw
            if j==0:
                radii=[(w*.88,w*1.31),(w*.87,w*1.19),(w*.69,w*.94),(w*.55,w*.78),(w*.56,w*.79),(w*.67,w*.88)]
                hue=("armor","flank","flank","armor")
            else:
                radii=[(w*.65,w*.85),(w*.54,w*.71),(w*.43,w*.61),(w*.32,w*.46),(w*.21,w*.38),(.105,.17)]
                hue=("armor","flank","armor","horn")
            hull(m,b,p,radii,hue,"sinew" if i!=0 else "skin",sides=8,rough=.027,rows=10)
            hull(m,b,p,[.62*w,.43*w,.31*w,.42*w] if not j else [.41*w,.27*w,.17*w,.081],
                 "bone","bone",sides=5,rows=6,rule=REMAINS)
            if i==0:
                for h in range(4):
                    mid=self.xyz(j,.17+h*.217)
                    w0=.92-j*.26-h*.085
                    shield(m,b,mid+[s*w0*.31,0,-w0*.86],[s*.28,0,-1],[s*.09,1,-.26],2.23,w0*.97,.62*w0,
                           "armor","horn",sz=7)
                    if h%2==0:
                        prong(m,b,[mid+[0,-.64,-w0*.69],mid+[.16*s,.51,-w0*1.46],mid+[.31*s,2.63,-w0*2.61]],
                              [w0*.66,w0*.49,.021],("armor","horn","tip"),stage=j+2)
            if i<3 and j==0:
                cord(m,b,[p[0]+[w*s*.53,0,0],p[3]+[w*s*.74,0,.15],p[6]+[w*s*.57,0,.07],p[-1]+[w*s*.56,0,0]],
                     [.24,.29,.19,.17],("flank","skin","flank"),sides=5,rows=7)
        end=self.xyz(1,1)
        self.hook=end+[s*.079,1.92,2.54]
        tusk(m,self.b,[self.xyz(1,.93),end,end+[s*.21,1.23,1.07],self.hook],[.29*self.sw,.38*self.sw,.22*self.sw,.023],
             rings=7,sides=6,rule=BOTH)
        if k=='ice':
            prong(m,self.b,[[0,-.39,-.07],[s*.71,.21,-.21],[s*1.47,1.06,-.06],[s*1.95,2.09,.08]],
                  [.44,.34,.23,.029],("armor","horn","tip"),stage=3)
    def xyz(self,j,t):
        if j==0:
            return arr([self.s*.24*math.sin(t*math.pi),self.h*t,-(.51 if self.i==0 else .23)*math.sin(t*math.pi)+.1*t])
        return arr([self.s*.41*math.sin(t*math.pi),self.end*t,self.curve*(t**3-.21*math.sin(t*math.pi))])
    def at(self,v):
        if v<.5: return point(self.a,self.xyz(0,v*2))
        return point(self.b,self.xyz(1,(v-.5)*2))

def sails(m,s,side,fingers):
    k=m.kind
    wrist=point("arm"+side+"2",[-s*.26,18.88,0])
    elbow=point("arm"+side+"2",[0,.12,0])
    shoulder=point("BodyUpper",[s*3.07,.46,3.34])
    hip=point("BodyLower",[s*2.49,.21,5.42])
    control=mix(elbow,fingers[-1].at(.67),.4)
    def radial(i,t):
        if i==4:return weighted((wrist,(1-t)**2),(control,2*t*(1-t)),(hip,t*t))
        return mix(wrist,fingers[i].at(t),min(1,t*7))
    def pigment(idx,u,v):
        # Warm or cool thin areas interrupt the pigmented web. Directional striae and the
        # vascular network are in the atlas, so there is no detached emissive decal.
        if idx==4:
            return palette(k,"sail","flank",.32+.21*np.sin(u*2.44)+v*.11)
        f=np.sin(u*np.pi)**.66
        gradient=f*(.44+.44*v)+.08*np.sin(v*4.1+u*7.94+idx)*f
        c=palette(k,"sail","skin",gradient)
        inner=(.06+.52*f)*smooth((v-.4)*1.77)+.07*np.sin(17*u)*f
        if k=='lightning':inner=.48*smooth((v-.65)*3.4)*(.61+.28*np.cos(u*11+v*4))
        c=between(c,color(k,"accent"),inner[...,None,None])
        if k=="fire":c*=1.15
        if k=="ice":c*=1.14
        return c
    for i in range(5):
        m.name("Wing • patagium "+side+str(i))
        rows=12;cols=12
        grid=[]
        for j in range(rows+1):
            row=[]
            v=j/rows
            for x in range(cols+1):
                u=x/cols
                bow=max(0,math.sin(u*math.pi))
                if i<4:
                    pull=[.195,.147,.152,.07][i]*bow**.76
                    if k=='lightning':pull*=1.17
                    if k=='ice':pull*=.89
                    vcut=v-pull*v**2.6
                    left=radial(i,vcut)
                    right=radial(i+1,vcut)
                    camber=(.67+.16*i)*bow*math.sin(vcut*math.pi)
                    # The fan remains continuous even at the base of the leading edge.
                    p=mix(left,right,u)
                    p=offset(p,[s*camber,0,0])
                else:
                    # Axillary sheet, laced all the way back to the hip, with a shared free margin.
                    if v<=.5:r=mix(wrist,elbow,v*2)
                    elif v<=5/6:r=mix(elbow,shoulder,(v-.5)*3)
                    else:r=mix(shoulder,hip,(v-5/6)*6)
                    p=mix(radial(4,v),r,u)
                row.append(p)
            grid.append(row)
        v,u=np.meshgrid(np.linspace(0,1,rows+1),np.linspace(0,1,cols+1),indexing="ij")
        c=pigment(i,u.ravel(),v.ravel())
        web_patch(m,grid,UV("wing"+str(i),np.stack((u,v),2).reshape(-1,2)),c,rev=s>0)
    # Leading tension membrane from scapula to radius. Slight curvature catches grazing light.
    m.name("Wing • propatagium "+side)
    rows=[]
    for j in range(7):
        v=j/6
        a=mix(elbow,shoulder,v)
        b=mix(elbow,wrist,v*(.25+.49*(1.-v)))
        rows.append([mix(a,b,x/6) for x in range(7)])
    v,u=np.meshgrid(np.linspace(0,1,7),np.linspace(0,1,7),indexing="ij")
    web_patch(m,rows,UV("ear",np.stack((u,v),2).reshape(-1,2)),palette(k,"armor","flank",u.ravel()*.78),rev=s<0,mat="fin")
def wings(m):
    for s,side in SIDES:
        arm(m,s,side)
        fingers=[Finger(m,s,side,i) for i in range(4)]
        sails(m,s,side,fingers)
