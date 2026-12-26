# ww2boya.py AD [R] [oran] [ahşap] : ikinci dünya savaşı silahlarının dokuları -> ws/cik/AD.gltf.json, AD_p
import sys,os;S=os.environ.get('CALISMA','.')+'/';sys.path.insert(0,S+'as');from ortak import *;import time;from PIL import Image,ImageDraw,ImageFont;from scipy.ndimage import gaussian_filter as gf
sys.path.insert(1,S+'tools');import gltf;os.makedirs(S+'ws/cik',exist_ok=True);gltf.OUT=S+'ws/cik/';AD=sys.argv[1];R=int(sys.argv[2]) if len(sys.argv)>2 else 4096;ORAN=float(sys.argv[3]) if len(sys.argv)>3 else 1;t0=time.time();say=lambda *a:print(AD,*a,round(time.time()-t0),'sn',flush=True)
d=np.load(S+f'ws/{AD}.npz');P,F,U,N,mat,part,no=[d[k] for k in('P','F','U','N','mat','part','no')];DUG=list(d['dug']);U=U.copy();U[...,1]=1-U[...,1]
CELIK,AHSAP,KARA,KOVAN,PIRINC,NAMLU,BOYA,GRI=range(8)
# ahşap tonu, çelik tonu (parkerize yeşilimsi / mavi), damga
AY={'thompson':((.115,.046,.018),(.060,.063,.060),'U.S. SUBMACHINE GUN','CAL. .45 M1A1  No 471203'),'m1897':((.105,.042,.018),(.058,.060,.062),'MODEL 1897','12 GA.  No E 918447'),'enfield':((.150,.070,.028),(.050,.052,.052),'No4 MkI','1942   C 27714'),'sten':((.12,.06,.02),(.055,.057,.055),'STEN MkII','FA 20817'),
'mosin':((.175,.062,.018),(.046,.049,.054),'1942','OK 3318'),'ppsh':((.185,.070,.022),(.048,.050,.054),'1942','BM 5106'),'kar98':((.120,.056,.026),(.044,.047,.052),'Mod. 98','1941  7734'),'mp40':((.05,.03,.02),(.042,.045,.050),'MP 40','1942  4471 b'),'mg42':((.05,.03,.02),(.050,.052,.050),'MG 42','8023'),
'type99':((.165,.088,.036),(.046,.048,.052),'','77120'),'type100':((.155,.080,.034),(.044,.046,.050),'','6203'),'type96':((.120,.060,.028),(.044,.046,.050),'','3318')}[AD]
def firin(B=2048):
    f=S+f'ws/firin-{AD}.npy';
    if os.path.exists(f) and os.path.getmtime(f)>os.path.getmtime(S+f'ws/{AD}.npz'):return np.load(f)
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;Q=P.copy();v=np.unique(F[part==DUG.index('fisek')]) if (part==DUG.index('fisek')).any() else [];Q[v,0]+=.6;m=bpy.data.meshes.new('a');m.from_pydata(Q.tolist(),[],F.tolist());m.polygons.foreach_set('use_smooth',[True]*len(F));m.normals_split_custom_set(N.reshape(-1,3).tolist());l=m.uv_layers.new(name='uv');u=U.copy();u[...,1]=1-u[...,1];l.data.foreach_set('uv',u.reshape(-1));o=bpy.data.objects.new('a',m);sc.collection.objects.link(o);bpy.context.view_layer.objects.active=o;o.select_set(True)
    mt=bpy.data.materials.new('m');mt.use_nodes=True;m.materials.append(mt);nt=mt.node_tree;nt.nodes.clear();n=lambda t:nt.nodes.new(t);L=nt.links.new;im=bpy.data.images.new('b',B,B,float_buffer=True,alpha=False);im.colorspace_settings.name='Non-Color';ti=n('ShaderNodeTexImage');ti.image=im;nt.nodes.active=ti;e=n('ShaderNodeEmission');out=n('ShaderNodeOutputMaterial');L(e.outputs[0],out.inputs[0]);cb=n('ShaderNodeCombineColor')
    for k,ds in enumerate((.045,.004)):a=n('ShaderNodeAmbientOcclusion');a.samples=16;a.inputs['Distance'].default_value=ds;L(a.outputs['AO'],cb.inputs[k])
    bv=n('ShaderNodeBevel');bv.samples=12;bv.inputs['Radius'].default_value=.0016;ge=n('ShaderNodeNewGeometry');dt=n('ShaderNodeVectorMath');dt.operation='DOT_PRODUCT';L(bv.outputs[0],dt.inputs[0]);L(ge.outputs['Normal'],dt.inputs[1]);L(dt.outputs['Value'],cb.inputs[2]);L(cb.outputs[0],e.inputs[0])
    sc.render.engine='CYCLES';sc.cycles.samples=6;sc.render.bake.margin=10;bpy.ops.object.bake(type='EMIT');a=np.empty(B*B*4,'f4');im.pixels.foreach_get(a);a=a.reshape(B,B,4)[::-1,:,:3].copy();np.save(f,a);return a
