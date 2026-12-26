# goz.py npz... : gazı yandan görüntüye çevirir (ışıma + soğurma + iç ışık) -> doğrusal RGBA, öncarpımlı
import numpy as np,sys;from scipy.ndimage import gaussian_filter as gf,zoom,map_coordinates
def ates(T):
    """sıcaklık -> kara cisim benzeri renk"""
    t=np.clip((T-.42)/1.25,0,None);return np.stack([t**1.3*3.4,t**2.15*1.55,t**3.6*.55],-1)
def plaka(f,buy=3,yog=.085,isik=(1.,.42,.12),gok=(.030,.036,.046),ek=1.,aci=0):
    d=np.load(f);T,D=d['T'],d['D'];s=T.shape[2]/100;E=ates(T)*np.clip(T*1.6,0,1)[...,None]
    e=E.mean(-1);G=sum(gf(e,q*s)*k for q,k in((3,.6),(9,1.6),(22,3.4)));top=np.exp(-np.cumsum(D[::-1],0)[::-1]*yog*.8/s)
    sm=.05+.0*D;S=np.asarray(isik)*G[...,None]*2.2+np.asarray(gok)*top[...,None]
    dt=yog*D/s;kes=np.clip(1-T*.55,.25,1);dt=dt*kes;t=np.exp(-np.cumsum(dt,1));a=1-np.exp(-dt);C=((S*a[...,None]*.55+E*.055*ek/s)*t[...,None]).sum(1);A=1-t[:,-1]
    o=np.concatenate([C,A[...,None]],-1)[::-1];return np.maximum(zoom(o,(buy,buy,1),order=3),0)
def ton(c):c=np.maximum(c,0);c=c*(2.51*c+.03)/(c*(2.43*c+.59)+.14);return np.clip(c,0,1)**(1/2.2)
def son(c,tohum=3,kiv=True):
    """doğrusal görüntü -> parıltı, kıvılcım, renk düzeni, gren"""
    H,W=c.shape[:2];k=W/1920;q=np.random.default_rng(tohum)
    b=np.clip(c-.75,0,6);g=sum(np.stack([gf(b[...,i],s*k) for i in range(3)],-1)*a for s,a in((5,.16),(22,.13),(80,.11)));c=c+g
    return c
def bitir(c,tohum=5):
    H,W=c.shape[:2];q=np.random.default_rng(tohum);x=ton(np.maximum(c,0)*1.18);l=x.mean(-1,keepdims=True)
    x=x+np.array([-.012,.002,.018])*(1-l)**2+np.array([.02,.004,-.02])*l*l;x=l+(x-l)*1.06;x=x+(x-.42)*.10*np.clip(x*4,0,1)
    n=gf(q.standard_normal((H,W)),.6*W/1920+.2);n/=n.std();return np.clip(x+n[...,None]*.011*(1-.5*l),0,1)
if __name__=='__main__':
    from PIL import Image
    I=[]
    for f in sys.argv[1:]:
        p=plaka(f+'.npz',max(1,int(round(600/np.load(f+'.npz')['T'].shape[0]))));bg=np.array([.10,.09,.085]);c=p[...,:3]+bg*(1-p[...,3:]);I.append(Image.fromarray((ton(c)*255).astype('u1')))
    w=sum(i.width for i in I);o=Image.new('RGB',(w,max(i.height for i in I)));x=0
    for i in I:o.paste(i,(x,0));x+=i.width
    o.save('../shot/gz.jpg')
