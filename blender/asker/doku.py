# doku.py tip [R] : parçaları tek dokuya paketler, üçgen azaltır, dokuları boyar, glTF yazar -> cik/
import sys,pickle,json,time,os;from parca import *;from govde import NAMES,PAR,IX;import yuz
from scipy.spatial.transform import Rotation as Ro;from scipy.spatial import cKDTree;from scipy.ndimage import gaussian_filter as gf
sys.path.insert(1,'../tools');import gltf;gltf.OUT='cik/';os.makedirs('cik',exist_ok=True)
tip=sys.argv[1];R=int(sys.argv[2]) if len(sys.argv)>2 else 4096;D=pickle.load(open(f'{tip}-parca.pkl','rb'));t0=time.time();say=lambda *a:print(tip,*a,round(time.time()-t0),'sn',flush=True)
L=[p for p in D['L'] if p.get('grup')!='bas'];HB=[p for p in D['L'] if p.get('grup')=='bas']
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
AG={'migfer_feld':1.2,'migfer_ja':1.2,'rugan':1.2,'sirma':1.2,'cizme':.8,'cizme2':.8,'dolak':.8,'migfer_haki':1.25,'migfer_gri':1.25,'kask_yesil':1.2,'maske':1.5,'eldiven':1.25,'ten':1.3,'bere':1.2,'apolet':1.3,'altin':1.3,'canta':.9}
def obj(p,i):
    m=bpy.data.meshes.new(str(i));m.from_pydata(p['P'].tolist(),[],p['F'].tolist());m.update();o=bpy.data.objects.new(str(i),m);sc.collection.objects.link(o);l=m.uv_layers.new(name='uv');l.data.foreach_set('uv',p['U'].reshape(-1));return o
# ---- uv ölçekleri: gerçek yüzey alanına göre, sonra paketle
obs=[]
for i,p in enumerate(L):
    t=p['P'][p['F']];A=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1).sum()/2;u=p['U'];B=np.abs((u[:,1,0]-u[:,0,0])*(u[:,2,1]-u[:,0,1])-(u[:,2,0]-u[:,0,0])*(u[:,1,1]-u[:,0,1])).sum()/2;p['olc']=np.sqrt(A/max(B,1e-12));q=dict(p,U=u*p['olc']*AG.get(p['mat'],1.)*.2);p['Um']=u*p['olc'];o=obj(q,i);assert len(o.data.polygons)==len(p['F']),p['ad'];obs.append(o)
bpy.ops.object.select_all(action='DESELECT')
for o in obs:o.select_set(True)
bpy.context.view_layer.objects.active=obs[0];bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.select_all(action='SELECT')
bpy.ops.uv.pack_islands(rotate=True,rotate_method='CARDINAL',scale=True,merge_overlap=False,margin_method='FRACTION',margin=.0012,shape_method='CONCAVE' if False else 'AABB');bpy.ops.object.mode_set(mode='OBJECT')
for o,p in zip(obs,L):
    u=np.empty(len(o.data.loops)*2);o.data.uv_layers[0].data.foreach_get('uv',u);p['A']=u.reshape(-1,3,2)
al=sum(np.abs((u[:,1,0]-u[:,0,0])*(u[:,2,1]-u[:,0,1])-(u[:,2,0]-u[:,0,0])*(u[:,1,1]-u[:,0,1])).sum()/2 for u in(p['A'] for p in L));say('paket doluluk',round(al,3))
# ---- az üçgenli ağ
def azalt(o,p):
    h={'gomlek':17000,'pantolon':10500}.get(p['ad'],p.get('hedef') or (int(len(p['F'])*.40) if len(p['F'])>400 else None));n=len(p['F'])
    if h and n>h:
        bpy.context.view_layer.objects.active=o;m=o.modifiers.new('w','WELD');m.merge_threshold=1e-5;bpy.ops.object.modifier_apply(modifier='w');m=o.modifiers.new('d','DECIMATE');m.ratio=h/n;m.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d')
    me=o.data;me.calc_loop_triangles();T=np.array([t.vertices[:] for t in me.loop_triangles]);Lo=np.array([t.loops[:] for t in me.loop_triangles]);P=np.array([v.co[:] for v in me.vertices]);u=np.empty(len(me.loops)*2);me.uv_layers[0].data.foreach_get('uv',u);return P,T,u.reshape(-1,2)[Lo]
