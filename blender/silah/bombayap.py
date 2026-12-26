# Mk2 el bombası: dilimli dökme demir gövde, fünye başlığı, maşa, pim ve halka (kendi modelimiz)
import sys;import os;S=os.environ.get('CALISMA','.')+'/';sys.path.insert(0,S+'as');from ortak import *;import os,time;from PIL import Image
sys.path.insert(1,S+'tools');import gltf;gltf.OUT=S+'tf/cik/';R=2048
Y0,Y1=[float(x) for x in sys.argv[1:3]];K=(Y1-Y0)/.114 # gerçek ölçü: 114 mm
L=[]
def ek(ad,mt,P,F,U,N=None):L.append(dict(ad=ad,mat=mt,P=P,F=F,U=U))
# gövde: 5 sıra 8 dilim, oluklar gerçek
n=256;m=180;ph=np.linspace(0,np.pi,m);r0=.0288;hy=.0400;c=np.array([0,.043,0]);G=[]
sil=lambda q,k:np.sign(q)*np.abs(q)**k
for a in ph:
    y=-np.cos(a);rr=np.sin(a)**.78;th=np.linspace(0,2*np.pi,n,endpoint=False);dik_=np.abs(((th*8/(2*np.pi))%1)-.5)*2;yk=(y+.80)/1.60*5;yt=np.abs((yk%1)-.5)*2 if 0<yk<5 else 1.;d1=ss(.80,.95,dik_);d2=ss(.78,.93,yt)*np.ones(n) if 0<yk<5 else np.ones(n)*.9
    ol=np.maximum(d1*ss(1.02,.86,abs(y)),d2);sis=(1-dik_**2.4)*(1-yt**2.4)*(0<yk<5);rad=rr*(r0-.0042*ol*ss(.0,.35,rr)+.0010*sis);G.append(np.stack([np.sin(th)*rad,c[1]+hy*sil(y,.92)*np.ones(n),np.cos(th)*rad],1))
G=np.array(G);t2=np.linspace(0,1,n+1);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(G,axis=0),axis=2).mean(1))];p=izgara(G,np.stack(np.broadcast_arrays(t2[None]*2*np.pi*r0,l[:,None]),-1),True);ek('govde','demir',*p[:3])
def torna(pr,ad,mt,nn=72,c=(0,0,0),ax=(0,1,0),ref=(0,0,1)):
    p=halka(np.array(c,float),n1(np.array(ax,float)),lambda t:0*t,[(r,y) for r,y in pr],nn,ref=np.array(ref,float));z_=n1(np.array(ax,float));x_=n1(np.cross(z_,[.3,.2,.9]));y_=np.cross(z_,x_);q=p[0][p[1]]-np.array(c,float);an=np.arctan2(q@y_,q@x_);an-=np.round((an-an[:,:1])/(2*np.pi))*2*np.pi;U=p[2].copy();U[...,0]=(an+np.pi)*max(r for r,_ in pr);ek(ad,mt,p[0],p[1],U)
