# kumas.py tip : gövdeden gömlek ve pantolon biçer, bol keser ve bedene düşürür -> tip-kumas.npz
import bpy,sys,numpy as np,time
from govde import *;from mathutils import Vector
tip=sys.argv[1];HANGI=sys.argv[2];SV=int(sys.argv[3]);KARE=int(sys.argv[4]);g=govde(tip);P=g['P'];W=g['W'];t0=time.time()
AY={'rusher':dict(bol=.016,uz=.085,kol=.40,paca=-.60),'gunner':dict(bol=.018,uz=.10,kol=1,paca=-.60),'heavy':dict(bol=.024,uz=.10,kol=1,paca=-.60),'boss':dict(bol=.013,uz=.075,kol=1,paca=-.60)}[tip]
BF=[(f,t) for f,t,q in zip(g['F'],g['FT'],g['G']) if q=='body'];B=lambda p:(p[0],-p[2],p[1])
sc=bpy.context.scene;bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def mesh(n,V,F,U=None):
    m=bpy.data.meshes.new(n);m.from_pydata([B(v) for v in V],[],F);m.update();o=bpy.data.objects.new(n,m);sc.collection.objects.link(o)
    if U is not None:
        l=m.uv_layers.new(name='uv');l.data.foreach_set('uv',np.array([u for f in U for u in f]).reshape(-1))
    for p in m.polygons:p.use_smooth=True
    return o
hand=W[:,[IX['handL'],IX['handR']]].sum(1);arm=W[:,[IX[b+k] for k in'LR' for b in('ua','fa','hand')]].sum(1);leg=W[:,[IX[b+k] for k in'LR' for b in('th','sh','ft','toe')]].sum(1)
# kol boyunca konum 0..1 (dirsek .5, bilek 1)
def boyunca(a,b,c):
    A,Bb,C=[g['H'][IX[n]] for n in(a,b,c)];d1=Bb-A;d2=C-Bb;s=((P-A)@d1)/(d1@d1);u=((P-Bb)@d2)/(d2@d2);return np.where(s<1,s*.5,.5+np.maximum(u,0)*.5)
al=np.where(P[:,0]>0,boyunca('uaL','faL','handL'),boyunca('uaR','faR','handR'))
kolson={1:.965}.get(AY['kol'],None) or .44 if AY['kol']!=1 else .965
neck=.655+.0*P[:,2]-.045*ss_(P[:,2]) if False else None
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
yaka=.668-.055*ss(.0,.09,P[:,2]) # boyun çizgisi önde alçak
def biç(sel,ad):
    F=[(f,t) for f,t in BF if all(sel[v] for v in f)];ids=np.unique([v for f,_ in F for v in f]);mp=-np.ones(len(P),int);mp[ids]=np.arange(len(ids));o=mesh(ad,P[ids],[[int(mp[v]) for v in f] for f,_ in F],[[g['VT'][u] for u in t] for _,t in F])
    for n,i in IX.items():
        vg=o.vertex_groups.new(name=n)
        for v,w in zip(range(len(ids)),W[ids,i]):
            if w>1e-3:vg.add([v],float(w),'REPLACE')
    return o,ids
def apply(o,m):bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=m.name)
def yumusat(o,it,f=.5):
    """dikişli kenarı koruyan Laplace: kas ayrıntısı kumaşta görünmesin"""
    m=o.data;n=len(m.vertices);co=np.empty(n*3);m.vertices.foreach_get('co',co);co=co.reshape(-1,3);e=np.empty(len(m.edges)*2,int);m.edges.foreach_get('vertices',e);e=e.reshape(-1,2);cnt=np.bincount(e.ravel(),minlength=n)[:,None]
    import collections;c=collections.Counter(k for p in m.polygons for k in p.edge_keys);bd=np.zeros(n,bool)
    for k,v in c.items():
        if v==1:bd[list(k)]=True
    for _ in range(it):
        s=np.zeros_like(co);np.add.at(s,e[:,0],co[e[:,1]]);np.add.at(s,e[:,1],co[e[:,0]]);co=np.where(bd[:,None],co,co*(1-f)+f*s/cnt)
    m.vertices.foreach_set('co',co.ravel());m.update();return bd
