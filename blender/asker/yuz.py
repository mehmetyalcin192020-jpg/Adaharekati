# yüz derisi: gözenek, kırışık, sakal, kaş, dudak, saç dibi, yara izi -> renk/normal/orm (R x R)
from hiz import *
from PIL import Image
from scipy.ndimage import gaussian_filter as gf
import collections
def adalar(U):
    uc=U.mean(1);A=(uc[:,0]>.6)&(uc[:,1]>.14);B=(uc[:,1]>.82)&(uc[:,0]<.6);k=1/.669*.985;o=np.zeros_like(U);o[A]=np.stack([(U[A][...,1]-.149)*k+.005,(U[A][...,0]-.641)*k+.005],-1);o[B]=np.stack([(U[B][...,0]-.233)*k+.005,(U[B][...,1]-.831)*k+.56],-1);return o,A,B
def boya(P,F,UV,A,N,ao,E,rad,tip,R=2048):
    cfg=dict(rusher=dict(ton=(.42,.225,.140),sakal=.75,boya=0,seed=3,goz=(62,74,58),sac=(.055,.040,.030)),gunner=dict(ton=(.36,.185,.112),sakal=.55,boya=1,seed=11,goz=(40,56,70),sac=(.05,.038,.03)),heavy=dict(ton=(.38,.20,.125),sakal=.6,boya=0,seed=5,goz=(50,50,50),sac=(.04,.03,.025)),boss=dict(ton=(.40,.205,.130),sakal=.62,boya=0,seed=23,goz=(88,104,112),sac=(.115,.105,.098)),al=dict(ton=(.43,.235,.150),sakal=.6,boya=0,seed=17,goz=(70,86,98),sac=(.085,.060,.040)),ja=dict(ton=(.40,.235,.135),sakal=.28,boya=0,seed=29,goz=(38,26,18),sac=(.018,.015,.014)))[tip];tone=np.array(cfg['ton']);seed=cfg['seed'];stub=cfg['sakal']
    idx,bc,_=raster(UV,R);I=lambda a:(a[F[idx]]*(bc[...,None] if a.ndim>1 else bc)).sum(2);pos,nor,AO=I(P),n1(I(N)),I(ao);X,y,z=pos[...,0],pos[...,1],pos[...,2];x=np.abs(X);ex,ey=E[0],E[1];u=np.unique(F);q=P[u];nose=q[q[:,2].argmax()]
    cn=collections.Counter(tuple(sorted(e)) for f in F[A] for e in((f[0],f[1]),(f[1],f[2]),(f[2],f[0])));bd=np.array(sorted({v for e,k_ in cn.items() if k_==1 for v in e}));q=P[bd];q=q[(np.abs(q[:,0])<.004)&(q[:,2]>.1)&(q[:,1]<nose[1]-.004)&(q[:,1]>nose[1]-.05)];gap=q[:,1].mean() if len(q) else nose[1]-.022
    g=lambda cx,cy,sx,sy:np.exp(-((x-cx)/sx)**2-((y-cy)/sy)**2)*ss(.0,.05,z)
    n1_=noise(pos,90,seed,4);n2=noise(pos,900,seed+1,3);n3=noise(pos,25,seed+2,3);cel=hucre(pos,1500,seed+30);por=np.clip((cel[...,1]-cel[...,0])*1.4,0,1)
    c=tone[None,None]*np.ones((R,R,3));c*=(.84+.32*n1_)[...,None]*(.93+.14*n2)[...,None]
    # damar ve kan: burun, yanak, kulak kırmızı; alın sarımsı; çene mavimsi
    red=.8*g(0,nose[1],.016,.014)+.6*g(.042,nose[1]+.003,.022,.02)+.4*g(0,gap-.03,.02,.012)+.9*ss(.07,.082,x)*g(.08,ey-.02,.03,.03)+.3*n3+.35*ss(.55,.75,noise(pos,210,seed+31,3))*g(.045,nose[1],.03,.03);c*=1-np.clip(red,0,1.4)[...,None]*np.array([.0,.25,.27]);al=ss(ey+.028,ey+.04,y)*(z>.08)*np.exp(-(x/.045)**2);c*=1+al[...,None]*np.array([.06,.04,-.06])
    leke=ss(.66,.76,noise(pos,420,seed+33,2))*.5;c*=1-leke[...,None]*np.array([.16,.26,.3])
    under=.85*g(ex,ey-.011,.014,.006)+.55*g(ex-.012,ey+.002,.008,.012);c*=1-under[...,None]*np.array([.30,.36,.28])
    # göz kapağı kıvrımı
    kap=np.exp(-((y-(ey+.0085-((x-ex)/.02)**2*.004))/.0012)**2)*g(ex,ey,.017,.02);c*=1-.45*kap[...,None]
    jaw=ss(ey-.055,ey-.085,y)*(1-ss(.066,.082,x))*ss(.0,.045,z)*ss(ey-.185,ey-.135,y);side=ss(.056,.066,x)*ss(ey+.0,ey-.04,y)*ss(.035,.055,z)*(1-ss(.07,.085,z));b=np.clip(jaw+side*.8,0,1)*(1-.65*g(0,gap,.026,.0065))
    kc=hucre(pos*np.array([1,.55,1]),1700,seed+3);dots=ss(.34,.16,kc[...,0]);bb=b*stub*(.35+.75*dots)*(.7+.6*n1_);c=c*(1-bb[...,None])+np.array(cfg['sac'])*1.15*bb[...,None]
    up=np.maximum(0,1-(x/.0255)**2);lip=ss(-.2,.5,1-np.where(y>gap,(y-gap)/(.0062*up**.6+1e-4),(gap-y)/(.0082*up**.6+1e-4)))*(z>.1)*(up>0);c=c*(1-lip[...,None]*.6)+tone*np.array([.62,.36,.34])*lip[...,None]*.6;seam=np.exp(-((y-gap)/.0010)**2)*(x<.026)*(z>.1);c*=1-.8*seam[...,None]
    # kaş: tek tek kıllar
    bx=(x-.010)/.036;by=ey+.0145+.0045*np.sin(np.clip(bx,0,1)*2.2);w=.0056*(1-.5*np.clip(bx,0,1));kil=noise(np.stack([X*2100+y*1500*np.sign(X),y*260,z*200],-1)/300,300,seed+5,2);br=ss(-.1,.15,bx)*(1-ss(.85,1.1,bx))*np.exp(-((y-by)/w)**2)*(z>.06);br=np.clip(br*(.95+.55*(kil-.5)),0,1)*.88;c=c*(1-br[...,None])+np.array(cfg['sac'])*(.55+.7*kil)[...,None]*br[...,None]
    e3=np.sqrt((x-ex)**2+(y-ey)**2+(z-E[2])**2);lid=np.exp(-((e3-rad[0]*.5)/.0011)**2)*g(ex,ey,.018,.0075);c*=1-.78*np.clip(lid,0,1)[...,None]
    hl=ey+.058+.006*(n1_-.5)*2-.05*ss(.05,.078,x);hair=np.maximum(ss(-.003,.006,y-hl)*(z>.02),ss(.045,.03,z)*ss(ey-.052,ey-.035,y)*(1-ss(.0755,.079,x)*ss(.0,.02,z)*ss(ey+.02,ey+.005,y)));hs=noise(pos*np.array([1,.35,1]),1500,seed+7,2);Hh=hair*(.66+.34*ss(.35,.6,hs));c=c*(1-Hh[...,None])+np.array(cfg['sac'])*(.6+.8*hs)[...,None]*Hh[...,None]
    iz=0*x
    if cfg['boya']:
        s=y+X*.55+(n3-.5)*.05;p1=ss(.25,.6,np.sin(s*105+.6))*ss(.38,.5,noise(pos,40,seed+9,3));p2=ss(.35,.7,np.sin(s*105+3.4))*ss(.42,.55,noise(pos,45,seed+10,3));sk=(1-hair)*(1-lip*.4)*ss(-.02,.03,z)*(1-br)
        for p,col in((p1,(.055,.065,.032)),(p2,(.080,.055,.034))):p=p*sk*(.66+.3*n2)*(1-.5*por*0);c=c*(1-p[...,None])+np.array(col)*p[...,None]
    if tip=='boss': # yanaktan çeneye eski kesik izi
        a,b_=np.array([-.034,ey-.010]),np.array([-.052,ey-.066]);d=b_-a;t=np.clip(((X-a[0])*d[0]+(y-a[1])*d[1])/(d@d),0,1);ds=np.hypot(X-a[0]-t*d[0]+.0012*np.sin(t*17),y-a[1]-t*d[1]);iz=np.exp(-(ds/.0013)**2)*(z>.05);k=np.exp(-(ds/.0035)**2)*(z>.05);c=c*(1-iz[...,None]*.55)+np.array([.56,.33,.26])*iz[...,None]*.55;c*=1-(k-iz).clip(0)[...,None]*np.array([.02,.16,.15])
    dirt=ss(.5,.78,noise(pos,38,seed+12,5))*{'rusher':.5,'gunner':.4,'boss':.16,'heavy':.4}.get(tip,.5);c=c*(1-dirt[...,None])+c*np.array([.52,.45,.36])*dirt[...,None];c*=(AO**1.1*.85+.15)[...,None]
    yas={'rusher':.8,'gunner':1.,'boss':1.8,'heavy':1}.get(tip,.9);kr=noise(pos*np.array([1,3.2,1]),260,seed+21,3);wr=np.abs(np.sin((y+.0035*np.cos(x*55)+.0025*n1_)*430));goz=g(ex+.026,ey-.002,.011,.013)*np.abs(np.sin(np.arctan2(y-ey,x-ex)*11+n1_*2));nl=np.exp(-((x-(.022+(nose[1]-y)*.45))/.0022)**2)*ss(gap-.004,gap+.004,y)*ss(nose[1]+.012,nose[1],y)*(z>.08)
    h=.55*por*(1-hair)+.4*kr+yas*(.45*al*wr**.5+.45*goz)-.8*nl*yas*.6+.55*bb*dots+.9*br*kil+1.3*Hh*hs-1.6*seam+.3*lip*noise(pos*np.array([3,.4,1]),700,seed+22,1)-.9*kap+.9*iz;h=gf(h,.6)
    ro=.60-.15*g(0,nose[1]+.01,.02,.03)-.13*al+.12*b+.24*hair-.2*lip+.10*n1_-.10*iz;return dict(renk=c,h=h*.00022,orm=np.stack([AO,np.clip(ro,.3,.95),0*AO],-1),idx=idx,bc=bc,pos=pos,nor=nor,goz=cfg['goz'])
n1=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
def goz_bas(C,NM,O,renk):
    R=C.shape[0];e=Image.open('../dl/mh/makehuman/data/eyes/materials/brown_eye.png').convert('RGB');cx,cy,rr=.29*1024,.71*1024,.2875*1024;s=int(400*R/1024);e=e.crop((int(cx-rr),int(cy-rr),int(cx+rr),int(cy+rr))).resize((s,s),Image.LANCZOS);ea=np.asarray(e).astype(float);yy,xx=np.mgrid[0:s,0:s];rd=np.hypot(xx-s/2,yy-s/2)/(s/2);iris=1-ss(.38,.43,rd);ea=ea*(1-.25*iris[...,None])+iris[...,None]*np.array(renk)*(.25+.75*ss(.14,.3,rd))[...,None]*(.8+.5*(ea[...,:1]/110));ea*=(.80-.28*ss(.5,.95,rd))[...,None];ea*=(1-.55*np.exp(-((rd-.41)/.035)**2))[...,None];x0=int(574*R/1024);C[x0:x0+s,x0:x0+s]=ea;NM[x0:x0+s,x0:x0+s]=[128,128,255];O[x0:x0+s,x0:x0+s]=[255,20,0]