for o,p in zip(obs,L):
    pw,fw=birlestir(p['P'],p['F']);Nw=vnorm(pw,fw)
    if p['N'] is not None:p['Nh']=n1(p['N'])
    else:p['Nh']=Nw[cKDTree(pw).query(p['P'])[1]]
    p['lP'],p['lF'],p['lU']=azalt(o,p);k=cKDTree(p['P']).query(p['lP'])[1];gn=vnorm(p['lP'],p['lF'])
    if len(p['lF'])<len(p['F']): # en yakın köşelerden aynı yöne bakanı seç
        q=cKDTree(p['P']).query(p['lP'],k=4)[1];s=(p['Nh'][q]*gn[:,None]).sum(-1);k=q[np.arange(len(q)),np.argmax(s-np.arange(4)*.05,1)]
    p['lN']=p['Nh'][k];bad=(p['lN']*gn).sum(1)<0;p['lN'][bad]=gn[bad];p['lW']=p['W'][k]
say('üçgen',sum(len(p['lF']) for p in L),'baş',sum(len(p['F']) for p in HB))
# ---- ortam gölgesi ve eğrilik: köşe başına, tam ayrıntılı ağda
AP=np.concatenate([p['P'] for p in L+HB]);of=np.cumsum([0]+[len(p['P']) for p in L+HB]);AF=np.concatenate([p['F']+o for p,o in zip(L+HB,of)]);bv=BVHTree.FromPolygons(AP.tolist(),AF.tolist());rng=np.random.default_rng(1);Ds=rng.normal(size=(22,3));Ds=n1(Ds)
def ao(P,N):
    r=np.ones(len(P));dn=N@Ds.T;S=np.sign(dn);S[S==0]=1
    for i in range(len(P)):
        o=Vector(P[i]+N[i]*.0025);h=0;w=0
        for j in range(22):
            c=abs(dn[i,j]);w+=c;t=bv.ray_cast(o,Vector(Ds[j]*S[i,j]),.11)
            if t[0] is not None:h+=c*(1-t[3]/.11)
        r[i]=1-h/max(w,1e-6)
    return r
def agac(gr):
    P_=[];F_=[];n=0
    for q in L+HB:
        if q.get('grup') in(None,'bas',gr):P_.append(q['P']);F_.append(q['F']+n);n+=len(q['P'])
    return BVHTree.FromPolygons(np.concatenate(P_).tolist(),np.concatenate(F_).tolist())
AG_={g_:agac(g_) for g_ in {q.get('grup') for q in L}} if tip in('al','ja') else {} # takılıp çıkan teçhizat gövdeye gölge düşürmez
for p in L+HB:
    if AG_:bv=AG_.get(p.get('grup'),AG_[None])
    if p.get('grup')=='bas':p['Nh']=p['N']
    V,Fw=birlestir(p['P'],p['F']);kd=cKDTree(V).query(p['P'])[1];e=np.unique(np.sort(np.concatenate([Fw[:,[0,1]],Fw[:,[1,2]],Fw[:,[2,0]]]),1),axis=0);N=vnorm(V,Fw);cn=np.maximum(np.bincount(e.ravel(),minlength=len(V)),1);d=V[e[:,1]]-V[e[:,0]];l=np.maximum(np.linalg.norm(d,axis=1),1e-6);c=np.zeros(len(V));np.add.at(c,e[:,0],-(d*N[e[:,0]]).sum(1)/l);np.add.at(c,e[:,1],(d*N[e[:,1]]).sum(1)/l);c/=cn
    def sm(x,k):
        for _ in range(k):s=np.zeros(len(V));np.add.at(s,e[:,0],x[e[:,1]]);np.add.at(s,e[:,1],x[e[:,0]]);x=(x+s/cn)/2
        return x
    p['eg']=sm(c,2)[kd]
    # büyük ağlarda gölgeyi seyrek köşede hesapla
    n=len(V);k=np.arange(n) if n<9000 else rng.choice(n,9000,replace=False);a=ao(V[k],N[k]) if p['ad']!='yaka' else np.maximum(ao(V[k],N[k]),ao(V[k],-N[k]))
    if n>=9000:dd,q=cKDTree(V[k]).query(V,k=4);w=1/(dd+1e-4);a=(a[q]*w).sum(1)/w.sum(1)
    p['ao']=sm(a,2)[kd]
    if AG_ and p['ad'] in('pantolon','konc'):p['ao']=np.maximum(p['ao'],.5) # koncun içinde kalan köşeler kenarı karartmasın
