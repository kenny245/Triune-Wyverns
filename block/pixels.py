"""Pixel-painted Minecraft palette. Each atlas has the same islands for its 4 native dyes."""
from pathlib import Path
import math,random,hashlib
import numpy as np
from PIL import Image,ImageDraw
HERE=Path(__file__).resolve().parent
DATA=HERE/'resources/assets/triunewyverns'
SCALE=4
NAMES={
 "fire":("赤焰","苍苔","古铜","烟灰"),"ice":("冰蓝","霜白","蓝宝石","秘银"),"lightning":("靛雷","紫晶","赤铜","曜黑")
}
SPECTRUM={
"fire":[
"1d171b 35262a 57282a 86382c ba5733 d59f70 453233 ad805a 421820 843127 e18a3b ffcd63",
"151c20 273631 284537 486a44 7b9d56 d6bd79 3e3531 b29863 232b21 5a6630 d99b3e ffd780",
"251d22 503431 663f2e a4683c d5964f e0b77a 49312d b48353 412129 a3572c e99448 ffe596",
"171822 31323b 3c3a44 635e62 958a80 d4af8a 3f3034 b49476 35202b 73413b e08044 ffd186"],
"ice":[
"122334 23384a 314d68 59839e 9ac5d6 cbd9d7 4e6679 ccc7b0 203b58 447995 a9dae1 8bf4ff",
"343b4b 677b90 8095ab b7c6c8 e0e8e1 f5ebcc 738694 e6ddbd 455d78 8bb0c6 c1e7ec 63ffff",
"131932 213055 293f6c 4268a0 6d9eda b6cfe1 2f4966 b7c6c4 142b57 345f9a 63b6d7 7bffff",
"202332 373c55 53596c 848a9e b6bfd1 e2dedc 51576f d6d6cf 333952 677091 adb8db 91f1fb"],
"lightning":[
"101321 232339 29304a 404b63 716e90 b7a17b 3b3545 c19c61 191931 39385b b18c52 ffde7b",
"211328 38223d 4d2c4f 754672 ac7595 caa592 493145 c39e70 321933 633457 a37b61 ffec9a",
"211720 442931 6c3d32 9f6040 de8d57 d3ae7c 4c3231 c0945c 3a2027 784332 d48d43 ffe98a",
"0e1018 1e1c29 262532 373543 615b68 a0917b 322d34 b99961 15131e 2d283e 87694c ffd569"]
}
def rgb(h):return tuple(bytes.fromhex(h))
def mix(a,b,t):return tuple(min(255,max(0,round(x*(1-t)+y*t))) for x,y in zip(a,b))
def mult(a,t):return tuple(min(255,max(0,round(x*t))) for x in a)
def seed(name):return int(hashlib.md5(name.encode('utf8')).hexdigest()[:8],16)
def palette(k,v):
    soot,coal,shade,hide,glint,throat,horn,tip,web,membrane,edge,eye=map(rgb,SPECTRUM[k][v].split())
    white=rgb('fff6d7')
    return dict(soot=soot,coal=coal,shade=shade,hide=hide,flank=mix(shade,hide,.66),glint=glint,throat=throat,
        keel=mix(throat,hide,.45),horn=horn,tip=tip,web=web,membrane=membrane,edge=edge,eye=eye,
        dorsal=mix(coal,shade,.34),plate=mix(coal,hide,.26),mottled=mix(glint,hide,.42),ridge=mix(hide,glint,.21),
        nose=mix(soot,hide,.48),scute=mix(coal,hide,.49),muzzle=mix(hide,shade,.31),
        amber=mix(edge,glint,.62),strike=mix(eye,edge,.37),
        lip=mix(coal,shade,.57),socket=rgb("140e13"),black=rgb("0d0b0c"),catch=white,ring=mix(eye,edge,.36),
        basehorn=mix(soot,horn,.33),mid=mix(horn,tip,.27),worn=mix(horn,tip,.67),
        enamel=rgb("ccae80"),root=rgb("956e51"),claw=rgb("98806a") if k!="ice" else rgb("aed4da"),
        tongue=rgb('9d5354'),mouth=rgb('401d26'),gum=rgb('60212a'),bone=rgb('cdb488'),bleach=rgb('eacfa2'),
        scar=mix(throat,hide,.5),crack=mix(edge,hide,.56),crown=mix(coal,tip,.28),
        iron=rgb("b9b7b1"),steel=rgb("e5e3d9"),strap=rgb('4d3429'),bolt=rgb("bf9042"),
        eyelid=mix(coal,hide,.28),brass=rgb('976c3b'),white=white)
