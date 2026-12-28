# Yıkımın sonunda yürünecek geçidi açar: verilen dikdörtgene düşen iri parçalar dururken enkaza gömülür, üst yüzleri basamak yüksekliğinde kalır
# kullanım: yikimkoridor.py <dosya.gltf.json> <x0> <x1> <z0> <z1> <en çok üst yükseklik>   (yikimduzelt.py'den önce)
import sys,json,base64,numpy as np
f=sys.argv[1];X0,X1,Z0,Z1,Y=map(float,sys.argv[2:7]);j=json.load(open(f));u=[n['extras'] for n in j['nodes'] if n.get('extras',{}).get('kare')][0];n,K=u['n'],u['kare']
lo,hi=np.array(u['lo']),np.array(u['hi']);p=np.frombuffer(base64.b64decode(u['p']),'<u2').reshape(K,n,3)/65535*(hi-lo)+lo;say=0
top={}
for i,b in zip(u.pop('kp'),u['kutu']):top.setdefault(i,[]).append(b)
for i,bl in top.items():
    b=[min(q[k] for q in bl) for k in range(3)]+[max(q[k] for q in bl) for k in range(3,6)]
    if b[3]<X0 or b[0]>X1 or b[5]<Z0 or b[2]>Z1 or b[4]<=Y:continue
    d=b[4]-Y*(.55+.45*((i*7)%10)/10);h=np.abs(np.diff(p[:,i],axis=0)).sum(1);son=int(np.nonzero(h>.02)[0].max())+1 if (h>.02).any() else K-1;b0=max(0,min(son,K-6)-14);t=np.clip((np.arange(K)-b0)/max(1,min(son,K-6)-b0),0,1);p[:,i,1]-=d*t*t;say+=1
    for q in bl:q[1]=round(q[1]-d,2);q[4]=round(q[4]-d,2)
lo,hi=p.min((0,1)),p.max((0,1));u['lo'],u['hi']=[round(float(v),5) for v in lo],[round(float(v),5) for v in hi];lo,hi=np.array(u['lo']),np.array(u['hi']);u['p']=base64.b64encode(np.clip(np.round((p-lo)/(hi-lo)*65535),0,65535).astype('<u2').tobytes()).decode();json.dump(j,open(f,'w'),separators=(',',':'));print(f.split('/')[-1],'gömülen',say)
