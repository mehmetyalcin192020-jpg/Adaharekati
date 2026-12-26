# kapak.py <genişlik> <örnek> <katman: hep|arka|asker> <çıktı.exr> [silah] : ana menü görseli
import bpy,sys,json,zlib,base64,os,math,numpy as np;from mathutils import Matrix,Vector,Euler
W,SP,KAT,CIK=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],sys.argv[4];SIL=sys.argv[5] if len(sys.argv)>5 else 'pompali';TIP=os.environ.get('TIP','gunner')
A='/home/user/ada-harekati/public/assets/';HERE=os.path.dirname(os.path.abspath(__file__))+'/'
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=SP;sc.cycles.use_denoising=True;sc.cycles.max_bounces=6;sc.cycles.transparent_max_bounces=24;sc.cycles.sample_clamp_indirect=4;sc.render.resolution_x=W;sc.render.resolution_y=W*9//16;sc.view_settings.view_transform='Raw'
def model(yol):
    d=os.path.dirname(A+yol)+'/';j=json.load(open(A+yol+'.gltf.json'));b=j['buffers'][0]
    if 'z' in b:b['uri']='data:application/octet-stream;base64,'+base64.b64encode(zlib.decompress(base64.b64decode(b.pop('z')))).decode()
    for i in j.get('images',[]):i['uri']='data:image/webp;base64,'+base64.b64encode(open(d+i['uri'],'rb').read()).decode()
    p=HERE+'g/'+yol.replace('/','_')+'.gltf';json.dump(j,open(p,'w'));bpy.ops.import_scene.gltf(filepath=p);return list(bpy.context.selected_objects)
def img(f,data=False):
    i=bpy.data.images.load(f);i.colorspace_settings.name='Non-Color' if data else 'sRGB';return i
def pbr(ad,on,koyu=1,bump=1.):
    m=bpy.data.materials.new(ad);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;b=n['Principled BSDF']
    def t(s,d):x=n.new('ShaderNodeTexImage');x.image=img(on+s+'.webp',d);return x
    c=t('_renk',0);l.new(c.outputs[0],b.inputs['Base Color']);o=t('_orm',1);s=n.new('ShaderNodeSeparateColor');l.new(o.outputs[0],s.inputs[0]);l.new(s.outputs[1],b.inputs['Roughness']);l.new(s.outputs[2],b.inputs['Metallic'])
    q=t('_normal',1);k=n.new('ShaderNodeNormalMap');k.inputs[0].default_value=bump;l.new(q.outputs[0],k.inputs[1]);l.new(k.outputs[0],b.inputs['Normal']);return m
ASK=[]
def asker(tip,yer=(0,0,0),don=0,sil=SIL):
    d=json.load(open(HERE+tip+'.json'));R=Matrix.Translation(yer)@Matrix.Rotation(don,4,'Z');L=[];mats={'ten':A+'models/'+tip+'_yuz',tip:A+'models/'+tip}
    for m in d['m']:
        P=np.array(m['P']).reshape(-1,3);N=np.array(m['N']).reshape(-1,3);U=np.array(m['U']).reshape(-1,2);F=np.array(m['I']).reshape(-1,3);P=np.stack([P[:,0],-P[:,2],P[:,1]],1);N=np.stack([N[:,0],-N[:,2],N[:,1]],1);U[:,1]=1-U[:,1]
        me=bpy.data.meshes.new(m['ad']);me.from_pydata(P.tolist(),[],F.tolist());uv=me.uv_layers.new();uv.data.foreach_set('uv',U[F].astype('f4').ravel());me.polygons.foreach_set('use_smooth',[True]*len(F));N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9;me.normals_split_custom_set_from_vertices(N.tolist())
        o=bpy.data.objects.new(m['ad'],me);sc.collection.objects.link(o);o.matrix_world=R;k=m['mat']+tip
        me.materials.append(bpy.data.materials.get(k) or pbr(k,mats[m['mat']]));L.append(o)
    C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)));G=Matrix(np.array(d['gun']).reshape(4,4).T.tolist())
    M=R@C@G@C.inverted()
    for o in model('models/'+sil):
        if o.name.startswith('fisek'):bpy.data.objects.remove(o);continue
        if o.parent is None:o.matrix_world=M@o.matrix_world
        if o.type=='MESH':L.append(o)
    return L
