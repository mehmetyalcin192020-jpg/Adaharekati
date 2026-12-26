# Araç modelleme takımı: parçalar gerçek ölçüde kurulur, tek atlasa dizilir, boya/pas/çamur konuma göre işlenir
import sys,os,time;S=os.environ.get('CALISMA','.')+'/';sys.path.insert(0,S+'as');from ortak import *
from scipy.ndimage import gaussian_filter as gf
sys.path.insert(1,S+'tools');import gltf;gltf.OUT=os.environ.get('CIKTI',S+'ar/cik/');t0=time.time();say=lambda *a:print(*a,round(time.time()-t0),'sn',flush=True)
L=[];bpy.ops.wm.read_factory_settings(use_empty=True)
def rx(a):c,s=np.cos(a),np.sin(a);return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a):c,s=np.cos(a),np.sin(a);return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a):c,s=np.cos(a),np.sin(a);return np.array([[c,-s,0],[s,c,0],[0,0,1]])
I3=np.eye(3);AY=np.diag([-1.,1,1])
def ek(mt,p,kop=None,aci=40):
    """kop: [(R,t)] kopyalar; hepsi aynı doku yüzeyini paylaşır"""
    L.append(dict(mat=mt,P=np.asarray(p[0],float),F=np.asarray(p[1],int),U=np.asarray(p[2],float),kop=kop or [(I3,np.zeros(3))],aci=aci))
def iki(mt,p,**k):ek(mt,p,[(I3,np.zeros(3)),(AY,np.zeros(3))],**k)
def kut(c,s,r=.006,R=I3):
    p=kutu(np.array(c,float),s,min(r,min(s)*.45),R,2);n=len(p[1])//6;U=p[2].copy()
    if n*6==len(p[1]):
        for i in range(6):U[i*n:(i+1)*n,:,0]+=i*50
    return p[0],p[1],U
def torna(pr,c=(0,0,0),ax=(1,0,0),n=40,ref=(0,.3,1)):
    p=halka(np.array(c,float),np.array(ax,float),lambda t:0*t+1e-6,pr,n,ref=np.array(ref,float));u=p[2].copy();l=np.array([q[0] for q in pr]);u[...,0]*=max(l.max()*.8,1e-4)/1e-6;h=np.array([q[1] for q in pr]);nq=n*(len(pr)-1);nf=len(u)//2;c_=np.array(c,float);a_=n1(np.array(ax,float));e1=n1(np.cross(a_,[.31,.52,.17]));e2=np.cross(a_,e1);d=p[0][p[1]]-c_;pl=np.stack([d@e1,d@e2],-1);sg=np.tile(np.repeat(np.arange(len(pr)-1),n),2);s0=-9
    for i in range(len(pr)-1):
        if abs(l[i+1]-l[i])>1.3*abs(h[i+1]-h[i]) and l.max()>.03:
            if i-1!=s0 or (l[i+1]-l[i])*(l[i]-l[i-1])<0:gr=i
            s0=i;m=sg==i;u[m]=pl[m]+[0,3+gr*3]
    return p[0],p[1],u
