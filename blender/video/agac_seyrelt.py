"""agac_seyrelt.py <ad> <oran>: Poly Haven ağacının iğnelerini seyreltir (kalan iğneler yüzey alanı korunacak kadar büyür), köşe renklerini atar. Bellek ve çizim süresi için."""
import sys, json, os, numpy as np
from numba import njit
from vk import PH
ad, or_ = sys.argv[1], float(sys.argv[2]); p = f'{PH}/m_{ad}/{ad}.gltf'
if not os.path.exists(p + '.asil'): os.link(p, p + '.asil'); 
g = json.load(open(p + '.asil')); B = [np.memmap(f"{PH}/m_{ad}/{b['uri']}", 'u1', 'r') for b in g['buffers']]; T = {5126: '<f4', 5125: '<u4', 5123: '<u2', 5121: 'u1'}; N = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
@njit
def bagli(n, F):
    p = np.arange(n)
    def_ = 0
    for t in range(len(F)):
        for k in (1, 2):
            a = F[t, 0]; b = F[t, k]
            while p[a] != a: p[a] = p[p[a]]; a = p[a]
            while p[b] != b: p[b] = p[p[b]]; b = p[b]
            if a != b: p[max(a, b)] = min(a, b)
    for i in range(n):
        a = i
        while p[a] != a: a = p[a]
        p[i] = a
    return p
def al(i):
    a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; t = np.dtype(T[a['componentType']]); n = N[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride', 0) or n * t.itemsize
    assert st == n * t.itemsize; return np.frombuffer(B[v['buffer']][o:o + st * a['count']].tobytes(), t).reshape(a['count'], n)
D = []; V = []; A = []; of = 0
def koy(x, tip, hedef):
    global of
    b = x.tobytes(); b += b'\0' * (-len(b) % 4); V.append({'buffer': 0, 'byteOffset': of, 'byteLength': len(b), 'target': hedef}); D.append(b); of += len(b); a = {'bufferView': len(V) - 1, 'componentType': 5125 if x.dtype.kind == 'u' else 5126, 'count': len(x), 'type': tip}
    if tip == 'VEC3': a['min'] = x.min(0).tolist(); a['max'] = x.max(0).tolist()
    A.append(a); return len(A) - 1
r = np.random.default_rng(1); t0 = t1 = 0
for m in g['meshes']:
    for q in m['primitives']:
        F = al(q['indices']).reshape(-1, 3).astype('u4'); t = q['attributes']; P = al(t['POSITION']).astype('<f4').copy(); K = {k: al(t[k]).astype('<f4') for k in ('NORMAL', 'TEXCOORD_0') if k in t}; t0 += len(F)
        if len(F) > 300000:
            # aynı yerdeki köşeleri birleştirip parçaları bul
            _, tek = np.unique(np.round(P * 2e4).astype('i4').view('i4,i4,i4').ravel(), return_inverse=True); kok = bagli(tek.max() + 1, tek[F].astype('i8')); _, par = np.unique(kok, return_inverse=True); par = par[tek]; n = par.max() + 1
            kal = r.random(n) < or_; c = np.bincount(par, minlength=n).clip(1); M = np.stack([np.bincount(par, P[:, k], n) / c for k in range(3)], 1).astype('f4'); s = min(1.9, or_ ** -.5 * .92); P = M[par] + (P - M[par]) * s; F = F[kal[par[F[:, 0]]]]; print(q['material'], 'parça', n, 'büyütme', round(s, 2))
        u, F = np.unique(F, return_inverse=True); F = F.reshape(-1, 3).astype('<u4'); t1 += len(F); q['attributes'] = {'POSITION': koy(P[u], 'VEC3', 34962), **{k: koy(x[u], 'VEC3' if k == 'NORMAL' else 'VEC2', 34962) for k, x in K.items()}}; q['indices'] = koy(F.reshape(-1, 1), 'SCALAR', 34963)
b = b''.join(D); open(f'{PH}/m_{ad}/hafif.bin', 'wb').write(b); g['buffers'] = [{'uri': 'hafif.bin', 'byteLength': len(b)}]; g['bufferViews'] = V; g['accessors'] = A; os.remove(p); json.dump(g, open(p, 'w')); print(ad, t0, '->', t1, len(b) >> 20, 'MB')