say('gölge')
# ---- piksel verileri
UA=np.concatenate([p['A'] for p in L]);pid=np.concatenate([np.full(len(p['F']),i) for i,p in enumerate(L)]);fo=np.cumsum([0]+[len(p['F']) for p in L]);idx,bc,dolu=raster(UA,R);say('raster')
C=np.zeros((R,R,3),'f4');O=np.zeros((R,R,3),'f4');Hh=np.zeros((R,R),'f4');NO=np.zeros((R,R,3),'f4')
texel=1/(R*np.sqrt(np.median([1/(p['olc']**2) for p in L]))) if False else None
CAMO=np.array([[.130,.135,.060],[.045,.064,.026],[.110,.072,.038],[.016,.016,.013]])
def dikis(d,s,aralik=.0042):
    """kenardan d uzaklıkta dikiş: iplik kabartısı ve maskesi"""
    m=np.exp(-(d/.0007)**2)*ss(-.35,.1,np.sin(s*2*np.pi/aralik));return m
UN={'haki':(.215,.165,.085),'gri':(.062,.066,.072),'siyah':(.0165,.0165,.0190),'kamu':None}
KAT={'kanvas':(.170,.150,.075),'dokuma_yesil':(.070,.080,.036),'dokuma_siyah':(.014,.014,.015),'kordura_gri':(.040,.043,.047),'kordura_siyah':(.012,.012,.013),'apolet':(.020,.018,.020),'isimlik':(.09,.09,.085),'bere':(.200,.010,.012)}
SERT={'sertplastik':((.014,.014,.015),.52,0),'zirh_gri':((.052,.056,.060),.72,0),'celik':((.36,.35,.34),.38,1),'celik_koyu':((.06,.06,.065),.35,1),'pirinc':((.50,.33,.12),.36,1),'altin':((.72,.46,.14),.26,1),'dugme':((.05,.04,.025),.5,0),'kaucuk':((.012,.012,.012),.7,0),'deri_siyah':((.014,.012,.011),.42,0),'migfer_haki':((.082,.080,.040),.70,0),'migfer_gri':((.030,.032,.035),.60,0)}
SERT.update({'deri_kahve':((.075,.034,.014),.46,0),'cizme2':((.016,.014,.013),.44,0),'rugan':((.010,.010,.011),.16,0),'migfer_feld':((.050,.056,.046),.66,0),'migfer_ja':((.105,.080,.036),.70,0),'teneke':((.060,.068,.050),.55,0),'dugme_gri':((.16,.16,.15),.5,1),'ahsap':((.10,.045,.018),.5,0)})
UN.update({'feld':(.088,.100,.076),'haki_j':(.200,.158,.078)});KAT.update({'dolak':(.150,.118,.060),'ekmekt':(.105,.112,.075),'sirma':(.30,.29,.25)})
WW=tip in('al','ja')
def renk(ad):
    """aynı giysinin iklim renkleri: çöl (af) ve kar kamuflajı (ki)"""
    if ad=='af':UN['feld']=(.330,.255,.150);KAT.update(kanvas=(.30,.235,.13),ekmekt=(.30,.235,.13));SERT.update({'deri_siyah':((.150,.095,.045),.55,0),'cizme2':((.115,.060,.026),.52,0),'migfer_feld':((.330,.255,.145),.80,0),'teneke':((.29,.225,.125),.6,0)});SRC['cizme']=(1,(.115,.060,.028))
    if ad=='ki':UN['feld']=(.62,.63,.64);SERT['migfer_feld']=((.52,.53,.54),.82,0);KAT.update(kanvas=(.170,.150,.075),ekmekt=(.105,.112,.075));SERT.update({'deri_siyah':((.014,.012,.011),.42,0),'cizme2':((.016,.014,.013),.44,0),'teneke':((.060,.068,.050),.55,0)});SRC['cizme']=(1.0,None)
