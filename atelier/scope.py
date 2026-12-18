"""OpenGL workbench rendering the same triangle surfaces and vertex pigments as the client."""
import argparse, moderngl as gl
from PIL import Image
from metal import *
VERT="""#version 330
uniform mat4 camera;
uniform mat4 light;
in vec3 xyz;
in vec3 nor;
in vec2 uv0;
in vec3 rgb;
in vec3 prop;
out vec3 N;
out vec3 P;
out vec3 Q;
out vec2 uv;
out vec3 albedo;
out vec3 attr;
void main(){
    N=nor; P=xyz; uv=uv0; albedo=rgb; attr=prop;
    Q=(light*vec4(xyz,1)).xyz*.5+.5;
    gl_Position=camera*vec4(xyz,1);
}
"""
FRAG="""#version 330
in vec3 N;in vec3 P;in vec3 Q;in vec2 uv;in vec3 albedo;in vec3 attr;
uniform sampler2D atlas;
uniform sampler2D zbuf;
uniform vec3 view;
uniform vec3 sun;
uniform float bias;
uniform float gamma;
out vec4 rgba;
float shadow(float facing) {
    float level=0;
    for(int i=0;i<16;i++){
        float a=float(i)*2.39996;
        vec2 dp=(sqrt(float(i)+.22)*.85)*vec2(cos(a),sin(a))/vec2(textureSize(zbuf,0));
        float z=texture(zbuf,Q.xy+dp).r;
        level+=smoothstep(-.28,.35,(z-Q.z)/bias+1.25-.75*facing);
    }
    return level/16.;
}
void main(){
    vec4 tex=texture(atlas,uv);
    if(tex.a<.5) discard;
    vec3 V=normalize(view);
    vec3 n=normalize(N);
    if (dot(V,n)<-.05) n=-n;
    vec3 L=normalize(sun);
    vec3 R=normalize(vec3(-.56,-.52,.87));
    float occ=attr.x;
    float amb=.19+max(0.,-n.y)*.19;
    float d=dot(n,L);
    float s=shadow(max(0,d));
    float diff=(max(0,d)+.07)*s;
    float rim=pow(1.-clamp(dot(n,V),0,1),3.);
    float back=max(0,dot(n,R));
    float spec=pow(max(0,dot(n,normalize(V+L))),mix(15.,74.,max(0.,attr.y)));
    vec3 key=vec3(1.19,1.08,.95);
    vec3 sky=vec3(.86,.97,1.17);
    vec3 a=pow(max(tex.rgb*albedo,vec3(.001)),vec3(2.2));
    vec3 col=a*(sky*amb*occ+key*diff*1.02*occ+sky*.14*back*occ);
    col+=(.008+max(0.,attr.y)*.09)*key*s*spec*occ;
    col+=sky*rim*pow(back,.94)*occ*(.106+.16*attr.y)*(.53+.61*tex.r);
    col+=a*attr.z*1.81;
    col+=a*max(0.,-d)*step(attr.y,-.3)*.39;
    rgba=vec4(pow(col*gamma,vec3(1./2.2)),1.);
}
"""
SHV="""#version 330
uniform mat4 light;
in vec3 xyz;
in vec2 uv0;
out vec2 uv;
void main(){ uv=uv0; gl_Position=light*vec4(xyz,1); }
"""
SHF="""#version 330
uniform sampler2D atlas;
in vec2 uv;
void main(){if(texture(atlas,uv).a<.5) discard;}
"""
BGV="""#version 330
out vec2 p;
void main(){
    vec2 v=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));
    p=v;
    gl_Position=vec4(v*2.-1.,.999995,1);
}
"""
BGF="""#version 330
in vec2 p;
out vec4 col;
void main(){
    float r=max(0.,1.-length((p-vec2(.52,.64))*vec2(1.38,1.21)));
    float noise=fract(sin(dot(floor(gl_FragCoord.xy),vec2(12.9898,78.233)))*43758.5453);
    col=vec4(mix(vec3(.064,.081,.096),vec3(.325,.37,.395),r*r*.97)+.013*(noise-.5),1.);
}
"""
def ortho(points,cam,w,h,crop=None,padding=1.1):
    back=norm(cam)
    right=norm(np.cross([0,-1,0],back))
    up=norm(np.cross(back,right))
    r=np.array([right,up,back])
    vp=points@r.T
    low=vp.min(axis=0);high=vp.max(axis=0)
    center=(high+low)*.5
    sz=high-low
    span=max(sz[0],sz[1]*w/h)*padding
    depth=max(sz[2]*.75,span*.52)+.1
    if crop:
        center[:2]=(r@arr(crop[:3]))[:2]
        span=crop[3]
    mat=np.eye(4)
    mat[:3,:3]=r
    mat[:3,3]=-center
    return np.diag([2/span,2*w/h/span,-1/depth,1])@mat
