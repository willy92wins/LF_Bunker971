import sys;sys.path.insert(0,'E:/Refugio971_R4/tmp')
from bl import *
import time,os
root,fl=sys.argv[sys.argv.index('--')+1:][:2];t=time.time()
sc=reset(64,64,int(os.environ.get('S','32')));sc.render.threads=int(os.environ.get('TH','4'))
sc.world.light_settings.distance=float(os.environ.get('D','.5'))
d=json.load(open(T/f'uv_{root}_{fl}.json'));P=[Vector((p[0],p[2],p[1])) for p in d['P']]
big=[];sm=[]
for i,f in enumerate(d['F']):
    f=f[::-1];a=(P[f[1]]-P[f[0]]).cross(P[f[2]]-P[f[0]]).length/2*(2 if len(f)==4 else 1);(big if a>.25 else sm).append(i)
def mk(n,ids):
    me=bpy.data.meshes.new(n);me.from_pydata(P,[],[d['F'][i] for i in ids]);uv=me.uv_layers.new(name='u');k=0
    for i in ids:
        for u in d['U'][i]:uv.data[k].uv=(u[0],1-u[1]);k+=1
    o=bpy.data.objects.new(n,me);sc.collection.objects.link(o);return o
B=mk('big',big);mk('small',sm)
dec=json.load(open(('E:/Refugio971_R4/tmp/r3src' if root=='r3' else 'E:/Refugio971_R4/Fuente_Koman')+'/decoracion.json',encoding='utf8'))
for r in dec['floors'][fl]:
    o=put(r['asset'],r['position'],r['yaw'])
    for s in o.data.materials:
        if s and 'glass' in s.name:o.hide_render=True
im=bpy.data.images.new('b',4096,4096,alpha=True,float_buffer=False);im.generated_color=(0,0,0,0);im.colorspace_settings.name='Non-Color'
m=bpy.data.materials.new('m');m.use_nodes=True;n=m.node_tree.nodes.new('ShaderNodeTexImage');n.image=im;N=m.node_tree;ao=N.nodes.new('ShaderNodeAmbientOcclusion');ao.samples=int(os.environ.get('S','32'));ao.inputs['Distance'].default_value=float(os.environ.get('D','.5'));em=N.nodes.new('ShaderNodeEmission');N.links.new(ao.outputs['AO'],em.inputs[0]);N.links.new(em.outputs[0],next(x for x in N.nodes if x.type=='OUTPUT_MATERIAL').inputs[0]);N.nodes.active=n;B.data.materials.append(m)
bpy.context.view_layer.objects.active=B;B.select_set(True);sc.cycles.use_denoising=False;sc.cycles.samples=4;bpy.context.view_layer.update()
sc.render.bake.margin=2;bpy.ops.object.bake(type='EMIT')
im.filepath_raw=f'E:/Refugio971_R4/tmp/ao_{root}_{fl}.png';im.file_format='PNG';im.save()
print('OK',root,fl,len(big),len(sm),round(time.time()-t,1))
