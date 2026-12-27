import bpy, math, sys, time, argparse
from mathutils import Vector, Matrix
A=argparse.ArgumentParser()
A.add_argument('--shot',default='hero');A.add_argument('--frames',default='0');A.add_argument('--n',type=int,default=192)
A.add_argument('--w',type=int,default=1920);A.add_argument('--h',type=int,default=1080);A.add_argument('--pct',type=int,default=100)
A.add_argument('--spp',type=int,default=48);A.add_argument('--out',default='out');a=A.parse_args()
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene;S.render.engine='CYCLES'
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL';p.get_devices()
for d in p.devices:d.use=d.type=='METAL'
C=S.cycles;C.device='GPU';C.samples=a.spp;C.use_adaptive_sampling=True;C.adaptive_threshold=.03;C.use_denoising=True;C.denoiser='OPENIMAGEDENOISE'
try:C.denoising_use_gpu=True
except Exception:pass
C.max_bounces=6;C.glossy_bounces=4;C.diffuse_bounces=2;C.transmission_bounces=6;C.caustics_reflective=False;C.caustics_refractive=False;C.sample_clamp_indirect=4
S.render.use_persistent_data=True
S.render.resolution_x=a.w;S.render.resolution_y=a.h;S.render.resolution_percentage=a.pct
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in(1,3,5)];return tuple(x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4 for x in c)+(1,)
def nail(name,W=.30,H=.13,L=1.0,curve=.16,nu=20,nv=40):
    V=[];F=[];vv=[]
    for j in range(nv+1):
        v=.5-.5*math.cos(math.pi*j/nv);v=.002+.988*v
        w=W*(1-(1-min(v/.22,1))**2)**.5
        t=max(0,(v-.42)/.58);w*=(1-t**2.1)**.72*(1-.03*math.sin(v*3))
        for i in range(nu+1):
            u=-1+2*i/nu;th=u*1.15
            V.append((w*math.sin(th)/math.sin(1.15),v*L,H*(math.cos(th)-1)*(w/W)**.8-curve*(v-.35)**2));vv.append(v)
    for j in range(nv):
        for i in range(nu):
            q=j*(nu+1)+i;F.append((q,q+1,q+nu+2,q+nu+1))
    m=bpy.data.meshes.new(name);m.from_pydata(V,[],F)
    at=m.attributes.new('v','FLOAT','POINT');at.data.foreach_set('value',vv)
    for f in m.polygons:f.use_smooth=True
    return m
def mat(name,base,tip=None,tipat=.74,metal=0,rough=.16,sss=.15,trans=0,glit=0,tipmetal=0,base2=None):
    m=bpy.data.materials.new(name);m.use_nodes=True;N=m.node_tree.nodes;K=m.node_tree.links;b=N['Principled BSDF']
    b.inputs['Roughness'].default_value=rough;b.inputs['Coat Weight'].default_value=1;b.inputs['Coat Roughness'].default_value=.025
    b.inputs['Subsurface Weight'].default_value=sss;b.inputs['Subsurface Scale'].default_value=.06;b.inputs['Metallic'].default_value=metal;b.inputs['Transmission Weight'].default_value=trans
    at=N.new('ShaderNodeAttribute');at.attribute_name='v';r=N.new('ShaderNodeValToRGB');K.new(at.outputs['Fac'],r.inputs[0]);K.new(r.outputs[0],b.inputs['Base Color'])
    e=r.color_ramp.elements;e[0].color=lin(base2 or base);e[0].position=.15;e[1].color=lin(base);e[1].position=.6
    if tip:
        x=e.new(tipat);x.color=lin(base);x=e.new(tipat+.012);x.color=lin(tip)
        if tipmetal:
            mr=N.new('ShaderNodeValToRGB');K.new(at.outputs['Fac'],mr.inputs[0]);mr.color_ramp.elements[0].position=tipat;mr.color_ramp.elements[1].position=tipat+.012;K.new(mr.outputs[0],b.inputs['Metallic'])
    if glit:
        vo=N.new('ShaderNodeTexVoronoi');vo.inputs['Scale'].default_value=90;co=N.new('ShaderNodeTexCoord');K.new(co.outputs['Object'],vo.inputs['Vector'])
        bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=glit;K.new(vo.outputs['Color'],bp.inputs['Height']);K.new(bp.outputs[0],b.inputs['Normal'])
    return m
