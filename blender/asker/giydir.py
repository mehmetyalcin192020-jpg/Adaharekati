# giydir.py tip : gövde + kumaş + teçhizat -> tip-parca.npz (parça listesi)
import sys,pickle;from parca import *;from govde import *
from scipy.spatial import cKDTree
tip=sys.argv[1];g=govde(tip);P=g['P'];W=g['W'];H={n:g['H'][i] for n,i in IX.items()}
BF=[(f,t) for f,t,q in zip(g['F'],g['FT'],g['G']) if q=='body'];q4=np.array([f for f,_ in BF]);u4=g['VT'][np.array([t for _,t in BF])];BT=np.r_[q4[:,[0,1,2]],q4[:,[0,2,3]]];BU=np.r_[u4[:,[0,1,2]],u4[:,[0,2,3]]];BN=vnorm(P,BT)
L=[] # parçalar
WW=tip in('al','ja');TAB='gunner' if WW else tip;GR=None # GR: o an eklenen teçhizat takımı
def ek(ad,mat,P_,F,U,W_,Np=None,src=None,**k):k.setdefault('grup',GR);L.append(dict(ad=ad,mat=mat,P=np.asarray(P_,float),F=np.asarray(F),U=np.asarray(U,float),W=W_,N=Np,src=src,**k))
def tek(n,a):r=np.zeros((n,21));[r.__setitem__((slice(None),IX[b]),w) for b,w in a.items()];return r
def al3(p):
    r=np.zeros(len(p))
    for s,k in((1,'L'),(-1,'R')):
        A,Bb,C=H['ua'+k],H['fa'+k],H['hand'+k];d1=Bb-A;d2=C-Bb;x=((p-A)@d1)/(d1@d1);u=((p-Bb)@d2)/(d2@d2);r=np.where(p[:,0]*s>0,np.where(x<1,x*.5,.5+np.maximum(u,0)*.5),r)
    return r
arm=W[:,[IX[b+k] for k in'LR' for b in('ua','fa','hand')]].sum(1);hand=W[:,[IX['handL'],IX['handR']]].sum(1);AL=al3(P)
def alt(sel,ofs=0):
    m=sel[BT].all(1);F=BT[m];i,inv=np.unique(F,return_inverse=True);return P[i]+BN[i]*ofs,inv.reshape(-1,3),BU[m],W[i],BN[i]
def kati(n,yer,s,R=np.eye(3)):
    m=glb(f'../dl/mi/{n}.glb');s=np.array(s) if np.ndim(s) else np.array([s]*3);P_=m['P']*s@np.array(R).T+np.array(yer);N_=n1(m['N']/s@np.array(R).T);return P_,m['F'],m['U'],N_,n
# ------------------------------------------------ kumaş
kum={}
for a in('gomlek','pantolon'):
    d=np.load(f'{TAB}-{a}.npz');q,U=d[a+'_F'],d[a+'_U'];kum[a]=dict(P=d[a+'_P'].copy(),F=np.r_[q[:,[0,1,2]],q[:,[0,2,3]]],U=np.r_[U[:,[0,1,2]],U[:,[0,2,3]]],W=d[a+'_W'],P0=d[a+'_P0'])
for a,k in kum.items(): # benzetimin sivri kırışıklarını al; gömleği pantolonun içine sok
    e=np.unique(np.sort(np.concatenate([k['F'][:,[0,1]],k['F'][:,[1,2]],k['F'][:,[2,0]]]),1),axis=0);V=k['P'];cn=np.bincount(e.ravel(),minlength=len(V))[:,None]
    for it in range(16):
        s=np.zeros_like(V);np.add.at(s,e[:,0],V[e[:,1]]);np.add.at(s,e[:,1],V[e[:,0]]);y=V[:,1];w=(.22 if it<2 else 0)*np.ones(len(V))
        if a=='pantolon':w=np.maximum(w,.6*ss(-.20,-.08,y)*(np.abs(V[:,0])<.2)*(1 if tip=='boss' else ss(.09,.03,np.abs(V[:,0]))))
        V=V*(1-w[:,None])+w[:,None]*s/cn
    k['P']=V
beden=BVHTree.FromPolygons(P.tolist(),BT.tolist())
def sikistir(k,yuz,sel,pay=.55,en=.0035):
    """sert parçanın altında kalan kumaşı içeri al: iç içe geçme olmasın"""
    b=BVHTree.FromPolygons(yuz[0].tolist(),yuz[1].tolist());V=k['P'];c=0
    for i in np.where(sel)[0]:
        q,n,_,dd=beden.find_nearest(Vector(V[i]));o=np.array(V[i])-np.array(q);n=np.array(n);dl=np.linalg.norm(o)
        if dl<1e-5:continue
        o/=dl
        if o@n<0:o=-o
        h=b.ray_cast(q,Vector(o),.09)
        if h[0] is not None and dl>h[3]*pay:V[i]=np.array(q)+o*max(en,h[3]*pay);c+=1
    print('sıkışan',c)
VEST=tip in('gunner','heavy','boss');vest=None
if VEST:
    s={'gunner':(.250,.250,.262),'heavy':(.272,.268,.292),'boss':(.258,.250,.275)}[tip];vest=kati('black-tactical-vest',(0,{'gunner':.428,'heavy':.425,'boss':.428}[tip],{'gunner':.030,'heavy':.030,'boss':.030}[tip]),s)
    sikistir(kum['gomlek'],vest,(np.abs(kum['gomlek']['P'][:,0])<.225)&(kum['gomlek']['P'][:,1]>.15)&(al3(kum['gomlek']['P'])<.2))
bot={'rusher':'brown-hiking-boot'}.get(tip,'black-combat-boots');bs=.157;boot=kati('black-combat-boots',(0,-.818-.02+.826*bs,0),bs)
bp=boot[0];sd=np.sign(boot[0][:,0]);x0=.455*bs # her tek botu kendi ayağına taşı, hafif dışa döndür
for s_,k in((1,'L'),(-1,'R')):
    m=sd==s_;q=bp[m]-[s_*x0,0,0];q[:,2]+=.36*bs;d=H['toe'+k]-H['ft'+k];a=np.arctan2(d[0],d[2]);c,sn=np.cos(a),np.sin(a);R=np.array([[c,0,sn],[0,1,0],[-sn,0,c]]);bp[m]=q@R.T+[H['ft'+k][0],0,H['ft'+k][2]-.008];boot[3][m]=boot[3][m]@R.T
def isinR(c,ax,ref=(0,0,1),r0=.35,mn=.02,Yz=None,yum=3):
    """eksene dik kesitte dıştan içe yarıçap (yumuşatılmış)"""
    ax=n1(np.array(ax,float));ref=np.array(ref,float);e1=n1(ref-ax*(ref@ax));e2=np.cross(ax,e1);n=72;r=np.full(n,np.nan)
    for i in range(n):
        a=i/n*2*np.pi;d=e1*np.cos(a)+e2*np.sin(a);h=(Yz or Y).isin(np.array(c)+d*r0,-d,r0)
        if h:r[i]=r0-h[3]
    m=np.isnan(r);r[m]=np.nanmedian(r);r=np.maximum(r,mn)
    for _ in range(yum):r=np.maximum((np.roll(r,1)+2*r+np.roll(r,-1))/4,r-.003)
    return lambda a:np.interp((a%(2*np.pi))/(2*np.pi)*n,np.arange(n+1),np.r_[r,r[0]])
def konc(k,dolak):
    """baldırı saran çizme koncu ya da dolak: ayak bileğinden diz altına"""
    Yg=Yuzey();Yg.ekle(P,BT,W);Yg.ekle(bp,boot[1],np.zeros((len(bp),21)));A,B_=H['sh'+k],H['ft'+k];ax=n1(B_-A);u=np.linspace(.17,1.,110 if dolak else 40);n=72;th=np.linspace(0,2*np.pi,n,endpoint=False);e1=n1(np.array([0,0,1.])-ax*ax[2]);e2=np.cross(ax,e1);G=[];cs=[isinR(A+(B_-A)*x,ax,r0=.13,mn=.03,Yz=Yg,yum=8) for x in np.linspace(.17,.985,12)]
    for x in u:
        q=(x-.17)/.815*11;i=min(int(q),10);r=np.array([cs[i](a)*(1-q+i)+cs[i+1](a)*(q-i) for a in th])
        if dolak:f=(x*9.5+th/(2*np.pi))%1;r=r+.0075+.0048*(1-f)**.7*ss(0,.10,f)
        else:r=r+.0085+.0075*ss(.55,.17,x)+.0016*np.sin(x*62+np.sin(th*2+x*9)*1.5)*ss(.62,.80,x)+.0012*np.sin(x*31+th*2)*ss(.25,.5,x)
        G.append(A+(B_-A)*x+(e1*np.cos(th)[:,None]+e2*np.sin(th)[:,None])*r[:,None])
    ic=[G[0]+ax*d-n1(G[0]-(A+(B_-A)*u[0]))*o for d,o in((.0008,.0015),(.003,.0035),(.03,.006))][::-1];G=np.array(ic+G);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(G,axis=0),axis=2).mean(1))];U=np.stack([np.broadcast_to(np.linspace(0,2*np.pi*.055,n+1)[None],(len(G),n+1)),np.broadcast_to(l[:,None],(len(G),n+1))],-1);return cevir(izgara(G,U,True),lambda q:n1((q-A)-((q-A)@ax)[:,None]*ax))
