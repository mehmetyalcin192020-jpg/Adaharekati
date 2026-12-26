# bak.py out npz... : tek renk ön izleme (3 görünüş)
import sys;sys.path.insert(0,__import__('os').environ.get('CALISMA','.')+'/as')
from parca import *
out,f=sys.argv[1:3];d=np.load(f);bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;P=d['P'];F=d['F'];Q=np.stack([P[:,0],-P[:,2],P[:,1]],1);m=bpy.data.meshes.new('a');m.from_pydata(Q.tolist(),[],F.tolist());m.polygons.foreach_set('use_smooth',[True]*len(F));m.normals_split_custom_set(np.stack([d['N'][...,0],-d['N'][...,2],d['N'][...,1]],-1).reshape(-1,3).tolist());o=bpy.data.objects.new('a',m);sc.collection.objects.link(o)
mt=bpy.data.materials.new('m');mt.use_nodes=True;b=mt.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.25,.25,.26,1);b.inputs['Roughness'].default_value=.35;m.materials.append(mt)
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.65,.7,1);L=bpy.data.lights.new('s','SUN');L.energy=4;l=bpy.data.objects.new('s',L);l.rotation_euler=(.7,.5,.6);sc.collection.objects.link(l)
c=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',c);sc.collection.objects.link(cam);sc.camera=cam;c.clip_start=.01
sc.render.engine='CYCLES';sc.cycles.samples=16;sc.cycles.use_denoising=False;sc.render.resolution_x=1000;sc.render.resolution_y=600;import os
V=[((-.35,-.45,.25),(0,.1,0),32),((.35,-.30,.18),(0,0,.0),32),((.0,-.45,.12),(0,.2,.02),40)] if len(sys.argv)<4 else eval(sys.argv[3])
from PIL import Image;I=[]
for i,(p,a,le) in enumerate(V):
    cam.location=p;cam.rotation_euler=(Vector(a)-Vector(p)).to_track_quat('-Z','Y').to_euler();c.lens=le;sc.render.filepath=f'{out}.{i}.png';bpy.ops.render.render(write_still=True);I.append(Image.open(f'{out}.{i}.png').convert('RGB'));os.remove(f'{out}.{i}.png')
o=Image.new('RGB',(1000,600*len(I)));[o.paste(m,(0,600*i)) for i,m in enumerate(I)];o.save(out)