SRC={'cizme':(1.0,None),'jbot':(1,(.085,.045,.022)),'bot':(1.0,None),'kbot':(1,(.105,.058,.030)),'yelek_yesil':(1,(.058,.062,.030)),'yelek_gri':(1,(.052,.056,.060)),'yelek_siyah':(1,(.0150,.0150,.0165)),'canta':(1,(.078,.086,.040)),'kask_yesil':(1,(.040,.047,.023)),'maske':(1,(.024,.025,.027)),'matara':(1,None)}
def boyama():
    for i,p in enumerate(L):
        sel=np.where((idx.ravel()>=fo[i])&(idx.ravel()<fo[i+1]))[0]
        if not len(sel):continue
        f=idx.ravel()[sel]-fo[i];b=bc.reshape(-1,3)[sel];I=lambda a:np.einsum('ij,ij...->i...',b,a[p['F'][f]]);pos=I(p['P']).astype('f4');nr=n1(I(p['Nh']));a=np.clip(I(p['ao']),0,1);eg=I(p['eg']);uv=np.einsum('ij,ijk->ik',b,p['U'][f]);um=np.einsum('ij,ijk->ik',b,p['Um'][f]);mt=p['mat'];x,y,z=pos.T
        k1=noise(pos,14,2,5);k2=noise(pos,60,3,4);k3=noise(pos,420,4,3);h=np.zeros(len(sel));met=np.zeros(len(sel));u,v=um[:,0],um[:,1];lo,hi=p['Um'].reshape(-1,2).min(0),p['Um'].reshape(-1,2).max(0);ke=np.minimum(np.minimum(u-lo[0],hi[0]-u),np.minimum(v-lo[1],hi[1]-v));cukur=np.clip(-eg*5,0,1);tepe=np.clip(eg*5,0,1);kumas=mt in UN or mt in KAT;per=.0021
        if kumas:
            if mt=='kamu':
                q=np.stack([noise(pos*np.array([1,.75,1]),fr,20+j,4) for j,fr in enumerate((10,11.5,16))]);c=np.broadcast_to(CAMO[0],(len(sel),3)).copy()
                for qq,col,t in((q[0],CAMO[1],.5),(q[1],CAMO[2],.545),(q[2],CAMO[3],.605)):e=ss(t-.004,t+.004,qq+.012*(k3-.5))[:,None];c=c*(1-e)+col*e
            else:c=np.array(UN.get(mt) or KAT[mt])*np.ones((len(sel),1))
            gomlek=mt in UN
            if gomlek:tw=np.sin((u*.8+v)*2*np.pi/per)*.5+.5;h+=tw*.00010+.00016*(noise(pos,900,9,2)-.5);c*=(.90+.14*tw+.0*k3)[:,None]
            elif mt=='bere':fz=noise(pos,1500,8,3);h+=.00008*fz;c*=(.82+.3*fz)[:,None]
            else:
                wx=np.sin(u*2*np.pi/.0030);wy=np.sin(v*2*np.pi/.0030);tw=np.maximum(wx*np.where(np.sin(v*np.pi/.0030)>0,1,-1),wy*np.where(np.sin(u*np.pi/.0030)>0,-1,1))*.5+.5;h+=tw*.00026;c*=(.80+.28*tw)[:,None]
            # dikişler: parça kenarları ve giysi dikiş yerleri
            d=None;s=u+v
            if p['ad'] in('cep','kapak','kargo','kargokapak','kese','kesekapak','dizyama','sirtplaka','isim'):rim={'kese':.034,'kargo':.011,'sirtplaka':.022}.get(p['ad'],.0075);d=[ke-rim-.0035]+([ke-rim-.0095] if p['ad'] in('cep','kargo','sirtplaka','dizyama') else [])
            elif p['ad'] in('aski','cantaaski','apolet','cantaaski','molle','kemer','kilifkayis','dizkayis','pat'):kv=v-lo[1] if p['ad'] in('kemer','kilifkayis','dizkayis') else u-lo[0];tv=(hi[1]-lo[1]) if p['ad'] in('kemer','kilifkayis','dizkayis') else hi[0]-lo[0];kk=np.minimum(kv,tv-kv);d=[kk-.0145 if p['ad']!='pat' else kk-.011]
            elif p['ad'] in('manset','yaka'):kv=np.minimum(v-lo[1],hi[1]-v);d=[kv-.012]
            elif p['ad']=='kivrik':d=[v-lo[1]-.030]
            elif p['ad']=='pantolon':P0=I(p['P0']);yy=P0[:,1];c0=np.where(P0[:,0]>0,1,-1);cx=c0*np.interp(-yy,[-.12,.311,.746],[.11,.153,.196]);cz=np.interp(-yy,[-.12,.311,.746],[.0,.031,.019]);an=np.arctan2(P0[:,0]-cx,P0[:,2]-cz)*c0;d=[(an-1.45)*.09,(an+1.75)*.09,(an-1.45)*.09+.007];s=yy
            elif p['ad']=='gomlek':P0=I(p['P0']);ka=np.abs(P0[:,0]);d=[np.where(P0[:,1]<.45,(np.arctan2(ka,P0[:,2]-.03)-1.62)*.15,9),np.where((ka>.12)&(P0[:,1]>.40),(ka-.196-.25*(P0[:,1]-.55)**2),9),np.where((ka>.12)&(P0[:,1]>.40),(ka-.203-.25*(P0[:,1]-.55)**2),9)];s=P0[:,1]+P0[:,2]
            if d is not None:
                for q in d:st=dikis(q,s);ol=np.exp(-(q/.0022)**2);h+=st*.00045-ol*.00050;c*=(1-.28*ol)[:,None];c=c*(1-.55*st[:,None])+c*1.55*.55*st[:,None];h+=.0005*ol*(noise(pos,170,40,2)-.5)
            asin=np.clip(tepe*1.1+ss(.62,.8,k2)*.35,0,1)*ss(.35,.65,k1+.15);c=c*(1+.55*asin[:,None])+.010*asin[:,None] # tepe yerleri ağarır
            c*=(1-.35*cukur)[:,None]*(.82+.36*k1)[:,None]*(.92+.16*k3)[:,None];ro=.90-.05*k3
        elif mt in SRC and p['src']:
            tx=glb(f"../dl/mi/{p['src']}.glb")['tx'];c=ornek(tx['renk'],uv);om=ornek(tx['orm'],uv);nt=ornek(tx['normal'],uv);kat=SRC[mt][1]
            if kat:l=c@np.array([.2126,.7152,.0722]);ml=np.median(l);c=np.array(kat)*(np.clip(l/ml,.12,4)**.9)[:,None]
            # kaynak doku yönleri -> nesne uzayı normali
            t=p['P'][p['F']];q=p['U'];d1,d2=t[:,1]-t[:,0],t[:,2]-t[:,0];a1,a2=q[:,1]-q[:,0],q[:,2]-q[:,0];det=a1[:,0]*a2[:,1]-a2[:,0]*a1[:,1];det=np.where(np.abs(det)<1e-12,1e-12,det);T=(d1*a2[:,1:2]-d2*a1[:,1:2])/det[:,None];B=(d2*a1[:,0:1]-d1*a2[:,0:1])/det[:,None];T=T[f];B=B[f];T=n1(T-nr*(T*nr).sum(1,keepdims=True));B=n1(B-nr*(B*nr).sum(1,keepdims=True));nr=n1(T*nt[:,:1]*1.25+B*nt[:,1:2]*1.25+nr*np.maximum(nt[:,2:],.2))
            ro=om[:,1];met=om[:,2];h+=.00022*(k3-.5)
            if mt.startswith('yelek') or mt=='canta':wx=np.sin(uv[:,0]*2*np.pi*240);wy=np.sin(uv[:,1]*2*np.pi*240);h+=.00014*wx*wy;c*=(.93+.1*wx*wy)[:,None]
            c*=(.80+.40*k1)[:,None];c=c*(1+.5*tepe[:,None])+.006*tepe[:,None]
        elif mt in('ten',):
            c=np.array([.40,.215,.135])*(.82+.36*k1)[:,None]*(.94+.12*k3)[:,None];ce=hucre(pos,1100,5);por=ce[:,1]-ce[:,0];h+=.00016*por+.00020*(noise(pos,330,6,3)-.5)-.0006*cukur;kn=np.clip(tepe*1.2,0,1);c*=1-kn[:,None]*np.array([-.02,.20,.20]);c*=(1-.4*cukur)[:,None];kill=ss(.62,.70,noise(pos*np.array([1,1,.3]),900,12,2))*.35*(np.abs(x)<.47);c*=(1-kill)[:,None];kir=ss(.5,.75,noise(pos,45,13,4))*.55;c=c*(1-kir[:,None])+c*np.array([.5,.42,.33])*kir[:,None];ro=.60+.1*k1
        elif mt in('eldiven','eldiven2'):
            siy=tip!='gunner';avuc=ss(.1,.5,-(nr@np.array([0,1.,0]))) if False else ss(.45,.6,noise(pos,8,3,2))*0;c=np.array([.017,.017,.018] if siy else [.080,.082,.050])*np.ones((len(sel),1));w1=np.sin(u*2*np.pi/.0024)*np.sin(v*2*np.pi/.0024);ce=hucre(pos,520,4);der=ss(.05,.25,ce[:,1]-ce[:,0]);pd=ss(.08,.35,tepe+.3*(k2-.4));c=c*(1-pd[:,None])+np.array([.030,.027,.024] if siy else [.115,.075,.040])*pd[:,None];h+=.00016*w1*(1-pd)+.00030*der*pd+.0009*pd
            P_=D['H'];q=np.where(x>0,1,-1);HL=np.array(P_[IX['handL']]);HR=np.array(P_[IX['handR']]);al=np.where(x[:,None]>0,pos-HL,pos-HR);fL,nL=D['pal']['L'];fR,nR=D['pal']['R'];r_=np.where(x>0,al@fL,al@fR);yn=np.where(x>0,al@np.cross(fL,nL),al@np.cross(fR,nR))
            for q in(r_-.058,r_-.066,r_-.010):st=dikis(q,yn,.0036);ol=np.exp(-(q/.0018)**2);h+=st*.0005-ol*.0006;c*=(1-.35*ol)[:,None];c+=st[:,None]*.05
            c*=(1-.4*cukur)[:,None]*(.8+.4*k1)[:,None];ro=.82-.18*pd
        else:
            col,r0,m0=SERT[mt];c=np.array(col)*np.ones((len(sel),1));ro=r0+.10*(k2-.5);met=met+m0;ciz=np.zeros(len(sel))
            for j in range(5):
                rr=np.random.default_rng(j+7);d=n1(rr.normal(size=3));e=n1(np.cross(d,[.3,1,.2]));g2=noise(np.stack([(pos@d)*1.,(pos@e)*.05,(pos@np.cross(d,e))*.05],-1),900,60+j,1);ciz=np.maximum(ciz,ss(.90,.95,g2)*ss(.62,.72,noise(pos,55,70+j,2)))
            yip=np.clip(tepe*1.4*ss(.35,.6,k2)+ciz*.8+ss(.70,.78,noise(pos,130,31,3))*.6,0,1)
            if mt.startswith('migfer'):h+=.00030*(noise(pos,700,8,2)-.5);c=c*(1-yip[:,None]*.8)+np.array([.17,.155,.14])*yip[:,None]*.8;met=np.maximum(met,.75*yip);ro=ro-.25*yip;pas=ss(.63,.74,noise(pos,55,33,4))*.55;c=c*(1-pas[:,None])+np.array([.10,.042,.018])*pas[:,None]
            elif m0:c*=(1-.55*cukur)[:,None]*(.75+.5*k2)[:,None];ro=ro+.12*k1
            elif mt in('deri_siyah','deri_kahve','cizme2'):ce=hucre(pos,650,4);h+=.0003*ss(.04,.25,ce[:,1]-ce[:,0]);c=c*(1+1.2*yip[:,None])+.012*yip[:,None]
            else:h+=.00012*(k3-.5);c=c*(1-.55*yip[:,None])+(np.array(col)*2.6+.02)*.55*yip[:,None];ro=ro+.1*yip
        # ---- ortak: toz, çamur, ter
        Hy=np.clip(ss(-.42,-.80,y)*.8+.38*ss(.3,.9,nr[:,1])*(.5+.5*ss(.35,.7,k1))+.18*ss(.5,.75,k1),0,1)*(.6+.5*ss(.3,.75,k2));kw={'boss':.22,'heavy':.5,'al':.7,'ja':.8}.get(tip,.95)*(0 if mt in('ten','altin') else .15 if mt in('bere','maske','apolet') else 1);dz=np.clip(Hy*kw,0,1)*.60;du=np.array([.27,.205,.125]);c=c*(1-dz[:,None])+du*dz[:,None]*(.8+.4*k3)[:,None]
        cm=ss(.60,.70,noise(pos,11,41,5))*ss(-.35,-.72,y)*(0 if tip=='boss' else .75);c=c*(1-cm[:,None])+np.array([.050,.034,.020])*cm[:,None];h+=.0007*cm*k3
        if kumas and mt in UN and tip!='boss':ter=.55*ss(.50,.66,k1)*np.exp(-((y-.42)/.17)**2);c*=(1-.35*ter)[:,None];ro=ro-.12*ter
        c*=(a**1.2*.78+.22)[:,None];ro=np.clip(ro+.10*dz-.12*cm*0,.2,1);met=met*(1-dz*.9)
        C.reshape(-1,3)[sel]=np.clip(c,0,1);O.reshape(-1,3)[sel]=np.stack([a*.85+.15,ro,np.clip(met,0,1)],1);Hh.ravel()[sel]=h;NO.reshape(-1,3)[sel]=nr
