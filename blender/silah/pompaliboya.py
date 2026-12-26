# pompaliboya.py [R] : pompalı tüfeğin dokuları (Cycles ile gölge ve kenar fırını + boyama) -> tf/cik/pompali.gltf.json, pompali_p
import sys,os;S=os.environ.get('CALISMA','.')+'/';sys.path.insert(0,S+'as');from ortak import *;import time;from PIL import Image,ImageDraw,ImageFont;from scipy.ndimage import gaussian_filter as gf
sys.path.insert(1,S+'tools');import gltf;gltf.OUT=S+'tf/cik/';R=int(sys.argv[1]) if len(sys.argv)>1 else 4096;t0=time.time();say=lambda *a:print(*a,round(time.time()-t0),'sn',flush=True)
d=np.load(S+'tf/pompali.npz');P,F,U,N,mat,part,no=[d[k] for k in('P','F','U','N','mat','part','no')];U=U.copy();U[...,1]=1-U[...,1]
CELIK,POLIMER,LASTIK,KOVAN,PIRINC,NAMLU,BOYA,NOKTA=range(8)
# ---- Cycles fırını: ortam gölgesi (yakın/uzak) ve kenar maskesi
def firin(B=2048):
    f=S+f'tf/firin{B}.npy';
    if os.path.exists(f) and os.path.getmtime(f)>os.path.getmtime(S+'tf/pompali.npz'):return np.load(f)
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;Q=P.copy();v=np.unique(F[part==3]);Q[v,0]+=.6;m=bpy.data.meshes.new('a');m.from_pydata(Q.tolist(),[],F.tolist());m.polygons.foreach_set('use_smooth',[True]*len(F));m.normals_split_custom_set(N.reshape(-1,3).tolist());l=m.uv_layers.new(name='uv');u=U.copy();u[...,1]=1-u[...,1];l.data.foreach_set('uv',u.reshape(-1));o=bpy.data.objects.new('a',m);sc.collection.objects.link(o);bpy.context.view_layer.objects.active=o;o.select_set(True)
    mt=bpy.data.materials.new('m');mt.use_nodes=True;m.materials.append(mt);nt=mt.node_tree;nt.nodes.clear();n=lambda t:nt.nodes.new(t);L=nt.links.new;im=bpy.data.images.new('b',B,B,float_buffer=True,alpha=False);im.colorspace_settings.name='Non-Color';ti=n('ShaderNodeTexImage');ti.image=im;nt.nodes.active=ti;e=n('ShaderNodeEmission');out=n('ShaderNodeOutputMaterial');L(e.outputs[0],out.inputs[0]);cb=n('ShaderNodeCombineColor')
    for k,ds in enumerate((.045,.004)):a=n('ShaderNodeAmbientOcclusion');a.samples=16;a.inputs['Distance'].default_value=ds;L(a.outputs['AO'],cb.inputs[k])
    bv=n('ShaderNodeBevel');bv.samples=12;bv.inputs['Radius'].default_value=.0016;ge=n('ShaderNodeNewGeometry');dt=n('ShaderNodeVectorMath');dt.operation='DOT_PRODUCT';L(bv.outputs[0],dt.inputs[0]);L(ge.outputs['Normal'],dt.inputs[1]);L(dt.outputs['Value'],cb.inputs[2]);L(cb.outputs[0],e.inputs[0])
    sc.render.engine='CYCLES';sc.cycles.samples=6;sc.render.bake.margin=10;bpy.ops.object.bake(type='EMIT');a=np.empty(B*B*4,'f4');im.pixels.foreach_get(a);a=a.reshape(B,B,4)[::-1,:,:3].copy();np.save(f,a);return a
