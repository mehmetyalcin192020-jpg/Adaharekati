# Üç dingilli askerî kamyon: kaput, ayrı çamurluklar, camlı kabin, ahşap kasa, çemberli branda (kendi modelimiz)
from arac import *
R=int(sys.argv[1]) if len(sys.argv)>1 else 4096
wz=[2.28,-1.42,-2.52];rt=.50;tw=.235;XW=.93
# ---- şasi
for s in(1,-1):
    ek('demir',lev([(3.12,.74),(3.12,.86),(-3.35,.90),(-3.35,.76)],.07,'x',s*.40,bev=.008))
for z in(2.9,1.6,.55,-.5,-1.42,-2.0,-2.52,-3.25):ek('demir',kut((0,.81,z),(.74,.10,.08),.01))
# lastik: yanak, omuz, derin dişler
yan=[(.255,-.085),(.262,-.105),(.30,-.118),(.40,-.122),(.455,-.112),(.478,-.095)]
las=torna(yan+[(.480,-.05),(.482,0),(.480,.05)]+[(a,-b) for a,b in yan[::-1]]+[(.250,.07),(.250,-.07)],(0,0,0),(1,0,0),72)
def dis(s,o):
    q=[];a0=o;
    for (x0,x1,da0,da1) in((.006,.112,.0,.045),):
        V=[]
        for r_ in(.470,.500):
            for x,a in((x0,da0-.028),(x1,da1-.028),(x1,da1+.034),(x0,da0+.022)):V.append((s*x,(r_-(.010 if x>.1 and r_>.48 else 0))*np.cos(a),(r_-(.010 if x>.1 and r_>.48 else 0))*np.sin(a)))
        q=bmes(V,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],bev=.005,seg=1)
    return q
jant=torna([(.250,-.10),(.258,-.108),(.264,-.10),(.255,-.085),(.235,-.06),(.225,.0),(.20,.035),(.15,.045),(.105,.04),(.10,.02),(.02,.02)],(0,0,0),(1,0,0),56)
D=[(I3,np.array([XW,rt,wz[0]])),(AY,np.array([-XW,rt,wz[0]]))]
for z in wz[1:]:D+=[(I3,np.array([XW+.06,rt,z])),(AY,np.array([-XW-.06,rt,z]))]
IC=[(AY,np.array([XW-.20,rt,z])) for z in wz[1:]]+[(I3,np.array([-XW+.20,rt,z])) for z in wz[1:]]
H_=D+IC
cv=lambda x:[(R_@np.diag([-1.,1,1]) if 0 else R_,t) for R_,t in x]
ek('lastik',las,H_,28)
for s,o in((1,0),(-1,np.pi/30)):ek('lastik',dis(s,0),[(R_@rx(a+o),t) for R_,t in H_ for a in np.arange(30)*np.pi/15],35)
ek('boya',jant,[(R_@np.diag([-1.,1,1]),t) for R_,t in D[2:]]+D[:2]+[(I3@np.diag([1.,1,1]),t) for R_,t in IC[:0]],aci=45)
ek('boya',torna([(.095,-.02),(.095,.05),(.085,.075),(.05,.085),(1e-4,.086)],(0,0,0),(1,0,0),28),[(R_,t+R_@np.array([.02,0,0])) for R_,t in D])
def cokciv(mt,rr,n,yuv,x,r=.014,h=.016):p=torna([(r,-.01),(r,h*.75),(r*.86,h),(1e-4,h)],(0,0,0),(1,0,0),6,ref=(0,1,.1));ek(mt,p,[(R_,R_@np.array([x,rr*np.cos(a),rr*np.sin(a)])+t) for R_,t in yuv for a in np.arange(n)*2*np.pi/n],30)
cokciv('demir',.135,8,D[:2],.043);cokciv('demir',.135,8,D[2:],-.018);cokciv('boya',.066,6,D,.10,.009,.012)
# delikli jant
for a in np.arange(6)*np.pi/3+.5:ek('kara',don(torna([(1e-4,.0),(.026,0),(.028,-.004)],(0,0,0),(1,0,0),16),I3,(.041,.19*np.cos(a),.19*np.sin(a))),D[:2])
# dingiller, diferansiyel, makaslar, şaft
for z in wz:
    ek('demir',torna([(1e-4,-.80),(.055,-.80),(.055,-.16),(.10,-.13),(.17,-.06),(.18,.0),(.17,.06),(.10,.13),(.055,.16),(.055,.80),(1e-4,.80)],(0,rt,z),(1,0,0),28),aci=50);ek('demir',torna([(.13,0),(.10,.12),(.05,.16),(.04,.24)],(0,rt,z),(0,0,1),24))
