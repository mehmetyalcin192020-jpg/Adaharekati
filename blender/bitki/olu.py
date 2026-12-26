# kurumuş çam: baştan modellendi; kabuk Poly Haven pine_bark (CC0), ağarmış gri ton
from ot_ortak import *
from PIL import Image
rg=np.random.default_rng(11);q=S+'dl/pht4/pine_bark_'
a=np.asarray(Image.open(q+'Diffuse.jpg').convert('RGB').resize((2048,2048),Image.LANCZOS))/255.;y=lin(a);l=y.mean(-1,keepdims=True);y=(l+(y-l)*.45);y=y*(.115/y.mean())*np.array([1.04,1.,.93]);yazd(srgb(np.clip(y,0,1)),'olu_cam_renk',86)
yazd(np.asarray(Image.open(q+'nor_gl.jpg').convert('RGB').resize((2048,2048),Image.LANCZOS))/255.,'olu_cam_normal',86);yazd(np.asarray(Image.open(q+'arm.jpg').convert('RGB'))/255.*[1,1,0],'olu_cam_orm',82,s=1024)
PP=[];FF=[];UU=[];NN=[];CC=[];n=0
def dal(yol,r,yan,ton=1.,govde=False):
    """yol: k x 3 orta çizgi, r: k yarıçap -> sivri uçlu boru"""
    global n
    yol=np.asarray(yol,float);k=len(yol);T=n1(np.gradient(yol,axis=0));b=np.cross(T[0],[0,0,1.] if abs(T[0][2])<.8 else [1.,0,0]);b/=np.linalg.norm(b);u=np.linspace(0,1,yan+1);boy=np.r_[0,np.cumsum(np.linalg.norm(np.diff(yol,axis=0),axis=1))];tur=max(1,round(2*np.pi*r[0]/.62)) if govde else 1;u0=rg.uniform();v0=rg.uniform()
    ol=1/.62 if govde else 1/.8;V=[]
    for i in range(k):
        b=b-T[i]*(b@T[i]);b/=np.linalg.norm(b);c=np.cross(T[i],b);w=u[:,None]*2*np.pi;yar=r[i]
        if govde:yar=r[i]*(1+.05*np.sin(w*3+yol[i][1]*1.3)+.035*np.sin(w*5-yol[i][1]*2.1))*(1+.55*np.exp(-yol[i][1]*3.2)*(1+.5*np.sin(w*4+.6)))
        d=np.cos(w)*b+np.sin(w)*c;V.append((yol[i]+d*yar,d,np.c_[u*(tur if govde else max(.12,2*np.pi*r[0]/.8))+u0,np.full(yan+1,boy[i]*ol+v0)]))
    f=[]
    for i in range(k-1):
        for j in range(yan):A=n+i*(yan+1)+j;f+=[(A,A+1,A+yan+2),(A,A+yan+2,A+yan+1)]
    PP.append(np.concatenate([v[0] for v in V]));NN.append(np.concatenate([v[1] for v in V]));UU.append(np.concatenate([v[2] for v in V]));CC.append(np.full(k*(yan+1),ton));FF.append(np.array(f));n+=k*(yan+1)
def cizgi(p,d,boy,k,egri,sark):
    """dallanan doğal çizgi: her adımda küçük sapma, uçta sarkma/kalkma"""
    p=np.array(p,float);d=n1(np.array(d,float)[None])[0];L=[p.copy()];w=rg.normal(0,egri,3)
    for i in range(k):w=w*.6+rg.normal(0,egri,3);d=n1((d+w+np.array([0,sark*(1 if i<k*.6 else -1.4),0]))[None])[0];p=p+d*boy/k;L.append(p.copy())
    return np.array(L)
H=8.;h=np.linspace(0,1,44)**1.12;ey=np.c_[.16*np.sin(h*4.2)*h+.10*h,h*H,.12*np.sin(h*3.1+1)*h];ey[0,1]=-.12;rt=.165*(1-h)**.82+.016;rt[-1]=.004;dal(ey,rt,18,1.,True)
for t in(-.0,):  # kök çıkıntıları
    for a in np.arange(5)*1.257+.3:dal(np.array([[np.cos(a)*x,y_,np.sin(a)*x] for x,y_ in((.06,.34),(.16,.13),(.27,.02),(.42,-.08))]),np.array([.075,.075,.055,.02]),7,.95)
