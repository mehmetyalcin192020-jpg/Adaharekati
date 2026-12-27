"""Çok katlı ana binaların takımı: kat, merdiven, bodrum, kapı yeri. Ölçüler metre; x sağ, y ileri (giriş -y'de), z yukarı; kat döşemesinin üstü z + .05.
Her yürünen yüzey 'plaka' olarak da yazılır: oyundaki askerler katlar arasında bunlarla yol bulur."""
import sys, os, math, random
from contextlib import contextmanager
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from yapi import *

class Ana(Bina):
    def __init__(s, name, W, D, seed=1):
        super().__init__(name, W, D, seed); s.plakalar = []; s.kapilar = []; s.sira = []; s.es = False; s.kalite = 1; s.damZ = 99.; s.dip = 0.; s.bos_ = []; s.govde = [(-W / 2, W / 2, -D / 2, D / 2)]
    # ---- temel ----
    def mi(s, m):
        if m != 'isik':
            if s.ic: m += '_ic'
            if s.es: m += '_es'
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def icte(s, c): return abs(c[0]) < s.W / 2 - .25 and abs(c[1]) < s.D / 2 - .25 and c[2] < s.damZ
    def block(s, x, y, hx, hy, tall, rz=0, z0=0.): s.col.append([x, y, hx, hy, z0, tall, rz])
    def duvar_engel(s, x, y, hx, hy, z0, z1, rz): s.block(x, y, hx, hy, z1, rz, z0)
    @contextmanager
    def yerde(s, x=0, y=0, z=0, rz=0, esya=True):
        """içindeki her şey (x, y, z) noktasına, rz kadar dönmüş kurulur. esya: uzaktan çizilmeyen döşeme"""
        n, h, c, l = len(s.bm.verts), {k: len(v[0]) for k, v in s.hit.items()}, len(s.col), len(s.lamps); e, s.es = s.es, esya; i, s.ic = s.ic, True
        yield
        s.es, s.ic = e, i; m = M.Translation((x, y, z)) @ M.Rotation(rz, 4, 'Z'); s.bm.verts.ensure_lookup_table()
        for j in range(n, len(s.bm.verts)): s.bm.verts[j].co = m @ s.bm.verts[j].co
        for k, (P, _) in s.hit.items():
            a = h.get(k, 0)
            for j in range(a, len(P), 3): q = m @ V(P[j:j + 3]); P[j:j + 3] = [q.x, q.y, q.z]
        for q in s.col[c:]: p = m @ V((q[0], q[1], 0)); q[0], q[1] = p.x, p.y; q[4] += z; q[5] += z; q[6] += rz
        for q in s.lamps[l:]: p = m @ V(q[:3]); q[:3] = [p.x, p.y, p.z]
    # ışık haritadan geldiği için yüzeyler seyrek bölünür; döşeme parçaları sadedir
    def box(s, c, size, mat, tint=(1, 1, 1), rot=(0, 0, 0), bev=0, hit=None, col=False, grain=None, sub=0, sh=.08): super().box(c, size, mat, tint, rot, min(bev, .02) if bev or s.kalite else 0, hit, col, grain, max(sub, 4.5) if sub else (0 if s.kalite or min(size) > .16 else 9), sh)
    def yumusak(s, c, size, mat, tint, rot=(0, 0, 0), us=(4, 3), dal=.012, bogum=0, n=(18, 12), k=1.0): super().yumusak(c, size, mat, tint, rot, us, dal, bogum, (min(n[0], 9), min(n[1], 6)), k)
    def kenar_say(s, n, r): return 8 if r == 4.0 and n == 8 else 5 if r < .012 else 6 if r < .05 else 9 if r < .15 else max(12, min(n + 2, 20))
    def sade(ad):
        def f(s, *a, **k):
            q, s.kalite = s.kalite, 0; getattr(Bina, ad)(s, *a, **k); s.kalite = q
        return f
    kasa, raf, dolap = sade('kasa'), sade('raf'), sade('dolap'); percin = lambda s, *a, **k: None
    # ---- katlar ----
    def plaka(s, kat, x0, x1, y0, y1, z0, z1=None, eks='x'): s.plakalar.append([kat, x0, x1, y0, y1, z0, z0 if z1 is None else z1, 0 if eks == 'x' else 1])
    def kat(s, no, z, mat, tint=0xb0a898, kalin=.26, alt=None, talt=0xd8d0c0, delik=(), alan=None, surf='rock', yuru=True):
        """döşeme: üstü z + .05. delik: [(x0, x1, y0, y1)] merdiven boşlukları"""
        A = [alan] if alan and not isinstance(alan, list) else alan or [(-s.W / 2 + .1, s.W / 2 - .1, -s.D / 2 + .1, s.D / 2 - .1)]
        for x0, x1, y0, y1 in A:
            ys = sorted({y0, y1, *(min(max(v, y0), y1) for d in delik for v in d[2:])})
            for a, b in zip(ys, ys[1:]):
                if b - a < .02: continue
                m = (a + b) / 2; xs = [x0]; H = sorted((max(d[0], x0), min(d[1], x1)) for d in delik if d[2] < m < d[3] and d[1] > x0 and d[0] < x1); p = x0; P = []
                for u, v in H:
                    if u > p + .02: P.append((p, u))
                    p = max(p, v)
                if x1 > p + .02: P.append((p, x1))
                for u, v in P:
                    c = ((u + v) / 2, m, z + .05 - kalin); i, s.ic = s.ic, True; s.box(c, (v - u, b - a, kalin), mat, tint, sub=1.1, sh=0, hit=surf)
                    if alt: s.box((c[0], c[1], z + .05 - kalin - .014), (v - u, b - a, .012), alt, talt, sub=1.1, sh=0)
                    s.ic = i
                    if yuru: s.plaka(no, u, v, a, b, z + .05)
    def duvarlar(s, z, h, t, out, inn=None, on=(), arka=(), sol=(), sag=(), **k): s.odalar(h, t, out, inn, on=on, arka=arka, sol=sol, sag=sag, z0=z, **k)
    def merdiven(s, no, x, y, yon, z0, z1, en=1.6, mat='tahta', tint=0xa89078, boy=None, kork=(1, 1), dolu=True, km='tahta', kt=0x8a7460, hk='wood'):
        """(x, y): ilk basamağın önünün ortası; yon: 'x+', 'x-', 'y+', 'y-'. Dönüş: kapladığı alan (x0, x1, y0, y1)"""
        L = boy or (z1 - z0) * 1.32; n = max(3, round((z1 - z0) / .19)); rz = {'x+': 0, 'y+': PI / 2, 'x-': PI, 'y-': -PI / 2}[yon]; R = M.Rotation(rz, 4, 'Z'); r = (0, 0, rz); at = lambda u, v, z: V((x, y, z)) + R @ V((u, v, 0)); dh = (z1 - z0) / n; du = L / n; i, s.ic = s.ic, True
        for k in range(n):
            h = z0 + .05 + dh * (k + 1)
            if dolu: s.box(at((k + .5) * du, 0, z0 + .02), (du + .004, en - .06, h - z0 - .06), mat, mul(rgb(tint), .86), r, bev=0, sub=0, sh=.03)
            s.box(at((k + .5) * du - .015, 0, h - .05), (du + .04, en, .05), mat, tint, r, bev=.008, sh=.1)
        al = math.atan2(z1 - z0, L); S = L / math.cos(al); m = M.Translation(at(L / 2, 0, (z0 + z1) / 2 + .05 + dh * .35)) @ R @ M.Rotation(-al, 4, 'Y') @ M.Translation((0, 0, -.09)); s.hitbox(m, (S, en, .18), hk)
        if not dolu:
            for sg in (-1, 1): s.box(at(L / 2, sg * (en / 2 - .04), (z0 + z1) / 2 - .2), (S, .07, .26), km, kt, (0, -al, rz), bev=0)
        q = max(2, round(L / .5))
        for k in range(q):
            a = (k + .5) * L / q; zt = z0 + (z1 - z0) * k / q - .3
            if zt - z0 > .3: p = at(a, 0, 0); s.merdalt(p, L, q, en, zt, rz, z0, z1, dolu)
        for sg, v in ((1, kork[0]), (-1, kork[1])): # korkuluk: sol, sağ
            if not v: continue
            k2 = max(2, round(L / .9))
            for k in range(k2 + 1): a = min(k / k2 * L, L - .04) + .02; h = z0 + (z1 - z0) * a / L; s.box(at(a, sg * (en / 2 - .03), h), (.06, .06, .98), km, kt, r)
            s.box(at(L / 2, sg * (en / 2 - .03), (z0 + z1) / 2 + .94), (S, .08, .07), km, kt, (0, -al, rz), bev=.01)
            for k in range(q): a = (k + .5) * L / q; p = at(a, sg * (en / 2 + .0), 0); h = z0 + (z1 - z0) * a / L; s.block(p.x, p.y, L / q / 2, .04, h + .95, rz, h - .2)
        s.ic = i; a, b = at(0, -en / 2, 0), at(L, en / 2, 0); X, Y = sorted((a.x, b.x)), sorted((a.y, b.y)); up = yon[1] == '+'
        s.plaka(no, *X, *Y, (z0 if up else z1) + .05, (z1 if up else z0) + .05, yon[0]); return (*X, *Y)
    def merdalt(s, p, L, q, en, zt, rz, z0, z1, dolu):
        """merdiven altı engeli: üstünde yürüyenin ayağına takılmayacak kadar alçak"""
        u = zt - (z1 - z0) / q / 2 - .42
        if u > z0 + .15: s.block(p.x, p.y, L / q / 2, en / 2 - .05, u, rz, z0 if dolu else max(z0, u - .5))
    def korkuluk(s, x0, y0, x1, y1, z, h=.95, mat='tahta', tint=0x8a7460, dolu=False, k=.07, d=1.1):
        """boşluk ya da dam kenarı: dolu ise duvar parapet"""
        a, b = V((x0, y0, 0)), V((x1, y1, 0)); L = (b - a).length; rz = math.atan2(y1 - y0, x1 - x0); c = (a + b) / 2; r = (0, 0, rz)
        if dolu: s.box((c.x, c.y, z), (L, k, h), mat, tint, r, sub=1, bev=0, hit='rock')
        else:
            n = max(1, round(L / d))
            for i in range(n + 1): p = a.lerp(b, i / n); s.box((p.x, p.y, z), (k, k, h), mat, tint, r)
            for q in (.5, 1): s.box((c.x, c.y, z + h * q - .05), (L, k * .9, .06), mat, tint, r)
        s.block(c.x, c.y, L / 2, k / 2 + .02, z + h, rz, z)
    # ---- kapı yerleri ----
    def gecis(s, ad, yuz, x, z, w=2., h=2.4, tip='ahsap', t=.4, cer='tahta', tc=0x7a6a58, W=None, D=None, y=None):
        """oyunun açıp kapattığı kapı. ad: giris | cikis"""
        p, rz = s.yer(yuz, x, W, D); s.kapilar.append(dict(ad=ad, x=round(p.x, 3), y=round(z + .05, 3), z=round(-p.y, 3), ry=round(rz, 4), w=w, h=h, tip=tip, t=t))
        if cer:
            with s.yerde(0, 0, z, esya=False): s.kapi(yuz, x, w, h, t, cer, tc, W=W, D=D)
    def moloz(s, x, y, r=1.2, n=16, mat='tugla', tint=0xb0a498, h=.25, z=0):
        for _ in range(n): a = s.r2.uniform(0, 6.28); q = r * math.sqrt(s.r2.random()); s.box((x + q * math.cos(a), y + q * math.sin(a), z + .04 + s.r2.random() * h * (1 - q / r)), (s.r2.uniform(.18, .5), s.r2.uniform(.12, .26), s.r2.uniform(.08, .2)), mat, tint, (s.r2.uniform(-.5, .5), s.r2.uniform(-.5, .5), s.r2.uniform(0, 3)), grain=0)
    def kalas(s, x, y, z, L, rz=0, ry=0, mat='tahta', tint=0x6c5a4c, k=.18): s.box((x, y, z), (L, k, k * 1.2), mat, tint, (0, ry, rz), hit='wood')
    def ekler(s):
        y = lambda v: round(float(v), 3) + 0.
        return dict(ana=1, dam=y(s.damZ), dip=y(s.dip), govde=[[y(a), y(b), y(-d), y(-c)] for a, b, c, d in s.govde], col=[[y(v) for v in (q[0], -q[1], *q[2:])] for q in s.col],
            plaka=[[k, y(a), y(b), y(-d), y(-c), y(z1) if e else y(z0), y(z0) if e else y(z1), e] for k, a, b, c, d, z0, z1, e in s.plakalar], kapi=s.kapilar, sira=s.sira)

    # ---- cephe ----
    def cephe(s, z, h, t, out, inn=None, tout=0xffffff, tin=0xe0d8c8, on=(), arka=(), sol=(), sag=(), W=None, D=None, dog=None, st=1.6, tops=None, **pk):
        """bir katın dört duvarı ve pencereleri. Boşluk: (x, en, alt, üst[, ayar]); ayar: '' doğrama yok, 'k' kepenkli, 't<n>' tahtalı. pk: pencere() ayarları"""
        s.odalar(h, t, out, inn, on=[o[:4] for o in on], arka=[o[:4] for o in arka], sol=[o[:4] for o in sol], sag=[o[:4] for o in sag], W=W, D=D, z0=z, tout=tout, tin=tin, st=st, dy=.4, **({'tops': tops} if tops else {}))
        if dog is None: return
        with s.yerde(0, 0, z, esya=False):
            for y, l in (('on', on), ('arka', arka), ('sol', sol), ('sag', sag)):
                for o in l:
                    a = o[4] if len(o) > 4 else ('k' if pk.get('kepenk') and s.r2.random() < .7 else 'n')
                    if a and o[2] > .3: q = dict(pk); q['kepenk'] = pk.get('kepenk') if a == 'k' else None; s.pencere(y, o[0], o[1], o[2], o[3], t, dog[0], dog[1], tahta=int(a[1:]) if a[0] == 't' else 0, W=W, D=D, **q)
    def bolme(s, z, h, m, tint, *D, t=.18, ust=None):
        """iç duvarlar: (x0, y0, x1, y1, [(uzaklık, en[, alt, üst]) ...])"""
        i, s.ic = s.ic, True; s.rota = getattr(s, 'rota', [])
        for x0, y0, x1, y1, o in D:
            L = math.hypot(x1 - x0, y1 - y0)
            for q in o:
                for w in (-.6, 0, .6): c, n = (x1 - x0) / L, (y1 - y0) / L; s.rota.append((x0 + c * q[0] - n * w, y0 + n * q[0] + c * w, z + .05))
            s.wall((x0, y0), (x1, y1), h, t, m, m, [(q[0], q[1], *(q[2:4] if len(q) > 2 else (0, 2.2)))for q in o], z0=z, tout=tint, tin=tint, st=1.6, dy=.4)
        s.ic = i
    def bosalt(s, *R): s.bos_ += [r if len(r) == 5 else (*r, None) for r in R]
    def sigar(s, x, y, hx, hy, z, kat_):
        for a, b, c, d, k in s.bos_:
            if (k is None or k == kat_) and x + hx > a and x - hx < b and y + hy > c and y - hy < d: return False
        for px, py, pz in getattr(s, 'rota', ()):
            if abs(pz - z) < 1 and abs(px - x) < hx + .75 and abs(py - y) < hy + .75: return False
        for k in s.kapilar:
            if abs(k['y'] - z) < 1.5 and math.hypot(x - k['x'], y + k['z']) < 2.3 + max(hx, hy): return False
        for q in s.col:
            if q[4] > z + 1.9 or q[5] < z + .2: continue
            if abs(x - q[0]) > 8 and abs(y - q[1]) > 8 and max(q[2], q[3]) < 4: continue
            c, n = math.cos(q[6]), math.sin(q[6]); ux, uy = abs(c) * q[2] + abs(n) * q[3], abs(n) * q[2] + abs(c) * q[3]
            if abs(x - q[0]) < ux + hx + .06 and abs(y - q[1]) < uy + hy + .06: return False
        for no, x0, x1, y0, y1, z0, z1, e in s.plakalar: # merdiven ve boşluğu, ayağının ve başının önü
            if abs(z1 - z0) > .1 and min(z0, z1) < z + 1.8 and max(z0, z1) > z - .3 and x + hx > x0 - (.2 if e == 'y' else 1.1) and x - hx < x1 + (.2 if e == 'y' else 1.1) and y + hy > y0 - (1.1 if e == 'y' else .2) and y - hy < y1 + (1.1 if e == 'y' else .2): return False
        return any(no == kat_ and z0 == z1 and x0 <= x <= x1 and y0 <= y <= y1 for no, x0, x1, y0, y1, z0, z1, e in s.plakalar)
    def doldur(s, kat_, z, n, tema, alan=None, orta=.3):
        """katı temaya uygun eşyayla döşer: çoğu duvar dibine, birazı siper olsun diye ortaya. Yürüme yollarını ve merdiven önlerini açık bırakır"""
        x0, x1, y0, y1 = alan or (-s.W / 2 + .5, s.W / 2 - .5, -s.D / 2 + .5, s.D / 2 - .5); L = TEMA[tema]; r = s.r2; k = 0
        for i in range(n * 60):
            if k >= n: break
            ad, hx, hy, dip = L[(k + int(r.random() * 1.4)) % len(L)]; ort = r.random() < orta or not dip; rz = r.choice((0, PI / 2, PI, -PI / 2)); ux, uy = (hx, hy) if abs(math.cos(rz)) > .5 else (hy, hx); x, y = r.uniform(x0 + ux, x1 - ux), r.uniform(y0 + uy, y1 - uy)
            if not ort: # arkası duvara gelir
                d = {0: (0, 1), PI / 2: (-1, 0), PI: (0, -1), -PI / 2: (1, 0)}[rz]; ok = False
                for _ in range(60):
                    if not s.sigar(x + d[0] * .12, y + d[1] * .12, ux, uy, z, kat_): ok = True; break
                    x += d[0] * .12; y += d[1] * .12
                if not ok or not s.sigar(x, y, ux, uy, z, kat_): continue
            elif not s.sigar(x, y, ux + .5, uy + .5, z, kat_): continue
            with s.yerde(x, y, z, rz): b = len(s.col); ESYA[ad](s, r)
            if len(s.col) == b: s.block(x, y, ux, uy, z + .9, 0, z)
            k += 1
        return k
    # ---- denetim ----
    def yuru(s, D=.4, sus=False, harita=False):
        """oyundaki yol ağının aynısı: girişten çıkışa yürünüyor mu, katların ne kadarına varılıyor"""
        g = next(k for k in s.kapilar if k['ad'] == 'giris'); c = next(k for k in s.kapilar if k['ad'] == 'cikis'); X0, Y0 = min(p[0] for p in s.govde), min(p[2] for p in s.govde); K = max(p[0] for p in s.plakalar) + 1; N, Q = int((max(p[3] for p in s.govde) - Y0) / D) + 2, int((max(p[1] for p in s.govde) - X0) / D) + 2; yy = {}
        for no, x0, x1, y0, y1, z0, z1, e in s.plakalar:
            for a in range(max(0, math.ceil((y0 - Y0) / D - .01)), min(N, int((y1 - Y0) / D + .01) + 1)):
                for k in range(max(0, math.ceil((x0 - X0) / D - .01)), min(Q, int((x1 - X0) / D + .01) + 1)):
                    eg = z0 != z1; j = (no, a, k)
                    if j in yy and yy[j][1] and not eg: continue
                    f = ((Y0 + a * D - y0) / (y1 - y0) if e else (X0 + k * D - x0) / (x1 - x0)) if eg else 0; yy[j] = (z0 + (z1 - z0) * min(1, max(0, f)), eg)
        top = {}; 
        for no in range(K): top[no] = sum(1 for j in yy if j[0] == no)
        free = set(yy)
        for cx, cy, hx, hy, y0, y1, rz in s.col:
            R = math.hypot(hx, hy) + .5; C, S = math.cos(rz), math.sin(rz)
            for a in range(max(0, int((cy - R - Y0) / D)), min(N, int((cy + R - Y0) / D) + 2)):
                for k in range(max(0, int((cx - R - X0) / D)), min(Q, int((cx + R - X0) / D) + 2)):
                    x, y = X0 + k * D - cx, Y0 + a * D - cy; d = math.hypot(max(0, abs(x * C + y * S) - hx), max(0, abs(-x * S + y * C) - hy))
                    if d > .42: continue
                    for no in range(K):
                        j = (no, a, k)
                        if j in free and not (y0 > yy[j][0] + 1.7 or y1 < yy[j][0] + .32) and d < (.26 if yy[j][1] else .42): free.discard(j)
        def bul(x, y, z): return min(free, key=lambda j: (X0 + j[2] * D - x) ** 2 + (Y0 + j[1] * D - y) ** 2 + ((yy[j][0] - z) * 4) ** 2)
        def go(j, dx, dy):
            b = None; bd = .5 if dx and dy else .42
            for no in range(K):
                o = (no, j[1] + dy, j[2] + dx)
                if o in free and abs(yy[o][0] - yy[j][0]) < bd: bd = abs(yy[o][0] - yy[j][0]); b = o
            if b and dx and dy and (not go(j, dx, 0) or not go(j, 0, dy)): return None
            return b
        q = [bul(g['x'], -g['z'] + .9, g['y'])]; uz = {q[0]: 0}; ata = {}
        for j in q:
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    if dx or dy:
                        o = go(j, dx, dy)
                        if o and o not in uz: uz[o] = uz[j] + 1; ata[o] = j; q.append(o)
        e = bul(c['x'], -c['z'] - .9, c['y']); kat = [sum(1 for j in uz if j[0] == no) for no in range(K)]
        s.yol = []
        if e in uz:
            j = e; s.yol = [e]
            while j in ata: j = ata[j]; s.yol.append(j)
            s.yolN = [(X0 + j[2] * D, Y0 + j[1] * D, yy[j][0]) for j in s.yol]
        if harita:
            for no in range(K):
                print('kat', no)
                for a in range(N - 1, -1, -2): print('   ', ''.join(('*' if any((no, a + i, k + l) in s.yol for i in (0, -1) for l in (0, 1)) and e in uz else 'o' if (no, a, k) in uz else '#' if (no, a, k) in yy and (no, a, k) not in free else ('/' if yy[(no, a, k)][1] else '.') if (no, a, k) in yy else ' ') for k in range(0, Q, 1)))
        if sus: return e in uz
        print(f"   {'TAMAM' if e in uz else '!!! ÇIKIŞA YOL YOK'} {s.name}: yol {uz.get(e, 0) * D:.0f} m, varılan/toplam", ' '.join(f'{a}/{top[i]}' for i, a in enumerate(kat)), '!!! VARILMAYAN KAT' if any(top[i] > 60 and a < top[i] * .3 for i, a in enumerate(kat)) else ''); return e in uz

