# Giydirme yardımcıları: her parça P,F(üçgen),U(köşe başına uv),W(ağırlık),mat ; eksenler: x sol, y yukarı, z ileri
import numpy as np,json,struct,io
from PIL import Image
import bpy
from mathutils.bvhtree import BVHTree;from mathutils import Vector
from govde import IX,rot
from hiz import *
n1=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
class Yuzey:
    """giydirilen katmanların birleşik yüzeyi: ışınla ya da en yakın noktayla bulunur"""
    def __init__(s):s.P=[];s.F=[];s.W=[];s.n=0;s.b=None
    def ekle(s,P,F,W):s.P.append(P);s.F.append(F+s.n);s.W.append(W);s.n+=len(P);s.b=None
    def kur(s):
        if s.b is None:s.VP=np.concatenate(s.P);s.VF=np.concatenate(s.F);s.VW=np.concatenate(s.W);s.b=BVHTree.FromPolygons(s.VP.tolist(),s.VF.tolist())
    def isin(s,o,d,L=1.):
        s.kur();h=s.b.ray_cast(Vector(o),Vector(d),L);return (np.array(h[0]),np.array(h[1]),h[2],h[3]) if h[0] is not None else None
    def yakin(s,p):s.kur();h=s.b.find_nearest(Vector(p));return np.array(h[0]),np.array(h[1]),h[2]
    def agirlik(s,P):
        s.kur();r=np.zeros((len(P),21))
        for i,p in enumerate(P):
            q,_,f,_=s.b.find_nearest(Vector(p));t=s.VF[f];d=1/(np.linalg.norm(s.VP[t]-np.array(q),axis=1)+1e-4);r[i]=(s.VW[t]*d[:,None]).sum(0)/d.sum()
        return r
def izgara(P,U,kapali=False):
    """(a,b,3) ızgara -> parça (kapali: b yönünde döner)"""
    a,b=P.shape[:2];i,j=np.meshgrid(np.arange(a-1),np.arange(b-(0 if kapali else 1)),indexing='ij');k=(j+1)%b;q=np.stack([i*b+j,(i+1)*b+j,(i+1)*b+k,i*b+k],-1).reshape(-1,4)
    if U.shape[1]==b+1:u=lambda i_,j_:U[i_,j_];kk=j+1
    else:kk=k
    uu=np.stack([U[i,j],U[i+1,j],U[i+1,kk],U[i,kk]],2).reshape(-1,4,2)
    return P.reshape(-1,3),np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]),np.concatenate([uu[:,[0,1,2]],uu[:,[0,2,3]]])
def cevir(p,dis):
    """üçgenleri dışa baksın"""
    P,F,U=p;t=P[F];n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);s=(n*dis(t.mean(1))).sum(1).sum()
    return (P,F[:,::-1].copy(),U[:,::-1].copy()) if s<0 else p
def yama(Y,c,d,up,w,h,t,r=.008,kat=1,sis=0,ad=.005,kose=.01,taban=None,yay=2.5,eks=None):
    """yüzeye oturan dolgulu parça: cep, kapak, plaka. c yaklaşık merkez, d içeri bakan yön, sis ortadaki şişkinlik"""
    from scipy.ndimage import gaussian_filter as gf
    c,d,up=np.array(c,float),n1(np.array(d,float)),np.array(up,float);up=n1(up-d*(up@d));ri=np.cross(up,-d);a=max(5,int(h/ad)+1);b=max(5,int(w/ad)+1);y=np.linspace(h/2,-h/2,a);x=np.linspace(-w/2,w/2,b);X,Yy=np.meshgrid(x,y);D=np.full((a,b),np.nan)
    if eks is not None: # uzvu saran parça: sütunlar eksen çevresinde döner
        C0,ax,Rr=np.array(eks[0],float),n1(np.array(eks[1],float)),eks[2];d=n1(d-ax*(d@ax));up=ax if ax@up>0 else -ax;ri=np.cross(up,-d);th=X/Rr;dd=d*np.cos(th)[...,None]-ri*np.sin(th)[...,None];orta=C0+ax*((c-C0)@ax)
        for i in range(a):
            for j in range(b):
                q=Y.isin(orta+up*Yy[i,j]-dd[i,j]*(Rr+.07),dd[i,j],Rr+.07)
                if q:D[i,j]=q[3]-.07-Rr
    for i in range(a if eks is None else 0):
        for j in range(b):
            q=Y.isin(c+ri*X[i,j]+up*Yy[i,j]-d*.25,d,.6)
            if q:D[i,j]=q[3]-.25
    m=np.isnan(D);D[m]=np.nanmedian(D) if (~m).any() else 0;D=np.clip(D,np.median(D)-.05,np.median(D)+.05);Ds=np.minimum(gf(D,yay),D+.004)
    ex=w/2-np.abs(X);ey=h/2-np.abs(Yy);k=np.minimum(ex,ey);cx=np.maximum(kose-ex,0);cy=np.maximum(kose-ey,0);k=np.minimum(k,kose-np.hypot(cx,cy));k=np.maximum(k,0)
    e=np.clip(k/r,0,1);H=t*np.sqrt(1-(1-e)**2)+sis*np.clip(1-(X/(w/2))**2,0,1)**.7*np.clip(1-(Yy/(h/2))**2,0,1)**.6
    # köşeleri yuvarla: köşe dışında kalan ızgara noktalarını kavise çek
    sx=np.where((cx>0)&(cy>0)&(np.hypot(cx,cy)>kose),kose/np.maximum(np.hypot(cx,cy),1e-9),1);Xa=np.sign(X)*(w/2-kose+cx*sx)*(cx>0)+X*(cx<=0);Ya=np.sign(Yy)*(h/2-kose+cy*sx)*(cy>0)+Yy*(cy<=0)
    top=c+ri*Xa[...,None]+up*Ya[...,None]+d*(Ds-H)[...,None]
    yer=(lambda Z:c+ri*Xa[...,None]+up*Ya[...,None]+d*Z[...,None]) if eks is None else (lambda Z:orta+up*Ya[...,None]+(d*np.cos(Xa/Rr)[...,None]-ri*np.sin(Xa/Rr)[...,None])*(Z-0.)[...,None])
    top=yer(Ds-H);G=np.zeros((a+2,b+2,3));G[1:-1,1:-1]=top
    alt=yer(Ds+.006);G[0,1:-1]=alt[0];G[-1,1:-1]=alt[-1];G[1:-1,0]=alt[:,0];G[1:-1,-1]=alt[:,-1]
    for i,j in((0,0),(0,-1),(-1,0),(-1,-1)):G[i,j]=alt[i,j]
    xx=np.r_[-w/2-t-.004,x,w/2+t+.004];yy=np.r_[h/2+t+.004,y,-h/2-t-.004];U=np.stack(np.meshgrid(xx,-yy),-1);return cevir(izgara(G,U),lambda q:-d)