boyama();say('boya')
# ---- nesne uzayı normal + ince kabartı -> az üçgenli ağın teğet uzayı
def normal(lP,lF,lN,lU,NO,H,R,guc=1.):
    UL=lU;idx,bc,_=raster(UL,R);t=lP[lF];d1,d2=t[:,1]-t[:,0],t[:,2]-t[:,0];a1,a2=UL[:,1]-UL[:,0],UL[:,2]-UL[:,0];det=a1[:,0]*a2[:,1]-a2[:,0]*a1[:,1];det=np.where(np.abs(det)<1e-14,1e-14,det);T=((d1*a2[:,1:2]-d2*a1[:,1:2])/det[:,None]).astype('f4');B=((d2*a1[:,0:1]-d1*a2[:,0:1])/det[:,None]).astype('f4');out=np.zeros((R*R,3),'f4')
    gx=np.gradient(H,axis=1).ravel();gy=np.gradient(H,axis=0).ravel()
    for s in range(0,R*R,1<<21):
        e=min(s+(1<<21),R*R);f=idx.ravel()[s:e];b=bc.reshape(-1,3)[s:e];n=n1(np.einsum('ij,ijk->ik',b,lN[lF[f]]));t_=T[f];b_=B[f];st=np.linalg.norm(t_,axis=1)/R;sb=np.linalg.norm(b_,axis=1)/R;t_=n1(t_-n*(t_*n).sum(1,keepdims=True));b_=n1(b_-n*(b_*n).sum(1,keepdims=True));o=NO.reshape(-1,3)[s:e];q=np.stack([(o*t_).sum(1),(o*b_).sum(1),np.maximum((o*n).sum(1),.15)],1);sk=(t_*b_).sum(1);x_=(q[:,0]-sk*q[:,1])/np.maximum(1-sk*sk,.3);y_=(q[:,1]-sk*q[:,0])/np.maximum(1-sk*sk,.3);q[:,0]=x_-np.clip(gx[s:e]/np.maximum(st,1e-6),-1.5,1.5)*guc*q[:,2];q[:,1]=y_-np.clip(gy[s:e]/np.maximum(sb,1e-6),-1.5,1.5)*guc*q[:,2];out[s:e]=n1(q)
    return out.reshape(R,R,3)