def _mermi(b, r, n=5):
    for i in range(n): b.cyl(((i - n / 2 + .5) * .22, 0, .06), .085, .52, 'duz', 0x7a6a3a, n=9); b.cyl(((i - n / 2 + .5) * .22, 0, .58), .085, .24, 'duz', 0x4c4a42, n=9, r2=.02)
    b.box((0, 0, .05), (n * .22 + .1, .3, .05), 'tahta', 0x8a7458); b.block(0, 0, n * .11, .15, .8)
def _kasalar(b, r): b.kasa(-.42, 0, .8, rz=r.uniform(-.1, .1)); b.kasa(.45, .02, .75, rz=r.uniform(-.2, .2)); b.kasa(-.2, 0, .62, z=.85, col=False, rz=r.uniform(-.3, .3))
def _tezgah(b, r): b.tezgah(0, 0, 2.4)
def _makine(b, r):
    T = r.choice((0x55685c, 0x5c6460, 0x4c5a62)); b.box((0, 0, .05), (1.7, .95, .55), 'duz', T, bev=.03, hit='metal'); b.box((-.45, .05, .6), (.6, .75, 1.0), 'duz', T, bev=.03, hit='metal'); b.box((.35, 0, .6), (.95, .5, .22), 'duz', mul(rgb(T), .8), bev=.02, hit='metal'); b.cyl((-.05, 0, 1.05), .16, .5, 'duz', 0x8a8c88, (0, PI / 2, 0), n=14); b.cyl((-.45, -.42, 1.2), .22, .08, 'duz', 0x34363a, (PI / 2, 0, 0), n=16); b.cyl((.75, -.4, .75), .11, .1, 'duz', 0x9a3a28, (PI / 2, 0, 0), n=12); b.block(0, 0, .85, .48, 1.25)
