# Horsa planörü: kontrplak gövde, yere sürtünerek inmiş; burnu ezik, bir kanadı kırık (kendi modelimiz)
from dar import *
R=int(sys.argv[1]) if len(sys.argv)>1 else 2048
B='#.060,.062,.036,.7';A='#.018,.019,.020,.75';yg=1.25
b=np.array([(8.6,.10,.15,1.05),(8.4,.60,.65,1.10),(7.6,1.0,1.05,1.25),(6.0,1.15,1.17,yg),(-3,1.15,1.17,yg),(-6,.85,.92,1.5),(-9,.42,.5,1.95),(-11.2,.12,.22,2.25)])[::-1];K=[];rg=np.random.default_rng(2)
for z in np.linspace(8.6,-11.2,44):
    w,h,y=[np.interp(z,b[:,0],b[:,i]) for i in(1,2,3)];e=elips(z,w,h,y,32)
    if z>6.6:e[:,:2]+=(rg.random((32,2))-.5)*.34;e[:,2]+=(rg.random(32)-.5)*.3
    K.append(e)
halka2(K,B,aci=50)
for z in np.linspace(5.6,-8.4,15):w,h,y=[np.interp(z,b[:,0],b[:,i]) for i in(1,2,3)];ek(B,boru([(w*1.005*np.cos(a),y+h*1.005*np.sin(a),z) for a in np.linspace(0,6.283,33)],.022,5))
ek('cam',torna([(.72,-.6),(.86,-.2),(.66,.35),(.3,.62),(1e-4,.7)],(0,1.72,7.1),(0,.35,1),28))
for a in np.linspace(.3,2.84,6):ek(B,boru([(np.cos(a)*.74,1.62+np.sin(a)*.62,6.6),(np.cos(a)*.90,1.72+np.sin(a)*.74,7.0),(np.cos(a)*.66,1.80+np.sin(a)*.55,7.5),(np.cos(a)*.3,1.85+np.sin(a)*.25,7.8)],.026,6))
for s in(1,-1):
    for z in np.linspace(4.2,-4.2,8):ek('cam',torna([(1e-4,.012),(.19,.012),(.20,0)],(s*1.135,1.52,z),(s,.15,0),18));ek(B,torna([(.19,.0),(.19,.02),(.23,.02),(.23,.0)],(s*1.135,1.52,z),(s,.15,0),18))
ek('kara',kut((1.10,1.15,-1.6),(.12,1.35,1.5),.04));ek('ahsap',kut((1.6,.30,-1.6),(1.1,.05,1.3),.01,rz(-.45)))
# kanat: sağ sağlam, sol yarıda kırık ve yere yatmış
kanat([(0,2.42,3.1,3.3),(4,2.52,3.0,3.1),(10,2.85,2.4,2.1),(13.2,3.02,1.95,1.25),(13.5,3.04,1.7,.7)],B,.15,cift=False)
kanat([(0,2.42,3.1,3.3),(-3.6,2.50,3.0,3.1),(-4.4,2.35,2.9,2.9)],B,.15,cift=False);n0=len(L)
kanat([(0,0,0,2.8),(5.6,0,-.5,2.0),(8.6,0,-1,1.2),(8.9,0,-1.2,.7)],B,.15,cift=False)
for p in L[n0:]:p['kop']=[(ry(-.35)@rz(np.pi-.10)@np.diag([1.,1,1]),np.array([-5.3,1.15,2.4]))]
for i in range(9):z=2.7-.32*i;ek('ahsap',kut((-4.6-rg.random()*.5,2.35+rg.random()*.2,z),(.5+rg.random()*.9,.05,.07),.004,rz(rg.uniform(-.5,.2))@ry(rg.uniform(-.4,.4))))
kanat([(.1,2.55,-8.8,2.2),(3.2,2.6,-9.1,1.7),(3.6,2.62,-9.4,1.0)],B,.10);kanat([(0,2.3,-8.2,3.3),(0,4.4,-9.5,2.0),(0,5.0,-10.1,1.0)],B,.09,dik=True)
iki(B,boru([(.8,1.0,.9),(4.2,2.5,1.6)],.06,10));ek(B,torna([(.05,0),(.05,.8)],(0,.1,3),(0,1,0),8));ek('ahsap',kut((0,.06,1.5),(.26,.14,6.5),.03))
for i in range(16):ek('ahsap',kut((rg.uniform(-2.2,2.2),rg.uniform(.03,.12),rg.uniform(7.2,10)),(rg.uniform(.3,1.4),.03,rg.uniform(.06,.35)),.004,ry(rg.uniform(0,3))@rz(rg.uniform(-.1,.1))))
W=(.60,.58,.52);k=np.ones((32,32));DK=[]
for z in(-4.9,-3.9):DK+=[dict(im=np.ones((160,32)),c=(s*1.05,1.45,z),u=(0,0,-s),n=(s,0,0),b=.25,r=W) for s in(1,-1)]+[dict(im=np.ones((32,64)),c=(0,2.4,z),u=(1,0,0),v=(0,0,-1),n=(0,1,0),b=.5,r=W)]
for x in(4.9,6.2):DK+=[dict(im=np.ones((256,32)),c=(x,2.7,1.2),u=(1,0,0),v=(0,0,-1),n=(0,1,0),b=.30,r=W)]
DK+=[dict(im=yaz2('LH 294'),c=(s*.6,1.9,-6.9),u=(0,0,-s),n=(s,0,0),b=1.0,r=W) for s in(1,-1)]
pisir('horsa',R,dekal=DK,camur=.35,orm=1024,yer=3)
