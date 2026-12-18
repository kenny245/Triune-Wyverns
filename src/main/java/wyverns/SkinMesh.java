package wyverns;

import com.github.alexthe666.citadel.client.model.AdvancedModelBox;
import com.github.alexthe666.citadel.client.model.TabulaModel;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;

import java.io.BufferedInputStream;
import java.io.DataInputStream;
import java.io.IOException;
import java.util.Arrays;
import java.util.IdentityHashMap;

/**
 * Single texture and one vertex consumer per dragon. Uses joint-local positions and normals.
 * All matrices and scratch arrays are owned by the renderer and reused between draws.
 * The upstream animator remains the only writer of the Tabula rotation and pivot fields.
 */
final class SkinMesh {
    private static final float DEG = (float)(Math.PI / 180);
    private static final float[][] DEAD_FINGER_PROBES = {{0,14.5f,1.5f},{0,20.5f,4.0f},{0,26.5f,7.2f}};
    private static final int[] METALS = {0,0xc7c9c7,0xedb64f,0x5ad4dc,0xdce8f6,0xac473e,0x5685b8,0xbd7854,0x805aa5};
    private static final int[] EMPTY = {0,0,0,0};
    private static final float[] MATURITY = {0,.43f,.59f,.74f,.88f,1f};
    private final float[] breathColor;
    private final Joint[] rig;
    private final Section[] sections;
    private final float[] view = new float[12];
    private final float[] result;

    SkinMesh(TabulaModel model, String kind) throws IOException {
        breathColor=switch(kind){
            case "fire" -> new float[]{1f,.34f,.065f};
            case "ice" -> new float[]{.41f,.88f,1f};
            default -> new float[]{.67f,.53f,1f};
        };
        String resource="/assets/triunewyverns/meshes/"+kind+".twm";
        var input = SkinMesh.class.getResourceAsStream(resource);
        if (input==null) throw new IOException("Missing skin " + resource);
        try (var in = new DataInputStream(new BufferedInputStream(input))) {
            if (in.readInt()!=0x54575632) throw new IOException("Expected TWV2 skin");
            rig = new Joint[in.readUnsignedByte()];
            sections = new Section[in.readUnsignedShort()];
            var parents = new IdentityHashMap<AdvancedModelBox,float[]>();
            parents.put(null,view);
            for(int i=0;i<rig.length;i++) {
                String name = in.readUTF();
                AdvancedModelBox box = model.getCube(name);
                if (box==null || !parents.containsKey(box.getParent())) throw new IOException("Incompatible joint " + name);
                rig[i] = new Joint(box,name,parents.get(box.getParent()));
                parents.put(box,rig[i].matrix);
            }
            int max=0;
            for(int i=0;i<sections.length;i++) {
                Section s = new Section(in,rig);
                sections[i]=s;
                max=Math.max(max,s.vertexCount);
            }
            if (in.read()!=-1) throw new IOException("Trailing skin data");
            result=new float[max*6];
        }
    }
    int jointCount(){return rig.length;}

