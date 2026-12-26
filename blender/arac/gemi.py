# HMS Campbeltown: havuz kapağına bindirmiş muhribin ön yarısı; kesik iki baca, zırhlı köprü, 12 librelik top (kendi modelimiz). Sıfır: su çizgisi, pruva +z
from dar import *
R=int(sys.argv[1]) if len(sys.argv)>1 else 2048
G='#.30,.315,.32,.62';G2='#.20,.21,.215,.66';D='#.115,.12,.12,.8'
b=np.array([(26,.10,1.6,5.2),(25,.55,.75,5.05),(23,1.15,.25,4.85),(19,2.35,.0,4.55),(13,3.6,.0,4.15),(6,4.4,.0,3.7),(-2,4.7,.0,3.35),(-24,4.7,.0,3.2)]);b=b[::-1];K=[];rg=np.random.default_rng(1)
Zs=np.r_[np.linspace(-24,18,22),np.linspace(19,26,12)]
for z in Zs[::-1]:
    w,y0,h=[np.interp(z,b[:,0],b[:,i]) for i in(1,2,3)];o=[]
    for t in(0,.15,.35,.6,.8,1):y=-2+ (h+2)*t;ww=w*(.62+.38*t**.6) if z<20 else w*(.35+.65*t);q=[ww,y,z-(1-t)*max(0,z-18)*.38];
    P=[]
    for t in(1,.85,.65,.45,.25,0):y=-2.5+(h+2.5)*t;ww=w*(.55+.45*t**.6);P.append((ww,y,z-(1-t)*max(0,z-16)*.30))
    r=np.array(P+[(-x,y,zz) for x,y,zz in P[::-1]])
    if z>22:r[:,0]+=(rg.random(len(r))-.5)*.9;r[:,2]-=rg.random(len(r))*1.1;r[:,1]+=(rg.random(len(r))-.5)*.4
    K.append(r)
halka2(K,G,(1,1),aci=28)
gd=lambda z:np.interp(z,b[:,0],b[:,2+1]);gw=lambda z:np.interp(z,b[:,0],b[:,1])
# güverte astarı, parmaklık, çapa
for z in np.arange(-23,21,1.6):ek(D,kut((0,gd(z)+.03,z),(gw(z)*1.94,.05,1.5),.01))
for s in(1,-1):
    q=[(s*gw(z)*.96,gd(z),z) for z in np.arange(-23,20,1.7)]
    for x,y,z in q:ek(G2,boru([(x,y,z),(x,y+1.0,z)],.026,6))
    for h in(.5,1.0):ek(G2,boru([(x,y+h,z) for x,y,z in q],.016,5))
    ek('demir',torna([(.16,-.05),(.24,-.05),(.24,.06),(.16,.06)],(s*1.75,3.5,20.2),(s,0,.35),20));ek('demir',boru([(s*1.95,3.5,20.3),(s*1.98,2.5,20.4)],.07,8));ek('demir',boru(kiv([(s*2.0,2.75,19.8),(s*2.0,2.40,20.4),(s*2.0,2.75,21.0)],9),.08,8))
    for z in np.linspace(17,-20,14):ek('#.05,.05,.05,.3',torna([(1e-4,.02),(.15,.02),(.15,0),(.20,0),(.20,.03),(.15,.035)],(s*(gw(z)*.985+.02),gd(z)-1.0,z),(s,-.05,.06 if z>5 else 0),16))
