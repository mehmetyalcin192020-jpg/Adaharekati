# HMS Campbeltown'ın çarpmadan önceki sağlam burnu (gemi.py'nin z > 18 kısmının yerine; kendi modelimiz)
from dar import *
R=int(sys.argv[1]) if len(sys.argv)>1 else 1024
G='#.30,.315,.32,.62';G2='#.20,.21,.215,.66';D='#.115,.12,.12,.8'
b=np.array([(17.6,2.63,0,4.45),(19,2.35,0,4.55),(23,1.45,0,4.85),(27,.62,0,5.2),(29.6,.06,0,5.45)]);K=[];gd=lambda z:np.interp(z,b[:,0],b[:,3]);gw=lambda z:np.interp(z,b[:,0],b[:,1])
for z in np.linspace(29.6,17.6,14):
    w,h=gw(z),gd(z);P=[]
    for t in(1,.85,.65,.45,.25,0):y=-2.5+(h+2.5)*t;P.append((w*(.55+.45*t**.6),y,z-(1-t)*max(0,z-16)*.30))
    K.append(np.array(P+[(-x,y,zz) for x,y,zz in P[::-1]]))
halka2(K,G,(0,0),aci=28)
for z in np.arange(18.8,28.6,1.6):ek(D,kut((0,gd(z)+.03,z),(gw(z)*1.86,.05,1.5),.01))
for s in(1,-1):
    q=[(s*gw(z)*.95,gd(z),z) for z in np.arange(18.6,29.4,1.7)]
    for x,y,z in q:ek(G2,boru([(x,y,z),(x,y+1.0,z)],.026,6))
    for h in(.5,1.0):ek(G2,boru([(x,y+h,z) for x,y,z in q],.016,5))
    ek('demir',torna([(.16,-.05),(.24,-.05),(.24,.06),(.16,.06)],(s*1.85,3.5,20.4),(s,0,.35),20));ek('demir',boru([(s*2.05,3.5,20.5),(s*2.08,2.5,20.6)],.07,8));ek('demir',boru(kiv([(s*2.1,2.75,20.0),(s*2.1,2.40,20.6),(s*2.1,2.75,21.2)],9),.08,8))
ek('demir',sil(.3,.5,(0,gd(21)+.3,21),(0,1,0),18,.03));ek(G2,boru([(0,gd(29),29.1),(0,gd(29)+2.2,29.1)],.04,6))
pisir('gemibas',R,camur=.10,orm=512,yer=6,toz=(.08,.075,.06))