fi=firin();say('fırın',fi.mean((0,1)))
buy=lambda a:np.asarray(Image.fromarray(a.astype('f4')).resize((R,R),Image.BICUBIC)).ravel()
sg=R/4096;AO=np.clip(buy(gf(fi[...,0],.7)),0,1);AK=np.clip(buy(gf(fi[...,1],.6)),0,1);kn=np.clip((1-gf(fi[...,2],.5))*7,0,1);kb=np.clip((1-gf(fi[...,2],3))*9,0,1);dis=ss(.62,.85,fi[...,1]);edge=buy(kn*dis);ed2=np.clip(buy(kb*gf(dis,1.5)),0,1);cuk=np.clip(1-AK,0,1)
idx,bc,_=raster(U,R);ff=idx.ravel();B=bc.reshape(-1,3);I=lambda q:np.einsum('ij,ij...->i...',B,q[F[ff]]);pos=I(P).astype('f4');nr=n1(np.einsum('ij,ijk->ik',B,N[ff]));mm=mat[ff];pp=part[ff];say('raster')
k1=noise(pos,22,2,5);k2=noise(pos,110,3,4);k3=noise(pos,900,4,3);k4=noise(pos,2600,5,2);x,y,z=pos.T;ksk=ss(.36,.66,noise(pos,75,81,4)*.65+k3*.35);edge=edge*ksk*.8;ed2=ed2*(.35+.65*ksk);C=np.zeros((R*R,3),'f4');ro=np.zeros(R*R,'f4');mt=np.zeros(R*R,'f4');h=np.zeros(R*R,'f4')
def cizik(m,adet,yog,seed,kal=.00016,sik=26):
    o=np.zeros(m.sum(),'f4');q=pos[m]
    for j in range(adet):
        g=np.random.default_rng(seed+j);d=n1(g.normal(size=3)*[1,1,.6]);b=n1(np.cross(d,g.normal(size=3)));s=q@d;t=q@b+.0010*(noise(q,40,seed+j,2)-.5)*4;u_=t*sik*6;i=np.floor(u_);fr=np.abs(u_-i-.5-(np.sin(i*91.7)*.3))/(sik*6);uz=np.sin(i*47.3)*43758.5;uz-=np.floor(uz);bas=np.sin(i*13.1)*.25;by=.004+.016*uz;l=np.exp(-(fr/(kal*.8))**2)*ss(1.,.4,np.abs(s-bas*.8)/by)*(uz>1-yog);o=np.maximum(o,l*(.35+.65*uz))
    return o
