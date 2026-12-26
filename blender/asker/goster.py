# goster.py cikti.png [açı,..] npz:önek ... : kil render (P,F)
import bpy,sys,math,numpy as np
from mathutils import Vector
out,angs,*L=sys.argv[1:];angs=[float(a) for a in angs.split(',')];bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
m=bpy.data.materials.new('m');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.35,.33,.28,1);b.inputs['Roughness'].default_value=.8
for i,a in enumerate(angs):
    for s in L:
        f,k=s.split(':');d=np.load(f,allow_pickle=True);P=d[k+'P'];F=d[k+'F'];c,sn=math.cos(math.radians(a)),math.sin(math.radians(a));x=P[:,0]*c+P[:,2]*sn;z=-P[:,0]*sn+P[:,2]*c
        me=bpy.data.meshes.new('q');me.from_pydata(np.stack([x+i*1.15,-z,P[:,1]],1).tolist(),[],F.tolist());[setattr(p,'use_smooth',True) for p in me.polygons];o=bpy.data.objects.new('q',me);o.data.materials.append(m);sc.collection.objects.link(o)
n=len(angs);cam=bpy.data.cameras.new('c');cam.type='ORTHO';cam.ortho_scale=max(1.9,n*1.15);co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);co.location=((n-1)*.575,-10,.06);co.rotation_euler=(math.pi/2,0,0);sc.camera=co
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.4,.45,1)
l=bpy.data.lights.new('l','SUN');l.energy=3.5;lo=bpy.data.objects.new('l',l);lo.rotation_euler=(.8,.5,.3);sc.collection.objects.link(lo)
sc.render.engine='CYCLES';sc.cycles.samples=12;sc.render.resolution_x=n*520;sc.render.resolution_y=int(1.8/1.15*520);sc.render.filepath=out;sc.render.image_settings.file_format='JPEG';bpy.ops.render.render(write_still=True)