torna([(.0125,.0785),(.0140,.0790),(.0142,.0830),(.0136,.0840),(.0110,.0842),(.0110,.0862),(.0117,.0868),(.0117,.0905),(.0108,.0915),(.0088,.0918),(.0088,.0935),(.0002,.0935)],'boyun','cinko')
torna([(.0143,.0793),(.0147,.0800),(.0147,.0822),(.0143,.0828)],'bant','sari')
def kut(ad,mt,c,s,b=.0008,X=None):q=kutu(np.array(c,float),s,b,np.eye(3) if X is None else X);ek(ad,mt,*q[:3])
kut('baslik','cinko',(0,.0985,-.001),(.0150,.0120,.0215),.0014);kut('kulakS','cinko',(-.0062,.1050,-.0095),(.0030,.0085,.0075),.0007);kut('kulakD','cinko',(.0062,.1050,-.0095),(.0030,.0085,.0075),.0007)
torna([(.0002,-.0088),(.0021,-.0088),(.0021,.0088),(.0002,.0088)],'mil','celik',24,(0,.1068,-.0095),(1,0,0))
# maşa: fünyenin üstünden gövde boyunca inen kıvrık sac
yol=np.array([[0,.1075,-.0125],[0,.1105,-.0080],[0,.1118,.0000],[0,.1110,.0095],[0,.1062,.0175],[0,.0960,.0228],[0,.0820,.0275],[0,.0650,.0318],[0,.0450,.0338],[0,.0270,.0330],[0,.0160,.0300]]);from scipy.interpolate import make_interp_spline as mi;q=mi(np.linspace(0,1,11),yol,3)(np.linspace(0,1,110));T=n1(np.gradient(q,axis=0));Nn=n1(np.cross(T,[1,0,0]));Nn*=np.sign(Nn[40]@[0,0,1]);gen=np.interp(np.linspace(0,1,110),[0,.12,.30,.55,.97,1],[.0105,.0135,.0135,.0125,.0100,.0070])
kes=[(-1,-.0030),(-1,-.0002),(-.94,.0007),(-.78,.0010),(0,.0013),(.78,.0010),(.94,.0007),(1,-.0002),(1,-.0030),(.90,-.0030),(.88,-.0006),(0,-.0001),(-.88,-.0006),(-.90,-.0030)];G=np.stack([q+np.array([1,0,0])*(gen*a/1.35/1.0)[:,None]*.72+Nn*b for a,b in kes],1);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];kl=np.r_[0,np.cumsum([np.hypot((kes[(i+1)%14][0]-kes[i][0])*.0075,kes[(i+1)%14][1]-kes[i][1]) for i in range(14)])];p=izgara(G,np.stack(np.broadcast_arrays(kl[None],l[:,None]),-1),True);t_=p[0][p[1]];cc=t_.mean(1)-np.repeat(q,1,0)[np.argmin(np.linalg.norm(t_.mean(1)[:,None]-q[None],axis=2),1)]
if (np.cross(t_[:,1]-t_[:,0],t_[:,2]-t_[:,0])*cc).sum()<0:p=(p[0],p[1][:,::-1].copy(),p[2][:,::-1].copy())
ek('masa','masa',*p[:3])
# pim: kopilya + halka
torna([(.0002,-.0115),(.0013,-.0115),(.0013,.0105),(.0002,.0108)],'pim','celik',20,(0,.1005,.0062),(1,0,0))
rh=.0125;rt=.0009;a=np.linspace(0,2*np.pi,97)[:-1];b=np.linspace(0,2*np.pi,17)[:-1];ch=np.array([-.0128,.0885,.0062]);G=np.array([[ch+np.array([0,np.cos(x),np.sin(x)])*(rh+rt*np.cos(y))+np.array([1,0,0])*rt*np.sin(y) for y in b] for x in np.r_[a,a[:1]]]);p=izgara(G,np.stack(np.meshgrid(np.linspace(0,.0057,17),np.linspace(0,.0785,97)),-1),True);p=cevir(p,lambda z:n1(z-ch-n1((z-ch)*[0,1,1])*rh));ek('halka','celik',*p[:3])
for p in L:
    p['P']=p['P'][:,[2,1,0]]*[1,1,-1]*K+[0,Y0,0];V,F=birlestir(p['P'],p['F']);p['N']=vnorm(V,F)[cKDTree(V).query(p['P'])[1]]
    if p['ad'] in('boyun','baslik','kulakS','kulakD','mil','pim','bant'): # köşeli parçalar: yüz normali ağırlıklı ayrık
        p['P']=p['P'][p['F']].reshape(-1,3);f=np.arange(len(p['P'])).reshape(-1,3);t=p['P'][f];fn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);fu=n1(fn);tr=cKDTree(p['P']);N=np.zeros_like(p['P'])
        for i,l_ in enumerate(tr.query_ball_point(p['P'],1e-6)):
            g_=np.array(l_)//3;s=fu[g_]@fu[i//3]>.75;N[i]=fn[g_[s]].sum(0)
        p['F']=f;p['N']=n1(N)