    /** Input and output are row-major 3 x 4 affine matrices. No mutation of Minecraft's pose stack. */
    private static final class Joint {
        final AdvancedModelBox box;
        final float[] matrix=new float[12], parent;
        final String name;
        final float side;
        final boolean isArm2, isFinger1, isFinger2;
        Joint(AdvancedModelBox b,String name,float[] parent) {
            this.box=b; this.name=name; this.parent=parent;
            this.side=name.contains("L") ? 1f : -1f;
            this.isArm2=name.equals("armL2") || name.equals("armR2");
            this.isFinger1=name.startsWith("finger") && name.endsWith(".1");
            this.isFinger2=name.startsWith("finger") && name.endsWith(".2");
        }
        void update(float fold,float lift,float contact,float sleeping,boolean dead,boolean trophy,float[] view) {
            float x=box.rotateAngleX, y=box.rotateAngleY, z=box.rotateAngleZ;
            float dx=box.rotationPointX,dy=box.rotationPointY,dz=box.rotationPointZ;
            if (trophy) {
                if (name.equals("Head")) {
                    System.arraycopy(view,0,matrix,0,12);
                    return;
                }
                if (!name.equals("Jaw")) return;
                x=box.defaultRotationX + DEG*4; y=box.defaultRotationY; z=box.defaultRotationZ;
                dx=box.defaultPositionX;dy=box.defaultPositionY;dz=box.defaultPositionZ;
            } else if (fold>0) {
                switch(name) {
                    case "armL1","armR1" -> {
                        // Flare elbows wider and transfer walking sway onto the tighter elbow arc.
                        x+=fold*(18*DEG-(x-box.defaultRotationX)*.51f);
                        y+=fold*(side*14*DEG-(y-box.defaultRotationY)*.46f);
                        z+=fold*(-side*2*DEG-(z-box.defaultRotationZ)*.42f);
                    }
                    case "armL2","armR2" -> {
                        // Angle forearms inward (~13 deg V-brace) so front silhouettes read dynamically.
                        x-=26*DEG*fold; y+=side*52*DEG*fold; z+=side*24*DEG*fold;
                    }
                    case "fingerL1.1","fingerR1.1" -> x+=3*DEG*fold;
                    case "fingerL2.1","fingerR2.1" -> x+=4*DEG*fold;
                    case "Neck1" -> x-=7*DEG*lift;
                    case "Neck2" -> x-=17*DEG*lift;
                    case "Neck3" -> x+=6*DEG*lift;
                    case "Head" -> x+=5*DEG*lift;
                }
            }
            float cx=(float)Math.cos(x),cy=(float)Math.cos(y),cz=(float)Math.cos(z);
            float sx=(float)Math.sin(x),sy=(float)Math.sin(y),sz=(float)Math.sin(z);
            float r00=cy*cz, r01=sx*sy*cz-cx*sz, r02=cx*sy*cz+sx*sz;
            float r10=cy*sz, r11=sx*sy*sz+cx*cz, r12=cx*sy*sz-sx*cz;
            float r20=-sy, r21=sx*cy, r22=cx*cy;
            for (int j=0;j<12;j+=4) {
                float a=parent[j],b=parent[j+1],c=parent[j+2];
                matrix[j]=a*r00+b*r10+c*r20;
                matrix[j+1]=a*r01+b*r11+c*r21;
                matrix[j+2]=a*r02+b*r12+c*r22;
                matrix[j+3]=a*dx+b*dy+c*dz+parent[j+3];
            }
            if(!trophy && contact>0 && isArm2) correctWrist(view,contact);
            if(!trophy && dead) correctDeadWing(view);
            if(!trophy && sleeping>0 && name.equals("Head")) {
                float scale2=view[1]*view[1]+view[5]*view[5]+view[9]*view[9];
                float under=Math.max(groundY(view,0,2.52f,-9.48f,scale2),
                        Math.max(groundY(view,2.43f,2.91f,-2.31f,scale2),groundY(view,-2.43f,2.91f,-2.31f,scale2)));
                float amount= Math.min(2f,Math.max(0,under-24.09f))*sleeping;
                for(int i=0;i<12;i+=4)matrix[i+3]-=amount*view[i+1];
            }
        }
        private void correctDeadWing(float[] v) {
            if (!isArm2 && !isFinger1 && !isFinger2) return;
            float scale2=v[1]*v[1]+v[5]*v[5]+v[9]*v[9];
            if (scale2<1.e-12f) return;
            float x=0,y=0,z=0,y0=-1e9f,limit;
            if (isArm2) {
                x=0; y=19.3f; z=0; y0=groundY(v,x,y,z,scale2); limit=23.35f;
            } else if (isFinger1) {
                x=0; y=17.5f; z=0; y0=groundY(v,x,y,z,scale2); limit=23.55f;
            } else {
                limit=23.65f;
                for (float[] p:DEAD_FINGER_PROBES) {
                    float h=groundY(v,p[0],p[1],p[2],scale2);
                    if (h>y0) { x=p[0]; y=p[1]; z=p[2]; y0=h; }
                }
            }
            if (y0<=limit) return;
            float sc=(float)Math.sqrt(scale2);
            float ax=v[1]/sc,ay=v[5]/sc,az=v[9]/sc;
            float dx=matrix[0]*x+matrix[1]*y+matrix[2]*z;
            float dy=matrix[4]*x+matrix[5]*y+matrix[6]*z;
            float dz=matrix[8]*x+matrix[9]*y+matrix[10]*z;
            float vert=dx*ax+dy*ay+dz*az;
            float bx=dx-vert*ax,by=dy-vert*ay,bz=dz-vert*az;
            float horiz=(float)Math.sqrt(bx*bx+by*by+bz*bz);
            if (horiz<sc*.2f) return;
            bx/=horiz; by/=horiz; bz/=horiz;
            float length=(float)Math.sqrt(vert*vert+horiz*horiz);
            double pitch=Math.atan2(vert,horiz)-Math.asin(Math.max(-.95,Math.min(.95,(vert-sc*(y0-limit))/length)));
            float sin=(float)Math.sin(pitch),cos=(float)Math.cos(pitch)-1;
            for (int j=0;j<3;j++) {
                float ex=matrix[j],ey=matrix[j+4],ez=matrix[j+8];
                float a=ex*ax+ey*ay+ez*az,b=ex*bx+ey*by+ez*bz;
                float da=cos*a-sin*b,db=sin*a+cos*b;
                matrix[j]+=da*ax+db*bx; matrix[j+4]+=da*ay+db*by; matrix[j+8]+=da*az+db*bz;
            }
        }
        private float groundY(float[] v,float x,float y,float z,float scale2){
            float d=0;
            for(int i=0;i<12;i+=4) d+=v[i+1]*(matrix[i]*x+matrix[i+1]*y+matrix[i+2]*z+matrix[i+3]-v[i+3]);
            return d/Math.max(1.e-12f,scale2);
        }

