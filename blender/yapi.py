"""Blender yapı takımı: duvar, çatı, eşya parçaları; gölge pişirme ve oyunun okuduğu gltf.json çıktısı.
Eksenler Blender'ınki: x cephe boyunca, y derinlik (cephe -y yönünde), z yukarı. Ölçüler metre."""
import bpy, bmesh, math, random, json, base64, os
import numpy as np
from mathutils import Vector as V, Matrix as M, Euler, noise
from mathutils.bvhtree import BVHTree

DIR = os.path.dirname(os.path.abspath(__file__)); TEXD = os.path.join(DIR, '../public/assets/story')
PI = math.pi
TILE = dict(tugla=2, siva=3.2, badana=3.6, bduvar=3, oluklu=2.4, pas=2.4, tahta=2.2, kiremit=2.6, cuval=.7, sac=1.6, ftugla=2.2, tas=2.6, kaya=5, beton=4, kizil=1)
def rgb(h): return tuple(((h >> s) & 255) / 255 for s in (16, 8, 0))
def dogrusal(c, m): g = 1.7 if m[:3] in ('duz', 'isi') else .8; return tuple(max(0, v) ** g for v in c) # dokulu yüzeyde renk yalnızca hafifçe boyar
def mul(c, k): return tuple(v * k for v in c)

