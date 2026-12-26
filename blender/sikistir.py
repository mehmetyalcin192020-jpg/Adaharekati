# Model dosyalarındaki köşe verisini sıkıştırır: buffers[0].uri / .z -> buffers[0].d ; oyun isci.js içinde açar
# Konumlar 16 bite indirilir (1 m'lik modelde 0,015 mm), kalan her şey kayıpsızdır: sütunlara ayır, ardışık fark al, bayt düzlemlerine böl, zlib
import json, base64, zlib, glob, os, sys
import numpy as np
KOK = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public', 'assets')
CT = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
def paket(j):
    B = j['buffers'][0]
    if 'd' in B: return False
    b = zlib.decompress(base64.b64decode(B.pop('z'))) if 'z' in B else base64.b64decode(B.pop('uri').split(',')[1]); poz = {p['attributes']['POSITION'] for m in j['meshes'] for p in m['primitives']}; kod = []; out = []
    for i, a in enumerate(j['accessors']):
        v = j['bufferViews'][a['bufferView']]; t = np.dtype(CT[a['componentType']]); c = NC[a['type']]; n = a['count']; s = v.get('byteStride') or t.itemsize * c; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); c = s // t.itemsize; b = b + b'\0' * max(0, o + n * s - len(b)); assert s == t.itemsize * c and (i not in poz or c == 3), 'aralıklı veri'
        x = np.frombuffer(b, t, n * c, o).reshape(n, c)
        if i in poz:
            lo, hi = x.min(0).astype(float), x.max(0).astype(float); k = np.maximum((hi - lo) / 65535, 1e-12); x = np.round((x - lo) / k).astype('<u2'); a['min'], a['max'] = lo.tolist(), hi.tolist(); e = ['q', o, n, c, 2, lo.tolist(), k.tolist()]
        else: e = ['f' if t.kind == 'f' else 'd', o, n, c, t.itemsize]
        w = e[4]
        if e[0] != 'f': x = x.astype(f'<u{w}') if t.kind != 'i' else x.view(f'<u{w}'); y = np.concatenate([x[:1], x[1:] - x[:-1]]) # taşma sarar
        else: y = x
        if e[0] != 'f' and w > 1: g = y.astype(f'<i{w}'); y = ((g << 1) ^ (g >> (8 * w - 1))).astype(f'<u{w}') # zikzak
        p = np.ascontiguousarray(y).view('u1').reshape(n, c, w); out += [p[:, q, r].tobytes() for q in range(c) for r in range(w)]; kod.append(e)
    z = zlib.compressobj(9, zlib.DEFLATED, 15, 9); B.pop('uri', 0); B['d'] = base64.b64encode(z.compress(b''.join(out)) + z.flush()).decode(); B['kod'] = kod; B['byteLength'] = len(b); return True
if __name__ == '__main__':
    once = sonra = 0
    for f in sorted(glob.glob(os.path.join(KOK, '*', '*.gltf.json')) or glob.glob(os.path.join(KOK, '*.gltf.json'))):
        j = json.load(open(f)); once += os.path.getsize(f)
        if paket(j): json.dump(j, open(f, 'w'), separators=(',', ':'))
        sonra += os.path.getsize(f)
    print(round(once / 1e6, 1), '->', round(sonra / 1e6, 1), 'MB')