        // The new carpal hooks are longer than the old digits. Rotate both wing bones about
        // their common shoulder to keep those hooks out of the floor without stretching them.
        private void correctWrist(float[] v,float contact) {
            float scale2=v[1]*v[1]+v[5]*v[5]+v[9]*v[9];
            if (scale2<1.e-12f)return;
            float y0=groundY(v,-.262f*side,23.73f,-3.88f,scale2),x=-.262f*side,y=23.73f,z=-3.88f;
            for(int j=-1;j<=1;j+=2) {
                float xx=(j*.87f-.2f)*1.31f*side;
                float h=groundY(v,xx,23.59f,-3.065f,scale2);
                if(h>y0){x=xx;y=23.59f;z=-3.065f;y0=h;}
            }
            if(y0<24.015f)return;
            float sc=(float)Math.sqrt(scale2);
            float ax=v[1]/sc,ay=v[5]/sc,az=v[9]/sc;
            float px=parent[3],py=parent[7],pz=parent[11];
            float dx=matrix[0]*x+matrix[1]*y+matrix[2]*z+matrix[3]-px;
            float dy=matrix[4]*x+matrix[5]*y+matrix[6]*z+matrix[7]-py;
            float dz=matrix[8]*x+matrix[9]*y+matrix[10]*z+matrix[11]-pz;
            float vert=dx*ax+dy*ay+dz*az;
            float bx=dx-vert*ax,by=dy-vert*ay,bz=dz-vert*az;
            float horiz=(float)Math.sqrt(bx*bx+by*by+bz*bz);
            if(horiz<sc*.1f)return;
            bx/=horiz;by/=horiz;bz/=horiz;
            float length=(float)Math.sqrt(vert*vert+horiz*horiz);
            double pitch=Math.atan2(vert,horiz)-Math.asin(Math.max(-1,Math.min(1,(vert-sc*(y0-24.015f))/length)));
            float sin=(float)Math.sin(pitch*contact),cos=(float)Math.cos(pitch*contact)-1;
            for(int k=0;k<2;k++) {
                float[] m=k==0?parent:matrix;
                for(int j=0;j<4;j++) {
                    float ex=m[j]-(j==3?px:0),ey=m[j+4]-(j==3?py:0),ez=m[j+8]-(j==3?pz:0);
                    float a=ex*ax+ey*ay+ez*az,b=ex*bx+ey*by+ez*bz;
                    float da=cos*a-sin*b,db=sin*a+cos*b;
                    m[j]+=da*ax+db*bx;m[j+4]+=da*ay+db*by;m[j+8]+=da*az+db*bz;
                }
            }
        }
    }

    private static final class Section {
        final int rule,stage,vertexCount,horn;
        final float glow;
        final boolean flex,metal,head,crest;
        final int[] starts;
        final float[][] joints;
        final float[] links;
        final float[] uv;
        final byte[] lum;
        final float[][] pigments;
        final int[][] faces=new int[3][];

