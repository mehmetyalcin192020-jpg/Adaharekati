# gaz.py ad nx nz adım tohum tür(ates|patlama) : 3B ateş ve duman benzetimi (yalnız numpy + küçük C) -> ad.npz
import numpy as np,ctypes,sys,time;from scipy.fft import rfftn,irfftn
from numpy.ctypeslib import ndpointer as nd
A=sys.argv;ad,nx,nz,N,sd,tur=A[1],int(A[2]),int(A[3]),int(A[4]),int(A[5]),A[6];ny=nx;L=ctypes.CDLL('./libgaz.so');fp=nd('f4',flags='C');L.tasi.argtypes=[fp]*5+[ctypes.c_int]*3+[ctypes.c_float];L.duzelt.argtypes=[fp]*7+[ctypes.c_int]*3+[ctypes.c_float]
sh=(nz,ny,nx);z0=lambda:np.zeros(sh,'f4');u,v,w,T,D,Y=[z0() for _ in range(6)];g=np.random.default_rng(sd);t0=time.time()
kz=np.fft.fftfreq(nz)[:,None,None]*2*np.pi;ky=np.fft.fftfreq(ny)[None,:,None]*2*np.pi;kx=np.fft.rfftfreq(nx)[None,None,:]*2*np.pi
sx,sy,sz=np.sin(kx).astype('f4'),np.sin(ky).astype('f4'),np.sin(kz).astype('f4');K=sx*sx+sy*sy+sz*sz;K[K<1e-9]=1e9
def adv(f,dt):a=np.empty_like(f);b=np.empty_like(f);c=np.empty_like(f);L.tasi(f,a,u,v,w,nx,ny,nz,dt);L.tasi(a,b,u,v,w,nx,ny,nz,-dt);L.duzelt(f,a,b,c,u,v,w,nx,ny,nz,dt);return c
Z,Yy,X=np.meshgrid(np.arange(nz),np.arange(ny),np.arange(nx),indexing='ij',sparse=True);s=nx/100
def gur(k,t):
    q=np.random.default_rng(t);f=rfftn(q.standard_normal(sh).astype('f4'),workers=4);r=np.sqrt(kx**2+ky**2+kz**2)*nx/6.283;f*=np.exp(-((r-k)/(k*.5))**2);a=irfftn(f,s=sh,workers=4);return (a/a.std()).astype('f4')
PAT=tur=='patlama'
if PAT:
    n1,n2=gur(5,sd),gur(12,sd+1);cz=40*s;R=np.sqrt((X-nx/2)**2+(Yy-ny/2)**2+(Z-cz)**2)+1e-3;b_=np.clip((19*s*(1+.20*n1+.12*n2)-R)/(2.2*s),0,1).astype('f4');Y=b_*(.9+.25*n2);T=b_*1.3;hz=b_*(2.6+.8*n1+.6*n2)*s;u=(hz*(X-nx/2)/R).astype('f4');v=(hz*(Yy-ny/2)/R).astype('f4');w=(hz*((Z-cz)/R*1.0+.12)).astype('f4')
src=[(nx/2+g.normal()*nx*.11,ny/2+g.normal()*ny*.08,g.uniform(4,7)*s) for _ in range(5)]
def grad(f):return np.gradient(f,axis=2),np.gradient(f,axis=1),np.gradient(f,axis=0)
for n in range(N):
    if tur=='ates':
        for i,(cx,cy,r) in enumerate(src):
            if tur=='patlama':cx,cy=nx/2+g.normal()*5*s,ny/2+g.normal()*5*s;cz=12*s+g.normal()*3*s;r=9*s
            else:cx+=np.sin(n*.31+i*2)*2*s;cy+=np.cos(n*.27+i)*2*s;cz=3*s
            m=np.clip(1.4-np.sqrt((X-cx)**2+(Yy-cy)**2+((Z-cz)*(1 if tur=='patlama' else 1.6))**2)/r,0,1).astype('f4');Y=np.maximum(Y,m*(.75+.5*g.random(sh,dtype='f4')));T=np.maximum(T,m)
            if tur=='patlama':u+=m*(X-cx)/r*2.6*s;v+=m*(Yy-cy)/r*2.6*s;w+=m*((Z-cz)/r*2.2+1.6)*s
    dt=1.
    # yanma: yakıt ısıya ve dumana döner
    b=np.minimum(Y,.055*(T>.12));Y-=b;T+=b*3.2;D+=b*2.3;T*=.972;T-=.006*T**3;np.clip(T,0,3,out=T);D*=.996
    w+=((.03 if PAT else .115)*T-.006*D)*s
    ox=np.gradient(w,axis=1)-np.gradient(v,axis=0);oy=np.gradient(u,axis=0)-np.gradient(w,axis=2);oz=np.gradient(v,axis=2)-np.gradient(u,axis=1);m=np.sqrt(ox*ox+oy*oy+oz*oz);gx,gy,gz=grad(m);l=np.sqrt(gx*gx+gy*gy+gz*gz)+1e-5;gx/=l;gy/=l;gz/=l;e=.45 if PAT else .32
    u+=e*(gy*oz-gz*oy);v+=e*(gz*ox-gx*oz);w+=e*(gx*oy-gy*ox);u[:]*=.995;v*=.995;w[0]=0
    un,vn,wn=[adv(q,dt).astype('f4') for q in(u,v,w)];T,D,Y=[adv(q,dt).astype('f4') for q in(T,D,Y)];top=np.clip((nz-Z)/(14*s),0,1).astype('f4');un*=top;vn*=top;wn*=top
    U,V,W=[rfftn(q,workers=4) for q in(un,vn,wn)];d=(sx*U+sy*V+sz*W)/K;u,v,w=[irfftn(a-k*d,s=sh,workers=4).astype('f4') for a,k in((U,sx),(V,sy),(W,sz))]
    if n%20==0:print(n,round(time.time()-t0),T.max().round(2),D.max().round(2),w.max().round(1),flush=True)
np.savez(ad+'.npz',T=T,D=D);print('bitti',round(time.time()-t0))
