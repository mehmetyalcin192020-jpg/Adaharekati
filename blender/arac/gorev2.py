# İkinci görev nesneleri atlası, x'te 10 m arayla: 0 bangalor boruları, 1 panzerfaust, 2 Hawkins mayını, 3 evrak çantası ve haritalar, 4 ikmal kabı (CLE),
# 5 pencereye asılan beyaz çarşaf, 6 dikenli tel sarmalı ve kazıkları, 7 termit bombası, 8 ikmal paraşütü (kendi modelimiz)
from dar import *
R=int(sys.argv[1]) if len(sys.argv)>1 else 2048
rng=np.random.RandomState(5)
# 0: üç çelik boru, uçları kapaklı, iki kayışla bağlı (z boyunca 1,5 m)
for x,y in((-.032,.03),(.032,.03),(0,.086)):
    ek('#.17,.19,.12,.45',boru([(x,y,-.75),(x,y,.75)],.027,16));[ek('demir',sil(.0285,.05,(x,y,z),(0,0,1),16)) for z in(-.75,.75)];[ek('altin',sil(.008,.03,(x,y,z*1.0),(0,0,1),10)) for z in(.785,)]
for z in(-.45,.45):ek('bez',torna([(.070,-.02),(.074,-.02),(.074,.02),(.070,.02)],(0,.052,z),(0,0,1),18))
# 1: panzerfaust (z boyunca)
c=10;ek('#.36,.31,.19,.55',boru([(c,.05,-.5),(c,.05,.32)],.022,16));ek('#.36,.31,.19,.55',torna([(.022,0),(.05,.06),(.075,.14),(.075,.24),(.045,.32),(.02,.37),(1e-4,.375)],(c,.05,.32),(0,0,1),28));ek('demir',kut((c,.085,.02),(.016,.05,.12),.004));ek('demir',boru([(c,.078,.28),(c,.15,.30)],.004,6));ek('#.40,.04,.03,.6',torna([(.0225,-.05),(.0235,-.05),(.0235,.05),(.0225,.05)],(c,.05,-.28),(0,0,1),16))
# 2: Hawkins mayını: basık teneke, üst plaka, vida kapağı
c=20;ek('#.16,.17,.09,.5',kut((c,.045,0),(.24,.075,.13),.022));ek('#.13,.14,.075,.5',kut((c,.092,0),(.20,.012,.10),.004));ek('demir',sil(.022,.03,(c+.13,.05,0),(1,0,0),16));[ek('altin',sil(.007,.12,(c+x,.10,0),(0,0,1),8)) for x in(-.05,.05)];ek('#.45,.40,.22,.7',kut((c,.0835,.0655),(.12,.03,.002),.0005))
# 3: deri evrak çantası, haritalar, dosya
c=30;ek('deri',kut((c,.17,0),(.46,.32,.12),.018));ek('deri',kut((c,.235,.066),(.47,.20,.014),.006));[ek('altin',kut((c+x,.15,.076),(.035,.05,.008),.003)) for x in(-.13,.13)];ek('deri',boru(kiv([(c-.09,.33,0),(c-.07,.39,0),(c+.07,.39,0),(c+.09,.33,0)],12),.011,8))
for k,(x,z,a) in enumerate(((c+.36,.02,.2),(c+.43,-.05,-.1))):ek('#.62,.57,.44,.85',don(boru([(0,.035,-.33),(0,.035,.33)],.034,18),ry(a),(x,0,z)))
ek('#.46,.38,.24,.85',don(kut((0,.012,0),(.24,.024,.33),.003),ry(.35),(c-.42,0,.03)));ek('#.72,.68,.58,.9',don(kut((0,.027,.01),(.21,.006,.30),.001),ry(.42),(c-.42,0,.03)))
# 4: paraşütle atılan silindir ikmal kabı, menteşe, kulp, darbe tabanı
c=40;ek('#.17,.20,.12,.6',torna([(1e-4,-.95),(.17,-.95),(.19,-.93),(.19,.88),(.165,.93),(1e-4,.95)],(c,.24,0),(0,0,1),36))
for z in(-.62,-.05,.55):ek('demir',torna([(.189,-.022),(.199,-.022),(.199,.022),(.189,.022)],(c,.24,z),(0,0,1),36));ek('demir',kut((c-.19,.30,z),(.03,.07,.06),.006))
ek('#.42,.42,.40,.5',torna([(1e-4,-.17),(.12,-.17),(.21,-.05),(.21,0),(1e-4,0)],(c,.24,-.95),(0,0,1),30));[tutamak('demir',(c+.13,.375,z),(c+.13,.375,z+.18),(.7,.7,0),.008,.05) for z in(-.38,.18)];ek('#.62,.60,.52,.7',torna([(.1905,-.06),(.193,-.06),(.193,.06),(.1905,.06)],(c,.24,.28),(0,0,1),36))
for s in(-1,1):ek('bez',boru(kiv([(c+s*.05,.24,.95),(c+s*.12,.32,1.15),(c+s*.06,.2,1.35)],10),.012,6))
# 5: yıpranmış beyaz çarşaf (pencereden sarkar, üstü y=2,2)
c=50;n,m=17,17;U,V=np.meshgrid(np.linspace(-.65,.65,n),np.linspace(0,1,m));y=2.2-V*1.5-.05*np.sin(U*7)*V;z=.10*np.sin(U*9+V*2)*(.25+V*.75)+.05*np.sin(V*5+U*3)+.06;G=np.stack([c+U*(1-.06*V),y,z],-1);p=izgara(G,np.stack([U,V*1.5],-1),False);ek('#.74,.73,.69,.92',p);ek('#.70,.69,.65,.92',(p[0]-[0,0,.012],p[1][:,::-1],p[2][:,::-1]));ek('ahsap',boru([(c-.8,2.21,.05),(c+.8,2.21,.05)],.02,10))
# 6: sarmal dikenli tel: x boyunca 3 m, kazıklar
c=60;t=np.linspace(0,2*np.pi*11,11*14);x=np.linspace(-1.55,1.55,len(t))+.05*np.sin(t*.37);r=.46+.03*np.sin(t*.61);ek('demir',boru(np.stack([c+x,.47+r*np.sin(t),r*np.cos(t)*.95],1),.0065,4))
D_=[];
for i in range(0,len(t),3):q=np.array([c+x[i],.47+r[i]*np.sin(t[i]),r[i]*np.cos(t[i])*.95]);D_.append(q)
for a in((1,.3,.4),(-.3,1,-.4)):a=n1(np.array(a));ek('celik',boru([-a*.035,a*.035],.0035,3),kop=[(I3,q) for q in D_])
for x0 in(-1.5,0,1.5):ek('demir',don(boru([(0,-.3,0),(0,1.25,0)],.022,7),rz(rng.uniform(-.1,.1)),(c+x0,0,rng.uniform(-.1,.1))))
for y0 in(.25,.62,1.0):ek('demir',boru(kiv([(c-1.5,y0,0),(c-.75,y0-.05,.02),(c,y0,0),(c+.75,y0-.06,-.02),(c+1.5,y0,0)],16),.006,4))
# 7: termit bombası
c=70;ek('#.30,.31,.29,.45',torna([(1e-4,0),(.031,0),(.033,.004),(.033,.132),(.031,.137),(1e-4,.138)],(c,0,0),(0,1,0),26));ek('#.35,.06,.035,.5',torna([(.0332,.05),(.0338,.05),(.0338,.066),(.0332,.066)],(c,0,0),(0,1,0),26));ek('demir',sil(.011,.04,(c,.155,0),(0,1,0),12));ek('demir',serit([(0,.172),(.026,.165),(.041,.13),(.044,.06)],[(-.007,0),(.007,0),(.007,.0015),(-.007,.0015)]) if 0 else don(kut((.036,.115,0),(.003,.11,.014),.001),I3,(c,0,0)));ek('celik',torna([(.012,-.0012),(.0145,0),(.012,.0012)],(c-.03,.162,0),(0,0,1),18))
# 8: açık ikmal paraşütü: 20 dilim, ipler y=0'da birleşir
c=80;ng,K=20,10;a=np.linspace(0,2*np.pi,ng*2+1);th=np.linspace(.08,1.62,K);G=np.zeros((K,len(a),3));UU=np.zeros((K,len(a),2))
for i,q in enumerate(th):
    rr=3.1*np.sin(min(q,1.571))*(1 if q<1.571 else .985);w=1-.055*(np.arange(len(a))%2)*np.sin(q);G[i,:,0]=c+rr*w*np.cos(a);G[i,:,2]=rr*w*np.sin(a);G[i,:,1]=4.9+2.1*np.cos(q)*(1-.03*(np.arange(len(a))%2));UU[i,:,0]=a*rr*.98+(K-i)*.0;UU[i,:,1]=q*2.7
p=izgara(G,UU,False);ek('#.55,.36,.17,.9',p);ek('#.42,.27,.13,.9',(p[0]-[0,.03,0],p[1][:,::-1],p[2][:,::-1]))
e=[(c+3.05*np.cos(q),4.8,3.05*np.sin(q)) for q in np.linspace(0,2*np.pi,ng+1)[:-1]]
for q in e:ek('#.60,.57,.48,.9',boru([np.array(q),(np.array(q)+[c,0,0])/2+[0,-.12,0],np.array([c,0,0])],.009,3))
for q in L:  # paraşüt, çarşaf ve ince teller atlasta az yer tutar
    x=q['P'][:,0].mean()
    if x>75:q['ol']=.16
    elif x>45 and x<65:q['ol']=.3
    elif 35<x<45:q['ol']=.6
pisir('gorev2',R,camur=.10,orm=1024,yer=3,toz=(.10,.09,.07))
