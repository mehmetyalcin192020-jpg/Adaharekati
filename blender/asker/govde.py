# MakeHuman (CC0) taban ağı -> askerin çıplak gövdesi: anatomik oranlar, 21 kemiğe ağırlık, silah kavrayan parmaklar
import numpy as np,json,sys,os
D=__import__('os').environ.get('CALISMA','.')+'/dl/mh/makehuman/data/'
def base():
    V=[];VT=[];F=[];FT=[];G=[];cur=''
    for l in open(D+'3dobjs/base.obj'):
        s=l.split()
        if not s:continue
        if s[0]=='v':V.append([float(x) for x in s[1:4]])
        elif s[0]=='vt':VT.append([float(x) for x in s[1:3]])
        elif s[0]=='g':cur=s[1]
        elif s[0]=='f':q=[tuple(int(k)-1 for k in t.split('/')[:2]) for t in s[1:]];F.append([a for a,_ in q]);FT.append([b for _,b in q]);G.append(cur)
    return np.array(V),np.array(VT),F,FT,np.array(G)
def tgt(p,n):
    d=np.zeros((n,3))
    for l in open(D+'targets/'+p+'.target'):
        if l[0]!='#' and l.strip():a=l.split();d[int(a[0])]=[float(x) for x in a[1:4]]
    return d
E_='expression/units/caucasian/'
ORT={'macrodetails/caucasian-male-young':1.}
TIP={
 'rusher':{**ORT,'macrodetails/universal-male-young-averagemuscle-averageweight':.6,'macrodetails/universal-male-young-maxmuscle-averageweight':.4,'head/head-rectangular':.45,'head/head-age-incr':.35,E_+'eyebrows-left-down':.5,E_+'eyebrows-right-down':.5,E_+'mouth-compression':.3,E_+'eye-left-opened-up':.3,E_+'eye-right-opened-up':.3,'nose/nose-hump-incr':.35,'cheek/l-cheek-bones-incr':.4,'cheek/r-cheek-bones-incr':.4},
 'gunner':{**ORT,'macrodetails/universal-male-young-averagemuscle-averageweight':.5,'macrodetails/universal-male-young-maxmuscle-averageweight':.5,'head/head-oval':.6,'head/head-fat-decr':.5,'head/head-age-incr':.55,E_+'eyebrows-left-down':.45,E_+'eyebrows-right-down':.45,E_+'mouth-compression':.35,E_+'eye-left-opened-up':.4,E_+'eye-right-opened-up':.4,'chin/chin-prominent-incr':.3},
 'heavy':{**ORT,'macrodetails/universal-male-young-maxmuscle-averageweight':.75,'macrodetails/universal-male-young-maxmuscle-maxweight':.25,'head/head-square':.5},
 'boss':{**ORT,'macrodetails/universal-male-young-maxmuscle-averageweight':1.,'head/head-square':.55,'head/head-age-incr':1.1,E_+'eyebrows-left-down':.6,E_+'eyebrows-right-down':.6,E_+'mouth-compression':.45,E_+'eye-left-opened-up':.35,E_+'eye-right-opened-up':.35,'chin/chin-width-incr':.6,'chin/chin-prominent-incr':.5,'cheek/l-cheek-bones-incr':.6,'cheek/r-cheek-bones-incr':.6,'nose/nose-scale-horiz-incr':.3},
}
GOVDE_={k:v for k,v in TIP['gunner'].items() if k.startswith('macro')}
TIP['al']={**GOVDE_,'head/head-rectangular':.5,'head/head-age-incr':.6,E_+'eyebrows-left-down':.5,E_+'eyebrows-right-down':.5,E_+'mouth-compression':.35,E_+'eye-left-opened-up':.35,E_+'eye-right-opened-up':.35,'chin/chin-prominent-incr':.35,'cheek/l-cheek-bones-incr':.4,'cheek/r-cheek-bones-incr':.4}
TIP['ja']={**GOVDE_,'head/head-oval':.4,'head/head-age-incr':.35,E_+'eyebrows-left-down':.4,E_+'eyebrows-right-down':.4,E_+'mouth-compression':.3,E_+'eye-left-opened-up':.25,E_+'eye-right-opened-up':.25}
NAMES=['hips','spine','chest','neck','head']+[b+k for k in 'LR' for b in('clav','ua','fa','hand','th','sh','ft','toe')]
PAR={'hips':None,'spine':'hips','chest':'spine','neck':'chest','head':'neck'}
for k in 'LR':PAR.update({'clav'+k:'chest','ua'+k:'clav'+k,'fa'+k:'ua'+k,'hand'+k:'fa'+k,'th'+k:'hips','sh'+k:'th'+k,'ft'+k:'sh'+k,'toe'+k:'ft'+k})
IX={n:i for i,n in enumerate(NAMES)}
def esle(b):
    """MakeHuman kemiği -> [(bizim kemik, pay)]"""
    k=b[-1] if b[-2:] in('.L','.R') else '';n=b[:-2] if k else b
    if n in('root','pelvis'):return[('hips',1)]
    if n=='spine05':return[('hips',.65),('spine',.35)]
    if n=='spine04':return[('spine',.9),('hips',.1)]
    if n=='spine03':return[('spine',.55),('chest',.45)]
    if n in('spine02','spine01','breast'):return[('chest',1)]
    if n=='neck01':return[('neck',.65),('chest',.35)]
    if n=='neck02':return[('neck',1)]
    if n=='neck03':return[('neck',.45),('head',.55)]
    if n=='clavicle':return[('clav'+k,1)]
    if n=='shoulder01':return[('clav'+k,.45),('ua'+k,.55)]
    if n.startswith('upperarm'):return[('ua'+k,1)]
    if n.startswith('lowerarm'):return[('fa'+k,1)]
    if n=='wrist' or n.startswith('metacarpal') or n.startswith('finger'):return[('hand'+k,1)]
    if n.startswith('upperleg'):return[('th'+k,1)]
    if n.startswith('lowerleg'):return[('sh'+k,1)]
    if n=='foot':return[('ft'+k,1)]
    if n.startswith('toe'):return[('toe'+k,1)]
    return[('head',1)]