lof=np.cumsum([0]+[len(p['lP']) for p in L]);lP=np.concatenate([p['lP'] for p in L]);lN=np.concatenate([p['lN'] for p in L]);lF=np.concatenate([p['lF']+o for p,o in zip(L,lof)]);lU=np.concatenate([p['lU'] for p in L]);lW=np.concatenate([p['lW'] for p in L]);NM=normal(lP,lF,lN,lU,NO,Hh,R);say('normal')
def kay(a,n,q,s=None):
    im=Image.fromarray(np.clip(a*255+.5,0,255).astype(np.uint8));im=im.resize((s,s),Image.LANCZOS) if s else im;im.save(f'cik/{n}.webp',quality=q,method=4);return os.path.getsize(f'cik/{n}.webp')>>10
kb=[kay(srgb(C),f'{tip}_renk',88),kay(NM*.5+.5,f'{tip}_normal',88),kay(O,f'{tip}_orm',84,R//2)];say('KB',kb)
if tip=='al':
    for v_ in('af','ki'):renk(v_);boyama();print(v_,kay(srgb(C),f'al_renk_{v_}',86))
# ---- yüz
b=[p for p in HB if p['ad']=='bas'][0];A2,ia,ib=yuz.adalar(b['U']);kp=ia|ib;F=b['F'][kp];U=A2[kp];ia=ia[kp];Rf=2048 if tip!='heavy' else 1024;Y_=yuz.boya(b['P'],F,U,ia,b['N'],b['ao'],D['el'],D['rad'],tip,Rf);nm=normal(b['P'],F,b['N'],U,Y_['nor'],Y_['h'],Rf);CC=srgb(np.clip(Y_['renk'],0,1))*255;NN=nm*127.5+127.5;OO=Y_['orm']*255
yuz.goz_bas(CC,NN,OO,Y_['goz']);kay(CC/255,f'{tip}_yuz_renk',90);kay(NN/255,f'{tip}_yuz_normal',88);kay(OO/255,f'{tip}_yuz_orm',84,Rf//2);say('yüz')
def yaz(ad):
    # ---- glTF: dinlenme duruşu T, kemik dönüşleri birim
    g=gltf.G();m1=g.mat(tip,f'{tip}_renk.webp',f'{tip}_normal.webp',f'{tip}_orm.webp',doubleSided=True);m2=g.mat('ten',f'{tip}_yuz_renk.webp',f'{tip}_yuz_normal.webp',f'{tip}_yuz_orm.webp')
    off=np.array([0,-min(p['P'][:,1].min() for p in L),0])
    def prim(P,N,F,U,W,m):
        v=F.reshape(-1);u=U.reshape(-1,2);first,tri=gltf.weld(v[:,None].astype(float),u);k=v[first];w=W[k].copy();w[w<.02]=0;top=np.argsort(-w,1)[:,:4];q=np.take_along_axis(w,top,1);q/=q.sum(1,keepdims=True);qq=np.floor(q*255).astype(int);qq[:,0]+=255-qq.sum(1);return g.prim(P[k]+off,N[k],np.clip(u[first],0,1),tri,m,top,qq)
    gr=np.concatenate([np.full(len(p['lF']),p.get('grup') or 'govde',object) for p in L]);prims=[(a if a in('govde','migfer') else 'ek_'+a,prim(lP,lN,lF[gr==a],lU[gr==a],lW,m1)) for a in sorted(set(gr),key=lambda a:(a!='govde',a!='migfer',a))]
    hP=[b['P']];hN=[b['N']];hF=[F];hU=[U];hW=[b['W']]
    for p in HB:
        if p['ad']=='goz':hF.append(p['F']+len(b['P']));hP.append(p['P']);hN.append(p['N']);hU.append(p['U']);hW.append(p['W'])
    prims.append(('bas',prim(np.concatenate(hP),np.concatenate(hN),np.concatenate(hF),np.concatenate(hU),np.concatenate(hW),m2)))
    Hj,Tj=np.array(D['H'])+off,np.array(D['T'])+off;DIR=json.load(open('../rig/clips.json'))['dirs']
    def arc(a,b):a=n1(a);b=n1(b);v=np.cross(a,b);s=np.linalg.norm(v);return Ro.identity() if s<1e-6 else Ro.from_rotvec(v/s*np.arctan2(s,a@b))
    A={n:arc(Tj[i]-Hj[i],np.array(DIR[n])) if n in DIR else Ro.identity() for n,i in IX.items()}
    for k,s in(('L',1),('R',-1)): # avuç tam aşağı baksın; önkol burulmanın yarısını alır
        f,n=D['pal'][k];fr=lambda f,n:np.stack([n1(f),n1(n-f*(n@f)/(f@f)),n1(np.cross(f,n))],1);A['hand'+k]=Ro.from_matrix(fr(np.array([s,0,0.]),np.array([0,-1.,0]))@fr(f,n).T)
        d=np.array([s,0,0.]);q=(A['hand'+k]*A['fa'+k].inv()).as_quat();tw=2*np.arctan2(q[:3]@d,q[3]);tw=(tw+np.pi)%(2*np.pi)-np.pi;A['fa'+k]=Ro.from_rotvec(d*tw*.5)*A['fa'+k];print('burulma',k,round(np.degrees(tw)))
    canon={};ids={};IB=[]
    for n in NAMES:canon[n]=Hj[IX[n]] if PAR[n] is None else canon[PAR[n]]+A[PAR[n]].apply(Hj[IX[n]]-Hj[IX[PAR[n]]])
    for n in NAMES:
        t=canon[n]-(canon[PAR[n]] if PAR[n] else 0);ids[n]=g.node(n,root=False,translation=[round(float(x),5) for x in t]);M=np.eye(4);M[:3,:3]=A[n].as_matrix();M[:3,3]=-A[n].apply(Hj[IX[n]]);IB.append(M.T.reshape(-1))
    for n in NAMES:
        ch=[ids[k] for k in NAMES if PAR[k]==n]
        if ch:g.j['nodes'][ids[n]]['children']=ch
    g.j['skins']=[{'inverseBindMatrices':g.acc(np.array(IB,'<f4'),'MAT4',5126),'joints':[ids[n] for n in NAMES],'skeleton':ids['hips']}];g.j['scenes'][0]['nodes'].append(ids['hips']);[g.node(a,[q],skin=0) for a,q in prims];g.save(ad);say('bitti')
yaz(tip)
# performans kipi: aynı dokular, üçte bir üçgen
for o,p in zip(obs,L):
    n=len(o.data.polygons)
    if n>150:bpy.context.view_layer.objects.active=o;m=o.modifiers.new('d','DECIMATE');m.ratio=.30;m.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d')
    me=o.data;me.calc_loop_triangles();T=np.array([t.vertices[:] for t in me.loop_triangles]);Lo=np.array([t.loops[:] for t in me.loop_triangles]);p['lP']=np.array([v.co[:] for v in me.vertices]);u=np.empty(len(me.loops)*2);me.uv_layers[0].data.foreach_get('uv',u);p['lF']=T;p['lU']=u.reshape(-1,2)[Lo];k=cKDTree(p['P']).query(p['lP'])[1];p['lN']=p['Nh'][k];p['lW']=p['W'][k]
lof=np.cumsum([0]+[len(p['lP']) for p in L]);lP=np.concatenate([p['lP'] for p in L]);lN=np.concatenate([p['lN'] for p in L]);lF=np.concatenate([p['lF']+o for p,o in zip(L,lof)]);lU=np.concatenate([p['lU'] for p in L]);lW=np.concatenate([p['lW'] for p in L]);yaz(tip+'_p')
