# Kuzey sarma (vinç) binası: tuğla duvarlar düzensiz parçalara bölünür, Blender katı cisim benzetimi (Bullet) devrilmeyi hesaplar.
# Çıktı: vincev.gltf.json (her parça bir kemik: köşenin JOINTS yerine COLOR_0'ında sıra no); kare kare konum/dönme ilk düğümün extras alanında
# Oyun eksenleri: x sağ, y yukarı, z; ön yüz +z (yola bakar), devrilme +z yönünde. Boy 11 (x) x 8 (z), yükseklik 8,5 + baca
import bpy, bmesh, sys, math, json, base64, os, random
import numpy as np
from mathutils import Vector, Matrix, noise
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import gltf
gltf.OUT = os.environ.get('CIKTI', '.') + '/'; random.seed(7); R = random.uniform
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; W, D, H, T = 11, 8, 8.4, .42
BOS = []; PAR = []  # (kutu min, kutu max, malzeme, döküm sırası)
def hucre(a0, a1, n):
    """n düzensiz dilim"""
    k = [a0 + (a1 - a0) * i / n for i in range(n + 1)]; w = (a1 - a0) / n; return [k[0]] + [v + R(-.22, .22) * w for v in k[1:-1]] + [k[-1]]
def duvar(eks, sabit, a0, a1, bos, nx, ny):
    """eks 'x': x boyunca duvar (z sabit); bos: [(a, genişlik, alt, üst)] pencere ve kapı boşluğu"""
    Y = hucre(0, H, ny); BOS.extend((eks, sabit, *q) for q in bos)
    for j in range(ny):
        X = hucre(a0, a1, nx)
        for i in range(nx):
            P = [(X[i], X[i + 1], Y[j], Y[j + 1])]
            for c, w, y0, y1 in bos:  # boşluğu hücreden kesip çıkar
                Q = []
                for p in P:
                    u0, u1, v0, v1 = c - w / 2, c + w / 2, y0, y1
                    if p[1] <= u0 or p[0] >= u1 or p[3] <= v0 or p[2] >= v1: Q.append(p); continue
                    if p[0] < u0: Q.append((p[0], u0, p[2], p[3]))
                    if p[1] > u1: Q.append((u1, p[1], p[2], p[3]))
                    m0, m1 = max(p[0], u0), min(p[1], u1)
                    if p[2] < v0: Q.append((m0, m1, p[2], v0))
                    if p[3] > v1: Q.append((m0, m1, v1, p[3]))
                P = Q
            for p in P:
                if (p[1] - p[0]) * (p[3] - p[2]) < .03: continue
                PAR.append((((p[0], p[2], sabit - T / 2), (p[1], p[3], sabit + T / 2)) if eks == 'x' else ((sabit - T / 2, p[2], p[0]), (sabit + T / 2, p[3], p[1])), 'ftugla'))
PW = [(x, 1.5, 4.6, 7.2) for x in (-3.6, 0, 3.6)]
duvar('x', D / 2 - T / 2, -W / 2, W / 2, [(0, 3.0, 0, 3.6)] + PW + [(-3.9, 1.3, 1.2, 3.2), (3.9, 1.3, 1.2, 3.2)], 6, 6); duvar('x', -D / 2 + T / 2, -W / 2, W / 2, PW, 5, 5)
for g in (-1, 1): duvar('z', g * (W / 2 - T / 2), -D / 2 + T, D / 2 - T, [(-1.7, 1.4, 4.6, 7.2), (1.7, 1.4, 4.6, 7.2), (0, 1.4, 1.2, 3.2)], 4, 5)
for x0 in np.linspace(-W / 2 - .25, W / 2 + .25 - (W + .5) / 4, 4):  # dam plakaları ve kornişler
    for z0 in np.linspace(-D / 2 - .25, D / 2 + .25 - (D + .5) / 3, 3): PAR.append((((x0, H + .02, z0), (x0 + (W + .5) / 4, H + .30, z0 + (D + .5) / 3)), 'beton'))
for x0 in np.linspace(-W / 2, W / 2 - W / 5, 5): PAR.append((((x0, H + .32, D / 2 - .35), (x0 + W / 5, H + 1.0, D / 2)), 'ftugla'))
PAR.append((((-W / 2 + 1, 3.95, -D / 2 + .6), (W / 2 - 1, 4.2, D / 2 - .6)), 'beton'))
for a, b in (((-2.6, 0, -2.4), (2.6, 1.1, 2.0)),): PAR.append(((a, b), 'sac'))  # sarma makinesinin kaidesi
KUL = [('sac', (0, 2.2, -.2), 1.25, 3.8), ('sac', (-2.6, 2.2, -.2), 1.7, .22), ('sac', (2.6, 2.2, -.2), 1.7, .22)]  # kasnak ve yan dişliler (eksen x)
gm = {}
def cisim(i, me, mat, tip, kutle, sekil='CONVEX_HULL'):
    o = bpy.data.objects.new(f'p{i}', me); s.collection.objects.link(o); bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS'); bpy.ops.rigidbody.object_add(); r = o.rigid_body; r.type = tip; r.mass = kutle; r.collision_shape = sekil; r.friction = .8; r.restitution = .02; r.collision_margin = .004; r.linear_damping = .06; r.angular_damping = .12; o['mat'] = mat; return o