def rot(ax,a):
    ax=ax/np.linalg.norm(ax);K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def govde(tip,kavra=True):
    V,VT,F,FT,G=base();P=V.copy()
    for k,w in TIP[tip].items():
        if os.path.exists(D+'targets/'+k+'.target'):P+=w*tgt(k,len(V))
        else:print('yok',k)
    if tip=='ja': # yalnızca baş: beden aynı kalsın ki giysi otursun
        d=tgt('macrodetails/asian-male-young',len(V))-tgt('macrodetails/caucasian-male-young',len(V));y=P[:,1]/10;t=np.clip((y-.66)/.05,0,1)[:,None];h=y>.75;P+=(d-d[h].mean(0))*t*.9
    if tip!='heavy':
        for k,w in(('nose/nose-scale-depth-decr',.75),('nose/nose-scale-vert-decr',.25),('nose/nose-point-up',.2)):P+=w*tgt(k,len(V))
    P/=10;sk=json.load(open(D+'rigs/default.mhskel'));wt=json.load(open(D+'rigs/default_weights.mhw'))['weights'];J={k:P[v].mean(0) for k,v in sk['joints'].items()};B=sk['bones']
    hd=lambda b:J[B[b]['head']];tl=lambda b:J[B[b]['tail']]
    W=np.zeros((len(P),21));Wm={}
    for b,l in wt.items():
        a=np.array(l);i=a[:,0].astype(int);Wm[b]=(i,a[:,1])
        for n,p in esle(b):W[i,IX[n]]+=a[:,1]*p
    H={'hips':(hd('pelvis.L')+hd('pelvis.R'))/2,'spine':hd('spine04'),'chest':hd('spine02'),'neck':hd('neck01'),'head':hd('head')};T={'hips':H['spine'],'spine':H['chest'],'chest':H['neck'],'neck':H['head'],'head':H['head']+[0,.2,0]}
    for k in 'LR':
        q='.'+k;H.update({'clav'+k:hd('clavicle'+q),'ua'+k:hd('upperarm01'+q),'fa'+k:hd('lowerarm01'+q),'hand'+k:hd('wrist'+q),'th'+k:hd('upperleg01'+q),'sh'+k:hd('lowerleg01'+q),'ft'+k:hd('foot'+q),'toe'+k:(hd('toe2-1'+q)+hd('toe3-1'+q))/2})
        T.update({'clav'+k:H['ua'+k],'ua'+k:H['fa'+k],'fa'+k:H['hand'+k],'hand'+k:tl('finger3-3'+q),'th'+k:H['sh'+k],'sh'+k:H['ft'+k],'ft'+k:H['toe'+k],'toe'+k:tl('toe2-3'+q)})
    # avuç yönü: bilekten orta parmağa doğrultu ile el tarağı genişliğinin dik çarpımı
    pal={}
    for k in 'LR':
        q='.'+k;f=hd('finger3-1'+q)-hd('wrist'+q);f/=np.linalg.norm(f);w=hd('finger2-1'+q)-hd('finger5-1'+q);n=np.cross(f,w) if k=='L' else np.cross(w,f);n-=f*(n@f);n/=np.linalg.norm(n);pal[k]=(f,n)
    if kavra: # parmakları kabzayı saracak kadar bük
        for k in 'LR':
            f,n=pal[k];side=np.cross(f,n);side/=np.linalg.norm(side);q='.'+k
            t=hd('finger1-2'+q)-hd('wrist'+q)
            # bükülme ekseni: pozitif açı parmağı avuca (n yönüne) götürür
            CUR={'R':{2:(.42,.42,.2),3:(1.0,1.12,.6),4:(1.05,1.15,.62),5:(1.05,1.15,.6)},'L':{2:(.72,.8,.45),3:(.78,.85,.48),4:(.82,.88,.5),5:(.86,.88,.5)}}[k]
            Q=P.copy();acc=np.zeros((len(P),3));sw=np.zeros(len(P))
            for fi in range(1,6):
                M=np.eye(4);ax=side.copy()
                if fi==1:
                    d=tl('finger1-3'+q)-hd('finger1-2'+q);d/=np.linalg.norm(d);ax=np.cross(d,n);ax/=np.linalg.norm(ax);c=(.22,.38,.42)
                else:c=CUR[fi]
                for j in range(1,4):
                    b=f'finger{fi}-{j}{q}';o=hd(b);a=c[j-1];Rm=rot(ax,a)
                    if Rm@(-0+ (tl(b)-o))@n<(tl(b)-o)@n:Rm=rot(ax,-a)
                    L=np.eye(4);L[:3,:3]=Rm;L[:3,3]=o-Rm@o;M=M@L;i,w=Wm[b];acc[i]+=w[:,None]*((P[i]@M[:3,:3].T)+M[:3,3]);sw[i]+=w
            P=acc+P*(1-sw)[:,None]
    y0=P[[v for f,g in zip(F,G) if g=='body' for v in f]][:,1].min()
    return dict(P=P,VT=VT,F=F,FT=FT,G=G,W=W/np.maximum(W.sum(1,keepdims=True),1e-9),H=np.array([H[n] for n in NAMES]),T=np.array([T[n] for n in NAMES]),pal=pal,y0=y0)
if __name__=='__main__':
    for t in TIP:
        g=govde(t);b=np.unique([v for f,q in zip(g['F'],g['G']) if q=='body' for v in f]);q=g['P'][b];print(t,'boy',np.ptp(q[:,1]).round(3),'alt',g['y0'].round(3),'gen',np.ptp(q[:,0]).round(3));
        if t=='rusher':
            for n,h in zip(NAMES,g['H']):print(n,h.round(3),end=' | ')
            print({k:[x.round(2) for x in v] for k,v in g['pal'].items()},len(b))
