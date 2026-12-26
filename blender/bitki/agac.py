from ot_ortak import *
D=lambda i,n:Image.open(S+f'dl/phb/{i}/textures/{i}_{n}_2k.jpg')
def tek(i,ad,boy,oran,buy,kadran):
    """bir ağaç: gövde + ince dallar (tek doku) ve yapraklar"""
    r=oku(i)[i+'_LOD0'];g_=np.random.default_rng(5);Pg,Fg,Ug,_=r[i];Pd,Fd,Ud,_=r[i+'_branches'];Py,Fy,Uy,_=r[i+'_leaves'];K=boy/Py[:,1].max()
    td=ada(Pd,Fd);nd=td.max()+1;cd=np.stack([np.bincount(td,Pd[Fd].mean(1)[:,a],nd) for a in range(3)],1)/np.bincount(td)[:,None];ty=ada(Py,Fy);ny=ty.max()+1;cy=np.stack([np.bincount(ty,Py[Fy].mean(1)[:,a],ny) for a in range(3)],1)/np.bincount(ty)[:,None]
    sd=np.bincount(td);tut=g_.random(nd)<np.where(sd>90,oran*1.15,oran*.85);yk=cKDTree(Pd[Fd[:,0]]).query(cy)[1];sec=np.flatnonzero(tut[td[yk]]);print(ad,'yaprak',len(sec),'/',ny,'dal',tut.sum(),'/',nd,flush=True)
    P1,F1,U1,N1=seyrelt(Pg,Fg,Ug,6500);k=tut[td];P2,F2,U2,N2=seyrelt(Pd,Fd[k],Ud,15000 if ad!='c' else 13000)
    # yapraksız kalan bölge olmasın: gövde dokusu 2x2 kadranda
    kx,ky=kadran;U1=np.clip(U1,0,1)*.5+[kx*.5,ky*.5];U2=np.clip(U2,0,1)*.5+[.5,.5]
    L,FL,UL,ok=yapraklar(Py,Fy,Uy,sec,3,buy);N=vnorm(L,FL);m=Py.mean(0);ta=n1((L-m*[1,.8,1])*[1,1.1,1]);NL=n1(np.where(((N*ta).sum(1)>0)[:,None],N,-N)*.55+ta*.75+[0,.18,0])
    A=np.concatenate([P1,P2,L]);FF=np.concatenate([F1,F2+len(P1),FL+len(P1)+len(P2)]);bv=BVHTree.FromPolygons(A.tolist(),FF.tolist());ag=ornekle(bv,np.r_[P1,P2],np.r_[N1,N2],1.3);c1=L.reshape(-1,6,3).mean(1);ay=ornekle(bv,c1,ta.reshape(-1,6,3).mean(1),1.5,22,7000);ay=np.repeat(ay,6);ton=np.repeat(g_.normal(1,.09,len(c1)),6)
    rk=np.repeat(g_.random((len(c1),1)),6,0);C=(.34+.72*ay)[:,None]*ton[:,None]*(np.array([1,1,1])*(1-rk*.25)+np.array([1.12,1.02,.72])*rk*.25);G=np.r_[.40+.62*ag]
    return [(ad+'_0',np.r_[P1,P2]*K,np.r_[N1,N2],np.r_[U1,U2],np.r_[F1,F2+len(P1)],G,0),(ad+'_1',L*K,NL,UL,FL,C,1)]
A=[('island_tree_01','a',4.1,.32,2.1,(0,0)),('island_tree_02','b',3.1,.42,1.95,(1,0)),('island_tree_03','c',2.9,.24,2.3,(0,1))]
if sys.argv[1]=='doku':
    R=2048;i='island_tree_01_leaves'.replace('_leaves','');im=D(i,'leaves_diff');a,m=alfa(im);a=srgb(lin(a)*np.array([1.18,1.22,1.05]));yazd(np.clip(a,0,1),'agac_renk',90,m);yazd(np.asarray(D(i,'leaves_nor_gl').convert('RGB'))/255.,'agac_normal',88);o=np.asarray(D(i,'leaves_arm').convert('RGB'))/255.;o=o.copy();o[...,0]=1;o[...,1]=np.clip(o[...,1]*.92,.38,1);o[...,2]=0;yazd(o,'agac_orm',82,s=1024)
    for n,q in(('diff','renk'),('nor_gl','normal'),('arm','orm')):
        o=Image.new('RGB',(4096,4096))
        for i,x,y in(('island_tree_01',0,0),('island_tree_02',1,0),('island_tree_03',0,1)):o.paste(D(i,n).convert('RGB'),(x*2048,y*2048))
        o.paste(D('island_tree_01','branches_'+n).convert('RGB'),(2048,2048));yazd(np.asarray(o)/255.,'agac_govde_'+q,86,s=4096 if n!='arm' else 1024)
else:
    k=int(sys.argv[1]);import pickle;pickle.dump(tek(*A[k]),open(f'agac{k}.pkl','wb'))