B = lambda v: Vector((v[0], -v[2], v[1]))  # oyun -> blender
def kutu(a, b, mat, sade=False):
    """kutu; dik kenarları ve yüzleri hafif bozulur: kırık tuğla kütlesi gibi durur, bitişikken dikiş görünmez (köşe yeri ortak gürültüden gelir)"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); a, b = np.array(a), np.array(b)
    if sade: a, b = (a + b) / 2 - (b - a) * .488, (a + b) / 2 + (b - a) * .488
    n = 0 if sade else 2 if mat == 'ftugla' and max(b - a) > .8 else 0
    if n: bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=n, use_grid_fill=True)
    for v in bm.verts:
        p = (a + b) / 2 + np.array([v.co.x, v.co.y, v.co.z]) * (b - a); ic = [abs(p[k]) < l - .02 for k, l in ((0, W / 2), (1, H), (2, D / 2))]
        if not sade and mat == 'ftugla' and p[1] > .05 and not any(abs(p[2 if e == 'x' else 0] - q) < T and abs(p[0 if e == 'x' else 2] - c) < w / 2 + .03 and y0 - .03 < p[1] < y1 + .03 for e, q, c, w, y0, y1 in BOS):
            q = noise.noise_vector(Vector(p * 1.9)); w = .13  # yalnızca duvar düzleminde kaydır: yüzey düz kalır
            kx = b[2] - a[2] < T + .01
            if kx and abs(p[0]) < W / 2 - .05: p[0] += q.x * w
            if not kx and abs(p[2]) < D / 2 - T - .05: p[2] += q.x * w
            if p[1] < H - .05: p[1] += q.y * w
        v.co = B(p)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new('k'); bm.to_mesh(me); bm.free(); return me
O = []; GOR = []  # benzetim sade kutularla (başlangıçta iç içe geçmesin), görüntü bozulmuş yüzlerle
for (a, b), mat in PAR: v = np.prod(np.array(b) - np.array(a)); O.append(cisim(len(O), kutu(a, b, mat, True), mat, 'ACTIVE', max(50, v * {'ftugla': 180, 'beton': 230, 'sac': 700}[mat]), 'BOX')); GOR.append(kutu(a, b, mat))
for mat, c, r, l in KUL:
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=r, radius2=r, depth=l, matrix=Matrix.Translation(B(c)) @ Matrix.Rotation(math.pi / 2, 4, 'Y')); me = bpy.data.meshes.new('k'); bm.to_mesh(me); bm.free(); O.append(cisim(len(O), me, mat, 'ACTIVE', 900)); GOR.append(None)
s.view_layers[0].update(); poz0 = [np.array(B2) for B2 in ((o.location.x, o.location.z, -o.location.y) for o in O)]
print('parça', len(O), flush=True)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -5)); z = bpy.context.object; z.scale = (160, 160, 10); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); bpy.ops.rigidbody.object_add(); z.rigid_body.type = 'PASSIVE'; z.rigid_body.friction = .95; z.rigid_body.collision_shape = 'BOX'
# patlama: ön ayaklar kopar, bina öne yıkılır. İlk karelerde kuvvet alanı iter, ardından yerçekimi
rw = s.rigidbody_world; rw.substeps_per_frame = 20; rw.solver_iterations = 30; N = int(os.environ.get('KARE', 150)); s.frame_start, s.frame_end = 1, N; rw.point_cache.frame_start, rw.point_cache.frame_end = 1, N; s.render.fps = 30; s.gravity = (0, 0, -9.81)
def alan(tip, yer, g, son, **k):
    bpy.ops.object.effector_add(type=tip, location=B(yer)); e = bpy.context.object; e.field.strength = g; e.field.falloff_power = 1; [setattr(e.field, a, v) for a, v in k.items()]; e.field.keyframe_insert('strength', frame=son); e.field.strength = 0; e.field.keyframe_insert('strength', frame=son + 1); return e
for x in (-3.4, 3.4): alan('FORCE', (x, .8, 1.6), 4200, 6, use_max_distance=True, distance_max=5.0)
w = alan('WIND', (0, 5, -9), 420, 40); w.rotation_euler = (math.pi / 2, 0, 0)  # +z oyun = -y blender yönüne
M = np.zeros((N, len(O), 4, 4)); 
for f in range(1, N + 1):
    s.frame_set(f); d = bpy.context.evaluated_depsgraph_get()
    for i, o in enumerate(O): M[f - 1, i] = np.array(o.evaluated_get(d).matrix_world)
print('devrilme', M[-1, :, :3, 3].min(0).round(1), M[-1, :, :3, 3].max(0).round(1), flush=True)
C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)  # blender -> oyun
poz = np.einsum('ij,fpj->fpi', C, M[:, :, :3, 3]); don = np.einsum('ij,fpjk,lk->fpil', C, M[:, :, :3, :3], C)
from mathutils import Quaternion
Q = np.zeros((N, len(O), 4))
for f in range(N):
    for i in range(len(O)):
        q = Matrix(don[f, i].tolist()).to_quaternion(); v = np.array([q.x, q.y, q.z, q.w]);
        if f and v @ Q[f - 1, i] < 0: v = -v
        Q[f, i] = v
dur = [f for f in range(N) if np.abs(poz[f] - poz[-1]).max() < .03]; son = min(dur[0] + 2 if dur else N, N); F = list(range(0, son, 2)); print('bitiş karesi', son, 'saklanan', len(F), flush=True)
lo, hi = poz.min((0, 1)), poz.max((0, 1)); p16 = np.round((poz[F] - lo) / (hi - lo) * 65535).astype('<u2'); q16 = np.round(Q[F] * 32767).astype('<i2')
# geometri: malzeme başına tek ağ, köşeler parçanın kendi merkezine göre; parça sırası uv2 yerine JOINTS_0
g = gltf.G(); gr = {}
for i, o in enumerate(O):
    me = GOR[i] or o.data; me.calc_loop_triangles(); V = np.array([v.co[:] for v in me.vertices]) @ C.T - (poz0[i] if GOR[i] else 0); t = np.array([x.vertices[:] for x in me.loop_triangles]); P = V[t]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12; w0 = P + poz0[i]
    a = np.abs(n).argmax(1); uv = np.zeros((len(t), 3, 2))
    for k, (u, v) in enumerate(((2, 1), (0, 2), (0, 1))): m = a == k; uv[m, :, 0] = w0[m][:, :, u]; uv[m, :, 1] = w0[m][:, :, v]
    sm = o['mat']; duz = np.repeat(n[:, None], 3, 1)
    c = np.full((len(t), 3), (.56 if sm == 'ftugla' else .72) + .08 * random.random()); ic = np.zeros(len(t), bool)
    if sm == 'ftugla':  # duvarın içinde kalan kırık yüzler: harç ve kırık tuğla rengi, dış yüzler boyasız tuğla
        lk = (0 if False else (np.abs(w0[:, :, 2]).max(1) < D / 2 - .02) & (np.abs(w0[:, :, 0]).max(1) < W / 2 - .02)); ic = lk & (a != (2 if abs(poz0[i][2]) > D / 2 - T else 0))
    gr.setdefault(sm, []).append((w0.reshape(-1, 3), duz.reshape(-1, 3), uv.reshape(-1, 2), np.full(len(t) * 3, i), np.repeat(c * np.where(ic, .72, 1)[:, None], 3, 0)))
for sm, l in gr.items():
    P, Nn, U, J, C3 = [np.concatenate(x) for x in zip(*l)]; f, tr = gltf.weld(P, Nn, U, J[:, None].astype(float)); j = np.zeros((len(f), 4)); j[:, 0] = J[f]; w = np.zeros((len(f), 4)); w[:, 0] = 255
    assert len(O) < 256; g.node('v_' + sm, [g.prim(P[f], Nn[f], U[f], tr, g.mat(sm), J=j, W=w, C=np.c_[C3[f], np.ones(len(f))])])
b64 = lambda a: base64.b64encode(a.tobytes()).decode()
# durmuş enkazın yürünemeyen yerleri: son karede 0,6 m'den yüksek hücreler
y = np.array([(M[-1, i] @ np.array([*c, 1]))[:3] for i, o in enumerate(O) for c in o.bound_box]) @ C.T; y = y.reshape(len(O), 8, 3)
g.j['nodes'][0]['extras'] = dict(n=len(O), kare=len(F), adim=2 / 30, lo=lo.tolist(), hi=hi.tolist(), p=b64(p16), q=b64(q16), kutu=[[round(float(v), 2) for v in (*y[i].min(0), *y[i].max(0))] for i in range(len(O))], agir=[int(o.rigid_body.mass > 90) for o in O])
g.save('vincev')
