# Son paketleme (kayıpsız): buffers[0].d (base64) -> .e (zopfli + 13 bit/2 karakter metin), gömülü ışık haritası isik -> isikE; hep birlikte yüklenen küçük modelleri tek dosyada toplar.
# sikistir.py'den sonra çalışır; oyun src/isci.js içinde açar. Gerekir: pip install zopfli
import json, base64, zlib, glob, os, sys
from multiprocessing import Pool
import numpy as np, zopfli.zlib as zz
KOK = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public', 'assets')
ALF = np.frombuffer(bytes(c for c in range(32, 127) if c not in (34, 92)), 'u1')  # JSON içinde kaçış istemeyen 93 karakter
GRUP = {'silah_al': ['mp40', 'kar98', 'mg42'], 'silah_ja': ['type96', 'type99', 'type100'], 'silah_abd': ['thompson', 'm1897'], 'silah_ing': ['sten', 'enfield'], 'silah_sov': ['ppsh', 'mosin'], 'cam': ['cam1', 'cam2']}
def yaz(b):
    k = np.unpackbits(np.frombuffer(b, 'u1')); k = np.concatenate([k, np.zeros(-len(k) % 13, 'u1')]).reshape(-1, 13); v = k @ (1 << np.arange(12, -1, -1)); return np.stack([ALF[v // 93], ALF[v % 93]], 1).tobytes().decode()
def oku(s):
    c = np.frombuffer(s.encode(), 'u1').astype(int); v = c - 32 - (c > 34) - (c > 92); v = v[::2] * 93 + v[1::2]; k = ((v[:, None] >> np.arange(12, -1, -1)) & 1).astype('u1').ravel(); return np.packbits(k[:len(k) // 8 * 8]).tobytes()
def donustur(j):
    B = j['buffers'][0]
    if 'd' in B:
        z = base64.b64decode(B.pop('d')); r = zlib.decompress(z); q = zz.compress(r, numiterations=5 if len(r) > 2e6 else 12); q = q if len(q) < len(z) else z; assert zlib.decompress(q) == r; B['e'] = yaz(q); assert oku(B['e'])[:len(q)] == q; B['n'] = len(q)
    if 'isik' in j: b = base64.b64decode(j.pop('isik')); j['isikE'] = yaz(b); j['isikN'] = len(b); assert oku(j['isikE'])[:len(b)] == b
    return j
def is_(f):
    a = os.path.getsize(f); j = json.load(open(f)); j = donustur(j) if 'buffers' in j else {k: donustur(v) for k, v in j.items()}; json.dump(j, open(f, 'w'), separators=(',', ':'), ensure_ascii=False); return a, os.path.getsize(f)
if __name__ == '__main__':
    F = sorted(glob.glob(KOK + '/*/*.gltf.json') + [f for f in glob.glob(KOK + '/story/silah_*.json') + glob.glob(KOK + '/story/cam.json')], key=os.path.getsize, reverse=True)
    with Pool(int(os.environ.get('IS', 4))) as p: R = p.map(is_, F, 1)
    print(len(F), 'dosya', round(sum(a for a, _ in R) / 1e6, 1), '->', round(sum(b for _, b in R) / 1e6, 1), 'MB')
    for g, L in GRUP.items():
        P = [f'{KOK}/story/{n}.gltf.json' for n in L]
        if all(map(os.path.exists, P)): json.dump({n: json.load(open(p)) for n, p in zip(L, P)}, open(f'{KOK}/story/{g}.json', 'w'), separators=(',', ':'), ensure_ascii=False); [os.remove(p) for p in P]
