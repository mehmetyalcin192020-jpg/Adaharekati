# alet.py : ikinci dünya savaşı silahlarının ortak kurma araçları (ww2silah.py kullanır)
# eksenler oyunla aynı: x sağ, y yukarı, z geri. Kabza ve el kundağı AKM'yi tutan ellerin boşluğuna göre ölçülüdür.
import sys,os;S=os.environ.get('CALISMA','.')+'/';sys.path.insert(0,S+'as')
import bpy,bmesh,numpy as np,time
from math import radians
t0=time.time();say=lambda *a:print(*a,round(time.time()-t0),'sn',flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
CELIK,AHSAP,KARA,KOVAN,PIRINC,NAMLU,BOYA,GRI=range(8);PAR=[] # (nesne, malzeme, düğüm)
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
from numpy import cos,sin,pi
def boru(pts,r,n=10,kapali=False):
    pts=np.array(pts,float);T=np.gradient(pts,axis=0) if not kapali else np.roll(pts,-1,0)-np.roll(pts,1,0);T/=np.linalg.norm(T,axis=1)[:,None];e=np.cross(T[0],[.3,.5,.8]);R=[]
    for p,t in zip(pts,T):e=e-t*(e@t);e/=np.linalg.norm(e);f=np.cross(t,e);a=np.linspace(0,2*pi,n,endpoint=False);R.append(p+r*(cos(a)[:,None]*e+sin(a)[:,None]*f))
    if not kapali:return halkalar(R)
    P=np.concatenate(R);m=len(R);return nesne(P,[(i*n+j,i*n+(j+1)%n,((i+1)%m)*n+(j+1)%n,((i+1)%m)*n+j) for i in range(m) for j in range(n)])
def kesit(w,y0,y1,rt,rb,n=9):
    q=[]
    for cx,cy,r,a in((w-rt,y1-rt,rt,0),(-w+rt,y1-rt,rt,90),(-w+rb,y0+rb,rb,180),(w-rb,y0+rb,rb,270)):
        for k in range(n+1):t=radians(a+90*k/n);q.append((cx+r*np.cos(t),cy+r*np.sin(t)))
    return q
from scipy.interpolate import PchipInterpolator,splprep,splev
LAS=KARA
def loft(zs,ust,alt,w,e=2.8,n=44,adim=40,mat=AHSAP,dug='govde',ek=True,uc=.0012):
    """boy ekseni z olan yumuşak gövde: üst/alt çizgisi ve yarı genişliği verilir"""
    zs=np.array(zs,float);f=[PchipInterpolator(zs,np.array(q,float)*np.ones(len(zs))) for q in(ust,alt,w)];R=[];zz=np.linspace(zs[0],zs[-1],adim);zz=np.concatenate([[zs[0]],[zs[0]+uc],zz[1:-1],[zs[-1]-uc],[zs[-1]]])
    for i,z in enumerate(zz):
        u,a,g=[float(q(z)) for q in f];k=.90 if i in(0,len(zz)-1) else 1;x,y=super_(g*k,(u-a)/2*(k*.5+.5),e,n);R.append(np.stack([x,(u+a)/2+y,np.full(n,z)],1))
    o=halkalar(R);return ekle(o,mat,dug) if ek else o
def kabza(ys,z0,z1,w,mat=AHSAP,ek=True,e=2.6):
    """dikey ekseni eğik tabanca kabzası (elin boşluğuna oturur)"""
    R=[];ys=np.array(ys,float);yy=np.linspace(ys[0],ys[-1],30);f=[PchipInterpolator(-ys,q) for q in(z0,z1,w)]
    for i,y in enumerate(yy):
        a,b,g=[float(q(-y)) for q in f];k=1-.30*np.clip((ys[-1]+.006-y)/.006,0,1)**2;x,z=super_(g*k,(b-a)/2*k,e,44);R.append(np.stack([x,y+z*.14,(a+b)/2+z],1))
    o=halkalar(R);return ekle(o,mat) if ek else o
YK=[-.022,-.050,-.070,-.095,-.125,-.144];K0=[-.013,-.013,-.0045,.0085,.0190,.0235];K1=[.040,.037,.042,.0655,.076,.080];KW=[.0135,.0138,.0142,.0150,.0158,.0165]
def birles(*o,vox=.0012,yum=8,mat=AHSAP,oran=.22):
    bpy.ops.object.select_all(action='DESELECT');[q.select_set(True) for q in o];bpy.context.view_layer.objects.active=o[0];bpy.ops.object.join();a=o[0];mod(a,'REMESH',mode='VOXEL',voxel_size=vox,adaptivity=0);mod(a,'SMOOTH',iterations=yum,factor=.5);return a
def bitir(a,mat=AHSAP,oran=.2):mod(a,'DECIMATE',ratio=oran);return ekle(a,mat)
def tup(z0,z1,r,y=.018,mat=NAMLU,dug='govde',n=48,p=.0006,x=0):return ekle(pah(torna([(z0,r),(z1,r)],(x,y),n),p,2),mat,dug)
def namlu(pr,y,ic=.0045,mat=NAMLU,n=48):
    """profil arkadan uca; ucu delik"""
    z,r=pr[-1];ekle(torna(pr+[(z,ic+.0008),(z+.0006,ic),(z+.02,ic)],(0,y),n,kapak=False),mat);ekle(torna([(z+.018,ic+.0001),(z+.0179,.0002)],(0,y),24,kapak=False),KARA)
def tetik(z=-.036,yk=-.030,mat=CELIK,gen=.0055,alt=-.0665,on=-.078,ar=-.003,sac=.0013,kor=True):
    if kor:
        yol=[(on,yk),(on-.0005,yk-.013),(on+.004,alt+.008),(on+.012,alt),(on+.028,alt-.002),(ar-.025,alt-.002),(ar-.010,alt),(ar-.002,alt+.009),(ar+.001,yk-.014),(ar+.002,yk)]
        tck,_=splprep(np.array(yol).T,s=0);Z,Y=splev(np.linspace(0,1,44),tck);dz,dy=np.gradient(Z),np.gradient(Y);l=np.hypot(dz,dy);R=[]
        for a,b,nz,ny in zip(Z,Y,dy/l,-dz/l):R.append(np.array([(x,b+ny*d,a+nz*d) for x,d in[(-gen,-sac),(gen,-sac),(gen,sac),(-gen,sac)]]))
        ekle(pah(halkalar(R),.0005,2,50),mat)
    yt=[(z,yk+.002),(z+.0025,yk-.010),(z+.0015,yk-.020),(z-.0025,yk-.0285),(z-.0045,yk-.0315)];tck,_=splprep(np.array(yt).T,s=0);Z,Y=splev(np.linspace(0,1,18),tck);R=[]
    for i,(a,b) in enumerate(zip(Z,Y)):w=.0040-.0008*i/17;d=.0030-.0014*i/17;x_,z_=super_(w,d,2.4,16);R.append(np.stack([x_,np.full(16,b),a+z_],1))
    ekle(halkalar(R),mat)
def vida(x,y,z,r=.003,eks='x',yar=True,mat=CELIK,h=.0007):
    s=np.sign(x) or 1
    if eks=='x':
        o=torna([(x-s*.002,r),(x+s*h*.5,r),(x+s*h,r*.8)],(y,z),24,'x')
        if yar:cik(o,kutu((x+s*h,y,z),(.0010,r*2.3,r*.28)))
    else:
        o=torna([(y-s*.002,r),(y+s*h*.5,r),(y+s*h,r*.8)],(x,z),24,'y')
    ekle(pah(o,.0002,1,50),mat)
def halka_(c,r=.011,k=.0016,duz='x',mat=CELIK):
    a=np.linspace(0,2*pi,24,endpoint=False);ekle(boru([(c[0]+(r*cos(t) if duz=='z' else 0),c[1]+r*sin(t),c[2]+(r*cos(t) if duz=='x' else 0)) for t in a],k,8,True),mat)
def bilezik(z,ust,alt,w,by=.012,k=.0009,e=2.8,mat=CELIK,n=44):
    """kundak bileziği"""
    x,y=super_(w+k,(ust-alt)/2+k,e,n);xi,yi=super_(w-.001,(ust-alt)/2-.001,e,n);c=(ust+alt)/2;R=[np.stack([a,c+b,np.full(n,q)],1) for a,b,q in((x,y,z-by/2),(x,y,z+by/2),(xi,yi,z+by/2),(xi,yi,z-by/2))]
    P=np.concatenate(R);ekle(pah(nesne(P,[(i*n+j,i*n+(j+1)%n,((i+1)%4)*n+(j+1)%n,((i+1)%4)*n+j) for i in range(4) for j in range(n)]),.0004,1,50),mat)
def kutup(z0,z1,y0,y1,w,mat=CELIK,dug='govde',p=.0006,x=0,ek=True):
    o=pah(uzat([(z0,y0),(z1,y0),(z1,y1),(z0,y1)],x-w,x+w),p,2);return ekle(o,mat,dug) if ek else o
def fisekler(liste,dug='fisek',boy=.071,r=.0060,e=.6):
    """tarakta duran tüfek fişekleri: (x,y,z) dip konumu, uç -z yönünde"""
    for x,y,z in liste:
        ekle(torna([(z,r),(z-.0012,r),(z-.0016,r*.86),(z-.0026,r*.98),(z-boy*.62,r*.90),(z-boy*.68,r*.70),(z-boy*.76,r*.70)],(x,y),20,kapak=False),PIRINC,dug);ekle(torna([(z+.0001,r*.98),(z,.0002)],(x,y),20,kapak=False),PIRINC,dug)
        q=[(z-boy*.75,r*.66)]+[(z-boy*(.75+.25*t),r*.66*np.sqrt(max(1-t**2.2,0))+.0001) for t in np.linspace(.1,1,8)];ekle(torna(q,(x,y),20,kapak=False),KOVAN,dug)
def kaydet(ad,DUG):
    obs=[]
    for i,(o,m,d) in enumerate(PAR):
        for a in list(o.data.attributes):
            if a.name in('mat','dug','no'):o.data.attributes.remove(a)
        for n_,v in(('mat',m),('dug',DUG.index(d)),('no',i)):a=o.data.attributes.new(n_,'INT','FACE');a.data.foreach_set('value',[v]*len(o.data.polygons))
        obs.append(o)
    bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in obs];bpy.context.view_layer.objects.active=obs[0];bpy.ops.object.join();ob=obs[0]
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.dissolve_degenerate(threshold=1e-6);bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.uv.smart_project(angle_limit=radians(62),island_margin=0,area_weight=.3,scale_to_bounds=False);bpy.ops.uv.average_islands_scale();bpy.ops.uv.pack_islands(rotate=True,rotate_method='ANY',scale=True,margin_method='FRACTION',margin=.0016,shape_method='CONCAVE');bpy.ops.object.mode_set(mode='OBJECT')
    me=ob.data;me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));bpy.ops.object.shade_smooth_by_angle(angle=radians(40));mod(ob,'WEIGHTED_NORMAL',keep_sharp=True,weight=60) if ob.modifiers else None
    for m in list(ob.modifiers):bpy.ops.object.modifier_apply(modifier=m.name)
    me=ob.data;me.calc_loop_triangles();P=np.array([v.co[:] for v in me.vertices]);F=np.array([t.vertices[:] for t in me.loop_triangles]);L=np.array([t.loops[:] for t in me.loop_triangles]);pi_=np.array([t.polygon_index for t in me.loop_triangles]);u=np.empty(len(me.loops)*2);me.uv_layers[0].data.foreach_get('uv',u);nn=np.array([q.vector[:] for q in me.corner_normals]);g=lambda n:np.array([q.value for q in me.attributes[n].data])[pi_]
    np.savez(S+f'ws/{ad}.npz',P=P,F=F,U=u.reshape(-1,2)[L],N=nn[L],mat=g('mat'),part=g('dug'),no=g('no'),dug=np.array(DUG));say(ad,'üçgen',len(F),P.min(0).round(3),P.max(0).round(3))
