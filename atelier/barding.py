"""Optional, fitted dragon barding. Only surfaces with the corresponding equipped slot are drawn."""
from metal import *
from dermis import shield,cord
from fossil import shape,style

# ItemDragonArmor.DragonArmorType in production ordinal order.
FINISH=["c7c9c7","edb64f","5ad4dc","dce8f6","ac473e","5685b8","bd7854","805aa5"]
def plate(axial,z,length,rule,breadth=1.12):
    m=axial.m
    k=m.kind
    y,w,h=axial.center(z)
    m.name({COLLAR:"Barding • gorget",BARD:"Barding • cuirass",TAIL:"Barding • crupper"}[rule],rule)
    # The forward and rear lips of the steel lamina nest over a darker lining.
    angles=np.linspace(-np.pi,np.pi,21)
    f=np.array([0,.04,.115,.29,.72,.88,.964,1])
    t,a=np.meshgrid(f,angles,indexing='ij')
    zv=z+length*(t-.5)+length*.175*np.cos(4.0*a)
    r=np.array([.99,1.015,1.038,1.005,1,1.05,1.035,.984])[:,None]*breadth
    if rule==COLLAR:
        # The saddle channel is flush at the top. No change to the in-game seat.
        r=r*(1-.114*np.exp(-(a/.42)**2)*smooth((z+17.7)/2.9))
    p=axial.surface(zv,a,r)
    mm=rect_grid(len(f),len(angles))
    uv=UV('metal',np.stack([a/(2*np.pi)+.5,t],2).reshape(-1,2))
    g=np.repeat(np.array([.37,.76,1.12,.76,.65,.99,.67,.38]),len(angles))
    c=paint(k,"steel",len(g))*g[:,None,None]
    shell=m.make("BodyUpper",p.reshape(-1,3),mm,uv,c,mat="metal")
    axial.bind(shell)
    for i in (1,5):
        p0=p[i]
        radius=.044+min(w,4)*.018
        trim=hull(m,"BodyUpper",p0,[radius,radius],"etch","metal",sides=5,ref=(0,0,1),cap=False)
        axial.bind(trim)
    if rule in (COLLAR,BARD):
        for s,_ in SIDES:
            theta=s*1.28
            base=axial.surface(z,theta,breadth*1.026)
            n=[s*.958,-.285,0]
            p=shield(m,"BodyUpper",base,n,[0,0,1],length*.69,.65+.12*w,.19+.034*w,
                "steel","silver",sz=8,sharp=.35)
            p.mat="metal"
            axial.bind(p,z)
            c=base+arr(n)*(.18+.031*w)
            stud=hull(m,"BodyUpper",[c-arr(n)*.13,c,c+arr(n)*.19],[.24,.23,.12],"brass","metal",sides=6)
            axial.bind(stud,z)

def barding(m,axial):
    k=m.kind
    m.name("Barding • chamfron",HELM)
    # Chamfron fitted along the nasal bridge. The eye opening stays clear even while the jaws move.
    path=shape(k,[(0,-1.58,-8.89),(0,-1.73,-7.75),(0,-2.15,-6.25),(0,-2.77,-4.65),
              (0,-3.17,-3.61),(0,-3.47,-2.13),(0,-3.28,-1.31)])
    plate1=hull(m,"Head",path,[(.55,.29),(.94,.31),(1.28,.45),(1.62,.47),(1.96,.54),(1.86,.51),(1.46,.34)],
             "steel","metal",sides=10,rough=.015,exponent=.72,tint=lambda c,t,a,p:c*(.73+.099*np.cos(a*5))[:,None,None])
    trim=hull(m,"Head",path-[0,.43,0],[.084,.093,.17,.14,.06],"brass","metal",sides=6)
    for s,_ in SIDES:
        def mirror(p):return shape(k,p)*[s,1,1]
        hull(m,"Head",mirror([(.59,-1.76,-8.74),(1.13,-1.92,-6.58),(1.69,-2.63,-4.84),(2.16,-2.94,-3.7),(1.68,-3.33,-1.59)]),
             [.071,.086,.12,.14,.115],"etch","metal",sides=6)
        top=mirror([(1.26,-1.49,-6.79),(1.91,-1.86,-5.71),(2.62,-2.11,-4.7),(3.22,-2.32,-3.46),(3.48,-2.26,-2.41)])
        hull(m,"Head",top,[(.43,.38),(.56,.41),(.71,.37),(.64,.45),(.39,.32)],"steel","metal",sides=7,rows=8)
        hull(m,"Head",top+[s*.29,-.23,0],[.09,.14,.11],"brass","metal",sides=5,rows=7)
        p=mirror([(2.46,.06,-4.32),(3.31,-.12,-3.05),(3.68,.14,-2.09),(3.54,.73,-1.08)])
        hull(m,"Head",p,[(.18,.22),(.32,.62),(.39,.89),(.28,.41)],"steel","metal",sides=8)
        hull(m,"Head",p+[s*.27,.23,0],[.073,.12,.115],"etch","metal",sides=5)
        p=mirror([(3.09,-1.93,-3.03),(3.48,-1.19,-2.85),(3.63,-.01,-2.3)])
        hull(m,"Head",p,[(.29,.44),(.19,.35),(.29,.41)],"strap","sinew",sides=7)
    for z in (-19.1,-16.61,-14.23,-11.68):plate(axial,z,2.01,COLLAR,1.14)
    for z in (-8.85,-6.22,-3.61,-1.21):plate(axial,z,2.24,BARD,1.094)
    for z in (5.4,8.61,11.5,15.14,21.21,27.54,35.49,40.52):plate(axial,z,2.3,TAIL,1.16)
    m.name("Barding • withers",BARD)
    for s,side in SIDES:
        b="arm"+side+"1"
        for j in range(3):
            y=.04+j*1.47
            p=shield(m,b,[s*(2.24-.13*j),y,-.92],[s*.96,-.02,-.22],[.01,1,.52],1.94,1.83-j*.17,.84,
                   "steel","silver",sz=9)
            p.mat="metal"
            hull(m,b,[[s*(2.73-.13*j),y+.08,-.96],[s*(3.09-.13*j),y+.08,-.96]],[.24,.14],"brass","metal",sides=7)