def _kazan(b, r): b.cyl((0, 0, .05), .62, 1.7, 'pas', 0xb09a8c, n=16, hit='metal'); b.cyl((0, 0, 1.75), .62, .3, 'pas', 0xa08c80, n=16, r2=.2); b.cyl((0, 0, 2.0), .1, .7, 'duz', 0x54504a); b.box((0, -.62, .5), (.42, .1, .42), 'duz', 0x38342e, bev=.02); [b.cyl((0, 0, z), .64, .06, 'duz', 0x4a4640, n=16) for z in (.3, 1.4)]; b.block(0, 0, .6, .6, 1.9)
def _koltuk(b, r): c = r.choice((0x6c4a3c, 0x4e5a48, 0x5c4652)); b.box((0, 0, .12), (1.7, .8, .34), 'cuval', c, bev=.05, hit='wood'); b.box((0, .33, .4), (1.7, .2, .55), 'cuval', c, bev=.05, hit='wood'); [b.box((x, 0, .4), (.18, .8, .3), 'cuval', c, bev=.04) for x in (-.78, .78)]; b.block(0, 0, .85, .42, .92)
def _yatak(b, r): b.box((0, 0, .28), (1.05, 2, .1), 'tahta', 0x7c6248); b.yumusak((0, 0, .36), (1, 1.9, .24), 'cuval', 0xc8c0b0); b.yumusak((0, .7, .54), (.7, .4, .16), 'cuval', 0xe0dcd0); [b.box((0, y, .05), (1.1, .07, h), 'tahta', 0x6c543c, hit='wood') for y, h in ((-1, .75), (1, 1.1))]; b.block(0, 0, .55, 1.02, .95)
def _yan_masa(b, r):
    """siper olsun diye yan yatırılmış masa"""
    b.box((0, 0, .05), (1.8, .06, .9), 'tahta', 0x9c805c, (.06, 0, 0), hit='wood', grain=0); [b.box((x, .32, z), (.07, .7, .07), 'tahta', 0x86704e) for x in (-.8, .8) for z in (.14, .8)]; b.block(0, .1, .9, .16, .95)
