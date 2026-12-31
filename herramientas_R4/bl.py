import bpy,json,math,sys
from pathlib import Path
from mathutils import Matrix,Vector
T=Path('E:/Refugio971_R4/tmp')
_m={}
def mat(tex,rv=''):
    tex=tex.lower().replace('\\','/').lstrip('/');k=(tex,rv.lower())
    if k in _m:return _m[k]
    m=bpy.data.materials.new(tex.split('/')[-1] or 'none');m.use_nodes=True;n=m.node_tree;b=next(x for x in n.nodes if x.type=='BSDF_PRINCIPLED');b.inputs['Roughness'].default_value=.75
    p=T/'tex'/(tex.replace('/','__')[:-4]+'.png')
    if p.exists():
        i=n.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(str(p),check_existing=True);n.links.new(i.outputs[0],b.inputs['Base Color'])
        if tex.endswith('_ca.paa'):n.links.new(i.outputs[1],b.inputs['Alpha'])
    else:b.inputs['Base Color'].default_value=(.3,.3,.3,1)
    _m[k]=m;return m
def mesh(name,P,F):
    me=bpy.data.meshes.new(name);me.from_pydata([(p[0],p[2],p[1]) for p in P],[],[f[0][::-1] for f in F])
    uv=me.uv_layers.new(name='uv');s={}
    li=0
    for pi,f in enumerate(F):
        k=mat(f[2],f[3])
        if k.name not in s:s[k.name]=len(s);me.materials.append(k)
        me.polygons[pi].material_index=s[k.name]
        for u in f[1][::-1]:
            uv.data[li].uv=(u[0],1-u[1]);li+=1
    return me
_lib={}
def lib(stem):
    if stem not in _lib:
        d=json.load(open(T/'mlod'/stem/'m.json'));_lib[stem]=mesh(stem,d['P'],d['F'])
    return _lib[stem]
def put(stem,pos,yaw,**k):
    o=bpy.data.objects.new(stem,lib(stem));bpy.context.scene.collection.objects.link(o)
    o.location=pos;o.rotation_euler=(0,0,math.radians(yaw));return o
def reset(w=960,h=540,s=24,world=.6):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=s;sc.cycles.use_denoising=True;sc.cycles.max_bounces=3
    sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.threads_mode='FIXED';sc.render.threads=7;sc.view_settings.view_transform='Standard';sc.render.image_settings.file_format='JPEG'
    sc.world=bpy.data.worlds.new('w');sc.world.use_nodes=True;sc.world.node_tree.nodes['Background'].inputs[0].default_value=(world,)*3+(1,)
    return sc
def shot(eye,tgt,out,lens=20,ortho=None):
    c=bpy.data.cameras.new('c');c.lens=lens;c.clip_start=.02;o=bpy.data.objects.new('c',c);bpy.context.scene.collection.objects.link(o)
    if ortho:c.type='ORTHO';c.ortho_scale=ortho
    o.location=eye;o.rotation_euler=(Vector(tgt)-Vector(eye)).to_track_quat('-Z','Y').to_euler();sc=bpy.context.scene;sc.camera=o;sc.render.filepath=str(out);bpy.ops.render.render(write_still=True)
def lamp(p,e=60,r=.4):
    l=bpy.data.lights.new('l','POINT');l.energy=e;l.shadow_soft_size=r;o=bpy.data.objects.new('l',l);bpy.context.scene.collection.objects.link(o);o.location=p
