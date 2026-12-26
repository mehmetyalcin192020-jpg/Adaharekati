# Çinthe: tapınak kapısı bekçisi, oturan aslan heykeli, badanalı kaide (kendi modelimiz). Yüzü +z
from dar import *
R=int(sys.argv[1]) if len(sys.argv)>1 else 2048
W='~.52,.49,.41,.6';W2='~.38,.33,.26,.8';OB=[]
def e(c,s,rot=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=28,ring_count=16,location=c);q=bpy.context.object;q.scale=s;OB.append(q)
Y=1.0
e((0,Y+.75,-.42),(.52,.62,.55));e((0,Y+1.25,-.12),(.50,.62,.46));e((0,Y+1.75,.14),(.52,.50,.44));e((0,Y+2.35,.26),(.46,.42,.44))
e((0,Y+2.28,.62),(.30,.20,.26));e((0,Y+2.06,.56),(.26,.11,.22));e((0,Y+2.62,.44),(.34,.13,.20))
for s in(1,-1):
    e((s*.36,Y+1.0,.42),(.19,.75,.19));e((s*.37,Y+.35,.52),(.20,.45,.20));e((s*.37,Y+.10,.68),(.23,.13,.33));e((s*.50,Y+.48,-.40),(.27,.48,.50));e((s*.55,Y+.12,.02),(.22,.14,.48));e((s*.20,Y+2.50,.64),(.10,.09,.09));e((s*.45,Y+2.62,.18),(.10,.24,.12))
    e((s*.46,Y+1.95,.30),(.16,.36,.24));e((s*.42,Y+1.55,.38),(.16,.30,.20))
for sr,(ya,za) in enumerate(((2.05,.20),(1.75,.34),(1.45,.36))):
    for a in np.linspace(-1.5,1.5,7+sr):e((np.sin(a)*.52,Y+ya-.05*np.cos(a),za+np.cos(a)*.22-.08),(.10,.13,.09))
for a in np.linspace(-1.2,1.2,7):e((np.sin(a)*.46,Y+2.42+np.cos(a)*.38,.10),(.13,.17,.13))
e((0,Y+.9,-.98),(.13,.55,.13));e((0,Y+1.45,-.98),(.17,.28,.17));e((0,Y+3.0,.12),(.15,.30,.15))
bpy.ops.object.select_all(action='DESELECT')
for q in OB:q.select_set(True)
bpy.context.view_layer.objects.active=OB[0];bpy.ops.object.transform_apply(location=True,scale=True);bpy.ops.object.join();o=bpy.context.object
r=o.modifiers.new('r','REMESH');r.mode='VOXEL';r.voxel_size=.030;q=o.modifiers.new('s','SMOOTH');q.iterations=7;q.factor=.6;q=o.modifiers.new('d','DECIMATE');q.ratio=.32
dg=bpy.context.evaluated_depsgraph_get();m=bpy.data.meshes.new_from_object(o.evaluated_get(dg));m.calc_loop_triangles();P=np.array([v.co[:] for v in m.vertices]);F=np.array([t.vertices[:] for t in m.loop_triangles]);print('aslan ag',len(F),P.min(0),P.max(0))
fn=n1(np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]))
# yüzleri altı yöne ayırıp düz izdüşümle aç
d=np.array([[1,0,0],[-1,0,0],[0,0,1],[0,0,-1],[0,1,0],[0,-1,0.]]);v=(fn@d.T).argmax(1);ax=[(2,1),(2,1),(0,1),(0,1),(0,2),(0,2)]
for k in range(6):
    f=F[v==k]
    if len(f):i,j=ax[k];ek(W,(P,f,np.stack([P[f][...,i]*(1),P[f][...,j]],-1)),aci=180)
for s in(1,-1):ek('#.03,.025,.02,.5',sil(.055,.04,(s*.20,Y+2.50,.70),(s*.25,.1,1),14,.02));ek('#.03,.025,.02,.6',sil(.035,.03,(s*.09,Y+2.33,.865),(0,.1,1),10,.01))
for x in np.linspace(-.17,.17,6):ek('#.6,.57,.48,.5',kut((x,Y+2.13,.775-abs(x)*.5),(.045,.08,.04),.01))
ek('altin',torna([(.56,-.03),(.63,-.05),(.65,0),(.61,.05),(.54,.03)],(0,Y+1.30,.02),(0,1,.25),32))
ek(W2,kut((0,.12,0),(2.1,.34,2.5),.05));ek(W,kut((0,.52,0),(1.8,.60,2.2),.04));ek(W2,kut((0,.90,0),(2.0,.20,2.4),.05));ek(W2,kut((0,1.02,0),(1.7,.08,2.1),.03))
pisir('aslan',R,camur=.05,orm=1024,yer=2,toz=(.12,.10,.05))