def sil(r,h,c=(0,0,0),ax=(1,0,0),n=32,b=.006):b=min(b,r*.4,h*.4);return torna([(1e-4,-h/2),(r-b,-h/2),(r,-h/2+b),(r,h/2-b),(r-b,h/2),(1e-4,h/2)],c,ax,n)
def bmes(V,F,bev=0,seg=2,kes=(),aci=30,sub=0):
    """köşe listesi -> paslı/pahlı parça. kes: çıkarılacak (V,F) gövdeler"""
    m=bpy.data.meshes.new('m');m.from_pydata([tuple(map(float,v)) for v in V],[],F);o=bpy.data.objects.new('o',m);bpy.context.collection.objects.link(o);bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=o;o.select_set(True)
    ed=lambda f,**k:(bpy.ops.object.mode_set(mode='EDIT'),bpy.ops.mesh.select_all(action='SELECT'),f(**k),bpy.ops.object.mode_set(mode='OBJECT'));ed(bpy.ops.mesh.normals_make_consistent,inside=False)
    for q in kes:
        mk=bpy.data.meshes.new('k');mk.from_pydata([tuple(map(float,v)) for v in q[0]],[],[tuple(int(i) for i in f) for f in q[1]]);k=bpy.data.objects.new('k',mk);bpy.context.collection.objects.link(k);bpy.context.view_layer.objects.active=k;o.select_set(False);k.select_set(True);ed(bpy.ops.mesh.normals_make_consistent,inside=False);k.select_set(False);o.select_set(True);bpy.context.view_layer.objects.active=o
        x=o.modifiers.new('b','BOOLEAN');x.object=k;x.operation='DIFFERENCE';x.solver='EXACT';bpy.ops.object.modifier_apply(modifier='b');bpy.data.objects.remove(k)
    if bev:x=o.modifiers.new('v','BEVEL');x.width=bev;x.segments=seg;x.limit_method='ANGLE';x.angle_limit=np.radians(aci);x.use_clamp_overlap=True;bpy.ops.object.modifier_apply(modifier='v')
    ed(bpy.ops.mesh.quads_convert_to_tris);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=np.radians(50),island_margin=0,scale_to_bounds=False);bpy.ops.object.mode_set(mode='OBJECT')
    m=o.data;m.calc_loop_triangles();P=np.array([v.co[:] for v in m.vertices]);T=np.array([t.vertices[:] for t in m.loop_triangles]);l=np.array([t.loops[:] for t in m.loop_triangles]);u=np.empty(len(m.loops)*2);m.uv_layers[0].data.foreach_get('uv',u);U=u.reshape(-1,2)[l];bpy.data.objects.remove(o)
    t=P[T];a=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1);k=a>1e-10;T,U,a=T[k],U[k],a[k];d1,d2=U[:,1]-U[:,0],U[:,2]-U[:,0];b=np.abs(d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0]);return P,T,U*np.sqrt(a.sum()/max(b.sum(),1e-12))
def kat(alt,ust,**k):
    """alt ve üst çokgen arasında dolu gövde (eşit köşe sayısı)"""
    n=len(alt);return bmes(list(alt)+list(ust),[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],**k)
def lev(pts,t,eks='y',o=0,**k):
    """düzlem çokgeni t kalınlıkta. eks: kalınlık ekseni ; pts öteki iki eksende (x:(z,y) y:(x,z) z:(x,y))"""
    f=dict(x=lambda a,b,h:(h,b,a),y=lambda a,b,h:(a,h,b),z=lambda a,b,h:(a,b,h))[eks];return kat([f(a,b,o-t/2) for a,b in pts],[f(a,b,o+t/2) for a,b in pts],**k)
def don(p,R=I3,t=(0,0,0)):return p[0]@np.asarray(R).T+np.array(t,float),p[1],p[2]
def dikd(x0,x1,y0,y1):return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
def serit(yol,kesit,kap=False):
    """kesiti (yan,dış) z-y düzlemindeki yol boyunca süpür: yan = x"""
    y=np.array(yol,float);d=np.gradient(y,axis=0);d/=np.linalg.norm(d,axis=1,keepdims=True);nr=np.stack([-d[:,1],d[:,0]],1);K=np.array(kesit);G=np.zeros((len(y),len(K),3));G[...,0]=K[None,:,0];G[...,2]=y[:,None,0]+nr[:,None,0]*K[None,:,1];G[...,1]=y[:,None,1]+nr[:,None,1]*K[None,:,1]
    l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(y,axis=0),axis=1))];Kk=np.r_[K,K[:1]];s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Kk,axis=0),axis=1))];U=np.stack(np.meshgrid(s,l),-1);p=izgara(G,U,True);C=np.c_[np.full(len(y),K[:,0].mean()),y[:,1]+nr[:,1]*K[:,1].mean(),y[:,0]+nr[:,0]*K[:,1].mean()];return cevir(p,lambda q:n1(q-C[np.argmin(((q[:,None]-C[None])**2).sum(-1),1)]))
def kiv(p,n=12):
    from scipy.interpolate import make_interp_spline as mi;p=np.array(p,float);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];return mi(l,p,min(3,len(p)-1))(np.linspace(0,l[-1],n))