# ön top: 12 libre, kalkanlı
y=gd(15);ek(G2,torna([(1.35,0),(1.35,.5),(1.2,.6),(.35,.6),(.35,1.3),(1e-4,1.3)],(0,y,15),(0,1,0),28));ek(G,lev([(14.7,y+1.0),(16.1,y+.8),(16.1,y+1.6),(15.7,y+2.6),(14.7,y+2.5)],2.1,'x',0,bev=.03,kes=[kut((0,y+1.3,14.6),(1.9,2.4,2.0),.02)[:2]]));ek(G2,torna([(.16,-1),(.16,.6),(.11,.7),(.075,3.3),(.09,3.4),(.05,3.4),(.05,3.0),(1e-4,3)],(0,y+1.75,15.4),(0,.10,1),20))
# köprü: katlı, zırh levhalı; kaptan köşkü camları
y=gd(9);ek(G,lev([(-2.5,6),(2.5,6),(2.6,9.6),(1.7,11.2),(-1.7,11.2),(-2.6,9.6)],2.5,'y',y+1.25,bev=.05));ek(G,lev([(-2.3,6.4),(2.3,6.4),(2.4,9.4),(1.5,10.8),(-1.5,10.8),(-2.4,9.4)],2.1,'y',y+3.5,bev=.05));ek(G2,lev([(-2.9,6.0),(2.9,6.0),(3.0,9.7),(1.9,11.5),(-1.9,11.5),(-3.0,9.7)],.10,'y',y+2.55,bev=.02));ek(G2,lev([(-2.6,6.2),(2.6,6.2),(2.7,9.6),(1.7,11.1),(-1.7,11.1),(-2.7,9.6)],.10,'y',y+4.6,bev=.02));ek(G,lev([(-2.0,6.8),(2.0,6.8),(2.1,9.2),(1.3,10.4),(-1.3,10.4),(-2.1,9.2)],1.1,'y',y+5.15,bev=.03,kes=[kut((0,y+5.4,8.6),(3.4,1.3,2.8),.1)[:2]]))
for x in np.linspace(-1.1,1.1,5):ek('kara',kut((x,y+3.95,10.82),(.34,.12,.04),.01))
for s in(1,-1):
    for z in(7.2,8.2,9.0):ek('kara',kut((s*2.36,y+3.95,z),(.04,.12,.5),.01))
    ek(G,kut((s*2.5,y+1.4,3.0),(.10,1.7,13),.02)) # güvertede zırh perdeleri
    for z in(-7.5,-12.5,1.5):ek(G2,torna([(.75,0),(.75,1.1),(.70,1.1),(.70,.05),(1e-4,.05)],(s*3.1,gd(z),z),(0,1,0),24));ek('celik',torna([(.05,-.5),(.05,.4),(.03,.42),(.03,1.7),(1e-4,1.7)],(s*3.1,gd(z)+1.35,z),(s*.3,.55,.6),12));ek('demir',boru([(s*3.1,gd(z),z),(s*3.1,gd(z)+1.35,z)],.07,8))
# direk, bacalar (eğik kesilmiş)
ek(G2,boru([(0,y+4.5,6.6),(0,y+15,5.4)],.13,10));ek(G2,boru([(-1.6,y+11.5,5.8),(1.6,y+11.5,5.8)],.05,8));ek(G2,torna([(.55,0),(.6,.7),(.55,.75),(1e-4,.75)],(0,y+9,6.1),(0,1,0),18))
for z,h in((1.6,5.0),(-3.4,4.4)):
    y=gd(z);kn=[elips(0,.95,1.35,0,28)];Q=[]
    for t in(0,.2,.8,1):e=elips(0,.95,1.30,0,30,2.2);Q.append(np.stack([e[:,0],0*e[:,1]+y+t*(h+(e[:,1]*-.55 if t==1 else 0)),z-t*.9+e[:,1]],1))
    halka2(Q,G,(0,0),aci=50);ic=[(q-q.mean(0))*[.94,1,.94]+q.mean(0) for q in Q[2:]];ek('kara',cevir(izgara(np.array([np.r_[q,q[:1]] for q in ic]),np.stack(np.meshgrid(np.linspace(0,5,31),[0,1.]),-1)),lambda q:-(q-ic[0].mean(0))*[1,0,1]))
    ek('kara',cevir(izgara(np.stack([np.r_[ic[0],ic[0][:1]],np.repeat(ic[0].mean(0)[None],31,0)]),np.stack([np.r_[ic[0],ic[0][:1]][:,[0,2]],np.repeat(ic[0].mean(0)[None,[0,2]],31,0)])),lambda q:0*q+[0,1.,0]));ek(G2,boru([(q_[0]*1.01,q_[1],q_[2]) for q_ in np.r_[Q[3],Q[3][:1]]],.05,6))
    ek(G,kut((0,y+.45,z-.3),(2.6,.9,3.4),.06))
ek(G,kut((0,gd(-9)+1.1,-10.5),(3.0,2.2,7.0),.05));ek(G2,kut((0,gd(-9)+2.25,-10.5),(3.2,.10,7.2),.02));ek(G,kut((0,gd(-18)+.6,-18),(2.2,1.2,4),.05))
# burundaki yırtıklar
for i in range(26):s=1 if i%2 else -1;z=rg.uniform(21.5,25.2);ek('demir',kut((s*rg.uniform(.2,1.7),rg.uniform(.6,5.2),z),(rg.uniform(.2,1.2),.03,rg.uniform(.3,1.3)),.004,rx(rg.uniform(-1,1))@ry(rg.uniform(-1.4,1.4))@rz(rg.uniform(-1.3,1.3))))
DK=[dict(im=yaz2('I42'),c=(s*3.3,2.4,15),u=(0,0,-s),n=(s,0,0),b=1.5,r=(.04,.04,.04)) for s in(1,-1)]
import re;pisir('gemi',R,dekal=DK,camur=.10,orm=1024,yer=6,toz=(.08,.075,.06))