KONC=[konc(k,tip=='ja') for k in 'LR'] if WW else []
for p_ in KONC:sikistir(kum['pantolon'],p_,(kum['pantolon']['P'][:,1]<p_[0][:,1].max()+.003),.62,.002)
sikistir(kum['pantolon'],boot,(kum['pantolon']['P'][:,1]<bp[:,1].max()-.004),.7)
for i in np.where(kum['gomlek']['P'][:,1]<.15)[0]:
    V=kum['gomlek']['P'];q,n,_,dl=beden.find_nearest(Vector(V[i]));t=float(ss(.150,.118,V[i,1]));o=n1(V[i]-np.array(q));V[i]=np.array(q)+o*(dl*(1-t)+.0006*t)
Y=Yuzey();Y.ekle(P,BT,W)
for a in('gomlek','pantolon'):k=kum[a];Y.ekle(k['P'],k['F'],k['W'])
UNI={'rusher':'haki','gunner':'kamu','heavy':'gri','boss':'siyah','al':'feld','ja':'haki_j'}[tip]
for a in('gomlek','pantolon'):
    k=kum[a];ek(a,UNI,k['P'],k['F'],k['U'],k['W'],P0=k['P0'],yuksek=True)
if True:
    y=bp[:,1];wb=np.zeros((len(bp),21));t=ss(-.735,-.66,y)
    for s_,k in((1,'L'),(-1,'R')):
        m=bp[:,0]*s_>0;toe=ss(H['toe'+k][2]-.02,H['toe'+k][2]+.03,bp[:,2])*(1-t);wb[m,IX['sh'+k]]=t[m];wb[m,IX['toe'+k]]=toe[m];wb[m,IX['ft'+k]]=(1-t-toe)[m]
    kes_=np.ones(len(boot[1]),bool) if not WW else (bp[boot[1]][:,:,1]<H['ftL'][1]+.018).all(1) # koncun altında kalan bağcıklar
    ek('bot',{'rusher':'kbot','ja':'jbot','al':'cizme'}.get(tip,'bot'),bp,boot[1][kes_],boot[2][kes_],wb,boot[3],boot[4],hedef=9000)
for k_,p_ in zip('LR',KONC):t_=ss(H['ft'+k_][1]+.10,H['ft'+k_][1]+.01,p_[0][:,1])*.6;w_=np.zeros((len(p_[0]),21));w_[:,IX['sh'+k_]]=1-t_;w_[:,IX['ft'+k_]]=t_;ek('konc','dolak' if tip=='ja' else 'cizme2',*p_,w_,hedef=5200);Y.ekle(p_[0],p_[1],w_)
if VEST:
    v=vest;t=ss(.24,.40,v[0][:,1]);wv=tek(len(v[0]),{});wv[:,IX['chest']]=t;wv[:,IX['spine']]=1-t;o_=ss(.54,.62,v[0][:,1])[:,None]*.75;wo=Y.agirlik(v[0]);wo[:,[IX['head'],IX['neck']]]=0;wo/=np.maximum(wo.sum(1,keepdims=True),1e-6);wv=wv*(1-o_)+wo*o_;ek('yelek',{'gunner':'yelek_yesil','heavy':'yelek_gri','boss':'yelek_siyah'}[tip],v[0],v[1],v[2],wv,v[3],v[4],hedef=9500);Y.ekle(v[0],v[1],wv)
# ------------------------------------------------ eller
if WW:p=alt((AL>.925)&(arm>.9));ek('kol','ten',p[0],p[1],p[2],p[3],p[4])
elif tip=='rusher':
    p=alt((AL>.40)&(arm>.9));ek('kol','ten',p[0],p[1],p[2],p[3],p[4])
else:
    e=alt((AL>.93)&(arm>.9),.0022);ek('eldiven','eldiven',e[0],e[1],e[2],e[3])
def eksen(k,u,b='fa',c_='hand'):A,B=H[b+k],H[c_+k];return A+(B-A)*u,n1(B-A)
Yk=Yuzey();Yk.ekle(P,BT,W);[Yk.ekle(kum[a]['P'],kum[a]['F'],kum[a]['W']) for a in kum]
for k in'LR':
    if tip=='rusher': # üç kat sıvanmış kol
        c,ax=eksen(k,.955,'ua','fa');Yg=Yuzey();Yg.ekle(P,BT,W);r=isinR(c,ax,r0=.10,Yz=Yg);nz=np.random.default_rng(3 if k=='L' else 5).random(4)*6
        for j,(o,b,w_) in enumerate(((.010,-.030,.020),(.013,-.006,.022))):
            o_=lambda t,x,oo=o,jj=j:oo+x+.0016*np.sin(t*5+nz[jj])+.001*np.sin(t*11+nz[jj+1]);pr=[(lambda t,x=x,f=o_:f(t,x),b+q) for x,q in((-.012,-.002),(-.004,-.004),(.002,-.002),(.0045,.004),(.005,w_*.5),(.0045,w_-.003),(.001,w_+.002),(-.006,w_+.002),(-.013,w_-.003))]
            p=halka(c,ax,r,pr,64);ek('kivrik',UNI,*p,Y.agirlik(p[0]))
    else:
        c,ax=eksen(k,.90);r=isinR(c,ax,r0=.09,Yz=Yk);p=halka(c,ax,r,[(-.012,-.022),(.0005,-.021),(.0025,-.018),(.0028,0),(.0025,.018),(.0005,.021),(-.010,.022)],40);ek('manset',UNI,*p,Y.agirlik(p[0]))
        if WW:continue
        Yg=Yuzey();a=[q for q in L if q['ad']=='eldiven'][0];Yg.ekle(a['P'],a['F'],a['W']);c,ax=eksen(k,.985);r=isinR(c,ax,r0=.08,Yz=Yg);p=halka(c,ax,r,[(-.004,-.020),(.002,-.019),(.0032,-.014),(.0022,-.006),(.0030,0),(.0022,.006),(.0030,.012),(.0005,.017),(-.003,.018)],40);ek('eldiven_bilek','eldiven2',*p,Y.agirlik(p[0]))