def draw(m,filename,w=1200,h=800,cam=(1,-.25,-.65),view="Ground",head=False,clay=False,stage=5,male=True,
         v=0,armor=(0,0,0,0),eye=True,bones=False,crop=None,state=None,exp=1.18,lit=(.51,-.87,-.47),oversample=2):
    if state is None:state=matrices(pose(m.kind,view))
    if head:
        t=np.linalg.inv(state['Head'])
        state={b:t@a for b,a in state.items()}
    vv=[];ff=[];start=0
    for part in m.visible(stage,eye,male,bones,armor):
        p,n=part.deformed(state)
        if part.flex:n=normals(p,tri(part.faces))
        c=part.rgb[:,v,:]
        if part.rule in (HELM,COLLAR,BARD,TAIL) and part.mat=="metal":
            from barding import FINISH
            c=c*rgb(FINISH[armor[part.rule-HELM]-1])
        if clay:c=np.broadcast_to(arr([.61,.61,.60]),p.shape)
        uv=part.uv
        gloss={'eye':.86,'iris':.85,'wet':.84,'tooth':.28,'horn':.14,'gum':.45,'metal':.51,'sail':-.42}.get(part.mat,.065)
        if clay:gloss=.06
        props=np.stack([part.ao,np.full(len(p),gloss),part.light*0 if clay else part.light],1)
        vv.append(np.hstack([p,n,uv,c,props]).astype("f4"))
        ff.append(tri(part.faces)+start)
        start+=len(p)
    vtx=np.concatenate(vv).astype("f4")
    idx=np.concatenate(ff).astype("i4")
    ctx=gl.create_standalone_context(require=330)
    program=ctx.program(vertex_shader=VERT,fragment_shader=FRAG)
    depth=ctx.program(vertex_shader=SHV,fragment_shader=SHF)
    bg=ctx.program(vertex_shader=BGV,fragment_shader=BGF)
    camera=ortho(vtx[:,:3],cam,w,h,crop)
    light=ortho(vtx[:,:3],lit,1,1,padding=1.05)
    vvbo=ctx.buffer(vtx.tobytes())
    ibo=ctx.buffer(idx.tobytes())
    if clay:tex=ctx.texture((1,1),4,bytes([255]*4))
    else:
        im=Image.open(TEX/f"{m.kind}.png").convert("RGBA")
        tex=ctx.texture(im.size,4,im.tobytes())
        tex.build_mipmaps()
        tex.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
        tex.anisotropy=8
        if hasattr(m,'atlas'):
            tex.anisotropy=1;tex.filter=(gl.NEAREST,gl.NEAREST)
    tex.use(0)
    shadow=ctx.depth_texture((2560,2560))
    shadow.compare_func=''
    sf=ctx.framebuffer(depth_attachment=shadow)
    sf.use()
    ctx.clear(depth=1)
    ctx.enable(gl.DEPTH_TEST)
    depth['atlas'].value=0
    depth['light'].write(light.T.astype('f4').tobytes())
    ds=ctx.vertex_array(depth,[(vvbo,"3f 12x 2f 24x","xyz","uv0")],ibo)
    ds.render()
    fb=ctx.simple_framebuffer((w*oversample,h*oversample))
    fb.use()
    ctx.clear(0.,0.,0.,1.)
    ctx.disable(gl.DEPTH_TEST)
    back=ctx.vertex_array(bg,[])
    back.render(vertices=3)
    ctx.enable(gl.DEPTH_TEST)
    tex.use(0);shadow.use(1)
    program['atlas'].value=0
    program['zbuf'].value=1
    program['camera'].write(camera.T.astype('f4').tobytes())
    program['light'].write(light.T.astype('f4').tobytes())
    program['sun'].value=tuple(norm(lit))
    program['view'].value=tuple(norm(cam))
    program['bias'].value=.00072
    program['gamma'].value=exp
    vao=ctx.vertex_array(program,[(vvbo,"3f 3f 2f 3f 3f","xyz","nor","uv0","rgb","prop")],ibo)
    vao.render()
    pic=Image.frombytes("RGB",fb.size,fb.read(),"raw","RGB",0,-1)
    if oversample>1:pic=pic.resize((w,h),Image.Resampling.LANCZOS)
    pic.save(filename)
    for x in [vao,program,fb,ds,depth,sf,shadow,back,bg,tex,vvbo,ibo,ctx]:x.release()

def blockout(k):
    from fossil import get
    m=Beast(k)
    for index,(p,f,n,uv) in enumerate(get(k)):
        part=m.make('Head',p,f,UV('head',uv),"bone",normal=n,rule=REMAINS if index>1 else BASE)
        if index%2:part.rebase(k,'Jaw')
    return m
if __name__=="__main__":
    a=argparse.ArgumentParser()
    a.add_argument('kind',nargs='?',default='fire')
    a.add_argument("mode",nargs="?",default="body")
    a.add_argument('--view',default='Ground')
    a.add_argument('--cam',type=float,nargs=3,default=(1,-.24,-.65))
    a.add_argument('--w',type=int,default=1200)
    a.add_argument('--h',type=int,default=800)
    a.add_argument('--crop',type=float,nargs=4)
    a.add_argument('--armor',type=int,nargs=4,default=(0,0,0,0))
    a.add_argument('--bones',action='store_true')
    a.add_argument('--clay',action='store_true')
    a.add_argument('--age',type=int,default=5)
    a.add_argument('--v',type=int,default=0)
    a.add_argument('--out')
    a.add_argument('--exp',type=float,default=1.18)
    args=a.parse_args()
    for k in (KINDS if args.kind=='all' else [args.kind]):
        state=None
        if args.mode=='clay':m=blockout(k)
        else:
            from animal import build,stance
            m=build(k,args.mode)
            state=stance(k,args.view)
        m.ao()
        m.report()
        draw(m,WORK/(args.out or (k+"_"+args.mode+("_bone" if args.bones else "")+".png")),
             state=state,cam=args.cam,clay=args.mode=="clay" or args.clay,head=args.mode in ("head","clay"),view=args.view,
             bones=args.bones,w=args.w,h=args.h,v=args.v,stage=args.age,armor=args.armor,crop=args.crop,exp=args.exp,
             eye=args.view not in ("Sleeping","Dead"))
