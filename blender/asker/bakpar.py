import sys;from parca import *
for n in sys.argv[1:]:
    g=glb(f'../dl/mi/{n}.glb');P=g['P'];print(n,P.min(0).round(3),P.max(0).round(3),len(g['F']),{k:(v.shape,v.mean((0,1)).round(3).tolist()) for k,v in g['tx'].items()})
    if 'boots' in n:
        for s in(1,-1):q=P[P[:,0]*s>0];t=q[q[:,1]>q[:,1].max()-.35];print(s,q.min(0).round(2),q.max(0).round(2),'konc',t.min(0).round(2),t.max(0).round(2))
    if 'helmet' in n or 'mask' in n or 'vest' in n or 'backpack' in n:
        for y in np.linspace(P[:,1].min(),P[:,1].max(),12)[:-1]:
            q=P[(P[:,1]>=y)&(P[:,1]<y+.17)];print(round(float(y),2),q[:,[0,2]].min(0).round(2),q[:,[0,2]].max(0).round(2),end=' ; ')
        print()