for s in(1,-1):
    for k in range(6):L_=.62-.075*k;ek('demir',serit([(wz[0]+t*L_,.63+.055*(t*L_/.62)**2-.015*k) for t in np.linspace(-1,1,9)],[(s*.46-.035,0),(s*.46+.035,0),(s*.46+.035,-.012),(s*.46-.035,-.012)][::-1]))
    for k in range(7):L_=.72-.08*k;ek('demir',serit([(-1.97+t*L_,.60+.06*(t*L_/.72)**2+.015*k) for t in np.linspace(-1,1,9)],[(s*.46-.04,0),(s*.46+.04,0),(s*.46+.04,-.012),(s*.46-.04,-.012)][::-1]))
    ek('demir',kut((s*.46,.72,-1.97),(.12,.22,.18),.02))
for a,b in(((0,.72,1.2),(0,.58,2.02)),((0,.72,1.0),(0,.55,-1.2)),((0,.50,-1.62),(0,.50,-2.3))):ek('demir',boru(dizi(a,b,3),.032,14))
ek('demir',kut((0,.70,1.12),(.34,.30,.5),.05));ek('demir',boru(kiv([(-.30,.62,1.7),(-.34,.58,.8),(-.36,.60,0),(-.55,.62,-.6),(-.98,.60,-.75)],24),.028,14));ek('demir',sil(.085,.75,(-.36,.60,.15),(0,0,1),24,.02))
# ---- kaput ve motor bölmesi
kap=[(-.42,.98),(-.46,1.30),(-.42,1.46),(-.28,1.545),(0,1.575),(.28,1.545),(.42,1.46),(.46,1.30),(.42,.98)]
ek('boya',kat([(x*.86,y,3.02) for x,y in kap],[(x*1.14,y+(.05 if y>1.2 else 0),1.55) for x,y in kap],bev=.012,seg=2,aci=25),aci=45)
ek('boya',lev([(1.52,1.605),(1.52,1.645),(3.04,1.588),(3.04,1.55)],.035,'x',0,bev=.006))
for s in(1,-1):
    for i in range(9):
        z=1.80+i*.115;x=.445*(1.14-.28*(z-1.55)/1.47);ek('boya',kut((s*(x+.004),1.24,z),(.026,.20,.050),.004,ry(s*.35)));ek('kara',kut((s*(x+.002),1.24,z+.035),(.006,.17,.022),.002))
    ek('demir',kut((s*.50,1.06,2.25),(.02,.05,.10),.006));tutamak('demir',(s*.475,1.40,2.75),(s*.50,1.40,2.62),(s,0,0),.007,.035)
# ızgara: çerçeve, dikey çubuklar, radyatör
ek('boya',lev([(-.44,.90),(-.47,1.30),(-.42,1.48),(-.27,1.575),(0,1.605),(.27,1.575),(.42,1.48),(.47,1.30),(.44,.90)],.09,'z',3.06,bev=.022,seg=3,kes=[kut((0,1.215,3.06),(.70,.50,.4),.05)[:2]]),aci=45)
ek('kara',kut((0,1.215,3.02),(.74,.54,.02),.004))
for x in np.linspace(-.31,.31,13):ek('boya',kut((x,1.215,3.085),(.014,.50,.030),.005))
ek('boya',kut((0,1.215,3.085),(.70,.018,.034),.006));ek('boya',sil(.045,.05,(0,1.615,2.99),(0,1,0),20,.012))
# tampon, çeki kancası, farlar
ek('boya',lev([(-1.12,3.24),(-1.12,3.30),(-1.02,3.36),(1.02,3.36),(1.12,3.30),(1.12,3.24)],.22,'y',.80,bev=.015));civ('boya',[(x,y,3.362) for x in(-.52,-.40,.40,.52) for y in(.75,.85)],(0,0,1),.018,.014)
for s in(1,-1):
    ek('demir',boru(kiv([(s*.62,.84,3.36),(s*.62,.86,3.47),(s*.62,.78,3.50),(s*.62,.72,3.42)],12),.022,12));c=np.array([s*.70,1.34,2.98]);ek('boya',torna([(1e-4,-.15),(.06,-.14),(.10,-.08),(.115,0),(.120,.02),(.112,.03)],c,(0,0,1),36));ek('krom',torna([(.112,.028),(.106,.036),(.100,.028)],c,(0,0,1),36));ek('fener',torna([(.102,.026),(.07,.040),(1e-4,.048)],c,(0,0,1),36));ek('demir',boru(dizi(c+[0,-.10,-.04],(s*.72,1.12,2.86),3),.022,10))
    for x in(-.10,-.05,0,.05,.10):ek('demir',boru(kiv([c+[x,-np.sqrt(.0145-x*x),.03],c+[x,0,.075],c+[x,np.sqrt(.0145-x*x),.03]],7),.0035,5))
