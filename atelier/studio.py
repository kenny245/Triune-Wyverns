"""Original display gestures for the offline model inspector. Gameplay always uses I&F's client animator."""
from metal import *
from animal import stance
from pack import compiled

def posture(k,mode='rest',phase=0):
    a=stance(k,'Ground')
    r=pose(k)
    out={}
    for b,(parent,p,rot0) in r.items():
        local=np.linalg.inv(a[parent])@a[b] if parent else a[b].copy()
        change=np.zeros(3)
        cyclic=math.sin(phase*2*math.pi)
        pulse=(1-math.cos(phase*2*math.pi))*.5
        side=1 if 'L' in b else -1
        if mode in ('glide','wings'):
            # Dynamics for the original portfolio pose. Three leading-bone arcs, then finger lag.
            flap=cyclic if mode=='wings' else -.2
            rise=math.cos(phase*2*math.pi) if mode=='wings' else .25
            aim=None
            if b=='BodyUpper':
                aim=(6.5+flap*2.7,0.,0.)
                local[1,3]=-2-3.*rise
            if b=='Neck1':aim=(-6.+flap*1.,.4,0.)
            if b=='Neck2':aim=(-8.5,-2.5,0)
            if b=='Neck3':aim=(1,3.45,-2.)
            if b=='Head':aim=(18.5+2.2*rise,-.5,1.2)
            if b=='Jaw':change[0]=6.6+3.*pulse
            if b.startswith('arm') and b.endswith("1"):aim=(10.46+5.4*rise,side*(1.45+5.*flap),-side*(117.1+43.5*flap))
            if b.startswith('arm') and b.endswith("2"):aim=(-49.+rise*5.,side*(-4.1*rise),side*(7.3+rise*12.6))
            if b.startswith("finger") and b.endswith(".1"):
                idx=int(b[-3])-1
                aim=([32.7,64.9,98.4,131.8][idx]+rise*4.,side*(flap*3.9-rise*6.2),side*rise*(11.4-idx))
            if b.startswith("finger") and b.endswith(".2"):aim=(9.+rise*4.3,side*rise*9.,side*5.22*rise)
            if b.startswith("Thigh"):aim=(54.+2.*rise,-side*5.2,side*5.7)
            if b.startswith("Leg"):aim=(13.,side*9.,-side*5.)
            if b.startswith("Toe"):aim=(64. if "." not in b else 26.,0.,0.)
            if b in ['Tail1','Tail2','Tail3','Tail4','Tail5','Club']:
                it=['Tail1','Tail2','Tail3','Tail4','Tail5','Club'].index(b)
                aim=([-7,-6,3,7,4,-5][it]+2.*rise,math.sin(it*.81+.28)*10.,0.)
            if aim is not None:local[:3,:3]=rot(aim)
        elif mode in ('display','breathe','bellow','snarl','portrait','bones'):
            roaring=mode in ("bellow","snarl")
            f=1. if mode=='snarl' else smooth(pulse*1.17) if roaring else 0.
            view=1. if mode in ("portrait","display") else 0.
            if b=='Neck1':change=arr([-6*f-4*view-1.3*pulse,1.9*cyclic,0])
            elif b=='Neck2':change=arr([-9*f-3*view-.57*cyclic,1.93*cyclic+.4*view,0])
            elif b=='Neck3':change=arr([4*f-1.41*pulse,-3*view+1.48*cyclic,1.68*cyclic])
            elif b=='Head':change=arr([-8*f+3.1*view+2.1*cyclic,1.49*cyclic-4.*view,2.18*cyclic])
            elif b=='Jaw':change[0]=56.*f+2.8*pulse+5.3*view+(27 if mode=='bones' else 0)
            elif b.startswith("arm") and b.endswith("1"):
                change=arr([-4.1*view-7.*f,side*(-3.*view-3.5*f),-side*(3.*view+6*f)])
            elif b.startswith("finger") and b.endswith(".1"):
                change[0]=1.47*cyclic-.64*view
            elif b in ['Tail1','Tail2','Tail3','Tail4','Tail5','Club']:
                it=['Tail1','Tail2','Tail3','Tail4','Tail5','Club'].index(b)
                change[1]=math.sin(it*.97+phase*2*math.pi)*2.77 + (view+f)*[0,6,10,11,10,2][it]
        local[:3,:3]=local[:3,:3]@rot(change)
        out[b]=out[parent]@local if parent else local
    return out

def headspace(state):
    t=np.linalg.inv(state['Head'])
    return {b:t@mat for b,mat in state.items()}

def posed_part(p,state):
    xyz,n=p.deformed(state)
    if p.flex:n=normals(xyz,tri(p.faces))
    bad=np.linalg.norm(n,axis=1)<.1
    n[bad]=[0,-1,0]
    return xyz,n
