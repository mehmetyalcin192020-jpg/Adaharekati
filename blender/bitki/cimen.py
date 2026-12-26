from ot_ortak import *
D=lambda i,n:Image.open(S+f'dl/phb/{i}/textures/{i}_{n}_2k.jpg');AL=lambda i:Image.open(S+f'dl/phb/{i}/textures/{i}_alpha_1k.png')
# ---- çimen: gerçek yaprak şeritleri, dört demet
W=2048;at=np.zeros((W,W,4),'f4');nm=np.zeros((W,W,3),'f4')
for x,i in((0,'grass_medium_01'),(1,'grass_medium_02')):
    a,m=alfa(D(i,'diff').resize((1024,2048),Image.LANCZOS),AL(i));at[:,x*1024:(x+1)*1024]=np.dstack([a,m]);nm[:,x*1024:(x+1)*1024]=np.asarray(D(i,'nor_gl').convert('RGB').resize((1024,2048),Image.LANCZOS))/255.
# iki türün rengi yakınlaşsın, oyunun tonlaması için nötrleşsin
yes=lin(at[...,:3]);L_=yes.mean(-1,keepdims=True);
for x in(0,1):
    s=np.s_[:,x*1024:(x+1)*1024];y=yes[s];o=y[at[s][...,3]>.7].mean(0);hedef=lin(np.array([.45,.485,.27]));y=y*(hedef/o);l=y.mean(-1,keepdims=True);y=l.mean()*0+l+(y-l)*.95;y=y/(1+np.maximum(0,y-.5));yes[s]=y
at[...,:3]=srgb(np.clip(yes,0,1));yazd(at[...,:3],'cimen_renk',88,at[...,3]);yazd(nm,'cimen_normal',84)
g=gltf.G();mt=g.mat('cimen','cimen_renk.webp','cimen_normal.webp',rough=.72,metal=0,alphaMode='MASK',alphaCutoff=.5,doubleSided=True);O=oku('grass_medium_01');T=oku('grass_medium_02');al=lambda k:(O['grass_medium_01_'+k[1:]+'_LOD0']['grass_medium_01'],0) if k[0]=='o' else (T['grass_medium_02_'+k[1:]]['grass_medium_02'],1)
DM=[['olarge_a','omid_a','otall_a','otall_c','te'],['olarge_b','omid_b','otall_b','td','otall_a'],['tc','td','te','otall_c','omid_c'],['olarge_c','omid_c','te','tb','otall_b','omid_a']]
for v,l in enumerate(DM):
    g_=np.random.default_rng(20+v);PP=[];FF=[];UU=[];CC=[];n=0
    for q,k in enumerate(l*2):
        (P,F,U,_),x=al(k);P,F,U,_=yapraklar(P,F,U,None,3 if 'large' in k or 'mid' in k else 4,.8);s=g_.uniform(1.35,1.9)*(1.25 if 'tall' in k else 1);a=g_.uniform(0,6.28);d=.30*np.sqrt((q+.2)/len(l)/2);t=q*2.4+v;R_=np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]]);P=P*[1,1.15,1]*s@R_.T+[d*np.cos(t),-.012,d*np.sin(t)];U=U.copy();U[:,0]=(np.clip(U[:,0],0,1)+x)/2
        PP.append(P);FF.append(F+n);UU.append(U);CC.append(np.full(len(P),g_.uniform(.86,1.1)));n+=len(P)
    P=np.concatenate(PP);F=np.concatenate(FF);U=np.concatenate(UU);h=np.clip(P[:,1]/.30,0,1);N=n1(np.c_[P[:,0]*.7,np.full(len(P),1.),P[:,2]*.7]);C=np.concatenate(CC)*(.42+.66*h**.7);dugum(g,'ot'+str(v),P,N,U,F,C,mt)
g.save('cimen')
