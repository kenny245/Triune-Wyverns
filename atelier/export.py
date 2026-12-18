"""Standalone glTF 2.0 interchange. Embedded atlas, vertex colors, 49 editable joints and display gestures."""
import struct, json, base64
from studio import *
from pack import gamepaint

class GLB:
    def __init__(self,k):
        self.bin=bytearray()
        self.doc=dict(asset=dict(version="2.0",generator="Triune Wyverns • Atelier"),scene=0,scenes=[dict(name=k,nodes=[])],
                      nodes=[],skins=[],meshes=[],animations=[],materials=[],images=[],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)],
                      textures=[],accessors=[],bufferViews=[],buffers=[])
    def view(self,raw,target=None):
        v=dict(buffer=0,byteOffset=len(self.bin),byteLength=len(raw))
        if target:v["target"]=target
        self.bin+=raw
        self.bin+=bytes((-len(raw))%4)
        self.doc["bufferViews"].append(v)
        return len(self.doc["bufferViews"])-1
    def accessor(self,data,dt='<f4',typ=None,target=34962,limit=False):
        x=np.ascontiguousarray(data,dtype=dt)
        width=1 if x.ndim==1 else x.shape[1]
        if not np.isfinite(x).all():raise ValueError("non-finite data")
        v=self.view(x.tobytes(),target)
        comp={np.dtype('u1'):5121,np.dtype('<u2'):5123,np.dtype('<u4'):5125,np.dtype('<f4'):5126}[x.dtype]
        desc=dict(bufferView=v,componentType=comp,count=len(x),type=typ or ("SCALAR" if width==1 else "VEC"+str(width)))
        if limit:
            r=x.reshape(len(x),width)
            desc.update(min=r.min(axis=0).tolist(),max=r.max(axis=0).tolist())
        self.doc["accessors"].append(desc)
        return len(self.doc["accessors"])-1
    def node(self,**data):
        self.doc["nodes"].append(data)
        return len(self.doc["nodes"])-1
    def finish(self,dest):
        self.doc['buffers']=[dict(byteLength=len(self.bin))]
        content=json.dumps(self.doc,ensure_ascii=False,separators=(',',':')).encode()
        content+=b' '*((-len(content))%4)
        with dest.open('wb') as f:
            f.write(struct.pack('<4sII',b'glTF',2,28+len(content)+len(self.bin)))
            f.write(struct.pack('<I4s',len(content),b'JSON'))
            f.write(content)
            f.write(struct.pack('<I4s',len(self.bin),b'BIN\x00'))
            f.write(self.bin)

METERS=.525
REF=np.diag([-1.,-1.,1.])
def position(x):
    return (x-[0.,24.,0.])@REF*METERS
def jointspace(mat):
    m=np.eye(4)
    m[:3,:3]=REF@mat[:3,:3]
    m[:3,3]=position(mat[:3,3])
    return m

