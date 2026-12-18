"""Create a self-contained Blender stage using the real, rigged game assets.
Run with Blender 5.2 in background mode. The reference traveler, cliffs and falling ash
are presentation props only, and are kept in a separate collection.
"""
import bpy,math,bmesh,random,sys,argparse,pathlib
from mathutils import Vector,Euler,noise
from math import sin,cos,pi,exp,sqrt
ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/'preview'/'studio'
MODELS=ROOT/'dist'/'Realism'/'Models'
a=argparse.ArgumentParser()
a.add_argument("kind")
a.add_argument("--width",type=int,default=1280)
a.add_argument("--samples",type=int,default=11)
a.add_argument("--save",action="store_true")
a.add_argument("--no-render",action="store_true")
a.add_argument("--cpu",action="store_true")
a.add_argument("--close",action="store_true")
a.add_argument("--out")
args=a.parse_args(sys.argv[sys.argv.index('--')+1:])
k=args.kind
ice=k=="ice";storm=k=="lightning";fire=k=="fire"
R=random.Random(7891)
def choose(f,i,l):return i if ice else l if storm else f
def v(a):return Vector(a)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.render.resolution_x=args.width
scene.render.resolution_y=int(args.width*.544)
scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"
scene.render.image_settings.color_mode="RGB"
scene.render.image_settings.color_depth="8"
scene.render.film_transparent=False
scene.render.threads_mode='FIXED'
scene.render.threads=5
scene.cycles.samples=args.samples
scene.cycles.max_bounces=5
scene.cycles.glossy_bounces=2
scene.cycles.transparent_max_bounces=7
scene.cycles.transmission_bounces=2
scene.cycles.diffuse_bounces=2
scene.cycles.volume_bounces=0
scene.cycles.use_denoising=True
scene.cycles.use_adaptive_sampling=True
scene.cycles.adaptive_threshold=.019
scene.cycles.sample_clamp_indirect=5
scene.view_settings.view_transform="AgX"
scene.view_settings.look="AgX - Medium High Contrast"
scene.view_settings.exposure=choose(.03,-.09,.21)
scene.render.image_settings.compression=35
if not args.cpu:
    try:
        pref=bpy.context.preferences.addons["cycles"].preferences
        pref.compute_device_type="CUDA"
        pref.refresh_devices()
        cuda=False
        for d in pref.devices:
            d.use=(d.type=="CUDA")
            cuda=cuda or d.use
        if cuda:scene.cycles.device='GPU'
    except Exception as exc:print("CUDA unavailable, using CPU",exc)
def collection(name):
    c=bpy.data.collections.new(name);scene.collection.children.link(c);return c
def mesh(name,pts,quads,mat,coll,smooth=False):
    data=bpy.data.meshes.new(name)
    data.from_pydata(pts,[],quads);data.update()
    if mat:
        if isinstance(mat,list):
            for item in mat:data.materials.append(item)
        else:data.materials.append(mat)
    obj=bpy.data.objects.new(name,data)
    coll.objects.link(obj)
    if smooth:data.polygons.foreach_set("use_smooth",[True]*len(data.polygons))
    return obj
def put(o,c):
    for original in list(o.users_collection):original.objects.unlink(o)
    c.objects.link(o)
def new(tree,kind,x=0,y=0):
    n=tree.nodes.new(kind);n.location=(x,y);return n
def link(tree,n1,out,n2,slot):
    tree.links.new(n1.outputs[out],n2.inputs[slot])
def pigment(h):
    if isinstance(h,str):
        a=[int(h[i:i+2],16)/255 for i in (0,2,4)]
        return tuple((s/12.92 if s<.04045 else ((s+.055)/1.055)**2.4) for s in a)
    return tuple(h)
def mat(name,color,rough=.75,metal=0.,emit=None):
    m=bpy.data.materials.new(name);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    rgb=pigment(color)
    m.diffuse_color=(*rgb,1)
    p.inputs['Base Color'].default_value=(*rgb,1)
    p.inputs['Roughness'].default_value=rough
    p.inputs['Metallic'].default_value=metal
    if emit:
        p.inputs['Emission Color'].default_value=(*rgb,1)
        p.inputs['Emission Strength'].default_value=emit
    return m
