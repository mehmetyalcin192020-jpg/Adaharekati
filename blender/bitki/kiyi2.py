# kıyı kayası: 772 bin üçgenli taramadan sade modele Cycles ile renk, normal ve gölge pişir
import sys,os,urllib.request;sys.path.insert(0,'tools')
import bpy,numpy as np
from gltf import *
n='coast_rocks_05';S=2048
for m,k in(('diff','diff'),('nor_gl','nor_gl')):
    f=f'dl/ph4k/{n}/textures/{n}_{m}_4k.jpg'
    if not os.path.exists(f):open(f,'wb').write(urllib.request.urlopen(urllib.request.Request(f'https://dl.polyhaven.org/file/ph-assets/Models/jpg/4k/{n}/{n}_{k}_4k.jpg',headers={'User-Agent':'asset-fetch/1.0'}),timeout=50).read())
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=os.path.abspath(f'dl/ph4k/{n}/{n}.gltf'))
hi=[o for o in bpy.data.objects if o.type=='MESH'][0]
for t in hi.data.materials[0].node_tree.nodes:
    if t.type=='TEX_IMAGE':
        for m in('diff','nor_gl'):
            if m in t.image.name:cs=t.image.colorspace_settings.name;t.image=bpy.data.images.load(os.path.abspath(f'dl/ph4k/{n}/textures/{n}_{m}_4k.jpg'));t.image.colorspace_settings.name=cs
bpy.ops.object.select_all(action='DESELECT');hi.select_set(True);bpy.context.view_layer.objects.active=hi;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
bpy.ops.object.duplicate();lo=bpy.context.object;bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.remove_doubles(threshold=1e-4);bpy.ops.object.mode_set(mode='OBJECT')
t=sum(len(p.vertices)-2 for p in lo.data.polygons);m=lo.modifiers.new('d','DECIMATE');m.ratio=36000/t;m.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d')
bpy.ops.object.shade_smooth();bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.002);bpy.ops.object.mode_set(mode='OBJECT')
mt=bpy.data.materials.new('lo');mt.use_nodes=True;lo.data.materials.clear();lo.data.materials.append(mt);tx=mt.node_tree.nodes.new('ShaderNodeTexImage');mt.node_tree.nodes.active=tx
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.world=bpy.data.worlds.new('w');s.world.light_settings.distance=.9;b=s.render.bake;b.use_selected_to_active=True;b.cage_extrusion=.06;b.max_ray_distance=.15;b.margin=10
hi.select_set(True);lo.select_set(True);bpy.context.view_layer.objects.active=lo;R={}
for ty,smp in(('DIFFUSE',2),('NORMAL',6),('AO',24)):
    im=bpy.data.images.new(ty,S,S,is_data=ty!='DIFFUSE');tx.image=im;s.cycles.samples=smp
    bpy.ops.object.bake(type=ty,pass_filter={'COLOR'} if ty=='DIFFUSE' else set(),use_selected_to_active=True,cage_extrusion=.06,max_ray_distance=.15,margin=10);im.filepath_raw=os.path.abspath(f'bk/kiyi_{ty}.png');im.file_format='PNG';im.save();R[ty]=np.asarray(Image.open(f'bk/kiyi_{ty}.png').convert('RGB'));print(ty,R[ty].mean())
me=lo.data;me.calc_loop_triangles();T=np.array([t.loops[:] for t in me.loop_triangles]);lv=np.array([l.vertex_index for l in me.loops]);P=np.array([v.co[:] for v in me.vertices])[lv][T].reshape(-1,3);N=np.array([c.vector[:] for c in me.corner_normals])[T].reshape(-1,3);uv=np.array([u.uv[:] for u in me.uv_layers.active.data])[T].reshape(-1,2);uv[:,1]=1-uv[:,1]
c=lambda a:np.stack([a[:,0],a[:,2],-a[:,1]],1);P,N=c(P),c(N);f,t=weld(P,N,uv)
ao=R['AO'][...,0].astype(float);orm=np.stack([ao*.9+25,np.full_like(ao,225),np.zeros_like(ao)],-1)
g=G();m=g.mat('kiyi',webp(R['DIFFUSE'],'kiyi_renk',S,82),webp(R['NORMAL'],'kiyi_normal',S,82),webp(orm,'kiyi_orm',1024,82));g.node('kiyi',[g.prim(P[f],N[f],uv[f],t,m)]);print(P.min(0),P.max(0));g.save('kiyi')