        Section(DataInputStream in, Joint[] rig) throws IOException {
            rule=in.readUnsignedByte();stage=in.readUnsignedByte();
            int flags=in.readUnsignedByte();
            flex=(flags&1)!=0;metal=(flags&2)!=0;head=(flags&4)!=0;crest=(flags&8)!=0;
            horn=(flags&16)!=0?1:(flags&32)!=0?-1:0;
            glow=(flags&64)!=0?.87f:((flags&128)!=0?.29f:0f);
            vertexCount=in.readUnsignedShort();
            for(int i=0;i<3;i++) faces[i]=new int[in.readUnsignedShort()*4];
            starts=new int[vertexCount+1];
            uv=new float[vertexCount*2];
            lum=new byte[vertexCount];
            pigments=new float[4][vertexCount*3];
            int count=0;
            float[][] bones=new float[vertexCount][];
            float[] tmp=new float[vertexCount*7];
            for(int i=0;i<vertexCount;i++) {
                uv[2*i]=in.readUnsignedShort()/65535f;
                uv[2*i+1]=in.readUnsignedShort()/65535f;
                for(float[] pigment:pigments) {
                    pigment[i*3]=in.readUnsignedByte()/255f;
                    pigment[i*3+1]=in.readUnsignedByte()/255f;
                    pigment[i*3+2]=in.readUnsignedByte()/255f;
                }
                lum[i]=in.readByte();
                int n=in.readUnsignedByte();
                if(n<1 || n>8)throw new IOException("Invalid influence count " + n);
                if (count+n>bones.length) {
                    bones=Arrays.copyOf(bones,(count+n)*2);
                    tmp=Arrays.copyOf(tmp,bones.length*7);
                }
                for(int j=0;j<n;j++,count++) {
                    int b=in.readUnsignedByte();
                    if (b>=rig.length) throw new IOException("Unknown joint index");
                    bones[count]=rig[b].matrix;
                    int k=count*7;
                    float x=in.readFloat(), y=in.readFloat(), z=in.readFloat(), weight=in.readFloat();
                    tmp[k]=x*weight;tmp[k+1]=y*weight;tmp[k+2]=z*weight;tmp[k+3]=weight;
                    float scale=weight/32767f;
                    tmp[k+4]=in.readShort()*scale;tmp[k+5]=in.readShort()*scale;tmp[k+6]=in.readShort()*scale;
                }
                starts[i+1]=count;
            }
            links=Arrays.copyOf(tmp,count*7);
            joints=Arrays.copyOf(bones,count);
            for(int[] level:faces) for(int i=0;i<level.length;i++) {
                int id=in.readUnsignedShort();
                if (id>=vertexCount)throw new IOException("Out-of-bounds vertex");
                level[i]=id;
            }
        }

