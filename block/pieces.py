"""Box geometry for the Minecraft edition. One authoring unit equals four atlas pixels."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"atelier"))
from metal import *
from pixels import *
from patagium import web_patch,point,weighted,mix as flexmix,offset
from animal import stance

# The local axis change is a proper rotation. Face keys, origin and UV winding agree with Blockbench.
BB=np.diag([-1.,-1.,1.])
FACE={
    "north": [(1,1,-1),(-1,1,-1),(-1,-1,-1),(1,-1,-1)],
    "south": [(-1,1,1),(1,1,1),(1,-1,1),(-1,-1,1)],
    "east":[(1,1,1),(1,1,-1),(1,-1,-1),(1,-1,1)],
    "west":[(-1,1,-1),(-1,1,1),(-1,-1,1),(-1,-1,-1)],
    "up":[(-1,1,-1),(1,1,-1),(1,1,1),(-1,1,1)],
    "down":[(-1,-1,1),(1,-1,1),(1,-1,-1),(-1,-1,-1)]
}
ST=np.array([[0,0],[1,0],[1,1],[0,1]])
def skin(base='hide',upper="dorsal",under='keel',front=None):
    return dict(all=base,up=upper,down=under,north=front or base)
def sym(s,p):
    return arr(p)*[s,1,1]
def dims(w):
    return (w,w) if np.isscalar(w) else w

class Blocks(Beast):
    def __init__(self,kind):
        super().__init__(kind)
        self.atlas=Atlas(kind)
        self.riding=False
    def box(self,bone,label,center,size,tiles='hide',ang=(0,0,0),R=None,stage=None,rule=None,light=0,
            horn=0,clear=False,mat=None,jaw=False):
        if R is None:R=rot(ang)
        else:R=arr(R)
        c=arr(center); size=arr(size)
        if jaw:
            rig=pose(self.kind)
            _,jp,jr=rig['Jaw']
            inv=rot(jr).T
            c=inv@(c-jp)
            R=inv@R
            bone='Jaw'
        if isinstance(tiles,str):tiles={'all':tiles}
        p=[];faces=[];n=[];uv=[];maps={}
        for i,(name,corners) in enumerate(FACE.items()):
            tex=tiles.get(name,tiles['all'])
            corner=(arr(corners)*size*.5)@BB
            # Canonical winding is clockwise as seen from outside.
            no=norm(np.mean(corner,axis=0))@R.T
            p.extend(corner@R.T+c)
            n.extend([no]*4)
            d=np.linalg.norm(corner[1]-corner[0]);e=np.linalg.norm(corner[2]-corner[1])
            tile=(tex,max(1,round(d*SCALE)),max(1,round(e*SCALE)))
            self.atlas.add(tile);maps[name]=tile
            uv.extend(ST)
            faces.append([4*i,4*i+3,4*i+2,4*i+1])
        use=mat or ("metal" if tiles['all'] in ("iron","steel") else "iris" if tiles['all'] in ("eye","catch") else "skin")
        part=self.make(bone,p,faces,uv,"white",normal=n,mat=use,light=light,rule=rule,stage=stage)
        part.name="Tongue" if label=='舌' else 'Palate' if label=='口腔' else "Gular folds" if label=="喉囊" else self.group
        part.cube=(label,c,size,R,maps)
        part.horn_side=horn
        part.rider_clearance=clear
        return part
    def beam(self,bone,name,a,b,size,tiles='hide',overlap=.08,ref=None,**kwargs):
        a,b=arr(a),arr(b)
        z=norm(b-a)
        if ref is None:ref=([1,0,0] if abs(z[0])<.90 else [0,1,0])
        y=norm(np.cross(z,ref));x=norm(np.cross(y,z))
        w,h=dims(size)
        R=np.stack((x,y,z),axis=1)
        return self.box(bone,name,(a+b)*.5,[w,h,np.linalg.norm(b-a)+overlap],tiles,R=R,**kwargs)
    def arc(self,bone,label,path,wh,tiles=("basehorn","horn","worn"),**kwargs):
        parts=[]
        if isinstance(tiles,str):tiles=[tiles]
        for i,(a,b) in enumerate(zip(path,path[1:])):
            section=wh[i];w,h=dims(section)
            tile=tiles[min(len(tiles)-1,int(i*len(tiles)/len(wh)))]
            # Keep short edges buried so angular turns never expose an empty wedge.
            o=min(.34,max(w,h)*.26)
            parts.append(self.beam(bone,label+f" {i+1}",a,b,section,tile,o,**kwargs))
        return parts
    def finish(self):
        self.atlas.pack()
        for p in self.parts:
            if hasattr(p,'cube'):
                p.uv=np.vstack([self.atlas.uv(key,ST) for key in p.cube[4].values()])
            else:p.uv=self.atlas.uv(p.island,p.uv)
        return self
    def save_pix(self):
        root=DATA/'textures/entity'
        root.mkdir(parents=True,exist_ok=True)
        for i in range(4):
            self.atlas.texture(i).save(root/(self.kind+("" if not i else '_'+str(i))+".png"))
        print(self.kind,self.atlas.size,"px",len(self.atlas.islands),"islands",len(self.parts),"elements",flush=True)