son=0.;y0=1.5
while y0<7.7:
    s=y0/H;kac=rg.integers(2,5);a0=rg.uniform(0,6.28)
    for i in range(kac):
        a=a0+i*6.28/kac+rg.normal(0,.35);yy=y0+rg.uniform(-.09,.09);c=np.array([np.interp(yy,ey[:,1],ey[:,k]) for k in range(3)]);rg_=np.interp(yy,ey[:,1],rt);boy=(1.95*(1-s)**.75+.22)*rg.uniform(.65,1.12);kirik=rg.uniform()<(.75 if s<.36 else .22);boy*=rg.uniform(.10,.42) if kirik else 1
        yuk=.10+.55*s;d=np.array([np.cos(a),yuk-.18*(s<.5),np.sin(a)]);r0=min(rg_*.52,.012+.021*boy+.012*(1-s));k=max(4,int(boy*8));L=cizgi(c+d*rg_*.35,d,boy,k,.055,-.045);rr=r0*(1-np.linspace(0,1,k+1))**.7+.0032
        if kirik:rr=r0*(1-.45*np.linspace(0,1,k+1));rr[-1]=r0*.12
        dal(L,rr,7 if r0>.018 else 6,rg.uniform(.9,1.15))
        if kirik and boy<.45:continue
        for j in range(int(boy*8)):
            t=rg.uniform(.22,.97);m=t*k;i0=int(m);p=L[i0]+(L[min(i0+1,k)]-L[i0])*(m-i0);yon=n1((L[min(i0+1,k)]-L[i0])[None])[0];sag=np.cross(yon,[0,1,0]);sg=rg.choice([-1,1]);bb=boy*rg.uniform(.16,.40)*(1.15-t*.6);d2=yon*.75+sag*sg*.8+np.array([0,rg.normal(.03,.16),0]);k2=5;L2=cizgi(p,d2,bb,k2,.09,-.05);r2=max(.0045,min(rr[i0]*.55,.004+.010*bb));dal(L2,r2*(1-np.linspace(0,1,k2+1)*.72),4,rg.uniform(.85,1.2))
            for z in range(int(bb*13)):
                t2=rg.uniform(.25,1.);e=int(min(t2*k2,k2-1));p2=L2[e]+(L2[e+1]-L2[e])*rg.uniform();y2=n1((L2[e+1]-L2[e])[None])[0];s2=np.cross(y2,[0,1,0])*rg.choice([-1,1]);L3=cizgi(p2,y2*.7+s2*.7+rg.normal(0,.22,3),rg.uniform(.07,.20),2,.12,-.03);dal(L3,np.array([.0036,.0028,.0012]),3,rg.uniform(.8,1.15))
    y0+=rg.uniform(.20,.40)*(1.15-.4*s)
P,N,U,F,C=map(np.concatenate,(PP,NN,UU,FF,CC));N=n1(N);nf=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);F=np.where(((nf*N[F[:,0]]).sum(1)<0)[:,None],F[:,::-1],F)
bv=BVHTree.FromPolygons(P.tolist(),F.tolist());ao=ornekle(bv,P,N,.5,12,6000);C=C*(.45+.6*ao)*(1-.35*np.exp(-np.maximum(P[:,1],0)*3));U[:,1]-=np.floor(U[:,1].min());U[:,0]-=np.floor(U[:,0].min())
g=gltf.G();mt=g.mat('olu_cam','olu_cam_renk.webp','olu_cam_normal.webp','olu_cam_orm.webp');g.node('olu_cam',[g.prim(P,N,U,F,mt,C=np.repeat(np.clip(C,0,1)[:,None],3,1))]);print('üçgen',len(F),'köşe',len(P),P.min(0),P.max(0));g.save('olu_cam')
