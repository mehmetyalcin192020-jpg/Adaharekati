import bpy,sys,math,os
from mathutils import Vector
f,out=sys.argv[1:3];V=[tuple(map(float,a.split(','))) for a in sys.argv[3:]]
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=os.path.abspath(f));s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=True;s.render.resolution_x,s.render.resolution_y=900,900;s.view_settings.view_transform='AgX'
ad=os.environ.get('AD','')
for o in list(bpy.data.objects):
    if o.type=='MESH' and ad and not o.name.startswith(ad):bpy.data.objects.remove(o)
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;n=w.node_tree;b=n.nodes['Background'];b.inputs[0].default_value=(.55,.65,.8,1);b.inputs[1].default_value=.9
l=bpy.data.objects.new('g',bpy.data.lights.new('g','SUN'));l.data.energy=4;l.data.angle=.03;l.rotation_euler=(.8,.25,.9);s.collection.objects.link(l)
bpy.ops.mesh.primitive_plane_add(size=60);m=bpy.data.materials.new('z');m.use_nodes=True;m.node_tree.nodes[0].inputs[0].default_value=(.2,.17,.13,1);bpy.context.object.data.materials.append(m)
c=bpy.data.objects.new('c',bpy.data.cameras.new('c'));s.collection.objects.link(c);s.camera=c
for i,(a,h,d,tx,ty,tz,L) in enumerate(V):
    T=Vector((tx,-tz,ty));a=math.radians(a);c.location=T+Vector((math.sin(a)*d*math.cos(math.radians(h)),-math.cos(a)*d*math.cos(math.radians(h)),math.sin(math.radians(h))*d));c.rotation_euler=(T-c.location).to_track_quat('-Z','Y').to_euler();c.data.lens=L;s.render.filepath=f'{out}{i}.png';bpy.ops.render.render(write_still=True)
