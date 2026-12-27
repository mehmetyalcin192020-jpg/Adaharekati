"""Bina ışığı: binalar.py ile kurulan her binaya Cycles ile lamba ve gök ışığı pişirir (gölge ve duvardan seken ışık dahil).
Geniş düz yüzeyler ışık haritasından, küçük ve kıvrık parçalar köşe verisinden okunur.
Çıktı bn<no>.gltf.json: TEXCOORD_1 (harita yeri; x>0.999 ise köşe verisi), _isik (köşe: lamba rgb + gök), "isik" (webp: sol lamba, sağ gök).
python isik.py [no...] [--hizli]"""
import sys, os, time, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np, json, base64, zlib
from PIL import Image
from scipy import ndimage as nd
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
import binalar as B
from yapi import rgb
KARE, TAVAN, SPP = 1280 if 'anapisir' in sys.argv[0] else 1024, 12., (16 if "anapisir" in sys.argv[0] else 24) if '--hizli' not in sys.argv else 4
OUT = os.environ.get('CIKTI', B.TEXD)

def yuzler(me):
    n = len(me.polygons); g = lambda a, k, t=np.float32: (lambda r: (me.polygons.foreach_get(a, r), r)[1])(np.zeros(n * k, t)).reshape(n, k) if k > 1 else (lambda r: (me.polygons.foreach_get(a, r), r)[1])(np.zeros(n, t))
    return g('normal', 3), g('center', 3), g('area', 1), g('loop_start', 1, np.int32), g('loop_total', 1, np.int32), g('material_index', 1, np.int32)
def eksen(n):
    a = V((0, 0, 1)) if abs(n[2]) < .7 else V((1, 0, 0)); n = V(n); u = a.cross(n).normalized(); return np.array(u), np.array(n.cross(u))

def haritala(me, isik):
    """aynı düzlemde birbirine değen yüzler tek parça olur; raf raf yerleştirilir. Dönüş: köşe başına uv, parçalar"""
    N, C, A, ls, lt, mi = yuzler(me); co = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); vi = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi); P = co[vi]
    ok = (A > .012) & ~np.isin(mi, isik); duz = np.array([np.abs((P[a:a + b] - c) @ n).max() < .004 for a, b, c, n in zip(ls, lt, C, N)]); ok &= duz
    grup = {}
    for f in np.flatnonzero(ok): n = np.round(N[f], 2) + 0.; grup.setdefault((*n, round(float(C[f] @ N[f]) / .008)), []).append(f)
    P_ = []
    for k, F in grup.items():
        u, v = eksen(N[F[0]]); R = np.array([[*(q := np.stack([P[ls[f]:ls[f] + lt[f]] @ u, P[ls[f]:ls[f] + lt[f]] @ v], 1)).min(0), *q.max(0)] for f in F]); up = list(range(len(F)))
        def kok(i):
            while up[i] != i: up[i] = up[up[i]]; i = up[i]
            return i
        o = np.argsort(R[:, 0])
        for a in range(len(o)):
            i = o[a]
            for j in o[a + 1:]:
                if R[j, 0] > R[i, 2] + .012: break
                if R[j, 1] < R[i, 3] + .012 and R[j, 3] > R[i, 1] - .012: up[kok(i)] = kok(j)
        s = {}
        for i in range(len(F)): s.setdefault(kok(i), []).append(i)
        for l in s.values():
            r = np.r_[R[l][:, :2].min(0), R[l][:, 2:].max(0)]; al = A[[F[i] for i in l]].sum()
            if al > (.15 if KARE > 1024 else .07): P_.append(dict(f=[F[i] for i in l], u=u, v=v, r=r, n=N[F[0]], d=float(C[F[0]] @ N[F[0]])))
    yog = 48.
    while True:
        for p in P_: p['w'] = max(2, int(np.ceil((p['r'][2] - p['r'][0]) * yog)) + 1); p['h'] = max(2, int(np.ceil((p['r'][3] - p['r'][1]) * yog)) + 1)
        x = y = h = 1; tam = True
        for p in sorted(P_, key=lambda p: -p['h']):
            if x + p['w'] + 2 > KARE: x = 1; y += h + 2; h = 0
            if y + p['h'] + 1 > KARE or p['w'] + 3 > KARE: tam = False; break
            p['x'], p['y'] = x, y; x += p['w'] + 2; h = max(h, p['h'])
        if tam: break
        yog *= .94
    UV = np.full((len(me.loops), 2), 1., np.float32)
    for p in P_:
        for f in p['f']:
            q = P[ls[f]:ls[f] + lt[f]]; a = np.stack([(q @ p['u'] - p['r'][0]) / max(p['r'][2] - p['r'][0], 1e-6) * (p['w'] - 1), (q @ p['v'] - p['r'][1]) / max(p['r'][3] - p['r'][1], 1e-6) * (p['h'] - 1)], 1); UV[ls[f]:ls[f] + lt[f]] = (a + [p['x'] + .5, p['y'] + .5]) / KARE
    print('   parça', len(P_), 'yoğunluk', round(yog, 1), 'yüz', sum(len(p['f']) for p in P_), '/', len(A)); return UV, P_, P, N, C, ls, lt, vi

