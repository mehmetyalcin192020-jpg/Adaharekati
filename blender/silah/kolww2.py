# kolww2.py [R] : ikinci dünya savaşı kolları: çıplak el ve ordu renklerinde yün/pamuklu kol -> ws/cik/kollar.gltf.json (yalın kollar_p), kol_renk_<ordu>
import sys;import os;S=os.environ.get('CALISMA','.')+'/';sys.path.insert(0,S+'as');from ortak import *;import pickle,os,time;from PIL import Image;from scipy.ndimage import gaussian_filter as gf
sys.path.insert(1,S+'tools');import gltf;gltf.OUT=S+'ws/cik/';R=int(sys.argv[1]) if len(sys.argv)>1 else 4096;t0=time.time();say=lambda *a:print(*a,round(time.time()-t0),'sn',flush=True)
L=[dict(p,yan_=s) for s in 'LR' for p in pickle.load(open(S+f'tf/kol{s}.pkl','rb')) if p['mat'] not in('kayis','cirt')];bpy.ops.wm.read_factory_settings(use_empty=True);obs=[]
AG={'eldiven':1.35,'kamu':1.,'kayis':1.2,'cirt':1.3,'orgu':1.,'dugme':1.6}
for i,p in enumerate(L):
    t=p['P'][p['F']];A=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1).sum()/2;u=p['U'];B=np.abs((u[:,1,0]-u[:,0,0])*(u[:,2,1]-u[:,0,1])-(u[:,2,0]-u[:,0,0])*(u[:,1,1]-u[:,0,1])).sum()/2;p['Um']=u*np.sqrt(A/max(B,1e-12));m=bpy.data.meshes.new(str(i));m.from_pydata(p['P'].tolist(),[],p['F'].tolist());o=bpy.data.objects.new(str(i),m);bpy.context.scene.collection.objects.link(o);l=m.uv_layers.new(name='uv');l.data.foreach_set('uv',(p['Um']*AG[p['mat']]).reshape(-1));obs.append(o)
for o in obs:o.select_set(True)
bpy.context.view_layer.objects.active=obs[0];bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.pack_islands(rotate=True,rotate_method='CARDINAL',scale=True,merge_overlap=False,margin_method='FRACTION',margin=.002,shape_method='CONCAVE');bpy.ops.object.mode_set(mode='OBJECT')
for o,p in zip(obs,L):u=np.empty(len(o.data.loops)*2);o.data.uv_layers[0].data.foreach_get('uv',u);p['A']=u.reshape(-1,3,2)
say('paket');tz=np.load(S+'ws/thompson.npz')
AP=np.concatenate([p['P'] for p in L]+[tz['P']]);of=np.cumsum([0]+[len(p['P']) for p in L]+[len(tz['P'])]);bvK=BVHTree.FromPolygons(AP[:of[len(L)]].tolist(),np.concatenate([p['F']+o for p,o in zip(L,of)]).tolist())
for p in L:
    V,Nv,kd,c,sm=egrilik(p['P'],p['F']);n=len(V);k=np.arange(n) if n<6000 else np.random.default_rng(1).choice(n,6000,replace=False);a=golge(bvK,V[k],Nv[k],.05,18,.0012)
    if n>=6000:dd,q=cKDTree(V[k]).query(V,k=4);w=1/(dd+1e-4);a=(a[q]*w).sum(1)/w.sum(1)
    p['ao']=sm(a,2)[kd];p['eg']=sm(c,2)[kd]