# ------------------------------------------------ yaka
nc=np.array([0,.655,.030]);nk=n1(np.array([0,1,.28]));Yb=Yuzey();Yb.ekle(P,BT,W)
if tip!='heavy':
    r=isinR(nc+nk*.045,nk,r0=.12,Yz=Yb,yum=10);nc=nc+[0,-.010,-.004];ac=(22,338);f=lambda t:.5-.5*np.cos(t);yk=.034 # f: önde 0 arkada 1
    pr=[(.085,-.060),(.055,-.045),(.028,-.024),(.012,-.006),(.008,.008),(.0085,yk*.7),(.010,yk),(.013,yk+.0015),(.0165,yk-.001),(.0185,yk*.6),(lambda t:.024+.010*(1-f(t)),lambda t:.000-.008*(1-f(t))),(lambda t:.032+.018*(1-f(t)),lambda t:-.018-.022*(1-f(t))),(lambda t:.030+.018*(1-f(t)),lambda t:-.0195-.022*(1-f(t))),(lambda t:.022+.010*(1-f(t)),lambda t:.000-.010*(1-f(t)))]
    p=halka(nc,nk,r,pr,56,ac=ac);V=p[0].reshape(-1,56,3);
    # yaka ayağı gömleğin boyun ağzına dikilir: ağız kenarını bul, halkaları ona oturt
    gP=np.asarray(kum['gomlek']['P']);gF=np.asarray(kum['gomlek']['F']);gW=np.asarray(kum['gomlek']['W']);tri_=np.concatenate([gF[:,[0,1,2]],gF[:,[0,2,3]]]) if gF.shape[1]==4 else gF
    import collections;cn=collections.Counter(tuple(sorted((int(f[i]),int(f[(i+1)%len(f)])))) for f in gF for i in range(len(f)));ke=np.array(sorted({v for e,k_ in cn.items() if k_==1 for v in e}));ke=ke[(np.abs(gP[ke,0])<.16)&(gP[ke,1]>.45)];Yg_=Yuzey();Yg_.ekle(gP,tri_,gW)
    dk=gP[ke]-nc;dk-=(dk@nk)[:,None]*nk;kr=np.linalg.norm(dk,axis=1);dk/=kr[:,None];kP=gP[ke]
    for j in range(56):
        d_=V[4,j]-nc;d_-=(d_@nk)*nk;d_/=np.linalg.norm(d_);w=np.exp(((dk@d_)-1)*220);w/=w.sum()+1e-12;e_=(kP*w[:,None]).sum(0);o_=(dk*w[:,None]).sum(0);o_/=np.linalg.norm(o_)+1e-9
        for i,(dis_,h_) in enumerate(((.013,.0042),(.004,.0062))):
            q=Yg_.yakin(e_+o_*dis_-nk*dis_*.5);n_=np.array(q[1]);n_=n_ if n_@(np.array([0,1,0])+o_*.5)>0 else -n_;V[i,j]=np.array(q[0])+n_*h_
        V[2,j]=V[1,j]*.45+V[3,j]*.55+nk*.0005
    for i in (0,1,2):V[i,1:-1]=(V[i,:-2]+2*V[i,1:-1]+V[i,2:])/4
    q=V.reshape(-1,3);son=(p[1]>=8*56).all(1)&(p[1]<10*56).all(1);t_=q[p[1][son]];nn=np.cross(t_[:,1]-t_[:,0],t_[:,2]-t_[:,0]);dd=t_.mean(1)-nc;dd-=(dd@nk)[:,None]*nk
    p=(q,p[1],p[2]) if (nn*dd).sum()>0 else (q,p[1][:,::-1].copy(),p[2][:,::-1].copy());w_=Yb.agirlik(p[0]);w_[:,IX['head']]*=.3;w_[:112]=Yg_.agirlik(p[0][:112]);w_/=w_.sum(1,keepdims=True);ek('yaka',UNI,*p,w_)
else: # boyunluk: kalın dolgulu zırh yaka
    r=isinR(nc+nk*.045,nk,r0=.12,Yz=Yb,yum=10);p=halka(nc+[0,-.012,0],nk,r,[(.055,-.055),(.050,-.035),(.040,-.010),(.034,.016),(.030,.040),(.024,.050),(.014,.050),(.009,.040),(.010,.010),(.02,-.02)],56,ac=(8,352));w_=tek(len(p[0]),{'chest':.7,'neck':.3});ek('boyunluk','kordura_gri',*p,w_)
# ------------------------------------------------ cepler, kapaklar, düğme
F_=(0,0,-1);on=lambda x,y,w,h,t,mat,d=F_,ad='cep',**k:(lambda p:(ek(ad,mat,*p,Y.agirlik(p[0])) or p))(yama(Y,(x,y,(P[:,2][(np.abs(P[:,0]-x)<.03)&(np.abs(P[:,1]-y)<.03)&(arm<.3)]).max() if d==F_ else 0),d,(0,1,0),w,h,t,**k))
def dugme(p,d,r=.0055,mat='dugme',b=None):
    h=Y.isin(np.array(p)-n1(np.array(d,float))*.2,d,.5)
    if not h:return
    q=halka(h[0],-n1(np.array(d,float)),lambda a:r,[(-r,.0045),(-r*.45,.0040),(-r*.2,.0048),(0,.0040),(0,.0),],14,ref=(0,1,.01));ek('dugme',mat,*q,np.repeat(Y.agirlik(np.array([h[0]])),len(q[0]),0))
if tip=='rusher':
    on(0,.33,.032,.50,.0016,UNI,ad='pat',ad_=0) if False else None
    p=kayis(Yk,[(0,y,.2) for y in np.linspace(.585,.10,24)],.034,.0014,kal=.0006);ek('pat',UNI,*p,Y.agirlik(p[0]))
    for x in(-.078,.078):
        on(x,.405,.105,.125,.0035,UNI,kose=.012,sis=.007,yay=4);on(x,.462,.112,.045,.0030,UNI,kose=.012,yay=4,ad='kapak');dugme((x,.447,.2),F_)
    Y.ekle(L[-1]['P'],L[-1]['F'],L[-1]['W'])
    for y in(.55,.47,.39,.31,.23):dugme((0,y,.25),F_,.006)
# kargo cepleri: uyluğun dış yanı
for k,s_ in(('L',1),('R',-1)) if not WW else ():
    eb=(H['th'+k],H['sh'+k]-H['th'+k],.09);ek_=(H['sh'+k]+[0,0,-.005],(0,1,0),.075);c=H['th'+k]+(H['sh'+k]-H['th'+k])*.60;d=(-s_*.96,0,-.28);p=yama(Y,c+[s_*.09,0,.01],d,(0,1,0),.135,.165,.007,sis=.010,kose=.014,yay=4,eks=eb);ek('kargo',UNI,*p,Y.agirlik(p[0]));Y.ekle(p[0],p[1],Y.agirlik(p[0]));p=yama(Y,c+[s_*.09,.062,.01],d,(0,1,0),.145,.050,.0035,kose=.012,yay=4,eks=eb);ek('kargokapak',UNI,*p,Y.agirlik(p[0]))
    if tip in('gunner',):
        c=H['sh'+k]+[0,.0,.0];p=yama(Y,c+[0,.0,.05],(0,0,-1),(0,1,0),.115,.20,.0022,kose=.03,yay=4,eks=ek_);ek('dizyama',UNI,*p,Y.agirlik(p[0]))
    if tip in('heavy','boss'):
        c=H['sh'+k]+[0,.005,0]
        for y in(.045,-.05):r=isinR(c+[0,y,0],(0,1,0),r0=.108,mn=.05,yum=8);p=halka(c+[0,y,0],(0,1,0),r,[(-.004,-.0145),(.002,-.0145),(.0028,-.012),(.0028,.012),(.002,.0145),(-.004,.0145)],40);ek('dizkayis','dokuma_siyah',*p,Y.agirlik(p[0]))
        p=yama(Y,c+[0,0,.05],(0,0,-1),(0,1,0),.135,.165,.013,r=.02,sis=.012,kose=.045,yay=8,eks=ek_);w_=np.repeat(Y.agirlik(np.array([c+[0,.03,.07]])),len(p[0]),0);w_=tek(len(p[0]),{'th'+k:.45,'sh'+k:.55});ek('dizlik','sertplastik',*p,w_);Y.ekle(p[0],p[1],w_);p=yama(Y,c+[0,0,.06],(0,0,-1),(0,1,0),.085,.10,.004,r=.004,sis=.003,kose=.028,yay=8,eks=ek_);ek('dizlik2','sertplastik',*p,w_[:len(p[0])] if len(p[0])<=len(w_) else np.repeat(w_[:1],len(p[0]),0))
if WW: # ceket: ön pat, dört kapaklı cep, bel altına inen etek
    p=kayis(Yk,[(0,y,.2) for y in np.linspace(.585,.10,24)],.036,.0014,kal=.0006);ek('pat',UNI,*p,Y.agirlik(p[0]))
    for x in(-.080,.080):
        on(x,.400,.112,.130,.0035,UNI,kose=.012,sis=.007,yay=4);on(x,.460,.120,.046,.0030,UNI,kose=.014,yay=4,ad='kapak');dugme((x,.443,.2),F_,mat='dugme_gri')
    for y in(.55,.47,.39,.31,.23,.16):dugme((0,y,.25),F_,.0068,mat='dugme_gri')
    n=108;th=np.linspace(0,2*np.pi,n,endpoint=False);kc_=np.array([0,.115,.022]);G=[];RS=[];eski=None;uz=.205
    for y in np.linspace(0,uz,15):
        r_=isinR(kc_-[0,y,0],(0,1,0),r0=.34,yum=16);r_=np.array([r_(a) for a in th]);r_=r_ if eski is None else np.maximum(eski-.002,np.maximum(r_,eski*.985));eski=r_;RS.append(r_)
    from scipy.ndimage import gaussian_filter as gf_
    RS=np.array(RS);RS=np.maximum(gf_(RS,(2.2,2.5),mode=('nearest','wrap')),RS-.004)
    for y,r_ in zip(np.linspace(0,uz,15),RS):
        t=y/uz;dal=(.010*np.sin(th*5+.6)+.007*np.sin(th*9+2.2)+.004*np.sin(th*14+1))*t**1.3;G.append(kc_-[0,y,0]+np.stack([np.sin(th),0*th,np.cos(th)],1)*(r_+.004+.016*t+dal)[:,None])
    G=np.array(G);yon=np.stack([np.sin(th),0*th,np.cos(th)],1);G=np.concatenate([G[:1]+[0,.02,0]-yon*.004,G,G[-1:]-yon*.0025-[0,.0022,0],G[-1:]-yon*.006,G[8:9]-yon*.008]);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(G,axis=0),axis=2).mean(1))];U=np.stack([np.broadcast_to(np.linspace(0,2*np.pi*.17,n+1)[None],(len(G),n+1)),np.broadcast_to(l[:,None],(len(G),n+1))],-1);p=cevir(izgara(G,U,True),lambda q:n1((q-kc_)*[1,0,1]))
    w_=Y.agirlik(p[0]);t=np.clip((kc_[1]-p[0][:,1])/uz,0,1);bac=np.clip(t*1.05-.12,0,.72);sol=ss(-.09,.09,p[0][:,0]);w_=w_*0;w_[:,IX['hips']]=1-bac;w_[:,IX['thL']]=bac*sol;w_[:,IX['thR']]=bac*(1-sol);ek('etek',UNI,*p,w_,hedef=5200);Y.ekle(p[0],p[1],w_)
    for x in(-.105,.105):
        eg=np.sign(x)
        for y,w,h,t_,ad in((.005,.115,.13,.003,'cep'),(.055,.125,.045,.0032,'kapak')):p=yama(Y,(x,y,.2),(-eg*.35,0,-1),(0,1,0),w,h,t_,kose=.013,yay=6,ad=.006);w_=Y.agirlik(p[0]);ek(ad,UNI,*p,w_)
        dugme((x,.040,.3),F_,mat='dugme_gri')