# ---- çamurluklar
a=np.linspace(.15,np.pi-.62,16);yy=[(wz[0]+.70,.80)]+[(wz[0]+.66*np.cos(t),.54+.62*np.sin(t)) for t in a]+[(1.585,.76),(1.52,.69),(1.44,.655),(1.34,.645),(1.1,.643),(.8,.641),(.52,.64)]
ke=[(.47,.0),(.95,.0),(1.05,-.012),(1.10,-.05),(1.105,-.11),(1.092,-.11),(1.088,-.055),(1.045,-.024),(.95,-.012),(.47,-.012)]
ek('boya',serit(kiv(yy,56)[::-1],ke),[(I3,np.zeros(3)),(AY,np.zeros(3))],aci=50)
iki('boya',lev([(2.95,.98),(1.55,.98),(1.45,.66),(1.60,.70),(1.75,1.05),(2.28,1.17),(2.78,1.05)],.012,'x',.475,bev=.003))
for z in np.linspace(.62,1.32,7):iki('demir',kut((.80,.652,z),(.50,.008,.018),.002))
# ---- kabin: içi boş kabuk, pencereler kesilir
z0,z1,y0,y1=.42,1.56,.92,2.16
dis_=lambda e:([( -1.0+e,y0+e,z0+e),(1.0-e,y0+e,z0+e),(1.0-e,y0+e,z1-e),(-1.0+e,y0+e,z1-e)],[(-.97+e,1.55,z0+e),(.97-e,1.55,z0+e),(.97-e,1.55,z1-e),(-.97+e,1.55,z1-e)],[(-.88+e,y1-e,z0+.03+e),(.88-e,y1-e,z0+.03+e),(.88-e,y1-e,z1-.16-e),(-.88+e,y1-e,z1-.16-e)])
def uc(q):A,B_,C_=q;f=[(3,2,1,0),(8,9,10,11)]+[(i+4*k,(i+1)%4+4*k,(i+1)%4+4*k+4,i+4*k+4) for k in(0,1) for i in range(4)];return A+B_+C_,f
cam_on=[kut((s*.41,1.80,1.50),(.70,.36,.6),.05)[:2] for s in(1,-1)];cam_yan=[kut((s*.95,1.79,1.0),(.6,.40,.62),.06)[:2] for s in(1,-1)];cam_ar=[kut((0,1.84,.42),(.80,.26,.4),.05)[:2]]
V,F_=uc(dis_(0));ek('boya',bmes(V,F_,bev=.035,seg=3,kes=[uc(dis_(.035))]+cam_on+cam_yan+cam_ar,aci=25),aci=42)
V,F_=uc(dis_(.036));
for s in(1,-1):
    n_=n1(np.array([0,.16,.61]));ek('cam',don(kut((0,0,0),(.71,.40,.006),.002),rx(-np.arctan2(.16,.61)),(s*.41,1.80,1.473)));ek('kara',don(lev(dikd(-.375,.375,-.205,.205),.014,'z',0,kes=[kut((0,0,0),(.67,.33,.2),.04)[:2]],bev=.004),rx(-np.arctan2(.16,.61)),(s*.41,1.80,1.496)))
    if s>0:ek('cam',don(kut((0,0,0),(.006,.24,.64),.002),rz(.145),(s*.947,1.70,1.0)))
    ek('demir',boru(dizi((s*.41,2.02,1.46),(s*.30,1.70,1.535),3),.006,6));ek('kara',boru(dizi((s*.20,1.74,1.523),(s*.40,1.67,1.54),3),.008,6))
