from ot_ortak import *
D=lambda i,n:Image.open(S+f'dl/phb/{i}/textures/{i}_{n}_2k.jpg');AL=lambda i:Image.open(S+f'dl/phb/{i}/textures/{i}_alpha_1k.png')
# ---- çalı: searsia (3 boy)
i='searsia_lucida';r=oku(i);g=gltf.G();a,m=alfa(D(i,'diff'),AL(i));yazd(a,'cali_renk',88,m);yazd(np.asarray(D(i,'nor_gl').convert('RGB'))/255.,'cali_normal',86);yazd(np.asarray(D(i,'arm').convert('RGB'))/255.*[0,1,0]+[1,0,0],'cali_orm',80,s=1024)
kw=dict(ao=False);mt=[g.mat('cali_govde','cali_renk.webp','cali_normal.webp','cali_orm.webp',**kw),g.mat('cali','cali_renk.webp','cali_normal.webp','cali_orm.webp',alphaMode='MASK',alphaCutoff=.5,doubleSided=True,**kw)]
for ad,k,boy in(('a','c',1.72),('b','b',1.55),('c','d',1.45)):
    q=r[f'{i}_{k}_LOD0'];P0,F0,U0,_=q[i];Py,Fy,Uy,_=q[i+'_leaves'];Pt,Ft,Ut,_=q[i+'_twigs'];K=boy/Py[:,1].max();P1,F1,U1,N1=seyrelt(P0,F0,U0,7000);g_=np.random.default_rng(4);L,FL,UL,_=yapraklar(Py,Fy,Uy,None,3,1.28)
    t=ada(Pt,Ft);P2,F2,U2,_=yapraklar(Pt,Ft,Ut,None,4,1.) if 0 else (Pt[Ft].reshape(-1,3),np.arange(len(Ft)*3).reshape(-1,3),Ut[Ft].reshape(-1,2),None)
    m=L.mean(0);A=np.r_[P1,L,P2];FF=np.r_[F1,FL+len(P1),F2+len(P1)+len(L)];bv=BVHTree.FromPolygons(A.tolist(),FF.tolist())
    def nr(X,F):N=vnorm(X,F);ta=n1((X-m*[1,.55,1])*[1,1.1,1]);return n1(np.where(((N*ta).sum(1)>0)[:,None],N,-N)*.55+ta*.75+[0,.2,0])
    NL,N2=nr(L,FL),nr(P2,F2);a1=ornekle(bv,P1,N1,.6);a2=ornekle(bv,np.r_[L,P2],np.r_[NL,N2],.7,18,8000);ton=np.r_[np.repeat(g_.normal(1,.10,len(L)//6),6),np.ones(len(P2))]
    print(ad,'yaprak',len(L)//6);dugum(g,ad+'_0',P1*K,N1,U1,F1,.36+.66*a1,mt[0]);dugum(g,ad+'_1',np.r_[L,P2]*K,np.r_[NL,N2],np.r_[UL,U2],np.r_[FL,F2+len(L)],(.34+.76*a2)*ton,mt[1])
g.save('cali')