bpy.ops.wm.read_factory_settings(use_empty=True);obs=[]
for i,p in enumerate(L):
    t=p['P'][p['F']];A=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1).sum();u=p['U'];B=np.abs((u[:,1,0]-u[:,0,0])*(u[:,2,1]-u[:,0,1])-(u[:,2,0]-u[:,0,0])*(u[:,1,1]-u[:,0,1])).sum();k=np.sqrt(A/max(B,1e-12));m=bpy.data.meshes.new(str(i));m.from_pydata(p['P'].tolist(),[],p['F'].tolist());o=bpy.data.objects.new(str(i),m);bpy.context.scene.collection.objects.link(o);l=m.uv_layers.new(name='uv');l.data.foreach_set('uv',(u*k).reshape(-1));obs.append(o)
for o in obs:o.select_set(True)
bpy.context.view_layer.objects.active=obs[0];bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.pack_islands(rotate=True,rotate_method='CARDINAL',scale=True,margin_method='FRACTION',margin=.003,shape_method='AABB');bpy.ops.object.mode_set(mode='OBJECT')
for o,p in zip(obs,L):u=np.empty(len(o.data.loops)*2);o.data.uv_layers[0].data.foreach_get('uv',u);p['A']=u.reshape(-1,3,2)
of=np.cumsum([0]+[len(p['P']) for p in L]);bv=BVHTree.FromPolygons(np.concatenate([p['P'] for p in L]).tolist(),np.concatenate([p['F']+o for p,o in zip(L,of)]).tolist())
[print(p["ad"],p["U"].shape,np.abs(p["U"]).max(0).max(0),p["A"].min((0,1)),p["A"].max((0,1))) for p in L]
UA=np.concatenate([p['A'] for p in L]);fo=np.cumsum([0]+[len(p['F']) for p in L]);idx,bc,_=raster(UA,R);C=np.zeros((R*R,3),'f4');O=np.zeros((R*R,3),'f4');H=np.zeros(R*R,'f4');NO=np.zeros((R*R,3),'f4')
from PIL import ImageDraw,ImageFont
for i,p in enumerate(L):
    V,Nv,kd,cu,sm=egrilik(p['P'],p['F']);k=np.arange(len(V)) if len(V)<5000 else np.random.default_rng(1).choice(len(V),5000,replace=False);a=golge(bv,V[k],Nv[k],.03,18,.0006)
    if len(V)>=5000:dd,q=cKDTree(V[k]).query(V,k=4);w=1/(dd+1e-4);a=(a[q]*w).sum(1)/w.sum(1)
    a=a[kd];cu=sm(cu,1)[kd];sel=np.where((idx.ravel()>=fo[i])&(idx.ravel()<fo[i+1]))[0];f=idx.ravel()[sel]-fo[i];b=bc.reshape(-1,3)[sel];I=lambda a:np.einsum('ij,ij...->i...',b,a[p['F'][f]]);pos=I(p['P']).astype('f4');nr=n1(I(p['N']));AO=np.clip(I(a),0,1);eg=I(cu);mt=p['mat'];s_=1/K
    q_=pos*s_;k1=noise(q_,60,2,4);k2=noise(q_,260,3,4);k3=noise(q_,1500,4,3);te=np.clip(eg*7,0,1);cuk=np.clip(-eg*7,0,1);ciz=ss(.88,.95,noise(q_*np.array([1,.06,1]),2600,5,1))*ss(.5,.65,k2);met=0*k1
    if mt in('demir','sari','masa'):
        bo=dict(demir=(.062,.074,.032),sari=(.46,.31,.030),masa=(.060,.070,.034))[mt];c=np.array(bo)*(.78+.44*k1)[:,None]*(.9+.2*k3)[:,None];as_=ss(.55,.85,te+.55*(k2-.35))*.9;as_=np.maximum(as_,ciz*.8);c=c*(1-as_[:,None])+np.array([.19,.18,.17])*(.7+.6*k3)[:,None]*as_[:,None];met=as_*.85;ro=.58+.12*k2-.16*as_;h=(.00035*(noise(q_,700,6,3)-.5)+.00012*k3)*(1 if mt=='demir' else .25)-.00006*as_
        pas=ss(.60,.74,.6*k1+.4*k2+.12*cuk);c=c*(1-pas[:,None]*.6)+np.array([.13,.050,.018])*(.6+.7*k3)[:,None]*pas[:,None]*.6;ro=ro+.2*pas;met*=1-pas
    else:
        bo=dict(cinko=(.30,.30,.29),celik=(.50,.49,.47))[mt];c=np.array(bo)*(.72+.5*k2)[:,None];met=1-.7*cuk;ro=.40+.22*k1-.1*te+.05*k3;h=.00012*k3-.00010*ciz;c=c*(1+.4*te[:,None]);pas=ss(.62,.78,k1*.5+k2*.5)*.5;c=c*(1-pas[:,None])+np.array([.12,.05,.02])*pas[:,None];met*=1-pas
    c*=(1-.5*cuk)[:,None]*(AO*.7+.3)[:,None];C[sel]=np.clip(c,0,1);O[sel]=np.stack([AO*.8+.2,np.clip(ro,.18,1),np.clip(met,0,1)],1);H[sel]=h*K;NO[sel]=nr
