"""Five-series Blockbench Generic Model writer. Cubes are never triangulated for export.
The membrane grids have editable faces and explicit UV coordinates.
"""
from pieces import *
from carve import build
from studio import posture,headspace,posed_part
from uuid import uuid5,NAMESPACE_URL
import base64,json,warnings
from collections import defaultdict
import shutil
from PIL import Image

OUT=ROOT/'dist'/'Minecraft'
BBDIR=OUT/'Blockbench'
TITLE={'fire':'烬冠','ice':'霜冕','lightning':'掣电'}
DYES={'fire':['red','green','bronze','gray'],'ice':['blue','white','sapphire','silver'],
      'lightning':['electric','amethyst','copper','black']}
def uid(k,n):return str(uuid5(NAMESPACE_URL,'triune-wyverns/'+k+'/'+str(n)))
def q(a):return np.round(arr(a),6).tolist()
def axis(p):return arr(p)@BB+[0,24,0]
def write_project(m,mode='rest'):
    k=m.kind
    name=TITLE[k]
    state=posture(k,mode)
    if mode=='bones':state=headspace(state)
    raw=(DATA/'textures/entity'/(k+'.png')).read_bytes()
    size=m.atlas.size
    tex=dict(name=k+".png",folder="",namespace="triunewyverns",id="0",uuid=uid(k,"diffuse"),
        width=size,height=size,uv_width=size,uv_height=size,visible=True,internal=True,saved=False,
        particle=False,use_as_default=True,render_mode="default",render_sides="double",mode="bitmap",
        source='data:image/png;base64,'+base64.b64encode(raw).decode("ascii"))
    groups=[];elements=[];tree=[];nodes={};coords={};serial=defaultdict(int)
    def group(title,idname,center,parent,idx=0):
        u=uid(k,"group/"+idname)
        groups.append(dict(name=title,uuid=u,origin=q(center),rotation=[0,0,0],color=idx%8,visibility=True,
                export=True,locked=False,mirror_uv=False,autouv=0,isOpen=False))
        node=dict(uuid=u,isOpen=False,children=[])
        if parent is not None: nodes[parent]['children'].append(node)
        else:tree.append(node)
        nodes[idname]=node
        coords[idname]=center
        return idname
    display=list(m.visible(bones=mode=='bones'))
    if mode=="bones": display=[p for p in display if set(p.binding).issubset({"Head","Jaw"})]
    if mode=="bones":
        points=np.concatenate([axis(p.deformed(state)[0]) for p in display])
        delta=arr([0.,-points[:,1].min(),0.])
    else:delta=arr([0.,0.,0.])
    rig=pose(k)
    keys={b for p in display for b in p.binding}
    if mode!="bones":
        for b in tuple(keys):
            while (b:=rig[b][0]):keys.add(b)
    for i,b in enumerate(rig):
        if b in keys:group(b,b,axis(state[b][:3,3])+delta,rig[b][0] if rig[b][0] in keys else None,i)
    for i,p in enumerate(display):
        b=p.bone if hasattr(p,'cube') else p.web_bone
        parent=b+'/'+p.name
        if parent not in nodes:group(p.name,parent,coords[b],b,i)
        serial[parent]+=1
        u=uid(k,mode+'/'+str(i))
        ob=dict(uuid=u,autouv=0,locked=False,visibility=True,export=True,color=(int(hashlib.sha1(b.encode()).hexdigest()[:4],16)%8))
        if hasattr(p,'cube'):
            label,c,dim,local,tiles=p.cube
            a=state[b]
            center=axis(a[:3,:3]@c+a[:3,3])+delta
            full=BB@a[:3,:3]@local@BB
            with warnings.catch_warnings():
                warnings.simplefilter("ignore",UserWarning)
                angles=Rotation.from_matrix(full).as_euler("xyz",degrees=True)
            faces={}
            for face,key in tiles.items():
                x,y,w,h=m.atlas.islands[key]
                faces[face]=dict(uv=[x,y,x+w,y+h],texture=0)
            ob.update(type="cube",name=label+" "+str(serial[parent]),to=q(center+dim*.5),origin=q(center),rotation=q(angles),
                rescale=False,shade=True,mirror_uv=False,box_uv=False,uv_offset=[0,0],faces=faces,inflate=0,**{"from":q(center-dim*.5)})
        else:
            pos=axis(p.deformed(state)[0])+delta
            pivot=coords[b]
            vertex={};lookup={};sf={}
            # Each arc's apex collapses to one welded mesh point in Blockbench.
            for j,vec in enumerate(pos):
                local=tuple(q(vec-pivot))
                if local not in lookup:lookup[local]=f"v{j:x}"
                vertex[lookup[local]]=list(local)
            for j,ids in enumerate(p.faces):
                vs=[];uv={}
                for t in ids:
                    code=lookup[tuple(q(pos[t]-pivot))]
                    if code not in uv:vs.append(code)
                    uv[code]=q(p.uv[t]*size)
                if len(vs)>=3:sf[f"f{j:x}"]=dict(vertices=vs,uv=uv,texture=0)
            ob.update(type="mesh",name=p.name,origin=q(pivot),rotation=[0,0,0],vertices=vertex,faces=sf,
                      shade=True,render_order="default")
        nodes[parent]['children'].append(u)
        elements.append(ob)
    obj=dict(meta=dict(format_version="5.0",model_format="free",box_uv=False),name=name,
             model_identifier="triunewyverns:"+k,visible_box=[8,8,0],
             resolution={"width":size,"height":size},elements=elements,groups=groups,outliner=tree,
             textures=[tex],animations=[],variable_placeholders="",overrides=[])
    sub={"rest":"","glide":"展翼","bones":"头骨"}[mode]
    path=BBDIR/sub/(name+("_"+sub if sub else "")+".bbmodel")
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':'),allow_nan=False),encoding='utf8')
    # Test the file, not the authoring objects.
    check(path,display,state,delta)
