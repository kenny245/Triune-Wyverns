"""Haunch, stifle, hock, flexor tendons and raptorial digits."""
from metal import *
from dermis import *

def legs(m):
    k=m.kind
    for s,side in SIDES:
        def pt(*p):return arr(p)*[s,1,1]
        b="Thigh"+side
        lower="Leg"+side
        m.name("Haunch • "+side)
        # Heel is behind the knee. The toe joints have their own original rotations.
        def haunch(c,t,a,p):
            return c*(.84+.11*np.cos(a*.2+t*2.51)+.16*np.cos(a*3+t*1.37))[:,None,None]
        hull(m,b,pt((-.89,-1.81,.13),(-.39,-.67,.19),(.12,.91,-.12),(.36,2.69,-.36),(.23,4.29,-.57),
                    (.02,5.78,-.67),(-.22,6.12,-.64)),
             [(1.44,1.94),(2.08,2.58),(2.64,3.12),(2.37,2.94),(2.06,2.43),(1.41,1.74),(.91,.98)],
             ("armor","skin","skin","flank","armor"),"skin",sides=15,rows=15,rough=.037,tint=haunch)
        # The long anterior muscle is visibly separated from the posterior flexor.
        hull(m,b,pt((.18,-.76,-1.32),(.68,.76,-1.89),(.93,2.58,-1.96),(.72,4.27,-2.13),(.23,5.26,-1.97)),
             [(1.19,.78),(1.5,1.29),(1.57,1.31),(1.34,.94),(.89,.48)],("flank","skin","flank"),"skin",sides=9,rows=9)
        hull(m,b,pt((.07,2.58,.19),(.19,4.28,.34),(.13,4.92,1.56),(-.08,4.71,2.48),(-.13,4.26,3.4)),
             [(1.91,2.13),(1.87,1.91),(1.66,1.69),(1.51,1.54),(.79,.68)],
             ("skin","flank","flank","armor"),"skin",sides=11,rows=9)
        cord(m,b,pt((1.04,-.19,1.81),(1.78,1.47,1.84),(1.77,2.89,1.91),(1.49,4.38,2.19),(.57,4.74,2.58)),
             [.47,.76,.66,.45,.22],("armor","skin","flank"),sides=8)
        for j in range(4):
            cen=[s*(2.11+.42*math.sin(.97*j)),.12+j*.99,-.48+j*.15]
            shield(m,b,cen,[s,.03,-.26],[s*.11,.6,1],1.24-.03*j,.84-.054*j,.54,"flank","armor",sz=8)
            if j<2:
                prong(m,b,pt((1.62,.33+j*1.17,1.12),(2.21,.31+j*1.19,1.86),(2.63,.19+j*1.19,2.72),
                             (2.66,-.04+j*1.19,3.75)),[(.54,.7),(.48,.59),.36,.013],("armor","horn","tip" if k=="ice" else "horn"),
                             sides=7,stage=2+j)
        m.name("Stifle • "+side)
        for j in range(4):
            z=[-3.07,-3.05,-2.76,-2.38][j]
            shield(m,b,[s*.43,2.14+j*.93,z],[0,.19,-1],[0,1,.41],.94,1.18-j*.069,.51,"flank","armor",sz=9)
        m.name("Bones • femur "+side,REMAINS)
        hull(m,b,pt((-.55,-.6,.45),(.01,1.08,-.57),(.18,3.27,-1.04),(.18,4.62,-1.27)),
             [1.06,.76,.67,1.02],"bone","bone",sides=7)
        hull(m,b,pt((.11,4.58,-1.33),(.05,4.96,-.91),(.04,4.55,1.99),(.05,4.32,2.69)),
             [.81,.58,.62,.79],"bone","bone",sides=7)
        b=lower
        m.name("Hock • "+side)
        hull(m,b,pt((-.19,-.93,.09),(.06,.23,.72),(.03,1.41,.97),(.02,2.98,.98),
                    (0,4.71,.82),(0,5.92,.66),(0,6.22,.5)),
             [(1.41,1.71),(1.59,1.98),(1.48,1.68),(1.13,1.21),(1.11,1.19),(1.36,1.43),(1.52,1.36)],
             ("flank","armor","flank","armor"),"skin",sides=11,rows=13)
        cord(m,b,pt((.19,.42,2.31),(.29,1.24,2.42),(.24,2.44,2.18),(.24,4.42,1.87),(.11,5.54,1.65)),
             [.61,.54,.42,.34,.41],("armor","flank","skin"),sides=7)
        for j in range(5):
            y=1.53+j*.87
            z=[-.46,-.27,-.19,-.31,-.6][j]
            shield(m,b,[0,y,z],[0,.02,-1],[0,1,-.24],.93,1.1,.4,"flank","armor",sz=8)
        tusk(m,b,pt((0,.01,1.71),(.16,.54,2.89),(.22,.43,3.68),(.19,.03,4.29)),
             [.69,.59,.32,.032],rings=8,sides=7,stage=2)
        m.name("Hind talon • "+side)
        hull(m,b,pt((.08,4.16,1.04),(.42,4.9,1.99),(.53,5.52,2.54)),
             [.88,.71,.48],("flank","armor"),"scales",sides=8)
        tusk(m,b,pt((.53,5.03,2.17),(.55,5.47,2.94),(.53,6.22,3.43),(.39,6.85,3.49),(.21,7.36,3.24)),
             [.57,.48,.31,.19,.016],rings=8,sides=8)
        m.name("Bones • shank "+side,REMAINS)
        hull(m,b,pt((0,-.38,.68),(0,.36,.84),(0,2.93,.97),(0,5.39,.8),(0,6.31,.42)),[.97,.81,.51,.56,.96],
             "bone","bone",sides=7)
        for digit in range(1,4):
            b=f"Toe{side}{digit}"
            m.name("Digit "+side+str(digit))
            d=digit-2
            hull(m,b,pt((0,.19,1.26),(.03*d,.23,.33),(.034*d,.33,-.64),(.04*d,.38,-1.67),(.04*d,.41,-2.43),(.074*d,.42,-3.19)),
                 [(.56,.71),(.92,.97),(.84,.9),(.69,.79),(.72,.81),(.53,.57)],
                 ("flank","armor","flank","armor"),"scales",sides=9,rows=9)
            for j in range(3):
                z=-.49-j*.89
                shield(m,b,[0,-.39+j*.087,z],[0,-1,0],[0,.11,-1],.76,.65,.31,'flank','armor',sz=7)
            hull(m,b,pt((0,.09,.99),(0,.18,-1.23),(0,.23,-2.61)),[.59,.44,.49],"bone","bone",sides=6,rule=REMAINS)
            b+=".1"
            m.name("Claw "+side+str(digit),BOTH)
            L=2.47 if digit==2 else 2.13
            tusk(m,b,pt((0,.21,.27),(.08*d,.18,-.47),(.13*d,.17,-L*.52),(.17*d,.42,-L*.83),(.21*d,.92,-L)),
                 [(.54,.67),(.56,.66),(.39,.49),(.23,.27),.028],
                 base="armor",body="horn",tip="tip",sides=9,rings=9,ridge=.044)