fi=firin(2048 if R>2048 else 1024);say('fırın')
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
# çelik: gövde ve sac parçalar
m=mm==CELIK;ci=cizik(m,7,.45,300,.00011,30);ci2=cizik(m,2,.22,400,.0003,14);as_=ss(.38,.80,edge[m]*.85+ed2[m]*.45+.6*(k2[m]-.42)+.2*(k1[m]-.5));as_=np.clip(np.maximum(as_*.9,np.maximum(ci*.5,ci2*.6)),0,1)
c=np.array(AY[1])*(.70+.55*k2[m])[:,None]*(.86+.28*k4[m])[:,None];c=kar(c,[.075,.070,.060],.35*ss(.5,.75,k1[m]));c=kar(c,ham(m)*.72,as_);pas=ss(.62,.80,noise(pos[m],150,31,4)*.72+.25*cuk[m]+.2*(1-AO[m]))*.55;c=kar(c,np.array([.105,.042,.016])*(.6+.8*k3[m])[:,None],pas);c,t=tozla(c,m)
C[m]=c;mt[m]=np.clip(.55+.4*as_-.9*pas-.5*t,0,1);ro[m]=.50+.16*(k2[m]-.5)+.12*(k4[m]-.5)-.16*as_+.35*pas+.3*t;h[m]=.000018*k4[m]-.00007*ci-.00010*ci2
# mavi çelik: namlu, sürgü
m=mm==NAMLU;q=pos[m];sur=(pp[m]==DUG.index('pompa'))+(pp[m]==DUG.index('surgu'))*.7;ci=cizik(m,6,.45,500,.00010,30);as_=np.clip(np.maximum(ss(.42,.85,edge[m]*.9+ed2[m]*.4+.5*(k2[m]-.42)),np.maximum(ci*.5,sur*ss(.35,.7,k1[m]*.5+k2[m]*.5)*.8)),0,1)
c=np.array([.034,.037,.045])*(.75+.5*k2[m])[:,None];c=kar(c,ham(m),as_*.9);c,t=tozla(c,m,.35);C[m]=c;mt[m]=np.clip(.74+.25*as_-.6*t,0,1);ro[m]=.35+.14*(k2[m]-.5)+.08*k3[m]-.06*as_+.35*t;h[m]=-.00006*ci+.000008*k4[m]
# ahşap: boyuna damar, yıllık halka, gözenek, vuruk ve el yağı
m=mm==AHSAP;q=pos[m]
if m.any():
    a_=noise(q*[1,1,.10],26,140,4);hal=np.hypot(q[:,0]-.05+.03*(a_-.5),q[:,1]+.16+.05*(a_-.5))+.10*(noise(q*[1,1,.22],9,141,3)-.5);hk=hal*330;hk=hk-np.floor(hk);hal_=ss(0,.75,hk)*ss(1,.86,hk);goz=ss(.63,.80,noise(q*[1,1,.045],1500,142,2));lif=noise(q*[1,1,.03],700,143,3);ci=cizik(m,8,.45,600,.00018,18);vur=ss(.70,.80,noise(q,60,144,3))
    as_=np.clip(ss(.45,1.,edge[m]*.75+ed2[m]*.55+.6*(k2[m]-.42)),0,1);c=np.array(AY[0])*(.62+.55*hal_)[:,None]*(.72+.56*lif)[:,None]*(.80+.4*k1[m])[:,None];c*=(1-.55*goz)[:,None];c=kar(c,np.array(AY[0])*[2.1,2.3,2.5]*(.7+.5*lif)[:,None],as_*.7);c=kar(c,np.array(AY[0])*.28,np.maximum(ci*.65,vur*.25));kir=ss(.45,.95,(1-AO[m])*.9+cuk[m]*.8+.3*(k1[m]-.5))*.6;c=kar(c,[.020,.013,.008],kir);yag=ss(.4,.65,noise(q,14,145,3))
    C[m]=c;ro[m]=.50-.14*yag+.16*(lif-.5)+.12*goz+.10*as_+.12*kir;h[m]=.00005*lif-.00010*goz-.00014*ci-.00012*vur