say('gölge');UA=np.concatenate([p['A'] for p in L]);fo=np.cumsum([0]+[len(p['F']) for p in L]);idx,bc,_=raster(UA,R);C=np.zeros((R*R,3),'f4');O=np.zeros((R*R,3),'f4');Hh=np.zeros(R*R,'f4');NO=np.zeros((R*R,3),'f4');say('raster')
dik=lambda d,s,ar=.0032:np.exp(-(d/.00045)**2)*ss(-.35,.1,np.sin(s*2*np.pi/ar))
RENK=[(.105,.108,.062)]
CAMO=np.array([[.150,.150,.072],[.052,.072,.030],[.120,.078,.042],[.018,.018,.014]])
def boya():
    for i,p in enumerate(L):
        sel=np.where((idx.ravel()>=fo[i])&(idx.ravel()<fo[i+1]))[0];f=idx.ravel()[sel]-fo[i];b=bc.reshape(-1,3)[sel];I=lambda a:np.einsum('ij,ij...->i...',b,a[p['F'][f]]);pos=I(p['P']).astype('f4');nr=n1(I(p['N']));a=np.clip(I(p['ao']),0,1);eg=I(p['eg']);um=np.einsum('ij,ijk->ik',b,p['Um'][f]);u,v=um.T;mt=p['mat'];tepe=np.clip(eg*6,0,1);cuk=np.clip(-eg*6,0,1);q0=I(p['R']).astype('f4') if 'R' in p else pos;k1=noise(q0,18,2,5);k2=noise(q0,75,3,4);k3=noise(q0,520,4,3);lo,hi=p['Um'].reshape(-1,2).min(0),p['Um'].reshape(-1,2).max(0);h=np.zeros(len(sel));met=0*h;kl=0*h
        if mt=='eldiven':
            J,E=p['J'],p['E'];s=p['side'];f0,n0,yn=p['f0'],p['n0'],p['yan'];nR=n1(I(p['NR']));av=nR@n0;kab=I(p['kab']);ras=(q0-p['wr'])@f0
            # parmaklar: hangi parmak, boyu, yan dikişler
            best=np.full(len(sel),9.);boy=np.zeros(len(sel));enx=np.zeros(len(sel));uc=np.zeros(len(sel));bas=np.zeros(len(sel),bool);hangi=np.zeros(len(sel),int)
            for gi,g in enumerate(('index','middle','ring','pinky','thumb')):
                ks=[J[(f'f_{g}.0{j}.' if g!='thumb' else f'thumb.0{j}.')+s] for j in(1,2,3)]+[E[(f'f_{g}.03.' if g!='thumb' else 'thumb.03.')+s]];top=np.cumsum([0]+[np.linalg.norm(ks[j+1]-ks[j]) for j in range(3)])
                for j in range(3):
                    d=ks[j+1]-ks[j];l=np.linalg.norm(d);d=d/l;r=q0-ks[j];t=np.clip(r@d,0 if j else -.004,l);ds=np.linalg.norm(r-t[:,None]*d,axis=1);m=ds<best;best[m]=ds[m];boy[m]=(top[j]+t)[m];enx[m]=(r@np.cross(d,n0))[m];uc[m]=top[3];hangi[m]=gi
            parm=ss(.0135,.0115,best)*ss(-.001,.006,boy);sirt=ss(.15,-.35,av);avuc=1-sirt;ce=hucre(q0,900,4);dt=ss(.03,.20,ce[:,1]-ce[:,0]);cz=1-np.abs(noise(q0*np.array([1,1,1]),120,7,4)-.5)*5
            c=np.array([.420,.215,.140])*(.86+.22*k1)[:,None]*(.94+.10*dt)[:,None];c=c*(1-avuc[:,None]*.35)+np.array([.50,.265,.185])*avuc[:,None]*.35
            # eklemler: kızarıklık ve enine kırışık; tırnaklar; damarlar
            ek=np.zeros(len(sel));kv_=np.zeros(len(sel))
            for g_i,g in enumerate(('index','middle','ring','pinky','thumb')):
                ks=[J[(f'f_{g}.0{j}.' if g!='thumb' else f'thumb.0{j}.')+s] for j in(1,2,3)]
                for j,kk in enumerate(ks):r_=np.linalg.norm(q0-kk,axis=1);w=np.exp(-(r_/.0105)**2);ek=np.maximum(ek,w);d_=n1((ks[min(j+1,2)]-ks[max(j-1,0)])[None])[0];t_=(q0-kk)@d_;kv_+=w*(np.exp(-((np.abs(((t_+.0012*np.sin(enx*900))/.0022)%1-.5)*.0022*2)/.00055)**2))
            c=c*(1-.35*(ek*sirt)[:,None])+np.array([.43,.15,.10])*.35*(ek*sirt)[:,None];h=.00007*dt-.00016*np.clip(kv_,0,1)*(.45+.55*sirt)-.00010*ss(.6,1,cz);c*=(1-.16*np.clip(kv_,0,1)-.10*ss(.6,1,cz))[:,None]
            dmr=ss(.80,.97,1-np.abs(noise((q0-p['wr'])@np.stack([f0*.35,np.cross(f0,n0),n0*0],1),62,17,2)-.5)*7)*sirt*ss(.02,.035,ras)*ss(.095,.075,ras)*(parm<.3);h+=.00030*dmr;c=c*(1-.10*dmr[:,None])+np.array([.30,.20,.18])*.10*dmr[:,None]
            tb=boy-(uc-.0135);tn=np.sqrt((enx/np.where(hangi==4,.0066,.0053))**4+((tb-.0058)/.0066)**4);tr_=ss(1.06,.96,tn)*ss(-.35,-.60,av);kn=np.exp(-((tn-1.05)/.11)**2)*ss(-.30,-.55,av);ay_=ss(.0030,.0018,tb+(enx/.0053)**2*.0014)*tr_;c=c*(1-tr_[:,None])+(np.array([.50,.285,.22])*(1-ay_[:,None]*.25)+np.array([.60,.45,.38])*ay_[:,None]*.25)*tr_[:,None];h+=.00035*tr_-.00040*kn;c*=(1-.45*kn)[:,None]
            tepk=ss(.55,.75,k2)*.5+cuk*.6;c=c*(1-.30*np.clip(tepk,0,1)[:,None])+np.array([.10,.065,.040])*.30*np.clip(tepk,0,1)[:,None];ro=.52-.22*tr_+.10*k3+.06*avuc
        elif mt=='kamu':
            c=np.broadcast_to(np.array(RENK[0]),(len(sel),3)).copy()*(.80+.28*noise(pos,55,40,4)+.16*noise(pos,1400,41,2))[:,None]
            per=.00125;tw=np.sin((u*.75+v)*2*np.pi/per)*.5+.5;rip=0*u;h=tw*.00010+.00016*rip+.00022*(noise(pos,800,9,2)-.5)+.0009*(noise(pos,120,10,3)-.5);c*=(.86+.18*tw+.10*rip)[:,None]
            if p['ad'].startswith('manset'):kv=np.minimum(v-lo[1],hi[1]-v) if hi[1]-lo[1]<.2 else np.minimum(u-lo[0],hi[0]-u);ds=[(kv-.0145,u+v),(kv-.0185,u+v)]
            else:ds=[(np.abs(u-.071*1.)-.0016,v),(u-.071,v+.3)]
            for d_,s_ in ds:st=dik(d_,s_);ol=np.exp(-(d_/.0013)**2);h+=st*.00042-ol*.00045;c*=(1-.25*ol)[:,None];c=c*(1-.7*st[:,None])+np.array(RENK[0])*1.25*.7*st[:,None]
            asin=ss(.35,.8,tepe+.45*(k2-.35));c=c*(1+.40*asin[:,None])+.012*asin[:,None];ro=.90-.04*k3
        elif mt in('kayis','cirt'):
            c=np.array([.030,.031,.026] if mt=='kayis' else [.016,.016,.016])*np.ones((len(sel),1));wv=np.sin(u*2*np.pi/.0016)*np.sin(v*2*np.pi/.0016);h=.00016*wv;c*=(.8+.35*(wv*.5+.5))[:,None]
            kv=np.minimum(v-lo[1],hi[1]-v);st=dik(kv-.0042,u);h+=st*.0004;c+=st[:,None]*.07
            if mt=='cirt':fz=noise(pos,2600,7,2);h+=.0003*fz;c*=(.6+.8*fz)[:,None]
            ro=.85+0*u
        elif mt=='orgu':rb=np.sin(u*2*np.pi/.0024)*.5+.5;h=.0004*rb;c=np.array([.030,.032,.024])*(.55+.7*rb)[:,None];ro=.92+0*u
        else:c=np.array([.055,.045,.028])*np.ones((len(sel),1));ro=.42+.1*k2;h=.0001*k3
        kir=ss(.50,.78,k1*.7+.3*k2+.25*cuk);c=c*(1-.42*kir[:,None])+np.array([.120,.088,.052])*(.42*.75*kir)[:,None];toz=ss(.45,.8,noise(pos,30,71,4))*.16;c=c*(1-toz[:,None])+np.array([.27,.21,.135])*toz[:,None];c*=(1-.35*cuk)[:,None]*(a**1.15*.72+.28)[:,None]*(.88+.24*k2)[:,None]
        C[sel]=np.clip(c,0,1);O[sel]=np.stack([a*.8+.2,np.clip(ro,.2,1),met],1);Hh[sel]=h;NO[sel]=nr