def encode(k,model=None,folder=None,texture=None,pixel=False):
    if model is None:model=compiled(k)
    out=GLB(k)
    raw=(texture or (TEX/(k+".png"))).read_bytes()
    if pixel:
        out.doc["samplers"][0].update(magFilter=9728,minFilter=9728)
    out.doc["images"].append(dict(name=k+" • microtexture",bufferView=out.view(raw),mimeType="image/png"))
    out.doc["textures"].append(dict(sampler=0,source=0))
    # The same embedded atlas is used for all physical surface classes.
    materials=[("Corium",.72),("Keratin",.54),("Enamel",.43),("Iris",.22),("Membrane",.71),("Oral",.40)]
    for name,rough in materials:
        mat=dict(name=k+" • "+name,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=rough),doubleSided=True)
        if name=="Membrane":mat.update(alphaMode="MASK",alphaCutoff=.50)
        if name=="Iris":mat.update(emissiveTexture=dict(index=0),emissiveFactor=[.31,.31,.31])
        out.doc["materials"].append(mat)
    state=posture(k)
    eligible=list(model.visible())
    rig=pose(k)
    selected={b for p in eligible for b in p.binding}
    for b in tuple(selected):
        while (b:=rig[b][0]):selected.add(b)
    ordered=[b for b in rig if b in selected]
    rel={b:jointspace(state[b]) for b in ordered}
    ids={}; joints={b:i for i,b in enumerate(ordered)}
    root=out.node(name="Triune • "+k,children=[])
    out.doc["scenes"][0]["nodes"].append(root)
    def local(pose,b):
        par=rig[b][0]
        return np.linalg.inv(pose[par])@pose[b] if par else pose[b]
    for b in ordered:
        loc=local(rel,b)
        ids[b]=out.node(name=b,translation=loc[:3,3].tolist(),rotation=Rotation.from_matrix(loc[:3,:3]).as_quat().tolist())
        parent=ids.get(rig[b][0],root)
        out.doc['nodes'][parent].setdefault("children",[]).append(ids[b])
    ibm=np.stack([np.linalg.inv(rel[b]).T.reshape(-1) for b in ordered])
    out.doc["skins"].append(dict(name="Wyvern",joints=[ids[b] for b in ordered],skeleton=ids['BodyUpper'],
                                  inverseBindMatrices=out.accessor(ibm,typ="MAT4",target=None)))
    groups=[[] for _ in materials]
    for p in eligible:
        idx={'horn':1,'plate':1,'tooth':2,'eye':3,'iris':3,'sail':4,'fin':4,'wet':5,'gum':5}.get(p.mat,0)
        groups[idx].append(p)
    prim=[]
    for mid,parts in enumerate(groups):
        if not parts: continue
        pos=[]; normal=[]; uv=[]; color=[]; js=[]; ws=[]; indices=[]; first=0
        for part in parts:
            p,n=posed_part(part,state)
            pos.append(position(p));normal.append(n@REF);uv.append(part.uv)
            c=gamepaint(part)[:,0].astype(float)/255
            color.append(np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4))
            w=np.zeros((len(p),len(ordered)))
            for b,(_,a,_) in part.binding.items():w[:,joints[b]]=a
            sort=np.argsort(-w,axis=1)[:,:4]
            w=np.take_along_axis(w,sort,axis=1)
            if np.max(np.abs(w.sum(1)-1))>.0001:raise ValueError("unsupported influence count")
            sort[w<1.e-7]=0
            js.append(sort)
            ws.append(w/w.sum(1)[:,None])
            f=tri(part.faces)
            # Correct orientation on double-sided detail triangles for general-purpose mesh tools.
            pp=p[f]
            c=np.cross(pp[:,1]-pp[:,0],pp[:,2]-pp[:,0])
            flip=np.sum(c*n[f].sum(1),axis=1)<0
            f[flip]=f[flip,::-1]
            f=f[(c*c).sum(1)>1.e-14]
            indices.append(f+first)
            first+=len(p)
        attributes=dict(POSITION=out.accessor(np.concatenate(pos),limit=True),
                        NORMAL=out.accessor(np.concatenate(normal)),TEXCOORD_0=out.accessor(np.concatenate(uv)),
                        COLOR_0=out.accessor(np.concatenate(color)),JOINTS_0=out.accessor(np.concatenate(js),'u1'),
                        WEIGHTS_0=out.accessor(np.concatenate(ws)))
        prim.append(dict(attributes=attributes,indices=out.accessor(np.concatenate(indices).ravel(),'<u2',target=34963),material=mid))
    used=[p["material"] for p in prim]
    out.doc["materials"]=[out.doc["materials"][i] for i in used]
    for i,p in enumerate(prim):p["material"]=i
    out.doc["meshes"].append(dict(name=k+" • surface",primitives=prim))
    obj=out.node(name=k+" • adult",mesh=0,skin=0)
    out.doc['scenes'][0]['nodes'].append(obj)
    # These two short display motions are authored here. No animation files are copied from a game.
    for title,mode,duration in [('Sentinel','breathe',6.4),('Bellow','bellow',4.6)]:
        frames=np.linspace(0,duration,33)
        anim=dict(name=title,samplers=[],channels=[])
        times=out.accessor(frames,limit=True,target=None)
        transforms=[{b:jointspace(v) for b,v in posture(k,mode,t/duration).items() if b in selected} for t in frames]
        for b in ordered:
            rotas=np.stack([local(a,b)[:3,:3] for a in transforms])
            if (abs(rotas-rotas[0])).max()<1e-6:continue
            quats=Rotation.from_matrix(rotas).as_quat()
            for i in range(1,len(quats)):
                if quats[i]@quats[i-1]<0:quats[i]*=-1
            outid=out.accessor(quats,target=None)
            anim["channels"].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[b],path='rotation')))
            anim["samplers"].append(dict(input=times,output=outid,interpolation='LINEAR'))
        out.doc['animations'].append(anim)
    dst=(folder or (ROOT/'dist'/'Realism'/'Models'))/(k+".glb")
    dst.parent.mkdir(parents=True,exist_ok=True)
    out.finish(dst)
    print(dst.name,dst.stat().st_size,"joints",len(ordered),"primitives",len(prim),flush=True)
if __name__=="__main__":
    for k in sys.argv[1:] or KINDS:encode(k)
