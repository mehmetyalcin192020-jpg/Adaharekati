# kol.py : oyuncunun eldivenli elleri ve gerçek kumaş benzetimli kolları -> tf/kol.pkl
import sys;import os;S=os.environ.get('CALISMA','.')+'/';sys.path.insert(0,S+'as');from parca import *;import govde as gv,pickle,time,json,os
from scipy.spatial.transform import Rotation as Ro
t0=time.time();say=lambda *a:print(*a,round(time.time()-t0),'sn',flush=True);SV=2;YAN=sys.argv[1]
V,VT,F,FT,G=gv.base();P0=V.copy()
for k,w in {'macrodetails/caucasian-male-young':1.,'macrodetails/universal-male-young-averagemuscle-averageweight':.5,'macrodetails/universal-male-young-maxmuscle-averageweight':.5}.items():P0+=w*gv.tgt(k,len(V))
P0/=10;D=gv.D;sk=json.load(open(D+'rigs/default.mhskel'));wt=json.load(open(D+'rigs/default_weights.mhw'))['weights'];J={k:P0[v].mean(0) for k,v in sk['joints'].items()};B=sk['bones'];names=[];H=[];E=[];Wt=[]
def kem(ad,bl,h,t):
    w=np.zeros(len(P0))
    for b in bl:a=np.array(wt[b]);w[a[:,0].astype(int)]+=a[:,1]
    names.append(ad);H.append(J[B[h]['head']]);E.append(J[B[t]['tail']]);Wt.append(w)
for s in 'LR':
    q='.'+s;kem('forearm'+q,['lowerarm01'+q,'lowerarm02'+q],'lowerarm01'+q,'lowerarm02'+q);kem('hand'+q,['wrist'+q],'wrist'+q,'wrist'+q);kem('ust'+q,['upperarm01'+q,'upperarm02'+q],'upperarm01'+q,'upperarm02'+q)
    for i,g in enumerate(('index','middle','ring','pinky')):
        kem('palm_'+g+q,[f'metacarpal{i+1}{q}'],f'metacarpal{i+1}{q}',f'metacarpal{i+1}{q}')
        for j in(1,2,3):kem(f'f_{g}.0{j}{q}',[f'finger{i+2}-{j}{q}'],f'finger{i+2}-{j}{q}',f'finger{i+2}-{j}{q}')
    for j in(1,2,3):kem(f'thumb.0{j}{q}',[f'finger1-{j}{q}'],f'finger1-{j}{q}',f'finger1-{j}{q}')
H=np.array(H);E=np.array(E);W=np.array(Wt).T;ix={n:i for i,n in enumerate(names)}
os.chdir(S);sys.path.insert(1,S+'tools')
src=open(S+'tools/hands.py').read();a=src.index('nz=lambda');b=src.index("if __name__=='__main__'");d=dict(P=P0,W=W,T=None,UV=None)
ns=dict(np=np,Ro=Ro,d=d,names=names,ix=ix,H=H,E=E,os=os);
BF=[(f,t) for f,t,q in zip(F,FT,G) if q=='body']
def yuzler(s):
    o=W[:,[i for i,n in enumerate(names) if n.endswith('.'+s) and not n.startswith('ust')]].sum(1)>.5;return [(f,t) for f,t in BF if all(o[v] for v in f)]
fq={s:yuzler(s) for s in 'LR'};d['T']=np.array([[f[i],f[j],f[k]] for s in 'LR' for f,_ in fq[s] for i,j,k in((0,1,2),(0,2,3))]);d['UV']=np.zeros((len(d['T']),3,2))
exec(src[a:b],ns);pose,RIGHT,LEFT=ns['pose'],ns['RIGHT'],ns['LEFT']
tz=np.load(S+'tf/tufek.npz');gun=BVHTree.FromPolygons(tz['P'].tolist(),tz['F'].tolist())
def giren(X,kal=.0016):
    r=0;m=0
    for p in X:
        h=gun.find_nearest(Vector(p),.02)
        if h[0] is not None:
            u=(Vector(p)-h[0])@h[1] if False else (Vector(p)-h[0]).dot(h[1])
            if u<kal and h[3]<.012:r+=1;m=max(m,kal-u)
    return r,m