def obj(name,me,ma):
    o=bpy.data.objects.new(name,me);S.collection.objects.link(o)
    if ma and not me.materials:me.materials.append(ma)
    return o
def thick(o,t=.022):
    s=o.modifiers.new('s','SOLIDIFY');s.thickness=t;s.offset=-1;s.use_even_offset=False

def area(loc,to,sx,sy,e,col=(1,1,1)):
    l=bpy.data.lights.new('l','AREA');l.shape='RECTANGLE';l.size=sx;l.size_y=sy;l.energy=e;l.color=col
    o=bpy.data.objects.new('l',l);S.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return o
def camera(loc,to,lens,f=None,focus=None):
    c=bpy.data.cameras.new('c');c.lens=lens;o=bpy.data.objects.new('c',c);S.collection.objects.link(o);o.location=loc
    o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();S.camera=o
    if f:c.dof.use_dof=True;c.dof.aperture_fstop=f;c.dof.focus_distance=(Vector(focus)-Vector(loc)).length
    return o
W=bpy.data.worlds.new('w');S.world=W;W.use_nodes=True;bg=W.node_tree.nodes['Background']
N=12
cols=[('#43020f',None),('#5a0418',None),('#7d0620',None),('#a60a2b',None),('#cf1238',None),('#e8375a',None),('#f26d86',None),('#f7a0ae','#fff6f0'),('#fbd0d2','#d9a441')]
rings=[]
def flower():
    root=bpy.data.objects.new('root',None);S.collection.objects.link(root)
    R=len(cols)
    for k,(c,t) in enumerate(cols):
        x=k/(R-1);L=.42+1.2*x**.8
        me=nail(f'n{k}',W=L*(.215-.025*x),H=L*(.13-.03*x),L=L,curve=L*(.02+.16*x) if k>2 else -L*.12)
        ma=mat(f'm{k}',c,t,.80,tipmetal=1 if t=='#d9a441' else 0,base2=cols[max(0,k-1)][0],sss=.1+.1*x)
        for i in range(N):
            o=obj(f'p{k}_{i}',me,ma);thick(o,.02);o.parent=root;rings.append((o,k,i,x))
    return root
def pose(root,ph):
    tau=2*math.pi
    root.rotation_euler=(0,0,ph*tau/N)
    for o,k,i,x in rings:
        el=math.radians(88-79*x**.78)+math.radians(4.2-1.2*x)*math.sin(tau*ph-x*2.6)
        az=tau*(i+.5*(k%2))/N
        r=.035+.24*x;z=.50-.40*x
        # local: y along nail, z = outer (convex) normal faces up/inward
        M=Matrix.Rotation(az,4,'Z')@Matrix.Translation((0,r,z))@Matrix.Rotation(el,4,'X')
        o.matrix_local=M
def liquid():
    n=300;sz=16;V=[];F=[]
    import array
    rr=[]
    for j in range(260):
        r=.02+15*(j/259)**1.7
        for i in range(120):
            t=2*math.pi*i/120;V.append((r*math.cos(t),r*math.sin(t),0));rr.append(r)
    for j in range(259):
        for i in range(120):F.append((j*120+i,(j+1)*120+i,(j+1)*120+(i+1)%120,j*120+(i+1)%120))
    m=bpy.data.meshes.new('liq');m.from_pydata(V,[],F)
    for f in m.polygons:f.use_smooth=True
    ma=bpy.data.materials.new('liq');ma.use_nodes=True;b=ma.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=lin('#0b4a36');b.inputs['Roughness'].default_value=.07;b.inputs['Coat Weight'].default_value=1;b.inputs['Coat Roughness'].default_value=.01
    return obj('liq',m,ma),rr