# ------------------------------------------------ kemer
kc=np.array([0,.115,.022]);r=isinR(kc,(0,1,0),r0=.3,yum=10);km={'rusher':'kanvas','gunner':'dokuma_yesil','heavy':'dokuma_siyah','boss':'deri_siyah','al':'deri_siyah','ja':'deri_kahve'}[tip];p=halka(kc,(0,1,0),r,[(-.006,-.025),(.0025,-.025),(.0042,-.0225),(.0045,0),(.0042,.0225),(.0025,.025),(-.006,.025)],96);w_=tek(len(p[0]),{'hips':.8,'spine':.2});ek('kemer',km,*p,w_);Y.ekle(p[0],p[1],w_)
zf=kc[2]+r(0.)+.006;q=kutu((0,.115,zf+.001),(.062,.046,.006),.0028);ek('toka','pirinc' if tip in('rusher','boss') else 'celik',*q,tek(len(q[0]),{'hips':.8,'spine':.2}))
def kese(a,w,h,t,mat,y=.105,kapak=.42,b=None,dug='celik',sis=.006,wm={'hips':.85,'spine':.15}):
    """kemere takılı cep: a derece (0 ön, + sol)"""
    d=-np.array([np.sin(np.radians(a)),0,np.cos(np.radians(a))]);c=kc-d*r(np.radians(a))+[0,y-.115,0];m=len(L);p=yama(Y,c,d,(0,1,0),w,h,t,r=.009,sis=sis,kose=.012,yay=8,ad=.0045);Wm=tek(len(p[0]),wm);ek('kese',mat,*p,Wm);Y.ekle(p[0],p[1],Wm)
    if kapak:
        p=yama(Y,c+[0,h*(.5-kapak/2)+.004,0],d,(0,1,0),w+.006,h*kapak+.008,.0032,kose=.012,yay=6,ad=.0045);Wm=tek(len(p[0]),wm);ek('kesekapak',mat,*p,Wm);Y.ekle(p[0],p[1],Wm);cc=c+[0,h*(.5-kapak)+.010,0];h_=Y.isin(cc-d*.25,d,.5)
        if h_:q=halka(h_[0],-d,lambda a:.0062,[(-.0062,.0045),(-.003,.0050),(0,.0032),(0,0)],14,ref=(0,1,.01));ek('citcit',dug,*q,tek(len(q[0]),wm))
import copy
if WW:
    Y0=Y
    def takim(g):
        global Y,GR
        GR=g;Y=Yuzey();[Y.ekle(a,b,c) for a,b,c in zip(Y0.P,[f-o for f,o in zip(Y0.F,np.cumsum([0]+[len(q) for q in Y0.P]))],Y0.W)]
    def matara(a,y=.03):
        m=kati('metal-water-canteen',(0,0,0),.088);keep=m[0][:,1]<.72*.088*1.06;f=m[1][keep[m[1]].all(1)];um=m[2][keep[m[1]].all(1)];R_=rot(np.array([0,1,0]),np.radians(a));d=np.array([np.sin(np.radians(a)),0,np.cos(np.radians(a))]);q=m[0]@R_.T+kc+d*(r(np.radians(a))+.035)+[0,y-.115,0];ek('matara','matara',q,f,um,tek(len(q),{'hips':1}),m[3]@R_.T,m[4],hedef=2600)
    def askilar(mt,w=.030):
        for s_ in(1,-1):
            pts=[(s_*.085,.125,.16),(s_*.090,.25,.18),(s_*.095,.40,.18),(s_*.098,.52,.16),(s_*.092,.61,.08),(s_*.082,.625,.02),(s_*.055,.56,-.09),(0,.44,-.12),(0,.28,-.12),(0,.13,-.10)];p=kayis(Y,pts,w,.0032,yum=22);ek('aski',mt,*p,Y.agirlik(p[0]));Y.ekle(p[0],p[1],L[-1]['W']);h_=Y.isin((s_*.093,.33,.4),(0,0,-1),.5)
            if h_:q=kutu(h_[0]+[0,0,.0005],(w+.008,.024,.004),.0018);ek('askitoka','celik',*q,np.repeat(Y.agirlik(h_[0][None]),len(q[0]),0))
    def silindir(c,ax,r_,b,mt,wm,n=28,pr=None):p=halka(np.array(c),ax,lambda a:0*a+1e-6,pr or [(1e-4,-b/2),(r_*.9,-b/2),(r_,-b/2+.004),(r_,b/2-.05),(r_*1.05,b/2-.048),(r_*1.05,b/2-.004),(r_*.95,b/2),(1e-4,b/2)],n,ref=(1,.1,.2));u=p[2].copy();u[...,0]*=r_/1e-6;ek('kutu',mt,p[0],p[1],u,tek(len(p[0]),wm))
