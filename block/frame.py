"""Articulated, box-built silhouette. Keep all actual gameplay pivots supplied by the host."""
from pieces import *

def spine(m,b,x,y,z,length,width,stage=1,clear=False):
    k=m.kind
    sweep={"fire":1.23,"ice":.94,"lightning":1.66}[k]
    h=length
    offset=.14*h
    m.arc(b,"背棘",[(x,y,z),(x,y-.47*h,z+.42*h*sweep),(x,y-.81*h,z+.87*h*sweep),(x,y-h,z+1.16*h*sweep)],
          [(width*.92,width*1.41),(width*.62,width*.94),(width*.33,width*.57)],
          ["dorsal","horn","worn" if k!='fire' else "mid"],stage=stage,clear=clear)
    if k=="ice" and length>2.5:
        for s,_ in SIDES:
            m.beam(b,"岔棘",(x+s*width*.17,y-.07*h,z+.1),(x+s*width*.91,y-.71*h,z+.82*h),
                   (width*.38,width*.61),"worn",stage=max(3,stage),clear=clear)
def band(m,b,y,z,w,h,l,rule):
    m.name({COLLAR:"颈甲",BARD:"胸甲",TAIL:"尾甲"}[rule],rule)
    m.box(b,"钢片",(0,y,z),(w+.42,h+.38,l),"iron")
    m.box(b,"包边",(0,y,z-l*.43),(w+.53,h+.52,max(.16,l*.16)),"steel")
    for s,side in SIDES:
        m.box(b,"侧护 "+side,(s*(w/2+.23),y-.13,z+.05),(.5,h*.7,l*.97),"iron",ang=(8,0,0))
        m.box(b,"铜铆钉 "+side,(s*(w/2+.51),y-.16,z-.14),(.18,.46,.42),"bolt")
