# Yıkılan yapılar için ortak takım: duvarlar düzensiz parçalara bölünür, Blender'ın katı cisim benzetimi (Bullet) çöküşü hesaplar,
# kare kare konum/dönme ilk düğümün extras alanına yazılır (oyunda src/olay.js Sahne.yikim oynatır; her parça bir kemik)
# Oyun eksenleri: x sağ, y yukarı, z öne (yola). Kullananlar: evyik.py (Arnhem), siginakyik.py (Omaha), tavanyik.py (Berlin), salonyik.py ve bacayik.py (Kızıl Ekim), ciftyik.py (Anzio), kuleyik.py (Ardenler), kopruyik.py ve yamacyik.py (Kasserine), suryik.py (Mandalay)
import bpy, bmesh, sys, math, base64, os, random
import numpy as np
from mathutils import Vector, Matrix, noise
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import gltf
gltf.OUT = os.environ.get('CIKTI', '.') + '/'; random.seed(7); R = random.uniform
B = lambda v: Vector((v[0], -v[2], v[1]))  # oyun -> blender
C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)  # blender -> oyun
AGIR = dict(kaya=230, ftugla=180, tugla=180, tas=220, beton=230, bduvar=220, kiremit=110, tahta=60, siva=150, sac=700, pas=700, cakilz=170, camur=170, parke=220, asfalt=200, oluklu=300, kizil=170)
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; PAR = []; ENGEL = []
def hucre(a0, a1, n, d=.22):
    k = [a0 + (a1 - a0) * i / n for i in range(n + 1)]; w = (a1 - a0) / n; return [k[0]] + [v + R(-d, d) * w for v in k[1:-1]] + [k[-1]]
def parca(a, b, mat, renk=(.8, .8, .8), don=None, dal=None, tut=0, ic=None):
    """a, b: kutunun köşeleri. don: (eksen, açı) kendi merkezinde döner. dal: dalgalanma fonksiyonu p->kayma. tut: bu kareye kadar yerinde asılı (-1: hiç düşmez). ic: iç yüz rengi çarpanı ekseni"""
    PAR.append(dict(a=np.array(a, float), b=np.array(b, float), mat=mat, renk=renk, don=don, dal=dal, tut=tut, ic=ic))
def duvar(eks, sabit, a0, a1, y0, y1, bos, nx, ny, mat, T=.4, renk=(.8, .8, .8), w=.13, ust=None, tut=0):
    """eks 'x': x boyunca duvar (z = sabit). bos: [(orta, genişlik, alt, üst)]. ust(u): o noktada duvarın en üst yüksekliği (üçgen alınlık)"""
    Y = hucre(y0, y1, ny); u, k = (0, 2) if eks == 'x' else (2, 0)
    def dal(p):
        d = min(p[u] - a0, a1 - p[u], p[1] - y0, y1 - p[1])
        for c, g, b0, b1 in bos: d = min(d, max(abs(p[u] - c) - g / 2, b0 - p[1], p[1] - b1))
        if ust: d = min(d, ust(p[u]) - p[1])
        q = noise.noise_vector(Vector(p * 1.9)) * w * min(1, max(0, d / .3)); r = np.zeros(3); r[u] = q.x; r[1] = q.y; return r
    for j in range(ny):
        X = hucre(a0, a1, nx)
        for i in range(nx):
            P = [(X[i], X[i + 1], Y[j], Y[j + 1])]
            for c, g, b0, b1 in bos:
                Q = []; u0, u1 = c - g / 2, c + g / 2
                for p in P:
                    if p[1] <= u0 or p[0] >= u1 or p[3] <= b0 or p[2] >= b1: Q.append(p); continue
                    if p[0] < u0: Q.append((p[0], u0, p[2], p[3]))
                    if p[1] > u1: Q.append((u1, p[1], p[2], p[3]))
                    m0, m1 = max(p[0], u0), min(p[1], u1)
                    if p[2] < b0: Q.append((m0, m1, p[2], b0))
                    if p[3] > b1: Q.append((m0, m1, b1, p[3]))
                P = Q
            for p in P:
                if (p[1] - p[0]) * (p[3] - p[2]) < .05: continue
                h = None
                if ust:
                    if max(ust(p[0]), ust(p[1])) < p[2] + .15 and not (p[0] < 0 < p[1] and ust(0) > p[2]): continue
                    h = lambda q, f=ust: min(q[1], f(q[u]))
                lo, hi = [0, p[2], 0], [0, p[3], 0]; lo[u], hi[u], lo[k], hi[k] = p[0], p[1], sabit - T / 2, sabit + T / 2; parca(lo, hi, mat, renk, dal=dal, ic=k, tut=tut); PAR[-1]['kes'] = h