def sim(sel,ad,pin,bol,kare=None):
    kare=KARE;o,ids=biç(sel,ad);bpy.context.view_layer.objects.active=o
    yumusat(o,14);m=o.modifiers.new('s','SUBSURF');m.levels=SV;apply(o,m);bd=yumusat(o,6)
    n=len(o.data.vertices);co=np.empty(n*3);o.data.vertices.foreach_get('co',co);co=co.reshape(-1,3);nr=np.empty(n*3);o.data.vertices.foreach_get('normal',nr);nr=nr.reshape(-1,3);p=np.stack([co[:,0],co[:,2],-co[:,1]],1)
    co+=nr*bol(p)[:,None];o.data.vertices.foreach_set('co',co.ravel());o.data.update()
    pg=o.vertex_groups.new(name='pin');w=pin(p,bd)
    for i in np.where(w>.01)[0]:pg.add([int(i)],float(w[i]),'REPLACE')
    c=o.modifiers.new('c','CLOTH');s=c.settings;s.quality=5;s.mass=.25;s.air_damping=1.5;s.tension_stiffness=18;s.compression_stiffness=18;s.shear_stiffness=6;s.bending_stiffness=.9;s.effector_weights.gravity=.32;s.tension_damping=8;s.compression_damping=8;s.shear_damping=8;s.vertex_group_mass='pin';s.pin_stiffness=1.5;s.shrink_min=0;s.keyframe_insert('shrink_min',frame=1);s.shrink_min=-AY['uz'];s.keyframe_insert('shrink_min',frame=int(kare*.55))
    c.collision_settings.distance_min=.004;c.collision_settings.collision_quality=2;c.collision_settings.use_self_collision=False;c.point_cache.frame_start=1;c.point_cache.frame_end=kare
    sc.frame_end=kare
    for f in range(1,kare+1):sc.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg);me=e.to_mesh();q=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',q);q=q.reshape(-1,3)
    F=np.array([p_.vertices[:] for p_ in me.polygons]);U=np.empty(len(me.loops)*2);me.uv_layers[0].data.foreach_get('uv',U);U=U.reshape(-1,4,2);WW=np.zeros((n,21));gi={v.index:IX[v.name] for v in o.vertex_groups if v.name in IX}
    for v in o.data.vertices:
        for a in v.groups:
            if a.group in gi:WW[v.index,gi[a.group]]=a.weight
    print(ad,n,'kayma',np.abs(q-co).max().round(3),round(time.time()-t0),'sn');o.modifiers.remove(o.modifiers['c']);bpy.data.objects.remove(o)
    return dict(P=np.stack([q[:,0],q[:,2],-q[:,1]],1),F=F,U=U,W=WW/WW.sum(1,keepdims=True),P0=p)
bodyF=[f for f,_ in BF];bo=mesh('beden',P,bodyF);Q0=np.array([v.co[:] for v in bo.data.vertices]);yumusat(bo,14);Q1=np.array([v.co[:] for v in bo.data.vertices]);k_=(ss(.0,.06,P[:,1])*ss(.58,.52,P[:,1])*(arm<.5))[:,None];bo.data.vertices.foreach_set('co',(Q0*(1-k_)+Q1*k_).ravel());bo.data.update();bo.modifiers.new('k','COLLISION');bo.collision.thickness_outer=.003;bo.collision.cloth_friction=12
yu=AY['bol']
g_kol=al<(kolson if AY['kol']==1 else .47)
S=(P[:,1]>.045)&(P[:,1]<yaka)&((arm<.35)|g_kol)&(hand<.5)&(leg<.93)|((arm>=.35)&g_kol&(hand<.5))
def al3(p):
    r=np.zeros(len(p))
    for s,a,b,c in((1,'uaL','faL','handL'),(-1,'uaR','faR','handR')):
        A,Bb,C=[g['H'][IX[n]] for n in(a,b,c)];d1=Bb-A;d2=C-Bb;x=((p-A)@d1)/(d1@d1);u=((p-Bb)@d2)/(d2@d2);r=np.where(p[:,0]*s>0,np.where(x<1,x*.5,.5+np.maximum(u,0)*.5),r)
    return r
isA=lambda p:np.abs(p[:,0])>np.interp(p[:,1],[.05,.45,.55],[.26,.235,.23])
bolS=lambda p:yu*(.75+.6*ss(.40,.05,p[:,1]))*np.where(isA(p),1.35,1)
def pinS(p,bd):
    w=np.zeros(len(p));w=np.maximum(w,ss(.60,.655,p[:,1]));w=np.maximum(w,ss(.10,.05,p[:,1])*~isA(p));a=al3(p);u=kolson if AY['kol']==1 else .47;w=np.maximum(w,ss(u-.035,u-.012,a)*isA(p));w=np.maximum(w,bd*1.);w=np.maximum(w,.12*ss(.52,.58,p[:,1])*(np.abs(p[:,0])<.2));return w
T=(P[:,1]<.15)&(P[:,1]>AY['paca']-.02)&(arm<.3)
bolT=lambda p:yu*(1.0+.55*ss(.0,-.2,p[:,1])+.35*ss(-.35,-.5,p[:,1]))*np.where((np.abs(p[:,0])<.05)&(p[:,1]<.03),.35,1)
def pinT(p,bd):return np.maximum(np.maximum(ss(.07,.115,p[:,1]),ss(AY['paca']+.035,AY['paca']+.01,p[:,1])),bd*1.)
r={}
for ad,a in[x for x in(('gomlek',(S,'gomlek',pinS,bolS)),('pantolon',(T,'pantolon',pinT,bolT))) if x[0]==HANGI]:
    for k,v in sim(*a).items():r[ad+'_'+k]=v
np.savez(f'{tip}-{HANGI}.npz',**r)