def torso(m):
    k=m.kind
    ice=k=="ice"
    storm=k=="lightning"
    b="BodyUpper"
    m.name("胸廓")
    w=8.22 if not storm else 7.72
    m.box(b,"胸腔",(0,1.39,3.38),(w,7.71,8.47),skin('hide','dorsal','keel','flank'))
    m.box(b,"胸骨",(0,4.09,2.79),(5.62,3.76,7.93),skin('keel','flank','throat'),ang=(6,0,0))
    m.box(b,"腹鳞",(0,5.53,2.96),(3.87,1.23,7.11),'throat',ang=(5,0,0))
    m.box(b,"背鳞",(0,-2.16,3.69),(5.73,1.27,6.84),skin('plate','dorsal','shade'))
    for s,side in SIDES:
        m.box(b,"肩胛 "+side,(s*3.38,.29,2.32),(2.29,5.33,5.75),skin("flank","plate","shade"),ang=(4,0,12*s))
        m.box(b,"肋鳞 "+side,(s*3.71,2.44,3.71),(1.04,3.37,5.87),skin('flank','plate','shade'),ang=(15,0,7*s))
        m.beam(b,"肩棘 "+side,sym(s,(2.35,-1.53,1.81)),sym(s,(3.23,-3.64,6.02)),(1.29,1.43),"plate",stage=3)
    band(m,b,1.49,1.29,w+.51,8.71,2.73,BARD)
    band(m,b,1.45,4.67,w+.31,8.47,2.71,BARD)
    m.name("骨骼 • 肋骨",REMAINS)
    m.box(b,"胸椎",(0,-.21,3.55),(2.15,1.94,9),"bone")
    for s,side in SIDES:
        for j in range(5):
            z=j*1.47
            m.arc(b,"肋骨 "+side,sym(s,[(.36,-.51,z),(2.73,.03,z+.07),(3.21,2.89,z+.43),(2.14,4.31,z+1.08),(.1,4.84,z+1.46)]),
                  [.65,.52,.46,.34],"bone")
    b="BodyLower"
    m.name("腰与髋")
    m.box(b,"腰部",(0,1.34,2.04),(6.69,6.33,6.01),skin("flank","dorsal","throat"))
    m.box(b,"骨盆",(0,1.21,5.32),(7.18,6.19,4.49),skin("hide","plate","keel"))
    m.box(b,"腹部",(0,3.94,2.04),(4.93,1.52,6.09),"throat",ang=(7,0,0))
    for s,side in SIDES:
        m.box(b,"腰甲鳞",(s*3.11,-.09,2.04),(.93,3.11,4.21),"ridge",ang=(9,0,s*11))
    spine(m,b,0,-1.43,1.1,1.93,1.03,2)
    spine(m,b,0,-1.49,4.33,2.61,1.27)
    m.box(b,"髋骨",(0,.06,3.61),(2.49,2.34,7.78),'bone',rule=REMAINS)
    m.box(b,"耻骨",(0,1.64,5.86),(8.16,2.13,2.37),'bone',rule=REMAINS)
    band(m,b,1.26,1.72,7.24,6.59,2.48,BARD)
    for i,(z,y,w,h,l) in enumerate([(-2.09,1.13,6.12,6.49,6.82),(-1.96,-.21,5.02,5.75,6.75),(-2.71,.08,4.47,4.59,7.71)]):
        b="Neck"+str(i+1)
        m.name("颈段 "+str(i+1))
        m.box(b,"颈部",(0,y,z),(w,h,l),skin("flank","plate","keel","shade"))
        m.box(b,"喉甲",(0,y+h*.408,z-.07),(w*.77,h*.29,l+.21),skin("keel","shade","throat"))
        m.box(b,"喉囊",(0,y+h*.541,z+.07),(w*.49,.79,l+.09),'throat',mat="wattle")
        m.box(b,"颈椎",(0,y-.82,z),(w*.391,h*.36,l+.04),"bone",rule=REMAINS)
        for s,_ in SIDES:
            for j in range(2):
                h1=y-h*.23+.18*j
                z1=z-l*.281+j*l*.43
                m.box(b,"肩颈盾鳞",(s*w*.468,h1,z1),(.96,.46*h,l*.46),skin("scute","dorsal","shade"),ang=(16,5*s,12*s))
                m.box(b,"颈侧硬鳞",(s*w*.493,y+h*.102,z1+.56),(.58,1.18,2.67),'flank',ang=(14,6*s,6*s),stage=2)
                if not j:
                    m.beam(b,"颈侧亮鳞",sym(s,(w*.532,y+h*.11,z1-.32)),sym(s,(w*.551,y+h*.09,z1+1.67)),(.18,.25),
                           "amber" if not ice else "mottled",stage=3)
            q=(w*.44,y-h*.25,z-.81)
            m.arc(b,"颈侧棘",sym(s,[q,(w*.595,y-h*.33,z+.52),(w*.742,y-h*.415,z+2.84)]),
                  [(.96,1.17),(.51,.67)],["dorsal","worn" if ice else 'horn'],stage=2)
        for j in range(2):
            z1=z-l*.27+j*l*.45
            L=(3.22,3.58,2.93)[i]-(.61 if j else 0.)
            spine(m,b,0,y-h*.43,z1,L,1.16-.063*i,1+j,clear=(i<2 or j==1))
        if i>=1:
            m.arc(b,"颏下棘",[(0,y+h*.43,z-.86),(0,y+h*.648,z-.18),(0,y+h*.81,z+1.23)],
                  [.88,.43],["plate","worn" if ice else "horn"],stage=3)
        band(m,b,y+.12,z+.18,w+.29,h+.29,l*.53,COLLAR)
def tail(m):
    storm=m.kind=='lightning';ice=m.kind=='ice'
    for i,(l,r0,r1,y) in enumerate([(5.8,5.55,4.73,.37),(7.7,4.47,3.65,.18),(8.6,3.51,2.86,.12),
                                    (7.6,2.64,2.14,.12),(7.5,1.95,1.54,.11)]):
        b="Tail"+str(i+1)
        m.name("尾节 "+str(i+1))
        m.box(b,"尾根",(0,y,l*.22),(r0,r0*.946,l*.61+1.23),skin("flank","plate","keel"))
        m.box(b,"尾节",(0,y,l*.751),(r1,r1*.99,l*.624+.79),skin("hide","dorsal","keel"))
        for j in (0,1):
            z=l*(.13+j*.5)
            w=r0 if not j else r1
            spine(m,b,0,y-w*.41,z,2.39-.27*i-.13*j,.98-i*.095,stage=1+(i+j)%2)
            for s,_ in SIDES:
                m.box(b,"侧尾鳞",(s*w*.452,y-w*.11,z+.82),(.426,w*.5,l*.43),"flank" if j else "plate",
                      ang=(6,4*s,0),stage=1+j)
        if storm and i>1:
            for s,_ in SIDES:
                m.beam(b,"尾缘刃",sym(s,(r1*.29,y,l*.37)),sym(s,(r1*.84,y-.41,l*.94)),(.51,.68),"mid",stage=2)
        band(m,b,y,l*.29,r0+.03,r0*.91,l*.31,TAIL)
        m.name("骨骼 • 尾",REMAINS)
        m.box(b,"尾椎",(0,y-.27,l*.5),(r0*.36,r0*.34,l+.81),"bone")
        for j in range(2):
            m.box(b,"椎体",(0,y-.21,l*(.16+.5*j)),(r0*.55,r0*.53,1.32),"bleach")
    b="Club"
    m.name("尾尖")
    m.arc(b,"尾锋",[(0,.4,-.37),(0,.1,3.29),(0,-.46,6.42),(0,-1.28,9.75),(0,-1.96,11.58)],
          [1.52,1.19,.78,.41],["flank","plate","horn","worn"])
    for s,_ in SIDES:
        if ice:
            for j in range(3):
                m.arc(b,"冰尾羽",sym(s,[(.08,.42,j*.96),(.94+j*.34,-.42+j*.35,2.11+j*1.26),(2.98,.31+(j-1)*1.76,6.81+j*1.5)]),
                      [(.83,.81),(.51,.67)],['horn','tip'],stage=1+j%2)
        elif storm:
            m.arc(b,"尾叉",sym(s,[(.19,.46,.64),(1.87,.04,3.08),(2.23,-.54,5.72),(2.79,-.23,7.88),(2.25,-1.13,11.77)]),
                  [(1.24,1.),1.03,.76,.39],['plate','horn','mid','tip'])
        else:
            for j in (-1,1):
                m.arc(b,"尾钩",sym(s,[(.1,.31,1.71),(.81,.21+j*1.03,4.32),(1.08,.16+j*1.94,6.08),(.87,.21+j*2.43,8.79)]),
                      [(1.03,1.16),(.83,.92),(.42,.61)],["dorsal","horn","worn"])
    m.box(b,"尾骨",(0,.17,3.62),(1.16,1.12,8.41),"bone",ang=(6,0,0),rule=REMAINS)
