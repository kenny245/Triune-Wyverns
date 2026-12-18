"""Angular leading edge and a small skinned quad lattice for each web."""
from pieces import *
def wingarm(m,s,side):
    ice=m.kind=="ice"
    b="arm"+side+"1"
    m.name("翼臂 "+side)
    m.box(b,"三角肌",(s*.03,1.41,.14),(4.06,6.62,5.37),skin("hide","flank","shade"),ang=(4,0,0))
    m.box(b,"肱骨",(s*.01,7.12,.04),(3.09,9.41,3.99),skin("flank","hide","plate"),ang=(-2,0,0))
    m.box(b,"前缘",(s*.28,4.71,-1.32),(2.78,7.57,2.31),skin("flank","ridge","shade"),ang=(7,0,0))
    for i in range(3):
        m.box(b,"肩鳞",(s*(1.86-i*.17),1.64+i*2.53,.11),(.91,3.17,3.38),'plate',ang=(24,0,6*s))
        m.arc(b,"肩鳞棘",sym(s,[(1.42,.96+i*2.61,1.25),(2.04,1.97+i*2.61,2.34),(2.27,3.11+i*2.61,3.62)]),
              [(1.14,1.33),(.62,.72)],["plate","worn" if ice else 'horn'],stage=i+1)
    m.box(b,"臂骨",(0,5.51,0),(1.54,12.77,1.93),"bone",rule=REMAINS)
    b="arm"+side+"2"
    m.name("翼肘 "+side)
    m.box(b,"肘部",(0,.63,.29),(3.41,4.05,4.13),skin("flank","plate","hide"))
    m.box(b,"尺骨",(0,5.01,.25),(2.81,8.79,3.41),skin("hide","shade","flank"),ang=(-1,0,1*s))
    m.box(b,"桡骨",(s*-.06,13.2,.18),(2.21,10.5,2.94),skin("flank","plate","shade"),ang=(1,0,0))
    m.box(b,"骨棱",(s*.41,8.71,-1.03),(1.58,14.27,1.47),'plate',ang=(1,0,1*s))
    m.arc(b,"翼肘钩",sym(s,[(.21,.54,.26),(.44,-1.53,.83),(.88,-3.28,2.14),(1.01,-4.57,3.11)]),
          [(2.24,2.46),(1.31,1.51),(.61,.7)],["dorsal","horn","worn"])
    for i in range(6):
        y=2.42+i*2.48
        z=-1.59 if i<3 else -1.34
        m.box(b,"翼鳞",(s*.46,y,z),(1.82-.081*i,2.65,1.08),'plate',ang=(18,0,0))
        if i%2==0:
            m.beam(b,"翼刺",sym(s,(.51,y+.87,z)),sym(s,(.87,y-1.71,z-1.54)),(.67,.86),
                   'worn' if ice else 'horn',stage=2+i//2)
    for r in (-1,1):
        m.box(b,"尺桡骨",(0,9.22,r*.61),(.86,19.84,.93),"bone",ang=(r*1,0,0),rule=REMAINS)
    m.name("翼爪 "+side)
    m.box(b,"腕部",(s*-.21,18.51,-.29),(3.27,3.83,3.61),skin('flank','plate','shade'))
    m.box(b,"腕骨",(s*-.21,18.73,-.37),(2.54,2.88,2.69),"bone",rule=REMAINS)
    for j in (-1,0,1):
        x=-.2+j*.91
        t=1. if j==0 else .82
        m.arc(b,"前掌",sym(s,[(x,18.63,-.67),(x*1.16,19.51,-1.69),(x*1.39,20.51,-2.64)]),
              [(1.17,1.28),(.95,1.04)],['plate','horn'])
        m.arc(b,"钩爪",sym(s,[(x*1.36,20.16,-2.22),(x*1.48,21.16,-3.72*t),(x*1.45,22.66,-4.26*t),(x*1.31,23.64-.14*abs(j),-3.86*t)]),
              [(1.02*t,1.09*t),(.68*t,.8*t),(.38*t,.44*t)],["horn","mid","claw"],rule=BOTH)
    m.arc(b,"拇指爪",sym(s,[(.68,17.72,.04),(1.99,18.52,.91),(3.09,18.76,1.72),(3.57,18.51,2.92)]),
          [(1.4,1.51),(.87,.94),(.42,.49)],["plate","horn","worn"],stage=2)
class Rib:
    def __init__(self,m,s,side,i):
        b1=f"finger{side}{i+1}.1"
        b2="fingerR.2" if side=='R' and i==0 else f"finger{side}{i+1}.2"
        self.b1=b1;self.b2=b2
        self.length=pose(m.kind)[b2][1][1]
        self.end={"fire":[21.95,18.7,16.31,13.9],"ice":[23.3,19.7,17.72,14.55],"lightning":[25.31,18.66,16.31,13.79]}[m.kind][i]
        self.sweep=[4.67,2.07,1.05,.61][i]
        width=[1.53,1.14,.97,.88][i]
        m.name("翼指 "+side+str(i+1))
        m.box(b1,"近节",(0,self.length*.5,.03),(width,self.length+.79,width*1.32),skin("flank","plate","shade"))
        m.box(b1,"近指骨",(0,self.length*.5,.04),(width*.56,self.length+.38,width*.61),"bone",rule=REMAINS)
        m.box(b2,"指关节",(0,.21,.02),(width*.9,1.96,width*1.34),"plate")
        pts=[self.xyz(v) for v in (0.,.53,.83,1.)]
        m.arc(b2,"远节",pts,[(width*.71,width*1.05),(width*.57,width*.83),(width*.38,width*.59)],
              ["dorsal","horn","mid"])
        m.arc(b2,"远指骨",pts,[(width*.41,width*.51),(width*.31,width*.43),(width*.24,width*.32)],"bone",rule=REMAINS)
        q=pts[-1]
        m.arc(b2,"指尖",[q-[0,.44,.31],q+[s*.16,1.21,.92],q+[s*.09,1.93,2.32]],
              [(width*.39,width*.5),(.29,.34)],["mid","worn"],rule=BOTH)
        if i==0:
            for j in range(4):
                m.box(b1,"前缘鳞",(s*.19,1.19+j*4.02,-.87),(1.18,4.41,.94),"plate",ang=(-11,0,0),stage=2)
            for j in range(2):
                m.beam(b2,"翼缘刺",(s*.15,.73+j*5.36,-.39),(s*.51,3.79+j*5.36,-1.77),.72,"mid",stage=3)
    def xyz(self,v):
        return arr([0,v*self.end,np.interp(v,[0,.53,.83,1],[0,.031,.52,1])*self.sweep])
    def pt(self,t):
        if t<=.5:return point(self.b1,[0,t*2*self.length,.1*t*2])
        return point(self.b2,self.xyz(t*2-1))
def sails(m,s,side,ribs):
    wrist=point("arm"+side+"2",[-s*.26,18.88,0])
    elbow=point("arm"+side+"2",[0,.13,0])
    shoulder=point("BodyUpper",[s*3.13,.44,3.3])
    hip=point("BodyLower",[s*2.53,.19,5.41])
    pole=flexmix(elbow,ribs[-1].pt(.66),.43)
    def tendon(i,t):
        if i==4:return weighted((wrist,(1-t)**2),(pole,2*t*(1-t)),(hip,t*t))
        return flexmix(wrist,ribs[i].pt(t),min(1,t*6))
    for i in range(5):
        m.name("翼膜 "+side+str(i+1))
        grid=[]
        rows=12;cols=8
        for j in range(rows+1):
            v=j/rows
            line=[]
            for h in range(cols+1):
                u=h/cols
                if i<4:
                    bow=math.sin(u*math.pi)
                    slack=bow**.76*[.18,.16,.154,.083][i]
                    if m.kind=="ice" and h in (2,4,6):slack-=.039
                    if m.kind=="lightning" and h in (3,6):slack+=.047
                    t=v-slack*v**2.7
                    p=flexmix(tendon(i,t),tendon(i+1,t),u)
                    p=offset(p,[s*bow*math.sin(t*math.pi)*.58,0,0])
                else:
                    bound=flexmix(wrist,elbow,v*2) if v<=.5 else flexmix(elbow,shoulder,(v-.5)*3) if v<=5/6 else flexmix(shoulder,hip,(v-5/6)*6)
                    p=flexmix(tendon(4,v),bound,u)
                line.append(p)
            grid.append(line)
        v,u=np.meshgrid(np.linspace(0,1,rows+1),np.linspace(0,1,cols+1),indexing="ij")
        uv=np.stack((u,v),2).reshape(-1,2)
        tile=("sail"+str(i),[56,54,51,59,36][i],[139,132,122,104,72][i])
        m.atlas.add(tile)
        p=web_patch(m,grid,uv,'white',rev=s>0)
        p.island=tile;p.web_bone='arm'+side+'2'
def wings(m):
    for s,side in SIDES:
        wingarm(m,s,side)
        ribs=[Rib(m,s,side,i) for i in range(4)]
        sails(m,s,side,ribs)