ek('cam',kut((0,1.84,.447),(.84,.30,.006),.002))
# kapı çizgisi, menteşe, kol, basamak, ayna
for s in(1,-1):
    X=lambda y:s*(1.0-.03*(y-.92)/.63 if y<1.55 else .97-.09*(y-1.55)/.61)
    ek('boya',serit([(z,y) for z,y in((.58,1.02),(.58,1.56))],[(X(1.3)-.012,.006),(X(1.3)+.014,.006),(X(1.3)+.014,-.006),(X(1.3)-.012,-.006)][::1 if s>0 else -1]));
    P_=[(.58,1.0),(1.42,1.0),(1.42,1.56)];ek('kara',boru([(X(1.0)+s*.001,1.0,.58),(X(1.0)+s*.001,1.0,1.0),(X(1.0)+s*.001,1.0,1.42)],.006,6));ek('kara',boru([(X(1.0)+s*.001,1.0,1.42),(X(1.28)+s*.001,1.28,1.42),(X(1.55)+s*.001,1.55,1.42)],.006,6));ek('kara',boru([(X(1.0)+s*.001,1.0,.58),(X(1.55)+s*.001,1.55,.58)],.006,6))
    for y in(1.12,1.46):ek('boya',sil(.018,.10,(X(y)+s*.012,y,1.44),(0,1,0),12));ek('boya',kut((X(y)+s*.004,y,1.37),(.014,.05,.14),.005))
    ek('demir',boru(kiv([(X(1.4),1.40,.66),(X(1.4)+s*.045,1.40,.665),(X(1.4)+s*.05,1.40,.72),(X(1.4)+s*.045,1.39,.80)],8),.011,8));ek('demir',boru(kiv([(X(1.5),1.50,1.48),(X(1.5)+s*.16,1.58,1.60),(X(1.5)+s*.20,1.80,1.62)],10),.009,8));ek('boya2',kut((X(1.5)+s*.20,1.82,1.62),(.15,.24,.025),.010));ek('krom',kut((X(1.5)+s*.20,1.82,1.605),(.13,.22,.006),.002))
ek('boya',kut((0,2.172,.93),(1.6,.02,.05),.006));
for z in(.62,1.18):ek('boya',kut((0,2.168,z),(1.6,.016,.035),.006))
# iç: koltuk, sırtlık, direksiyon, pano
ek('deri',kut((0,1.20,.80),(1.70,.16,.48),.05));ek('deri',kut((0,1.50,.53),(1.70,.46,.12),.045));ek('boya2',kut((0,1.50,1.42),(1.80,.20,.12),.02));st=np.array([.42,1.52,1.18]);sn=n1(np.array([0,.75,-.65]))
an=np.linspace(0,2*np.pi,33)[:-1];e2=np.cross(sn,[1,0,0]);ek('kara',izgara(np.array([[st+(np.array([1,0,0])*np.cos(u)+e2*np.sin(u))*(.20+.012*np.cos(v))+sn*.012*np.sin(v) for v in np.linspace(0,2*np.pi,9)[:-1]] for u in np.r_[an,an[:1]]]),np.stack(np.meshgrid(np.linspace(0,.075,9),np.linspace(0,1.25,33)),-1),True))
for u in(0,2.1,4.2):ek('kara',boru(dizi(st,st+(np.array([1,0,0])*np.cos(u)+e2*np.sin(u))*.20,2),.008,6))
ek('kara',boru(dizi(st,st-sn*.45,2),.018,10))
# ---- yakıt deposu, takım sandığı, stepne
ek('boya',torna([(1e-4,-.38),(.19,-.38),(.205,-.365),(.205,.365),(.19,.38),(1e-4,.38)],(.80,.70,.02),(0,0,1),36),aci=35)
for z in(-.2,.24):ek('demir',torna([(.207,-.02),(.212,-.02),(.212,.02),(.207,.02)],(.80,.70,z),(0,0,1),36))
ek('demir',sil(.045,.05,(.92,.87,.25),(.6,.8,0),20,.01));ek('boya2',kut((-.82,.70,.0),(.40,.34,.74),.02));ek('boya2',kut((-.82,.70,.0),(.42,.02,.76),.006));ek('demir',kut((-1.03,.74,0),(.02,.08,.05),.006))
# ---- kasa: ahşap taban, dikmeler, yan tahtalar
Z0,Z1,W_,YB=-3.42,.24,1.13,1.10
for i,x in enumerate(np.linspace(-W_+.085,W_-.085,13)):ek('ahsap',kut((x,YB,(Z0+Z1)/2),(.166,.04,Z1-Z0),.006))
for z in np.linspace(Z0+.15,Z1-.15,7):ek('ahsap' if 1 else 'demir',kut((0,YB-.075,z),(2*W_,.10,.09),.008))
for s in(1,-1):
    ek('demir',kut((s*.40,YB-.155,(Z0+Z1)/2),(.08,.07,Z1-Z0),.006));ek('demir',kut((s*(W_+.012),YB-.01,(Z0+Z1)/2),(.02,.12,Z1-Z0),.005))
    for j in range(5):ek('ahsapb',kut((s*(W_+.0),YB+.12+j*.165,(Z0+Z1)/2),(.034,.145,Z1-Z0-.02),.007))
    for z in np.linspace(Z0+.10,Z1-.10,7):ek('boya',kut((s*(W_+.040),YB+.37,z),(.045,1.0,.075),.007));civ('demir',[(s*(W_+.062),YB+.12+j*.165,z) for j in range(5)],(s,0,0),.012,.010,8)
    ek('demir',kut((s*(W_+.066),YB+.30,Z0+.55),(.01,.06,.12),.004))