def noktala(X, NN, spp, ad):
    """her noktaya görünmez küçük bir üçgen koyup ışığını pişirir -> E/pi"""
    k = len(X); T = np.where(np.abs(NN[:, 2:3]) < .7, [[0, 0, 1.]], [[1., 0, 0]]); a = np.cross(T, NN); a /= np.linalg.norm(a, axis=1, keepdims=True); b = np.cross(NN, a); r = .0012; Q = np.stack([X + a * r, X - a * r * .5 + b * r * .87, X - a * r * .5 - b * r * .87], 1).reshape(-1, 3).astype(np.float32)
    me = bpy.data.meshes.new(ad); me.vertices.add(k * 3); me.vertices.foreach_set('co', Q.ravel()); me.loops.add(k * 3); me.loops.foreach_set('vertex_index', np.arange(k * 3, dtype=np.int32)); me.polygons.add(k); me.polygons.foreach_set('loop_start', np.arange(0, k * 3, 3, dtype=np.int32)); me.update(calc_edges=True)
    o = bpy.data.objects.new(ad, me); bpy.context.scene.collection.objects.link(o); m = bpy.data.materials.new('nokta'); m.use_nodes = True; me.materials.append(m); c = me.color_attributes.new('E', 'FLOAT_COLOR', 'CORNER'); me.color_attributes.active_color = c
    for q in ('camera', 'diffuse', 'glossy', 'transmission', 'volume_scatter', 'shadow'): setattr(o, 'visible_' + q, False)
    return o

def pisir(o, spp):
    s = bpy.context.scene; s.cycles.samples = spp; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; s.render.bake.target = 'VERTEX_COLORS'
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, target='VERTEX_COLORS'); r = np.zeros(len(o.data.loops) * 4, np.float32); o.data.color_attributes['E'].data.foreach_get('color', r); return r.reshape(-1, 3, 4)[..., :3].mean(1)

def ortam():
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.max_bounces = 6; s.cycles.diffuse_bounces = 5; s.cycles.use_adaptive_sampling = False; s.cycles.sample_clamp_indirect = 4; s.cycles.caustics_reflective = False
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); return w.node_tree.nodes['Background'].inputs[1]
def lambala(l, k=1.):
    o = bpy.data.objects.new('l', bpy.data.lights.new('l', 'POINT')); o.data.energy = k; o.data.color = l[1]; o.data.shadow_soft_size = .07; o.location = l[0]; bpy.context.scene.collection.objects.link(o); return o
def sil(o): d = o.data; bpy.data.objects.remove(o); (bpy.data.meshes if isinstance(d, bpy.types.Mesh) else bpy.data.lights).remove(d)
def olcek(gok):
    """1 W nokta ışığın 1 m uzaktaki E değeri"""
    gok.default_value = 0; l = lambala(((0, 0, 501), (1, 1, 1)), 100); o = noktala(np.array([[0, 0, 500.]]), np.array([[0, 0, 1.]]), 16, 'q'); r = pisir(o, 16)[0, 0] * np.pi / 100; sil(o); sil(l); return r

