import ctypes,numpy as np,os
L=ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)),'libhiz.so'));p=lambda a:a.ctypes.data_as(ctypes.c_void_p);f=ctypes.c_float
def raster(uv,R):
    uv=np.ascontiguousarray(uv,'f4');i=np.full(R*R,-1,'i4');b=np.zeros((R*R,3),'f4');L.raster(p(uv),len(uv),R,p(i),p(b),f(1));s=np.where(i>=0,np.arange(R*R,dtype='i4'),-1).astype('i4');s=np.ascontiguousarray(s);L.yayil(p(s),R);return i[s].reshape(R,R),b[s].reshape(R,R,3),(i>=0).reshape(R,R)
def noise(P,fr,seed=0,oct=4,an=(1,1,1)):
    q=np.ascontiguousarray(P.reshape(-1,3),'f4');o=np.empty(len(q),'f4');L.noise(p(q),ctypes.c_long(len(q)),f(fr),ctypes.c_uint32(seed),oct,f(an[0]),f(an[1]),f(an[2]),p(o));return o.reshape(P.shape[:-1])
def hucre(P,fr,seed=0):
    q=np.ascontiguousarray(P.reshape(-1,3),'f4');o=np.empty((len(q),2),'f4');L.hucre(p(q),ctypes.c_long(len(q)),f(fr),ctypes.c_uint32(seed),p(o));return o.reshape(P.shape[:-1]+(2,))
def ornek(T,uv):
    T=np.ascontiguousarray(T,'f4');q=np.ascontiguousarray(uv.reshape(-1,2),'f4');o=np.empty((len(q),T.shape[2]),'f4');L.ornek(p(T),T.shape[0],T.shape[1],T.shape[2],p(q),ctypes.c_long(len(q)),p(o));return o.reshape(uv.shape[:-1]+(T.shape[2],))
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
srgb=lambda a:np.where(a<.0031308,a*12.92,1.055*np.clip(a,1e-6,1)**(1/2.4)-.055)
lin=lambda a:np.where(a<.04045,a/12.92,((a+.055)/1.055)**2.4)
def vnorm(P,T):
    t=P[T];n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);N=np.zeros_like(P)
    for i in range(3):np.add.at(N,T[:,i],n)
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