def pattern(key,p,rng,k):
    name,w,h=key
    if name.startswith('sail'):return wing(k,p,w,h,int(name[-1]))
    c=p[name]
    a=Image.new("RGBA",(w,h),(*c,255))
    d=ImageDraw.Draw(a)
    def dot(x,y,col):d.point((x,y),fill=col)
    if name in ("black","socket","catch","eye","ring"):return a
    levels=[.61,.76,.902,1.,1.088,1.19,1.31]
    def light(v):return mult(c,levels[max(0,min(6,round(v)))])
    # Small, hand-grouped clusters, never per-pixel white noise.
    for i in range(int(w*h*.122)+1):
        x=rng.randrange(w);y=rng.randrange(h)
        f=rng.choice([2,2,4,4,5,1])
        d.rectangle((x,y,x+rng.choice([0,1,1,2]),y+rng.choice([0,0,1])),fill=light(f))
    if name in ("hide","flank","shade","mottled","dorsal","plate","ridge","lip","eyelid","keel","scute","nose","muzzle"):
        # Irregular shingled cells. At small island sizes use isolated clustered pixels instead.
        if h>=4 and w>=5:
            j=-1
            for y in range(-1,h+3,4):
                j+=1
                for x in range(-4-(j%2)*3,w+2,6):
                    value=rng.choice([2,3,3,3,4,4])
                    if rng.random()<.22:continue
                    d.line([(x,y+1),(x+2,y+2),(x+4,y+2),(x+5,y+1)],fill=light(value-2))
                    d.line([(x+2,y+1),(x+4,y+1)],fill=light(value+1))
                    dot(x+1,y,light(value))
                    if rng.random()<.55:dot(x+4,y,light(value+2))
        if name in ("plate","dorsal","ridge","mottled") and w>=3 and h>=3:
            d.line([(0,0),(w-1,0)],fill=light(5))
            d.line([(0,h-1),(w-1,h-1)],fill=light(1))
        if w>4 and h>4:
            for x in range(w):
                if x%7 in (1,2,3) and rng.random()<.77:dot(x,h-1,mix(c,p["coal"],.55))
                if name=="scute":
                    notch=int(abs((x+.5)/w-.5)*6)
                    d.line([(x,0),(x,notch)],fill=light(1))
                    dot(x,notch+1,light(5))
                    dot(x,h-1-notch//2,mix(p["soot"],c,.56))
                    if x%6 in [2,3]:dot(x,h-2-notch//2,mix(c,p["glint"],.43))
                if name=="muzzle":
                    dot(x,h-1,p["lip"])
                    dot(x,0,mix(p["plate"],c,.39))
                    if x%5==1:dot(x,h-2,p["shade"])
            if name=="nose":
                for t in (1,-1):
                    mid=round(w/2+t*w*.27)
                    y=max(1,h//3)
                    d.line([(mid-t,y),(mid,y+1),(mid+t,y+1)],fill=p["socket"],width=1)
                    dot(mid,y,p['soot'])
                    dot(mid+t,y,p['soot'])
                    d.line([(mid-t,y-1),(mid,y-1),(mid+t,y-1)],fill=mix(c,p['glint'],.42))
    elif name=="throat":
        for x in range(w):
            for y in range(h):
                q=(y-int(1.97*(1-abs(x*2/max(1,w-1)-1))))%5
                dot(x,y,light([0,2,3,3,4][q]+int(rng.random()<.09)))
    elif name in ("basehorn","mid","horn","tip","worn","claw","enamel","root","bone","bleach","crown"):
        if name=="enamel" and h>1:
            d.line((0,0,w-1,0),fill=mix(c,p["root"],.87))
            d.line((0,h-1,w-1,h-1),fill=mix(c,p["white"],.22))
        if name in ("claw","enamel","root","bone","bleach"):
            for _ in range(max(1,w//3)):
                x=rng.randrange(w)
                d.line([(x,0),(x,rng.randrange(h))],fill=light(rng.choice([1,4,5])))
        else:
            for j in range(1,w,3):
                t=rng.choice([1,2,4,5])
                d.line([(j,rng.randint(0,h//2)),(j,h-1)],fill=light(t))
            if name in ("basehorn","mid","horn","crown") and h>=5:
                for y in range(2,h,5):
                    for x in range(w):
                        z=y+int(abs(x-w*.5)*.27)
                        if rng.random()>.14:dot(x,z,light(1))
                        if rng.random()>.36:dot(x,z+1,light(4))
    elif name in ('iron','steel','strap'):
        if min(w,h)>3:
            d.rectangle((0,0,w-1,h-1),outline=light(0))
            d.line([(1,h-2),(1,1),(w-2,1)],fill=light(5))
            if min(w,h)>7:
                for x in (2,w-3):
                    for y in (2,h-3):dot(x,y,light(0))
    return a

def wing(k,p,w,h,i):
    # Pigment and vascular bundles run outward along the wing digits.
    a=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(a)
    rng=random.Random(47194+i*21)
    for y in range(h):
        v=y/h
        for x in range(w):
            u=x/w
            e=min(u,1-u)
            # Warm core under the black cuticle. A colder pigmented range on the sea and storm morphs.
            f=min(1.,.16+.74*math.sin(math.pi*u)**.78+.1*math.sin(28*u+v*2))
            f=round(f*(.58+.52*v)*6)/6
            c=mix(p["web"],p["membrane"],f)
            warm=math.sin(u*10.2+1.3*i)*.07+v*.91-.4
            if k=="lightning":warm=.27*math.sin(5*u+1.4)**2+v*1.13-.99
            c=mix(c,p["edge"],max(0,round(7*warm)/7))
            if e<.062 or v<.087:c=mix(c,p['soot'],.39)
            if v>.94-.01*math.sin(27*u):c=mix(c,p["web"],.53)
            d.point((x,y),fill=(*c,255))
    for j in range(int(w*h*.032)):
        x=rng.randrange(w);y=rng.randrange(h)
        c=mult(a.getpixel((x,y))[:3],rng.choice([.85,.93,1.08,1.13]))
        d.line([(x,y),(x+rng.choice([0,0,1,-1]),y+rng.randint(1,6))],fill=c)
    def xy(u,v):return (int(w*u),int(h*v))
    for s in (-1,1):
        for j in range(4):
            u=.018 if s>0 else .981
            v=.12+j*.205
            pts=[(u,v),(u+s*.071,v+.041),(u+s*.09,v+.07),(u+s*rng.uniform(.19,.29),v+.118),
                (u+s*.28,v+.185),(u+s*rng.uniform(.34,.48),v+.25)]
            d.line([xy(*q) for q in pts],fill=mix(p["web"],p['membrane'],.21),width=1)
            for q,t in enumerate(pts[2:5]):
                if rng.random()>.72:continue
                x,y=t
                d.line([xy(x,y),xy(x+s*.077,y+.049),xy(x+s*.185,y+.079)],fill=mix(p["web"],p['membrane'],.44))
    if i<4:
        # A small vein motif carried by each species, with a broad dark wing border.
        if k=="lightning":
            for sense in (1,-1):
                path=[(.045,.28),(.20,.42),(.164,.426),(.37,.55),(.284,.548),(.45,.688)]
                if sense<0:path=[(1-u,v+.143) for u,v in path]
                d.line([xy(u,v) for u,v in path],fill=mix(p["edge"],p["membrane"],.56),width=2)
                d.line([xy(u,v) for u,v in path[:-1]],fill=mix(p["edge"],p["tip"],.27),width=1)
        if k=="ice":
            for j in (.21,.47,.74):
                x=round(w*j);y=int(h*(.51+j*.19))
                d.line([(x,y-5),(x-1,y),(x,y+4)],fill=mix(p['membrane'],p['eye'],.59))
                d.line([(x,y-3),(x+1,y),(x,y+4)],fill=mix(p['membrane'],p['glint'],.58))
        if k=="fire":
            for j in range(29):
                x=rng.randrange(2,w-1);y=rng.randrange(int(h*.39),int(h*.935))
                d.line([(x,y),(x-1,y+1)],fill=mix(p['edge'],p['membrane'],rng.choice([.12,.42,.58])))
        # Jagged, pixel-cut margins and a few healed tears. Do not repeat the same holes across panels.
        for j in range(6):
            x=rng.randrange(3,w-3)
            l=rng.randint(3,round(h*.18))
            for n in range(l):
                dx=int(.27*n*math.sin(i+j+.2))
                width=1+(n<l*.26)
                d.line([(x+dx-width,h-1-n),(x+dx,h-1-n)],fill=(0,0,0,0))
                if rng.random()>.23:d.point((x+dx+1,h-1-n),fill=p["web"])
        for j in range(6):
            x=rng.randrange(2,w-3);y=rng.randrange(int(h*.48),int(h*.93))
            d.line([(x,y),(x-1,y+2),(x-1,y+4)],fill=(0,0,0,0))
    return a

class Atlas:
    def __init__(self,kind):self.kind=kind;self.islands={}
    def add(self,key):
        if key not in self.islands:self.islands[key]=None
    def pack(self):
        keys=sorted(self.islands,key=lambda v:(-v[2],-v[1],v[0]))
        for size in (512,1024,2048):
            self.size=size
            shelves=[]
            for key in keys:
                name,w,h=key
                target=next((s for s in shelves if s[0]+w+2<=size and h+2<=s[2]),None)
                if target is None:
                    target=[0,sum(s[2] for s in shelves),h+2]
                    shelves.append(target)
                self.islands[key]=(target[0]+1,target[1]+1,w,h)
                target[0]+=w+2
            if sum(s[2] for s in shelves)<=size:break
        assert sum(s[2] for s in shelves)<=size
    def uv(self,key,st):
        x,y,w,h=self.islands[key]
        return (np.asarray(st)*[w-.072,h-.072]+[x+.036,y+.036])/self.size
    def texture(self,index):
        p=palette(self.kind,index)
        rgba=np.zeros((self.size,self.size,4),'u1')
        for key,(x,y,w,h) in self.islands.items():
            im=pattern(key,p,random.Random(seed(str(key))),self.kind)
            rgba[y-1:y+h+1,x-1:x+w+1]=np.pad(np.asarray(im),((1,1),(1,1),(0,0)),mode='edge')
        return Image.fromarray(rgba)