def kayis(Y,pts,w,t,adim=.012,kal=.001,yum=4,kapali=False):
    """verilen noktalardan geçen, yüzeye yapışan dokuma kayış"""
    pts=np.array(pts,float);
    if kapali:pts=np.r_[pts,pts[:1]]
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))];n=max(4,int(L[-1]/adim));s=np.linspace(0,L[-1],n);C=np.stack([np.interp(s,L,pts[:,i]) for i in range(3)],1);Q=[];N=[]
    for p in C:q,nn,_=Y.yakin(p);o=p-q;nn=nn if nn@o>=0 else -nn;Q.append(q);N.append(nn)
    Q=np.array(Q);N=np.array(N)
    for _ in range(yum):
        A=Q.copy();M=N.copy();A[1:-1]=(Q[:-2]+Q[1:-1]*2+Q[2:])/4;M[1:-1]=(N[:-2]+N[1:-1]+N[2:])/3
        if kapali:A[0]=A[-1]=(Q[-2]+2*Q[0]+Q[1])/4
        N=n1(M);o=((Q-A)*N).sum(1,keepdims=True);Q=A+N*np.maximum(o,0)*(.8 if _<yum-3 else .95)
    T=np.gradient(Q,axis=0);T=n1(T);S=n1(np.cross(T,N));N=n1(np.cross(S,T));pr=[(-.5,-.004),(-.5,t*.6),(-.44,t),(0,t*1.02),(.44,t),(.5,t*.6),(.5,-.004)]
    G=np.stack([Q+S*w*a+N*(kal+b) for a,b in pr],1);vs=np.array([0,.004,.007,.007+w/2,.007+w,.01+w,.014+w]);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))];U=np.stack([np.broadcast_to(vs[None],(n,7)),np.broadcast_to(l[:,None],(n,7))],-1);P,F,u=cevir(izgara(G,U),lambda q:n1(q-Q[np.argmin(((q[:,None]-Q[None])**2).sum(-1),1)]));return P,F,u
def halka(c,ax,ray,prof,n=48,ref=(0,0,1),ac=None):
    """eksen çevresinde kesit döndür: ray(açı)->yarıçap, prof [(dış, boy)...]; ac=(baş,son) derece açıklık"""
    ax=n1(np.array(ax,float));ref=np.array(ref,float);e1=n1(ref-ax*(ref@ax));e2=np.cross(ax,e1);th=np.linspace(0,2*np.pi,n,endpoint=False) if ac is None else np.radians(np.linspace(ac[0],ac[1],n));R=np.array([ray(a) for a in th]);G=np.zeros((len(prof),n,3))
    for i,(o,b) in enumerate(prof):
        o_=o(th) if callable(o) else o;b_=b(th) if callable(b) else b
        G[i]=np.array(c)+(e1[None]*np.cos(th)[:,None]+e2[None]*np.sin(th)[:,None])*(R+o_)[:,None]+ax[None]*(np.zeros(n)+b_)[:,None]
    l=np.r_[0,np.cumsum([np.linalg.norm(G[i+1]-G[i],axis=1).mean() for i in range(len(prof)-1)])];m=R.mean();thu=np.r_[th,2*np.pi] if ac is None else th;U=np.stack([np.broadcast_to(thu[None]*m,(len(prof),len(thu))),np.broadcast_to(l[:,None],(len(prof),len(thu)))],-1)
    return cevir(izgara(G,U,ac is None),lambda q:n1((q-np.array(c))-((q-np.array(c))@ax)[:,None]*ax))