if tip=='al':
    KS={'deri':'deri_siyah'}
    def arka(ekmek=True):
        if ekmek:kese(-140,.20,.20,.032,'ekmekt',y=.035,kapak=.5,sis=.018);matara(-168,.030)
        a=np.radians(150);d=np.array([np.sin(a),0,np.cos(a)]);silindir(kc+d*(r(a)+.052)+[0,-.02,0],n1(np.array([.95,.30,.25])),.042,.25,'teneke',{'hips':1})
    takim('a') # hücum eri: makineli tabanca şarjör cepleri
    for a in(-44,-32,-20,20,32,44):kese(a,.040,.185,.028,'kanvas',y=.050,kapak=.24,sis=.003,dug='deri_siyah')
    askilar('deri_siyah',.028);kese(-140,.20,.20,.032,'ekmekt',y=.035,kapak=.5,sis=.018);matara(-168,.030)
    takim('b') # piyade: üçer gözlü fişeklikler, kazma kını
    for a in(-52,-38,-24,24,38,52):kese(a,.056,.078,.036,'deri_siyah',y=.100,kapak=.52,sis=.004)
    askilar('deri_siyah');arka()
    d=np.array([np.sin(np.radians(105)),0,np.cos(np.radians(105))]);c=kc+d*(r(np.radians(105))+.018);q=kutu(c+[0,-.10,0],(.016,.25,.030),.006,n=4);ek('kasatura','teneke',*q,tek(len(q[0]),{'hips':.7,'thL':.3}));q=kutu(c+[0,.075,0],(.020,.10,.026),.007,n=4);ek('kabza','ahsap',*q,tek(len(q[0]),{'hips':.8,'thL':.2}))
    takim('c') # makineli tüfekçi: omuzdan sarkan fişek şeritleri, yedek namlu kovanı
    askilar('deri_siyah');arka(False);kese(-70,.11,.15,.050,'teneke',y=.085,kapak=.3,sis=.0);kese(62,.08,.10,.03,'deri_siyah',y=.09)
    fis=[(1e-4,-.040),(.0058,-.040),(.0058,.010),(.0040,.018),(.0039,.026),(1e-4,.040)]
    for s_,al_ in((1,.30),(-1,.24)):
        pts=[(s_*.03,al_,.2),(s_*.075,al_+.06,.2),(s_*.105,al_+.16,.2),(s_*.112,.54,.16),(s_*.105,.62,.07),(s_*.090,.635,-.02),(s_*.055,.62,-.10),(0,.60,-.13)];p=kayis(Y,pts,.030,.003,kal=.003,yum=16,adim=.0135);nk_=len(p[0])//7;q=p[0].reshape(nk_,7,3);w0=Y.agirlik(q[:,3]);ek('serit','celik',*p,np.repeat(w0,7,0))
        for i in range(nk_):
            T=n1(q[min(i+1,nk_-1),3]-q[max(i-1,0),3]);S_=n1(q[i,5]-q[i,1]);N_=n1(np.cross(T,S_));o=q[i,3]-(q[i,0]+q[i,6])/2;N_=N_ if N_@o>0 else -N_;g_=halka(q[i,3]+N_*.0052,S_*s_,lambda a:0*a+1e-6,fis,8,ref=T);u=g_[2].copy();u[...,0]*=5000;ek('fisek','pirinc',g_[0],g_[1],u,np.repeat(w0[i:i+1],len(g_[0]),0))
    silindir((-.02,.40,-.205),n1(np.array([.45,.89,.0])),.034,.52,'teneke',{'chest':.8,'spine':.2})
    takim('d') # subay: tabanca kılıfı, dürbün, harita çantası
    kese(48,.10,.155,.040,'deri_siyah',y=.075,kapak=.55,sis=.008);kese(-120,.17,.21,.030,'deri_siyah',y=.02,kapak=.5,sis=.006)
    p=kayis(Y,[(-.09,.62,.06),(-.085,.55,.14),(-.055,.45,.18),(.0,.40,.2),(.055,.45,.18),(.085,.55,.14),(.09,.62,.06),(.07,.64,-.04),(0,.63,-.09),(-.07,.64,-.04)],.012,.0025,kapali=True,yum=8);ek('durbunkayis','deri_siyah',*p,Y.agirlik(p[0]));h_=Y.isin((0,.375,.5),(0,0,-1),.6);c=h_[0]+[0,0,.028]
    for s_ in(1,-1):silindir(c+[s_*.034,-.012,0],(0,-1,0),.026,.10,'sertplastik',{'chest':.6,'spine':.4},24,[(1e-4,-.052),(.013,-.052),(.015,-.045),(.015,-.028),(.020,-.020),(.020,.008),(.026,.022),(.027,.050),(.024,.052),(.022,.044),(1e-4,.044)])
    silindir(c+[0,-.022,0],(0,-1,0),.010,.07,'sertplastik',{'chest':.6,'spine':.4},16,[(1e-4,-.03),(.008,-.03),(.008,.03),(1e-4,.03)]);q=kutu(c+[0,-.005,0],(.056,.012,.014),.003);ek('kopru','sertplastik',*q,tek(len(q[0]),{'chest':.6,'spine':.4}))
    for k,s_ in(('L',1),('R',-1)):p=kayis(Yk,[(s_*.095,.70,.03),(s_*.125,.70,.028),(s_*.155,.68,.025),(s_*.185,.65,.022)],.042,.0035,adim=.006);w_=Y.agirlik(p[0]);ek('apolet','sirma',*p,w_)
    GR=None;Y=Y0
if tip=='ja':
    takim('a')
    for a in(-30,30):kese(a,.105,.080,.045,'deri_kahve',y=.098,kapak=.5,sis=.004,dug='pirinc')
    p=kayis(Y,[(.10,.62,.06),(.06,.50,.18),(.0,.38,.2),(-.08,.24,.2),(-.17,.12,.12),(-.20,.08,-.02),(-.14,.14,-.14),(-.03,.30,-.14),(.06,.48,-.13),(.10,.60,-.06)],.030,.003,kapali=True,yum=14);ek('aski','kanvas',*p,Y.agirlik(p[0]));Y.ekle(p[0],p[1],L[-1]['W']);kese(-105,.20,.19,.034,'kanvas',y=.02,kapak=.5,sis=.018);matara(120,.02)
    takim('b')
    for a in(-30,30):kese(a,.105,.080,.045,'deri_kahve',y=.098,kapak=.5,sis=.004,dug='pirinc')
    kese(180,.150,.085,.050,'deri_kahve',y=.098,kapak=.5,sis=.004,dug='pirinc')
    p=kayis(Y,[(-.10,.62,.06),(-.06,.50,.18),(.0,.38,.2),(.08,.24,.2),(.17,.12,.12),(.20,.08,-.02),(.14,.14,-.14),(.03,.30,-.14),(-.06,.48,-.13),(-.10,.60,-.06)],.030,.003,kapali=True,yum=14);ek('aski','kanvas',*p,Y.agirlik(p[0]));Y.ekle(p[0],p[1],L[-1]['W']);kese(110,.20,.19,.034,'kanvas',y=.02,kapak=.5,sis=.018);matara(-125,.02)
    d=np.array([np.sin(np.radians(80)),0,np.cos(np.radians(80))]);c=kc+d*(r(np.radians(80))+.018);q=kutu(c+[0,-.16,0],(.016,.38,.030),.006,n=4);ek('kasatura','teneke',*q,tek(len(q[0]),{'hips':.6,'thL':.4}));q=kutu(c+[0,.075,0],(.020,.10,.026),.007,n=4);ek('kabza','ahsap',*q,tek(len(q[0]),{'hips':.8,'thL':.2}))
    takim('c')
    for a in(-62,-28,28,62):kese(a,.085,.125,.045,'deri_kahve',y=.080,kapak=.45,sis=.005,dug='pirinc')
    m=kati('military-tactical-backpack',(0,.435,-.235),(.262,.235,.215),np.diag([-1,1,-1.]));bz=m[0];keep=~(bz[:,2]>-.235+.12*.215);f=m[1][keep[m[1]].all(1)];um=m[2][keep[m[1]].all(1)];ek('canta','canta',bz,f,um,tek(len(bz),{'chest':.8,'spine':.2}),m[3],m[4],hedef=7000)
    for s_ in(1,-1):
        pts=[(s_*.085,.60,-.10),(s_*.092,.635,-.03),(s_*.098,.64,.03),(s_*.108,.59,.10),(s_*.118,.51,.13),(s_*.125,.43,.13),(s_*.128,.36,.13)];p=kayis(Y,pts,.042,.006,yum=14);ek('cantaaski','kanvas',*p,Y.agirlik(p[0]))
    GR=None;Y=Y0
if tip=='rusher':
    for a in(-52,-27,27,52):kese(a,.074,.118,.030,'kanvas',y=.098)
    kese(150,.17,.19,.045,'kanvas',y=.045,kapak=.55,sis=.02)
    # palaska askıları: öne iki, arkada çapraz
    for s_ in(1,-1):
        pts=[(s_*.075,.125,.16),(s_*.080,.25,.18),(s_*.085,.40,.18),(s_*.090,.52,.16),(s_*.088,.61,.08),(s_*.080,.625,.02),(s_*.065,.56,-.09),(s_*.02,.40,-.12),(-s_*.035,.25,-.12),(-s_*.07,.13,-.10)];p=kayis(Y,pts,.040,.0032,yum=22);ek('aski','kanvas',*p,Y.agirlik(p[0]));Y.ekle(p[0],p[1],L[-1]['W'])
        h_=Y.isin((s_*.0835,.36,.4),(0,0,-1),.5)
        if h_:q=kutu(h_[0]+[0,0,.0005],(.050,.030,.004),.0018);ek('askitoka','pirinc',*q,np.repeat(Y.agirlik(h_[0][None]),len(q[0]),0))
    m=kati('metal-water-canteen',(0,0,0),.088);keep=m[0][:,1]<.72*.088*1.06;f=m[1][keep[m[1]].all(1)];um=m[2][keep[m[1]].all(1)];R=rot(np.array([0,1,0]),np.radians(105));q=m[0]@R.T+[.205,.035,-.045];ek('matara','matara',q,f,um,tek(len(q),{'hips':1}),m[3]@R.T,m[4],hedef=2600)
if tip=='gunner':
    kese(78,.075,.13,.030,'dokuma_yesil',y=.08);kese(-78,.075,.13,.030,'dokuma_yesil',y=.08);kese(-112,.10,.12,.035,'dokuma_yesil',y=.075)
    m=kati('military-tactical-backpack',(0,.435,-.235),(.262,.235,.215),np.diag([-1,1,-1.]));bz=m[0];ark=bz[:,2]>-.235+.12*.215 # sırt paneli öne bakar; askı halkalarını at
    keep=~ark;f=m[1][keep[m[1]].all(1)];um=m[2][keep[m[1]].all(1)];wv=tek(len(bz),{'chest':.8,'spine':.2});ek('canta','canta',bz,f,um,wv,m[3],m[4],hedef=9000)
    for s_ in(1,-1):
        pts=[(s_*.085,.60,-.10),(s_*.092,.635,-.03),(s_*.098,.64,.03),(s_*.108,.59,.10),(s_*.118,.51,.13),(s_*.125,.43,.13),(s_*.128,.36,.13)];p=kayis(Y,pts,.050,.008,yum=14);ek('cantaaski','dokuma_yesil',*p,Y.agirlik(p[0]))
