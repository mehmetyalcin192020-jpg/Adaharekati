# AKM: köşeleri pahlanmış, silindirleri yuvarlatılmış ağ + 4096 doku (ahşap damarı, aşınmış çelik, çizikler)
import sys;sys.path.insert(0,__import__('os').environ.get('CALISMA','.')+'/as');from parca import *;import os,time
from scipy.spatial import cKDTree;from PIL import Image
import os;S=os.environ.get('CALISMA','.')+'/';sys.path.insert(1,S+'tools');import gltf;gltf.OUT=S+'tf/cik/';os.makedirs(gltf.OUT,exist_ok=True);R=int(sys.argv[1]) if len(sys.argv)>1 else 4096;t0=time.time();say=lambda *a:print(*a,round(time.time()-t0),'sn',flush=True)
A=-.165
bpy.ops.wm.open_mainfile(filepath=S+'dl/rif/akm54.blend',use_scripts=False,load_ui=False);ob=bpy.data.objects['AKM']
for o in list(bpy.data.objects):
    if o!=ob:bpy.data.objects.remove(o)
bpy.context.view_layer.objects.active=ob;ob.select_set(True);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
def mod(t,**k):
    m=ob.modifiers.new('m',t)
    for a,b in k.items():setattr(m,a,b)
    bpy.ops.object.modifier_apply(modifier='m')
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.customdata_custom_splitnormals_clear();bpy.ops.mesh.remove_doubles(threshold=2e-5);bpy.ops.mesh.tris_convert_to_quads(face_threshold=.35,shape_threshold=.9,uvs=True);bpy.ops.object.mode_set(mode='OBJECT')
print('dörtgen',np.bincount([len(p.vertices) for p in ob.data.polygons]))
mod('BEVEL',width=.00055,segments=2,limit_method='ANGLE',angle_limit=np.radians(38),loop_slide=True,use_clamp_overlap=True,harden_normals=False,miter_outer='MITER_ARC')
if '-d' in sys.argv:bpy.ops.wm.save_as_mainfile(filepath=S+'tf/a.blend')
mod('SUBSURF',levels=1,uv_smooth='PRESERVE_CORNERS',boundary_smooth='PRESERVE_CORNERS')
me=ob.data;me.calc_loop_triangles();P=np.array([v.co[:] for v in me.vertices]);F=np.array([t.vertices[:] for t in me.loop_triangles]);Lo=np.array([t.loops[:] for t in me.loop_triangles]);u=np.empty(len(me.loops)*2);me.uv_layers[0].data.foreach_get('uv',u);U=u.reshape(-1,2)[Lo].copy();U[...,1]=1-U[...,1]
P=np.stack([P[:,0],P[:,2]*1.,-P[:,1]],1);P[:,2]+=A;t=P[F];ar=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1);k=ar>1e-12;F=F[k];U=U[k]
# açı ağırlıklı, sert köşede ayrılan normaller
def knormal(P,F,aci=42):
    t=P[F];fn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);fu=n1(fn);N=np.zeros((len(F),3,3));inc=[[] for _ in range(len(P))]
    for i,f in enumerate(F):
        for v in f:inc[v].append(i)
    c=np.cos(np.radians(aci))
    for v,l in enumerate(inc):
        l=np.array(l,int)
        if not len(l):continue
        d=fu[l]@fu[l].T>c;s=n1(d@fn[l])
        for q,i in enumerate(l):N[i][F[i]==v]=s[q]
    return N
N=knormal(P,F);say('üçgen',len(F))
from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
_,wid=np.unique(np.round(P,5),axis=0,return_inverse=True);wid=wid.reshape(-1);tv=wid[F];n=wid.max()+1;e=np.concatenate([tv[:,[0,1]],tv[:,[1,2]]]);_,lab=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)),False);tl=lab[tv[:,0]];part=np.zeros(len(F),int)
for c in np.unique(tl):
    q=P[F[tl==c]].reshape(-1,3);lo,hi=q.min(0),q.max(0)
    if lo[1]<-.2:part[tl==c]=1
    elif hi[0]>.03:part[tl==c]=2
print('gövde/şarjör/sürgü',np.bincount(part),P.min(0),P.max(0))
np.savez(S+'tf/tufek.npz',P=P,F=F,U=U,N=N,part=part);say('ağ')
from ortak import *;from scipy.ndimage import gaussian_filter as gf
# ---- perçin ve vidalar: kaynak dokudaki yerlerine gerçek kabartı olarak konur
idx0,bc0,_=raster(U,1000);EK=[]
def yer(u,v):
    y,x=int(v*1000),int(u*1000);f=idx0[y,x];b=bc0[y,x];return (P[F[f]]*b[:,None]).sum(0),n1((N[f]*b[:,None]).sum(0))