sonuc=[]
for cf in(LEFT if YAN=='L' else RIGHT,):
    s=cf['side'];n=n1(np.array(cf['n'],float));cf=dict(cf,curl=dict(cf['curl']));cf['wrist']=np.array(cf['wrist'],float)+([0,.002,.003] if s=='R' else [0,0,0]);avuc=W[:,[ix['hand.'+s]]+[ix[f'palm_{g}.{s}'] for g in('index','middle','ring','pinky')]].sum(1)>.7
    # avuç tüfeğe değene kadar yaklaştır / girmesin diye uzaklaştır
    w0=np.array(cf['wrist'],float);en=None
    for k in np.arange(-.02,.03,.002):
        X=pose(**dict(cf,wrist=w0-n*k))[0][avuc];r,m=giren(X)
        if r<=3:en=k;break
    cf['wrist']=w0-n*(en if en is not None else .0);say(s,'avuç kayması',en)
    for g in('index','middle','ring','pinky','thumb'):
        if s=='R' and g=='index':continue
        b0=cf['curl'][g];ac=[0,0,0]
        for j in range(3):
            sel=W[:,ix[f'f_{g}.0{j+1}.{s}' if g!='thumb' else f'thumb.0{j+1}.{s}']]>.55;ust=b0[j]*1.35 if g!='thumb' else b0[j]*1.6
            for f in np.arange(ust,-1,-4.):
                ac[j]=f;X=pose(**dict(cf,curl=dict(cf['curl'],**{g:tuple(ac)+tuple(b0[3:])})))[0][sel];r,m=giren(X)
                if r<=1:break
        cf['curl'][g]=tuple(ac)+tuple(b0[3:]);print(g,[round(q) for q in ac],end=' ')
    X=pose(**cf)[0];say('kavrama')
    # ---- alt bölme: aynı topoloji dinlenme ve duruş hâlinde
    q=fq[s];ids=np.unique([v for f,_ in q for v in f]);mp=-np.ones(len(P0),int);mp[ids]=np.arange(len(ids));ff=[[int(mp[v]) for v in f] for f,_ in q];uv=[VT[u] for _,t in q for u in t]
    def bol(Y,at=None):
        bpy.ops.wm.read_factory_settings(use_empty=True);m=bpy.data.meshes.new('e');m.from_pydata(Y.tolist(),[],ff);l=m.uv_layers.new(name='uv');l.data.foreach_set('uv',np.array(uv).reshape(-1));o=bpy.data.objects.new('e',m);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.objects.active=o;z=o.modifiers.new('s','SUBSURF');z.levels=SV;bpy.ops.object.modifier_apply(modifier='s');m=o.data;m.calc_loop_triangles();A=np.empty(len(m.vertices)*3);m.vertices.foreach_get('co',A);T=np.array([t.vertices[:] for t in m.loop_triangles]);Lo=np.array([t.loops[:] for t in m.loop_triangles]);u=np.empty(len(m.loops)*2);m.uv_layers[0].data.foreach_get('uv',u);return A.reshape(-1,3),T,u.reshape(-1,2)[Lo]
    Xs,T,U=bol(X[ids]);Rs,_,_=bol(P0[ids]);wsm=bol(np.c_[W[ids][:,[ix['forearm.'+s]]],np.zeros((len(ids),2))])[0][:,0];
    sm=lambda Y,it:laplas(Y,T,it)
    def laplas(Y,T,it,f=.5):
        e=np.unique(np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1),axis=0);cn=np.maximum(np.bincount(e.ravel(),minlength=len(Y)),1)[:,None]
        for _ in range(it):z=np.zeros_like(Y);np.add.at(z,e[:,0],Y[e[:,1]]);np.add.at(z,e[:,1],Y[e[:,0]]);Y=Y*(1-f)+f*z/cn
        return Y
    Xs=sm(Xs,2);Rs=sm(Rs,2);NX=vnorm(Xs,T);NR=vnorm(Rs,T);wr=H[ix['hand.'+s]];f0=n1(H[ix['f_middle.01.'+s]]-wr);a=H[ix['f_index.01.'+s]]-H[ix['f_pinky.01.'+s]];n0=-np.cross(f0,a)*(1 if s=='R' else -1);n0=n1(n0-f0*(n0@f0));yan=np.cross(f0,n0);ras=(Rs-wr)@f0;sirt=-(NR@n0)
    # eldiven kalınlığı + eklem koruyucular
    kab=np.zeros(len(Rs))
    for g in('index','middle','ring','pinky'):
        for j,(ra,yk) in((1,(.0135,.0019)),(2,(.0070,.0010))):
            c=H[ix[f'f_{g}.0{j}.{s}']];fd=n1(E[ix[f'f_{g}.0{j}.{s}']]-c);c=c+fd*(.006 if j>1 else .001);r=Rs-c;bo=r@fd;en_=r@np.cross(fd,n0);kab=np.maximum(kab,yk*ss(1.,.35,np.sqrt((bo/(ra*(1.15 if j==1 else 1.3)))**2+(en_/ra)**2))*ss(.05,.45,sirt))
    Y=Xs+NX*(.0011+kab)[:,None];kesim=Rs@f0;keep=(ras[T]>-.050).all(1);NY=vnorm(Y,T)
    sonuc.append(dict(ad='eldiven'+s,mat='eldiven',P=Y,F=T[keep],U=U[keep],N=NY,R=Rs,NR=NR,kab=kab,ras=ras,sirt=sirt,n0=n0,f0=f0,wr=wr,yan=yan,J={k:H[i] for k,i in ix.items() if k.endswith('.'+s)},E={k:E[i] for k,i in ix.items() if k.endswith('.'+s)},side=s));say('eldiven',keep.sum())
    # ---- önkol yönü ve kol çevresi
    W_=np.array(cf['wrist']);el=np.array(cf['elbow'],float);dx=n1(el-W_);Yz=Yuzey();Yz.ekle(Y,T,np.zeros((len(Y),21)))
    c0=W_+dx*.028;L_=.30;nr=130;nt=120;up=n1(np.cross(dx,[0,1,0]));up2=np.cross(dx,up)
    def yaric(c,th):
        q=up*np.cos(th)+up2*np.sin(th);h=Yz.isin(c+q*.12,-q,.12);return .12-h[3] if h else None
    ths=np.linspace(0,2*np.pi,24,endpoint=False);prof=[]
    for zz in np.linspace(0,.20,12):
        v=[yaric(c0+dx*zz,t) for t in ths];v=[x for x in v if x];prof.append(np.median(v) if len(v)>8 else (prof[-1]+.001 if prof else .03))
    prof=np.array(prof);rad=lambda z:np.interp(z,np.linspace(0,.20,12),prof)
    # bilek kayışı ve cırtı
    c=W_+dx*.020;rf=lambda t:(yaric(c,t) or .03)
    tt=np.linspace(0,2*np.pi,80,endpoint=False);rr=np.array([rf(t) for t in tt]);
    for _ in range(4):rr=(np.roll(rr,1)+2*rr+np.roll(rr,-1))/4
    rfi=lambda t:np.interp(np.mod(t,2*np.pi),np.r_[tt,2*np.pi],np.r_[rr,rr[0]])
    p=halka(c,-dx,rfi,[(-.001,-.0125),(.0014,-.0120),(.0021,-.0105),(.0021,.0105),(.0014,.0120),(-.001,.0125)],96,ref=up);sonuc.append(dict(ad='kayis'+s,mat='kayis',P=p[0],F=p[1],U=p[2],N=None))
    p=halka(c,-dx,lambda t:rfi(t)+.0019,[(-.0006,-.0115),(.0012,-.0110),(.0016,-.0095),(.0016,.0095),(.0012,.0110),(-.0006,.0115)],40,ref=-dx*0+up,ac=(200,262));sonuc.append(dict(ad='cirt'+s,mat='cirt',P=p[0],F=p[1],U=p[2],N=None))
    p=halka(W_+dx*.043,-dx,lambda t:rad(.015)+.0006,[(-.002,.012),(.0012,.010),(.0021,.007),(.0012,.004),(.0021,.001),(.0012,-.002),(.0021,-.005),(.0008,-.008),(-.003,-.009)],96,ref=up);sonuc.append(dict(ad='eldivenagiz'+s,mat='orgu',P=p[0],F=p[1],U=p[2],N=None))
    # ---- kumaş kol: bileğe doğru yığılan, dirsekten çapraz gerilen kıvrımlar (sırtlı gürültü)
    sys.path.insert(0,S+'as');from hiz import noise
    nr=250;nt=170;zs=np.linspace(0,L_,nr);th=np.linspace(0,2*np.pi,nt,endpoint=False);Z,TH=np.meshgrid(zs,th,indexing='ij');bolluk=.0050+.0100*ss(0,.10,zs)+.004*ss(.12,.25,zs)
    def sirtli(fz,fc,eg,sd,k=.62):
        zz=Z+eg*np.sin(TH+sd)+.012*(noise(np.stack([np.cos(TH)*.05,np.sin(TH)*.05,Z],-1),18,sd+50,2)-.5);n=noise(np.stack([np.cos(TH)*fc,np.sin(TH)*fc,zz*fz],-1),1,sd,1);return np.clip(1-np.abs(n-.5)/.24,0,1)**k
    y_=ss(.010,.045,Z)*(1-.30*ss(.10,.22,Z));dal=.0052*sirtli(27,.75,.022,3,.9)*y_+.0026*sirtli(40,.9,-.018,9,1.)*y_+.0030*sirtli(18,.6,.035,17,1.)*ss(.06,.16,Z)
    r_=np.array([rad(z) for z in zs])[:,None]+bolluk[:,None]+dal-.0045*y_;r_=np.maximum(r_,np.array([rad(z) for z in zs])[:,None]+.0025);sark=.006*ss(.05,.2,zs);A=c0+dx*Z[...,None]+(up*np.cos(TH)[...,None]+up2*np.sin(TH)[...,None])*r_[...,None];A[...,1]-=sark[:,None]
    q=izgara(A,np.stack(np.broadcast_arrays(np.linspace(0,1,nt+1)[None]*.28,zs[:,None]),-1),True);A,T2,U2=q[:3];t_=A[T2];cx=t_.mean(1)-c0;cx-=(cx@dx)[:,None]*dx
    if (np.cross(t_[:,1]-t_[:,0],t_[:,2]-t_[:,0])*cx).sum()<0:T2=T2[:,::-1].copy();U2=U2[:,::-1].copy()
    sonuc.append(dict(ad='kol'+s,mat='kamu',P=A,F=T2,U=U2,N=None))
    ro=lambda t:rad(0)+.0055+.0012*np.sin(3*t)+.0008*np.sin(5*t+1);p=halka(c0+dx*.014,-dx,ro,[(-.006,.0155),(-.0005,.0165),(.0015,.0160),(.0024,.0145),(.0018,.004),(.0020,-.010),(.0026,-.0185),(.0014,-.0205),(-.003,-.0195)],96,ref=up);sonuc.append(dict(ad='manset'+s,mat='kamu',P=p[0],F=p[1],U=p[2],N=None))
    k_=n1(up*np.cos(3.9)+up2*np.sin(3.9));h=Yz.isin(c0+dx*.014+k_*.12,-k_,.12);cc=c0+dx*.012+k_*(rad(0)+.0055+.0028);p=halka(cc,k_,lambda t:.0062+0*t,[(-.0062,.0006),(-.0045,.0006),(-.0030,.0018),(-.0012,.0022),(0,.0012),(0,-.0012)],28,ref=dx);sonuc.append(dict(ad='dugme'+s,mat='dugme',P=p[0],F=p[1],U=p[2],N=None))
for p in sonuc:
    if p['N'] is None:p['N']=vnorm(*birlestir(p['P'],p['F']))[__import__('scipy.spatial',fromlist=['x']).cKDTree(birlestir(p['P'],p['F'])[0]).query(p['P'])[1]]
    print(p['ad'],len(p['F']),end=' | ')
pickle.dump(sonuc,open(S+'tf/kol'+YAN+'.pkl','wb'));PP=np.concatenate([p['P'] for p in sonuc]);of=np.cumsum([0]+[len(p['P']) for p in sonuc]);np.savez(S+'tf/kol'+YAN+'.npz',P=PP,F=np.concatenate([p['F']+o for p,o in zip(sonuc,of)]),N=np.concatenate([p['N'][p['F']] for p in sonuc]));say('\nbitti')