def isle(b, gok, W1):
    t0 = time.time(); me = b.me; isik = [i for i, m in enumerate(b.mats) if m.startswith('isik')]
    for i in isik:
        m = me.materials[i]; nt = m.node_tree; nt.nodes.clear(); a = nt.nodes.new('ShaderNodeOutputMaterial'); t = nt.nodes.new('ShaderNodeBsdfTransparent'); nt.links.new(t.outputs[0], a.inputs[0])
    UV, P_, P, N, C, ls, lt, vi = haritala(me, isik); bv = BVHTree.FromPolygons([tuple(v.co) for v in me.vertices], [tuple(p.vertices) for p in me.polygons]); X, NN, yer = [], [], []
    for p in P_:
        i, j = np.meshgrid(np.arange(p['w']), np.arange(p['h'])); r = p['r']; e = min(.012, (r[2] - r[0]) * .2), min(.012, (r[3] - r[1]) * .2); a = np.clip(r[0] + i / (p['w'] - 1) * (r[2] - r[0]), r[0] + e[0], r[2] - e[0]); c = np.clip(r[1] + j / (p['h'] - 1) * (r[3] - r[1]), r[1] + e[1], r[3] - e[1])
        X.append((a[..., None] * p['u'] + c[..., None] * p['v'] + p['n'] * p['d']).reshape(-1, 3)); NN.append(np.repeat(p['n'][None], i.size, 0)); yer.append(((p['y'] + j) * KARE + p['x'] + i).ravel())
    X, NN, yer = map(np.concatenate, (X, NN, yer)); m = len(X)
    # köşe verisi: köşeden yüz ortasına az kaydırılmış nokta
    fl = np.repeat(np.arange(len(ls)), lt); me_n = np.zeros(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get('vector', me_n); kn = me_n.reshape(-1, 3); kose = np.flatnonzero(UV[:, 0] > .999); c_ = C[fl[kose]]; d = np.linalg.norm(c_ - P[kose], axis=1, keepdims=True); kp = P[kose] + (c_ - P[kose]) * np.minimum(.35, .03 / np.maximum(d, .03)); key = np.round(np.c_[kp * 80, kn[kose] * 4]).astype(np.int32); _, ilk, geri = np.unique(key, axis=0, return_index=True, return_inverse=True); geri = geri.ravel()
    X = np.r_[X, kp[ilk]]; NN = np.r_[NN, kn[kose][ilk]]; NN /= np.maximum(np.linalg.norm(NN, axis=1, keepdims=True), 1e-6); X = X + NN * .006
    # duvar içinde ya da başka parçanın altında kalan noktalar
    kapali = np.zeros(len(X), bool)
    for i in range(len(X)):
        h = bv.ray_cast(V(X[i]), V(NN[i]), 60)
        if h[0] is not None and (h[3] < .012 or h[1].dot(V(NN[i])) > .05): kapali[i] = True
    ac = np.flatnonzero(~kapali); o = noktala(X[ac], NN[ac], SPP, 'n'); L = [lambala(((x, y, z), [v ** 2.2 for v in rgb(c)]), k * (1 - 2 / max(r, 2.5)) ** 2 / 1.36 * 4 / W1) for x, y, z, c, r, k, g in b.lamps]
    gok.default_value = 0; E = np.zeros((len(X), 4), np.float32); E[ac, :3] = pisir(o, SPP) * np.pi
    for l in L: sil(l)
    gok.default_value = 1; E[ac, 3] = pisir(o, SPP).mean(1); sil(o); gok.default_value = 0
    # harita: kapalı noktalar en yakın açık komşudan dolar, parça içinde yumuşatılır
    H = np.zeros((KARE, KARE, 4), np.float32); w = np.zeros((KARE, KARE), np.float32); q = yer; H.reshape(-1, 4)[q] = E[:m]; w.ravel()[q] = ~kapali[:m]
    for p in P_:
        s = np.s_[p['y']:p['y'] + p['h'], p['x']:p['x'] + p['w']]; a, k = H[s], w[s]
        if k.max() == 0: a[:] = 0
        else:
            g = nd.gaussian_filter(k, .9, mode='nearest'); a = np.stack([nd.gaussian_filter(a[..., c] * k, .9, mode='nearest') for c in range(4)], -1) / np.maximum(g, 1e-4)[..., None]; bos = g < .08
            if bos.any(): ix = nd.distance_transform_edt(bos, return_distances=False, return_indices=True); a = a[tuple(ix)]
        H[p['y'] - 1:p['y'] + p['h'] + 1, p['x'] - 1:p['x'] + p['w'] + 1] = np.pad(a, ((1, 1), (1, 1), (0, 0)), 'edge')
    K = E[m:]; kk = kapali[m:]
    if kk.any() and (~kk).any():
        from scipy.spatial import cKDTree; K[kk] = K[~kk][cKDTree(X[m:][~kk]).query(X[m:][kk])[1]]
    kod = lambda e: np.concatenate([np.sqrt(np.clip(e[..., :3] / np.maximum(TAVAN, e[..., :3].max(-1, keepdims=True)), 0, 1)), np.sqrt(np.clip(e[..., 3:], 0, 1))], -1); KV = np.zeros((len(me.loops), 4), np.float32); KV[kose] = kod(K)[geri]
    print('  ', b.name, 'nokta', len(X), 'kapalı', kapali.mean().round(2), 'lamba ort', E[:m, :3].mean().round(2), 'gök ort', E[:m, 3].mean().round(2), round(time.time() - t0), 'sn', flush=True); return UV, KV, kod(H)

def yaz(no, bs, D, ad=None):
    """binalar.py çıktısındaki köşe sırasını bozmadan ek verili ağ yazar"""
    S = [b.veri for b in bs]; T = []
    for b, (UV, KV, H) in zip(bs, D):
        me = b.me; n = len(me.loops); k = np.round(np.clip(KV, 0, 1) * 255).astype(np.uint8); u = np.round(UV * 65535).astype(np.uint16)
        def veri(b=b, me=me, k=k, u=u):
            ton = np.zeros(len(me.loops) * 4, np.float32); me.color_attributes['ton'].data.foreach_get('color', ton); ton = ton.reshape(-1, 4); co = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); vi = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi); uv = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', uv); nr = np.zeros(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get('vector', nr); me.calc_loop_triangles(); t = len(me.loop_triangles); tl = np.zeros(t * 3, np.int32); me.loop_triangles.foreach_get('loops', tl); tm = np.zeros(t, np.int32); me.loop_triangles.foreach_get('material_index', tm); tl = tl.reshape(-1, 3); cv = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1); X, NN, uv = cv(co.reshape(-1, 3)[vi]), cv(nr.reshape(-1, 3)), uv.reshape(-1, 2)
            for i, m in enumerate(b.mats):
                L = tl[tm == i].ravel()
                if len(L): q = np.concatenate([np.round(X[L], 4), np.round(uv[L], 3), np.round(NN[L] * 127), np.clip(np.round(ton[L, :3] * 200), 0, 255), u[L], k[L]], 1).astype(np.float32); a, inv = np.unique(q, axis=0, return_inverse=True); yield m, a, inv.ravel()
        T.append(veri)
    im = np.concatenate([np.concatenate([H[..., :3], np.repeat(H[..., 3:], 3, -1)], 1) for _, _, H in D], 0); f = io.BytesIO(); Image.fromarray(np.round(im * 255).astype(np.uint8)).save(f, 'WEBP', quality=90, method=6)
    yol = os.path.join(OUT, f'{ad or "bn" + str(no)}.gltf.json'); kay = B.TEXD; import yapi; yapi.yaz(yol, bs, T, base64.b64encode(f.getvalue()).decode()); print('  harita', len(f.getvalue()) // 1024, 'KB')
    if '--png' in sys.argv: Image.fromarray(np.round(im * 255).astype(np.uint8)).save(f'{OUT}/bn{no}_isik.png')

if __name__ == '__main__':
    for no in [int(v) for v in sys.argv[1:] if v.isdigit()] or range(10):
        bpy.ops.wm.read_factory_settings(use_empty=True); gok = ortam(); W1 = olcek(gok); bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 0, -.02)); z = bpy.context.object; m = bpy.data.materials.new('zemin'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.2, .18, .15, 1); z.data.materials.append(m); D = []; bs = []
        for f in B.YER[no]: b = f(); b.golge = lambda me: None; b.bitir(); bs.append(b); D.append(isle(b, gok, W1)); b.ob.hide_render = True
        yaz(no, bs, D)
