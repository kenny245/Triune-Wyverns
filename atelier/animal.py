from metal import *
from head import head,senior
from spine import Axial
from limbs import legs
from patagium import wings
from barding import barding
from ossuary import calcified

def stance(k,view="Ground"):
    r=pose(k,view).copy()
    if view=="Ground":
        def delta(b,d):
            a,t,x=r[b]
            r[b]=a,t,tuple(arr(x)+arr(d))
        for s,side in SIDES:
            delta("arm"+side+"1",(22,10*s,-4*s))
            delta("arm"+side+"2",(-20,44*s,27*s))
            delta("finger"+side+"1.1",(3,0,0))
            delta("finger"+side+"2.1",(4,0,0))
        delta('Neck1',(-7,0,0));delta('Neck2',(-17,0,0));delta('Neck3',(6,0,0));delta('Head',(5,0,0))
    return matrices(r)
def build(k,mode='body'):
    m=Beast(k)
    head(m)
    senior(m)
    calcified(m)
    if mode!="head":
        a=Axial(m)
        a.skin()
        a.plates()
        a.crest()
        a.tip()
        a.skeleton()
        legs(m)
        if mode!='torso':wings(m)
        barding(m,a)
    return m
