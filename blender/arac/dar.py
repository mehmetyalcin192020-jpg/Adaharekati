# İkinci dünya savaşı araçları için ortak parçalar: tekerlek, palet, gövde kesitleri, kanat, işaretler
from arac import *
O3=np.zeros(3)
def ceksil(rs,mt='boya',aci=40):
    """rs: [(r,x)] profil, ekseni x"""
    return torna(rs,(0,0,0),(1,0,0),36)
def teker(yer,r,w,rj=None,mj='boya',dis=0,aln=28):
    """lastik tekerlek. yer: [(x,y,z)], x'in işareti dış yüzü verir"""
    rj=rj or r*.56;h=w/2;k=[(I3 if p[0]>0 else AY,np.array(p,float)) for p in yer]
    ek('lastik',torna([(rj,-h*.8),(rj+.02,-h),(r-.05,-h),(r-.012,-h*.8),(r,-h*.45),(r,h*.45),(r-.012,h*.8),(r-.05,h),(rj+.02,h),(rj,h*.8)],(0,0,0),(1,0,0),aln),k,30)
    ek(mj,torna([(rj+.004,-h*.78),(rj+.012,h*.80),(rj-.012,h*.84),(rj-.03,h*.35),(rj*.62,h*.18),(rj*.55,h*.42),(rj*.30,h*.48),(rj*.28,h*.66),(1e-4,h*.70)],(0,0,0),(1,0,0),aln),k,45)
    if dis:
        q=kut((0,0,0),(w*.46,.020,2*np.pi*r/dis*.5),.004);ek('lastik',don(q,I3,(w*.25,r+.004,0)),[(R_@rx(a),t) for R_,t in k for a in np.arange(dis)*2*np.pi/dis],35);ek('lastik',don(q,I3,(-w*.25,r+.004,0)),[(R_@rx(a+np.pi/dis),t) for R_,t in k for a in np.arange(dis)*2*np.pi/dis],35)
    ek('demir',don(torna([(.013,0),(.013,.012),(1e-4,.013)],(0,0,0),(1,0,0),6,ref=(0,1,.1)),I3,(h*.45,rj*.44,0)),[(R_@rx(a),t) for R_,t in k for a in np.arange(5)*2*np.pi/5])
def kutb(c,s):
    x,y,z=np.array(s)/2;p=bmes([(c[0]+a*x,c[1]+b*y,c[2]+d*z) for a in(-1,1) for b in(-1,1) for d in(-1,1)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]);return p
def palet(daire,XT,w,ad=.15,kal=.045,sark=.035):
    """daire: [(z,y,r)] tekerlek daireleri; bandı dıştan sarar, bakla dizer (iki yana)"""
    from scipy.spatial import ConvexHull;P=np.concatenate([[(z+(r+kal*.6)*np.cos(a),y+(r+kal*.6)*np.sin(a)) for a in np.linspace(0,2*np.pi,49)[:-1]] for z,y,r in daire]);h=ConvexHull(P);Q=P[h.vertices];Q=np.r_[Q,Q[:1]];l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))];n=int(round(l[-1]/ad));u=(np.arange(n)+.5)*l[-1]/n;g=lambda u:np.stack([np.interp(u%l[-1],l,Q[:,i]) for i in(0,1)],1)
    a,b=g(u-ad*.45),g(u+ad*.45);c=(a+b)/2;ym=c[:,1].max();us=c[:,1]>ym-.12;c[:,1]-=us*sark*np.abs(np.sin(c[:,0]*3.1));d=b-a;th=np.arctan2(d[:,1],d[:,0]);orta=np.array([np.mean([q[0] for q in daire]),np.mean([q[1] for q in daire])])
    kp=[]
    for s in(1,-1):
        for i in range(n):
            t=np.array([d[i,0],d[i,1]])/np.linalg.norm(d[i]);nr=np.array([-t[1],t[0]]);nr=nr if nr@(c[i]-orta)>0 else -nr;R_=np.stack([np.array([1.,0,0]),np.array([0,nr[1],nr[0]]),np.array([0,t[1],t[0]])],1);R_[:,0]*=np.sign(np.linalg.det(R_)) ;kp.append((R_,np.array([s*XT,c[i,1],c[i,0]])))
    ek('celik',kutb((0,0,0),(w,kal*.62,ad*.84)) ,kp,35);ek('celik',kutb((0,kal*.42,0),(w*.94,kal*.5,ad*.26)) ,kp,35)
    for x in(-w*.5+.03,w*.5-.03):ek('celik',kutb((x,0,ad*.46),(.055,kal*.8,ad*.30)) ,kp,35)
    ek('celik',kutb((0,-kal*.95,0),(.035,kal*1.5,ad*.42)) ,kp,35)
def halka2(kes,mt,kapat=(1,1),aci=40,U=1.):
    """kes: [n kesit][m nokta](x,y,z): kapalı halkaları gövdeye çevirir"""
    G=np.array(kes,float);m=G.shape[1];G=np.concatenate([G,G[:,:1]],1);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(G,axis=1),axis=2).mean(0))];z=np.r_[0,np.cumsum(np.linalg.norm(np.diff(G.mean(1),axis=0),axis=1))+1e-3];C=G.mean(1)
    ek(mt,cevir(izgara(G,np.stack(np.meshgrid(l,z),-1)),lambda q:q-C[np.argmin(((q[:,None]-C[None])**2).sum(-1),1)]),aci=aci)
    for i,k in((0,kapat[0]),(-1,kapat[1])):
        if k:ek(mt,cevir(izgara(np.stack([G[i],np.repeat(C[i][None],m+1,0)]),(lambda e:np.stack([G[i][:,e],np.repeat(C[i][None,e],m+1,0)]))(np.sort(np.argsort(np.ptp(G[i],0))[1:]))),lambda q:0*q+(C[0]-C[1] if i==0 else C[-1]-C[-2])),aci=aci)