def ramp(tree,pairs,x,y):
    n=new(tree,'ShaderNodeValToRGB',x,y);e=n.color_ramp.elements
    while len(e)>1:e.remove(e[1])
    for i,(f,c) in enumerate(pairs):
        l=e[0] if i==0 else e.new(f)
        l.position=f;l.color=(*pigment(c),1)
    return n
def texnoise(tree,x,y,scale,detail=5,rough=.62):
    n=new(tree,'ShaderNodeTexNoise',x,y)
    n.inputs['Scale'].default_value=scale
    n.inputs['Detail'].default_value=detail
    n.inputs['Roughness'].default_value=rough
    return n
def camera_at(point,to,lens,focus):
    data=bpy.data.cameras.new("Lens")
    cam=bpy.data.objects.new("Camera",data)
    props.objects.link(cam)
    cam.location=point
    cam.rotation_euler=(v(to)-v(point)).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=lens;cam.data.sensor_width=36
    cam.data.clip_end=950
    cam.data.dof.use_dof=True
    cam.data.dof.focus_distance=(v(focus)-v(point)).length
    cam.data.dof.aperture_fstop=2.7 if not args.close else 3.6
    scene.camera=cam
    return cam
def light(name,pos,target,kind,w,color,size=1.):
    data=bpy.data.lights.new(name,kind)
    data.energy=w;data.color=pigment(color)
    if kind=='AREA':
        data.shape='DISK';data.size=size
    elif kind=='POINT':data.shadow_soft_size=size
    elif kind=='SUN':data.angle=math.radians(size)
    obj=bpy.data.objects.new(name,data);props.objects.link(obj)
    obj.location=pos
    if target is not None:obj.rotation_euler=(v(target)-v(pos)).to_track_quat('-Z','Y').to_euler()
    return obj

bpy.ops.import_scene.gltf(filepath=str(MODELS/(k+".glb")))
subject=collection("01  •  Wyvern    |    "+k.title())
props=collection("02  •  Camera and light")
valley=collection("03  •  Valley")
ground=collection("04  •  Basalt shelf")
wanderer=collection("05  •  Traveler  |  1.8 m")
air=collection("06  •  Weather")
for ob in list(scene.objects):
    if ob.type=="ARMATURE":
        rig=ob;put(ob,subject);ob.show_in_front=False
        ob.data.display_type="STICK"
    elif ob.type=="MESH" and len(ob.data.vertices)>6000:
        dragon=ob;put(ob,subject)
    else:ob.hide_render=True;ob.hide_set(True)
rig.hide_set(True)
if rig.animation_data and rig.animation_data.action:
    print("CLIP",rig.animation_data.action.name)
    if ice:
        rig.animation_data.action=bpy.data.actions.get("Bellow")
        if rig.animation_data.action.slots:rig.animation_data.action_slot=rig.animation_data.action.slots[0]