class Bina:
    def __init__(s, name, W, D, seed=1):
        s.name, s.W, s.D = name, W, D; s.r = random.Random(seed); s.r2 = random.Random(seed + 999); s.bm = bmesh.new(); s.uv = s.bm.loops.layers.uv.new('UVMap'); s.tc = s.bm.loops.layers.float_color.new('ton')
        s.mats = []; s.hit = {}; s.col = []; s.lamps = []; s.floor = .05; s.ic = False
    # ---- temel ----
    def mi(s, m):
        if s.ic and m not in ('isik',): m += '_ic'
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def face(s, pts, uvs, mat, tint, smooth=False, vs=None):
        vs = vs or [s.bm.verts.new(p) for p in pts]; f = s.bm.faces.new(vs); f.material_index = s.mi(mat); f.smooth = smooth; tint = dogrusal(tint, mat)
        for l, u in zip(f.loops, uvs): l[s.uv].uv = u; l[s.tc] = (*tint, 1)
        return f
    def hitbox(s, m, size, surf):
        P, I = s.hit.setdefault(surf, ([], [])); b = len(P) // 3; x, y, z = (v / 2 for v in size)
        for q in [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]: P.extend(m @ V(q))
        for a, c, d, e in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]: I.extend([b + a, b + c, b + d, b + a, b + d, b + e])
    def block(s, x, y, hx, hy, tall, rz=0): s.col.append([round(v, 3) for v in (x, y, hx, hy, tall, rz)])
    def duvar_engel(s, x, y, hx, hy, z0, z1, rz):
        if z0 < 1.2 and z1 > .3: s.block(x, y, hx, hy, z1, rz)
    def box(s, c, size, mat, tint=(1, 1, 1), rot=(0, 0, 0), bev=0, hit=None, col=False, grain=None, sub=0, sh=.08):
        """c: tabanın ortası. grain: doku damarının izlediği eksen; sub: gölge için bölme aralığı"""
        if isinstance(tint, int): tint = rgb(tint)
        k = 1 + s.r.uniform(-sh, sh); t = mul(tint, k); x, y, z = size; m = M.Translation(V(c)) @ Euler(rot).to_matrix().to_4x4() @ M.Translation((0, 0, z / 2))
        s.ic, eski = s.ic or s.icte(c), s.ic; g = grain if grain is not None else max(range(3), key=lambda i: size[i]); ou, ov = s.r.random() * 4, s.r.random() * 4
        def uv(p, ax):
            a = [i for i in range(3) if i != ax]; u, v = (a[1], a[0]) if g == a[0] else (a[0], a[1]); return (p[u] + ou, p[v] + ov)
        if not bev and not sub and min(size) > .012 and mat != 'isik': bev = min(.014, min(size) * .16)
        if bev:
            b = bmesh.new(); bmesh.ops.create_cube(b, size=1); bmesh.ops.scale(b, vec=size, verts=b.verts); bmesh.ops.bevel(b, geom=b.edges[:], offset=min(bev, min(size) * .3), segments=2 if bev > .02 else 1, affect='EDGES', profile=.5); b.normal_update()
            for f in b.faces:
                n = f.normal; ax = max(range(3), key=lambda i: abs(n[i])); s.face([m @ v.co for v in f.verts], [uv(v.co, ax) for v in f.verts], mat, t)
            b.free()
        else:
            for ax in range(3):
                a, b = [i for i in range(3) if i != ax]; na, nb = (max(1, math.ceil(size[i] / sub)) if sub else 1 for i in (a, b))
                for sg in (-1, 1):
                    for i in range(na):
                        for j in range(nb):
                            q = []
                            for u, v in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                                p = [0, 0, 0]; p[ax] = sg * size[ax] / 2; p[a] = (u / na - .5) * size[a]; p[b] = (v / nb - .5) * size[b]; q.append(p)
                            if (sg > 0) == (ax == 1): q.reverse()
                            s.face([m @ V(p) for p in q], [uv(p, ax) for p in q], mat, t)
        s.ic = eski
        if hit: s.hitbox(m, size, hit)
        if col: s.block(c[0], c[1], x / 2, y / 2, c[2] + z, rot[2])
    def yumusak(s, c, size, mat, tint, rot=(0, 0, 0), us=(4, 3), dal=.012, bogum=0, n=(18, 12), k=1.0):
        """dolu çuval ya da balya: köşeleri yumuşak, yüzeyi dalgalı kapalı biçim"""
        if isinstance(tint, int): tint = rgb(tint)
        m = M.Translation(V(c)) @ Euler(rot).to_matrix().to_4x4() @ M.Translation((0, 0, size[2] / 2)); o = V([s.r2.random() * 50 for _ in range(3)]); t = mul(tint, 1 + s.r2.uniform(-.12, .12)); g = lambda v, e: math.copysign(abs(v) ** e, v); a, b = n; G = []
        for j in range(b + 1):
            row = []; ph = -PI / 2 + PI * j / b
            for i in range(a + 1):
                th = -PI + 2 * PI * i / a; x, y, z = g(math.cos(ph), 2 / us[1]) * g(math.cos(th), 2 / us[0]), g(math.cos(ph), 2 / us[1]) * g(math.sin(th), 2 / us[0]), g(math.sin(ph), 2 / us[1]); p = V((x * size[0] / 2, y * size[1] / 2, z * size[2] / 2))
                if bogum: e = max(0, abs(x) - .72) / .28; p.z *= 1 - .62 * e * e; p.y *= 1 + .06 * e
                q = V((x, y, z)) * 1.9 + o; p += V((x, y, z)).normalized() * (noise.noise(q) * dal * 1.6 + noise.noise(q * 3.1) * dal * .8); row.append(p)
            row[-1] = row[0]; G.append(row)
        V2 = [[None] * a for _ in range(b + 1)]
        for j in range(b + 1):
            for i in range(a): V2[j][i] = V2[j][0] if i and j in (0, b) else s.bm.verts.new(m @ G[j][i])
        for j in range(b):
            for i in range(a):
                q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; vs = []; uv = []
                for u, v in q:
                    w = V2[v][u % a]
                    if w not in vs: vs.append(w); uv.append((u / a * (size[0] + size[1]) * 1.9 * k, v / b * (size[1] + size[2]) * 1.2 * k))
                if len(vs) > 2: s.face(None, uv, mat, t, True, vs)
    def percin(s, p, d, R=.012, tint=0x3a3834):
        """p noktasında d yönüne bakan küçük perçin başı"""
        q = V(d).to_track_quat('Z', 'Y').to_euler(); s.cyl(p, R, R * .5, 'duz', tint, tuple(q), n=8, r2=R * .6)
    def icte(s, c): return abs(c[0]) < s.W / 2 - .25 and abs(c[1]) < s.D / 2 - .25 and .02 < c[2] < 2.75 # bina içindeki parça: üstüne kar yağmaz
    def kenar_say(s, n, r): return n if r < .012 else max(10, n * 2) if r < .05 else max(24, n * 2)
    def cyl(s, c, r, h, mat, tint=(1, 1, 1), rot=(0, 0, 0), n=10, r2=None, hit=None, col=False, cap=True):
        if isinstance(tint, int): tint = rgb(tint)
        s.ic, eski = s.ic or s.icte(c), s.ic; t = mul(tint, 1 + s.r.uniform(-.06, .06)); r2 = r if r2 is None else r2; n = s.kenar_say(n, r); m = M.Translation(V(c)) @ Euler(rot).to_matrix().to_4x4(); A = [(math.cos(i / n * 2 * PI), math.sin(i / n * 2 * PI)) for i in range(n)]
        q = 2 * PI * r / n; f = min(.008, h * .2, min(r, r2) * .25) if cap and min(r, r2) > .012 else 0
        halka = lambda R, z: [s.bm.verts.new(m @ V((a * R, b * R, z))) for a, b in A]
        for R0, z0, R1, z1 in ([(r - f, 0, r, f)] if f else []) + [(r, f, r2, h - f)] + ([(r2, h - f, r2 - f, h)] if f else []):
            lo, hi = halka(R0, z0), halka(R1, z1)
            for i in range(n): j = (i + 1) % n; s.face(None, [(i * q, z0), (i * q + q, z0), (i * q + q, z1), (i * q, z1)], mat, t, True, [lo[i], lo[j], hi[j], hi[i]])
        if cap:
            for z, R, o in ((0, r - f, -1), (h, r2 - f, 1)):
                if R > .01: s.face([m @ V((a * R, b * R, z)) for a, b in A[::o]], [(a * R, b * R) for a, b in A[::o]], mat, t)
        s.ic = eski
        if hit: s.hitbox(m @ M.Translation((0, 0, h / 2)), (r * 1.75, r * 1.75, h), hit)
        if col: s.block(c[0], c[1], r * .9, r * .9, c[2] + h)
    # ---- duvar ----
    def wall(s, a, b, h, t, out, inn=None, ops=(), z0=0, tout=(1, 1, 1), tin=(1, 1, 1), top=None, st=.8, surf='rock', solid=True, dy=.15):
        """a -> b yönünde sağ yüz dıştır. ops: (x, en, alt, üst). top(x): yıkık üst kenar"""
        if isinstance(tout, int): tout = rgb(tout)
        if isinstance(tin, int): tin = rgb(tin)
        inn = inn or out; a, b = V((*a, z0)), V((*b, z0)); L = (b - a).length; d = (b - a) / L; n = V((d.y, -d.x, 0)); Z = V((0, 0, 1)); step = .42 if top else st
        def cuts(lo, hi, extra, q):
            e = sorted({round(v, 4) for v in [lo, hi, *extra] if lo <= v <= hi}); r = []
            for p, w in zip(e, e[1:]): k = max(1, math.ceil((w - p) / q - .05)); r += [p + (w - p) * i / k for i in range(k)]
            return r + [hi]
        X = cuts(0, L, [v for o in ops for v in (o[0] - o[1] / 2, o[0] + o[1] / 2)], step); Zs = cuts(0, h, [v for o in ops for v in (o[2], o[3])], dy * 2 if top else st * 1.3)
        def on(i, j):
            if not (0 <= i < len(X) - 1 and 0 <= j < len(Zs) - 1): return False
            x, z = (X[i] + X[i + 1]) / 2, (Zs[j] + Zs[j + 1]) / 2
            if any(abs(x - o[0]) < o[1] / 2 and o[2] < z < o[3] for o in ops): return False
            return not top or z < top(x) or any(abs(x - o[0]) < o[1] / 2 + .3 and z < o[3] + .3 and o[2] < .1 for o in ops)
        P = lambda x, z, k: a + d * x + Z * z + n * (k * t / 2); ou, ov = s.r.random() * 3, 0; ed = mul(tout, .92)
        for i in range(len(X) - 1):
            for j in range(len(Zs) - 1):
                if not on(i, j): continue
                x0, x1, z, w = X[i], X[i + 1], Zs[j], Zs[j + 1]; uv = [(x0 + ou, z + z0), (x1 + ou, z + z0), (x1 + ou, w + z0), (x0 + ou, w + z0)]
                s.face([P(x0, z, 1), P(x1, z, 1), P(x1, w, 1), P(x0, w, 1)], uv, out, tout); ic = s.ic; s.ic = True; s.face([P(x1, z, -1), P(x0, z, -1), P(x0, w, -1), P(x1, w, -1)], [uv[1], uv[0], uv[3], uv[2]], inn, tin); s.ic = ic
                if not on(i - 1, j): s.face([P(x0, z, -1), P(x0, z, 1), P(x0, w, 1), P(x0, w, -1)], [(0, z), (t, z), (t, w), (0, w)], out, ed)
                if not on(i + 1, j): s.face([P(x1, z, 1), P(x1, z, -1), P(x1, w, -1), P(x1, w, 1)], [(0, z), (t, z), (t, w), (0, w)], out, ed)
                if not on(i, j + 1): s.face([P(x0, w, 1), P(x1, w, 1), P(x1, w, -1), P(x0, w, -1)], [(x0, 0), (x1, 0), (x1, t), (x0, t)], out, ed)
                if j and not on(i, j - 1): s.face([P(x0, z, -1), P(x1, z, -1), P(x1, z, 1), P(x0, z, 1)], [(x0, 0), (x1, 0), (x1, t), (x0, t)], out, ed)
        if not solid: return
        rz = math.atan2(d.y, d.x); i = 0; pat = lambda i: tuple(on(i, j) for j in range(len(Zs) - 1))
        while i < len(X) - 1:
            p = pat(i); k = i
            while k < len(X) - 1 and pat(k) == p: k += 1
            j = 0
            while j < len(p):
                if not p[j]: j += 1; continue
                q = j
                while q < len(p) and p[q]: q += 1
                c = P((X[i] + X[k]) / 2, (Zs[j] + Zs[q]) / 2, 0); sz = (X[k] - X[i], t, Zs[q] - Zs[j]); s.hitbox(M.Translation(c) @ M.Rotation(rz, 4, 'Z'), sz, surf)
                s.duvar_engel(c.x, c.y, sz[0] / 2, t / 2, Zs[j] + z0, Zs[q] + z0, rz)
                j = q
            i = k
    def odalar(s, h, t, out, inn=None, on=(), arka=(), sol=(), sag=(), W=None, D=None, **k):
        """dört duvar; sol ve sağ duvarlar ön ve arkanın arasına girer. Boşluk x'leri duvar ortasından ölçülür"""
        W, D = W or s.W, D or s.D; x, y = W / 2, D / 2 - t / 2; f = lambda L, l, sg=1: [(L / 2 + sg * o[0], *o[1:4]) for o in l]; tp = k.pop('tops', [None] * 4)
        s.wall((-x, -y), (x, -y), h, t, out, inn, f(W, on), top=tp[0], **k); s.wall((x, y), (-x, y), h, t, out, inn, f(W, arka, -1), top=tp[1], **k); q = D / 2 - t
        s.wall((x - t / 2, -q), (x - t / 2, q), h, t, out, inn, f(D - 2 * t, sag), top=tp[2], **k); s.wall((-x + t / 2, q), (-x + t / 2, -q), h, t, out, inn, f(D - 2 * t, sol, -1), top=tp[3], **k)
    def kalkan(s, x, D, h, rise, t, mat, inn=None, tint=(1, 1, 1), n=5, eks='x'):
        """beşik çatının üçgen kalkanı; x'te durur, y boyunca D (eks='y' ise tersi)"""
        if isinstance(tint, int): tint = rgb(tint)
        inn = inn or mat; Y = [(-.5 + i / (2 * n)) * D for i in range(2 * n + 1)]; H = lambda y: rise * (1 - abs(y) / (D / 2)); Q = (lambda a, y, z: (a, y, z)) if eks == 'x' else (lambda a, y, z: (-y, a, z))
        for sg in (-1, 1):
            out = sg * (x if x else 1) > 0; m = mat if out else inn; ic = s.ic; s.ic = not out or ic
            for y0, y1 in zip(Y, Y[1:]):
                q = [(y0, h), (y1, h), (y1, h + H(y1)), (y0, h + H(y0))]; q = [p for i, p in enumerate(q) if i < 2 or p[1] > h + .001]
                if sg < 0: q = q[::-1]
                s.face([Q(x + sg * t / 2, y, z) for y, z in q], [(y, z) for y, z in q], m, tint)
            s.ic = ic
        m = M.Translation(Q(x, 0, h + rise * .3)); s.hitbox(m, (t, D * .66, rise * .6) if eks == 'x' else (D * .66, t, rise * .6), 'rock')
    def besik(s, W, D, h, rise, mat, tint=(1, 1, 1), t=.09, over=.45, eks='x', delik=0, surf='wood', alt='tahta', mertek=1.1, tm=0x9a8a78):
        """beşik çatı: mahya x boyunca (eks='x') ya da y boyunca. delik: eksik levha oranı"""
        A, B = (W, D) if eks == 'x' else (D, W); L = A + over * 2; al = math.atan2(rise, B / 2); S = (B / 2 + over) / math.cos(al); R = (0, 0, 0 if eks == 'x' else PI / 2); base = M.Rotation(R[2], 4, 'Z'); n = max(1, round(L / 1.05))
        for sg in (-1, 1):
            mid = (B / 2 + over) / 2; z = h + rise - math.tan(al) * mid; keep = [not (delik and s.r.random() < delik) for _ in range(n * 2)]
            for i in range(n):
                for j in range(2):
                    if not keep[i * 2 + j]: continue
                    x = (i + .5) / n * L - L / 2; yy = sg * mid + sg * (j - .5) * S / 2 * math.cos(al); zz = z - (j - .5) * S / 2 * math.sin(al); c = base @ V((x, yy, zz + .1)); wob = s.r.uniform(-.012, .012) if delik else 0
                    s.box(c, (L / n + .002, S / 2 + (.02 if j else 0), t), mat, tint, (-sg * al + wob, 0, R[2]), grain=1, sh=.05 if mat != 'kiremit' else .03, hit=None)
            if not delik: s.hitbox(base @ M.Translation((0, sg * mid, z + .12)) @ M.Rotation(-sg * al, 4, 'X'), (L, S, .14), surf)
            else:
                for i in range(n):
                    for j in range(2):
                        if keep[i * 2 + j]: s.hitbox(base @ M.Translation(((i + .5) / n * L - L / 2, sg * mid + sg * (j - .5) * S / 2 * math.cos(al), z - (j - .5) * S / 2 * math.sin(al) + .12)) @ M.Rotation(-sg * al, 4, 'X'), (L / n, S / 2, .12), surf)
            if mertek:
                s.ic = True; k = max(2, round(A / mertek))
                for i in range(k + 1): x = (i / k - .5) * (A - .3); s.box(base @ V((x, sg * mid, z - .07)), (.09, S - .1, .15), alt, tm, (-sg * al, 0, R[2]))
                s.ic = False
        s.box(base @ V((0, 0, h + rise + .02)), (L, .26, .14), mat if mat != 'kiremit' else 'kiremit', tint, R)
        if mertek: s.box(base @ V((0, 0, h + rise - .22)), (A, .14, .2), alt, tm, R)
    def zemin(s, mat, tint=(1, 1, 1), W=None, D=None, etek='beton', te=0xb0a898, z=0):
        W, D = W or s.W, D or s.D; s.box((0, 0, -.9), (W + .12, D + .12, .935), etek, te, sub=2); ic = s.ic; s.ic = True; nx, ny = math.ceil(W / 1), math.ceil(D / 1); t = rgb(tint) if isinstance(tint, int) else tint
        for i in range(nx):
            for j in range(ny): p = [((u / nx - .5) * W, (v / ny - .5) * D, .05) for u, v in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]; s.face(p, [(q[0], q[1]) for q in p], mat, t)
        s.ic = ic; s.hitbox(M.Translation((0, 0, -.2)), (W + .1, D + .1, .5), 'rock')
    def tavan(s, z, t, mat, tint=(1, 1, 1), W=None, D=None, over=0, alt=None, talt=None, surf='rock', c=(0, 0)):
        W, D = (W or s.W) + over * 2, (D or s.D) + over * 2; s.box((c[0], c[1], z), (W, D, t), mat, tint, sub=1.1, hit=surf)
        if alt: s.ic, i = True, s.ic; s.box((c[0], c[1], z - .015), (W - over * 2 - .1, D - over * 2 - .1, .012), alt, talt or tint, sub=1); s.ic = i
    # ---- doğrama ----
    def yer(s, yuz, x, W=None, D=None):
        """cephe adı ve duvar boyunca x -> dünya noktası, dönüş, dışa bakan yön"""
        W, D = (W or s.W) / 2, (D or s.D) / 2; return {'on': (V((x, -D, 0)), 0), 'arka': (V((x, D, 0)), PI), 'sag': (V((W, x, 0)), PI / 2), 'sol': (V((-W, x, 0)), -PI / 2)}[yuz]
    def pencere(s, yuz, x, w, z0, z1, t, mat='tahta', tint=0xb8a890, kepenk=None, kep='tahta', denizlik='beton', tahta=0, W=None, D=None, cita=True):
        p, rz = s.yer(yuz, x, W, D); R = M.Rotation(rz, 4, 'Z'); at = lambda u, v, z: p + R @ V((u, v, z)); f = .07; r = (0, 0, rz); y = t * .55
        for u in (-1, 1): s.box(at(u * (w / 2 - f / 2), y, z0), (f, .1, z1 - z0), mat, tint, r, grain=2)
        for z in (z0, z1 - f): s.box(at(0, y, z), (w, .1, f), mat, tint, r, grain=0)
        if cita:
            if w > 1: s.box(at(s.r.choice((-.18, .18, 0)) * w, y, z0), (.035, .05, z1 - z0 if s.r.random() < .6 else (z1 - z0) * .45), mat, tint, r, grain=2)
            s.box(at(-w * .25, y, z0 + (z1 - z0) * .62), (w * .5, .045, .035), mat, tint, r, grain=0)
        if denizlik: s.box(at(0, .02, z0 - .07), (w + .24, t * .5 + .22, .08), denizlik, 0xc8c2b6, r, bev=.012)
        if kepenk:
            for u in (-1, 1):
                a = s.r.uniform(.05, .3) if s.r.random() < .75 else .9; q = at(u * (w / 2), -.03, z0); c = q + R @ V((u * w / 4 * math.cos(a), -w / 4 * math.sin(a), 0)); s.box(c, (w / 2 - .02, .04, z1 - z0), kep, kepenk, (s.r.uniform(-.02, .02), 0, rz - u * a), grain=2)
                for zz in (.18, .75): s.box(c + V((0, 0, (z1 - z0) * zz)) + R @ V((0, -.03, 0)), (w / 2 - .08, .03, .08), kep, kepenk, (0, 0, rz - u * a), grain=0)
        for i in range(tahta): z = z0 + (z1 - z0) * (i + .5) / tahta; s.box(at(0, -.02, z - .08), (w + .3, .035, .16), 'tahta', 0xa89880, (0, s.r.uniform(-.1, .1), rz), grain=0)
    def kapi(s, yuz, x, w, h, t, mat='tahta', tint=0x9c8a74, kanat=None, W=None, D=None, km='tahta', acik='ic', esik='beton'):
        p, rz = s.yer(yuz, x, W, D); R = M.Rotation(rz, 4, 'Z'); at = lambda u, v, z: p + R @ V((u, v, z)); f = .11; r = (0, 0, rz)
        for u in (-1, 1): s.box(at(u * (w / 2 - f / 2 + .03), t / 2, 0), (f, t + .08, h), mat, tint, r, grain=2)
        s.box(at(0, t / 2, h - .05), (w + .24, t + .1, .16), mat, tint, r, grain=0); s.box(at(0, 0, -.1), (w + .3, .7, .14), esik, 0xb8b0a4, r, bev=.02)
        if kanat:
            v = t + .06 if acik == 'ic' else -.06
            for u in (-1, 1):
                c = at(u * (w / 2 + w / 4 + .03), v, .07); s.box(c, (w / 2 - .02, .05, h - .12), km, kanat, (0, 0, rz + s.r.uniform(-.03, .03)), grain=2)
                yy = .035 if acik == 'ic' else -.035; rr, s.r = s.r, s.r2
                for zz in (.25, h - .55):
                    s.r = rr; s.box(c + V((0, 0, zz)) + R @ V((0, yy, 0)), (w / 2 - .1, .03, .12), km, mul(rgb(kanat), .85), r, grain=0); s.r = s.r2; s.box(c + V((0, 0, zz + .035)) + R @ V((-u * w * .06, yy * 1.5, 0)), (w * .3, .008, .05), 'duz', 0x34302c, r)
                    for k in range(4): s.percin(c + V((0, 0, zz + .06)) + R @ V((-u * w * .06 + (k - 1.5) * w * .08, yy * 1.68, 0)), R @ V((0, yy, 0)), .011)
                    s.cyl(c + V((0, 0, zz)) + R @ V((-u * w * .235, yy * 1.3, 0)), .016, .12, 'duz', 0x2c2a28)
                for y3 in (-1, 1): s.box(c + V((0, 0, .98)) + R @ V((u * (w / 4 - .1), y3 * .032, 0)), (.05, .012, .2), 'duz', 0x4a4640, r); s.cyl(c + V((0, 0, 1.1)) + R @ V((u * (w / 4 - .1), y3 * .035, 0)), .01, .045, 'duz', 0x5a564e, tuple((M.Rotation(rz, 3, 'Z') @ V((0, y3, 0))).to_track_quat('Z', 'Y').to_euler())); s.box(c + V((0, 0, 1.09)) + R @ V((u * (w / 4 - .15), y3 * .078, 0)), (.13, .016, .022), 'duz', 0x5a564e, r)
                s.r = rr
    # ---- eşya ----
    def lamba(s, x, y, z, k=8, r=11, c=0xffd9a0, ip=.7):
        s.cyl((x, y, z), .012, ip, 'duz', 0x202020, n=5); s.cyl((x, y, z - .02), .2, .14, 'duz', 0x3c5248, n=12, r2=.05); s.cyl((x, y, z - .09), .055, .09, 'isik', c, n=8); s.lamps.append([x, y, z - .15, c, r, k, .8])
    def floresan(s, x, y, z, L=1.3, rz=0, k=9, r=11, c=0xe4f0ff): s.box((x, y, z), (L, .16, .07), 'duz', 0xb8bcb8, (0, 0, rz)); s.box((x, y, z - .035), (L - .1, .06, .035), 'isik', c, (0, 0, rz)); s.lamps.append([x, y, z - .2, c, r, k, .7])
    def masa(s, x, y, L=1.8, D=.9, h=.78, rz=0, mat='tahta', tint=0xb09878, col=True):
        R = M.Rotation(rz, 4, 'Z'); at = lambda u, v, z: V((x, y, z)) + R @ V((u, v, 0)); r = (0, 0, rz); s.box(at(0, 0, h - .06), (L, D, .06), mat, tint, r, bev=.012, hit='wood', grain=0)
        for u in (-1, 1):
            for v in (-1, 1): s.box(at(u * (L / 2 - .08), v * (D / 2 - .08), .05), (.08, .08, h - .1), mat, tint, r)
        s.box(at(0, 0, h - .18), (L - .12, D - .14, .12), mat, tint, r, grain=0)
        if col: s.block(x, y, L / 2, D / 2, h, rz)
    def tabure(s, x, y, rz=0, tint=0xa08868, yan=False):
        if yan: s.box((x, y, .16), (.36, .05, .36), 'tahta', tint, (.3, 0, rz)); s.box((x + .1, y, .1), (.05, .42, .05), 'tahta', tint, (0, 0, rz)); return
        s.box((x, y, .47), (.38, .38, .045), 'tahta', tint, (0, 0, rz), bev=.01)
        for u in (-1, 1):
            for v in (-1, 1): q = M.Rotation(rz, 4, 'Z') @ V((u * .14, v * .14, 0)); s.box((x + q.x, y + q.y, .05), (.04, .04, .43), 'tahta', tint, (0, 0, rz))
    def sira(s, x, y, L=1.8, rz=0, tint=0xa08868): s.box((x, y, .44), (L, .34, .05), 'tahta', tint, (0, 0, rz), bev=.01, hit='wood', grain=0); R = M.Rotation(rz, 4, 'Z'); [s.box(V((x, y, .05)) + R @ V((u * (L / 2 - .2), 0, 0)), (.06, .28, .4), 'tahta', tint, (0, 0, rz)) for u in (-1, 1)]
    def raf(s, x, y, L=2, D=.45, h=2, rz=0, n=4, mat='tahta', tint=0x9c8870, ne='kutu', col=True):
        R = M.Rotation(rz, 4, 'Z'); at = lambda u, v, z: V((x, y, z)) + R @ V((u, v, 0)); r = (0, 0, rz)
        for u in (-1, 1): s.box(at(u * (L / 2 - .03), 0, .05), (.05, D, h), mat, tint, r)
        s.box(at(0, D / 2 - .012, .05), (L - .1, .02, h), mat, mul(rgb(tint), .7), r, grain=2)
        for i in range(n):
            z = .05 + (i + .15) * h / n; s.box(at(0, 0, z), (L - .1, D - .03, .035), mat, tint, r, grain=0); u = -L / 2 + .2
            while u < L / 2 - .2:
                if s.r.random() < .3: u += .22; continue
                w = s.r.uniform(.1, .3); hh = min(s.r.uniform(.12, .32), h / n - .1)
                if ne == 'sise': w = .08; s.cyl(at(u, 0, z + .035), .036, hh * .8, 'duz', s.r.choice((0x3a5a38, 0x6a4020, 0x8a9a90, 0x7a2a20)), n=7, r2=.03); s.cyl(at(u, 0, z + .035 + hh * .8), .014, .07, 'duz', 0x2a3a28, n=5)
                elif ne == 'comlek': w = .24; s.cyl(at(u, 0, z + .035), .07, hh * .5, 'duz', 0xa86038, n=9, r2=.11); s.cyl(at(u, 0, z + .035 + hh * .5), .11, hh * .35, 'duz', 0x9a5430, n=9, r2=.06)
                else:
                    v, mt, ct, dz = s.r.uniform(-.04, .04), s.r.choice(('tahta', 'duz', 'duz')), s.r.choice((0x6a7a58, 0xb09468, 0x8a4a38, 0x5a6a78, 0xc0b8a0)), s.r.uniform(-.1, .1); q = s.r2.random(); rr, s.r = s.r, s.r2
                    if q < .38: # konserveler
                        for k in range(max(1, int(w / .095))):
                            for j in range(2):
                                if s.r.random() < .85:
                                    for g in range(1 + (hh > .2 and s.r.random() < .5)): P = at(u - w / 2 + .05 + k * .095, (j - .5) * .11 - .03, z + .035 + g * .108); s.cyl(P, .041, .105, 'duz', 0xa8a49a, n=12); s.cyl(P + V((0, 0, .014)), .0425, .077, 'duz', ct, n=12, cap=False)
                    elif q < .6: # cephane kutusu
                        s.box(at(u, v, z + .035), (max(.14, w * .8), D * .6, hh * .8), 'duz', 0x4a5238, (0, 0, rz + dz)); s.box(at(u, v, z + .035 + hh * .8), (max(.15, w * .8 + .012), D * .62, .022), 'duz', 0x434a32, (0, 0, rz + dz)); s.box(at(u, v, z + .06 + hh * .8), (.09, .018, .018), 'duz', 0x2c3024, (0, 0, rz + dz)); s.box(at(u, v - D * .305, z + .05 + hh * .5), (.03, .014, .07), 'duz', 0x2c3024, (0, 0, rz + dz))
                    else: # mukavva ya da tahta kutu
                        s.box(at(u, v, z + .035), (w, D * .65, hh), 'tahta' if mt == 'tahta' else 'cuval', ct if mt == 'tahta' else 0xc8a478, (0, 0, rz + dz), bev=.004); s.box(at(u, v, z + .035 + hh), (.045, D * .652, .0125), 'duz', 0x9a8458, (0, 0, rz + dz))
                    s.r = rr
                u += w + .07
        s.hitbox(M.Translation(at(0, D * .3, .05 + h / 2)) @ M.Rotation(rz, 4, 'Z'), (L, D * .4, h), 'wood')
        if col: s.block(x, y, L / 2, D / 2, h, rz)
    def dolap(s, x, y, n=3, rz=0, tint=0x5f7068, h=1.85):
        for i in range(n): q = M.Rotation(rz, 4, 'Z') @ V(((i - (n - 1) / 2) * .46, 0, 0)); s.box((x + q.x, y + q.y, .05), (.45, .48, h), 'duz', tint, (0, 0, rz), bev=.012); q2 = q + M.Rotation(rz, 4, 'Z') @ V((0, -.25, 0)); s.box((x + q2.x, y + q2.y, .12), (.38, .015, h - .14), 'duz', mul(rgb(tint), 1.15), (0, 0, rz)); q3 = q + M.Rotation(rz, 4, 'Z') @ V((.13, -.265, 0)); s.box((x + q3.x, y + q3.y, 1), (.03, .03, .14), 'duz', 0x202422, (0, 0, rz)); [s.box((x + q2.x, y + q2.y, h - .3 + k * .06), (.22, .03, .02), 'duz', 0x20241f, (0, 0, rz)) for k in range(3)]
        s.hitbox(M.Translation((x, y, .05 + h / 2)) @ M.Rotation(rz, 4, 'Z'), (n * .46, .5, h), 'metal'); s.block(x, y, n * .23, .25, h, rz)
    def ranza(s, x, y, rz=0, tint=0x4c5850, bat=0x6f7350, kat=2):
        R = M.Rotation(rz, 4, 'Z'); at = lambda u, v, z: V((x, y, z)) + R @ V((u, v, 0)); r = (0, 0, rz); H = 1.75 if kat > 1 else .85
        for u in (-1, 1):
            for v in (-1, 1): s.box(at(u * 1, v * .42, .05), (.055, .055, H), 'duz', tint, r)
            s.box(at(u * 1, 0, H - .1), (.04, .84, .05), 'duz', tint, r); s.box(at(u * 1, 0, .7), (.04, .84, .04), 'duz', tint, r)
        for i in range(kat): z = .42 + i * .95; s.box(at(0, 0, z), (1.98, .86, .06), 'duz', tint, r); s.yumusak(at(0, 0, z + .05), (1.94, .84, .15), 'cuval', 0xc8c0a8, r, us=(9, 5), dal=.008, n=(28, 12)); s.yumusak(at(.2, 0, z + .13), (1.47, .9, .1), 'cuval', bat, r, us=(8, 4), dal=.022, n=(32, 12)); s.yumusak(at(-.76, 0, z + .18), (.38, .62, .13), 'cuval', 0xd8d2c0, r, us=(4, 2.4), dal=.012); s.hitbox(M.Translation(at(0, 0, z + .08)) @ M.Rotation(rz, 4, 'Z'), (2, .86, .22), 'sand')
        s.block(x, y, 1.02, .45, H if kat > 1 else .7, rz)
    def soba(s, x, y, ust, tint=0x2c2a28): s.cyl((x, y, .16), .27, .72, 'duz', tint, n=12, hit='metal', col=True); s.cyl((x, y, .88), .3, .05, 'duz', tint, n=12); s.box((x, y - .27, .3), (.24, .04, .2), 'isik', 0xff7a30); [s.box((x + a, y + b, .05), (.05, .05, .12), 'duz', tint) for a in (-.16, .16) for b in (-.16, .16)]; s.cyl((x, y, .93), .075, ust - .93, 'duz', 0x3a3633, n=8); s.lamps.append([x, y - .6, .5, 0xff8a40, 5, 5, .3])
    def tezgah(s, x, y, L, D=.6, h=1.02, rz=0, mat='tahta', tint=0x8a6c50, ust=0xb09070):
        R = M.Rotation(rz, 4, 'Z'); r = (0, 0, rz); s.box((x, y, .05), (L, D - .1, h - .1), mat, tint, r, sub=.9, grain=2, hit='wood'); s.box((x, y, h - .06), (L + .1, D + .06, .07), 'tahta', ust, r, bev=.015, grain=0); k = max(2, round(L / .8))
        for i in range(k + 1): q = R @ V(((i / k - .5) * (L - .08), -D / 2 + .04, 0)); s.box((x + q.x, y + q.y, .05), (.08, .04, h - .12), 'tahta', mul(rgb(tint), 1.1), r)
        s.block(x, y, L / 2, D / 2, h, rz)
    def kasa(s, x, y, a=.8, z=.05, rz=0, tint=0xb09a78, col=True):
        r = (0, 0, rz); R = M.Rotation(rz, 4, 'Z'); s.r.uniform(-.08, .08), s.r.random(), s.r.random(); s.hitbox(M.Translation((x, y, z + .02 + a * .47)) @ M.Rotation(rz, 4, 'Z'), (a * .94,) * 3, 'wood'); w = a * .94 / 5; rr = s.r; s.r = s.r2; koyu = mul(rgb(tint), .16)
        s.box((x, y, z + .04), (a * .86, a * .86, a * .86), 'tahta', koyu, r)
        for i in range(5):
            h = (i - 2) * w
            for sg in (-1, 1):
                q = R @ V((0, sg * (a * .47 - .012), 0)); s.box((x + q.x, y + q.y, z + .02 + (i + .04) * w), (a * .93, .022, w * .92), 'tahta', tint, (0, 0, rz + s.r.uniform(-.006, .006)), grain=0, sh=.2); q = R @ V((sg * (a * .47 - .012), 0, 0)); s.box((x + q.x, y + q.y, z + .02 + (i + .04) * w), (.022, a * .93, w * .92), 'tahta', tint, r, grain=1, sh=.2)
            q = R @ V((0, h, 0)); s.box((x + q.x, y + q.y, z + a * .94), (a * .97, w * .93, .024), 'tahta', tint, (0, 0, rz + s.r.uniform(-.008, .008)), grain=0, sh=.2)
            for sg in (-1, 1): q = R @ V((sg * (a / 2 - .05), h, 0)); s.percin((x + q.x, y + q.y, z + a * .94 + .024), (0, 0, 1), .007)
        for u in (-1, 1):
            for v in (-1, 1):
                for k in (.12, .5, .88): q = R @ V((u * (a / 2 - .04), v * (a / 2 + .003), 0)); s.percin((x + q.x, y + q.y, z + a * k), R @ V((0, v, 0)), .008); q = R @ V((u * (a / 2 + .003), v * (a / 2 - .04), 0)); s.percin((x + q.x, y + q.y, z + a * k), R @ V((u, 0, 0)), .008)
        s.r = rr
        for u in (-1, 1):
            for v in (-1, 1): q = R @ V((u * (a / 2 - .04), v * (a / 2 - .04), 0)); s.box((x + q.x, y + q.y, z), (.085, .085, a), 'tahta', mul(rgb(tint), .82), r)
        for v in (-1, 1):
            for zz in (0, a - .08): q = R @ V((0, v * (a / 2 - .015), 0)); s.box((x + q.x, y + q.y, z + zz), (a - .1, .04, .08), 'tahta', mul(rgb(tint), .82), r); q = R @ V((v * (a / 2 - .015), 0, 0)); s.box((x + q.x, y + q.y, z + zz), (.04, a - .1, .08), 'tahta', mul(rgb(tint), .82), r)
        if col and z < .5: s.block(x, y, a / 2, a / 2, z + a, rz)
    def fici(s, x, y, tint=0x4a6a72, mat='duz', h=.9):
        s.cyl((x, y, .05), .29, h, mat, tint, n=14, hit='metal', col=True); [s.cyl((x, y, .05 + h * k), .305, .035, mat, tint, n=14) for k in (.02, .33, .65, .96)]
    def cuvallar(s, x, y, n=4, kat=2, rz=0, tint=0xa89878, L=.62):
        R = M.Rotation(rz, 4, 'Z')
        for k in range(kat):
            for i in range(n - k % 2): q = R @ V(((i - (n - 1 - k % 2) / 2) * L, s.r.uniform(-.03, .03), 0)); s.yumusak((x + q.x, y + q.y, .045 + k * .2), (L * 1.06, .46, .245), 'cuval', tint, (s.r.uniform(-.04, .04), s.r.uniform(-.04, .04), rz + s.r.uniform(-.06, .06)), bogum=1)
        h = kat * .2 + .03; s.hitbox(M.Translation((x, y, .05 + h / 2)) @ M.Rotation(rz, 4, 'Z'), (n * L, .4, h), 'sand'); s.block(x, y, n * L / 2, .21, h + .05, rz)
    def panel(s, x, y, L=1.6, h=1.9, rz=0, tint=0x707c78, D=.45, masa=False):
        """düğmeli, ışıklı kumanda dolabı"""
        R = M.Rotation(rz, 4, 'Z'); at = lambda u, v, z: V((x, y, z)) + R @ V((u, v, 0)); r = (0, 0, rz); s.box(at(0, 0, .05), (L, D, h), 'duz', tint, r, bev=.015, hit='metal'); f = -D / 2 - .006; n = max(1, round(L / .55))
        if masa: s.box(at(0, -D / 2 - .16, .05), (L, .36, .82), 'duz', mul(rgb(tint), .9), r, hit='metal'); s.block(*at(0, -D / 2 - .16, 0)[:2], L / 2, .18, .87, rz)
        for i in range(n):
            u = (i - (n - 1) / 2) * L / n; s.box(at(u, f, h * .62), (L / n * .72, .02, h * .24), 'duz', 0x1c2422, r); k = s.r.random()
            if k < .45: s.box(at(u, f - .012, h * .64), (L / n * .6, .01, h * .19), 'isik', s.r.choice((0x2a7050, 0x306a80, 0x7a6020)), r)
            else: [s.cyl(at(u + (j - .5) * .2, f, h * .75), .07, .03, 'duz', 0xd8d8cc, (PI / 2, 0, rz), n=10) for j in range(2)]
            for j in range(5): s.box(at(u + (j - 2) * L / n * .13, f - .006, h * .5), (.03, .025, .03), 'isik' if s.r.random() < .55 else 'duz', s.r.choice((0xd02818, 0x30c050, 0xe0a020, 0xc0c0b0)), r)
            s.box(at(u, f, h * .1), (L / n * .8, .015, h * .32), 'duz', mul(rgb(tint), 1.12), r)
        s.block(x, y, L / 2, D / 2, h, rz)
    def telsiz(s, x, y, z=.78, rz=0): R = M.Rotation(rz, 4, 'Z'); at = lambda u, v, w: V((x, y, z + w)) + R @ V((u, v, 0)); r = (0, 0, rz); s.box(at(0, 0, 0), (.5, .3, .32), 'duz', 0x4a543c, r, bev=.012); s.box(at(-.08, -.155, .16), (.24, .01, .09), 'isik', 0xb89040, r); [s.cyl(at(u, -.15, .08), .03, .03, 'duz', 0x181818, (PI / 2, 0, rz), n=8) for u in (-.17, -.06, .06, .17)]; s.cyl(at(.22, .1, .3), .008, .7, 'duz', 0x181818, n=4)
    def tabela(s, yuz, x, z, w, h, tint, out=.06, W=None, D=None, mat='tahta'): p, rz = s.yer(yuz, x, W, D); q = p + M.Rotation(rz, 4, 'Z') @ V((0, -out, 0)); s.box((q.x, q.y, z), (w, .05, h), mat, tint, (0, 0, rz), grain=0); [s.box((q.x, q.y, zz), (w + .08, .08, .06), 'tahta', mul(rgb(tint), .6), (0, 0, rz), grain=0) for zz in (z - .03, z + h - .03)]
    def baca(s, x, y, z0, h, mat='tugla', a=.62, tint=(1, 1, 1)): s.box((x, y, z0), (a, a, h), mat, tint, sub=.7, hit='rock'); s.box((x, y, z0 + h), (a + .14, a + .14, .12), mat, tint)
    def sutun(s, x, y, h, a=.3, mat='bduvar', tint=(1, 1, 1), yuv=False):
        if yuv: s.cyl((x, y, .05), a / 2, h, mat, tint, n=14, hit='rock', r2=a * .44)
        else: s.box((x, y, .05), (a, a, h), mat, tint, sub=.8, bev=0, hit='rock')
        s.block(x, y, a / 2, a / 2, h)
    def kirisler(s, z, W, D, d=1.2, a=.16, tint=0x8a7864, eks='y', mat='tahta', uz=0):
        A = W if eks == 'y' else D; n = max(1, round(A / d))
        for i in range(n): u = ((i + .5) / n - .5) * A; s.box((u, 0, z) if eks == 'y' else (0, u, z), (a, D + uz, a * 1.2) if eks == 'y' else (W + uz, a, a * 1.2), mat, tint, (0, 0, s.r.uniform(-.01, .01)))

    # ---- bitiş ----
    def bitir(s):
        me = bpy.data.meshes.new(s.name); s.bm.normal_update(); s.bm.to_mesh(me); me.color_attributes.new('golge', 'FLOAT_COLOR', 'CORNER')
        for m in s.mats: me.materials.append(malzeme(m))
        s.ob = bpy.data.objects.new(s.name, me); bpy.context.scene.collection.objects.link(s.ob); s.golge(me); s.me = me; return s
    def golge(s, me, N=44):
        """gök görünürlüğü ve yakın köşe koyuluğu: köşe başına ışın atılır"""
        bvh = BVHTree.FromBMesh(s.bm); rnd = random.Random(5); dirs = []
        for i in range(N): u, a = (i + .5) / N, i * 2.39996; r = math.sqrt(u); dirs.append((r * math.cos(a), r * math.sin(a), math.sqrt(1 - u)))
        out = np.ones((len(me.loops), 4), np.float32); ton = np.zeros(len(me.loops) * 4, np.float32); me.color_attributes['ton'].data.foreach_get('color', ton); memo = {}
        for p in me.polygons:
            if me.materials[p.material_index].name.startswith('isik'): continue
            n = p.normal; c = p.center; t = n.orthogonal().normalized(); b = n.cross(t)
            for li in p.loop_indices:
                v = me.vertices[me.loops[li].vertex_index].co; key = (round(v.x, 2), round(v.y, 2), round(v.z, 2), round(n.x, 1), round(n.y, 1), round(n.z, 1)); k = memo.get(key)
                if k is None:
                    o = v.lerp(c, min(.3, .07 / max(.05, (c - v).length))) + n * .012; gv = nr = 0
                    for x, y, z in dirs:
                        d = t * x + b * y + n * z; h = bvh.ray_cast(o, d, 40)[3]
                        if h is not None: nr += min(1, h / 1.3); continue
                        nr += 1; gv += .62 if d.z < -.02 and o.z < 30 else 1
                    k = memo[key] = (.5 + .5 * (gv / N) ** .55) * (.62 + .38 * nr / N)
                out[li, :3] = k
        out[:, :3] *= ton.reshape(-1, 4)[:, :3]; me.color_attributes['golge'].data.foreach_set('color', out.ravel())
    def veri(s):
        """malzeme başına köşe dizileri"""
        me = s.me; me.calc_loop_triangles(); n = len(me.loops); co = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); vi = np.zeros(n, np.int32); me.loops.foreach_get('vertex_index', vi); uv = np.zeros(n * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
        nr = np.zeros(n * 3, np.float32); me.corner_normals.foreach_get('vector', nr); nr = nr.reshape(-1, 3); cl = np.zeros(n * 4, np.float32); me.color_attributes['golge'].data.foreach_get('color', cl); cl = cl.reshape(-1, 4); T = len(me.loop_triangles); tl = np.zeros(T * 3, np.int32); me.loop_triangles.foreach_get('loops', tl); tm = np.zeros(T, np.int32); me.loop_triangles.foreach_get('material_index', tm); tl = tl.reshape(-1, 3)
        conv = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1); P, Nn = conv(co[vi]), conv(nr); r = []
        for i, m in enumerate(s.mats):
            L = tl[tm == i].ravel()
            if not len(L): continue
            q = np.concatenate([np.round(P[L], 4), np.round(uv[L], 3), np.round(Nn[L] * 127), np.clip(np.round(cl[L, :3] * 200), 0, 255)], 1).astype(np.float32); u, inv = np.unique(q, axis=0, return_inverse=True); r.append((m, u, inv.ravel()))
        return r