for zz,sg in((Z1,1),(Z0,-1)):
    for j in range(5):ek('ahsapb',kut((0,YB+.12+j*.165,zz),(2*W_-.04,.145,.034),.007))
    for x in(-.80,-.27,.27,.80):ek('boya',kut((x,YB+.37,zz+sg*.036),(.075,.92,.040),.007));civ('demir',[(x,YB+.12+j*.165,zz+sg*.056) for j in range(5)],(0,0,sg),.012,.010,8)
for s in(1,-1):ek('demir',boru([(s*1.10,1.86,Z0-.05),(s*1.10,1.60,Z0-.07),(s*.86,1.42,Z0-.065)],.007,6));ek('kirmizi',torna([(.045,.0),(.040,.018),(1e-4,.022)],(s*.92,1.03,Z0-.065),(0,0,-1),20));ek('demir',torna([(.05,-.02),(.052,.012),(.045,.014)],(s*.92,1.03,Z0-.05),(0,0,-1),20));ek('lastik',kut((s*.88,.62,-3.18),(.50,.46,.012),.004))
ek('boya',kut((0,.88,-3.42),(.62,.13,.02),.006));ek('beyaz',kut((0,.88,-3.432),(.52,.11,.01),.004));ek('demir',kut((0,.70,-3.40),(.10,.12,.14),.015));ek('demir',boru(kiv([(0,.72,-3.45),(0,.76,-3.54),(0,.70,-3.60),(0,.64,-3.54)],10),.022,10))
# ---- branda: çemberler arasında sarkan, buruşuk bez; önü kapalı arkası toplanmış
nz,na=150,84;zz=np.linspace(Z0+.0,Z1+.02,nz);hz=np.linspace(Z0+.03,Z1-.03,6);G=np.zeros((nz,na,3));t=np.linspace(0,1,na);kes=np.array([(-1.175,1.72),(-1.18,1.95),(-1.18,2.20),(-1.15,2.50),(-1.05,2.72),(-.80,2.88),(-.45,2.975),(0,3.0),(.45,2.975),(.80,2.88),(1.05,2.72),(1.15,2.50),(1.18,2.20),(1.18,1.95),(1.175,1.72)]);K=kiv(kes,na);dn=np.gradient(K,axis=0);nn=n1(np.stack([-dn[:,1],dn[:,0]],1))
for i,z in enumerate(zz):
    u=np.interp(z,hz,np.arange(6));f=np.abs(u-np.round(u))*2;q=np.stack([K[:,0],K[:,1],np.full(na,z)],1);us=ss(2.45,2.9,K[:,1]);bz=noise(np.c_[K*1.0,np.full(na,z)]*np.array([1,1,.55]),2.6,31,4)-.5;b2=noise(np.c_[K[:,0]*.4+K[:,1]*1.2,K[:,1]*.3,np.full(na,z*2.2)],3.4,32,4)-.5
    o=-(f**1.4)*(.050*us+.022)+bz*.050+b2*.034+(1-f)**6*.010;ip=np.exp(-((K[:,1]-1.90)/.03)**2)*-.012;q[:,:2]+=nn*(o+ip)[:,None];q[:,1]+=np.where(K[:,1]<1.8,.022*np.sin(z*11)*(1.8-K[:,1])/.08*np.abs(np.sin(z*2.7)),0);G[i]=q