def ag(p, sade):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); a, b = p['a'], p['b']; m = (a + b) / 2; g = b - a
    if sade: g = g * np.where(g > .3, .985, .95)
    elif p['dal']: bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2 if max(b - a) > .8 else 1, use_grid_fill=True)
    d = Matrix.Rotation(p['don'][1], 3, p['don'][0]) if p['don'] else None
    for v in bm.verts:
        q = np.array(v.co[:]) * g
        if d: q = np.array(d @ Vector(q))
        q = q + m
        if p.get('kes'): q[1] = max(p['a'][1] + .02, p['kes'](q))
        if p.get('sek'): q = np.array(p['sek'](q), float)
        if not sade and p['dal']: q = q + p['dal'](q)
        v.co = B(q)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new('k'); bm.to_mesh(me); bm.free(); return me
def sabit(a, b):
    """yıkımda yerinde kalan görünmez engel (zemin çukuru, yan duvar)"""
    ENGEL.append((np.array(a, float), np.array(b, float)))
def alan(tip, yer, guc, bas, son, yon=None, **k):
    """bas..son kareleri arasında etkiyen kuvvet; WIND için yon: (x, y, z) oyun eksenlerinde"""
    bpy.ops.object.effector_add(type=tip, location=B(yer)); e = bpy.context.object; e.field.falloff_power = 1; [setattr(e.field, a, v) for a, v in k.items()]
    if yon: e.rotation_euler = B(yon).to_track_quat('Z', 'Y').to_euler()
    for f, g in ((max(0, bas - 1), 0), (bas, guc), (son, guc), (son + 1, 0)): e.field.strength = g; e.field.keyframe_insert('strength', frame=f)
    for fc in getattr(e.animation_data.action, 'fcurves', []) or []: [setattr(q, 'interpolation', 'CONSTANT') for q in fc.keyframe_points]
    return e
def devrilme(h, a0=.012, w0=.06, k=1.0, uc=1.2):
    """tabanından devrilen h yüksekliğindeki dik cismin kare kare açısı"""
    a, w, l = 0., w0, []; dt = 1 / 300
    for f in range(400):
        l.append(min(a, uc))
        for _ in range(10): w += 1.5 * 9.81 / h * k * math.sin(a + a0) * dt; a += w * dt
    return lambda f: l[min(f, 399)]