def elips(z,w,h,y=0,n=28,us=2.,x=0):
    """üstel elips kesit"""
    a=np.arange(n)*2*np.pi/n;c,s=np.cos(a),np.sin(a);return np.stack([x+w*np.sign(c)*np.abs(c)**(2/us),y+h*np.sign(s)*np.abs(s)**(2/us),np.full(n,z)],1)
def profil(k,kal=.12,n=10):
    """kanat kesiti: (z: hücum kenarı 0 → firar -1, y)"""
    t=(1-np.cos(np.linspace(0,np.pi,n)))/2;y=5*kal*(.2969*np.sqrt(t)-.126*t-.3516*t**2+.2843*t**3-.1015*t**4);return np.r_[np.stack([-t,y*1.15],1),np.stack([-t,-y*.7],1)[-2:0:-1]]*k
def kanat(ist,mt,kal=.12,dik=False,aci=40,cift=True,**k):
    """ist: [(açıklık x, y, z hücum kenarı, kiriş)]; iki yana aynalanır. dik: düşey stabilize (x yerine yükseklik)"""
    K=[]
    for x,y,z,c in ist:
        q=profil(c,kal(x) if callable(kal) else kal);K.append(np.stack([q[:,1],np.full(len(q),y),z+q[:,0]],1) if dik else np.stack([np.full(len(q),x),y+q[:,1],z+q[:,0]],1))
    G=np.array(K);G=np.concatenate([G,G[:,:1]],1);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(G,axis=1),axis=2).mean(0))];z=np.r_[0,np.cumsum(np.linalg.norm(np.diff(G.mean(1),axis=0),axis=1))];C=G.mean(1)
    p=cevir(izgara(G,np.stack(np.meshgrid(l,z),-1)),lambda q:(lambda j:(q-C[j])*([1,0,.25] if dik else [0,1,.25]))(np.argmin(np.abs(q[:,None,1 if dik else 0]-C[None,:,1 if dik else 0]),1)))
    u=cevir(izgara(np.stack([G[-1],np.repeat(C[-1][None],len(l),0)]),(lambda e:np.stack([G[-1][:,e],np.repeat(C[-1][None,e],len(l),0)]))([0,2] if dik else [1,2])),lambda q:0*q+(C[-1]-C[-2]))
    for q in(p,u):(iki if cift and not dik else ek)(mt,q,aci=aci)
def pervane(c,r,n=3,yon=(0,0,1),mt='#.03,.03,.03',gob='#.05,.055,.05',R=.0):
    c=np.array(c,float);w=r*.062;b=[]
    for t in np.linspace(.08,1,9):
        g=w*(.55+1.1*np.sin(np.pi*min(1,t*.86+.12)));e=.75*(1-t)+.22;b.append([(np.cos(e)*g,t*r,np.sin(e)*g),(0,t*r,.018*(1.3-t)),(-np.cos(e)*g,t*r,-np.sin(e)*g),(0,t*r,-.018*(1.3-t))])
    G=np.array(b);G=np.concatenate([G,G[:,:1]],1);C=G.mean(1);p=cevir(izgara(G,np.stack(np.meshgrid(np.linspace(0,.4,5),np.linspace(0,r,9)),-1)),lambda q:(q-C[np.argmin(np.abs(q[:,None,1]-C[None,:,1]),1)])*[1,0,1]);ek(mt,p,[(rz(R+a),c) for a in np.arange(n)*2*np.pi/n],50);ek(gob,torna([(r*.12,-.10),(r*.12,.0),(r*.10,.10),(r*.05,.19),(1e-4,.21)],c,(0,0,1),24))
def isaret(ne,R=256):
    """dekal maskesi: yildiz, hac (düz kollu), haclik (beyaz çerçeve), daire"""
    from PIL import ImageDraw;im=Image.new('L',(R,R),0);d=ImageDraw.Draw(im);m=R/2;e=R*.48
    if ne=='yildiz':d.polygon([(m+e*(1 if i%2==0 else .382)*np.sin(i*np.pi/5),m-e*(1 if i%2==0 else .382)*np.cos(i*np.pi/5)) for i in range(10)],fill=255)
    elif ne=='daire':d.ellipse((m-e,m-e,m+e,m+e),fill=255)
    else:
        w=R*(.20 if ne=='hac' else .27);w0=R*.20
        d.rectangle((m-w/2,m-e,m+w/2,m+e),fill=255);d.rectangle((m-e,m-w/2,m+e,m+w/2),fill=255)
        if ne=='haclik':d.rectangle((m-w0/2,0,m+w0/2,R),fill=0);d.rectangle((0,m-w0/2,R,m+w0/2),fill=0)
    return np.asarray(im,float)/255
def yaz2(met,R=128):
    from PIL import ImageDraw,ImageFont;f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',int(R*.86));b=f.getbbox(met);im=Image.new('L',(b[2]-b[0]+8,R),0);ImageDraw.Draw(im).text((4-b[0],R/2-(b[1]+b[3])/2),met,font=f,fill=255);return np.asarray(im,float)/255
def bidonlar(yer,mt='boya2',R=I3):
    p=kut((0,.235,0),(.165,.42,.345),.03);k=[(R,np.array(y,float)) for y in yer];ek(mt,p,k);ek(mt,kut((0,.24,0),(.172,.26,.05),.01),k)
    for z in(-.07,0,.07):ek(mt,kut((0,.475,z),(.02,.03,.055),.006),k)
    ek('demir',sil(.028,.05,(0,.465,-.135),(0,1,0),14),k)
