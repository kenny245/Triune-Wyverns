"""Assemble the Minecraft-style assets with editable box primitives and individual membrane surfaces."""
from pieces import *
from cranium import anatomy
from frame import torso,tail,hindlimbs
from flight import wings
def build(k,head=False):
    m=Blocks(k)
    anatomy(m)
    if not head:
        torso(m)
        tail(m)
        hindlimbs(m)
        wings(m)
    m.finish()
    return m

if __name__=="__main__":
    from pack import write
    import pack,scope
    pack.RES=DATA
    scope.TEX=DATA/"textures/entity"
    head="--head" in sys.argv
    for k in (sys.argv[1:] if len(sys.argv)>1 else KINDS):
        if k not in KINDS:continue
        m=build(k,head)
        m.save_pix()
        if not head:write(m)
        scope.draw(m,WORK/("block_"+k+".png"),w=1110,h=660,cam=(.9,-.23,-.87),head=head,state=stance(k),exp=1.23)
