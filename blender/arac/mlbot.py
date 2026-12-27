# Fairmile B motorlu botu: ahşap gövde, kaptan köşkü, yakıt tankları, 20 mm toplar (kendi modelimiz). Sıfır: su çizgisi, pruva +z
from dar import *
R=int(sys.argv[1]) if len(sys.argv)>1 else 1024
G='#.235,.25,.27,.7';G2='#.16,.17,.185,.7';D='#.10,.105,.11,.85'
b=np.array([(-17,2.15,1.25),(-12,2.5,1.3),(-4,2.75,1.45),(4,2.65,1.75),(9,2.15,2.05),(13,1.35,2.35),(15.6,.6,2.55),(17,.08,2.65)]);K=[];gd=lambda z:np.interp(z,b[:,0],b[:,2]);gw=lambda z:np.interp(z,b[:,0],b[:,1])
for z in np.linspace(17,-17,30):
    w,h=gw(z),gd(z);P=[]
    for t in(1,.8,.55,.35,.15,0):y=-1.1+(h+1.1)*t;P.append((w*(.12+.88*min(1,t*1.5)**.7)*(.86+.14*t),y,z-(1-t)*max(0,z-9)*.28))
    K.append(np.array(P+[(-x,y,zz) for x,y,zz in P[::-1]]))
halka2(K,G,(0,1),aci=28)
for z in np.arange(-16.4,14.5,1.2):ek(D,kut((0,gd(z)+.02,z),(gw(z)*1.94,.04,1.15),.008))
for s in(1,-1):
    ek(G2,boru([(s*gw(z),gd(z)+.02,z) for z in np.linspace(-17,16.4,18)],.055,6));q=[(s*gw(z)*.95,gd(z),z) for z in np.arange(-16,15,2.2)]
    for x,y,z in q:ek(G2,boru([(x,y,z),(x,y+.8,z)],.02,5))
    ek(G2,boru([(x,y+.8,z) for x,y,z in q],.012,5))
    for z in(-7,-9.4):ek(G2,sil(.42,2.0,(s*1.65,gd(z)+.5,z),(0,0,1),20,.05))
ek(G,kut((0,gd(3)+.55,2.4),(2.7,1.1,6.4),.06));ek(G,kut((0,gd(3.6)+1.75,3.4),(2.3,1.4,2.7),.08));ek(G2,kut((0,gd(3.6)+2.5,3.3),(2.5,.08,2.95),.02))
for x in(-.75,0,.75):ek('cam',kut((x,gd(3.6)+1.95,4.76),(.56,.5,.04),.01))
for s in(1,-1):ek('cam',kut((s*1.16,gd(3.6)+1.95,3.9),(.04,.5,.8),.01));ek(G2,kut((s*1.2,gd(1)+1.55,1.2),(.06,.95,1.6),.02))
ek(G2,boru([(0,gd(2)+2.4,1.9),(0,gd(2)+7.6,1.5)],.06,8));ek(G2,boru([(-.9,gd(2)+6.0,1.6),(.9,gd(2)+6.0,1.6)],.03,6));[ek('demir',boru([(0,gd(2)+7.4,1.5),(s*2.3,gd(-3),-3)],.01,4)) for s in(1,-1)]
for z,y0,a in((9.2,0,1),(-3.4,.0,-1)):
    y=gd(z);ek(G2,torna([(.8,0),(.8,.9),(.76,.9),(.76,.04),(1e-4,.04)],(0,y,z),(0,1,0),24));ek('demir',boru([(0,y,z),(0,y+1.15,z)],.08,8));ek('celik',torna([(.06,-.6),(.06,.45),(.03,.5),(.028,1.9),(1e-4,1.9)],(0,y+1.25,z),(.1,.28,a),12))
ek(G,kut((0,gd(-12)+.3,-12.6),(1.8,.6,2.6),.05));ek(G2,kut((0,gd(-5)+.28,-6.2),(1.5,.55,1.8),.05))
pisir('mlbot',R,dekal=[dict(im=yaz2('ML 192'),c=(s*2.2,1.15,9),u=(0,0,-s),n=(s,0,0),b=.9) for s in(1,-1)],camur=.12,orm=512,yer=4,toz=(.07,.065,.055))