def civ(mt,yer,n,r=.012,h=.009,al=6):
    """altıgen başlı cıvatalar / yuvarlak perçinler"""
    pr=[(r,-.002),(r,h*.75),(r*.86,h),(1e-4,h)] if al==6 else [(r,-.002),(r*.92,h*.45),(r*.62,h*.85),(1e-4,h)];n=np.array(n,float);p=torna(pr,(0,0,0),(0,1,0),al if al==6 else 10,ref=(1,.1,0));q=[]
    for i,y in enumerate(yer):
        nn=n1(n if n.ndim==1 else n[i]);a=n1(np.cross(nn,[.31,.17,.93]));b=np.cross(nn,a);q.append((np.stack([a,nn,b],1)*np.array([1,1,-1]) if np.linalg.det(np.stack([a,nn,b],1))<0 else np.stack([a,nn,b],1),np.array(y,float)))
    ek(mt,p,q,30)
def dizi(a,b,n):return [np.array(a)+(np.array(b)-np.array(a))*t for t in np.linspace(0,1,n)]
def kaynak(mt,a,b,r=.009):
    """kaynak dikişi"""
    n=max(3,int(np.linalg.norm(np.array(b)-a)/.05));ek(mt,boru(dizi(a,b,n),r,6))
def tutamak(mt,a,b,yon,r=.011,h=.06):a,b,y=map(lambda q:np.array(q,float),(a,b,yon));d=n1(b-a)*.02;ek(mt,boru([a-y*.01,a+y*h*.7,a+y*h+d,(a+b)/2+y*h,b+y*h-d,b+y*h*.7,b-y*.01],r,8))
# ------------------------------------------------------------ boya
def yazi(met,R=256):
    from PIL import ImageDraw,ImageFont;im=Image.new('L',(R*2,R),0);d=ImageDraw.Draw(im);f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',int(R*.8));b=d.textbbox((0,0),met,font=f);d.text((R-(b[0]+b[2])/2,R/2-(b[1]+b[3])/2),met,font=f,fill=255);return np.asarray(im)/255.