def _saman(b, r): b.box((0, 0, .05), (1.2, .7, .62), 'cuval', 0xd8b878, (0, 0, r.uniform(-.08, .08)), bev=.05, hit='wood'); b.box((.1, .02, .67), (1.1, .66, .55), 'cuval', 0xd0b070, (0, 0, r.uniform(-.2, .2)), bev=.05, hit='wood'); b.block(0, 0, .62, .37, 1.2)
def _buyuk_fici(b, r):
    b.cyl((-.02, .45, .72), .56, .22, 'tahta', 0x8a6442, (PI / 2, 0, 0), n=18, r2=.5); b.cyl((0, .25, .72), .6, .5, 'tahta', 0x8a6442, (PI / 2, 0, 0), n=18); b.cyl((0, -.25, .72), .6, .22, 'tahta', 0x8a6442, (PI / 2, 0, 0), n=18, r2=.5); [b.cyl((0, y + .03, .72), .612, .05, 'duz', 0x3a3834, (PI / 2, 0, 0), n=18) for y in (.25, -.2)]; [b.box((0, y, .05), (1.1, .1, .2), 'tahta', 0x5c4630) for y in (-.25, .3)]; b.hitbox(M.Translation((0, 0, .72)), (1.05, .95, 1.2), 'wood'); b.block(0, 0, .55, .5, 1.35)