lP=np.concatenate([p['P'] for p in L]);lN=np.concatenate([p['N'] for p in L]);lF=np.concatenate([p['F']+o for p,o in zip(L,of)]);NM=normal(lP,lF,lN,UA,NO.reshape(R,R,3),H.reshape(R,R),R)
def kay(a,n,q,s=None):
    im=Image.fromarray(np.clip(a*255+.5,0,255).astype(np.uint8));im=im.resize((s,s),Image.LANCZOS) if s else im;im.save(f'{gltf.OUT}{n}.webp',quality=q,method=4);return os.path.getsize(f'{gltf.OUT}{n}.webp')>>10
print('KB',kay(srgb(C).reshape(R,R,3),'bomba_renk',90),kay(NM*.5+.5,'bomba_normal',90),kay(O.reshape(R,R,3),'bomba_orm',86,1024))
g=gltf.G();ma=g.mat('bomba','bomba_renk.webp','bomba_normal.webp','bomba_orm.webp',doubleSided=True);TT=[]
for ad,s in(('bomba',lambda q:q not in('pim','halka')),('pim',lambda q:q in('pim','halka'))):
    PP=[];NN=[];FF=[];UU=[];o_=0
    for o,p in zip(obs,L):
        if not s(p['ad']):continue
        P_,F_,U_,N_=p['P'],p['F'],p['A'],p['N']
        if p['ad']=='govde':
            bpy.context.view_layer.objects.active=o;m=o.modifiers.new('d','DECIMATE');m.ratio=.20;m.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d');me=o.data;me.calc_loop_triangles();P_=np.array([v.co[:] for v in me.vertices]);F_=np.array([t.vertices[:] for t in me.loop_triangles]);lo=np.array([t.loops[:] for t in me.loop_triangles]);u=np.empty(len(me.loops)*2);me.uv_layers[0].data.foreach_get('uv',u);U_=u.reshape(-1,2)[lo];N_=p['N'][cKDTree(p['P']).query(P_)[1]]
        PP.append(P_);NN.append(N_);FF.append(F_+o_);UU.append(U_);o_+=len(P_)
    P_,N_,F_,U_=map(np.concatenate,(PP,NN,FF,UU));t=F_.reshape(-1);f,tr=gltf.weld(t[:,None].astype(float),U_.reshape(-1,2));g.node(ad,[g.prim(P_[t][f],N_[t][f],np.clip(U_.reshape(-1,2)[f],0,1),tr,ma)]);print(ad,len(F_),P_.min(0).round(4),P_.max(0).round(4))
g.save('bomba');np.savez(S+'tf/bomba.npz',P=lP,F=lF,N=lN[lF])