scene.frame_set(choose(0,36,101))
scene.frame_start=0;scene.frame_end=110 if ice else 153
for ac in bpy.data.actions:ac.use_fake_user=True
height=bpy.data.images.load(str(ROOT/'models'/'maps'/(k+'_height.png')))
height.colorspace_settings.name="Non-Color";height.pack()
for item in dragon.material_slots:
    ma=item.material
    tree=ma.node_tree
    p=tree.nodes['Principled BSDF']
    tile=new(tree,"ShaderNodeTexImage",-680,-528)
    tile.image=height
    tile.interpolation='Linear'
    tex=new(tree,"ShaderNodeTexCoord",-1003,-899)
    micro=texnoise(tree,-727,-891,26,3,.68)
    link(tree,tex,'Object',micro,'Vector')
    detail=new(tree,"ShaderNodeBump",-430,-839)
    detail.inputs['Strength'].default_value=.26
    detail.inputs['Distance'].default_value=.019
    link(tree,micro,'Fac',detail,'Height')
    bump=new(tree,"ShaderNodeBump",-198,-499)
    bump.inputs['Strength'].default_value=.69
    bump.inputs['Distance'].default_value=.026 if "Membrane" in ma.name else .075
    link(tree,tile,'Color',bump,'Height')
    link(tree,detail,'Normal',bump,'Normal')
    if 'Iris' not in ma.name:link(tree,bump,'Normal',p,'Normal')
    p.inputs['Specular IOR Level'].default_value=.29
    if 'Corium' in ma.name:
        p.inputs['Roughness'].default_value=.64
        p.inputs['Specular IOR Level'].default_value=.26
    if "Keratin" in ma.name:
        p.inputs['Roughness'].default_value=.47
        p.inputs['Specular IOR Level'].default_value=.28
    if "Iris" in ma.name:
        p.inputs['Emission Strength'].default_value=1.61
        p.inputs['Roughness'].default_value=.17
        p.inputs['Coat Weight'].default_value=.62
    if "Membrane" in ma.name:
        p.inputs["Roughness"].default_value=.79
        p.inputs["Specular IOR Level"].default_value=.13
        tr=new(tree,"ShaderNodeBsdfTranslucent",130,-450)
        input_color=p.inputs["Base Color"].links[0].from_socket
        tree.links.new(input_color,tr.inputs["Color"])
        trans=new(tree,"ShaderNodeBsdfTransparent",110,-719)
        mix=new(tree,'ShaderNodeMixShader',412,-502)
        tree.links.new(p.inputs["Alpha"].links[0].from_socket,mix.inputs[0])
        link(tree,trans,0,mix,1);link(tree,tr,0,mix,2)
        mix2=new(tree,'ShaderNodeMixShader',673,112)
        mix2.inputs[0].default_value=.31
        link(tree,p,0,mix2,1);link(tree,mix,0,mix2,2)
        out=tree.nodes['Material Output'];out.location=(931,126);link(tree,mix2,0,out,'Surface')
    # All shader data is packed and can be edited in the single .blend.
print("RIG",k,len(rig.data.bones),len(dragon.data.vertices),len(dragon.data.polygons),flush=True)

# Cool, directional cloud cover with a warm gap over the ridgeline.
world=bpy.data.worlds.new('Ash sky')
scene.world=world;world.use_nodes=True
tree=world.node_tree;bg=tree.nodes.get("Background")
tc=new(tree,"ShaderNodeTexCoord",-1254,142)
cloud=texnoise(tree,-984,138,3.7,8,.62)
link(tree,tc,"Normal",cloud,"Vector")
sky=ramp(tree,[(.25,choose("172430","31465b","101831")),(.44,choose("43576c","879fb3","2a3355")),
              (.565,choose("899caf","d3e5ed","627599")),(.72,choose("c5ced3","ffffff","b9c6dd"))],-572,134)
link(tree,cloud,"Fac",sky,"Fac");link(tree,sky,"Color",bg,"Color")
bg.inputs["Strength"].default_value=choose(.44,.71,.37)
if args.close:
    cam=camera_at((-9.3,20.8,7.5),(-.61,12.27,7.83),45.,(-1.32,13.6,8.04))
else:
    cam=camera_at(choose((-16.9,29.7,2.1),(-23.57,28.42,3.02),(-12.63,32.8,2.42)),(0,7.97,6.83),
                  choose(29.,29.9,29.8),(-.8,12.5,8.5))
light("Sun through ash",(27,-34,25),(0,3,4),'SUN',choose(3.61,3.77,2.57),choose("ffd092","fff8e2","bac4f7"),3.9)
light("Raking key",(-14.,18,22),(0,8,6),'AREA',choose(4920,5690,4820),choose("daeafe","e0f3ff","e7e5fb"),12)
light("Cloudlight",(-20,2,15),(0,4,7),'AREA',choose(4130,5400,6500),choose("accceb","c4f6ff","899dff"),14)
light("Crest rim",(10,4,19),(0,10,6),'AREA',choose(15100,13000,19400),choose("ff9a4c","def4ff","e2caff"),7.4)
light("Lower bounce",(-4,14,2.3),(0,14,8),'AREA',choose(367,228,263),choose("ff7729","91d6fa","b58dff"),6.1)

