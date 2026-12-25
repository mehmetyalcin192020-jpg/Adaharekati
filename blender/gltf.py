import numpy as np,json,base64,os
from PIL import Image
OUT='out/models/'
class G:
    def __init__(s):s.j={'asset':{'version':'2.0','generator':'ada-harekati'},'scene':0,'scenes':[{'nodes':[]}],'nodes':[],'meshes':[],'accessors':[],'bufferViews':[],'buffers':[],'materials':[],'images':[],'textures':[],'samplers':[{'magFilter':9729,'minFilter':9987,'wrapS':10497,'wrapT':10497}],'extensionsUsed':['KHR_mesh_quantization'],'extensionsRequired':['KHR_mesh_quantization']};s.b=bytearray();s.tx={}
    def acc(s,a,typ,comp,norm=False,mm=False,target=None):
        a=np.ascontiguousarray(a);raw=a.tobytes()
        while len(s.b)%4:s.b.append(0)
        v={'buffer':0,'byteOffset':len(s.b),'byteLength':len(raw)}
        if target:v['target']=target
        s.b+=raw;s.j['bufferViews'].append(v)
        d={'bufferView':len(s.j['bufferViews'])-1,'componentType':comp,'count':len(a),'type':typ}
        if norm:d['normalized']=True
        if mm:d['min']=a.min(0).tolist();d['max']=a.max(0).tolist()
        s.j['accessors'].append(d);return len(s.j['accessors'])-1
    def tex(s,uri):
        if uri not in s.tx:s.j['images'].append({'uri':uri});s.j['textures'].append({'source':len(s.j['images'])-1,'sampler':0});s.tx[uri]=len(s.j['textures'])-1
        return {'index':s.tx[uri]}
    def mat(s,name,base=None,normal=None,orm=None,color=None,rough=1,metal=0,ao=True,**k):
        p={'metallicFactor':1 if orm else metal,'roughnessFactor':rough}
        if base:p['baseColorTexture']=s.tex(base)
        if color:p['baseColorFactor']=list(color)+[1]
        m={'name':name,'pbrMetallicRoughness':p}
        if orm:
            p['metallicRoughnessTexture']=s.tex(orm)
            if ao:m['occlusionTexture']=s.tex(orm)
        if normal:m['normalTexture']=s.tex(normal)
        m.update(k);s.j['materials'].append(m);return len(s.j['materials'])-1
    def prim(s,P,N,UV,T,mat,J=None,W=None,C=None):
        """köşe başına veriler; T: üçgenler"""
        a={'POSITION':s.acc(P.astype('<f4'),'VEC3',5126,mm=True,target=34962)}
        n=np.zeros((len(P),4),np.int8);n[:,:3]=np.round(N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)*127);s.b+=b'\0'*(-len(s.b)%4)
        a['NORMAL']=s.acc(n,'VEC3',5120,True,target=34962);s.j['bufferViews'][-1]['byteStride']=4
        if UV is not None:
            if UV.min()>=0 and UV.max()<=1:a['TEXCOORD_0']=s.acc(np.round(UV*65535).astype('<u2'),'VEC2',5123,True,target=34962)
            else:a['TEXCOORD_0']=s.acc(UV.astype('<f4'),'VEC2',5126,target=34962)
        if C is not None:
            c=np.full((len(P),4),255,np.uint8);c[:,:C.shape[1]]=np.round(np.clip(C,0,1)*255);a['COLOR_0']=s.acc(c,'VEC4',5121,True,target=34962)
        if J is not None:a['JOINTS_0']=s.acc(J.astype(np.uint8),'VEC4',5121,target=34962);a['WEIGHTS_0']=s.acc(W.astype(np.uint8),'VEC4',5121,True,target=34962)
        return {'attributes':a,'indices':s.acc(T.reshape(-1).astype('<u2' if len(P)<65536 else '<u4'),'SCALAR',5123 if len(P)<65536 else 5125,target=34963),'material':mat}
    def node(s,name,prims=None,root=True,**k):
        n={'name':name,**k}
        if prims:s.j['meshes'].append({'name':name,'primitives':prims});n['mesh']=len(s.j['meshes'])-1
        s.j['nodes'].append(n);i=len(s.j['nodes'])-1
        if root:s.j['scenes'][0]['nodes'].append(i)
        return i
    def save(s,name):
        s.j['buffers']=[{'byteLength':len(s.b),'uri':'data:application/octet-stream;base64,'+base64.b64encode(bytes(s.b)).decode()}]
        j={k:v for k,v in s.j.items() if v!=[]};f=OUT+name+'.gltf.json';json.dump(j,open(f,'w'),separators=(',',':'));print(name,os.path.getsize(f)//1024,'KB')
def weld(*cols):
    """üçgen köşelerini (T*3,k) eşsiz köşelere indir -> indeksler, ilk örnek"""
    key=np.concatenate([np.round(c.reshape(len(c),-1),5) for c in cols],1);_,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);return first,inv.reshape(-1,3)
def webp(im,name,size=None,q=82,mode='RGB'):
    if isinstance(im,str):im=Image.open(im)
    if isinstance(im,np.ndarray):im=Image.fromarray(np.clip(im,0,255).astype(np.uint8))
    im=im.convert(mode)
    if size and im.size!=(size if isinstance(size,tuple) else (size,size)):im=im.resize(size if isinstance(size,tuple) else (size,size),Image.LANCZOS)
    im.save(OUT+name+'.webp',quality=q,method=6);return name+'.webp'
def glbtex(path):
    import struct,io
    b=open(path,'rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);o=20+n+8;r={}
    for i in j['images']:
        v=j['bufferViews'][i['bufferView']];r[i['name']]=Image.open(io.BytesIO(b[o+v.get('byteOffset',0):o+v.get('byteOffset',0)+v['byteLength']]))
    return r
