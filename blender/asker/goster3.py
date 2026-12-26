# goster2.py cikti tip açılar [yakın]: düz renkli hızlı görüntü
import bpy,sys,math,pickle,numpy as np
from mathutils import Vector
import colorsys,zlib
out,tip,angs,*z=sys.argv[1:];angs=[float(a) for a in angs.split(',')];d=pickle.load(open(f'{tip}-parca.pkl','rb'));bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
TK=[t.split('+') for t in __import__('os').environ['TK'].split(',')]
K={'feld':(.10,.115,.085),'haki_j':(.25,.2,.1),'deri_siyah':(.03,.03,.03),'deri_kahve':(.12,.06,.03),'migfer_feld':(.08,.09,.07),'migfer_ja':(.16,.12,.05),'cizme':(.03,.03,.03),'cizme2':(.03,.03,.03),'rugan':(.02,.02,.02),'haki':(.30,.25,.14),'kamu':(.12,.16,.07),'gri':(.10,.105,.11),'siyah':(.035,.035,.04),'ten':(.5,.3,.2),'bas':(.5,.3,.2),'kanvas':(.33,.30,.17),'bere':(.25,.02,.02),'altin':(.6,.4,.1),'pirinc':(.5,.35,.1)}
for i,a in enumerate(angs):
    c,sn=math.cos(math.radians(a)),math.sin(math.radians(a))
    for p in [q for q in d['L'] if q.get('grup') in (None,'bas',*(TK[i%len(TK)]))]:
        P=p['P'];x=P[:,0]*c+P[:,2]*sn;zz=-P[:,0]*sn+P[:,2]*c;me=bpy.data.meshes.new('q');me.from_pydata(np.stack([x+i*1.1,-zz,P[:,1]],1).tolist(),[],p['F'].tolist())
        for q in me.polygons:q.use_smooth=True
        n=p['mat'];m=bpy.data.materials.get(n)
        if not m:
            m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];col=K.get(n) or tuple(v*.25 for v in colorsys.hsv_to_rgb(zlib.crc32(n.encode())%97/97,.35,.6));b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=.65
        me.materials.append(m);sc.collection.objects.link(bpy.data.objects.new('q',me))
n=len(angs);cam=bpy.data.cameras.new('c');cam.type='ORTHO';h=float(z[0]) if z else 1.95;cy=float(z[1]) if z else .05;W=h/1.95*1.1 if z else 1.1
cam.ortho_scale=max(h,n*1.1) if not z else max(h,1.1*(n-1)+h);co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);co.location=((n-1)*.55,-10,cy);co.rotation_euler=(math.pi/2,0,0);sc.camera=co
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.55,.6,1);l=bpy.data.lights.new('l','SUN');l.energy=3.5;lo=bpy.data.objects.new('l',l);lo.rotation_euler=(.8,.5,.3);sc.collection.objects.link(lo)
sc.render.engine='CYCLES';sc.cycles.samples=10;H_=900;sc.render.resolution_y=H_;sc.render.resolution_x=int(H_*(max(h,n*1.1) if not z else max(h,1.1*(n-1)+h))/h);sc.render.filepath=out;sc.render.image_settings.file_format='JPEG';bpy.ops.render.render(write_still=True)