def rock_surface(name,dark,bright,scale,wet=False):
    m=mat(name,dark,.72)
    tree=m.node_tree;p=tree.nodes.get('Principled BSDF')
    tc=new(tree,"ShaderNodeTexCoord",-1281,249)
    no=texnoise(tree,-1012,228,scale,7,.71)
    link(tree,tc,'Object',no,"Vector")
    color=ramp(tree,[(.22,dark),(.68,bright)],-712,239)
    link(tree,no,'Fac',color,'Fac')
    stone=new(tree,"ShaderNodeTexVoronoi",-972,-116);stone.feature="DISTANCE_TO_EDGE"
    stone.inputs['Scale'].default_value=scale*.77
    link(tree,tc,'Object',stone,'Vector')
    crev=ramp(tree,[(0,"242022"),(.052,"e6edef"),(.11,"ffffff")],-741,-89)
    link(tree,stone,'Distance',crev,'Fac')
    mix=new(tree,'ShaderNodeMixRGB',-363,153);mix.blend_type='MULTIPLY'
    mix.inputs[0].default_value=.68
    link(tree,color,'Color',mix,1);link(tree,crev,'Color',mix,2)
    link(tree,mix,0,p,"Base Color")
    p.inputs["Roughness"].default_value=.38 if wet else .69
    p.inputs["Specular IOR Level"].default_value=.29 if wet else .21
    detail=texnoise(tree,-688,-428,scale*21.32,6,.71)
    link(tree,tc,'Object',detail,'Vector')
    b=new(tree,'ShaderNodeBump',-381,-391);b.inputs['Distance'].default_value=.074
    b.inputs['Strength'].default_value=.51
    link(tree,detail,'Fac',b,'Height')
    b2=new(tree,'ShaderNodeBump',-117,-211)
    b2.inputs['Distance'].default_value=.145
    b2.inputs['Strength'].default_value=.51
    link(tree,b,'Normal',b2,'Normal');link(tree,mix,0,b2,'Height');link(tree,b2,'Normal',p,'Normal')
    return m
floor_mat=rock_surface("Riven basalt",choose("181b1c","475768","191821"),choose("514a43","d6dfe8","494651"),.73,True)
stones=rock_surface("Outcrops",choose("161619","293340","181922"),choose("595553","8797a3","454954"),.93)
region=rock_surface("Ridge mineral",choose("24292f","2c3b4b","191b25"),choose("625951","b5c5ce","414552"),.062)
frost=rock_surface("Snow crust","8a9aac","f5f8fc",.91)
def height_at(x,y):
    t=noise.fractal(v((x*.16,y*.16,7.3)),.65,2.1,5)*.28
    m=noise.noise(v((x*.67,y*.71,17.)))*.088
    return (t+m)*(.35+.65*min(1.,abs(x)/13.5))-.087
def terrain():
    n=187
    verts=[];f=[]
    for j in range(n):
        for i in range(n):
            x=i*.298-28
            y=j*.337-30
            z=height_at(x,y)
            if abs(x)>17:
                z-=.31*(abs(x)-17)**1.38
            if y<-18:
                z-=.57*(-18-y)**1.57
            verts.append((x,y,z))
            if i and j:
                h=j*n+i
                f.extend([(h-n-1,h-n,h),(h-n-1,h,h-1)])
    land=mesh("Paved fault",verts,f,floor_mat,ground)
    return land
land=terrain()
# Irregular fractured shelf, loose talus and gravel, built as a single mesh.
def rubble():
    pts=[];f=[];slots=[]
    for i in range(1630):
        x=R.uniform(-19,18);y=R.uniform(-11,26)
        spread=min(1,max(0,abs(x)-9)*.22)
        if i<205:
            x=R.choice([-1,1])*R.uniform(11.64,19)
            scale=R.uniform(.36,1.69)
        else:scale=.052+R.random()**4*.57+R.random()**4*spread*.91
        if x<0 and y>4 and x< -7:scale*=.27
        if abs(x-1.7)<1.45 and abs(y-18.8)<1.7:continue
        z=height_at(x,y)-.068 if abs(x)<=17 else height_at(x,y)-.31*(abs(x)-17)**1.38
        base=len(pts); sides=R.randint(5,8)
        a0=R.uniform(0,2*pi)
        ratio=R.uniform(.44,1.28)
        h=scale*R.uniform(.28,.91)
        points=[(cos(2*pi*j/sides+a0)*R.uniform(.81,1.18),sin(2*pi*j/sides+a0)*R.uniform(.88,1.16)) for j in range(sides)]
        slot=1 if ice and R.random()<.37 else 0
        for row,r in enumerate((.93,1.,.72)):
            for dx,dy in points:
                pts.append((x+scale*dx*r*.86+row*.07*scale,y+scale*dy*r*ratio,z+h*((-.42,.33,.6)[row]+dx*.24+R.random()*.25)))
        for row in range(2):
            for j in range(sides):
                ii=base+j+row*sides;jj=base+(j+1)%sides+row*sides
                f.append((ii,jj,jj+sides,ii+sides));slots.append(0)
        f.append(tuple(base+2*sides+j for j in range(sides)));slots.append(slot)
    o=mesh('Talus',pts,f,[stones,frost],ground)
    o.data.polygons.foreach_set('material_index',slots)
    beveled=o.modifiers.new("Eroded edges","BEVEL");beveled.width=.011;beveled.segments=1
