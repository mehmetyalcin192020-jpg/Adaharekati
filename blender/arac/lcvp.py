# LCVP çıkarma botu: kontrplak gövde, inmiş çelik rampa, makine sandığı, dümen yeri (kendi modelimiz). Sıfır: su kesimi altındaki taban
from dar import *
R=int(sys.argv[1]) if len(sys.argv)>1 else 2048
G='#.105,.118,.122,.66';G2='#.075,.085,.09,.7';H=1.62
# gövde: yan duvarlar kesitten; önde dar, altta eğim
Z=[(-4.9,1.38,.10,.0),(-4.2,1.52,.03,.0),(-2,1.60,.0,.0),(1,1.60,.0,.0),(3.0,1.56,.05,.05),(4.2,1.42,.24,.12),(5.0,1.26,.52,.20)]
for s in(1,-1):
    o=[];i=[]
    for z,w,y,h in Z:o.append([(s*(w-.42),y,z),(s*w,y+.36,z),(s*(w+.05),H+h,z),(s*(w-.05),H+h,z),(s*(w-.09),y+.40,z),(s*(w-.45),y+.08,z)])
    halka2(o,G,aci=30)
    b=[[(s*(w+.12),H+h+.05,z),(s*(w+.12),H+h-.09,z),(s*(w-.12),H+h-.09,z),(s*(w-.12),H+h+.05,z)] for z,w,y,h in Z];halka2(b,'ahsap',aci=30) # küpeşte
    ek(G2,serit([(z,H+h-.42) for z,w,y,h in Z][::-1],[(s*1.60,.0),(s*1.68,0),(s*1.68,.10),(s*1.60,.10)]) if 0 else boru([(s*(w+.045),H+h-.55,z) for z,w,y,h in Z],.045,8))
    for z in np.linspace(-3.8,3.2,9):ek('ahsap',kut((s*1.47,1.02,z),(.07,1.0,.09),.012))
    for z in(-3.0,0,2.6):ek('demir',boru(kiv([(s*1.70,H+.05,z-.2),(s*1.73,H-.18,z),(s*1.70,H+.05,z+.2)],9),.014,6))
    for z in(-2.6,-.6,1.4):ek('lastik',don(torna([(.16,-.06),(.27,-.07),(.30,0),(.27,.07),(.16,.06)],(0,0,0),(1,0,0),22),I3,(s*1.72,H-.55,z)))
halka2([[(-w+.42,y,z),(w-.42,y,z),(w-.45,y+.09,z),(-w+.45,y+.09,z)] for z,w,y,h in Z],G,aci=30)
for i,x in enumerate(np.linspace(-1.05,1.05,9)):ek('ahsap',kut((x,.20,.7),(.24,.035,7.4),.006))
ek(G,lev([(-1.38,.12),(1.38,.12),(1.46,H),(-1.46,H)],.10,'z',-4.9,bev=.01));ek(G,kut((0,1.42,-4.35),(2.9,.05,1.05),.01))
# makine sandığı ve dümen yeri
ek(G,kut((0,.78,-2.7),(1.10,1.16,2.0),.03));ek(G2,kut((0,1.38,-2.7),(1.16,.05,2.06),.012));
for z in(-3.3,-2.7,-2.1):ek(G2,kut((0,1.42,z),(.8,.04,.12),.01))
ek(G,kut((-1.02,1.35,-3.35),(.60,.50,.35),.03));an=np.linspace(0,2*np.pi,25);ek('kara',boru([(-1.02+.21*np.cos(a),1.72+.21*np.sin(a)*.8,-3.50-.16*np.sin(a)) for a in an],.014,8));ek('kara',boru([(-1.02,1.52,-3.35),(-1.02,1.72,-3.50)],.02,8))
for s in(1,-1): # arka makineli halkaları
    ek('demir',don(torna([(.44,-.03),(.48,-.03),(.48,.03),(.44,.03)],(0,0,0),(0,1,0),32),I3,(s*.80,1.50,-4.35)));p=np.array([s*.80,1.72,-4.0]);ek('demir',sil(.022,.25,p+[0,-.10,0],(0,1,0),10));ek('celik',kut(p+[0,.09,-.05],(.09,.13,.42),.01));ek('celik',torna([(.034,0),(.034,.40),(.016,.41),(.016,.70),(1e-4,.70)],p+[0,.11,.16],(0,.08,1),14));ek('boya2',kut(p+[s*.13,.07,0],(.10,.18,.26),.01))
# rampa: inmiş, ızgaralı çelik levha
a=.40;Rr=rx(a);p0=np.array([0,.62,5.02]);g=lambda x,y,z:p0+Rr@np.array([x,y,z])
ek(G2,kut(g(0,0,1.05),(2.42,.05,2.2),.01,Rr))
for z in np.linspace(.12,1.98,11):ek(G2,kut(g(0,.04,z),(2.30,.035,.05),.008,Rr))
for x in np.linspace(-1.1,1.1,5):ek(G,kut(g(x,-.05,1.05),(.06,.07,2.1),.008,Rr))
for s in(1,-1):ek('demir',boru([(s*1.24,1.70,4.9),tuple(g(s*1.18,.03,2.0))],.012,6));ek(G2,kut(g(s*1.17,.07,1.05),(.05,.12,2.15),.01,Rr));ek(G,kut((s*1.23,1.12,5.0),(.09,1.35,.13),.015))
# yük: bidon, sandık, halat, can yeleği
bidonlar([(.95,.24,-1.3),(.95,.24,-.9)],'boya2');ek('ahsap',kut((-1.0,.44,-1.1),(.62,.42,.9),.012));ek('bez',cevir(don(sil(.20,.9,(0,0,0),(0,0,1),20,.07),I3,(-1.05,.42,.3)),lambda q:q-np.array([-1.05,.42,.3])))
ek('ahsap',boru([(.55+.22*np.cos(t)*(1-t*.006),1.45+t*.004,-4.1+.22*np.sin(t)*(1-t*.006)) for t in np.linspace(0,30,110)],.02,6))
n=yaz2('PA 26-14');DK=[dict(im=n,c=(s*1.6,1.12,3.4),u=(0,0,-s),n=(s,0,0),b=.60) for s in(1,-1)]
pisir('lcvp',R,dekal=DK,camur=.25,orm=1024,yer=2.2)
