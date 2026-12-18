"""V2 head: orbit, lacrimal folds, tooth rows, quadrate and temporal crown."""
from metal import *
from fossil import get,shape,style
from dermis import Surface,shield,tusk,cord

H='Head'
J='Jaw'

def skull_material(k,p,jaw):
    x,y,z=(p/style(k)).T
    # Mottled countershading, bruised orbit, pale cheek and underside.
    shade=.44+.36*np.cos(z*2.78+x*1.6)*np.sin(y*3.57-z*.42)+.12*np.sin(z*6.*np.cos(x))
    c=palette(k,"flank","skin",shade)
    crest=smooth((-y-1.08)/1.8)
    c=between(c,color(k,"armor"),crest[:,None,None]*.84)
    bone=smooth((y-1.3)/1.19)
    c=between(c,color(k,"pale"),bone[:,None,None]*.84)
    mouth=smooth((np.abs(x)*.92-1.09)/1.23)
    dark=.45*np.exp(-((np.abs(x)-2.19)**2/.63+(y+.82)**2/1.17+(z+4.29)**2/1.67))
    dark+=.88*np.exp(-((np.abs(x)-1.46)**2/.43+(y+.85)**2/.24+(z+9.51)**2/.52))
    if jaw:
        dark+=.49*smooth((1.68-y)*2.6)
    else:
        dark+=.25*smooth((y-.36)*3)*smooth((-z-4.1)/2)
    color1=c*np.maximum(.071,1-dark[:,None,None])
    return color1

def eyeball(m,s):
    k=m.kind
    ori=arr((s*2.458,-.81,-4.42))
    outward=norm([s*.875,-.075,-.48])
    across=norm([s*.48,-.322,.888])
    down=norm(np.cross(across,outward)*s)
    def xyz(u,v,e):
        return (ori+arr(u)[...,None]*across+arr(v)[...,None]*down+arr(e)[...,None]*outward)*style(k)
    def profile(a,r):
        return (r*np.cos(a)*.662,r*np.sin(a)*(.217-.114*np.cos(a)**2),.352-.071*r*r)
    m.name("Orbit • slit pupil",EYE)
    n=20
    a=np.arange(n)*2*math.pi/n
    c=xyz(0.,0.,.392)
    rings=[]
    uv=[]
    out=[]
    for r in (.345,.695,1.):
        u,v,d=profile(a,r)
        d=d+.04*(1-r*r)
        rings.append(xyz(u,v,d))
        out.append(norm(outward+np.outer(u*.69,across)+np.outer(v*1.33,down)))
        uv.append(np.stack([np.clip(.55+(u+.039)*1.68,.006,.994),.50+v*1.68],axis=1))
    f=[]
    for i in range(n):
        j=(i+1)%n
        f.append((0,i+1,j+1,j+1))
        for l in [1,n+1]:f.append((l+i,l+i+n,l+j+n,l+j))
    p=np.vstack((c,*rings))
    no=np.vstack((outward,*out))
    q=np.array(f)
    if s>0:q=q[:,[0,3,2,1]]
    m.make(H,p,q,UV("iris",np.vstack(([.615,.5],*uv))),color(k,'white')*.84,normal=no,mat="iris",light=.33)
    # Layered eyelids and two non-concentric folds over the zygoma.
    m.name("Orbit • eyelids")
    rings=[];tint=[]
    for r,off,cid in [(1,.255,"socket"),(1.24,.315,"lid"),(1.56,.334,"flank"),(1.92,.206,"night"),(2.42,.291,"flank"),(3.49,.114,"skin"),(4.31,-.35,"armor")]:
        u,v,_=profile(a,1)
        rings.append(xyz(u*(1+(r-1)*.39),v*r,off-np.sin(a)*.046))
        tint.append(color(k,cid))
    p=np.concatenate(rings)
    q=[]
    for i in range(len(rings)-1):
        for j in range(n):
            v=i*n+j; w=i*n+(j+1)%n
            q.append([v,w,w+n,v+n])
    q=flip_for(p,np.array(q),np.broadcast_to(outward,p.shape))
    uv=UV("sinew",np.array([[.5+np.cos(j)*.49*(i+3)/9,.5+np.sin(j)*.49*(i+3)/9] for i in range(7) for j in a]))
    m.make(H,p,q,uv,np.repeat(tint,n,axis=0),mat="skin")
    m.name("Orbit • closed",LID)
    p2=p[:n]
    p2=np.vstack([p2,xyz(0.,0.,.356)])
    q2=[[j,(j+1)%n,n] for j in range(n)]
    uv=UV("sinew",np.vstack([np.stack((np.cos(a),np.sin(a)),1)*.44+.5,[.5,.5]]))
    m.make(H,p2,q2,uv,"flank",np.broadcast_to(outward,p2.shape))
    cord(m,H,xyz(np.linspace(-.68,.68,7),.037,np.array([.29,.31,.34,.36,.34,.31,.29])),.047,'socket',sides=5)
    m.name("Orbit • lacrimal")
    cord(m,H,xyz(np.array([-.81,-.56,-.13,.35,.82,1.18]),np.array([.24,.41,.52,.56,.51,.42]),
                 np.array([.12,.28,.35,.36,.26,-.07])),.088,("armor","flank","skin"),sides=6)
    cord(m,H,xyz(np.array([-1.11,-.76,-.19,.27,.86,1.23]),np.array([-.21,-.26,-.358,-.4,-.47,-.38]),
                 np.array([.1,.27,.4,.44,.37,.03])),[.105,.18,.263,.297,.263,.058],("flank","armor","horn"),sides=7)
    # Dark waterline recess at the tip of the tear duct.
    cord(m,H,xyz(np.array([-.69,-.92,-1.27]),np.array([.04,.08,.16]),np.array([.29,.19,.09])),.084,'socket',sides=5)