def kutu(c,s,r=.003,R=np.eye(3),n=3):
    """kenarı yuvarlak kutu"""
    P=[];F=[];U=[];s=np.array(s)/2
    for ax in range(3):
        for sg in(1,-1):
            a,b=(ax+1)%3,(ax+2)%3;g=lambda h:np.r_[np.linspace(-h,-h+r,n),np.linspace(h-r,h,n)];A,B_=np.meshgrid(g(s[a]),g(s[b]),indexing='ij');q=np.zeros(A.shape+(3,));q[...,a]=A;q[...,b]=B_;q[...,ax]=sg*s[ax];core=np.clip(q,-(s-r),s-r);q=core+n1(q-core)*r;p,f,u=izgara(q,np.stack([A,B_],-1));p,f,u=cevir((p,f,u),lambda t:n1(t));F.append(f+sum(map(len,P)));P.append(p);U.append(u+np.array([ax*.2+(sg>0)*.1,0])*0)
    P=np.concatenate(P);k=np.round(P,5);_,i,inv=np.unique(k,axis=0,return_index=True,return_inverse=True);F=inv.reshape(-1)[np.concatenate(F)];U=np.concatenate(U);ok=(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2]);return P[i]@np.array(R).T+np.array(c),F[ok],U[ok]
def boru(pts,r,n=10):
    pts=np.array(pts,float);T=n1(np.gradient(pts,axis=0));e=n1(np.cross(T[0],[.3,.5,.8]));G=[];l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
    for p,t in zip(pts,T):e=n1(e-t*(e@t));f=np.cross(t,e);a=np.linspace(0,2*np.pi,n,endpoint=False);G.append(p+r*(np.cos(a)[:,None]*e+np.sin(a)[:,None]*f))
    U=np.stack(np.meshgrid(np.linspace(0,2*np.pi*r,n+1),l),-1);C=pts;return cevir(izgara(np.array(G),U,True),lambda q:n1(q-C[np.argmin(((q[:,None]-C[None])**2).sum(-1),1)]))
def glb(path):
    """tek ağlı model -> P,F,U(üçgen),N , dokular (renk doğrusal, normal, orm) satır 0 = v 0"""
    b=open(path,'rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);o=20+n+8
    def acc(i):
        a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];ct={5126:'f4',5125:'u4',5123:'u2',5121:'u1',5120:'i1',5122:'i2'}[a['componentType']];c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];st=v.get('byteStride',0);sz=np.dtype(ct).itemsize*c;off=o+v.get('byteOffset',0)+a.get('byteOffset',0)
        if st and st!=sz:r=np.stack([np.frombuffer(b,ct,c,off+k*st) for k in range(a['count'])])
        else:r=np.frombuffer(b,ct,a['count']*c,off).reshape(-1,c)
        r=r.astype(float)
        if a.get('normalized'):r/={'u2':65535,'u1':255,'i1':127,'i2':32767}[ct]
        return r
    P=[];F=[];U=[];N=[];k=0
    for nd in j['nodes']:
        if 'mesh' not in nd:continue
        S=np.array(nd.get('scale',[1,1,1]));T=np.array(nd.get('translation',[0,0,0]));q=nd.get('rotation')
        from scipy.spatial.transform import Rotation as Ro
        Rm=Ro.from_quat(q).as_matrix() if q else np.eye(3)
        for p in j['meshes'][nd['mesh']]['primitives']:
            v=acc(p['attributes']['POSITION'])*S@Rm.T+T;i=acc(p['indices']).astype(int).reshape(-1,3);P.append(v);N.append(acc(p['attributes']['NORMAL'])@Rm.T);U.append(acc(p['attributes']['TEXCOORD_0'])[i]);F.append(i+k);k+=len(v)
    m=j['materials'][0];pb=m['pbrMetallicRoughness'];im=lambda t:np.asarray(Image.open(io.BytesIO((lambda v:b[o+v.get('byteOffset',0):o+v.get('byteOffset',0)+v['byteLength']])(j['bufferViews'][j['images'][j['textures'][t['index']].get('source',j['textures'][t['index']].get('extensions',{}).get('EXT_texture_webp',{}).get('source'))]['bufferView']]))).convert('RGB')).astype('f4')/255
    tx=dict(renk=lin(im(pb['baseColorTexture'])),normal=im(m['normalTexture'])*2-1,orm=im(pb['metallicRoughnessTexture']))
    P=np.concatenate(P);F=np.concatenate(F);U=np.concatenate(U)
    return dict(P=P,F=F,U=U,N=np.concatenate(N),tx=tx)
def kaynak(F):
    """uv dikişinde ayrılmış köşeleri birleştir"""
def birlestir(P,F):
    k=np.round(P,5);_,i,inv=np.unique(k,axis=0,return_index=True,return_inverse=True);F=inv.reshape(-1)[F];return P[i],F
