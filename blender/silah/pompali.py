# pompali.py : pompalı tüfeğin ağı (tamamı burada Blender ile kurulur) -> tf/pompali.npz
# eksenler oyunla aynı: x sağ, y yukarı, z geri. Kabza ve el kundağı AKM'yi tutan ellerin boşluğuna göre ölçülüdür.
import sys,os;S=os.environ.get('CALISMA','.')+'/';sys.path.insert(0,S+'as')
import bpy,bmesh,numpy as np,time
from math import radians
t0=time.time();say=lambda *a:print(*a,round(time.time()-t0),'sn',flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
CELIK,POLIMER,LASTIK,KOVAN,PIRINC,NAMLU,BOYA,NOKTA=range(8);PAR=[] # (nesne, malzeme, düğüm)
def nesne(P,F,ad='p'):
    m=bpy.data.meshes.new(ad);m.from_pydata([tuple(map(float,p)) for p in P],[],[tuple(int(i) for i in f) for f in F]);m.validate();o=bpy.data.objects.new(ad,m);sc.collection.objects.link(o)
    b=bmesh.new();b.from_mesh(m);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(m);b.free();return o
def mod(o,t,**k):
    bpy.context.view_layer.objects.active=o;m=o.modifiers.new('m',t)
    for a,b in k.items():setattr(m,a,b)
    bpy.ops.object.modifier_apply(modifier='m');return o
def pah(o,w=.0008,seg=2,aci=35):return mod(o,'BEVEL',width=w,segments=seg,limit_method='ANGLE',angle_limit=radians(aci),use_clamp_overlap=True,miter_outer='MITER_ARC')
def cik(o,k,op='DIFFERENCE'):mod(o,'BOOLEAN',object=k,operation=op,solver='EXACT');bpy.data.objects.remove(k);return o
def tasi(o,v):
    for q in o.data.vertices:q.co.x+=v[0];q.co.y+=v[1];q.co.z+=v[2]
    return o
def ekle(o,mat,dug='govde',duz=False):PAR.append((o,mat,dug));return o
def uzat(pts,a,b,eks='x'):
    """çokgeni a..b arasında uzat. eks x: (z,y) çokgeni, z: (x,y), y: (x,z)"""
    n=len(pts);g={'x':lambda p,t:(t,p[1],p[0]),'z':lambda p,t:(p[0],p[1],t),'y':lambda p,t:(p[0],t,p[1])}[eks]
    return nesne([g(p,a) for p in pts]+[g(p,b) for p in pts],[list(range(n))[::-1],list(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)])
def kutu(c,s):return uzat([(c[2]-s[2]/2,c[1]-s[1]/2),(c[2]+s[2]/2,c[1]-s[1]/2),(c[2]+s[2]/2,c[1]+s[1]/2),(c[2]-s[2]/2,c[1]+s[1]/2)],c[0]-s[0]/2,c[0]+s[0]/2)
def torna(pr,c=(0,0),n=48,eks='z',kapak=True,bas=0,son=360):
    """profil [(boy, yarıçap)...] ekseni eks olan döner cisim; c diğer iki eksendeki merkez"""
    tam=son-bas>=360;th=np.radians(np.linspace(bas,son,n+(0 if tam else 1),endpoint=not tam));m=len(th);P=[]
    for t,r in pr:
        for a in th:
            x,y=r*np.cos(a),r*np.sin(a);P.append({'z':(c[0]+x,c[1]+y,t),'x':(t,c[0]+y,c[1]+x),'y':(c[0]+x,t,c[1]+y)}[eks])
    F=[(i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j) for i in range(len(pr)-1) for j in range(m if tam else m-1)]
    if kapak and tam:F+=[list(range(m))[::-1],list(range((len(pr)-1)*m,len(pr)*m))]
    return nesne(P,F)
def oval(z0,z1,y0,y1,r,n=8):
    """köşesi yuvarlak dikdörtgen (z,y)"""
    q=[]
    for cz,cy,a in((z1-r,y1-r,0),(z0+r,y1-r,90),(z0+r,y0+r,180),(z1-r,y0+r,270)):
        for k in range(n+1):t=radians(a+90*k/n);q.append((cz+r*np.cos(t),cy+r*np.sin(t)))
    return q
def halkalar(R):
    """aynı sayıda noktalı halkalardan ağ"""
    m=len(R[0]);P=np.concatenate(R);F=[(i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j) for i in range(len(R)-1) for j in range(m)];return nesne(P,F+[list(range(m))[::-1],list(range((len(R)-1)*m,len(R)*m))])
def super_(a,b,e,n=40):t=np.linspace(0,2*np.pi,n,endpoint=False);c,s=np.cos(t),np.sin(t);return a*np.sign(c)*np.abs(c)**(2/e),b*np.sign(s)*np.abs(s)**(2/e)
NY,MY=.0215,-.0085;ON,ARKA=-.155,.036 # namlu ve şarjör borusu ekseni; gövdenin önü ve arkası
# ---- gövde (receiver): yuvarlak sırtlı çelik blok
def kesit(w,y0,y1,rt,rb,n=9):
    q=[]
    for cx,cy,r,a in((w-rt,y1-rt,rt,0),(-w+rt,y1-rt,rt,90),(-w+rb,y0+rb,rb,180),(w-rb,y0+rb,rb,270)):
        for k in range(n+1):t=radians(a+90*k/n);q.append((cx+r*np.cos(t),cy+r*np.sin(t)))
    return q
g=uzat(kesit(.0158,-.0310,.0405,.0085,.0035),ON,ARKA,'z')
cik(g,uzat([(.012,.060),(.060,.060),(.060,-.004),(.0375,.016),(.030,.030),(.022,.0375)],-.03,.03))                     # arkaya inen sırt
cik(g,uzat(oval(-.125,-.052,.000,.0285,.004),.0095,.03))                                                               # kovan atma penceresi (sağ)
cik(g,uzat([(-.0098,-.142),(.0098,-.142),(.0098,-.066),(-.0098,-.066)],-.05,-.018,'y'))                                # fişek doldurma ağzı (alt)
for y in(-.0125,):                                                                                                     # yan yüzde boydan hafif oluk
    for s in(1,-1):cik(g,uzat(oval(-.148,.026,y-.0042,y+.0042,.004),s*.0151,s*.03))
ekle(pah(g,.0007,2,30),CELIK)
ekle(pah(uzat(oval(-.127,-.050,-.002,.0305,.005),.0088,.0100),.0003,1),CELIK)                                          # pencerenin iç duvarı
b=uzat(oval(-.1235,-.0535,.0015,.0270,.0035),.0092,.0138);cik(b,uzat(oval(-.0705,-.0615,.006,.0225,.002),.0125,.02));cik(b,torna([(.0118,.0035),(.02,.0035)],(.0145,-.108),24,'x'));ekle(pah(b,.0005,2),NAMLU,'surgu')
# pimler, vidalar, emniyet düğmesi
def pim(z,y,r,s=(1,-1),yar=False,h=.0009):
    for k in s:
        o=torna([(k*.0150,r),(k*(.0158+h*.55),r),(k*(.0158+h),r*.82)],(y,z),28,'x')
        if yar:cik(o,kutu((k*(.0158+h),y,z),(.0011,r*2.2,r*.30)))
        ekle(pah(o,.0002,1,50),CELIK)
pim(-.006,-.022,.0030);pim(-.060,-.022,.0030);pim(-.098,-.0235,.0024)
ekle(pah(torna([(-.0185,.0042),(.0185,.0042)],(-.0245,.013),28,'x'),.0006,2),CELIK)
for z in(-.143,-.018):pim(z,.0135,.0036,(1,),True)
# ---- şarjör borusu, namlu, uç başlığı
ekle(pah(torna([(ON+.004,.0128),(-.560,.0128)],(0,MY)),.0004,1),NAMLU)
q=[(-.553,.0128),(-.5545,.0148),(-.5600,.0152)]
for i in range(6):q+=[(-.5615-i*.0042,.0152),(-.5625-i*.0042,.0143),(-.5642-i*.0042,.0143),(-.5652-i*.0042,.0152)]
o=torna(q+[(-.5880,.0150),(-.5920,.0125),(-.5935,.0060)],(0,MY),56);cik(o,torna([(-.60,.0032),(-.590,.0032)],(0,MY),6));ekle(pah(o,.0004,1,40),CELIK)
o=torna([(ON+.006,.0150),(ON-.012,.0150),(ON-.020,.0126),(-.30,.0118),(-.660,.0110),(-.6625,.0104),(-.6625,.0092),(-.640,.0091)],(0,NY),56,kapak=False);ekle(o,NAMLU)
ekle(torna([(-.642,.00915),(-.6421,.0002)],(0,NY),32,kapak=False),LASTIK)                                              # namlunun içi karanlık
# namlu-boru kelepçesi, yanında vidası ve kayış halkası
o=uzat([(x*1.,y) for x,y in [(.0175*np.cos(t),NY+.0165*np.sin(t)) for t in np.radians(np.linspace(0,180,17))]+[(-.0175*np.cos(t)*1.0,MY-.0165*np.sin(t)) for t in np.radians(np.linspace(0,180,17))]],-.531,-.516,'z');ekle(pah(o,.0010,2,30),CELIK)
for z in(-.5235,):
    for k in(1,-1):
        o=torna([(k*.0168,.0040),(k*.0203,.0040),(k*.0212,.0032)],((NY+MY)/2,z),6 if k<0 else 24,'x');ekle(pah(o,.0003,1,40),CELIK)
from numpy import cos,sin,pi
def boru(pts,r,n=10,kapali=False):
    pts=np.array(pts,float);T=np.gradient(pts,axis=0) if not kapali else np.roll(pts,-1,0)-np.roll(pts,1,0);T/=np.linalg.norm(T,axis=1)[:,None];e=np.cross(T[0],[.3,.5,.8]);R=[]
    for p,t in zip(pts,T):e=e-t*(e@t);e/=np.linalg.norm(e);f=np.cross(t,e);a=np.linspace(0,2*pi,n,endpoint=False);R.append(p+r*(cos(a)[:,None]*e+sin(a)[:,None]*f))
    if not kapali:return halkalar(R)
    P=np.concatenate(R);m=len(R);return nesne(P,[(i*n+j,i*n+(j+1)%n,((i+1)%m)*n+(j+1)%n,((i+1)%m)*n+j) for i in range(m) for j in range(n)])
ekle(boru([(.0095*cos(a),MY-.0245+.0100*sin(a),-.5235) for a in np.linspace(0,2*pi,24,endpoint=False)],.0016,8,True),CELIK)
# ---- delikli ısı kalkanı
rk,kal=.0168,.0011;n=60;a0,a1=-12,192;zs=[-.500,-.168];R1=[];th=np.radians(np.linspace(a0,a1,n))
P=[];F=[]
for z in zs:
    for r in(rk,rk-kal):
        for a in th:P.append((r*cos(a),NY+r*sin(a),z))
for j in range(n-1):F+=[(j,j+1,2*n+j+1,2*n+j),(n+j,3*n+j,3*n+j+1,n+j+1),(j,n+j,n+j+1,j+1),(2*n+j,2*n+j+1,3*n+j+1,3*n+j)]
F+=[(0,2*n,3*n,n),(n-1,2*n-1,4*n-1,3*n-1)];k=nesne(P,F)
for i in range(9):
    z=-.482+i*.0345
    for a in(90,38,142):
        q=oval(z,z+.0225,-.0036,.0036,.0035,6);o=uzat(q,rk-.006,rk+.006);t=radians(a)
        for v in o.data.vertices:x,y=v.co.x,v.co.y;v.co.x=x*cos(t)-y*sin(t);v.co.y=NY+x*sin(t)+y*cos(t)
        cik(k,o)
ekle(pah(k,.0003,1,50),BOYA)
for z in(-.492,-.176):                                                                                                 # kalkanın sıkma bilezikleri
    P=[];n2=40;tt=np.radians(np.linspace(-14,194,n2))
    for zz,r in((z-.0042,rk+.0002),(z-.0042,rk+.0012),(z+.0042,rk+.0012),(z+.0042,rk+.0002)):P+=[(r*cos(a),NY+r*sin(a),zz) for a in tt]
    ekle(pah(nesne(P,[(i*n2+j,i*n2+j+1,((i+1)%4)*n2+j+1,((i+1)%4)*n2+j) for i in range(4) for j in range(n2-1)]+[(0,n2,2*n2,3*n2),(n2-1,4*n2-1,3*n2-1,2*n2-1)]),.0003,1,50),CELIK)
# ---- arpacık: rampa, kanatlar, dikme
o=uzat([(-.655,NY+.008),(-.606,NY+.008),(-.606,NY+.0145),(-.628,.0445),(-.650,.0445),(-.655,.040)],-.0048,.0048);ekle(pah(o,.0006,2),CELIK)
for s in(1,-1):o=uzat([(-.651,.043),(-.628,.043),(-.632,.0575),(-.636,.0605),(-.645,.0605),(-.649,.0565)],s*.0048,s*.0033);ekle(pah(o,.0004,2),CELIK)
o=uzat([(-.6425,.0430),(-.6375,.0430),(-.6385,.0566),(-.6415,.0566)],-.0011,.0011);ekle(pah(o,.0002,1),CELIK)
ekle(pah(torna([(-.6385,.00095),(-.6372,.00095)],(0,.0552),16),.0002,1,50),NOKTA)                                              # nişan noktası
# ---- üst ray ve halka gez
P=[(-.0106,.0428),(-.0078,.0400),(.0078,.0400),(.0106,.0428),(.0106,.0440),(.0080,.0466),(-.0080,.0466),(-.0106,.0440)];o=uzat(P,-.148,.010,'z')
for i in range(15):cik(o,kutu((0,.0475,-.1405+i*.0100),(.04,.0062,.0053)))
ekle(pah(o,.0004,1),CELIK)
o=uzat([(-.018,.0462),(.008,.0462),(.008,.0495),(.002,.0510),(-.012,.0510),(-.018,.0495)],-.0118,.0118);ekle(pah(o,.0006,2),CELIK)
t=np.linspace(0,2*pi,40,endpoint=False);YG=.0594
def cember(ri,ro,z0,z1):
    P=[(r*cos(a),YG+r*sin(a),z) for z,r in((z0,ro),(z1,ro),(z1,ri),(z0,ri)) for a in t];m=40;return nesne(P,[(i*m+j,i*m+(j+1)%m,((i+1)%4)*m+(j+1)%m,((i+1)%4)*m+j) for i in range(4) for j in range(m)])
ekle(pah(cember(.0062,.0084,-.0065,-.0020),.0004,2,40),CELIK)
for s in(1,-1):
    o=uzat([(-.014,.0500),(.004,.0500),(.000,.0610),(-.003,.0650),(-.007,.0650),(-.010,.0610)],s*.0118,s*.0098);ekle(pah(o,.0005,2),CELIK)
o=torna([(.0118,.0036),(.0150,.0036),(.0156,.0030)],(.0535,-.005),16,'x');ekle(pah(o,.0003,1,30),CELIK)
# ---- tetik ve korkuluk
yol=[(-.0785,-.030),(-.0790,-.044),(-.0760,-.058),(-.0680,-.0665),(-.054,-.0700),(-.030,-.0700),(-.0135,-.0675),(-.0055,-.060),(-.0025,-.048),(-.001,-.031)]
from scipy.interpolate import splprep,splev
tck,_=splprep(np.array(yol).T,s=0);Z,Y=splev(np.linspace(0,1,40),tck);dz,dy=np.gradient(Z),np.gradient(Y);l=np.hypot(dz,dy);nz,ny=dy/l,-dz/l;h=.0014;R=[]
for z,y,a,b in zip(Z,Y,nz,ny):
    q=[(-.0062,-h),(-.0050,-h*1.25),(.0050,-h*1.25),(.0062,-h),(.0062,h*.6),(.0050,h),(-.0050,h),(-.0062,h*.6)];R.append(np.array([(x,y+b*d,z+a*d) for x,d in q]))
ekle(halkalar(R),POLIMER);ekle(pah(uzat(oval(-.082,.034,-.0355,-.0285,.003),-.0112,.0112),.0010,2,30),POLIMER)
yt=[(-.036,-.030),(-.0335,-.040),(-.0345,-.050),(-.0385,-.0585),(-.0405,-.0615)];tck,_=splprep(np.array(yt).T,s=0);Z,Y=splev(np.linspace(0,1,18),tck);R=[]
for i,(z,y) in enumerate(zip(Z,Y)):w=.0040-.0008*i/17;d=.0030-.0014*i/17;x_,z_=super_(w,d,2.4,16);R.append(np.stack([x_,np.full(16,y),z+z_],1))
ekle(halkalar(R),CELIK)
# ---- dipçik ve tabanca kabzası: tek parça polimer
def ara(x,xs,ys):return np.interp(x,xs,ys)
R=[]
for y in np.linspace(-.022,-.146,34):
    z0=ara(y,[-.146,-.125,-.095,-.070,-.050,-.022],[.0235,.0190,.0085,-.0045,-.0140,-.0140]);z1=ara(y,[-.146,-.125,-.095,-.070,-.050,-.022],[.0800,.0760,.0655,.0420,.0370,.0400]);w=ara(y,[-.146,-.120,-.090,-.060,-.022],[.0165,.0150,.0142,.0135,.0135])
    k=1-.35*np.clip((-.139-y)/.007,0,1)**2;x_,z_=super_(w*k,(z1-z0)/2*k,2.7,48);R.append(np.stack([x_,np.full(48,y)-(z_*-.14),(z0+z1)/2+z_],1))
kb=halkalar(R);R=[]
for z in np.linspace(.024,.300,50):
    ust=ara(z,[.024,.036,.060,.095,.150,.300],[.026,.018,.0045,-.004,-.0055,-.0105]);alt=ara(z,[.024,.060,.095,.140,.200,.300],[-.0335,-.040,-.047,-.053,-.074,-.122]);w=ara(z,[.024,.045,.080,.150,.300],[.0150,.0148,.0150,.0170,.0195]);x_,y_=super_(w,(ust-alt)/2,2.9,48);R.append(np.stack([x_,(ust+alt)/2+y_,np.full(48,z)],1))
dp=halkalar(R)
bpy.ops.object.select_all(action='DESELECT');kb.select_set(True);dp.select_set(True);bpy.context.view_layer.objects.active=dp;bpy.ops.object.join();mod(dp,'REMESH',mode='VOXEL',voxel_size=.0013,adaptivity=0);mod(dp,'SMOOTH',iterations=10,factor=.5)
for s in(1,-1):cik(dp,uzat([(.150,-.0225),(.262,-.0300),(.270,-.0360),(.270,-.0700),(.262,-.0770),(.150,-.0435),(.143,-.037),(.143,-.029)],s*.0135,s*.05)) # yan cep
mod(dp,'DECIMATE',ratio=.22);ekle(dp,POLIMER)
R=[]
for z,k in((.2985,.93),(.3000,1.02),(.3040,1.045),(.3085,1.045),(.3090,.985),(.3105,.985),(.3110,1.045),(.3180,1.03),(.3225,.95),(.3240,.80)):
    ust,alt=-.0105,-.122;x_,y_=super_(.0195*k,(ust-alt)/2*(1+(k-1)*.5),2.9,48);R.append(np.stack([x_,(ust+alt)/2+y_,np.full(48,z)],1))
ekle(pah(halkalar(R),.0004,1,50),LASTIK)
ekle(boru([(0,-.1060+.0100*sin(a),.262+.0130*cos(a)) for a in np.linspace(0,2*pi,24,endpoint=False)],.0018,8,True),CELIK) # kayış halkası
# ---- el kundağı (pompa): enine yivli, borunun üstünde kayar
R=[];n=64;t=np.linspace(0,2*pi,n,endpoint=False);z=-.396;prof=[(-.3960,.84),(-.3945,.93),(-.3915,.97),(-.386,1.)]
z=-.3825
while z<-.252:prof+=[(z,1.),(z+.0014,.915),(z+.0042,.915),(z+.0056,1.)];z+=.0101
prof+=[(-.2445,1.),(-.236,.97),(-.2325,.92),(-.2310,.82)]
for z,k in prof:
    x_,y_=super_(.0172,.0182,2.5,n);kk=np.where(y_>.004,np.maximum(k,.955) if k<.93 and -.39<z<-.24 else k,k);R.append(np.stack([x_*kk,MY-.0008+np.minimum(y_*kk,.0128),np.full(n,z)],1))
ekle(pah(halkalar(R),.0005,2,28),POLIMER,'pompa')
for s in(1,-1):ekle(pah(kutu((s*.01385,MY+.002,-.170),(.0016,.0072,.135)),.0003,1),NAMLU,'pompa')                       # itme çubukları
ekle(pah(torna([(-.2335,.0150),(-.2275,.0150),(-.2265,.0140)],(0,MY),40),.0004,1,40),CELIK,'pompa')
# ---- yan fişeklik: polimer taşıyıcı ve 6 kırmızı fişek (sol yüz)
o=uzat(oval(-.1525,-.0135,-.0135,.0290,.004),-.0190,-.0156);ekle(pah(o,.0006,2,30),POLIMER)
def fisek(c,yon=1,dug='govde',eks='y',L=.0605,r=.0098):
    a,b,cc=c;k=yon;T=lambda pr:torna([((b if eks=='y' else cc)+k*z,q) for z,q in pr],(a,cc) if eks=='y' else (a,b),30,eks)
    ekle(pah(T([(0,r+.0010),(.0014,r+.0011),(.0017,r+.0001),(.0150,r+.0002),(.0153,r-.0001)]),.0002,1,50),PIRINC,dug);ekle(T([(.0150,r-.00005),(L-.004,r-.0001),(L-.0012,r-.0009),(L,r-.0030),(L-.0012,r-.0052),(L-.0022,.0008)]),KOVAN,dug);ekle(T([(-.0002,.0030),(.0004,.0028)]),CELIK,dug)
for i in range(6):
    z=-.1415+i*.0234;fisek((-.0292,-.0205,z),1)
    R=[];rr=.0112
    for y,kk in((-.0030,0),(-.0024,1),(.0104,1),(.0110,0)):
        R.append([( -.0292+(rr+.0010*kk)*cos(a),y,z+(rr+.0010*kk)*sin(a)) for a in np.linspace(0,2*pi,30,endpoint=False)])
    m=30;ic=[[( -.0292+(rr-.0008)*cos(a),y,z+(rr-.0008)*sin(a)) for a in np.linspace(0,2*pi,30,endpoint=False)] for y in(.0110,-.0030)];R+=ic;P=np.concatenate([np.array(q) for q in R]);ekle(nesne(P,[(i_*m+j,i_*m+(j+1)%m,((i_+1)%6)*m+(j+1)%m,((i_+1)%6)*m+j) for i_ in range(6) for j in range(m)]),POLIMER)
for z in(-.147,-.019):o=torna([(-.0186,.0030),(-.0204,.0030),(-.0210,.0024)],(.0245,z),20,'x');cik(o,torna([(-.03,.0014),(-.0200,.0014)],(.0245,z),6,'x'));ekle(pah(o,.0002,1,50),CELIK)
fisek((0,0,.030),-1,'fisek','z')                                                                                       # doldururken eldeki fişek (merkezi sıfırda)
say('parça',len(PAR))
# ---- birleştir, UV
obs=[]
for i,(o,m,d) in enumerate(PAR):
    for a in list(o.data.attributes):
        if a.name in('mat','dug'):o.data.attributes.remove(a)
    a=o.data.attributes.new('mat','INT','FACE');a.data.foreach_set('value',[m]*len(o.data.polygons));a=o.data.attributes.new('dug','INT','FACE');a.data.foreach_set('value',[('govde','pompa','surgu','fisek').index(d)]*len(o.data.polygons));a=o.data.attributes.new('no','INT','FACE');a.data.foreach_set('value',[i]*len(o.data.polygons));obs.append(o)
bpy.ops.object.select_all(action='DESELECT')
for o in obs:o.select_set(True)
bpy.context.view_layer.objects.active=obs[0];bpy.ops.object.join();ob=obs[0];ob.name='pompali'
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.dissolve_degenerate(threshold=1e-6);bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.uv.smart_project(angle_limit=radians(62),island_margin=0,area_weight=.3,scale_to_bounds=False);bpy.ops.uv.average_islands_scale();bpy.ops.uv.pack_islands(rotate=True,rotate_method='ANY',scale=True,margin_method='FRACTION',margin=.0016,shape_method='CONCAVE');bpy.ops.object.mode_set(mode='OBJECT')
me=ob.data;me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.update();bpy.context.view_layer.objects.active=ob;bpy.ops.object.shade_smooth_by_angle(angle=radians(40));mod(ob,'WEIGHTED_NORMAL',keep_sharp=True,weight=60) if ob.modifiers else None
for m in list(ob.modifiers):bpy.ops.object.modifier_apply(modifier=m.name)
me=ob.data;bpy.ops.wm.save_as_mainfile(filepath=S+'tf/pompali.blend')
me.calc_loop_triangles();P=np.array([v.co[:] for v in me.vertices]);F=np.array([t.vertices[:] for t in me.loop_triangles]);L=np.array([t.loops[:] for t in me.loop_triangles]);pi_=np.array([t.polygon_index for t in me.loop_triangles]);u=np.empty(len(me.loops)*2);me.uv_layers[0].data.foreach_get('uv',u);nn=np.array([q.vector[:] for q in me.corner_normals])
g=lambda n:np.array([q.value for q in me.attributes[n].data])[pi_]
np.savez(S+'tf/pompali.npz',P=P,F=F,U=u.reshape(-1,2)[L],N=nn[L],mat=g('mat'),part=g('dug'),no=g('no'));say('üçgen',len(F),P.min(0),P.max(0))
