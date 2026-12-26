# Bitki araçları: taranmış (CC0, Poly Haven) bitkileri oyun ağına indirger; her yaprak kıvrımını koruyan şeride dönüşür
import sys,os,json,numpy as np;import os;S=os.environ.get('CALISMA','.')+'/';sys.path.insert(0,S+'as');from ortak import *
from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components as cc
sys.path.insert(1,S+'tools');import gltf;gltf.OUT=os.environ.get('CIKTI',S+'bt/cik/');os.makedirs(gltf.OUT,exist_ok=True)
CT={5126:'f4',5125:'u4',5123:'u2',5121:'u1'};K_={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def oku(i,ad=None):
    """-> {düğüm:{malzeme:(P,F,U,N)}}"""
    j=json.load(open(S+f'dl/phb/{i}/{i}.gltf'));B=open(S+f'dl/phb/{i}/'+j['buffers'][0]['uri'],'rb').read()
    def ac(k):a=j['accessors'][k];v=j['bufferViews'][a['bufferView']];n=K_[a['type']];return np.frombuffer(B,CT[a['componentType']],a['count']*n,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n)
    r={}
    for n in j['nodes']:
        if 'mesh' not in n or (ad and n['name'] not in ad):continue
        r[n['name']]={j['materials'][p['material']]['name']:(ac(p['attributes']['POSITION']).astype(float),ac(p['indices']).reshape(-1,3).astype(int),ac(p['attributes']['TEXCOORD_0']).astype(float),ac(p['attributes']['NORMAL']).astype(float)) for p in j['meshes'][n['mesh']]['primitives']}
    return r
def ada(P,F):
    """bağlı parçalar: her üçgenin parça numarası"""
    _,u=np.unique(np.round(P,5),axis=0,return_inverse=True);u=u.ravel();n=u.max()+1;e=u[F];_,l=cc(coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,2]])),(n,n)),directed=False);t=l[e[:,0]];_,t=np.unique(t,return_inverse=True);return t.ravel()
def yapraklar(P,F,U,sec=None,sira=3,buy=1.,pay=.0):
    """her yaprak adası -> sira x 2 köşelik kıvrık şerit"""
    t=ada(P,F);o=np.argsort(t,kind='stable');b=np.r_[0,np.flatnonzero(np.diff(t[o]))+1,len(o)];PP=[];FF=[];UU=[];OO=[];n=0
    for k in(range(len(b)-1) if sec is None else sec):
        v=np.unique(F[o[b[k]:b[k+1]]]);p=P[v];u=U[v];lo,hi=u.min(0)-pay,u.max(0)+pay;s=np.maximum(hi-lo,1e-6);q=(u-lo)/s*2-1
        ge=np.stack([np.ones(len(q)),q[:,0],q[:,1],q[:,0]**2,q[:,1]**2,q[:,0]*q[:,1]],1);ge=ge if len(v)>=8 else ge[:,:3];c=np.linalg.lstsq(ge.T@ge+np.eye(ge.shape[1])*1e-4*len(v),ge.T@p,rcond=None)[0]
        uz=1 if np.linalg.norm(c[2])>np.linalg.norm(c[1]) else 0;a=np.linspace(-1,1,sira);g=np.array([(x,y) if uz else (y,x) for y in a for x in(-1,1)]);G=np.stack([np.ones(len(g)),g[:,0],g[:,1],g[:,0]**2,g[:,1]**2,g[:,0]*g[:,1]],1)[:,:ge.shape[1]];r=G@c;pl,ph=p.min(0),p.max(0);e_=np.ptp(p,0).max()*.06;r=np.clip(r,pl-e_,ph+e_);m=p.mean(0);r=m+(r-m)*buy
        f=[]
        for i in range(sira-1):w=2*i;f+=[(w,w+1,w+3),(w,w+3,w+2)]
        f=np.array(f);ref=F[o[b[k]]];rn=np.cross(P[ref[1]]-P[ref[0]],P[ref[2]]-P[ref[0]]);
        if (np.cross(r[f[0,1]]-r[0],r[f[0,2]]-r[0])@rn)<0:f=f[:,::-1]
        PP.append(r);UU.append(lo+(g+1)/2*s);FF.append(f+n);OO.append(np.full(len(r),k));n+=len(r)
    return np.concatenate(PP),np.concatenate(FF),np.concatenate(UU),np.concatenate(OO)