def ripple(o,rr,ph):
    co=[0]*(3*len(rr));o.data.vertices.foreach_get('co',co)
    for i,r in enumerate(rr):
        co[3*i+2]=.020*math.sin(5.2*r-2*math.pi*2*ph)*math.exp(-r*.32)*min(1,r/1.2)
    o.data.vertices.foreach_set('co',co);o.data.update()

import os;os.makedirs(a.out,exist_ok=True)
S.render.film_transparent=True;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA'
bg.inputs[0].default_value=(.9,1,.95,1);bg.inputs[1].default_value=.35
area((-2.2,.6,3),(0,.5,0),.5,3.6,150);area((2.4,1.2,2.2),(0,.5,0),.25,3,60);area((0,-3,3),(0,.4,0),3,1,45)
def noisecol(m,c1,c2,scale=2.2,dist=2.5,lo=.42,hi=.58):
    N=m.node_tree.nodes;K=m.node_tree.links;n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Distortion'].default_value=dist
    co=N.new('ShaderNodeTexCoord');K.new(co.outputs['Object'],n.inputs['Vector']);r=N.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=lo;r.color_ramp.elements[1].position=hi
    r.color_ramp.elements[0].color=lin(c1);r.color_ramp.elements[1].color=lin(c2);K.new(n.outputs[0],r.inputs[0]);K.new(r.outputs[0],N['Principled BSDF'].inputs['Base Color'])
def M_(n):
    if n=='rose':return mat(n,'#e8506f',base2='#f7b3bd')
    if n=='jelly':m=mat(n,'#ff7fb0',trans=.75,rough=.04,sss=0);return m
    if n=='lemon':return mat(n,'#f6cf22',base2='#fbe98a')
    if n=='matcha':return mat(n,'#86a23a',base2='#b9cb7a')
    if n=='lavender':return mat(n,'#9a83cf',base2='#cdbfea')
    if n=='cbd':return mat(n,'#1d6b45',base2='#4d9a6c')
    if n=='coffee':m=mat(n,'#6b3d22');noisecol(m,'#4d2915','#f1dfc6',1.6,3.2);return m
    if n=='detox':return mat(n,'#1b1d20',glit=.25,rough=.25)
    if n=='gold':return mat(n,'#e0a83c',metal=1,rough=.2,glit=.10)
    if n=='cherry':return mat(n,'#c60f34',base2='#8d0a24')
    if n=='french':return mat(n,'#f3a9b3',tip='#fff6f0',tipat=.76)
    if n=='goldtip':return mat(n,'#f8c4c8',tip='#d9a441',tipat=.76,tipmetal=1)
S.render.resolution_percentage=100
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);S.collection.objects.link(co);S.camera=co
cam.type='ORTHO';co.location=(0,.5,5)
me0=None
for n in ['rose','jelly','lemon','matcha','lavender','cbd','coffee','detox','gold']:
    cam.ortho_scale=1.06;S.render.resolution_x=400;S.render.resolution_y=880
    me=nail(n,W=.215,H=.17,curve=.05);o=obj(n,me,M_(n));thick(o,.02);o.rotation_euler=(math.radians(0),0,0)
    S.render.filepath=os.path.abspath(f'{a.out}/s_{n}.png');bpy.ops.render.render(write_still=True);bpy.data.objects.remove(o);print('FRAME',n,flush=True)
for n,rot in [('cherry',(35,40,-35)),('french',(-20,-38,28)),('goldtip',(25,-30,70)),('rose',(-30,35,150))]:
    cam.ortho_scale=1.25;S.render.resolution_x=S.render.resolution_y=640
    me=nail(n+'f',W=.23,H=.18,curve=.22);o=obj(n,me,M_(n));thick(o,.022);o.location=(0,.5,0)
    R=Matrix.Rotation(math.radians(rot[2]),4,'Z')@Matrix.Rotation(math.radians(rot[0]),4,'X')@Matrix.Rotation(math.radians(rot[1]),4,'Y')
    o.matrix_world=Matrix.Translation((0,.5,0))@R@Matrix.Translation((0,-.5,0.05))
    S.render.filepath=os.path.abspath(f'{a.out}/f_{n}.png');bpy.ops.render.render(write_still=True);bpy.data.objects.remove(o);print('FRAME',n,flush=True)