if tip in('heavy','boss'): # sırt plakası ve taşıma şeritleri
    m={'heavy':'kordura_gri','boss':'kordura_siyah'}[tip];wt=lambda q:(lambda t:sum(tek(len(q),{b:1})*x[:,None] for b,x in(('chest',t),('spine',1-t))))(ss(.24,.40,q[:,1]))
    p=yama(Y,(0,.395,-.10),(0,0,1),(0,1,0),.285,.345,.018,r=.016,sis=.008,kose=.045,yay=14);ek('sirtplaka',m,*p,wt(p[0]));Y.ekle(p[0],p[1],L[-1]['W'])
    for y in(.29,.325,.36,.395,.43):p=yama(Y,(0,y,-.12),(0,0,1),(0,1,0),.235,.022,.0022,r=.003,kose=.004,yay=6);ek('molle',m,*p,wt(p[0]))
    p=yama(Y,(0,.515,-.12),(0,0,1),(0,1,0),.10,.05,.0028,r=.003,kose=.006,yay=6);ek('isim','isimlik',*p,wt(p[0]))
if tip=='heavy':
    for a in(74,100,-74,-100):kese(a,.080,.14,.034,'kordura_gri',y=.075)
    kese(180,.20,.15,.055,'kordura_gri',y=.10,sis=.012)
    for k,s_ in(('L',1),('R',-1)):
        A,B=H['ua'+k],H['fa'+k];ax=n1(B-A);out=n1(np.array([s_*.80,.60,.0])-ax*(np.array([s_*.80,.60,0])@ax))
        for u,h,t,wd in((.20,.12,.012,.165),(.46,.12,.011,.150)):
            c=A+(B-A)*u+out*.05;p=yama(Y,c,-out,-ax,wd,h,t,r=.012,sis=.010,kose=.026,yay=9,eks=(A,ax,.075));w_=tek(len(p[0]),{'ua'+k:1. if u>.3 else .8,**({} if u>.3 else {'clav'+k:.2})});ek('omuzluk','zirh_gri',*p,w_);Y.ekle(p[0],p[1],w_)
        eb=(H['th'+k],H['sh'+k]-H['th'+k],.09);c=H['th'+k]+(H['sh'+k]-H['th'+k])*.42;p=yama(Y,c+[0,0,.08],(-s_*.30,0,-1),(0,1,0),.165,.21,.012,r=.012,sis=.012,kose=.030,yay=9,eks=eb);ek('uyluk','zirh_gri',*p,tek(len(p[0]),{'th'+k:1}))
        c=H['sh'+k]+(H['ft'+k]-H['sh'+k])*.42;p=yama(Y,c+[0,0,.05],(0,0,-1),(0,1,0),.115,.17,.010,r=.014,sis=.010,kose=.035,yay=9,eks=(H['sh'+k],H['ft'+k]-H['sh'+k],.07));ek('kavallik','sertplastik',*p,tek(len(p[0]),{'sh'+k:1}))
        c,ax2=eksen(k,.50);up=n1(np.array([s_*.45,.9,.1])-ax2*(np.array([s_*.45,.9,.1])@ax2));p=yama(Y,c+up*.05,-up,-ax2,.105,.16,.009,r=.012,sis=.008,kose=.03,yay=9,eks=(c,ax2,.055));ek('kolluk','sertplastik',*p,tek(len(p[0]),{'fa'+k:1}))
if tip=='boss':
    for a in(76,-100):kese(a,.080,.13,.030,'dokuma_siyah',y=.08)
    kese(125,.12,.13,.040,'dokuma_siyah',y=.08)
    # uyluk kılıfı ve tabanca kabzası (sağ)
    k='R';c=H['thR']+(H['shR']-H['thR'])*.40
    for y in(.03,-.07):cc=c+[0,y,0];rr=isinR(cc,(0,1,0),r0=.115,mn=.06,Yz=Yk,yum=8);p=halka(cc,(0,1,0),rr,[(-.004,-.016),(.002,-.016),(.003,-.013),(.003,.013),(.002,.016),(-.004,.016)],40);w_=Y.agirlik(p[0]);ek('kilifkayis','dokuma_siyah',*p,w_);Y.ekle(p[0],p[1],w_)
    d=(1,0,-.05);p=yama(Y,c+[-.1,-.02,.0],d,(0,1,.12),.095,.19,.030,r=.010,kose=.016,yay=9);w1_=tek(len(p[0]),{'thR':1});ek('kilif','deri_siyah',*p,w1_);Y.ekle(p[0],p[1],w1_);h_=Y.isin(c+[-.4,.055,-.018],(1,0,0),.6);b=h_[0]+[.012,.055,-.012];Rk=rot(np.array([1.,0,0]),.28);q=kutu(b,(.026,.085,.040),.008,Rk,4);ek('kabza','sertplastik',*q,tek(len(q[0]),{'thR':1}));q=kutu(b+[0,.045,.018],(.028,.026,.085),.004,rot(np.array([1.,0,0]),.10));ek('surgu','celik_koyu',*q,tek(len(q[0]),{'thR':1}))
    # apolet, göğüs şeridi, telsiz
    for k,s_ in(('L',1),('R',-1)):
        p=kayis(Yk,[(s_*.095,.70,.03),(s_*.125,.70,.028),(s_*.155,.68,.025),(s_*.185,.65,.022)],.046,.0035,adim=.006);w_=Y.agirlik(p[0]);ek('apolet','apolet',*p,w_);Y.ekle(p[0],p[1],w_)
        for j in range(3):
            h_=Y.isin((s_*(.128+.018*j),.9,.027),(0,-1,0),.5)
            if h_:
                a=np.linspace(0,2*np.pi,10,endpoint=False);st=np.stack([np.cos(a)*np.where(np.arange(10)%2,.0035,.008),np.zeros(10),np.sin(a)*np.where(np.arange(10)%2,.0035,.008)],1);V=np.r_[[[0,.0055,0]],st+[0,.0025,0],st-[0,.002,0]]+h_[0];f=[[0,1+(i+1)%10,1+i] for i in range(10)]+[[1+i,1+(i+1)%10,11+i] for i in range(10)]+[[1+(i+1)%10,11+(i+1)%10,11+i] for i in range(10)];f=np.array(f);ek('yildiz','altin',V,f,V[f][:,:,[0,2]],np.repeat(Y.agirlik(h_[0][None]),len(V),0))
    h_=Y.isin((.135,.50,.5),(0,0,-1),.6);c=h_[0]+[0,0,.014];q=kutu(c,(.052,.105,.030),.005,n=4);cw={'chest':1};ek('telsiz','sertplastik',*q,tek(len(q[0]),cw));q=boru([c+[.014,.05+i*.022,0+.0008*i*i] for i in range(8)],.0038,8);ek('anten','kaucuk',*q,tek(len(q[0]),cw));q=boru([c+[-.012,.053,0],c+[-.012,.066,0]],.008,12);ek('dugmet','sertplastik',*q,tek(len(q[0]),cw));cb=[c+[-.02,.05,.004],c+[-.045,.085,.012],c+[-.05,.13,-.01],np.array([.075,.665,.055]),np.array([.080,.70,.045]),np.array([.0855,.765,.045])];tt=np.linspace(0,1,24);cb=np.array(cb);from scipy.interpolate import make_interp_spline as mi;q=boru(mi(np.linspace(0,1,len(cb)),cb,3)(tt),.0024,7);w_=Yb.agirlik(q[0]);w_[:q[0].shape[0]//2]=tek(q[0].shape[0]//2,cw);ek('kablo','kaucuk',*q,w_)
    e=np.array([.0905,.795,.050]);q=halka(e,(1,0,0),lambda a:.026,[(-.02,-.012),(0,-.010),(.002,0),(-.002,.010),(-.010,.0135),(-.026,.014)],24);ek('kulaklik','sertplastik',*q,tek(len(q[0]),{'head':1}))
# ------------------------------------------------ baş: miğfer, maske, bere
hb=tek(1,{'head':1})[0]
if tip in('gunner',):
    m=kati('military-combat-helmet',(0,.832,.062),(.147,.142,.150));ek('migfer','kask_yesil',m[0],m[1],m[2],np.repeat(hb[None],len(m[0]),0),m[3],m[4],grup='migfer',hedef=9000)
if tip=='heavy':
    m=kati('military-gas-mask',(0,.785,.078),(.142,.125,.142));ek('maske','maske',m[0],m[1],m[2],np.repeat(hb[None],len(m[0]),0),m[3],m[4],hedef=9500)
def kask(mat,ry=.138,rx=.107,rz=.131,c=np.array([0,.862,.054]),kenar=0.,brim=(.022,.010,.008),yon=0.,grup=None,alcak=(.020,.058,.070)):
    """çelik miğfer: önde siperlik, yanda ve arkada daha aşağı inen etek, kıvrık kenar"""
    n=96;m=30;G=[];
    for i in range(m+1):
        u=i/m;th=np.linspace(0,2*np.pi,n,endpoint=False);co=np.cos(th);on_=np.clip(co,0,1)**2;ar=np.clip(-co,0,1)**2;ya=1-on_-ar;asagi=alcak[0]*on_+alcak[1]*ya+alcak[2]*ar;taş=brim[0]*on_+brim[1]*ya+brim[2]*ar;top=ry*.72
        ph=u*np.pi/2;k=np.sin(ph)**.86;y=np.where(u<1,top*np.cos(ph)**.92,0)-asagi*u**3.2;fl=taş*np.clip((u-.70)/.30,0,1)**2.2;G.append(np.stack([np.sin(th)*(rx*k+fl),y,co*(rz*k+fl)],-1))
    dis=np.array(G);ic=dis*np.array([.955,1,.965])-np.array([0,.0042,0]);N_=n1(np.gradient(dis,axis=0)[-1]);kn=[dis[-1]+[0,-.0022,0],dis[-1]*[.985,1,.985]+[0,-.0036,0]];G=np.concatenate([dis,np.array(kn),ic[::-1][:-6]]);G=G+c
    th=np.linspace(0,2*np.pi,n+1);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(G,axis=0),axis=2).mean(1))];rr=np.r_[np.linspace(0,1,m+1),[1,1],np.linspace(1,.2,m-5)];U=np.stack([np.broadcast_to(th[None],(len(G),n+1))*rx*rr[:,None].clip(.02),np.broadcast_to(l[:,None],(len(G),n+1))],-1)
    # üst: kutup yerine düzlem izdüşüm uv (dikiş yalnız iç kenarda)
    half=len(dis);U[:half+2]=np.stack([np.sin(th)[None]*l[:half+2,None],np.cos(th)[None]*l[:half+2,None]],-1);U[half+2:]=np.stack([np.sin(th)[None]*(l[-1]-l[half+2:,None]+.02)+.7,np.cos(th)[None]*(l[-1]-l[half+2:,None]+.02)],-1)
    p=izgara(G,U,True);u=p[2];kop=u[...,0]>.35;s=kop.any(1)&~kop.all(1);q=p[0][p[1]]-c;a_=np.arctan2(q[...,0],q[...,2]);d_=np.stack([np.sin(a_),np.cos(a_)],-1)*l[half+2];u[s]=np.where(kop[s][...,None],d_[s],u[s]);p=cevir(p,lambda q:n1(q-c)) ;return p