def seyrelt(P,F,U,hedef):
    """Blender ile üçgen azalt (uv korunur)"""
    bpy.ops.wm.read_factory_settings(use_empty=True);V,ix,inv=np.unique(np.round(P,5),axis=0,return_index=True,return_inverse=True);inv=inv.ravel();f=inv[F];ok=(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2]);f=f[ok];u=U[F[ok]];m=bpy.data.meshes.new('m');m.vertices.add(len(V));m.vertices.foreach_set('co',V.ravel());m.loops.add(len(f)*3);m.loops.foreach_set('vertex_index',f.ravel().astype('i4'));m.polygons.add(len(f));m.polygons.foreach_set('loop_start',np.arange(0,len(f)*3,3,dtype='i4'));m.update(calc_edges=True);l=m.uv_layers.new();l.data.foreach_set('uv',u.astype('f4').ravel())
    o=bpy.data.objects.new('o',m);bpy.context.collection.objects.link(o);bpy.context.view_layer.objects.active=o;o.select_set(True);x=o.modifiers.new('d','DECIMATE');x.ratio=min(1,hedef/len(f));x.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d');m=o.data;m.calc_loop_triangles()
    P=np.array([v.co[:] for v in m.vertices]);T=np.array([t.vertices[:] for t in m.loop_triangles]);Lp=np.array([t.loops[:] for t in m.loop_triangles]);u=np.empty(len(m.loops)*2);m.uv_layers[0].data.foreach_get('uv',u);u=u.reshape(-1,2);N=vnorm(P,T);return P[T].reshape(-1,3),np.arange(len(T)*3).reshape(-1,3),u[Lp].reshape(-1,2),N[T].reshape(-1,3)
def ornekle(bv,P,N,L,n=14,sinir=5000):
    k=np.random.default_rng(3).choice(len(P),min(len(P),sinir),replace=False);a=golge(bv,P[k],N[k],L,n,.012);d,q=cKDTree(P[k]).query(P,k=min(5,len(k)));w=1/(d+.01);return (a[q]*w).sum(1)/w.sum(1)
def alfa(im,al=None,esik=(.035,.11)):
    """siyah zeminli dokudan saydamlık; kenar rengi dışarı taşırılır ki uzakta siyah hale olmasın"""
    from scipy.ndimage import distance_transform_edt as ed,gaussian_filter as gf
    a=np.asarray(im.convert('RGB')).astype('f4')/255;m=ss(esik[0],esik[1],a.max(2)) if al is None else np.asarray(al.convert('L').resize(im.size,Image.LANCZOS)).astype('f4')/255;ic=m>.75;ix=ed(~ic,return_distances=False,return_indices=True);a=a[ix[0],ix[1]];return a,m
def yazd(a,n,q=88,m=None,s=None):
    im=Image.fromarray(np.clip((np.dstack([a,m]) if m is not None else a)*255+.5,0,255).astype(np.uint8))
    if s and im.size[0]!=s:im=im.resize((s,s),Image.LANCZOS)
    im.save(gltf.OUT+n+'.webp',quality=q,method=4,**({'exact':True} if m is not None else {}));print(n,im.size,os.path.getsize(gltf.OUT+n+'.webp')>>10,'KB',flush=True)
def dugum(g,ad,P,N,U,F,C,mat):
    c=np.repeat(np.clip(C,0,1)[:,None],3,1) if C.ndim==1 else np.clip(C,0,1);f,t=gltf.weld(P[F].reshape(-1,3),N[F].reshape(-1,3)*.3,U[F].reshape(-1,2)*3,c[F].reshape(-1,3)*.2);p=lambda a:a[F].reshape(-1,a.shape[1])[f];g.node(ad,[g.prim(p(P),p(N),np.clip(p(U),0,1),t,mat,C=p(c))]);print('  ',ad,'üçgen',len(t),'köşe',len(f),P.min(0).round(2),P.max(0).round(2),flush=True)
