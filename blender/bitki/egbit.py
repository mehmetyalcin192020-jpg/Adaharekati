# eğrelti ve geniş yapraklı bitki: CC0 taramanın tam ağı, 2048 doku, köşelere pişmiş gölge
from ot_ortak import *
D=lambda i,n:Image.open(S+f'dl/phb/{i}/textures/{i}_{n}_2k.jpg');AL=lambda i:Image.open(S+f'dl/phb/{i}/textures/{i}_alpha_1k.png')
def hazir(i,ad,cut,**k):
    a,m=alfa(D(i,'diff'),AL(i),**k);yazd(a,ad+'_renk',88,m);yazd(np.asarray(D(i,'nor_gl').convert('RGB'))/255.,ad+'_normal',86);yazd(np.asarray(D(i,'arm').convert('RGB'))/255.*[0,1,0]+[1,0,0],ad+'_orm',80,s=1024)
    g=gltf.G();return g,g.mat(ad,ad+'_renk.webp',ad+'_normal.webp',ad+'_orm.webp',alphaMode='MASK',alphaCutoff=cut,doubleSided=True,ao=False),oku(i)
def ust(N):return N*np.where(N[:,1:2]<0,-1,1)
g,mt,r=hazir('fern_02','egrelti',.4)
for k in'abcd':
    P,F,U,_=r['fern_02_'+k]['fern_02'];P=P.copy();q=np.hypot(P[:,0],P[:,2]);R=q.max();P[:,1]+=.16*R*np.sin(np.minimum(q/R,1)*np.pi)-.10*R*(q/R)**3;N=n1(ust(vnorm(P,F))*.6+[0,.4,0]);bv=BVHTree.FromPolygons(P.tolist(),F.tolist());a=ornekle(bv,P,N,R,24);t=q/R
    dugum(g,'fern_02_'+k,P,N,U,F,np.clip((.40+.75*a**.8)*(.62+.38*np.clip(t*2.2,0,1)),0,1)[:,None]*(1+t[:,None]**2*np.array([.10,.06,-.12])),mt)
g.save('egrelti')
g,mt,r=hazir('anthurium_botany_01','bitki',.5)
for ad,k in(('a','01_a'),('b','01_b'),('c','01_c')):
    P,F,U,_=r['anthurium_botany_'+k]['anthurium_botany_01'];P=P*1.5;N=vnorm(P,F);N=n1(ust(N)*.8+[0,.25,0]);bv=BVHTree.FromPolygons(P.tolist(),F.tolist());a=ornekle(bv,P,N,.35,20,6000);dugum(g,ad+'_0',P,N,U,F,.34+.70*a,mt)
g.save('bitki')