def _sira(b, r): b.box((0, 0, .42), (2.3, .42, .05), 'tahta', 0x7c5c3e, hit='wood', grain=0); b.box((0, .2, .47), (2.3, .05, .48), 'tahta', 0x7c5c3e, (-.12, 0, 0), hit='wood', grain=0); [b.box((x, 0, .05), (.07, .44, .85), 'tahta', 0x6c4e34) for x in (-1.12, 1.12)]; b.block(0, .05, 1.15, .24, .95)
def _bobin(b, r): b.cyl((0, .32, .62), .57, .08, 'tahta', 0x9a7e58, (PI / 2, 0, 0), n=18); b.cyl((0, -.24, .62), .57, .08, 'tahta', 0x9a7e58, (PI / 2, 0, 0), n=18); b.cyl((0, .26, .62), .36, .5, 'duz', 0x2c2a28, (PI / 2, 0, 0), n=14); b.hitbox(M.Translation((0, 0, .62)), (1, .6, 1.1), 'wood'); b.block(0, 0, .52, .34, 1.15)
ESYA = dict(kasalar=_kasalar, kasa=lambda b, r: b.kasa(0, 0, .85), cuval=lambda b, r: b.cuvallar(0, 0, 4, 4), cuval2=lambda b, r: b.cuvallar(0, 0, 5, 5), ranza=lambda b, r: b.ranza(0, 0, bat=0x6a6f58), masa=lambda b, r: (b.masa(0, 0, 1.7, .85), b.tabure(.2, -.75)), telsiz=lambda b, r: (b.masa(0, 0, 1.6, .8), b.telsiz(.2, .05), b.tabure(0, -.7)), dolap=lambda b, r: b.dolap(0, 0, 3, tint=r.choice((0x5f7068, 0x5a6248, 0x6a6258))), raf=lambda b, r: b.raf(0, 0, 2, .45), rafc=lambda b, r: b.raf(0, 0, 1.8, .42, ne='comlek'), fici=lambda b, r: (b.fici(-.33, 0, 0x4c5446), b.fici(.33, .04, 0x5a4a3c)), mermi=_mermi, tezgah=_tezgah, makine=_makine, kazan=_kazan, koltuk=_koltuk, yatak=_yatak, yanmasa=_yan_masa, saman=_saman, sarap=_buyuk_fici, sira=_sira, bobin=_bobin, soba=lambda b, r: b.soba(0, 0, 1.6), panel=lambda b, r: b.panel(0, 0, 1.8, 1.9), gardrop=lambda b, r: (b.box((0, 0, .05), (1.3, .55, 1.95), 'tahta', 0x7a5c40, bev=.02, hit='wood', col=True), b.box((0, 0, 2), (1.4, .62, .08), 'tahta', 0x6c5038), [b.box((x, -.285, .25), (.56, .03, 1.6), 'tahta', 0x86684a) for x in (-.31, .31)]))
# (ad, yarı en, yarı boy, duvar dibine mi)
TEMA = dict(
    asker=[('cuval', 1.3, .28, 0), ('kasalar', .9, .45, 1), ('mermi', .6, .2, 1), ('ranza', 1.0, .5, 1), ('masa', .9, .5, 1), ('dolap', .8, .3, 1), ('fici', .65, .32, 1), ('telsiz', .85, .5, 1), ('cuval2', 1.6, .28, 0)],
    ev=[('yanmasa', .95, .4, 0), ('gardrop', .7, .33, 1), ('masa', .9, .5, 1), ('koltuk', .88, .45, 1), ('rafc', .95, .25, 1), ('cuval', 1.3, .28, 0), ('yatak', .56, 1.05, 1), ('kasa', .5, .5, 1), ('soba', .35, .35, 1)],
    kiler=[('sarap', .62, .55, 1), ('raf', 1.05, .25, 1), ('kasalar', .9, .45, 1), ('fici', .65, .32, 1), ('sarap', .62, .55, 1), ('cuval', 1.3, .28, 0)],
    fabrika=[('makine', .95, .52, 0), ('kasalar', .9, .45, 1), ('tezgah', 1.25, .35, 1), ('fici', .65, .32, 1), ('kazan', .66, .66, 1), ('bobin', .55, .38, 0), ('panel', .95, .28, 1), ('cuval2', 1.6, .28, 0)],
    ahir=[('saman', .66, .42, 0), ('saman', .66, .42, 1), ('fici', .65, .32, 1), ('kasalar', .9, .45, 1), ('cuval', 1.3, .28, 0), ('tezgah', 1.25, .35, 1)],
    tapinak=[('sarap', .62, .55, 1), ('kasa', .5, .5, 1), ('cuval2', 1.6, .28, 0), ('mermi', .6, .2, 1), ('sira', 1.2, .3, 0)],
    kilise=[('sira', 1.2, .3, 0), ('sira', 1.2, .3, 0), ('cuval', 1.3, .28, 0), ('kasa', .5, .5, 1), ('gardrop', .7, .33, 1)],
    dam=[('cuval2', 1.6, .28, 0), ('kasa', .5, .5, 0), ('cuval', 1.3, .28, 0), ('mermi', .6, .2, 0)])
