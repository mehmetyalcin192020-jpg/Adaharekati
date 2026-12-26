# Burma tapınağı: tuğla gövde, sivri kemerli kapı, kat kat ahşap çatı (pyatthat) (kendi modelimiz). Kapısı +z
from dar import *
R=int(sys.argv[1]) if len(sys.argv)>1 else 2048
T='~.30,.125,.075,.5';W='~.50,.46,.38,.6';W2='~.38,.34,.27,.8';K='#.24,.035,.020,.6';K2='#.10,.018,.012,.65'
ek(T,kut((0,.3,0),(12.6,.9,12.0),.05));ek(W2,kut((0,.78,0),(12.8,.14,12.2),.03));g=[kut((s*2.75,2.4,3.4),(1.0,1.9,3.2),.02)[:2] for s in(1,-1)]
kemer=[(-1.0,.5),(1.0,.5),(1.0,2.6),(.8,3.2),(.42,3.65),(0,4.05),(-.42,3.65),(-.8,3.2),(-1.0,2.6)]
ek(W,kat([(-4.7,.8,-4.4),(4.7,.8,-4.4),(4.7,.8,4.4),(-4.7,.8,4.4)][::-1],[(-4.6,5.0,-4.3),(4.6,5.0,-4.3),(4.6,5.0,4.3),(-4.6,5.0,4.3)][::-1],bev=.04,kes=[lev([(x*.92,y) for x,y in kemer],4,'z',4.6)[:2]]+g))
ek('#.02,.016,.012,.9',kut((0,2.2,2.55),(2.6,3.6,.05),.01));[ek('#.02,.016,.012,.9',kut((s*2.75,2.4,3.6),(1.1,2.0,.05),.01)) for s in(1,-1)]
# kapı alnı: alevli kemer
for s_,m_,z_ in((1.45,W2,4.55),(1.22,W,4.68)):ek(m_,lev([(x*s_,.6+(y-.5)*(1+.22*(s_-1))) for x,y in kemer]+[],.30,'z',z_,bev=.03,kes=[lev(kemer,2,'z',4.6)[:2]]))
for i in range(-5,6):h=.95-.13*abs(i);ek(W2,lev([(i*.30-.13,4.2-.055*i*i),(i*.30+.13,4.2-.055*i*i),(i*.30+.02,4.2-.055*i*i+h)],.18,'z',4.62,bev=.02))
for s in(1,-1):
    for z,r in((4.45,1),(-4.45,1)):ek(W2,kut((s*4.62,2.9,z*.985),(.62,4.3,.62),.05));ek(W2,torna([(.40,0),(.42,.1),(.30,.2),(.34,.4),(.22,.8),(.12,1.2),(.03,1.7),(1e-4,1.72)],(s*4.6,5.15,z*.98),(0,1,0),18))
    ek(W2,lev([(s*2.75-.75,3.45),(s*2.75+.75,3.45),(s*2.75+.3,3.95),(s*2.75,4.5),(s*2.75-.3,3.95)],.22,'z',4.45,bev=.03));ek(W2,kut((s*2.75,1.3,4.42),(1.5,.18,.30),.03))
    for y in np.linspace(1.6,3.3,8):ek(T,kut((s*2.75,y,4.2),(1.0,.05,.10),.01))
for y,d in((.98,.20),(4.75,.22),(5.02,.38)):ek(W2,kut((0,y,0),(9.3+d*2,.18,8.7+d*2),.04))
for i in range(6):ek(T,kut((0,.62-i*.12,6.05+i*.32),(3.0,.18,.36),.03))
for s in(1,-1):ek(W,lev([(5.8,-.1),(8.0,-.1),(8.0,.25),(5.8,1.0)],.35,'x',s*1.72,bev=.04))
# kat kat çatı: her kat eğri saçaklı, köşeleri kalkık
def cati(h,y,tb,yk):
    G=[];n=9
    for t in np.linspace(0,1,7):
        r=h*(1-t)+tb*t;yy=y+yk*t**1.5;ro=[]
        for k in range(4):
            for u in np.linspace(-1,1,n)[:-1]:
                q=np.array([u*r,0,r]);q[1]=yy+(abs(u)**5)*.42*(1-t)**2*(h/4);ro.append(ry(k*np.pi/2)@q)
        G.append(np.array(ro))
    G=np.array(G);G=np.concatenate([G,G[:,:1]],1);ek(K,cevir(izgara(G,np.stack(np.meshgrid(np.linspace(0,8*h,G.shape[1]),np.linspace(0,1.2*h,7)),-1)),lambda q:0*q+[0,1,0]),aci=45);A_=G.copy();A_[...,1]-=.09;ek(K2,cevir(izgara(A_,np.stack(np.meshgrid(np.linspace(0,8*h,G.shape[1]),np.linspace(0,1.2*h,7)),-1)),lambda q:0*q-[0,1,0]),aci=45)
    ek('altin',boru([p-np.array([0,.04,0]) for p in G[0]],.055,6))
    for k in range(4):
        M=ry(k*np.pi/2);p=np.array([h,y+.42*h/4,h]);ek('altin',don(boru(kiv([p,p*[1.05,1,1.05]+[0,.14,0],p*[1.05,1,1.05]+[0,.42*h/4+.25,0]],7),.045,6),M))
        for u in np.linspace(-.8,.8,int(max(5,h*2.4))):ek('altin',don(lev([(u*h-.11,y-.02),(u*h+.11,y-.02),(u*h,y+.30)],.03,'z',h*1.0,bev=0),M))
y=5.1;h=4.2
for i in range(5):
    tb=h*.60;ek(K2 if i else W,kut((0,y+.35,0),(tb*2.05/.62*.62 if 1 else 0,.9,tb*2.05),.03));cati(h,y+.45,tb*.86,.95-.06*i);y+=1.32-.07*i;h*=.70
ek('altin',torna([(.62,0),(.66,.1),(.5,.25),(.42,.5),(.22,.9),(.24,1.0),(.12,1.4),(.05,2.0),(.02,2.6),(1e-4,2.62)],(0,y-.05,0),(0,1,0),24))
pisir('pagoda',R,camur=.05,orm=1024,yer=4,toz=(.12,.10,.05))