def pisir(ad,R=4096,boya=(.075,.088,.042),dekal=(),camur=.55,orm=2048,yer=None,toz=(.21,.155,.095)):
    obs=[]
    for i,p in enumerate(L):
        t=p['P'][p['F']];A=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1).sum();u=p['U'];B=np.abs((u[:,1,0]-u[:,0,0])*(u[:,2,1]-u[:,0,1])-(u[:,2,0]-u[:,0,0])*(u[:,1,1]-u[:,0,1])).sum();k=np.sqrt(A/max(B,1e-12))*p.get('ol',1);m=bpy.data.meshes.new(str(i));m.from_pydata(p['P'].tolist(),[],p['F'].tolist());l=m.uv_layers.new();l.data.foreach_set('uv',(u*k*.001+.4).reshape(-1));o=bpy.data.objects.new(str(i),m);bpy.context.collection.objects.link(o);obs.append(o)
        assert len(m.polygons)==len(p['F']),i
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0];bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.pack_islands(rotate=True,rotate_method='CARDINAL',scale=True,margin_method='FRACTION',margin=.0012,shape_method='AABB');bpy.ops.object.mode_set(mode='OBJECT')
    for o,p in zip(obs,L):
        u=np.empty(len(o.data.loops)*2);o.data.uv_layers[0].data.foreach_get('uv',u);p['A']=np.clip(u.reshape(-1,3,2),0,1);V,F=birlestir(p['P'],p['F']);t=p['P'][p['F']];fn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);fu=n1(fn);w=F;inc=[[] for _ in V];N=np.zeros((len(F),3,3));c=np.cos(np.radians(p['aci']))
        for i,f in enumerate(w):
            for v in f:inc[v].append(i)
        for v,l_ in enumerate(inc):
            l_=np.array(l_,int)
            if not len(l_):continue
            s=n1((fu[l_]@fu[l_].T>c)@fn[l_])
            for q,i in enumerate(l_):N[i][w[i]==v]=s[q]
        p['N']=N
    say('atlas',len(L),'parça',[i for i,p in enumerate(L) if not np.isfinite(p['U']).all() or not np.isfinite(p['A']).all()],L[0]['A'].min((0,1)),L[0]['A'].max((0,1)))
    dun=lambda p,k:(p['P']@k[0].T+k[1]);AP=[];AF=[];n=0
    for p in L:
        for k in p['kop']:f=p['F'] if np.linalg.det(k[0])>0 else p['F'][:,::-1];AP.append(dun(p,k));AF.append(f+n);n+=len(p['P'])
    bv=BVHTree.FromPolygons(np.concatenate(AP).tolist(),np.concatenate(AF).tolist());Y1=np.concatenate(AP)[:,1].max();say('üçgen',sum(map(len,AF)))
    UA=np.concatenate([p['A'] for p in L]);fo=np.cumsum([0]+[len(p['F']) for p in L]);idx,bc,_=raster(UA,R);C=np.zeros((R*R,3),'f4');O=np.zeros((R*R,3),'f4');H=np.zeros(R*R,'f4');NO=np.zeros((R*R,3),'f4');idr=idx.ravel();sira=np.argsort(idr,kind='stable');kes=np.searchsorted(idr[sira],fo);bcr=bc.reshape(-1,3)
    tB=np.linalg.norm(np.concatenate([L[0]['A'][:,1]-L[0]['A'][:,0]]),axis=1).mean()*R/max(np.linalg.norm(L[0]['P'][L[0]['F'][:,1]]-L[0]['P'][L[0]['F'][:,0]],axis=1).mean(),1e-9);say('piksel/m',round(tB))
    for i,p in enumerate(L):
        sel=sira[kes[i]:kes[i+1]]
        if not len(sel):continue
        k0=p['kop'][0];Pd=dun(p,k0);Fd=p['F'];Nd=p['N']@k0[0].T;f=idr[sel]-fo[i];b=bcr[sel];pos=np.einsum('ij,ijk->ik',b,Pd[Fd[f]]).astype('f4');nr=n1(np.einsum('ij,ijk->ik',b,Nd[f])).astype('f4')
        # gölge: yüzey üzerinde örnekle, yakın dörtten yumuşat
        g=np.random.default_rng(i);m_=min(len(sel),int(np.clip(len(sel)/90,60,9000)));q=g.choice(len(sel),m_,replace=False);a0=golge(bv,pos[q].astype(float),nr[q].astype(float),.55,16,.004);d_,j=cKDTree(np.c_[pos[q],nr[q]*.12]).query(np.c_[pos,nr*.12],k=min(6,m_),workers=4)
        if d_.ndim==1:d_=d_[:,None];j=j[:,None]
        w=1/(d_+.004);AO=np.clip((a0[j]*w).sum(1)/w.sum(1),0,1).astype('f4')
        # kenar: ağın keskin kenarlarına uzaklık
        V,Fw=birlestir(Pd,Fd);t=V[Fw];fu=n1(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]));e=np.sort(np.concatenate([Fw[:,[0,1]],Fw[:,[1,2]],Fw[:,[2,0]]]),1);yz=np.tile(np.arange(len(Fw)),3);o_=np.lexsort((e[:,1],e[:,0]));e=e[o_];yz=yz[o_];es=(e[1:]==e[:-1]).all(1);a_,b_=yz[:-1][es],yz[1:][es];c_=(fu[a_]*fu[b_]).sum(1);kc=c_<.93;dv=((V[Fw[b_]].mean(1)-V[Fw[a_]].mean(1))*fu[a_]).sum(1)<0;E=e[:-1][es]
        def uzak(E,mx):
            if not len(E):return np.full(len(pos),mx,'f4')
            A,B=V[E[:,0]],V[E[:,1]];l=np.linalg.norm(B-A,axis=1);n_=np.maximum(1,np.ceil(l/.008)).astype(int);r=np.repeat(np.arange(len(E)),n_+1);s=np.concatenate([np.linspace(0,1,k+1) for k in n_]);return cKDTree(A[r]+(B-A)[r]*s[:,None]).query(pos,distance_upper_bound=mx,workers=4)[0].clip(0,mx).astype('f4')
        dk=uzak(E[kc&dv],.05);dc=uzak(E[kc&~dv],.05);k1=noise(pos,1.7,2,5);k2=noise(pos,9,3,5);k3=noise(pos,70,4,3);k4=noise(pos,420,5,2);mt=p['mat'];ust=np.clip(nr[:,1],0,1);x,y,z=pos.T
        te=ss(.013,.002,dk+(.6*k3+.4*k2-.5)*.016);cuk=ss(.03,.0,dc)*.6+ss(.75,.25,AO)*.6;h=np.zeros(len(pos),'f4');met=np.zeros(len(pos),'f4');su=noise(pos*np.array([1,.05,1]),26,8,4);ciz=ss(.86,.93,noise(pos*np.array([.12,1,.12]),160,6,2))*ss(.55,.7,k2)
        pasr=np.array([.115,.040,.014])*(.55+.9*k3)[:,None]+np.array([.05,.022,.008])*k4[:,None]
        if mt in('boya','boya2','beyaz','demir'):
            c0=dict(boya=boya,boya2=np.array(boya)*.72,beyaz=(.55,.53,.47),demir=(.055,.055,.052))[mt];c=np.array(c0)*(.78+.30*k1+.22*k2)[:,None]*(.93+.14*k4)[:,None];gn=ss(.45,.8,k1*.6+ust*.4);c=c*(1-.22*gn[:,None])+np.array([.16,.16,.115])*.22*gn[:,None];ro=.60+.20*k2+.06*k4;h+=.0006*(k3-.5)+.00015*k4
            for dc_ in dekal:
                M=dc_['im'];o__=np.array(dc_['c']);uu=(pos-o__)@np.array(dc_['u'])/dc_['b'];vv=(pos-o__)@np.array([0,-1,0])/dc_['b'];ok=(np.abs(uu)<1)&(np.abs(vv)<.5)&(nr@np.array(dc_['n'])>.5)&(np.abs((pos-o__)@np.array(dc_['n']))<max(.5,dc_['b']*.5));mm=np.zeros(len(pos));H_,W_=M.shape;mm[ok]=M[((vv[ok]+.5)*(H_-1)).astype(int),((uu[ok]+1)/2*(W_-1)).astype(int)];mm*=ss(.62,.45,k3*.6+k2*.4)*.85;c=c*(1-mm[:,None])+np.array(dc_.get('r',(.50,.48,.42)))*(.8+.3*k2)[:,None]*mm[:,None]
            pas=np.maximum(te*ss(.36,.56,k2)*.95,ss(.615,.67,.45*k1+.35*k2+.20*k3+.05*cuk+.03*ust));ic=ss(.70,.78,.45*k1+.35*k2+.20*k3+.05*cuk)
            c=c*(1-pas[:,None])+pasr*pas[:,None];ce=te*ss(.60,.72,k2)*(1-ic);c=c*(1-ce[:,None])+np.array([.24,.225,.205])*(.7+.6*k3)[:,None]*ce[:,None];met=ce*.85;ro=ro+(.92-ro)*pas*.8;ro=ro-(ro-.38)*ce;h-=pas*.0011*(.6+.8*k3)
            ak=ss(.56,.74,su)*(1-ust)*ss(.1,.6,k1);c=c*(1-.30*ak[:,None])+pasr*(.16*ak)[:,None];c=c*(1-.18*ciz[:,None])+np.array([.2,.2,.17])*(.18*ciz)[:,None]
        elif mt=='celik':
            c=np.array([.070,.062,.054])*(.7+.6*k2)[:,None];pas=ss(.40,.62,.5*k2+.5*k3)*(1-te*.9);c=c*(1-pas[:,None]*.8)+pasr*.8*pas[:,None];ce=te;c=c*(1-ce[:,None])+np.array([.33,.315,.29])*(.6+.7*k3)[:,None]*ce[:,None];met=.55*(1-pas)+.4*ce;met=np.clip(met,0,1);ro=.62+.25*pas-.28*ce;h+=.0012*(k3-.5)+.0004*k4
        elif mt=='lastik':c=np.array([.018,.0175,.0165])*(.7+.7*k2)[:,None]+.008*ss(.5,.8,k1)[:,None];ro=.82+.12*k3;h+=.0004*k4;c=c+np.array([.02,.018,.015])*te[:,None]
        elif mt=='ahsap':d=noise(pos*np.array([1,1,.05]),90,9,4);d2=noise(pos*np.array([1,1,.03]),420,10,3);c=np.array([.155,.098,.050])*(.45+.75*d+.35*d2)[:,None]*(.8+.4*k1)[:,None];gr=ss(.35,.7,k1);c=c*(1-.5*gr[:,None])+np.array([.135,.12,.10])*(.6+.7*d)[:,None]*.5*gr[:,None];ro=.78+.14*d;h+=.0016*(d-.5)+.0009*(d2-.5)
        elif mt=='ahsapb':d=noise(pos*np.array([1,1,.05]),90,9,4);d2=noise(pos*np.array([1,1,.03]),420,10,3);c=np.array(boya)*1.05*(.75+.35*k1+.2*d)[:,None];sy=np.maximum(ss(.52,.64,.5*k2+.3*d+.2*k3+.0*ust),te*ss(.3,.5,k2));c=c*(1-sy[:,None])+np.array([.17,.125,.080])*(.4+.9*d)[:,None]*(.7+.5*d2)[:,None]*sy[:,None];ro=.68+.14*sy;h+=.0014*(d-.5)+.0008*(d2-.5)-.0008*sy
        elif mt=='bez':
            r_=1300.;a_=np.where(np.abs(nr[:,2:3])>.75,pos,pos[:,[2,1,0]]);ta=np.where(np.abs(nr[:,2])>.75,x,z);tb=np.where((np.abs(nr[:,1])>.7),np.where(np.abs(nr[:,2])>.75,z,x),y);dk_=np.sin(ta*r_)*np.sin(tb*r_);c=np.array([.150,.140,.080])*(.72+.35*k1+.28*k2)[:,None]*(1+.10*dk_)[:,None];ak=ss(.5,.75,su)*(1-ust*.8);c=c*(1-.35*ak[:,None]);sl=ss(.5,.8,k1)*ust;c=c*(1-.35*sl[:,None])+np.array([.25,.235,.175])*.35*sl[:,None];ro=.90+.06*k3;h+=.00022*dk_+.0025*(k2-.5)
        elif mt=='cam':c=np.array([.020,.026,.026])*(.8+.5*k2)[:,None];ro=.07+.10*ss(.5,.8,k2)+.03*k3;kr=ss(.55,.8,k1)*.5;c=c+np.array([.05,.045,.035])*kr[:,None];ro=ro+.25*kr
        elif mt=='krom':c=np.array([.42,.41,.39])*(.75+.4*k2)[:,None];met=1-.5*ss(.6,.75,k2);ro=.24+.3*k2
        elif mt=='fener':c=np.array([.62,.60,.54])*(.85+.2*k2)[:,None];ro=.12+.1*k3
        elif mt=='kirmizi':c=np.array([.28,.018,.012])*(.8+.4*k2)[:,None];ro=.22+.1*k3
        elif mt=='deri':c=np.array([.060,.036,.020])*(.7+.6*k2)[:,None];ro=.58+.2*k3;h+=.001*k3
        elif mt[0]=='#': # '#r,g,b,pürüz': düz boya, kenarı aşınık
            q_=[float(v) for v in mt[1:].split(',')];c=np.array(q_[:3])*(.76+.30*k1+.24*k2)[:,None]*(.94+.12*k4)[:,None];ro=(q_[3] if len(q_)>3 else .62)+.14*k2+.05*k4;as_=te*ss(.45,.65,k2);c=c*(1-as_[:,None])+np.array([.20,.19,.17])*(.6+.6*k3)[:,None]*as_[:,None];ak=ss(.54,.76,su)*(1-ust)*.4;c=c*(1-ak[:,None]);h+=.0005*(k3-.5)
            for dc_ in dekal:
                M=dc_['im'];o__=np.array(dc_['c']);uu=(pos-o__)@np.array(dc_['u'])/dc_['b'];vv=(pos-o__)@np.array(dc_.get('v',[0,-1,0]))/dc_['b'];H_,W_=M.shape;ok=(np.abs(uu)<1)&(np.abs(vv)<H_/W_)&(nr@np.array(dc_['n'])>.5)&(np.abs((pos-o__)@np.array(dc_['n']))<max(.5,dc_['b']*.5));mm=np.zeros(len(pos));mm[ok]=M[((vv[ok]*W_/H_+1)/2*(H_-1)).astype(int),((uu[ok]+1)/2*(W_-1)).astype(int)];mm*=ss(.70,.50,k3*.6+k2*.4)*.92;c=c*(1-mm[:,None])+np.array(dc_.get('r',(.62,.60,.54)))*(.8+.3*k2)[:,None]*mm[:,None]
        elif mt[0]=='~': # '~r,g,b': sıva, taş, kireç; yağmur izi ve yosun
            q_=[float(v) for v in mt[1:].split(',')];lk=ss(.42,.72,.6*k1+.4*k2);c=np.array(q_[:3])*(.70+.42*k1+.22*k2)[:,None]*(.9+.2*k4)[:,None];ak=ss(.45,.72,su)*(1-.7*ust);c=c*(1-.55*ak[:,None]);dk_=ss(.60,.74,.5*k2+.5*k3);c=c*(1-dk_[:,None]*.6)+np.array([.17,.105,.07])*(.6+.7*k3)[:,None]*dk_[:,None]*.6;ys=ss(.55,.8,k1*.5+k2*.3+ust*.35)*(q_[3] if len(q_)>3 else .5);c=c*(1-ys[:,None]*.6)+np.array([.055,.075,.032])*(.6+.8*k3)[:,None]*ys[:,None]*.6;ro=.86+.1*k3;h+=.006*(k2-.5)+.003*(k3-.5)-.003*dk_+.0006*k4
        elif mt=='altin':c=np.array([.62,.36,.075])*(.55+.5*k2+.25*k1)[:,None];s_=ss(.52,.66,.5*k2+.5*k3);c=c*(1-s_[:,None]*.7)+np.array([.20,.075,.04])*s_[:,None]*.7;met=.55*(1-s_);ro=.42+.35*s_
        else:c=np.full((len(pos),3),.008,'f4');ro=.9*np.ones(len(pos),'f4')
        # çamur ve toz: alta doğru yoğunlaşır
        yk=np.clip(1-y/((yer or Y1)*.46),0,1);cm=ss(.50,.66,yk*camur*1.15+.42*k2+.22*k1+.10*cuk-.06*te) if mt!='cam' else ss(.7,.9,k1)*.3;tz=np.clip(ust*.42*ss(.3,.75,k1)+cuk*.40*ss(.2,.7,k2)+yk*.30,0,.75)*(mt not in('cam','fener','bez'));T_=np.array(toz)
        c=c*(1-tz[:,None]*.62)+T_*(.7+.4*k2)[:,None]*tz[:,None]*.62;ro=ro+(.92-ro)*tz*.6;met=met*(1-tz*.7);c=c*(1-cm[:,None])+T_*(.42+.40*k3+.25*k2)[:,None]*cm[:,None];ro=ro+(.93-ro)*cm;met=met*(1-cm);h=h*(1-.6*cm)+cm*.0045*(.35+.65*k3)
        c=c*(1-.42*np.clip(cuk,0,1))[:,None];C[sel]=np.clip(c,0,1);O[sel]=np.stack([AO*.85+.15,np.clip(ro,.05,1),np.clip(met,0,1)],1);H[sel]=h;NO[sel]=nr@k0[0]
    say('boya');lP=np.concatenate([p['P'][p['F']].reshape(-1,3) for p in L]);lN=np.concatenate([p['N'].reshape(-1,3) for p in L]);NM=normal(lP,np.arange(len(lP)).reshape(-1,3),lN,UA,NO.reshape(R,R,3),H.reshape(R,R),R);say('normal')
    def kay(a,n,q,s=None):
        im=Image.fromarray(np.clip(a*255+.5,0,255).astype(np.uint8));im=im.resize((s,s),Image.LANCZOS) if s else im;im.save(f'{gltf.OUT}{n}.webp',quality=q,method=4);return os.path.getsize(f'{gltf.OUT}{n}.webp')>>10
    from concurrent.futures import ThreadPoolExecutor as T
    with T(3) as t:print('KB',[f.result() for f in(t.submit(kay,srgb(C).reshape(R,R,3),ad+'_renk',88),t.submit(kay,NM*.5+.5,ad+'_normal',88),t.submit(kay,O.reshape(R,R,3),ad+'_orm',84,orm))])
    g=gltf.G();ma=g.mat(ad,ad+'_renk.webp',ad+'_normal.webp',ad+'_orm.webp',ao=False);PP=[];NN=[];UU=[]
    for p in L:
        for k in p['kop']:
            q=(p['P'][p['F']])@k[0].T+k[1];n=p['N']@k[0].T;u=p['A']
            if np.linalg.det(k[0])<0:q,n,u=q[:,::-1],n[:,::-1],u[:,::-1]
            PP.append(q.reshape(-1,3));NN.append(n.reshape(-1,3));UU.append(u.reshape(-1,2))
    P_,N_,U_=map(np.concatenate,(PP,NN,UU));f,tr=gltf.weld(P_,N_*.5,U_*4);g.node(ad,[g.prim(P_[f],N_[f],U_[f],tr,ma)]);print(ad,'üçgen',len(tr),'köşe',len(f),'boyut',P_.min(0).round(2),P_.max(0).round(2));g.save(ad);say('bitti')