def check(path,display,state,delta):
    obj=json.loads(path.read_text(encoding="utf-8"))
    ids={e['uuid'] for e in obj['elements']}
    targets={g['uuid'] for g in obj["groups"]}
    def visit(nodes):
        for n in nodes:
            if isinstance(n,str):ids.remove(n)
            else:
                targets.remove(n['uuid'])
                visit(n["children"])
    visit(obj['outliner'])
    assert not ids and not targets
    import io
    tex=obj['textures'][0]
    im=Image.open(io.BytesIO(base64.b64decode(tex['source'].split(',')[1])))
    im.verify()
    assert im.size==(tex["uv_width"],tex["uv_height"])
    maxerr=0.
    cubes=0
    for p,e in zip(display,obj['elements'],strict=True):
        actual=axis(p.deformed(state)[0])+delta
        for f in e['faces'].values():
            assert f['texture']==0
            u=arr(list(f['uv'].values()) if isinstance(f['uv'],dict) else f['uv'])
            assert u.min()>=0 and u.max()<=im.size[0]
        if e['type']=='cube':
            cubes+=1
            origin=arr(e["origin"])
            angles=rot(e["rotation"])
            half=(arr(e['to'])-arr(e['from']))*.5
            assert min(half)>0
            expected=np.concatenate([arr(c)*half@angles.T+origin for c in FACE.values()])
            err=np.max(np.abs(expected-actual))
            maxerr=max(maxerr,err)
            assert err<.00005,(e['name'],err)
        else:
            assert all(len(f['vertices']) in (3,4) and set(f['vertices'])==set(f['uv']) for f in e['faces'].values())
            assert all(code in e['vertices'] for f in e['faces'].values() for code in f['vertices'])
    print(path.name,cubes,"cubes",len(display)-cubes,"meshes",len(obj['groups']),"groups, max corner error",round(maxerr,7),flush=True)
def textures(k):
    t=OUT/"Textures"/k
    t.mkdir(parents=True,exist_ok=True)
    for i,name in enumerate(DYES[k]):
        f=k+("" if not i else "_"+str(i))+".png"
        shutil.copyfile(DATA/"textures/entity"/f,t/(name+".png"))
if __name__=="__main__":
    for k in KINDS:
        m=build(k)
        for mode in ['rest','glide','bones']:write_project(m,mode)
        textures(k)