def teeth(m):
    k=m.kind
    for s in (-1,1):
        def arc(back=False):
            pts=[(.28,.99,-10.28),(.94,.82,-9.98),(1.49,.59,-9.41),(1.66,.54,-8.96),
                 (1.58,.52,-8.03),(1.61,.56,-7.12),(1.86,.54,-6.19),(2.16,.46,-5.23),
                 (2.37,.46,-4.49),(2.55,.69,-3.8)]
            if back:pts=[(.13,1.52,-9.98),(.81,1.44,-9.71),(1.31,1.43,-9.33),(1.51,1.45,-8.63),
                         (1.36,1.42,-7.94),(1.39,1.44,-7.16),(1.52,1.43,-6.31),(1.81,1.37,-5.41),(2.09,1.38,-4.4),(2.24,1.34,-3.56)]
            return np.array(pts)*[s,1,1]
        for lower in (False,True):
            m.name("Labial scales" if not lower else "Mandibular lip")
            a=arc(lower)
            f=-1 if lower else 1
            p=a.copy(); p[:,0]*=.874;p[:,1]+=f*.09
            hull(m,H,shape(k,p),[(.21,.20),(.34,.31),(.34,.31),(.32,.26),(.29,.26),(.32,.29),(.34,.27),(.36,.29),(.35,.3),(.32,.28)],
                 ("gum","gum","gullet"),"gum",sides=7,rows=17,rough=.052)
            p=a.copy();p[:,0]+=s*.08;p[:,1]+=f*.04
            hull(m,H,shape(k,p),[(.14,.14),(.21,.19),(.25,.31),(.22,.25),(.246,.28),(.29,.27),(.27,.31),(.27,.32),(.34,.34),(.39,.35)],
                 ("flank","armor","flank"),"scales",sides=7,rows=19,rough=.063)
            m.name("Lower teeth" if lower else "Upper teeth",BOTH)
            sdist=np.r_[0,np.linalg.norm(np.diff(a,axis=0),axis=1).cumsum()]
            sdist/=sdist[-1]
            spacing=[.021,.089,.151,.211,.292,.37,.44,.52,.601,.677,.74,.806,.865,.916,.966]
            for i,t in enumerate(spacing):
                if lower:t+=.026
                t+=m.rng.normal()*.004
                x,y,z=PchipInterpolator(sdist,a)(t)
                major=i in ((3,6,10) if lower else (2,4,7,11))
                l=(1.12 if major else .79) if lower else (1.53 if major else .96)
                if i in (3,4) and k=="ice":l*=1.22
                if i in (1,7) and k=="lightning":l*=1.12
                if i>10:l*=.85
                if i==13 and s<0:l*=.55
                l*=m.rng.uniform(.68,1.08)
                if not major and i<11:l*=.87
                w=min(.266,(.245 if major else .164)*m.rng.uniform(.86,1.19))
                c=s*(.087 if not lower else -.044)
                front= -.15 if i<2 else .01
                path=shape(k,[(x-c*.41,y-f*.14,z),(x+c*.71,y+f*l*.22,z+front),
                    (x+c*1.41,y+f*l*.68,z+front+.053),(x-c*.14,y+f*l,z+.16+.187*l)])
                hull(m,H,path,[w*.87,w,w*.59,.014],("root","tooth","ivory"),"tooth",sides=6 if major else 5,
                     rows=5 if major else 4,rough=.053,cap=False)
            # Move only this jaw's lip and tooth parts into the local pivot.
            if lower:
                for part in reversed(m.parts):
                    if part.name not in ("Mandibular lip","Lower teeth"):break
                    part.rebase(k,J)
    m.name("Palate")
    hull(m,H,shape(k,[(0,.89,-10.15),(0,.69,-9.38),(0,.61,-7.3),(0,.64,-5.05),(0,.78,-3.44),(0,.98,-2.5)]),
         [(.43,.21),(1.47,.27),(1.61,.28),(1.78,.31),(1.83,.4),(1.42,.83)],("gum","gullet","socket"),"gum",sides=10)
    m.name("Tongue")
    hull(m,H,shape(k,[(0,1.58,-9.79),(0,1.42,-8.28),(0,1.41,-6.98),(0,1.42,-5.11),(0,1.29,-3.31),(0,1.14,-2.51)]),
         [(.67,.18),(1.27,.34),(1.29,.34),(1.65,.39),(1.84,.68),(.95,.51)],
         ("tongue","gum","gullet"),"gum",sides=11,rows=10,rough=.061).rebase(k,J)
    for s in (-1,1):
        cord(m,H,shape(k,[(s*.29,1.19,-9.38),(s*.41,1.12,-8.46),(s*.48,1.05,-7.2),(s*.51,1.04,-5.6),(s*.51,.88,-4.5)]),
             .147,("tongue","tongue","gum"),sides=6).rebase(k,J)
    m.name("Suspensorium")
    for s in (-1,1):
        # Elastic tissue between the upper cheek and lower jaw follows both sides of the hinge.
        t,u=np.meshgrid(np.linspace(0,1,6),np.linspace(0,1,7),indexing='ij')
        z=-5.21+2.86*u+.79*np.sin(t*np.pi)*(1-u)
        x=s*(1.66+.61*u-.17*t+.103*np.sin(u*11+t))
        y=.33+t*1.18
        p=shape(k,np.stack((x,y,z),2).reshape(-1,3))
        part=m.make(H,p,rect_grid(6,7,s<0),UV("gum",np.stack((u,t),2).reshape(-1,2)),"gullet",mat="gum")
        part.weights(m.rest,{H:1-t.ravel(),J:t.ravel()})
        part.flex=True

