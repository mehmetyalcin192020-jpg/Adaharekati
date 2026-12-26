from ot_ortak import *;import pickle
g=gltf.G();mt=[g.mat('agac_govde','agac_govde_renk.webp','agac_govde_normal.webp','agac_govde_orm.webp',ao=False),g.mat('agac','agac_renk.webp','agac_normal.webp','agac_orm.webp',ao=False,alphaMode='MASK',alphaCutoff=.5,doubleSided=True)]
IM=lin(np.asarray(Image.open(gltf.OUT+'agac_govde_renk.webp').convert('RGB').resize((1024,1024),Image.BOX))/255.)
def kumsuz(P,N,U,F,C):
    '''tarama zeminindeki kumu atar, gövdenin açık alt kenarını toprağın içine uzatır'''
    b=np.array([[1/3,1/3,1/3],[.8,.1,.1],[.1,.8,.1],[.1,.1,.8]]);uv=np.einsum('sk,tkc->tsc',b,U[F]);c=IM[np.clip((uv[...,1]*1024).astype(int),0,1023),np.clip((uv[...,0]*1024).astype(int),0,1023)].mean(1);L=c.mean(-1)
    nf=n1(np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]));y=P[F][...,1].max(1);yy=P[:,1].min();at=(y<yy+.75)&((np.abs(nf[:,1])>.72)&(y<yy+.40)|(L>.21)&(np.abs(nf[:,1])>.35)|(P[F][...,1].mean(1)<yy+.05));print('    kum',at.sum(),'/',len(F),np.percentile(L,[5,50,95]).round(3))
    C=C*np.interp(P[:,1],[yy,yy+.08,yy+.35],[.28,.34,1]) if C.ndim==1 else C*np.interp(P[:,1],[yy,yy+.08,yy+.35],[.28,.34,1])[:,None]*[1,.95,.85];F=F[~at];K=np.unique(np.round(P*2e4),axis=0,return_inverse=True)[1].reshape(-1);t=ada(P,F);bb=np.bincount(t);ym=np.zeros(t.max()+1);np.maximum.at(ym,t,P[F][...,1].max(1));F=F[(bb[t]>60)|(ym[t]>yy+.7)]
    e={}
    for a,b_,c_ in F:
        for u,v in((a,b_),(b_,c_),(c_,a)):e.setdefault((min(K[u],K[v]),max(K[u],K[v])),[]).append((u,v))
    ust=np.flatnonzero((P[:,1]>yy+.40)&(P[:,1]<yy+.62)&(U.mean(1)<2));kt=cKDTree(P[ust]*[1,.35,1]);X=[P];Y=[N];Z=[U];W=[C];G=[F];n=len(P)
    for l in e.values():
        if len(l)==1:
            u,v=l[0]
            if max(P[u,1],P[v,1])<yy+.8:q=P[[u,v]].copy();q[:,1]=yy-.38;m=P[:,[0,2]][P[:,1]<yy+.6].mean(0);X.append(np.r_[P[[u,v]],q]);Y.append(np.r_[N[[u,v]],N[[u,v]]]);Z.append(np.r_[U[[u,v]],np.array([UU_ if np.abs(UU_-U[w_]).max()<.12 else U[w_] for w_,UU_ in((w_,U[ust[kt.query(P[w_]*[1,.35,1])[1]]]) for w_ in(u,v))])]);W.append(np.r_[C[[u,v]],C[[u,v]]*.7]);G.append(np.array([(n+1,n,n+2),(n+1,n+2,n+3)]));n+=4
    return tuple(np.concatenate(q) for q in(X,Y,Z,G,W))
for k in range(3):
    for ad,P,N,U,F,C,m in pickle.load(open(f'agac{min(k,1)}.pkl','rb')):
        if k==2:ad='c';s=np.array([-.98,.78,.9]);P=P*s;N=n1(N/s);F=F[:,::-1]
        if m==1:dugum(g,ad[0]+'_2',P-[0,.11,0],N,U,F,C,mt[1]);continue
        P,N,U,F,C=kumsuz(P,N,U,F,C);P=P-[0,.11,0]
        d=(U[F].mean(1)>.5).all(1)
        for i,q in enumerate((~d,d)):v,ix=np.unique(F[q],return_inverse=True);dugum(g,ad[0]+'_'+str(i),P[v],N[v],U[v],ix.reshape(-1,3),C[v],mt[0])
g.save('agac')