        boolean visible(int age,boolean eye,boolean male,boolean skeletal,int[] armor,boolean trophy) {
            if (stage>age || (trophy&&!head))return false;
            if(rule>=4&&rule<=7)return armor[rule-4]>0;
            if(rule==10)return true;
            if (skeletal)return rule==8;
            return switch(rule) {
                case 0 -> true;
                case 1 -> eye;
                case 2 -> !eye;
                case 3 -> male;
                case 9 -> !male;
                default -> false;
            };
        }
        void transform(float[] xyz,float maturity) {
            int k=0;
            for(int i=0;i<vertexCount;i++) {
                float x=0,y=0,z=0,nx=0,ny=0,nz=0;
                for(int j=starts[i];j<starts[i+1];j++) {
                    float[] m=joints[j];
                    int t=7*j;
                    float a=links[t], b=links[t+1], c=links[t+2], w=links[t+3];
                    if(horn!=0 && maturity<1f){
                        a=a*maturity+1.74f*horn*w*(1-maturity);
                        b=b*maturity-1.75f*w*(1-maturity);
                        c=c*maturity-2.19f*w*(1-maturity);
                    }
                    x+=a*m[0]+b*m[1]+c*m[2]+w*m[3];
                    y+=a*m[4]+b*m[5]+c*m[6]+w*m[7];
                    z+=a*m[8]+b*m[9]+c*m[10]+w*m[11];
                    if (!flex) {
                        a=links[t+4];b=links[t+5];c=links[t+6];
                        nx+=a*m[0]+b*m[1]+c*m[2];
                        ny+=a*m[4]+b*m[5]+c*m[6];
                        nz+=a*m[8]+b*m[9]+c*m[10];
                    }
                }
                xyz[k++]=x;xyz[k++]=y;xyz[k++]=z;
                if (!flex) {
                    float len=1f/(float)Math.sqrt(Math.max(1.0e-20f,nx*nx+ny*ny+nz*nz));
                    xyz[k++]=nx*len;xyz[k++]=ny*len;xyz[k++]=nz*len;
                } else k+=3;
            }
        }
        void render(float[] xyz, VertexConsumer out,int level,int variant,int light,int overlay,float r,float g,float b,float alpha,
                    int[] armor,boolean dead,float maturity,float breath,float[] tintRGB) {
            int[] q=faces[level];
            if (q.length==0)return;
            if (metal && rule>=4 && rule<=7) {
                int tint=METALS[armor[rule-4]];
                r*=((tint>>16)&255)/255f; g*=((tint>>8)&255)/255f; b*=(tint&255)/255f;
            }
            transform(xyz,maturity);
            float emission=glow*breath, other=1-emission;
            float er=emission*tintRGB[0],eg=emission*tintRGB[1],eb=emission*tintRGB[2];
            if(emission>0)light=(light&0xffff0000)|Math.max(light&0xffff,16*Math.round(15f*(float)Math.sqrt(emission)));
            float[] c=pigments[variant];
            float nx=0,ny=0,nz=0;
            for(int a=0;a<q.length;a+=4) {
                if(flex) {
                    // A double-sided wing spans animated digits. Recompute its normal after skinning.
                    int u=q[a]*6, v=q[a+1]*6, w=q[a+3]*6;
                    float ux=xyz[v]-xyz[u],uy=xyz[v+1]-xyz[u+1],uz=xyz[v+2]-xyz[u+2];
                    float vx=xyz[w]-xyz[u],vy=xyz[w+1]-xyz[u+1],vz=xyz[w+2]-xyz[u+2];
                    nx=uy*vz-uz*vy; ny=uz*vx-ux*vz; nz=ux*vy-uy*vx;
                    float len=(nz<0?-1f:1f)/(float)Math.sqrt(Math.max(1.0e-20f,nx*nx+ny*ny+nz*nz));
                    nx*=len;ny*=len;nz*=len;
                }
                for(int j=a;j<a+4;j++) {
                    int i=q[j],p=6*i,h=3*i,t=2*i;
                    if(!flex){nx=xyz[p+3];ny=xyz[p+4];nz=xyz[p+5];}
                    int lit=dead||lum[i]==0 ? light : ((light & 0xffff0000) | Math.max((light&0xffff),lum[i]*16));
                    out.m_5954_(xyz[p],xyz[p+1],xyz[p+2],(c[h]*other+er)*r,(c[h+1]*other+eg)*g,(c[h+2]*other+eb)*b,alpha,
                                uv[t],uv[t+1],overlay,lit,nx,ny,nz);
                }
            }
        }
    }
    void trophy(PoseStack pose,VertexConsumer out,int light,int overlay,int stage) {
        draw(pose,out,light,overlay,1,1,1,1,stage,false,false,true,EMPTY,true,0,0,0,0,0,true,false,0);
    }
    void draw(PoseStack pose,VertexConsumer out,int light,int overlay,float r,float g,float b,float alpha,
              int stage,boolean eyes,boolean male,boolean bones,int[] armor,boolean dead,
              float fold,float lift,float contact,float sleeping,int variant,boolean trophy,boolean mounted,float breath) {
        // JOML indexes by column, row. Our affine rows use model pixels, except for
        // the translation column which is already in world units.
        var m = pose.m_85850_().m_252922_();
        view[0]=m.m00()/16; view[1]=m.m10()/16; view[2]=m.m20()/16; view[3]=m.m30();
        view[4]=m.m01()/16; view[5]=m.m11()/16; view[6]=m.m21()/16; view[7]=m.m31();
        view[8]=m.m02()/16; view[9]=m.m12()/16; view[10]=m.m22()/16; view[11]=m.m32();
        float scale2=view[0]*view[0]+view[1]*view[1]+view[2]*view[2];
        float dist2=view[3]*view[3]+view[7]*view[7]+view[11]*view[11];
        int detail=trophy?0:(dist2>330*330*scale2?2:dist2>151*151*scale2?1:0);
        float maturity=MATURITY[Math.max(1,Math.min(5,stage))];
        for(Joint joint:rig)joint.update(fold,lift,contact,sleeping,dead,trophy,view);
        for(Section part:sections) {
            if(!(mounted && part.crest) && part.visible(stage,eyes,male,bones,armor,trophy))
                part.render(result,out,detail,variant,light,overlay,r,g,b,alpha,armor,dead,maturity,breath,breathColor);
        }
    }
}