rubble()
# Fine scree breaks up the silhouette of the shelf near the camera.
def gravel():
    gen=random.Random(78743)
    pts=[];q=[]
    for i in range(4250):
        x=gen.uniform(-15,10)
        y=gen.uniform(3.5,25)
        z=height_at(x,y)-.015
        w=.009+gen.random()**4*.103
        idx=len(pts)
        angle=gen.uniform(0,6.28)
        for j in range(5):
            r=gen.uniform(.68,1.26)*w
            pts.append((x+cos(angle+j*1.257)*r,y+sin(angle+j*1.257)*r*1.3,z+r*gen.uniform(-.12,.43)))
        pts.append((x+w*.18,y-.23*w,z+w*gen.uniform(.57,1.21)))
        for j in range(5):q.append((idx+j,idx+(j+1)%5,idx+5))
    mesh("Shale fragments",pts,q,stones,ground)
gravel()

def highlands():
    for iz,(dist,amp,base) in enumerate(((46.,14.,-12),(83.,23.,-14.),(147.,38.,-20.))):
        n=213;rows=46
        pts=[];f=[];slots=[]
        for j in range(rows):
            h=j/(rows-1)
            for i in range(n):
                theta=(i/(n-1)-.5)*3.82+.82
                a=theta*dist*.069
                massif=sin(theta*4.55+iz)*.42+cos(theta*11.-1.44*iz)*.18
                jag=noise.fractal(v((a,11.7+iz*9,h*.95)),.66,2.05,6)
                cliff=noise.fractal(v((a*4.8,1.54*h,3.4+iz)),.67,2.17,4)
                altitude=(massif+.76+jag*.91+cliff*.11)
                z=base+h*amp*(.85+altitude)-amp*.31
                r=dist*(.61+.38*h+.064*cliff+.044*jag)
                x=sin(theta)*r;y=3.-cos(theta)*r
                pts.append((x,y,z))
                if i and j:
                    p=j*n+i
                    f.append((p-n-1,p-n,p))
                    f.append((p-n-1,p,p-1))
                    snowy=1 if ice and h>.83+cliff*.13-jag*.13 else 0
                    slots.extend([snowy,snowy])
        o=mesh('Caldera • '+str(iz),pts,f,[region,frost],valley)
        o.data.polygons.foreach_set('material_index',slots)
highlands()
def basalt_clusters():
    pts=[];f=[];slots=[]
    # Towering, jointed walls leave an opening behind the crown for a bright silhouette.
    for theta,dist,peak in [(-.36,55,30),(.24,51,12),(1.49,46,25),(1.24,59,13),(.68,77,24)]:
        for i in range(38):
            x=dist*sin(theta)+R.uniform(-6.5,6.5);y=4-dist*cos(theta)+R.uniform(-5.4,5.4)
            b=len(pts);sides=R.randint(5,8)
            drift=R.uniform(-2.3,2.6)
            r=R.uniform(.58,2.5)
            h=peak*R.uniform(.23,1.18);a=R.uniform(0,pi)
            for t,sz in ((0,1.41),(.54,1.04),(.92,.91),(1,.68)):
                for j in range(sides):
                    angle=2*pi*j/sides+a
                    pts.append((x+cos(angle)*r*sz+t*drift+R.uniform(-.21,.21),
                             y+sin(angle)*r*sz-t*.31, -12+t*(h+12)+R.uniform(-.94,.94)))
            for layer in range(3):
                for j in range(sides):
                    u=b+layer*sides+j;w=b+layer*sides+(j+1)%sides
                    f.append((u,w,w+sides,u+sides));slots.append(0)
            f.append(tuple(b+3*sides+j for j in range(sides)));slots.append(int(ice))
    o=mesh("Hexagonal columns",pts,f,[region,frost],valley)
    o.data.polygons.foreach_set("material_index",slots)
