# bak2.py out ad,ad,... [el dönüşü] : yandan (iki yön) ve birinci şahıs görünüş; malzeme renkleriyle
import sys,os;S=os.environ['CALISMA']+'/';sys.path.insert(0,S+'as');from parca import *
out,ads=sys.argv[1],sys.argv[2].split(',');rot=float(sys.argv[3]) if len(sys.argv)>3 else 0
R=[(.10,.10,.105,.4,1),(.16,.065,.025,.45,0),(.005,.005,.005,.9,0),(.35,.14,.07,.35,1),(.7,.45,.15,.3,1),(.04,.045,.06,.3,1),(.055,.06,.05,.5,.6),(.03,.028,.025,.4,0),(.35,.25,.18,.8,0)]
I=[]
for ad in ads:
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;ms=[]
    for r in R:m=bpy.data.materials.new('m');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*r[:3],1);b.inputs['Roughness'].default_value=r[3];b.inputs['Metallic'].default_value=r[4];ms.append(m)
    def ob(P,F,N,mat,hid=False):
        Q=np.stack([P[:,0],-P[:,2],P[:,1]],1);m=bpy.data.meshes.new('a');m.from_pydata(Q.tolist(),[],F.tolist());[m.materials.append(x) for x in ms];m.polygons.foreach_set('material_index',mat.astype(int).tolist());m.polygons.foreach_set('use_smooth',[True]*len(F));m.normals_split_custom_set(np.stack([N[...,0],-N[...,2],N[...,1]],-1).reshape(-1,3).tolist());o=bpy.data.objects.new('a',m);sc.collection.objects.link(o);return o
    d=np.load(S+f'ws/{ad}.npz');k=d['part']!=4;ob(d['P'],d['F'][k],d['N'][k],d['mat'][k]);el=[]
    for s in 'LR':
        h=np.load(S+f'tf/kol{s}.npz');P=h['P'].copy();N=h['N'].copy()
        if s=='R' and rot:
            t=np.radians(rot);c,q=np.cos(t),np.sin(t);M=np.array([[1,0,0],[0,c,q],[0,-q,c]]);p0=np.array([0,-.045,.012]);P=(P-p0)@M.T+p0+np.array(eval(sys.argv[4]));N=N@M.T
        el.append(ob(P,h['F'],N,np.full(len(h['F']),8)))
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.7,.75,.8,1)
    for e,r in((3,(.7,.5,.6)),(2,(1.0,-.6,-2.2))):L=bpy.data.lights.new('s','SUN');L.energy=e;L.angle=.2;l=bpy.data.objects.new('s',L);l.rotation_euler=r;sc.collection.objects.link(l)
    c=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',c);sc.collection.objects.link(cam);sc.camera=cam;c.clip_start=.01;sc.render.engine='CYCLES';sc.cycles.samples=10;sc.cycles.use_denoising=True;sc.render.resolution_y=330;f=lambda q:Vector((q[0],-q[2],q[1]))
    row=[]
    for (p,a,le,W,hid) in [((.5,.12,.10),(0,-.03,.03),46,720,False),((-1.5,.25,-.2),(0,-.02,-.2),46,720,False),((-.135,.15,.36),(-.135,.02,-1),20,560,False)]:
        sc.render.resolution_x=W
        for e in el:e.hide_render=hid
        cam.location=f(p);cam.rotation_euler=(f(a)-f(p)).to_track_quat('-Z','Y').to_euler();c.lens=le;sc.render.filepath=out+f'.{ad}.png';bpy.ops.render.render(write_still=True);row.append(Image.open(sc.render.filepath).convert('RGB'))
    os.remove(sc.render.filepath);I.append(row)
o=Image.new('RGB',(2000,330*len(I)))
for j,r in enumerate(I):
    x=0
    for m in r:o.paste(m,(x,330*j));x+=m.width
o.save(out)
