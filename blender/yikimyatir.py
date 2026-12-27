# Yıkım benzetiminde kenarı üstünde dik kalan ya da havada asılı duran levhaları sonunda yere yatırır
# kullanım: yikimyatir.py <dosya.gltf.json> <levhanın yarı kalınlığı> <ilk yüksekliği bundan büyük parçalar>
import sys,json,base64,numpy as np
from scipy.spatial.transform import Rotation as R
f=sys.argv[1];KA,Y0=map(float,sys.argv[2:4]);j=json.load(open(f));u=[n['extras'] for n in j['nodes'] if n.get('extras',{}).get('kare')][0];n,K=u['n'],u['kare']
lo,hi=np.array(u['lo']),np.array(u['hi']);p=np.frombuffer(base64.b64decode(u['p']),'<u2').reshape(K,n,3)/65535*(hi-lo)+lo;q=np.frombuffer(base64.b64decode(u['q']),'<i2').reshape(K,n,4)/32767.
q=q.copy();s=p[-1].copy();N=12
for i in range(n):
    if p[0,i,1]<Y0 or np.linalg.norm(s[i]-p[0,i])<1:continue
    d=np.hypot(s[:,0]-s[i,0],s[:,2]-s[i,2]);alt=((d<1.6)&(s[:,1]<s[i,1]-.1)).sum();r=R.from_quat(q[-1,i]);v=r.apply([0,1,0])
    if alt>1 or s[i,1]<.45:continue
    dik=abs(v[1])<.8;a=v*(1 if v[1]>=0 else -1);eks=np.cross(a,[0,1,0]);L=np.linalg.norm(eks);aci=np.arccos(np.clip(a[1],-1,1));eks=eks/L if L>1e-4 else np.array([1.,0,0]);yer=KA+.03
    inis=next((k for k in range(int(np.argmax(p[:,i,1])),K) if np.abs(p[k:,i,1]-s[i,1]).max()<.15),K-1);b=min(inis,K-1-N)
    if s[i,1]>3:N2=min(K-1-b,20)
    else:N2=N
    for k in range(b,K):
        t=min(1,(k-b)/N2);e=t*t;p[k,i,1]=p[k,i,1]*(1-e)+yer*e;q[k,i]=(R.from_rotvec(eks*aci*e)*R.from_quat(q[k,i])).as_quat()
        if k and np.dot(q[k,i],q[k-1,i])<0:q[k,i]*=-1
    print(i,s[i].round(1),'dik' if dik else '', 'kare',b)
lo,hi=p.min((0,1)),p.max((0,1));u['lo'],u['hi']=[round(float(v),5) for v in lo],[round(float(v),5) for v in hi];lo,hi=np.array(u['lo']),np.array(u['hi'])
u['p']=base64.b64encode(np.clip(np.round((p-lo)/(hi-lo)*65535),0,65535).astype('<u2').tobytes()).decode();u['q']=base64.b64encode(np.round(q*32767).astype('<i2').tobytes()).decode();json.dump(j,open(f,'w'),separators=(',',':'))