ASK=asker(TIP,don=float(os.environ.get('DON','-.075')))
# --- ortam
DUN=[]
def koy(yol,yer,don,olc=1,egik=(0,0),yanik=.6,ad=None):
    for o in model('story/'+yol):
        if ad and o.name.split('.')[0]!=ad:bpy.data.objects.remove(o);continue
        if o.parent is None:o.matrix_world=Matrix.Translation(yer)@Euler((egik[0],egik[1],don)).to_matrix().to_4x4()@Matrix.Scale(olc,4)@o.matrix_world
        DUN.append(o)
        for s in getattr(o,'material_slots',[]):
            m=s.material
            if m.get('y'):continue
            m['y']=1;b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');i=b.inputs['Base Color']
            if i.links:h=m.node_tree.nodes.new('ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=.45;h.inputs['Value'].default_value=yanik;src=i.links[0].from_socket;m.node_tree.links.new(src,h.inputs['Color']);m.node_tree.links.new(h.outputs[0],i)
koy('kamyon',(6.2,13.5,0),2.2,1,(0,.05));koy('tank',(-5.6,13,0),.75,1);koy('yikik1',(19,34,0),.4);koy('yikik3',(-9,31,0),.9);koy('direk',(0,0,0),0) if 0 else None;koy('yikik2',(-17,27,0),-.3);koy('araba',(-2.9,7.6,0),-.6,1,(.04,0));koy('bariyer',(2.6,6.2,0),.35,1);koy('parca',(-3.6,5.2,0),1,ad='kirpi');koy('parca',(3.4,6.6,0),.4,ad='kirpi');koy('parca',(-.4,9.6,0),2.,ad='kirpi')
bpy.context.view_layer.update()
for o in DUN:
    if o.type=='MESH':B=[o.matrix_world@Vector(c) for c in o.bound_box];print('KUTU',o.name,[round(min(b[i] for b in B),1) for i in range(3)],[round(max(b[i] for b in B),1) for i in range(3)])
if KAT=='kutu':sys.exit()
for x,y in((-9,20),(8,16)):koy('lastik',(x,y,0),1)
bpy.ops.mesh.primitive_grid_add(x_subdivisions=400,y_subdivisions=400,size=90,location=(0,34,0));z=bpy.context.object;DUN.append(z)
P=np.array([v.co[:] for v in z.data.vertices]);g=np.random.default_rng(4);h=np.zeros(len(P))
for i in range(60):
    k=g.uniform(.2,5);a=g.uniform(0,6.28);h+=np.sin((P[:,0]*math.cos(a)+P[:,1]*math.sin(a))*k+g.uniform(0,6.28))*.012/k**.8
z.data.vertices.foreach_set('co',np.column_stack([P[:,:2],h-.03]).astype('f4').ravel());z.data.polygons.foreach_set('use_smooth',[True]*len(z.data.polygons))
m=bpy.data.materials.new('yer');m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;b=n['Principled BSDF'];c=n.new('ShaderNodeTexCoord');mp=n.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(.45,.45,.45);l.new(c.outputs['Object'],mp.inputs[0])
t=n.new('ShaderNodeTexImage');t.image=img(A+'tex/orman_renk.webp');l.new(mp.outputs[0],t.inputs[0]);hs=n.new('ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=.4;hs.inputs['Value'].default_value=.33;l.new(t.outputs[0],hs.inputs['Color']);l.new(hs.outputs[0],b.inputs['Base Color'])
t=n.new('ShaderNodeTexImage');t.image=img(A+'tex/orman_normal.webp',1);l.new(mp.outputs[0],t.inputs[0]);k=n.new('ShaderNodeNormalMap');k.inputs[0].default_value=1.4;l.new(t.outputs[0],k.inputs[1]);l.new(k.outputs[0],b.inputs['Normal'])
ns=n.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=.55;l.new(c.outputs['Object'],ns.inputs[0]);r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.42;r.color_ramp.elements[0].color=(.08,.08,.08,1);r.color_ramp.elements[1].position=.6;r.color_ramp.elements[1].color=(.8,.8,.8,1);l.new(ns.outputs[0],r.inputs[0]);l.new(r.outputs[0],b.inputs['Roughness']);z.data.materials.append(m)
# ateş, duman ve patlama levhaları (benzetimden): öncarpımlı renk -> ışıma + saydamlık
def levha(ad,yer,boy,guc=1.,ters=False,kis=1.):
    f=HERE+ad+'.npy'
    p=np.load(f).astype('f4');p=p[:,::-1] if ters else p;H,w=p.shape[:2];i=bpy.data.images.get(ad+str(ters)) or bpy.data.images.new(ad+str(ters),w,H,alpha=True,float_buffer=True)
    q=p.copy();q[...,3]=1;al=bpy.data.images.new('a'+ad+str(ters),w,H,float_buffer=True);i.colorspace_settings.name=al.colorspace_settings.name='Non-Color';i.pixels.foreach_set(q[::-1].ravel());a=np.repeat(p[...,3:],4,2);a[...,3]=1;al.pixels.foreach_set(a[::-1].ravel());i.pack();al.pack()
    bpy.ops.mesh.primitive_plane_add(size=1);o=bpy.context.object;d=Vector(yer)-Vector(CAM);o.matrix_world=Matrix.Translation((yer[0],yer[1],yer[2]+boy/2))@Matrix.Rotation(-math.atan2(d.x,d.y),4,'Z')@Matrix.Rotation(math.pi/2,4,'X')@Matrix.Diagonal((boy*w/H*kis,boy,1,1))
    m=bpy.data.materials.new(ad);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;n.clear();T=[]
    for im in(i,al):x=n.new('ShaderNodeTexImage');x.image=im;x.extension='CLIP';T.append(x)
    e=n.new('ShaderNodeEmission');e.inputs[1].default_value=guc;l.new(T[0].outputs[0],e.inputs[0]);tr=n.new('ShaderNodeBsdfTransparent');iv=n.new('ShaderNodeInvert');l.new(T[1].outputs[0],iv.inputs['Color']);l.new(iv.outputs[0],tr.inputs[0]);ad_=n.new('ShaderNodeAddShader');l.new(e.outputs[0],ad_.inputs[0]);l.new(tr.outputs[0],ad_.inputs[1]);u=n.new('ShaderNodeOutputMaterial');l.new(ad_.outputs[0],u.inputs[0]);o.data.materials.append(m);DUN.append(o)
CAM=(-.34,-1.62,1.37)
def P_(ad,*a,**k):
    if os.path.exists(HERE+ad+'.npy'):levha(ad,*a,**k)
P_('p1',(4.6,34,3.),17,.62);P_('p2',(-13.5,48,5.),17,.6,True);P_('a1',(5.6,10.6,.4),9.5,1.25);P_('a2',(-7.2,15.6,1.2),13,1.1,True);P_('a1',(-15,33,0),27,.8,True);P_('a2',(17,36,0),30,.75);P_('a1',(-2.7,8.6,.7),5.6,1.05,True);P_('a1',(1.5,24,0),13,.8,True)
# gök: alacakaranlık + sis
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;n=w.node_tree.nodes;l=w.node_tree.links;bg=n['Background'];c=n.new('ShaderNodeTexCoord');s=n.new('ShaderNodeSeparateXYZ');l.new(c.outputs['Generated'],s.inputs[0]);r=n.new('ShaderNodeValToRGB');E=r.color_ramp.elements;E[0].position=.0;E[0].color=(.30,.115,.045,1);E[1].position=.55;E[1].color=(.022,.032,.044,1)
for p,q in((.07,(.36,.15,.065,1)),(.2,(.15,.088,.066,1)),(.34,(.06,.055,.058,1))):e=E.new(p);e.color=q
ns=n.new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=3.2;ns.inputs['Detail'].default_value=8;ns.inputs['Roughness'].default_value=.62;l.new(c.outputs['Generated'],ns.inputs[0]);l.new(s.outputs[2],r.inputs[0]);mx=n.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=.8;rr=n.new('ShaderNodeValToRGB');rr.color_ramp.elements[0].position=.33;rr.color_ramp.elements[0].color=(.22,.22,.25,1);rr.color_ramp.elements[1].position=.68;rr.color_ramp.elements[1].color=(1.7,1.6,1.5,1);l.new(ns.outputs[0],rr.inputs[0]);l.new(r.outputs[0],mx.inputs[6]);l.new(rr.outputs[0],mx.inputs[7]);l.new(mx.outputs[2],bg.inputs[0]);bg.inputs[1].default_value=.9
def isik(tip,yer,hed,guc,renk,boy=1.,**k):
    d=bpy.data.lights.new('l',tip);d.energy=guc;d.color=renk
    if tip=='AREA':d.shape='RECTANGLE';d.size=boy;d.size_y=k.get('y',boy)
    o=bpy.data.objects.new('l',d);sc.collection.objects.link(o);o.location=yer;o.rotation_euler=(Vector(hed)-Vector(yer)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False;return o
isik('AREA',(1.9,1.7,2.3),(0,0,1.35),330,(1,.46,.20),1.1,y=2);isik('AREA',(-2.0,1.5,1.9),(0,0,1.3),260,(1,.42,.17),.9,y=2)   # ateşten kenar ışıkları
isik('AREA',(-2.6,-2.6,3.2),(0,-.2,1.4),150,(.66,.80,1.),1.6);isik('AREA',(1.8,-2.6,.5),(0,-.2,1.2),26,(1,.55,.3),1.2)            # soğuk ön ışık, sıcak dolgu
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);sc.collection.objects.link(co);sc.camera=co;co.location=CAM;HED=Vector((-.47,0,1.375));co.rotation_euler=(HED-Vector(CAM)).to_track_quat('-Z','Y').to_euler();c.lens=31;c.dof.use_dof=True;c.dof.focus_distance=1.35;c.dof.aperture_fstop=4.5
if KAT=='arka':
    for o in ASK:o.visible_camera=False
if KAT=='asker':
    sc.render.film_transparent=True
    for o in DUN:o.visible_camera=False
r=sc.render.image_settings;r.file_format='OPEN_EXR';r.color_mode='RGBA';r.color_depth='16';sc.render.filepath=CIK;bpy.ops.render.render(write_still=True);print('bitti')