def kos(ad, kare=150, surt=.8, dur_esik=.03, baglar=None):
    O = []
    def ekle(me, p, i):
        o = bpy.data.objects.new(f'p{i}', me); s.collection.objects.link(o); bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')
        if p['don']:  # kutu çarpışması kendi eksenlerinde: dönüklük nesneye alınır
            d = Matrix.Rotation(p['don'][1], 3, p['don'][0]); M = Matrix([C.T[i] for i in range(3)]) @ d @ Matrix([C[i] for i in range(3)]); o.data.transform(M.inverted().to_4x4()); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = M.to_quaternion()
        bpy.ops.rigidbody.object_add(); r = o.rigid_body; r.type = 'ACTIVE'; r.mass = max(20, float(np.prod(p['b'] - p['a'])) * AGIR[p['mat']]); r.collision_shape = 'CONVEX_HULL' if p.get('kes') or p.get('sek') else 'BOX'; r.friction = surt; r.restitution = .02; r.collision_margin = .004; r.linear_damping = .06; r.angular_damping = .12
        if p.get('hiz') is not None:  # patlamanın verdiği ilk hız (m/s) ve dönme (rad/s): birkaç karede elle taşınır, sonra bırakılır
            f0 = p.get('gec', 1); r.kinematic = True; r.keyframe_insert('kinematic', frame=0); r.keyframe_insert('kinematic', frame=f0 + 3); r.kinematic = False; r.keyframe_insert('kinematic', frame=f0 + 4); h = B(p['hiz']) / 30; q0 = o.rotation_quaternion.copy() if p['don'] else None; l0 = o.location.copy(); o.rotation_mode = 'QUATERNION'; w = B(p.get('don_hiz', (0, 0, 0))) / 30; from mathutils import Quaternion
            for f in (0, f0, f0 + 1, f0 + 2, f0 + 3): e = max(0, f - f0); o.location = l0 + h * e; o.rotation_quaternion = (Quaternion(w.normalized(), w.length * e) if w.length else Quaternion()) @ (q0 or Quaternion()); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f)
            o.location = l0
        elif p.get('devir'):  # yapı önce tek parça olarak bir kenarından döner (açı kare kare), sonra parçalar serbest kalır
            m, ek, aci, f1 = p['devir']; f1 = p.get('birak', f1); from mathutils import Quaternion; m, ek = B(m), B(ek); r.kinematic = True; r.keyframe_insert('kinematic', frame=0); r.keyframe_insert('kinematic', frame=f1); r.kinematic = False; r.keyframe_insert('kinematic', frame=f1 + 1); q0 = o.rotation_quaternion.copy() if p['don'] else Quaternion(); l0 = o.location.copy(); o.rotation_mode = 'QUATERNION'
            for f in range(0, f1 + 1): d = Quaternion(ek, aci(f)); o.location = m + d @ (l0 - m); o.rotation_quaternion = d @ q0; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f)
            o.location = l0; o.rotation_quaternion = q0
        elif p['tut']:
            r.kinematic = True; r.keyframe_insert('kinematic', frame=0)
            if p['tut'] > 0: r.keyframe_insert('kinematic', frame=p['tut']); r.kinematic = False; r.keyframe_insert('kinematic', frame=p['tut'] + 1)
        return o
    for i, p in enumerate(PAR): O.append(ekle(ag(p, True), p, i))
    s.view_layers[0].update(); n = len(O); print(ad, 'parça', n, flush=True); assert n < 256
    for a, b in ENGEL + [(np.array((-90, -10, -90)), np.array((90, 0, 90)))]:
        bpy.ops.mesh.primitive_cube_add(size=1, location=B((a + b) / 2)); z = bpy.context.object; g = b - a; z.scale = (g[0], g[2], g[1]); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); bpy.ops.rigidbody.object_add(); z.rigid_body.type = 'PASSIVE'; z.rigid_body.friction = .95; z.rigid_body.collision_shape = 'BOX'
    rw = s.rigidbody_world; rw.substeps_per_frame = 20; rw.solver_iterations = 30; N = int(os.environ.get('KARE', kare)); s.frame_start, s.frame_end = 1, N; rw.point_cache.frame_start, rw.point_cache.frame_end = 1, N; s.render.fps = 30; s.gravity = (0, 0, -9.81); M = np.zeros((N, n, 4, 4))
    for f in range(1, N + 1):
        s.frame_set(f); d = bpy.context.evaluated_depsgraph_get()
        for i, o in enumerate(O): M[f - 1, i] = np.array(o.evaluated_get(d).matrix_world)
    # sağlam hâldeki yer: ilk kare. Dönüklük köşelere katılır, benzetim ondan başlar
    poz = np.einsum('ij,fpj->fpi', C, M[:, :, :3, 3]); don = np.einsum('ij,fpjk,lk->fpil', C, M[:, :, :3, :3], C); d0 = don[0].copy(); Q = np.zeros((N, n, 4)); say = np.abs(poz[-1] - poz[-4]).max(); print('son yerler', poz[-1].min(0).round(1), poz[-1].max(0).round(1), 'son hareket', round(float(say), 3), flush=True)
    for f in range(N):
        for i in range(n):
            q = Matrix((don[f, i] @ d0[i].T).tolist()).to_quaternion(); v = np.array([q.x, q.y, q.z, q.w]); Q[f, i] = -v if f and v @ Q[f - 1, i] < 0 else v
    dur = [f for f in range(N) if np.abs(poz[f:] - poz[-1]).max() < dur_esik]; son = min(dur[0] + 2 if dur else N, N); F = list(range(0, son, 2)); print('bitiş karesi', son, 'saklanan', len(F), flush=True)
    lo, hi = poz.min((0, 1)), poz.max((0, 1)); p16 = np.round((poz[F] - lo) / (hi - lo) * 65535).astype('<u2'); q16 = np.round(Q[F] * 32767).astype('<i2'); g = gltf.G(); gr = {}; kutu = []; kp = []
    for i, (o, p) in enumerate(zip(O, PAR)):
        me = ag(p, False); me.calc_loop_triangles(); V = np.array([v.co[:] for v in me.vertices]) @ C.T; t = np.array([x.vertices[:] for x in me.loop_triangles]); w0 = V[t]; nn = np.cross(w0[:, 1] - w0[:, 0], w0[:, 2] - w0[:, 0]); nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-12; a = np.abs(nn).argmax(1); uv = np.zeros((len(t), 3, 2))
        for k, (u, v) in enumerate(((2, 1), (0, 2), (0, 1))): m = a == k; uv[m, :, 0] = w0[m][:, :, u]; uv[m, :, 1] = w0[m][:, :, v]
        c = np.tile(np.array(p['renk'], float) * R(.94, 1.04), (len(t), 1))
        if p['ic'] is not None: c[a != p['ic']] *= .74  # kırık yüz
        gr.setdefault(p['mat'], []).append((w0.reshape(-1, 3), np.repeat(nn[:, None], 3, 1).reshape(-1, 3), uv.reshape(-1, 2), np.full(len(t) * 3, i), np.repeat(c, 3, 0))); q = (V - poz[0, i]) @ (don[-1, i] @ d0[i].T).T + poz[-1, i]
        if np.ptp(q[:, 1]) > .8 and (g_ := p['b'] - p['a']).max() > 3.2:  # eğik duran uzun parça: tek büyük kutu yerine boyunca küçük kutular
            e = int(g_.argmax()); m = int(np.ceil(g_[e] / 1.1)); D0 = np.array(Matrix.Rotation(p['don'][1], 3, p['don'][0])) if p['don'] else np.eye(3); o0 = (p['a'] + p['b']) / 2
            for x in range(m): lo_, hi_ = p['a'].copy(), p['b'].copy(); lo_[e], hi_[e] = p['a'][e] + g_[e] * x / m, p['a'][e] + g_[e] * (x + 1) / m; K = np.array([c for c in np.ndindex(2, 2, 2)]) * (hi_ - lo_) + lo_ - o0; K = K @ (don[-1, i] @ d0[i].T @ D0).T + poz[-1, i]; kutu.append([round(float(v), 2) for v in (*K.min(0), *K.max(0))])
        else: kutu.append([round(float(v), 2) for v in (*q.min(0), *q.max(0))])
        kp += [i] * (len(kutu) - len(kp))
    for sm, l in gr.items():
        P, Nn, U, J, C3 = [np.concatenate(x) for x in zip(*l)]; f, tr = gltf.weld(P, Nn, U, J[:, None].astype(float)); j = np.zeros((len(f), 4)); j[:, 0] = J[f]; w = np.zeros((len(f), 4)); w[:, 0] = 255; g.node('v_' + sm, [g.prim(P[f], Nn[f], U[f], tr, g.mat(sm), J=j, W=w, C=np.c_[C3[f], np.ones(len(f))])])
    b64 = lambda a: base64.b64encode(a.tobytes()).decode(); g.j['nodes'][0]['extras'] = dict(n=n, kare=len(F), adim=2 / 30, lo=lo.tolist(), hi=hi.tolist(), p=b64(p16), q=b64(q16), kutu=kutu, kp=kp, agir=[int(o.rigid_body.mass > 90) for o in O]); g.save(ad)
    if os.environ.get('BAK'):  # hızlı göz denetimi: tepeden ve yandan kutu çizimi
        from PIL import Image, ImageDraw
        sec = [0, son // 4, son // 2, son - 1]; im = Image.new('RGB', (1600, 1000), (200, 205, 210)); d = ImageDraw.Draw(im); ol = 400 / 26
        for x, f in enumerate(sec):
            for sira, (u, v) in enumerate(((2, 1), (0, 1), (0, 2))):
                ox, oy = 200 + x * 400, (300, 620, 830)[sira]
                for i, (o, p) in enumerate(zip(O, PAR)):
                    K = np.array([c for c in np.ndindex(2, 2, 2)]) * (p['b'] - p['a']) + p['a']; K = (K - (p['a'] + p['b']) / 2); D0 = np.array(Matrix.Rotation(p['don'][1], 3, p['don'][0])) if p['don'] else np.eye(3); K = K @ (don[f, i] @ d0[i].T @ D0).T + poz[f, i]; h = K[:, [u, v]] * ol * (1, -1 if v == 1 else 1) + (ox, oy); from scipy.spatial import ConvexHull; hh = h[ConvexHull(h + np.random.rand(*h.shape) * 1e-3).vertices]; d.polygon([tuple(q) for q in hh], fill=dict(tugla=(150, 80, 60), ftugla=(150, 80, 60), beton=(150, 150, 150), bduvar=(170, 170, 165), kiremit=(190, 90, 50), tahta=(140, 110, 70)).get(p['mat'], (120, 120, 110)), outline=(40, 40, 40))
        im.save(os.environ['BAK'])