def vida(c,n,r,h,yarik):
    a=n1(np.cross(n,[0,1,.01]));b=np.cross(n,a);pr=[(1.0,-.4),(1.,.35),(.93,.62),(.80,.82),(.60,.93),(.35,.99),(.12,1.)] if not yarik else [(1.0,-.4),(1.,.45),(.96,.7),(.86,.84),(.60,.90),(.3,.92),(.1,.92)];m=48;th=np.linspace(0,2*np.pi,m,endpoint=False);G=[]
    for q,z in pr:
        x,y=q*np.cos(th),q*np.sin(th);zz=np.full(m,z)
        if yarik:w=np.clip((.20-np.abs(y))/.05,0,1);zz=zz-w*.55*(z>.5)
        G.append(c+(a*x[:,None]+b*y[:,None])*r+n*(zz*h)[:,None])
    p=izgara(np.array(G),np.stack([np.stack([.5+.45*q*np.cos(np.linspace(0,2*np.pi,m+1)),.5+.45*q*np.sin(np.linspace(0,2*np.pi,m+1))],-1) for q,_ in pr]),True);PP,FF,UU=p[:3];FF=np.concatenate([FF,[[len(PP)-m+i,len(PP)-m+(i+1)%m,len(PP)-m+m//2] for i in range(m)]]);UU=np.concatenate([UU,np.full((m,3,2),.5)]);t_=PP[FF];q=np.cross(t_[:,1]-t_[:,0],t_[:,2]-t_[:,0])@n
    if q.sum()<0:FF=FF[:,::-1].copy();UU=UU[:,::-1].copy()
    return PP,FF,UU
for u_,v_,r,y in((.495,.465,.0031,0),(.580,.420,.0031,0),(.603,.463,.0031,0),(.481,.717,.0031,0),(.609,.717,.0031,0),(.510,.765,.0031,0),(.598,.765,.0031,0),(.510,.793,.0031,0),(.598,.793,.0031,0)):
    c,n=yer(u_,v_)
    if abs(n[0])>.8:EK.append(vida(c,np.array([np.sign(n[0]),0,0]),r,.0013,y))
# kuyruk demirindeki iki yarıklı vida (nişan alırken göz önünde): üstten ışınla bul
from mathutils.bvhtree import BVHTree as BT_;bv=BT_.FromPolygons(P.tolist(),F.tolist())
for z in(.093,.121):
    h=bv.ray_cast(Vector((.0,.2,z)),Vector((0,-1,0)),.5)
    if h[0] is not None:c=np.array(h[0]);n=n1(np.array(h[1]));EK.append(vida(c,n,.0036,.0011,1));print('vida',c,n)
print('ek kabartı',len(EK))
# eklerin dokusu: her biri atlas dışındaki boş küçük kareye değil, ayrı çelik dokuya bağlı kareye (sağ alt boşluk)
bos=np.ones((1000,1000),bool);_,_,dl=raster(U,1000);dl=np.asarray(dl);from scipy.ndimage import uniform_filter as ufl
w=22;fr=ufl(dl.astype(float),w+4)<1e-6;fr[:w]=fr[-w:]=False;fr[:,:w]=fr[:,-w:]=False;U2=[];P2=[];F2=[];n0=len(P)
for q in EK:
    y,x=np.argwhere(fr)[0];fr[max(0,y-w-3):y+w+3,max(0,x-w-3):x+w+3]=False;U2.append((q[2]-.5)*w/1000+np.array([x,y])/1000);P2.append(q[0]);F2.append(q[1]+n0);n0+=len(q[0])
P=np.concatenate([P]+P2);F=np.concatenate([F]+F2);U=np.concatenate([U]+U2);part=np.r_[part,np.zeros(sum(len(f) for f in F2),int)];ekbas=len(N);N=np.concatenate([N,knormal(P,np.concatenate(F2),35)]);say('ekler')
# ---- köşe verileri
V,Nv,kd,c,sm=egrilik(P,F);bv=BT_.FromPolygons(P.tolist(),F.tolist());k=np.random.default_rng(0).choice(len(V),min(len(V),16000),replace=False);a=golge(bv,V[k],Nv[k],.05,20,.0012);dd,q=cKDTree(V[k]).query(V,k=4);w_=1/(dd+1e-4);a=sm((a[q]*w_).sum(1)/w_.sum(1),1)[kd];eg=sm(c,1)[kd];say('gölge')
# ---- pikseller
idx,bc,dl=raster(U,R);B=bc.reshape(-1,3);ff=idx.ravel();I=lambda q:np.einsum('ij,ij...->i...',B,q[F[ff]]);pos=I(P).astype('f4');nr=n1(np.einsum('ij,ijk->ik',B,N[ff]));AO=np.clip(I(a),0,1);e=I(eg);say('raster')
sz=lambda n,m='L':np.asarray(Image.open(S+f'akm/Material_{n}.png').convert(m).resize((R,R),Image.LANCZOS)).astype('f4')/255
met0=sz('Metallic').ravel();ro0=sz('Roughness').ravel();ao0=sz('AmbientOcclusion').ravel();nm=sz('Normal','RGB')[...,:2]*2-1;sg=R/4096
nm=nm-np.stack([gf(nm[...,i],14*sg) for i in(0,1)],-1);nmk=np.clip(np.hypot(nm[...,0],nm[...,1])*2,0,1).ravel()
ek=ff>=ekbas;met0[ek]=1;ao0[ek]=1;nm.reshape(-1,2)[ek]=0;nmk[ek]=0
hav=(part[ff]==1)&(met0<.5);wood=(met0<.5)&~hav;metal=~hav&~wood
edge=gf(np.clip(e*3.2,0,1).reshape(R,R),1.2*sg).ravel();ed2=np.clip(gf(np.clip(e*3.2,0,1).reshape(R,R),7*sg).ravel()*2.2,0,1);cuk=np.clip(-e*3,0,1)
k1=noise(pos,22,2,5);k2=noise(pos,110,3,4);k3=noise(pos,900,4,3);k4=noise(pos,2600,5,2);x,y,z=pos.T
C=np.zeros((R*R,3),'f4');ro=np.zeros(R*R,'f4');mt=np.zeros(R*R,'f4');h=np.zeros(R*R,'f4')
def cizik(m,adet,yog,seed,kal=.00016,sik=26):
    """rastgele doğrultuda ince, kısa çizikler"""
    o=np.zeros(m.sum(),'f4');q=pos[m]
    for j in range(adet):
        g=np.random.default_rng(seed+j);d=n1(g.normal(size=3)*[1,1,.6]);b=n1(np.cross(d,g.normal(size=3)));s=q@d;t=q@b+.0010*(noise(q,40,seed+j,2)-.5)*4;u_=t*sik*6;i=np.floor(u_);fr=np.abs(u_-i-.5-(np.sin(i*91.7)*.3))/(sik*6);uz=np.sin(i*47.3)*43758.5;uz-=np.floor(uz);bas=np.sin(i*13.1)*.3;l=np.exp(-(fr/kal)**2)*(np.abs(s-bas*.8+.15*0)<.010+.035*uz)*(uz>1-yog);o=np.maximum(o,l*(.35+.65*uz))
    return o
# ahşap: kat kat huş kontrplak, kırmızımsı cila, damar ve gözenek
m=wood;q=pos[m];wr=(noise(q*np.array([1,1,.16]),26,11,4)-.5);yo=(q[:,0]+wr*.0085+.0010*np.sin(q[:,2]*31))/.00145;kat=np.floor(yo);fk=yo-kat;rk=np.sin(kat*78.2)*43758.5;rk-=np.floor(rk);lif=noise(q*np.array([1,1,.028]),1500,12,3);lif2=noise(q*np.array([1,1,.05]),420,13,3);goz=ss(.63,.74,noise(q*np.array([1,1,.045]),2300,14,2))
ton=np.clip(.30+.42*rk+.55*(lif2-.5)+.45*(k1[m]-.5),0,1)[:,None];c=np.array([.115,.028,.0085])*(1-ton)+np.array([.300,.098,.030])*ton;c*=(.74+.52*lif)[:,None];tut=np.exp(-((fk-.5)/.5)**8);c*=(.60+.40*tut)[:,None];c*=(1-.55*goz)[:,None]
ci=cizik(m,5,.42,100);as_=ss(.50,.80,ed2[m]*.95+.5*(k2[m]-.35)+.25*(k1[m]-.5));ham=np.array([.400,.235,.120])*(.66+.6*lif)[:,None]*(1-.35*goz)[:,None];as_=np.maximum(as_*.85,.75*ci);c=c*(1-as_[:,None])+ham*as_[:,None];kir=ss(.35,.8,cuk[m]+.5*(1-AO[m])+.35*ss(.5,.8,k1[m]));c*=(1-.62*kir)[:,None]
C[m]=c;ro[m]=.30+.16*k2[m]+.10*goz+.36*as_+.18*kir;h[m]=-.00006*goz-.00005*(1-tut)+.00003*lif-.00012*ci-.00010*as_*(1-lif);ez=ss(.70,.80,noise(q,170,15,2));h[m]-=.00030*ez
# bakalit şarjör: erik rengi, bulutsu, parlak
m=hav;q=pos[m];b1=noise(q*np.array([1,.5,1]),75,21,5);b2=noise(q+b1[:,None]*.012,260,22,4);t=np.clip(ss(.30,.72,.55*b1+.45*b2),0,1)[:,None];c=np.array([.060,.011,.0055])*(1-t)+np.array([.265,.060,.017])*t;be=ss(.60,.68,noise(q,1700,23,2));c=c*(1-.35*be[:,None])+np.array([.36,.13,.05])*.35*be[:,None];ci=cizik(m,6,.45,200);as_=np.maximum(ss(.45,.85,ed2[m]+.45*(k2[m]-.4))*.6,ci*.7);c=c*(1-as_[:,None])+np.array([.36,.17,.085])*as_[:,None];C[m]=c*(.75+.25*AO[m])[:,None];ro[m]=.26+.14*k2[m]+.35*as_+.08*be;h[m]=-.00010*ci+.00002*b2
# çelik: siyah oksit, parlayan kenarlar, ince çizikler, girintide yağ ve pas izi
m=metal;ci=cizik(m,7,.5,300,.00011,30);ci2=cizik(m,2,.25,400,.0003,14);sur=ss(.52,.80,k1[m]*.5+k2[m]*.55);as_=ss(.36,.72,edge[m]*.85+ed2[m]*.55+.55*(k2[m]-.42)+.2*(k1[m]-.5));acik=ss(.55,.95,ro0[m]*0+.0);as_=np.clip(np.maximum(as_*.92,np.maximum(ci*.55,ci2*.7)*(.4+.6*sur)),0,1)
c=np.array([.060,.058,.056])*(.66+.68*k2[m])[:,None]*(.88+.24*k4[m])[:,None];mavi=ss(.5,.75,k1[m])[:,None];c=c*(1-mavi*.35)+np.array([.074,.064,.057])*mavi*.35;c=c*(1-as_[:,None])+np.array([.56,.55,.53])*(.78+.4*k3[m])[:,None]*as_[:,None]
pas=ss(.60,.78,noise(pos[m],150,31,4)*.72+.30*cuk[m]+.20*(1-AO[m])+.14*nmk[m]*0)*.75;c=c*(1-pas[:,None])+np.array([.105,.042,.016])*(.6+.8*k3[m])[:,None]*pas[:,None]
toz=ss(.45,.95,(1-AO[m])*.8+cuk[m]*.8+.3*(k1[m]-.5))*.45;c=c*(1-toz[:,None])+np.array([.10,.078,.050])*toz[:,None]
C[m]=c;mt[m]=np.clip(.42+.55*as_-pas*.9-toz*.5,0,1);par=ss(.55,.8,noise(pos[m],35,32,3));ro[m]=np.clip(.52+.16*(k2[m]-.5)+.10*(k4[m]-.5)-.10*as_-.09*par+.4*pas+.3*toz+.10*ci,.2,.95);h[m]=.000016*k4[m]-.00007*ci-.00010*ci2+.00004*pas*k3[m]
# damga: namlu yuvasının sol yüzünde seri numarası
from PIL import ImageDraw,ImageFont
im=Image.new('L',(1200,300),0);dr=ImageDraw.Draw(im);fn=ImageFont.load_default(150);dr.text((20,10),'AH 4471 K',fill=255,font=fn);dr.text((20,160),'1962',fill=255,font=ImageFont.load_default(110));ta=np.asarray(im.rotate(0)).astype('f4')/255
say('boya');ozet=lambda z0,y0,w:None
sol=m&(nr[:,0]<-.9)&(x<-.0135);zz=(z+.085)/.052;yy=(.012-y)/.013;iç=sol&(zz>0)&(zz<1)&(yy>0)&(yy<1);tx=np.zeros(R*R,'f4');tx[iç]=ornek(ta[...,None],np.stack([zz[iç],yy[iç]],-1))[:,0];print('damga pikseli',iç.sum());h-=.00022*tx;C*=(1-.55*tx)[:,None]
C*=(ao0**.8*.55+.45)[:,None]*(AO*.35+.65)[:,None];O=np.stack([np.clip(AO*ao0,0,1),np.clip(ro,.12,1),mt],1).reshape(R,R,3)
Pu=P[F].reshape(-1,3);Nu=N.reshape(-1,3);Fu=np.arange(len(F)*3).reshape(-1,3);NM=normal(Pu,Fu,Nu,U,nr.reshape(R,R,3),h.reshape(R,R),R);NM=NM+np.concatenate([nm*1.0,np.zeros((R,R,1),'f4')],-1);NM=n1(NM);say('normal')
def kay(a,n,q,s=None):
    im=Image.fromarray(np.clip(a*255+.5,0,255).astype(np.uint8));im=im.resize((s,s),Image.LANCZOS) if s else im;im.save(f'{gltf.OUT}{n}.webp',quality=q,method=4);return os.path.getsize(f'{gltf.OUT}{n}.webp')>>10
CC=srgb(np.clip(C,0,1)).reshape(R,R,3);print('KB',kay(CC,'akm_renk',90),kay(NM*.5+.5,'akm_normal',90),kay(O,'akm_orm',88,R//2));kay(CC,'akm_k_renk',86,1024);kay(NM*.5+.5,'akm_k_normal',86,1024);kay(O,'akm_k_orm',82,512);say('kaydedildi')
g=gltf.G();ma=g.mat('akm','akm_renk.webp','akm_normal.webp','akm_orm.webp')
def yaz(g,ad,s,ma):
    t=F[s].reshape(-1);f,tr=gltf.weld(np.concatenate([t[:,None].astype(float),np.round(N[s].reshape(-1,3),2)],1),U[s].reshape(-1,2));g.node(ad,[g.prim(P[t][f],N[s].reshape(-1,3)[f],np.clip(U[s].reshape(-1,2)[f],0,1),tr,ma)])
for i,ad in enumerate(('govde','sarjor','surgu')):yaz(g,ad,part==i,ma)
g.save('akm');say('bitti')

def sade(ad,dg,oran,ma_,g):
    for i,a_ in dg:
        s=part==i;v=np.unique(F[s]);mp=-np.ones(len(P),int);mp[v]=np.arange(len(v));m=bpy.data.meshes.new('d');m.from_pydata(P[v].tolist(),[],mp[F[s]].tolist());o=bpy.data.objects.new('d',m);bpy.context.scene.collection.objects.link(o);l=m.uv_layers.new(name='uv');l.data.foreach_set('uv',U[s].reshape(-1));bpy.context.view_layer.objects.active=o;z=o.modifiers.new('w','DECIMATE');z.ratio=oran;z.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='w');m=o.data;m.calc_loop_triangles();P_=np.array([q.co[:] for q in m.vertices]);F_=np.array([q.vertices[:] for q in m.loop_triangles]);lo=np.array([q.loops[:] for q in m.loop_triangles]);u=np.empty(len(m.loops)*2);m.uv_layers[0].data.foreach_get('uv',u);U_=u.reshape(-1,2)[lo];N_=knormal(P_,F_,50);yield a_,P_,F_,U_,N_
def yaz2(ad,dg,oran,mats):
    g=gltf.G();ma_=g.mat(*mats);PP=list(sade(ad,dg,oran,ma_,g))
    if ad=='akm_k':o_=np.cumsum([0]+[len(q[1]) for q in PP]);PP=[('tufek',np.concatenate([q[1] for q in PP]),np.concatenate([q[2]+k for q,k in zip(PP,o_)]),np.concatenate([q[3] for q in PP]),np.concatenate([q[4] for q in PP]))]
    for a_,P_,F_,U_,N_ in PP:t_=F_.reshape(-1);f,tr=gltf.weld(np.concatenate([t_[:,None].astype(float),np.round(N_.reshape(-1,3),2)],1),U_.reshape(-1,2));g.node(a_,[g.prim(P_[t_][f],N_.reshape(-1,3)[f],np.clip(U_.reshape(-1,2)[f],0,1),tr,ma_)]);print(a_,len(F_),end=' ')
    g.save(ad)
D3=list(enumerate(('govde','sarjor','surgu')));yaz2('akm_p',D3,.16,('akm','akm_renk.webp','akm_normal.webp','akm_orm.webp'));yaz2('akm_k',D3,.10,('akm_dusman','akm_k_renk.webp','akm_k_normal.webp','akm_k_orm.webp'));say('hepsi')