basalt_clusters()
# Use a contained medium so the sky itself stays visible at infinity.
mist=bpy.data.materials.new("Ash and suspended ice");mist.use_nodes=True
tree=mist.node_tree;tree.nodes.clear()
output=new(tree,'ShaderNodeOutputMaterial',50,120)
vol=new(tree,"ShaderNodeVolumePrincipled",-345,76)
vol.inputs['Color'].default_value=(*pigment(choose("abb7c2","cbddea","a2a6bc")),1)
lens=new(tree,"ShaderNodeCameraData",-1230,-111)
depth=new(tree,"ShaderNodeMapRange",-910,-74)
depth.inputs["From Min"].default_value=14
depth.inputs["From Max"].default_value=62
depth.inputs["To Min"].default_value=.00052
depth.inputs["To Max"].default_value=choose(.0147,.0155,.014)
link(tree,lens,'View Distance',depth,'Value')
link(tree,depth,0,vol,'Density')
vol.inputs['Anisotropy'].default_value=.23
link(tree,vol,"Volume",output,"Volume")
bpy.ops.mesh.primitive_cube_add(size=2,location=(20,-22,16))
fog=bpy.context.object;fog.scale=(105,105,61);put(fog,air)
fog.name="Valley haze";fog.display_type="WIRE";fog.data.materials.append(mist)