def face_bones(m,s,surf,chin):
    k=m.kind
    def point(x,y,z):return shape(k,[s*x,y,z])
    def along(ps):return shape(k,ps)*[s,1,1]
    outward=[s,0,0]
    up=[0,-1,0]
    m.name("Temple • raised orbital ridges")
    # Profile of the brow: a low, continuous buttress broken into individual osteoderms.
    for j,(x,y,z,l,w,h) in enumerate([
        (1.67,-1.16,-6.76,.61,.26,.22),(2.03,-1.32,-5.96,.71,.32,.34),
        (2.34,-1.43,-5.36,.61,.38,.36),(2.62,-1.76,-4.73,.74,.44,.51),
        (2.95,-1.95,-3.96,.89,.56,.64),(3.12,-2.07,-3.16,1.02,.61,.72),
        (3.15,-2.38,-2.21,1.01,.74,.71)]):
        shield(m,H,point(x,y,z),[s*.69,-.82,-.15],[s*.21,-.38,1],l,w,h,'armor','horn',surf,sz=8,sharp=.16)
    m.name("Jugal arch")
    for j,(x,y,z,l,w,h) in enumerate([(1.95,-.1,-6.13,.51,.27,.16),(2.11,.15,-5.44,.56,.28,.18),
                             (2.51,.18,-4.77,.64,.27,.21),(2.92,.14,-4.07,.72,.34,.31),
                             (3.15,.09,-3.34,.88,.48,.38),(3.46,.37,-2.42,.94,.57,.45),
                             (3.27,-.65,-3.17,.61,.34,.38),(3.34,-1.29,-2.81,.63,.27,.36),
                             (3.34,-.39,-2.19,.78,.39,.41),(3.34,.81,-1.65,.92,.47,.34)]):
        shield(m,H,point(x,y,z),[s*.97,.08,-.19],[s*.23,-.18,1],l,w,h,"flank","armor",surf,sz=7)
    m.name("Nasal scutes")
    for i in range(7):
        z=-9.61+i*.69
        shield(m,H,point(.61+i*.068,-1.13-i*.13,z),[s*.26,-1,-.08],[s*.18,-.05,1],
               .42+.039*i,.32+.034*i,.16+i*.018,"flank","armor",surf,sz=6,sharp=.24)
    for j in range(3):
        z=-4.4+j*.94
        shield(m,H,point(.88+j*.12,-2.26,z),[s*.14,-1,0],[s*.18,-.18,1],.86,.57,.27+.065*j,
               'armor','horn',surf,sz=8,sharp=.21)
    # Naris shadow and arched rim.
    m.name("Nares")

    cord(m,H,along([(1.11,-.92,-10.05),(1.27,-1.29,-9.81),(1.49,-1.46,-9.42),(1.74,-1.29,-9.04),(1.88,-.91,-8.78)]),
         [.046,.089,.14,.16,.05],("armor","flank","skin"),sides=7)
    # Lateral mandibular flutes and low, forward-facing guard teeth below the chin.
    m.name("Quadrate spur")
    for i,(x,y,z,l,w) in enumerate([(1.35,1.97,-9.66,.51,.32),(1.58,1.82,-8.92,.55,.32),(1.6,1.82,-8.11,.58,.33),
                  (1.58,1.81,-7.26,.61,.32),(1.8,1.83,-6.34,.65,.35),(2.,1.83,-5.49,.68,.38),
                  (2.18,1.64,-4.54,.8,.46),(2.45,1.55,-3.57,.86,.54),(2.73,1.56,-2.43,.74,.64)]):
        shield(m,H,point(x,y,z),[s,.37,0],[s*.09,.22,1],l,w,.19+i*.015,
               "flank","armor",chin,sz=6).rebase(k,J)
    for j in range(4):
        z=-9.4+j*.77
        tusk(m,H,along([(.97+j*.16,2.04,z),(.96+j*.18,2.44,z+.15),(1.08+j*.19,2.74-.08*j,z+.42)]),
             [.23,.165,.014],body="horn",tip="tip" if k=="ice" else "horn",rings=5,sides=6,stage=2+j//2).rebase(k,J)
    if k!="lightning":
        tusk(m,H,along([(2.1,1.93,-3.58),(2.51,2.43,-2.64),(2.98,2.62,-1.94),(3.18,2.59,-1.41)]),
              [.44,.43,.29,.016],body="armor",tip="horn",rings=8,sides=7,stage=2).rebase(k,J)
def crown(m,s):
    k=m.kind
    def a(*ps):return shape(k,ps)*[s,1,1]
    m.name("Crown • primary horn",BOTH)
    if k=="fire":
        # Heavy, back-swept scimitar, weathered outer sheath, one worn point.
        length=.62 if s<0 else 0
        path=a((1.74,-1.77,-2.54),(2.33,-2.71,-1.27),(2.98,-3.24,.03),
               (3.87,-3.69,1.4),(4.68,-4.08,2.52),(5.06,-4.61,3.76),
               (5.18,-5.17,4.79),(5.05,-5.94+length*.36,5.77-length*.25),(4.71,-6.19+length*.41,6.63-length))
        tusk(m,H,path,[(1.09,1.31),(1.18,1.24),(.99,1.06),(.84,.89),(.69,.75),(.54,.61),(.39,.43),.23,.04 if s>0 else .134],
             rings=28,sides=13,ridge=.099)
        m.name("Crown • temporal spur",BOTH)
        tusk(m,H,a((2.62,-.93,-2.38),(3.56,-1.24,-1.04),(4.43,-1.4,0),(5.24,-1.69,1.42),
                 (5.45,-2.09,2.79),(5.44,-2.49,3.92)),[(.92,1.03),(.84,.97),(.64,.7),(.44,.48),.26,.027],rings=16,sides=10)
        m.name("Crown • cheek blades")
        tusk(m,H,a((2.51,.37,-2.01),(3.57,.35,-.72),(4.23,.39,.15),(4.73,.2,1.46)),
             [(.73,.84),(.63,.54),.39,.034],body="armor",tip="horn",rings=10,sides=8)
        tusk(m,H,a((1.68,-2.13,-2.18),(1.82,-3.21,-1.07),(1.98,-3.82,.34),(2.17,-4.43,1.66)),
             [(.64,.86),(.61,.54),.42,.02],body='armor',tip='horn',rings=11,sides=8,stage=3)
    elif k=="ice":
        tusk(m,H,a((1.71,-1.83,-2.79),(2.01,-2.73,-1.43),(2.56,-3.86,-.11),(3.69,-4.55,1.02),
                   (4.41,-4.99,2.34),(4.89,-5.47,4.18),(4.73,-6.14,6.06),(4.44,-7.08,7.42)),
             [(1.14,1.36),(1.05,1.12),(.95,1),.79,.67,.47,.245,.021],
             base="armor",body="horn",tip="ivory",rings=29,sides=12,ridge=.081)
        for j,(path,w) in enumerate([
            (a((2.43,-3.59,-.14),(2.19,-4.35,.08),(2.1,-5.32,.44),(2.47,-6.78,1.29)),[.55,.48,.31,.025]),
            (a((3.91,-4.69,1.74),(4.59,-5.56,1.97),(4.94,-6.64,2.28),(5.01,-7.84,2.98)),[.54,.49,.27,.021]),
            (a((4.76,-5.39,4.21),(5.66,-5.63,4.82),(6.23,-6.,5.68),(6.53,-6.52,6.38)),[.47,.37,.22,.021])]):
            tusk(m,H,path,w,base="horn",body="tip",tip="ivory",rings=10,sides=8,stage=2+j)
        m.name("Crown • lateral antler",BOTH)
        tusk(m,H,a((2.41,-1.14,-2.46),(3.26,-1.69,-1.47),(4.15,-2.26,.32),(4.66,-2.58,2.07),
                 (4.55,-2.69,3.63),(4.84,-3.39,5.42)),[(.85,1.16),(.87,.96),.74,.5,.29,.027],rings=18,sides=10)
        m.name("Crown • gill ruff")
        for j in range(5):
            y=-1.12+j*.57
            end=(5.28-j*.21,y+(j-1.67)*1.07,4.05-j*.46)
            tusk(m,H,a((2.42,y,-2.17),(3.64,y*.95,-.72),(4.17-j*.06,y+(j-1.23)*.48,1.22-j*.21),end),
                 [(.5,.76),(.43,.57),(.28,.41),.017],base="armor",body="horn",tip="tip",rings=8,sides=7,stage=2 if j%2 else 1)
    else:
        # Forked, swept-back occipital horns with a tapered, slightly upturned tip.
        tusk(m,H,a((1.62,-2.15,-2.57),(2.29,-2.81,-1.23),(2.71,-3.09,.43),
                   (3.23,-3.07,2.55),(4.28,-3.56,4.76),(4.59,-4.46,6.44),(4.47,-5.47,8.31)),
             [(1.12,1.14),(1.02,1.28),(.94,1.17),(.79,.95),(.55,.71),(.37,.43),.032],rings=26,sides=11,ridge=.075)
        tusk(m,H,a((2.86,-3.14,1.19),(3.59,-4.01,2.39),(3.82,-4.98,3.8),(3.72,-5.49,5.04)),
             [(.56,.71),(.42,.51),(.27,.32),.025],body="horn",tip="tip",rings=11,sides=8,stage=3)
        m.name("Crown • recurved spur",BOTH)
        tusk(m,H,a((2.51,-1.06,-2.59),(3.49,-1.6,-1.19),(4.06,-1.69,.43),(5.58,-1.99,2.87),
                 (6.19,-2.3,4.17),(6.48,-3.18,5.54)),[(.89,1.1),(.68,.91),(.69,.78),(.5,.61),.35,.016],rings=17,sides=10)
        m.name("Crown • cheek")
        tusk(m,H,a((2.77,.19,-2.73),(3.59,-.04,-1.17),(4.38,.23,.43),(5.48,-.28,2.04),(5.75,-.7,3.76)),
             [(.62,1.01),(.56,.76),(.36,.65),.3,.014],body="armor",tip="horn",rings=13,sides=8)
    # Asymmetrical ranks of blunt guard spines integrating the horn bases into the skull.
    for j in range(4):
        y=-1.65+j*.82
        tusk(m,H,a((2.73,y,-1.64),(3.5,y-.16,-.59),(3.99-.22*j,y+.09*(j-1),.29)),
             [(.37,.54),(.3,.35),.016],base="flank",body="armor",tip="horn",rings=6,sides=6,stage=1+j%2)
    m.name("Occiput • dimorphism",MALE,3)
    tusk(m,H,a((2.39,-1.83,-1.61),(3.23,-2.74,.18),(3.44,-3.05,1.78),(3.65,-3.37,3.61)),
         [(.52,.75),(.46,.59),.31,.014],body="armor",tip="horn",rings=10,sides=8)
    m.name("Occiput • dimorphism",FEMALE,3)
    tusk(m,H,a((2.36,.85,-1.65),(3.14,1.27,-.32),(3.91,1.34,1.14)),
         [.58,.37,.024],body="armor",tip="horn",rings=8,sides=7)

def head(m):
    k=m.kind
    data=get(k)
    for i,(p,f,n,uv) in enumerate(data):
        bone="Head"
        m.name(["Cranium","Mandible","Skull","Dentary"][i],BASE if i<2 else REMAINS)
        col=skull_material(k,p,i==1) if i<2 else "bone"
        tile='head' if i<2 else 'bone'
        part=m.make(bone,p,f,UV(tile,uv),col,n,mat=tile)
        if i%2:part.rebase(k,J)
    surf=Surface(*data[0][:2])
    jaw=Surface(*data[1][:2])
    teeth(m)
    for s in (-1,1):
        eyeball(m,s)
        face_bones(m,s,surf,jaw)
        crown(m,s)
    m.name("Crown • midline")
    for i in range(5):
        z=-8.42+i*1.06
        y=[-1.26,-1.24,-1.41,-1.91,-2.41][i]
        shield(m,H,shape(k,[0,y,z]),[0,-1,0],[.02,-.2,1],.68+i*.09,.41+i*.047,.184+i*.073,"armor","horn",surf,sz=8)
    if k=="fire":
        tusk(m,H,shape(k,[(.02,-.68,-9.22),(.05,-1.31,-9.12),(.03,-1.76,-9.1),(.0,-2.02,-9.17)]),
             [(.59,.86),(.54,.76),(.37,.43),(.224,.18)],body="armor",tip="horn",rings=9,sides=9,stage=3)
        tusk(m,H,shape(k,[(0,-2.14,-3.44),(0,-2.87,-2.48),(-.16,-3.38,-1.29),(-.19,-3.71,-.17)]),
             [(.73,1.09),(.6,.88),(.4,.65),.041],body="armor",tip="horn",rings=11,sides=8,stage=3)
    if k=="ice":
        tusk(m,H,shape(k,[(0,-1.24,-7.59),(0,-1.79,-7.39),(.03,-2.29,-7.24),(.02,-3.07,-7.35)]),
             [(.41,.77),(.43,.71),(.29,.41),.026],body="horn",tip="ivory",rings=12,sides=9,stage=2)
        for j in range(3):
            tusk(m,H,shape(k,[(0,-2.44,-4.51+j*1.19),(0,-3.25,-3.88+j*1.26),(.07,-4.49-j*.32,-2.61+j*1.52)]),
                 [(.55,.93),(.39,.73),.024],body="horn",tip="tip",rings=8,sides=7,stage=2)
    if k=="lightning":
        tusk(m,H,shape(k,[(0,-.29,-9.6),(0,-.64,-10.31),(.03,-.39,-10.81),(.04,.32,-11.14),(.06,.96,-11.19)]),
             [(.68,.81),(.51,.58),(.37,.43),.27,.06],body="horn",tip="tip",rings=14,sides=9)
        tusk(m,H,shape(k,[(0,-1.98,-5.62),(0,-2.82,-4.14),(.06,-3.63,-2.47),(.05,-3.88,-.63),(.02,-4.47,1.08)]),
             [(.68,.79),(.54,.87),(.48,.74),(.29,.44),.028],body="armor",tip="horn",rings=15,sides=9,stage=3)

def senior(m):
    """Older animals grow a thicker squamosal rim. The fire specimen has a healed nasal cut."""
    k=m.kind
    # Sex and age do not select another entity or a different animator.
    for p in m.parts:
        if p.name in ("Crown • primary horn","Crown • temporal spur","Crown • lateral antler",
                      "Crown • recurved spur","Crown • gill ruff","Crown • cheek blades","Crown • cheek",
                      "Occiput • dimorphism"):
            p.horn_side=1 if p.pos[:,0].mean()>0 else -1
    old=m.rng
    m.rng=np.random.default_rng(4721)
    surf=Surface(*get(k)[0][:2])
    for s in [-1,1]:
        def point(x,y,z):return shape(k,[s*x,y,z])
        m.name("Senior • temporal scutes",BASE,4)
        for j,(x,y,z) in enumerate([(2.93,.74,-2.67),(3.05,.82,-1.83),(2.97,.9,-1.06),(2.94,.66,-.37)]):
            shield(m,H,point(x,y,z),[s,.46,0],[s*.35,.32,1],.69,.47,.36+.054*j,
                   "flank","horn",surf,sz=6,sharp=.42)
        m.name("Elder • brow spurs",BASE,5)
        for j in range(3):
            x,y,z=2.45+.27*j,-1.65-.22*j,-4.93+j*.72
            prong(m,H,[point(x,y,z),point(x+.43,y-.29,z+.26),point(x+.64,y-.56,z+.61),
                  point(x+.71,y-.74-j*.12,z+.93+j*.063)],[(.21,.26),(.27,.23),(.185,.14),.013],
                  ("armor","horn","tip" if k=="ice" else "horn"),sides=7,rough=.071)
        if k=='lightning':
            tusk(m,H,[point(3.14,.51,-1.48),point(3.83,.94,.31),point(4.87,1.08,1.74),point(5.23,.95,2.47)],
                [(.43,.59),(.35,.37),.21,.016],body="armor",tip="tip",rings=8,sides=7)
        if k=='ice':
            tusk(m,H,[point(1.58,.95,-3.81),point(2.06,1.79,-3.16),point(2.31,2.81,-2.59),
                        point(2.34,3.72,-2.37)],[(.45,.58),(.38,.51),.29,.019],body="horn",tip="ivory",rings=9,sides=7).rebase(k,J)
    # Narrow raised edges, anchored to the muzzle instead of a projected decal.
    m.name("Elder • healed gouge",BASE,5)
    for j in range(2):
        p=np.array([[2.18,-1.42+t*1.91,-6.86+t*.92+j*.23+.046*math.sin(t*14)] for t in np.linspace(0,1,13)])
        line=surf.cast(shape(k,p),[1,.02,-.04])
        # Ignore sites that would cross an open preorbital depression.
        if np.linalg.norm(np.diff(line,axis=0),axis=1).max()<.79:
            cord(m,H,line,.034 if not j else .019,("flank","scar","flank"),sides=5)
    m.rng=old