boya();say('boya');lof=np.cumsum([0]+[len(p['P']) for p in L]);lP=np.concatenate([p['P'] for p in L]);lN=np.concatenate([p['N'] for p in L]);lF=np.concatenate([p['F']+o for p,o in zip(L,lof)]);NM=normal(lP,lF,lN,UA,NO.reshape(R,R,3),Hh.reshape(R,R),R);say('normal')
def kay(a,n,q,s=None):
    im=Image.fromarray(np.clip(a*255+.5,0,255).astype(np.uint8));im=im.resize((s,s),Image.LANCZOS) if s else im;im.save(f'{gltf.OUT}{n}.webp',quality=q,method=4);return os.path.getsize(f'{gltf.OUT}{n}.webp')>>10
say('KB',kay(srgb(C).reshape(R,R,3),'kol_renk_abd',86),kay(NM*.5+.5,'kol_normal',86),kay(O.reshape(R,R,3),'kol_orm',84,R//2))
for ad_,r_ in(('ing',(.150,.112,.058)),('sov',(.185,.150,.078)),('col',(.345,.265,.150))):RENK[0]=r_;boya();say(ad_,kay(srgb(C).reshape(R,R,3),f'kol_renk_{ad_}',86))
def yaz(ad,oran):
    g=gltf.G();ma=g.mat('kol','kol_renk.webp','kol_normal.webp','kol_orm.webp',doubleSided=True)
    for s,nm in(('R','sag'),('L','sol')):
        PP=[];NN=[];FF=[];UU=[];o_=0
        for o,p in zip(obs,L):
            if p['yan_']!=s:continue
            P_,F_,U_,N_=p['P'],p['F'],p['A'],p['N'];r=oran*(.6 if p['mat']=='eldiven' and oran==1 else .4 if p['ad'].startswith('kol') and oran==1 else 1)
            if r<1 and len(F_)>800:
                x=o.copy();x.data=o.data.copy();bpy.context.scene.collection.objects.link(x);bpy.context.view_layer.objects.active=x;m=x.modifiers.new('d','DECIMATE');m.ratio=r;m.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d');me=x.data;me.calc_loop_triangles();P_=np.array([v.co[:] for v in me.vertices]);F_=np.array([t.vertices[:] for t in me.loop_triangles]);lo=np.array([t.loops[:] for t in me.loop_triangles]);u=np.empty(len(me.loops)*2);me.uv_layers[0].data.foreach_get('uv',u);U_=u.reshape(-1,2)[lo];N_=p['N'][cKDTree(p['P']).query(P_)[1]]
            PP.append(P_);NN.append(N_);FF.append(F_+o_);UU.append(U_);o_+=len(P_)
        P_,N_,F_,U_=map(np.concatenate,(PP,NN,FF,UU));t=F_.reshape(-1);f,tr=gltf.weld(t[:,None].astype(float),U_.reshape(-1,2));g.node(nm,[g.prim(P_[t][f],N_[t][f],np.clip(U_.reshape(-1,2)[f],0,1),tr,ma)]);print(nm,len(F_),end=' ')
    g.save(ad)
yaz('kollar',1);yaz('kollar_p',.16);say('bitti')