def malzeme(n):
    m = bpy.data.materials.get(n)
    if m: return m
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .85; k = n.replace('_ic', '').replace('_es', ''); c = nt.nodes.new('ShaderNodeVertexColor'); c.layer_name = 'ton'; f = os.path.join(TEXD, f'z_{k}_renk.webp')
    if k == 'isik': nt.links.new(c.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 4
    elif os.path.exists(f):
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f, check_existing=True); mp = nt.nodes.new('ShaderNodeMapping'); u = nt.nodes.new('ShaderNodeUVMap'); mp.inputs['Scale'].default_value = (1 / TILE.get(k, 1),) * 3; nt.links.new(u.outputs[0], mp.inputs[0]); nt.links.new(mp.outputs[0], t.inputs[0]); x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(c.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs['Base Color'])
    else: nt.links.new(c.outputs[0], b.inputs['Base Color'])
    return m

def yaz(path, bs, veri=None, isik=None):
    """binaları tek gltf.json'a yazar; her bina bir düğüm, ölçü, engel ve lambalar düğümün ek bilgisinde"""
    buf = bytearray(); V_, A, me, no, mt = [], [], [], [], []
    def acc(a, comp, typ, target, norm=False, mm=False):
        while len(buf) % 4: buf.append(0)
        V_.append(dict(buffer=0, byteOffset=len(buf), byteLength=a.nbytes, target=target, **(dict(byteStride=a.nbytes // len(a)) if target == 34962 else {}))); buf.extend(a.tobytes()); d = dict(bufferView=len(V_) - 1, componentType=comp, count=len(a), type=typ)
        if norm: d['normalized'] = True
        if mm: d['min'], d['max'] = a.min(0).tolist(), a.max(0).tolist()
        A.append(d); return len(A) - 1
    def mat(n):
        for i, m in enumerate(mt):
            if m['name'] == n: return i
        mt.append(dict(name=n)); return len(mt) - 1
    for bi, b in enumerate(bs):
        pr = []
        for m, u, ix in (veri[bi]() if veri else b.veri()):
            n = np.zeros((len(u), 4), np.int8); n[:, :3] = u[:, 5:8]; c = np.full((len(u), 4), 255, np.uint8); c[:, :3] = u[:, 8:11]; pr.append(dict(attributes=dict(POSITION=acc(u[:, :3].astype(np.float32), 5126, 'VEC3', 34962, mm=True), TEXCOORD_0=acc(u[:, 3:5].astype(np.float32), 5126, 'VEC2', 34962), NORMAL=acc(n[:, :4], 5120, 'VEC3', 34962, True), COLOR_0=acc(c, 5121, 'VEC4', 34962, True), **(dict(TEXCOORD_1=acc(u[:, 11:13].astype(np.uint16), 5123, 'VEC2', 34962, True), _ISIK=acc(u[:, 13:17].astype(np.uint8), 5121, 'VEC4', 34962, True)) if veri else {})), indices=acc(ix.astype(np.uint32 if len(u) > 65535 else np.uint16), 5125 if len(u) > 65535 else 5123, 'SCALAR', 34963), material=mat(m)))
        for sf, (P, I) in b.hit.items(): p = np.array(P, np.float32).reshape(-1, 3); p = np.stack([p[:, 0], p[:, 2], -p[:, 1]], 1).astype(np.float32); pr.append(dict(attributes=dict(POSITION=acc(p.copy(), 5126, 'VEC3', 34962, mm=True)), indices=acc(np.array(I, np.uint16), 5123, 'SCALAR', 34963), material=mat('hit_' + sf)))
        me.append(dict(name=b.name, primitives=pr)); r2 = lambda l: [round(v, 3) if isinstance(v, float) else v for v in l]
        no.append(dict(name=b.name, mesh=len(me) - 1, extras=dict(w=b.W, d=b.D, **(b.ekler() if hasattr(b, 'ekler') else dict(col=[r2([x, -y, hx, hy, t, rz]) for x, y, hx, hy, t, rz in b.col])), lamps=[r2([x, z, -y, c, r, k, g]) for x, y, z, c, r, k, g in b.lamps])))
        print(b.name, 'köşe', sum(A[p['attributes']['POSITION']]['count'] for p in pr), 'üçgen', sum(A[p['indices']]['count'] for p in pr) // 3, 'parça', len(pr), 'engel', len(b.col))
    j = dict(asset=dict(version='2.0', generator='Ada Harekati binalar.py, Blender ' + bpy.app.version_string), extensionsUsed=['KHR_mesh_quantization'], extensionsRequired=['KHR_mesh_quantization'], scene=0, scenes=[dict(nodes=list(range(len(no))))], nodes=no, meshes=me, materials=mt, accessors=A, bufferViews=V_, buffers=[dict(byteLength=len(buf), uri='data:application/octet-stream;base64,' + base64.b64encode(bytes(buf)).decode())])
    if isik: j['isik'] = isik
    json.dump(j, open(path, 'w'), separators=(',', ':')); print(os.path.basename(path), os.path.getsize(path) // 1024, 'KB')