def cenekayis(mat,x=.098,y=.80,z=.055,grup=None):
    """şakaktan çene altına inen kayış ve tokası"""
    pts=[(x,y,z),(x-.012,y-.05,z+.012),(.066,.715,.085),(.040,.688,.112),(0,.678,.122),(-.040,.688,.112),(-.066,.715,.085),(-x+.012,y-.05,z+.012),(-x,y,z)];from scipy.interpolate import make_interp_spline as mi;q=mi(np.linspace(0,1,9),np.array(pts),3)(np.linspace(0,1,50))
    for i,a in enumerate(q):
        h=beden.find_nearest(Vector(a));n=np.array(h[1]);d=(a-np.array(h[0]))@n
        if d<.004:q[i]=np.array(h[0])+n*.004
    for _ in range(3):q[1:-1]=(q[:-2]+2*q[1:-1]+q[2:])/4
    T=n1(np.gradient(q,axis=0));N=n1(q-np.array([0,.79,.05]));S_=n1(np.cross(T,N));N=np.cross(S_,T);w=.016;G=np.stack([q+S_*w*a+N*b for a,b in((-.5,0),(-.46,.0022),(0,.0025),(.46,.0022),(.5,0),(0,-.0006))],1);l=np.linspace(0,.42,50);U=np.stack(np.meshgrid([0,.002,.01,.018,.020,.03,.04],l),-1);p=cevir(izgara(G,U,True),lambda t:n1(t-np.array([0,.79,.05])));ek('cenekayis',mat,*p,np.repeat(hb[None],len(p[0]),0),grup=grup)
    c=q[14];q_=kutu(c+N[14]*.0025,(.022,.004,.018),.0015,np.stack([S_[14],N[14],T[14]],1));ek('cenetoka','celik',*q_,np.repeat(hb[None],len(q_[0]),0),grup=grup)
if tip=='rusher':
    p=kask('migfer_haki');ek('migfer','migfer_haki',*p,np.repeat(hb[None],len(p[0]),0),grup='migfer');cenekayis('kanvas',grup='migfer')
if tip=='heavy':
    p=kask('migfer_gri',ry=.152,rx=.114,rz=.140,c=np.array([0,.860,.046]),brim=(.016,.018,.024),alcak=(.012,.088,.100));ek('kasksert','migfer_gri',*p,np.repeat(hb[None],len(p[0]),0))
def kep(mat,prof,n=80,on=.0,kiv_=1.,grup='kep',cy=.862,sip=(62,.052,.020),sipmat=None,ad='bere'):
    """kumaş şapka ve siperliği. prof: (dış, boy); on: önün yükselmesi; sip: (yarım açı, çıkıntı, iniş)"""
    c=np.array([0,cy,.052]);th=np.linspace(0,2*np.pi,n,endpoint=False);Yh=Yuzey();Yh.ekle(P,BT,W);rb=isinR(c,(0,1,.10),r0=.2,Yz=Yh,yum=10);R0=np.array([rb(a) for a in th]);e=np.stack([np.sin(th),0*th,np.cos(th)],1);G=[]
    for i,(o,b) in enumerate(prof):
        u=i/len(prof);rad=np.maximum(R0+o,.003);kv=kiv_*(.0016*np.sin(th*5+1+b*30)+.0010*np.sin(th*9+2.1))*min(1,max(0,b*28));q=c+e*(rad+kv)[:,None];q[:,1]+=b+on*np.clip(np.cos(th),0,1)**1.5*np.clip(b/.05,0,1)*np.clip(rad/.09,0,1)+.012*np.cos(th)+kv;G.append(q)
    G=np.array(G)
    for i in range(3,len(G)):
        for j in range(n):
            h=beden.find_nearest(Vector(G[i,j]));m_=np.array(h[1]);d=(G[i,j]-np.array(h[0]))@m_
            if d<.006:G[i,j]+=m_*(.006-d)
    l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(G,axis=0),axis=2).mean(1))];t2=np.linspace(0,2*np.pi,n+1);LL=l[-1]-l;U=np.stack([np.sin(t2)[None]*LL[:,None],np.cos(t2)[None]*LL[:,None]],-1);p=cevir(izgara(G,U,True),lambda q:n1(q-c));ek(ad,mat,*p,np.repeat(hb[None],len(p[0]),0),grup=grup)
    if sip:
        A_,cik,ini=sip;a=np.radians(np.linspace(-A_,A_,34));k=np.cos(a/np.radians(A_)*np.pi/2)**.62;R1=np.array([rb(x) for x in a]);G=[]
        for t_,dy in((0,.001),(.25,.001),(.55,.0008),(.85,.0006),(1,0),(1.005,-.0012),(.97,-.0022),(.5,-.0022),(0,-.0022)):
            r1=R1+.004+cik*k*t_;q=c+np.stack([np.sin(a)*r1,np.full(34,-.008+dy)-ini*t_**1.4*k-.010*(1-np.cos(a))*t_*0+.012*np.cos(a),np.cos(a)*r1],1);G.append(q)
        G=np.array(G);U=np.stack([np.broadcast_to(a*.1,(9,34)),np.broadcast_to(np.array([0,.012,.026,.04,.048,.049,.051,.075,.10])[:,None],(9,34))],-1);p=cevir(izgara(G,U),lambda q:np.where((q[:,1]>c[1]-.1)[:,None],[0,1.,0],0));tt=p[0].reshape(9,34,3);nn=np.cross(tt[1,17]-tt[0,17],tt[0,18]-tt[0,17]);f0=p[1][33*0+16];t3=p[0][f0];nn=np.cross(t3[1]-t3[0],t3[2]-t3[0]);p=p if nn[1]>0 else (p[0],p[1][:,::-1].copy(),p[2][:,::-1].copy());ek('siperlik',sipmat or mat,*p,np.repeat(hb[None],len(p[0]),0),grup=grup)
    return c,rb