# boyalı sac (Sten): koyu boya, kenardan çeliğe dökülmüş
m=mm==BOYA;q=pos[m]
if m.any():dok=noise(q,190,71,5);ci=cizik(m,6,.45,900,.00016,26);as_=np.clip(np.maximum(ss(.44,.54,edge[m]*.6+ed2[m]*.45+.75*(dok-.32)),ci*.8),0,1);c=np.array([.034,.037,.034])*(.78+.45*k2[m])[:,None]*(.88+.24*k4[m])[:,None];c=kar(c,ham(m)*.75,as_);c,t=tozla(c,m,.5);C[m]=c;mt[m]=np.clip(.25+as_*.7-.4*t,0,1);ro[m]=.55-.15*as_+.08*(k2[m]-.5)+.2*t;h[m]=.00012*(1-as_)+.00002*k4[m]
# bakalit ve fişek kartonu
m=mm==GRI
if m.any():ci=cizik(m,6,.42,650,.00014,26);as_=np.clip(ss(.42,.95,edge[m]*.7+ed2[m]*.6+.6*(k2[m]-.42))*.7,0,1);c=np.array([.034,.020,.013] if AD!='m1897' else [.070,.075,.045])*(.7+.6*k2[m])[:,None]*(.8+.4*k3[m])[:,None];c=kar(c,np.array([.12,.085,.06]),as_*.6+ci*.35);c,t=tozla(c,m,.4);C[m]=c;ro[m]=.42+.1*k3[m]+.2*t+.1*as_;h[m]=-.00008*ci
m=mm==KARA;C[m]=.004;ro[m]=.95
m=(mm==PIRINC)|(mm==KOVAN);bak=mm[m]==KOVAN
if m.any():ci=cizik(m,5,.45,800,.00010,30);c=np.where(bak[:,None],[.50,.20,.095],[.60,.38,.135])*(.72+.5*k2[m])[:,None];c=kar(c,[.20,.115,.045],.55*ss(.45,.72,k1[m]*.4+k2[m]*.6)+.3*cuk[m]);C[m]=c;mt[m]=.95;ro[m]=.30+.22*k2[m]+.1*k3[m];h[m]=-.00006*ci
# damga: gövdenin sol yüzü
if AY[3]:
    im=Image.new('L',(1500,300),0);dr=ImageDraw.Draw(im);dr.text((10,10),AY[2],fill=255,font=ImageFont.load_default(120));dr.text((10,160),AY[3],fill=255,font=ImageFont.load_default(105));ta=np.asarray(im).astype('f4')/255
    s=((mm==CELIK)|(mm==BOYA))&(nr[:,0]<-.72)&(pp==0)&(z>-.215)&(z<.05)&(y>-.03)&(y<.045);uu=(z+.20)/.085 if AD not in('sten','ppsh') else (z+.10)/.085;vv=((.034 if AD not in('sten','mp40') else .024)-y)/.0165;ic=s&(uu>0)&(uu<1)&(vv>0)&(vv<1);tx=np.zeros(R*R,'f4');tx[ic]=ornek(ta[...,None],np.stack([uu[ic],vv[ic]],-1))[:,0];h-=.00016*tx;C*=(1-.5*tx)[:,None]
say('boya');C*=(AO*.45+.55)[:,None];O=np.stack([AO,np.clip(ro,.14,1),mt],1).reshape(R,R,3);Pu=P[F].reshape(-1,3);NM=n1(normal(Pu,np.arange(len(F)*3).reshape(-1,3),N.reshape(-1,3),U,nr.reshape(R,R,3),h.reshape(R,R),R));say('normal')
def kay(a,n,q,s=None):
    im=Image.fromarray(np.clip(a*255+.5,0,255).astype(np.uint8));im=im.resize((s,s),Image.LANCZOS) if s else im;im.save(f'{gltf.OUT}{n}.webp',quality=q,method=4);return os.path.getsize(f'{gltf.OUT}{n}.webp')>>10
say('KB',kay(srgb(np.clip(C,0,1)).reshape(R,R,3),AD+'_renk',88),kay(NM*.5+.5,AD+'_normal',85),kay(O,AD+'_orm',88,R//2))
def yaz(ad,oran):
    g=gltf.G();ma=g.mat(AD,AD+'_renk.webp',AD+'_normal.webp',AD+'_orm.webp')
    for i,a_ in enumerate(DUG):
        s=part==i
        if not s.any() or (ORAN<1 and a_=='fisek'):continue
        P_,F_,U_,N_=P,F[s],U[s],N[s]
        if oran<1:
            v=np.unique(F_);mp=-np.ones(len(P),int);mp[v]=np.arange(len(v));me=bpy.data.meshes.new('d');me.from_pydata(P[v].tolist(),[],mp[F_].tolist());o=bpy.data.objects.new('d',me);bpy.context.scene.collection.objects.link(o);l=me.uv_layers.new(name='uv');l.data.foreach_set('uv',U_.reshape(-1));bpy.context.view_layer.objects.active=o;w=o.modifiers.new('w','DECIMATE');w.ratio=oran;w.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='w');me=o.data;me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.ops.object.shade_smooth_by_angle(angle=np.radians(50));[bpy.ops.object.modifier_apply(modifier=q.name) for q in list(o.modifiers)];me=o.data;me.calc_loop_triangles();P_=np.array([q.co[:] for q in me.vertices]);F_=np.array([q.vertices[:] for q in me.loop_triangles]);lo=np.array([q.loops[:] for q in me.loop_triangles]);u=np.empty(len(me.loops)*2);me.uv_layers[0].data.foreach_get('uv',u);U_=u.reshape(-1,2)[lo];N_=np.array([q.vector[:] for q in me.corner_normals])[lo]
        t=F_.reshape(-1);f,tr=gltf.weld(np.concatenate([t[:,None].astype(float),np.round(N_.reshape(-1,3),2)],1),U_.reshape(-1,2));g.node(a_,[g.prim(P_[t][f],N_.reshape(-1,3)[f],np.clip(U_.reshape(-1,2)[f],0,1),tr,ma)]);print(a_,len(F_),end=' ')
    g.save(ad)
yaz(AD,ORAN);yaz(AD+'_p',min(ORAN,1)*.3);say('bitti')