def hindlimbs(m):
    for s,side in SIDES:
        b="Thigh"+side
        m.name("后腿 "+side)
        m.box(b,"股部",(s*.14,1.68,.01),(4.24,6.73,5.57),skin("hide","plate","shade"),ang=(-11,0,-3*s))
        m.box(b,"膝关节",(s*.22,4.09,-.82),(3.56,3.41,4.27),skin("flank","shade","plate"),ang=(9,0,0))
        m.box(b,"髋鳞",(s*1.98,1.18,.34),(1.02,4.48,4.53),skin('flank','dorsal','shade'),ang=(17,0,-5*s))
        m.box(b,"胫部",(0,4.63,1.19),(3.13,3.13,4.14),skin("flank","ridge","shade"),ang=(9,0,0))
        for j in range(2):
            m.box(b,"护膝鳞",(s*.29,2.87+j*1.38,-2.61),(2.94,1.68,1.12),'plate',ang=(12,0,0))
            m.beam(b,"膝棘",sym(s,(1.86,.46+j*1.37,1.18)),sym(s,(2.93,.01+j*1.39,3.84)),(.68,.89),"horn",stage=j+2)
        m.arc(b,"腿骨",sym(s,[(-.45,-.54,0),(.23,4.49,-1.14),(.04,4.33,2.88)]),[1.47,1.19],"bone",rule=REMAINS)
        b="Leg"+side
        m.box(b,"跗跖",(0,2.84,.91),(2.44,6.41,2.74),skin("flank","plate","shade"))
        m.box(b,"后踵",(0,.61,1.19),(2.88,2.19,3.38),"hide",ang=(8,0,0))
        m.box(b,"足掌",(0,5.73,.47),(3.23,1.89,2.82),"plate",ang=(21,0,0))
        for j in range(3):
            m.box(b,"胫甲",(0,2.11+1.17*j,-.34),(2.28,1.26,.78),'plate',ang=(16,0,0))
        m.arc(b,"后距",[(0,4.46,1.34),(0,5.26,2.81),(0,6.63,3.48)],[.87,.45],['horn','worn'])
        m.box(b,"跖骨",(0,2.84,.86),(1.23,6.59,1.29),"bone",rule=REMAINS)
        for i in range(1,4):
            b=f"Toe{side}{i}"
            m.name("爪趾 "+side+str(i))
            m.box(b,"趾节",(0,.19,-1.02),(1.26,1.65,4.08),skin('coal','plate','horn'))
            m.box(b,"指骨",(0,.23,-.93),(.76,.85,3.86),"bone",rule=REMAINS)
            l=2.46 if i==2 else 2.01
            m.arc(b+".1","趾爪",[(0,.17,.39),(0,.14,-.91),(0,.39,-l*.77),(0,1.01,-l)],
                  [(1.12,1.19),(.75,.78),(.41,.48)],["basehorn","mid","claw"],rule=BOTH)
