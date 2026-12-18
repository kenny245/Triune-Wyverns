"""Bundle an offline WebGL model viewer. The flexed silhouettes are computed from the same weighted mesh."""
import base64,json,struct
from studio import *
from pack import gamepaint
from barding import FINISH
HT=Path(__file__).parent/"viewer.html"

def blocks(m,tex_dir=None):
    """Interleaved material attributes plus compact vertex positions and normals for each pose."""
    k=m.kind
    modes=["rest","glide","snarl","portrait","bones"]
    states=[posture(k,mode) for mode in modes]
    states[-1]=headspace(states[-1])
    bits=[];indices=[];ranges=[]
    count=0
    ipos=0
    for p in m.parts:
        ishead=set(p.binding).issubset({"Head","Jaw"})
        if p.rule==REMAINS and not ishead: continue
        if p.rule==LID: continue
        qty=len(p.pos)
        flags=(1 if ishead else 0)|(2 if p.mat=='metal' else 0)
        data=np.zeros((qty,72),dtype='u1')
        data[:,0:4]=np.rint(p.uv*65535).astype('<u2').view('u1')
        data[:,4:16]=gamepaint(p).reshape(qty,12)
        data[:,70]=1 if getattr(p,"horn_side",0)==1 else (2 if getattr(p,"horn_side",0)==-1 else 0)
        data[:,16]=np.rint(p.light*255)
        data[:,17]=np.clip(np.rint(255*p.ao),0,255)
        data[:,18]={"iris":230,"wet":205,"horn":48,"tooth":78,"metal":159,"sail":9,"gum":127}.get(p.mat,23)
        data[:,19]=(1 if p.mat=="sail" else 0)|((p.rule-3)<<1 if flags&2 and 4<=p.rule<=7 else 0)
        for i,a in enumerate(states):
            if i==4 and not ishead: continue
            xyz,n=posed_part(p,a)
            assert np.max(abs(xyz))<125
            off=20+10*i
            data[:,off:off+6]=np.rint(xyz*256).astype('<i2').view('u1')
            data[:,off+6:off+9]=np.rint(n*127).astype('i1').view('u1')
        f=tri(p.faces)
        g=(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])
        f=f[g]
        flat=(f.ravel()+count).astype('<u2')
        bits.append(data.tobytes())
        indices.append(flat.tobytes())
        if ranges and ranges[-1][:3]==[p.rule,p.stage,flags]:
            ranges[-1][-1]+=len(flat)
        else:
            ranges.append([p.rule,p.stage,flags,ipos,len(flat)])
        ipos+=len(flat)
        count+=qty
    assert count<65535
    data=b''.join(bits)+b''.join(indices)
    centers=[apply(state["Head"],np.array([[1.74,-1.75,-2.19],[-1.74,-1.75,-2.19]])).astype('f4').reshape(-1).tolist() for state in states]
    return dict(count=count,ranges=ranges,centers=centers,texture=base64.b64encode(((tex_dir or TEX)/f"{k}.png").read_bytes()).decode('ascii'),
                mesh=base64.b64encode(data).decode('ascii'))

def main():
    result=[]
    for k in KINDS:
        strip=blocks(compiled(k))
        result.append(strip)
        print(k,strip["count"],len(strip["ranges"]),flush=True)
    contents=HT.read_text(encoding="utf-8-sig").replace("/*MESH*/",json.dumps(result,separators=(",",":")))
    out=ROOT/"dist"/"Realism"/"TriuneWyverns-3D.html"
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(contents,encoding='utf-8')
    print(out.name,out.stat().st_size)
if __name__=="__main__":main()
