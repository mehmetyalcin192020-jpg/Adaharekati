# teğet uzayı normal dokusu, ortam gölgesi, eğrilik
from parca import *
from scipy.spatial import cKDTree
def yonler(n=22,seed=1):r=np.random.default_rng(seed).normal(size=(n,3));return n1(r)
def golge(bv,P,N,L=.11,n=22,kay=.0025):
    D_=yonler(n);r=np.ones(len(P));dn=N@D_.T;S=np.sign(dn);S[S==0]=1
    for i in range(len(P)):
        o=Vector(P[i]+N[i]*kay);h=0;w=0
        for j in range(n):
            c=abs(dn[i,j]);w+=c;t=bv.ray_cast(o,Vector(D_[j]*S[i,j]),L)
            if t[0] is not None:h+=c*(1-t[3]/L)
        r[i]=1-h/max(w,1e-6)
    return r
def egrilik(P,F):
    """köşe eğriliği (dışbükey +) ve komşu yumuşatıcı"""
    V,Fw=birlestir(P,F);kd=cKDTree(V).query(P)[1];e=np.unique(np.sort(np.concatenate([Fw[:,[0,1]],Fw[:,[1,2]],Fw[:,[2,0]]]),1),axis=0);N=vnorm(V,Fw);cn=np.maximum(np.bincount(e.ravel(),minlength=len(V)),1);d=V[e[:,1]]-V[e[:,0]];l=np.maximum(np.linalg.norm(d,axis=1),1e-6);c=np.zeros(len(V));np.add.at(c,e[:,0],-(d*N[e[:,0]]).sum(1)/l);np.add.at(c,e[:,1],(d*N[e[:,1]]).sum(1)/l);c/=cn
    def sm(x,k):
        for _ in range(k):s=np.zeros(len(V));np.add.at(s,e[:,0],x[e[:,1]]);np.add.at(s,e[:,1],x[e[:,0]]);x=(x+s/cn)/2
        return x
    return V,N,kd,c,sm
def normal(lP,lF,lN,lU,NO,H,R,guc=1.):
    UL=lU;idx,bc,_=raster(UL,R);t=lP[lF];d1,d2=t[:,1]-t[:,0],t[:,2]-t[:,0];a1,a2=UL[:,1]-UL[:,0],UL[:,2]-UL[:,0];det=a1[:,0]*a2[:,1]-a2[:,0]*a1[:,1];det=np.where(np.abs(det)<1e-14,1e-14,det);T=((d1*a2[:,1:2]-d2*a1[:,1:2])/det[:,None]).astype('f4');B=((d2*a1[:,0:1]-d1*a2[:,0:1])/det[:,None]).astype('f4');out=np.zeros((R*R,3),'f4')
    gx=np.gradient(H,axis=1).ravel();gy=np.gradient(H,axis=0).ravel()
    for s in range(0,R*R,1<<21):
        e=min(s+(1<<21),R*R);f=idx.ravel()[s:e];b=bc.reshape(-1,3)[s:e];n=n1(np.einsum('ij,ijk->ik',b,lN[lF[f]]));t_=T[f];b_=B[f];st=np.linalg.norm(t_,axis=1)/R;sb=np.linalg.norm(b_,axis=1)/R;t_=n1(t_-n*(t_*n).sum(1,keepdims=True));b_=n1(b_-n*(b_*n).sum(1,keepdims=True));o=NO.reshape(-1,3)[s:e];q=np.stack([(o*t_).sum(1),(o*b_).sum(1),np.maximum((o*n).sum(1),.15)],1);sk=(t_*b_).sum(1);x_=(q[:,0]-sk*q[:,1])/np.maximum(1-sk*sk,.3);y_=(q[:,1]-sk*q[:,0])/np.maximum(1-sk*sk,.3);q[:,0]=x_-np.clip(gx[s:e]/np.maximum(st,1e-6),-1.5,1.5)*guc*q[:,2];q[:,1]=y_-np.clip(gy[s:e]/np.maximum(sb,1e-6),-1.5,1.5)*guc*q[:,2];out[s:e]=n1(q)
    return out.reshape(R,R,3)