# A hooded traveler gives a scale cue and a small warm light. No animation rig is attached.
cloth=mat("Mantle",choose("57331c","a14922","976125"),.88)
undersuit=mat("Wool","211f24",.97)
brass=mat("Lantern • brass","8a633a",.43,.75)
boots=mat("Leather","322721",.75)
flame=mat("Lantern • light","ffb04a",.7,0,7.7)
base=v((.53,17.27,height_at(.53,17.27)))
def blob(name,pos,radii,material,angle=(0,0,0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=18,ring_count=10,radius=1,location=base+v(pos))
    ob=bpy.context.object;ob.name=name;ob.scale=radii;ob.rotation_euler=angle
    ob.data.materials.append(material);put(ob,wanderer)
    ob.data.polygons.foreach_set("use_smooth",[True]*len(ob.data.polygons))
    return ob
def rod(name,start,end,r,material):
    a=v(start);b=v(end)
    bpy.ops.mesh.primitive_cylinder_add(vertices=9,radius=r,depth=(b-a).length,location=base+(a+b)*.5)
    ob=bpy.context.object;ob.name=name;ob.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler()
    ob.data.materials.append(material);put(ob,wanderer);return ob
for side in (-1,1):
    x=.128*side
    blob('Boot',(x*1.29,-.063+.092*side,.066),(.081,.158,.074),boots)
    rod("Boot",(x*1.29,.092*side,.09),(x*1.19,.04*side,.49),.071,boots)
    rod("Leg",(x*1.19,.04*side,.49),(x,0,.92),.092,undersuit)
    shoulder=(side*.189,.019,1.393)
    elbow=(side*.279,-.049,1.054)
    hand=(side*.369,-.19,.873)
    if side==-1:elbow=(-.343,.016,1.13);hand=(-.561,-.063,1.314)
    rod("Sleeve",shoulder,elbow,.092,cloth)
    rod("Sleeve",elbow,hand,.07,undersuit)
    blob("Mitten",hand,(.062,.064,.078),boots)
blob("Body",(0,0,1.15),(.247,.171,.41),undersuit)
blob("Hood",(.002,.026,1.663),(.148,.167,.191),cloth,(.23,0,0))
blob("Visor",(-.024,-.071,1.66),(.103,.111,.141),undersuit,(.36,0,0))
blob("Cowl",(0,.043,1.452),(.328,.26,.11),cloth)
cpts=[];q=[];width=34
for j in range(17):
    t=j/16
    for i in range(width):
        u=i/(width-1)
        a=(u-.5)*4.26
        folds=.019*sin(u*42+t*2.15)+.014*cos(u*81-t*.57)
        cpts.append(base+v(((.256+.154*t+folds)*sin(a)+t**2*.227,
                     .041+(.163+.119*t+folds)*cos(a)+.073*t+.176*t**3,1.486-1.19*t-.1*abs(sin(a))*(1-t)+t*t*(.051*cos(a*3.)+R.uniform(-.026,.026)))))
        if i and j:
            p=j*width+i;q.append((p-width-1,p-width,p,p-1))
cloak=mesh("Traveler • cloak",cpts,q,cloth,wanderer,True)
solid=cloak.modifiers.new("Hem","SOLIDIFY");solid.thickness=.009
rod("Ring",(-.561,-.063,1.314),(-.561,-.063,1.18),.008,brass)
rod("Lantern",(-.561,-.063,1.16),(-.561,-.063,.965),.071,flame)
for z in (1.16,.97):rod("Cap",(-.561,-.063,z-.019),(-.561,-.063,z+.019),.093,brass)
for a in range(4):
    x=-.561+.077*cos(a*pi/2);y=-.063+.077*sin(a*pi/2)
    rod("Struts",(x,y,1.16),(x,y,.97),.007,brass)
light("Firefly",base+v((-.544,-.072,1.06)),None,"POINT",57.,"ff9b40",.152)

# Sparse embers, snow or rain, small enough to stay in scale with the figure.
ash=mat("Weather",choose("ff882c","d5eeff","b0c8f3"),.78,0.,choose(3.1,.6,.34))
points=[];faces=[]
for i in range(choose(370,1660,1360)):
    pos=v((R.uniform(-20.,18.),R.uniform(-3,21.),R.uniform(.06,17.)))
    if fire and pos.z>9 and R.random()<.65:continue
    r=R.uniform(.004,.018)*choose(.92,1.38,.56)
    v1=v((r,0,r*.4));v2=v((.35*r,.94*r,.01))
    v3=v((r*.56,.01,r*R.uniform(1.5,2.81))) if not storm else v((-.05,.007,.25))
    a=len(points);points.extend((pos+v1,pos-v1,pos+v2,pos+v3));faces.extend([(a,a+1,a+3),(a+1,a+2,a+3),(a+2,a,a+3)])
mesh("Particles",points,faces,ash,air)
if storm:
    bolt=mat("Stormglass","c6d7ff",.7,0.,14)
    def lightning(start,length,width,count,depth):
        path=[v(start)]
        for i in range(count):
            delta=v((R.uniform(-.91,.68),R.uniform(-.69,.54),-1))
            path.append(path[-1]+delta*(length/count))
            if depth and i%5==3:
                lightning(path[-1],length*R.uniform(.18,.44),width*.37,7,depth-1)
        data=bpy.data.curves.new("Lightning","CURVE");data.dimensions='3D'
        data.bevel_depth=width;data.bevel_resolution=1
        sp=data.splines.new('POLY');sp.points.add(len(path)-1)
        for p,t in zip(sp.points,path):p.co=(*t,1)
        obj=bpy.data.objects.new('Lightning',data);air.objects.link(obj);data.materials.append(bolt)
    lightning((47,-18,47),49,.038,56,2)
    lightning((13,-49,42),40,.009,38,1)
# Open into the camera view. The modeling collections can be hidden independently.
for area in bpy.context.screen.areas if bpy.context.screen else []:
    if area.type=='VIEW_3D':
        area.spaces.active.region_3d.view_perspective='CAMERA'
        area.spaces.active.overlay.show_overlays=False
        area.spaces.active.clip_end=1000
for ob in scene.objects:ob.select_set(False)
dragon.select_set(True);bpy.context.view_layer.objects.active=dragon
scene.render.filepath=str(OUT/(args.out or k+'.png'))
if args.save:
    scene.cycles.samples=max(args.samples,40)
    scene.render.filepath='//renders/'+k+'.png'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(MODELS/(k+".blend")),compress=True)
    scene.cycles.samples=args.samples
    scene.render.filepath=str(OUT/(args.out or k+'.png'))
if not args.no_render:
    OUT.mkdir(parents=True,exist_ok=True)
    bpy.ops.render.render(write_still=True)