def kar(c,d,k):k=np.clip(k,0,1)[:,None];return c*(1-k)+np.asarray(d,'f4')*k
ham=lambda m:np.array([.56,.55,.53])*(.78+.4*k3[m])[:,None]
def tozla(c,m,g=.45):t=ss(.45,.95,(1-AO[m])*.8+cuk[m]*.7+.3*(k1[m]-.5))*g;return kar(c,[.115,.090,.058],t),t
# fosfat kaplı çelik: gövde, kelepçe, nişangâhlar
m=mm==CELIK;ci=cizik(m,7,.45,300,.00011,30);ci2=cizik(m,2,.22,400,.0003,14);as_=ss(.38,.80,edge[m]*.85+ed2[m]*.45+.6*(k2[m]-.42)+.2*(k1[m]-.5));as_=np.clip(np.maximum(as_*.9,np.maximum(ci*.5,ci2*.65)),0,1)
c=np.array([.058,.060,.062])*(.70+.55*k2[m])[:,None]*(.86+.28*k4[m])[:,None];c=kar(c,[.075,.070,.060],.4*ss(.5,.75,k1[m]));c=kar(c,ham(m)*.72,as_);pas=ss(.62,.80,noise(pos[m],150,31,4)*.72+.25*cuk[m]+.2*(1-AO[m]))*.6;c=kar(c,np.array([.105,.042,.016])*(.6+.8*k3[m])[:,None],pas);c,t=tozla(c,m)
C[m]=c;mt[m]=np.clip(.45+.5*as_-.9*pas-.5*t,0,1);ro[m]=.56+.16*(k2[m]-.5)+.12*(k4[m]-.5)-.18*as_+.35*pas+.3*t;h[m]=.000022*k4[m]-.00007*ci-.00010*ci2
# mavi çelik: namlu, boru, sürgü; pompanın sürttüğü yerde boydan parlak iz
m=mm==NAMLU;q=pos[m];an=np.arctan2(q[:,1]-np.where(q[:,1]>.0065,.0215,-.0085),q[:,0]);iz=ss(.52,.75,noise(np.stack([np.cos(an)*.02,np.sin(an)*.02,q[:,2]*.04],1),1900,61,3));boru=(q[:,1]<.0065)&(q[:,2]<-.15)&(pp[m]==0);sur=iz*boru*ss(-.420,-.385,q[:,2])*.75;ci=cizik(m,6,.45,500,.00010,30);as_=np.clip(np.maximum(ss(.42,.85,edge[m]*.9+ed2[m]*.4+.5*(k2[m]-.42)),np.maximum(ci*.5,sur)),0,1)
c=np.array([.034,.037,.045])*(.75+.5*k2[m])[:,None];c=kar(c,ham(m),as_*.9);uc=(q[:,2]<-.625)*(q[:,1]>.005)*(np.hypot(q[:,0],q[:,1]-.0215)<.0135);is_=ss(-.625,-.662,q[:,2])*uc;c=kar(c,[.012,.011,.010],is_*(.5+.5*k2[m]));c,t=tozla(c,m,.35);C[m]=c;mt[m]=np.clip(.72+.25*as_-.6*t-.5*is_,0,1);ro[m]=.36+.14*(k2[m]-.5)+.08*k3[m]-.06*as_+.35*t+.35*is_;h[m]=-.00006*ci+.000008*k4[m]
# polimer: ince kum dokusu, kabza ve kundakta kaymaz benek, ovulmuş kenar
m=mm==POLIMER;q=pos[m];kab=(q[:,1]<-.052)*(q[:,2]<.10)*(q[:,2]>-.02)*(pp[m]==0)*(np.abs(nr[m][:,0])>.35);kab=kab*ss(-.052,-.060,q[:,1])*ss(-.143,-.137,q[:,1]);pom=(pp[m]==1)*1.;ce=hucre(q,820,4);be=ss(.42,.12,ce[:,0]);kum=noise(q,2100,41,2);ci=cizik(m,6,.42,600,.00015,26)
as_=np.clip(np.maximum(ss(.42,.95,edge[m]*.7+ed2[m]*.6+.6*(k2[m]-.42))*.8,ci*.6),0,1);c=np.array([.0235,.0245,.0225])*(.75+.5*k2[m])[:,None]*(.85+.3*kum)[:,None];c=kar(c,np.array([.105,.105,.098])*(.8+.4*k3[m])[:,None],as_*.75);c*=(1+.35*be*kab)[:,None];c,t=tozla(c,m,.55)
par=ss(.5,.75,k1[m])*np.maximum(kab,pom);C[m]=c;ro[m]=.64+.10*(k2[m]-.5)+.08*as_+.25*t-.14*par;h[m]=.00005*kum*(1-kab)+.00034*be*kab-.00010*ci
m=mm==NOKTA;C[m]=[.95,.23,.02];ro[m]=.45
# kauçuk dipçik
m=mm==LASTIK;q=pos[m];c=np.array([.016,.0155,.015])*(.8+.5*k2[m])[:,None];c=kar(c,[.075,.07,.062],ss(.4,1.,edge[m]+.6*(k2[m]-.4))*.6);c,t=tozla(c,m,.6);C[m]=c;ro[m]=.86+.06*k3[m];h[m]=.00008*noise(q,1500,51,2)
nam=(mm==LASTIK)&(z<-.6);C[nam]=.004;ro[nam]=.95
# kırmızı plastik kovan: boyuna yivler, baskı ve ovulma
m=mm==KOVAN;q=pos[m];nn=no[ff][m];cz=np.zeros(len(q));cx=np.full(len(q),-.0292);loose=pp[m]==3
for n_ in np.unique(nn):s=nn==n_;t_=P[F[no==n_]].reshape(-1,3);cz[s]=(t_[:,2].min()+t_[:,2].max())/2;cx[s]=(t_[:,0].min()+t_[:,0].max())/2
an=np.where(loose,np.arctan2(q[:,1],q[:,0]),np.arctan2(q[:,2]-cz,q[:,0]-cx));boy=np.where(loose,.030-q[:,2],q[:,1]+.0205);yan=boy<.0555;yiv=(np.cos(an*44)*.5+.5)*ss(.017,.020,boy)*ss(.0555,.052,boy);ci=cizik(m,4,.4,700,.00014,26)
c=np.array([.235,.013,.010])*(.80+.40*k2[m])[:,None]*(.80+.25*yiv)[:,None];c*=(1-.10*np.mod(nn*.37,1))[:,None]
im=Image.new('L',(1200,420),0);dr=ImageDraw.Draw(im);fn=ImageFont.load_default(170);dr.text((600,110),'12 KAL',fill=255,font=fn,anchor='mm');dr.text((600,310),'70 MM',fill=255,font=ImageFont.load_default(140),anchor='mm');ta=np.asarray(im).astype('f4')/255
ap=np.where(loose,an-np.pi/2,np.pi-np.mod(an,2*np.pi));ap=(ap+np.pi)%(2*np.pi)-np.pi;uu=(boy-.0335)/.020;vv=.5+ap/1.05;ic=(uu>0)&(uu<1)&(vv>0)&(vv<1);tx=np.zeros(len(q),'f4');tx[ic]=ornek(ta[...,None],np.stack([uu[ic],vv[ic]],-1))[:,0];tx*=ss(.30,.42,k2[m]*.6+k3[m]*.4);c=kar(c,[.62,.58,.50],tx*.85)
c=kar(c,[.50,.12,.09],np.maximum(ss(.4,1.,edge[m]+.5*(k2[m]-.4))*.6,ci*.5));c,t=tozla(c,m,.35);C[m]=c;ro[m]=.34+.12*k2[m]+.3*t+.12*ci;h[m]=.00016*yiv-.00008*ci
# pirinç dip
m=mm==PIRINC;ci=cizik(m,5,.45,800,.00010,30);c=np.array([.60,.38,.135])*(.72+.5*k2[m])[:,None];c=kar(c,[.20,.115,.045],.65*ss(.45,.72,k1[m]*.4+k2[m]*.6)+.3*cuk[m]);c=kar(c,[.80,.58,.28],np.maximum(edge[m]*.6,ci*.6));C[m]=c;mt[m]=.95;ro[m]=.30+.22*k2[m]+.1*k3[m];h[m]=-.00006*ci
# ısı kalkanı: mat haki boya, kenardan çeliğe dökülmüş
m=mm==BOYA;q=pos[m];dok=noise(q,190,71,5);ci=cizik(m,5,.45,900,.00016,26);as_=np.clip(np.maximum(ss(.50,.56,edge[m]*.55+ed2[m]*.42+.75*(dok-.32)),ci*.8),0,1);c=np.array([.072,.074,.046])*(.78+.45*k2[m])[:,None]*(.88+.24*k4[m])[:,None];c=kar(c,[.16,.11,.055],.35*np.exp(-((as_-.35)/.25)**2)*(as_>.02));c=kar(c,ham(m)*.8,as_);yan_=ss(-.27,-.18,q[:,2])*ss(.4,.7,k1[m]);c=kar(c,[.030,.026,.020],.4*yan_);c,t=tozla(c,m,.5);C[m]=c;mt[m]=as_*.9;ro[m]=.70-.25*as_+.08*(k2[m]-.5)+.2*t;h[m]=.00012*(1-as_)+.00002*k4[m]
# damga: gövdenin sağ yüzü
im=Image.new('L',(1500,420),0);dr=ImageDraw.Draw(im);dr.text((10,20),'ADA-12',fill=255,font=ImageFont.load_default(230));dr.text((14,290),'KAL. 12 x 70   No 0719',fill=255,font=ImageFont.load_default(105));ta=np.asarray(im).astype('f4')/255
s=(mm==CELIK)&(nr[:,0]>.9)&(x>.0150)&(x<.0165);uu=(.018-z)/.052;vv=(.0315-y)/.0146;ic=s&(uu>0)&(uu<1)&(vv>0)&(vv<1);tx=np.zeros(R*R,'f4');tx[ic]=ornek(ta[...,None],np.stack([uu[ic],vv[ic]],-1))[:,0];h-=.00022*tx;C*=(1-.5*tx)[:,None]
say('boya');C*=(AO*.45+.55)[:,None];O=np.stack([AO,np.clip(ro,.14,1),mt],1).reshape(R,R,3);Pu=P[F].reshape(-1,3);NM=n1(normal(Pu,np.arange(len(F)*3).reshape(-1,3),N.reshape(-1,3),U,nr.reshape(R,R,3),h.reshape(R,R),R));say('normal')
def kay(a,n,q,s=None):
    im=Image.fromarray(np.clip(a*255+.5,0,255).astype(np.uint8));im=im.resize((s,s),Image.LANCZOS) if s else im;im.save(f'{gltf.OUT}{n}.webp',quality=q,method=4);return os.path.getsize(f'{gltf.OUT}{n}.webp')>>10