if tip=='al':
    p=kask('migfer_feld',ry=.148,rx=.114,rz=.140,c=np.array([0,.858,.050]),brim=(.022,.006,.014),alcak=(.004,.070,.082));ek('migfer','migfer_feld',*p,np.repeat(hb[None],len(p[0]),0),grup='migfer');cenekayis('deri_siyah',grup='migfer')
    kep(UNI,[(.002,-.014),(.0055,-.014),(.0075,-.010),(.0080,.010),(.0082,.030),(.0078,.0345),(.0040,.0350),(.0045,.050),(.0040,.066),(.000,.076),(-.010,.0785),(-.030,.0765),(-.060,.073),(-.092,.072)],on=.010,sip=(60,.058,.022))
    c,rb=kep(UNI,[(.002,-.014),(.0055,-.014),(.0065,-.010),(.0065,.022),(.0072,.024),(.0085,.026),(.016,.036),(.027,.050),(.034,.060),(.0345,.0645),(.030,.069),(.010,.0735),(-.030,.074),(-.092,.072)],on=.024,kiv_=.6,grup='subay',sip=(58,.046,.030),sipmat='rugan')
    a=np.radians(np.linspace(-62,62,40));q=boru([c+[np.sin(x)*(rb(x)+.011),.002+.012*np.cos(x)-.004*np.cos(x*1.4),np.cos(x)*(rb(x)+.011)] for x in a],.0030,8);ek('kordon','sirma',*q,np.repeat(hb[None],len(q[0]),0),grup='subay')
if tip=='ja':
    p=kask('migfer_ja',ry=.152,rx=.110,rz=.134,c=np.array([0,.862,.050]),brim=(.013,.013,.013),alcak=(.026,.036,.040));ek('migfer','migfer_ja',*p,np.repeat(hb[None],len(p[0]),0),grup='migfer');cenekayis('kanvas',grup='migfer')
    c,rb=kep(UNI,[(.002,-.014),(.0055,-.014),(.0065,-.010),(.0065,.012),(.0060,.040),(.0045,.060),(.000,.070),(-.010,.0735),(-.030,.0725),(-.060,.071),(-.092,.071)],on=.006,sip=(56,.044,.018),sipmat='deri_kahve')
    for i in range(4): # ense örtüsü: dört sarkan şerit
        a=np.radians(np.linspace(104+i*39,104+i*39+37,12));G=[]
        for t in np.linspace(0,1,14):
            r1=np.array([rb(x) for x in a])*(1-.10*t)+.009+.022*t+.004*np.sin(t*7+i*1.7)*t;G.append(c+np.stack([np.sin(a)*r1,-.004-.165*t+.012*np.cos(a),np.cos(a)*r1-.012*t+.02*t*t],1))
        G=np.array(G);yon=np.stack([np.sin(a),0*a,np.cos(a)],1);G=np.concatenate([G,G[-1:]-yon*.002,G[::-1]-yon*.0022]);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(G,axis=0),axis=2).mean(1))];U=np.stack([np.broadcast_to(a*.1,(len(G),12)),np.broadcast_to(l[:,None],(len(G),12))],-1);p=cevir(izgara(G,U),lambda q:0*q);t3=p[0][p[1][5]];nn=np.cross(t3[1]-t3[0],t3[2]-t3[0]);p=p if nn@(t3[0]-c)>0 else (p[0],p[1][:,::-1].copy(),p[2][:,::-1].copy());t=np.clip((c[1]-p[0][:,1])/.17,0,1);w_=np.zeros((len(p[0]),21));w_[:,IX['head']]=1-.6*t;w_[:,IX['neck']]=.6*t;ek('ense',UNI,*p,w_,grup='kep')
if tip=='boss': # bere: sağa yatık kumaş, deri bant, arma
    c=np.array([0,.862,.052]);n=80;th=np.linspace(0,2*np.pi,n,endpoint=False);Yh=Yuzey();Yh.ekle(P,BT,W);rb=isinR(c,(0,1,.10),r0=.2,Yz=Yh,yum=8);R0=np.array([rb(a) for a in th]);e=np.stack([np.sin(th),0*th,np.cos(th)],1);G=[]
    prof=[(.002,-.010,0),(.0055,-.010,0),(.0065,-.002,0),(.0062,.012,0),(.0075,.016,.05),(.014,.022,.25),(.021,.031,.5),(.023,.042,.75),(.017,.052,.92),(.004,.060,1),(-.018,.066,1),(-.042,.069,1),(-.066,.071,1),(-.088,.072,1)]
    kiv=lambda t,s_:.0016*np.sin(t*5+1)*s_+.0010*np.sin(t*9+2.1)*s_
    for o,b,s_ in prof:
        sag=np.clip(-np.sin(th),0,1);y=b+kiv(th,s_)-(.046*s_)*sag**2*np.clip((np.maximum(R0+o,0))/.09,0,1.2)+.010*s_*np.clip(np.cos(th),0,1)**2;rad=np.maximum(R0+o,.004)+.020*s_*sag**2*np.clip((o+.09)/.09,0,1)+kiv(th+.4,s_)*.8;q=c+e*rad[:,None];q[:,1]+=y-.10*(q[:,2]-c[2])*0+.012*np.cos(th);G.append(q)
    G=np.array(G);G[-1]=G[-1].mean(0)+(G[-1]-G[-1].mean(0))*.15;
    for i in range(4,len(G)):
        for j in range(n):
            h=beden.find_nearest(Vector(G[i,j]));m_=np.array(h[1]);d=(G[i,j]-np.array(h[0]))@m_
            if d<.007:G[i,j]+=m_*(.007-d)
    for _ in range(2):G[5:-1]=(G[4:-2]+2*G[5:-1]+G[6:])/4
    l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(G,axis=0),axis=2).mean(1))];t2=np.linspace(0,2*np.pi,n+1);LL=l[-1]-l;U=np.stack([np.sin(t2)[None]*LL[:,None],np.cos(t2)[None]*LL[:,None]],-1);U[:4]=np.stack([np.broadcast_to(t2[None]*.09,(4,n+1)),l[:4,None]+np.full((4,n+1),.4)],-1)
    p=izgara(G,U,True);u=p[2];kop=u[...,1]>.3;s=kop.any(1)&~kop.all(1);q=p[0][p[1]]-c;a_=np.arctan2(q[...,0],q[...,2]);d_=np.stack([np.sin(a_),np.cos(a_)],-1)*LL[3];u[s]=np.where(kop[s][...,None],d_[s],u[s]);p=cevir(p,lambda q:n1(q-c));band=p[0].shape[0];ek('bere','bere',*p,np.repeat(hb[None],len(p[0]),0))
    a=np.radians(28);h_=Yuzey();h_.ekle(p[0],p[1],L[-1]['W']);d=-np.array([np.sin(a),0,np.cos(a)]);x=h_.isin(c-d*.3+[0,.030,0],d,.4)
    if x:q=halka(x[0],n1(-d+[0,.25,0]),lambda t:.0145*(1+.10*np.cos(5*t)),[(-.0145,.0050),(-.009,.0058),(-.006,.0036),(-.003,.0046),(0,.003),(0,-.004)],30,ref=(0,1,.01));ek('arma','altin',*q,np.repeat(hb[None],len(q[0]),0))
# ------------------------------------------------ baş ağı (ayrı doku)
hv=(P[:,1]>.585)&(np.abs(P[:,0])<.125)&(arm<.02);
if tip!='heavy' or True:p=alt(hv);ek('bas','bas',*p[:4],p[4],grup='bas')
import sys as _s;_s.path.insert(0,'../tools')
from eyes import eyes
ey={k:np.unique([v for f,q in zip(g['F'],g['G']) if q==f'helper-{k}-eye' for v in f]) for k in 'lr'};el=(P[ey['l']].min(0)+P[ey['l']].max(0))/2;rad=np.ptp(P[ey['l']],0)
if tip!='heavy':eP,eN,eU,eF=eyes(dict(el=el,rad=rad),32,18);ek('goz','goz',eP,eF,eU[eF],np.repeat(hb[None],len(eP),0),eN,grup='bas')
pickle.dump(dict(el=el,rad=rad,L=L,H=g['H'],T=g['T'],pal=g['pal']),open(f'{tip}-parca.pkl','wb'))
print(tip,'parça',len(L),'üçgen',sum(len(q['F']) for q in L))
