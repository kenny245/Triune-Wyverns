"""Additional periorbital bone, cranial sutures and dental alveoli exposed after decay."""
from metal import *
from fossil import get,shape
from dermis import Surface,shield,tusk
H="Head"
J="Jaw"
def calcified(m):
    k=m.kind
    surf=Surface(*get(k)[2][:2])
    m.name("Trophy • temporal buttress",REMAINS)
    oldrng=m.rng
    m.rng=np.random.default_rng(993)
    def ridge(xyz,width,c= ("bone","bone","ivory"),rows=None,ref=(1,0,0),sides=7):
        return hull(m,H,shape(k,xyz),width,c,"bone",sides=sides,rows=rows,rough=.066,flute=.055,ref=ref)
    for s in (-1,1):
        def side(points):return np.array(points)*[s,1,1]
        m.name("Trophy • temporal buttress",REMAINS)
        ridge(side([(1.33,-1.16,-6.58),(1.78,-1.49,-5.71),(2.46,-1.97,-4.53),(2.94,-2.41,-3.37),
                    (3.15,-2.58,-2.04),(3.61,-2.54,-.84),(3.98,-2.9,.43)]),
              [(.14,.21),(.32,.34),(.47,.39),(.51,.53),(.6,.51),(.32,.35),.018],rows=11,sides=8)
        ridge(side([(1.96,.11,-5.75),(2.49,.23,-4.76),(3.03,.13,-3.64),(3.51,.06,-2.75),(3.59,.01,-1.04)]),
              [(.19,.13),(.32,.2),(.43,.32),(.34,.42),.034],rows=8)
        ridge(side([(2.76,-.18,-3.59),(3.25,-.82,-3.1),(3.37,-1.46,-2.98),(3.15,-2.35,-2.86)]),
              [.23,.31,.36,.4],rows=6)
        ridge(side([(2.54,.72,-2.99),(3.28,1.01,-2.23),(3.68,.94,-1.31),(4.27,.62,-.04)]),
              [(.57,.41),(.48,.56),(.31,.42),.024],rows=7)
        ridge(side([(1.47,-1.45,-2.38),(1.75,-2.63,-1.56),(2.34,-3.23,-.63),(2.62,-3.68,.29)]),
              [(.74,.85),(.79,.7),(.46,.61),.035],rows=7)
        for j in range(4):
            shield(m,H,shape(k,[s*(1.17+.053*j),-2.22,-5.12+j*.98]),
                [s*.25,-1,-.19],[s*.17,-.33,1],.96,.57,.31+.046*j,"bone","ivory",surf,sz=8,sharp=.31)
        m.name("Trophy • nasal bridge",REMAINS)
        ridge(side([(.82,-.37,-10.32),(1.06,-1.06,-9.86),(1.01,-1.36,-9.32),(.83,-1.39,-8.41),
                    (.94,-1.31,-7.19),(1.21,-1.68,-5.76),(1.54,-2.03,-4.93)]),
              [(.24,.16),.21,.29,.25,.26,.34,.27],rows=13)
        ridge(side([(1.17,.23,-9.47),(1.77,.15,-9.04),(1.78,-.44,-8.48),(1.61,-1.02,-8.32),(1.14,-1.3,-8.16)]),
              [.23,.19,.17,.19,.28],rows=7)
        # The socket bulbs follow the same dental arcade as the living animal. They wrap
        # a stained root rather than leaving a visible gap between enamel and exposed bone.
        m.name("Trophy • alveoli",REMAINS)
        for j,(x,z,y) in enumerate([(.47,-10.19,.83),(1.12,-9.8,.71),(1.54,-9.36,.6),(1.63,-8.84,.59),
                  (1.58,-8.25,.54),(1.63,-7.68,.49),(1.68,-7.04,.57),(1.84,-6.42,.43),
                  (2.06,-5.76,.48),(2.23,-5.08,.46),(2.4,-4.41,.54)]):
            w=.236 if j%3!=1 else .285
            ridge(side([(x-.11,y-.41,z+.11),(x,y-.16,z),(x,y+.18,z-.02)]),[w*1.22,w,w*.75],
                  ("bone","bone","root"),sides=6)
        m.name("Trophy • angular",REMAINS)
        ridge(side([(1.52,1.95,-8.21),(1.76,1.95,-6.81),(2.03,1.82,-5.17),(2.32,1.98,-4.31),
                  (2.31,2.46,-3.37),(2.64,2.63,-2.26),(2.96,2.33,-1.09)]),
              [.29,.33,.28,.29,.35,.51,.026],rows=11).rebase(k,J)
        ridge(side([(2.07,1.62,-4.65),(2.14,1.44,-3.84),(2.32,.96,-2.79),(2.39,1.03,-1.72)]),
              [.26,.3,.47,.39],rows=7).rebase(k,J)
        for j in range(3):
            ridge(side([(.96+.24*j,2.05,-9.29+j*.71),(1.17+.21*j,2.49,-9.14+j*.72),
                         (1.21+.26*j,2.91-j*.12,-8.81+j*.72)]),[.239,.16,.016],sides=5).rebase(k,J)
    m.name("Trophy • sagittal crest",REMAINS)
    for j in range(3):
        z=-6.58+1.69*j
        y=-1.49-j*.43
        ridge([[0,y+.44,z],[0,y-.23,z+.19],[-.05,y-.61-j*.17,z+.81],[.04,y-.76-.34*j,z+1.08+j*.27]],
            [(.64,.78),(.48,.64),(.32,.48),.024],rows=6)
    if k=="lightning":
        ridge([[0,-.44,-9.77],[0,-.81,-10.29],[0,-.51,-10.86],[0,.41,-11.11],[0,.91,-11.19]],
              [(.66,.67),.53,.39,.26,.051],("bone","root","horn","tip"),rows=10)
    elif k=="ice":
        ridge([[0,-1.12,-7.55],[0,-1.78,-7.48],[0,-2.44,-7.02],[0,-3.12,-6.98]],
              [(.49,.74),.41,.33,.027],("bone","horn","ivory"),rows=9)
    # Deep sockets retain a muted mineral stain. The dorsal ridges bleach first.
    for p in m.parts:
        if p.name in ("Skull","Dentary"):
            x,y,z=(apply(np.linalg.inv(m.rest[H]),p.deformed(m.rest)[0])).T
            deep=.39*smooth((2.1-np.abs(x))/.83)*np.exp(-((z+4.7)/3.26)**2)
            d=.18*np.cos(z*4.35+x*2.81)*np.sin(y*5.8+z*1.29)+.048*np.sin(z*11.1+.54*x)
            p.rgb*=np.clip(.94+d-deep,.36,1.19)[:,None,None]
    m.rng=oldrng