l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(K,axis=0),axis=1))];ek('bez',cevir(izgara(G,np.stack(np.meshgrid(l,zz),-1)),lambda q:q-np.stack([0*q[:,0],np.full(len(q),2.),q[:,2]],1)),aci=80)
ic=G.copy();ic[...,:2]-=nn[None]*.012;ek('bez',cevir(izgara(ic,np.stack(np.meshgrid(l,zz),-1)),lambda q:-(q-np.stack([0*q[:,0],np.full(len(q),2.),q[:,2]],1))),aci=80)
for i in(0,-1):ek('bez',izgara(np.stack([G[i],ic[i]],0),np.stack([np.stack([l,0*l],1),np.stack([l,0*l+.012],1)],0)),aci=80)
# ön perde
ms=[];m_=24
for k in np.linspace(0,1,m_):q=G[-1]*(1-k)+np.array([0,2.0,Z1+.02])*k;q[:,2]=Z1+.02+(noise(np.c_[q[:,0]*1.6,q[:,1]*.5,0*q[:,0]],4,33,4)-.5)*.07*min(1,k*4);ms.append(q)
ms=np.array(ms);ek('bez',cevir(izgara(ms,ms[...,:2].copy()),lambda q:q*0+[0,0,1.]),aci=80);ek('bez',don(cevir(izgara(ms,ms[...,:2].copy()),lambda q:q*0+[0,0,-1.]),I3,(0,0,-.012)),aci=80)
for z in hz:ek('ahsap',boru([(x*.985,y-.028,z) for x,y in kiv(kes,28)],.018,8))
for s in(1,-1): # arkada toplanan perde ve halatlar
    a_=np.linspace(0,2*np.pi,15)[:-1];T=[]
    for y in np.linspace(2.62,1.45,26):w=.13*(1-.45*np.exp(-((y-2.0)/.05)**2))*(.75+.35*(y<2));T.append(np.stack([s*(1.02-.05*(y<2))+w*np.cos(a_)*(1+.12*np.sin(4*a_+y*3)),np.full(14,y),Z0-.015+w*.55*np.sin(a_)*(1+.2*np.sin(5*a_-y*2))],1))
    T=np.array(T);C_=T.mean(1);ek('bez',cevir(izgara(T,np.stack(np.meshgrid(np.linspace(0,.8,15),np.linspace(0,1.17,26)),-1),True),lambda q:n1(q-C_[np.argmin(((q[:,None]-C_[None])**2).sum(-1),1)])),aci=80);ek('deri',torna([(.078,-.018),(.084,-.018),(.084,.018),(.078,.018)],(s*1.02,2.0,Z0-.015),(0,1,0),20))
    ip=[]
    for i,z in enumerate(np.linspace(Z0+.12,Z1-.12,15)):ip.append((s*1.205,1.90 if i%2 else 1.985,z)) ;ek('demir',torna([(.013,-.003),(.016,.003),(.010,.004)],(s*1.187,1.93,z),(s,0,0),12))
    for i,z in enumerate(np.linspace(Z0+.12,Z1-.12,15)):ek('ahsap' if 0 else 'bez',boru(kiv([(s*1.195,1.93,z),(s*1.215,1.80,z+.03),(s*1.20,1.66,z+.05)],6),.007,6))
no=yazi('K-47');DK=[dict(im=no,c=(s*1.0,1.24,.98),u=(0,0,-s),n=(s,0,0),b=.17) for s in(1,-1)]+[dict(im=no,c=(0,.80,3.36),u=(1,0,0),n=(0,0,1),b=.16),dict(im=no,c=(0,.88,-3.44),u=(-1,0,0),n=(0,0,-1),b=.10,r=(.02,.02,.02))]
pisir('kamyon',R,boya=(.080,.090,.046),dekal=DK,camur=.42,yer=2.4)
