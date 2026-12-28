# Yıkım benzetiminden çıkan tek tük kaçak parçayı düzeltir: çok uzağa savrulanın yatay yolu kısaltılır, sonunda hâlâ havada olan enkazın içine alınır
# kullanım: yikimduzelt.py <dosya.gltf.json> <x sınırı> <z ileri sınırı> <z geri sınırı>
import sys,json,base64,numpy as np
f=sys.argv[1];X,Z1,Z0=map(float,sys.argv[2:5]);j=json.load(open(f));u=[n['extras'] for n in j['nodes'] if n.get('extras',{}).get('kare')][0];n,K=u['n'],u['kare']
lo,hi=np.array(u['lo']),np.array(u['hi']);p=np.frombuffer(base64.b64decode(u['p']),'<u2').reshape(K,n,3)/65535*(hi-lo)+lo;say=0;u.pop('kp',None)
for i in range(n):
    q=p[:,i];son=q[-1];hiz=np.abs(q[-1]-q[-6]).max()
    if son[1]>1.2 and hiz>.25:q[int(np.argmax(q[:,1])):]=p[-1,(i+1)%n]*[1,.3,1];say+=1;continue
    d=son-q[0];k=1
    for c,a,b in((0,-X,X),(2,Z0,Z1)):
        if son[c]>b and d[c]>0:k=min(k,max(.15,(b-q[0][c])/d[c]))
        if son[c]<a and d[c]<0:k=min(k,max(.15,(a-q[0][c])/d[c]))
    if k<1:
        for c in(0,2):q[:,c]=q[0,c]+(q[:,c]-q[0,c])*k
        say+=1
lo,hi=p.min((0,1)),p.max((0,1));u['lo'],u['hi']=[round(float(v),5) for v in lo],[round(float(v),5) for v in hi];lo,hi=np.array(u['lo']),np.array(u['hi']);u['p']=base64.b64encode(np.clip(np.round((p-lo)/(hi-lo)*65535),0,65535).astype('<u2').tobytes()).decode();
def temiz(b):return b[0]>-X-1.5 and b[3]<X+1.5 and b[2]>Z0-1.5 and b[5]<Z1+1.5 and not(b[1]>4.6 and b[2]>1)
b0=len(u['kutu']);u['kutu']=[b for b in u['kutu'] if temiz(b)];json.dump(j,open(f,'w'),separators=(',',':'));print(f.split('/')[-1],'düzeltilen',say,'kutu',b0,'->',len(u['kutu']))