print('KB',kay(srgb(np.clip(C,0,1)).reshape(R,R,3),'pompali_renk',90),kay(NM*.5+.5,'pompali_normal',90),kay(O,'pompali_orm',88,R//2))
def yaz(ad,oran):
    g=gltf.G();ma=g.mat('pompali','pompali_renk.webp','pompali_normal.webp','pompali_orm.webp')
    for i,a_ in enumerate(('govde','pompa','surgu','fisek')):
        s=part==i;P_,F_,U_,N_=P,F[s],U[s],N[s]
        if oran<1:
            v=np.unique(F_);mp=-np.ones(len(P),int);mp[v]=np.arange(len(v));me=bpy.data.meshes.new('d');me.from_pydata(P[v].tolist(),[],mp[F_].tolist());o=bpy.data.objects.new('d',me);bpy.context.scene.collection.objects.link(o);l=me.uv_layers.new(name='uv');l.data.foreach_set('uv',U_.reshape(-1));bpy.context.view_layer.objects.active=o;w=o.modifiers.new('w','DECIMATE');w.ratio=oran;w.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='w');me=o.data;me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.ops.object.shade_smooth_by_angle(angle=np.radians(50));[bpy.ops.object.modifier_apply(modifier=q.name) for q in list(o.modifiers)];me=o.data;me.calc_loop_triangles();P_=np.array([q.co[:] for q in me.vertices]);F_=np.array([q.vertices[:] for q in me.loop_triangles]);lo=np.array([q.loops[:] for q in me.loop_triangles]);u=np.empty(len(me.loops)*2);me.uv_layers[0].data.foreach_get('uv',u);U_=u.reshape(-1,2)[lo];N_=np.array([q.vector[:] for q in me.corner_normals])[lo]
        t=F_.reshape(-1);f,tr=gltf.weld(np.concatenate([t[:,None].astype(float),np.round(N_.reshape(-1,3),2)],1),U_.reshape(-1,2));g.node(a_,[g.prim(P_[t][f],N_.reshape(-1,3)[f],np.clip(U_.reshape(-1,2)[f],0,1),tr,ma)]);print(a_,len(F_),end=' ')
    g.save(ad)
yaz('pompali',1);yaz('pompali_p',.16);say('bitti')
