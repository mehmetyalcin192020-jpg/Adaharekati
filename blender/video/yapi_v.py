"""Videolar için yapılar: yıkık cephe ve binalar, moloz, kum torbası, çıplak ağaç, palmiye, stupa, sur kulesi, dikenli tel"""
from araclar import *
def cephe(w, h, mat, kat=3.7, pen=(1.15, 2.0), ara=2.6, kirik=None, tohum=1, kal=.42, coz=.2, cerceve=None, kemer=False, kapi=None, dip=.95):
    """düşey duvar, x boyunca, tabanı z=0. kirik(x)-> kalan yükseklik; pencere boşluklu, tuğla tuğla kırık kenarlı"""
    nx, nz = int(w / coz), int(h / coz); x = (np.arange(nx) + .5) * coz - w / 2; z = (np.arange(nz) + .5) * coz; X, Z = np.meshgrid(x, z); n = max(1, int(w / ara)); px = (np.mod(X + w / 2, w / n) - w / n / 2); pz = np.mod(Z, kat) - dip; d = (np.abs(px) < pen[0] / 2) & (pz > 0) & (pz < pen[1]) & (Z < h - .5)
    if kemer: d = d & ~((pz > pen[1] - pen[0] / 2) & (px ** 2 + (pz - pen[1] + pen[0] / 2) ** 2 > (pen[0] / 2) ** 2))
    if kapi is not None: d = d | ((np.abs(X - kapi) < .9) & (Z < 2.6))
    kal_ = ~d
    if kirik is not None: q = kirik(X) + 1.3 * gurultu(X, Z, .7, 3, tohum) + .5 * gurultu(X, Z, 3, 2, tohum + 5); kal_ &= Z < q
    dl = gurultu(X, Z, .35, 3, tohum + 9); kal_ &= ~(dl > .86) if kirik is not None else True
    I = np.arange((nx + 1) * (nz + 1)).reshape(nz + 1, nx + 1); V = np.stack(np.meshgrid(np.arange(nx + 1) * coz - w / 2, np.arange(nz + 1) * coz), -1).reshape(-1, 2); V = np.stack([V[:, 0], 0 * V[:, 0], V[:, 1]], 1); j, i = np.nonzero(kal_); F = np.stack([I[j, i], I[j, i + 1], I[j + 1, i + 1], I[j + 1, i]], 1); o = ag('cephe', V, F, mat); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = kal; m.offset = 0; L = [o]
    if cerceve:
        for a in range(n):
            for b in range(int(h / kat)):
                cx = -w / 2 + (a + .5) * w / n; cz = b * kat + dip
                if kirik is None or cz + pen[1] < float(kirik(np.array(cx))) - .8: L += [kutu((cx, -kal / 2 - .03, cz - .08), (pen[0] + .4, .22, .14), cerceve, pah=.01), kutu((cx, -kal / 2 - .02, cz + pen[1] + .12), (pen[0] + .5, .16, .24), cerceve, pah=.01)] + [kutu((cx + s * (pen[0] / 2 + .08), -kal / 2 - .01, cz + pen[1] / 2), (.16, .10, pen[1]), cerceve, pah=.01) for s in (-1, 1)]
        for b in range(1, int(h / kat) + 1):
            if kirik is None: L.append(kutu((0, -kal / 2 - .05, b * kat - .1), (w, .2, .22), cerceve, pah=.02))
    return birlestir(L, 'cephe') if len(L) > 1 else o
def bina(w, d, kat, mat, yik=.5, tohum=1, cer=None, ic=None, kemer=False, ara=2.6, pen=(1.15, 2.0), kh=3.7):
    """dört cepheli yıkık bina; ön yüz -Y. yik: 0 sağlam, 1 çok yıkık"""
    h = kat * kh + .6; r = np.random.default_rng(tohum); L = []; k = lambda s: (lambda X: h * (1.02 - yik * (.55 + .75 * gurultu(X, 0 * X + s * 7, .11, 2, tohum + s)))) if yik > 0 else None
    for i, (a, b, W_, rz) in enumerate(((0, -d / 2, w, 0), (0, d / 2, w, math.pi), (-w / 2, 0, d, -math.pi / 2), (w / 2, 0, d, math.pi / 2))): o = cephe(W_, h, mat, kh, pen, ara, k(i), tohum * 10 + i, cerceve=cer if i in (0, 2, 3) else None, kemer=kemer); o.location = (a, b, 0); o.rotation_euler = (0, 0, rz); L.append(o)
    for b in range(1, kat + 1):
        if yik == 0 or (r.random() < .5 and b < kat * (1.05 - .45 * yik)): q = r.uniform(.12, .42) if yik else 1; L.append(kutu((-(1 - q) * w / 2, 0, b * kh), (w * q - .5, d - .5, .28), ic or mat, rx=r.normal() * .03 * (yik > 0)))
    return birlestir(L, 'bina')
def moloz_yig(rx, ry, h, mat, tasm, n=260, tohum=1, kirisler=None, boy=(.12, .75)):
    r = np.random.default_rng(tohum); f = lambda x, y: h * np.clip(1 - (x / rx) ** 2 - (y / ry) ** 2, 0, 1) ** .8 * (1 + .35 * gurultu(x, y, .5, 3, tohum)) - .12; L = [arazi('yig', -rx, rx, -ry, ry, lambda x, y: f(x, y) + .16 * gurultu(x, y, 1.7, 3, tohum), mat, 90, 90)]; o = []
    for i in range(n):
        a = r.uniform(0, 6.28); q = math.sqrt(r.random()) * 1.12; x, y = rx * q * math.cos(a), ry * q * math.sin(a); s = boy[0] + (boy[1] - boy[0]) * r.random() ** 3; o.append(kutu((x, y, float(f(np.array(x), np.array(y))) + s * .1), (s * r.uniform(.8, 2.2), s, s * r.uniform(.35, .9)), tasm if r.random() < .7 else mat, r.uniform(0, 6), 0, r.normal() * .5, r.normal() * .5))
    for i in range(kirisler or 0): x, y = r.uniform(-rx, rx) * .8, r.uniform(-ry, ry) * .8; o.append(kutu((x, y, float(f(np.array(x), np.array(y))) + .5), (r.uniform(2, 5), .2, .22), mal('kirisv', (.05, .038, .028), .85, 0, .6), r.uniform(0, 6), .01, 0, r.normal() * .45))
    return birlestir(L + o, 'yigin')
def torba(mat=None):
    if 'torba' in bpy.data.objects: return bpy.data.objects['torba']
    m = mat or kumasv('cuvalv', (.235, .185, .115)); bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.scale = (.62, .34, .17); bpy.ops.object.transform_apply(scale=True); a = o.modifiers.new('b', 'BEVEL'); a.width = .07; a.segments = 4; a = o.modifiers.new('s', 'SUBSURF'); a.levels = a.render_levels = 2; t = bpy.data.textures.new('n', 'CLOUDS'); t.noise_scale = .18; a = o.modifiers.new('d', 'DISPLACE'); a.texture = t; a.strength = .05
    for q in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=q.name)
    o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); o.data.materials.append(m); o.name = 'torba'; o.location = (0, 0, -9999); return o
def kumasv(ad, renk): return mal(ad, renk, .95, 0, .55, tuple(x * .4 for x in renk), 5, kab=.4, spec=.2)
def torba_duvar(p, q, kat=4, f=None, tohum=1):
    r = np.random.default_rng(tohum); p, q = np.array(p, float), np.array(q, float); d = q - p; L = np.linalg.norm(d[:2]); a = math.atan2(d[1], d[0]); n = int(L / .56)
    for k in range(kat):
        for i in range(n): t = (i + .5 * (k % 2)) / n; c = p + d * t; z = (float(f(np.array(c[0]), np.array(c[1]))) if f else c[2]) + .08 + k * .145; koy(torba(), (c[0] + r.normal() * .02, c[1] + r.normal() * .02, z), a + r.normal() * .09, r.uniform(.92, 1.08), r.normal() * .05, r.normal() * .05)
def ciplak_agac(h=9, mat=None, tohum=1, kirik=0, ince=1):
    """yinelemeli dallanan yapraksız ağaç; kirik: tepe kopuk"""
    r = np.random.default_rng(tohum); V = []; F = []; m = mat or malt('kabukv', 'bark_brown_02', .8, (.55, .5, .45), .5, kutu=True)
    def boru(P, R, n):
        b = len(V)
        for i, (p, q) in enumerate(zip(P, R)):
            d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; d = d / np.linalg.norm(d); a = np.cross(d, [.3, .9, .1]); a /= np.linalg.norm(a); c = np.cross(d, a)
            for k in range(n): t = 2 * pi * k / n; V.append(p + q * (a * math.cos(t) + c * math.sin(t)))
        F.extend([(b + i * n + k, b + i * n + (k + 1) % n, b + (i + 1) * n + (k + 1) % n, b + (i + 1) * n + k) for i in range(len(P) - 1) for k in range(n)])
    def dal(p, d, L, R, s):
        n = 6 if s < 3 else 4; P = [np.array(p)]; Q = [R]; dd = np.array(d, float)
        for i in range(n): dd = dd + r.normal(size=3) * (.10 + .05 * s) + np.array([0, 0, .06 if s else 0]); dd /= np.linalg.norm(dd); P.append(P[-1] + dd * L / n); Q.append(R * (1 - (.55 if s else .45) * (i + 1) / n))
        boru(P, Q, 10 if s == 0 else 6 if s < 3 else 4)
        if s >= (4 if not kirik else 2): return
        for i in range(int((7 if s == 0 else 5) * ince)): t = r.uniform(.35 if s else .4, 1) * n; j = min(int(t), n - 1); q = P[j] + (P[j + 1] - P[j]) * (t - j); a = r.uniform(0, 6.28); e = np.cross(dd, [math.cos(a), math.sin(a), .2]); e /= np.linalg.norm(e); dal(q, dd * .55 + e * .8 + np.array([0, 0, .15]), L * r.uniform(.42, .68), max(Q[j] * .55, .006), s + 1)
    dal(np.zeros(3), [0, 0, 1], h * (.55 if not kirik else .75), h * .026, 0); return ag('agacv', V, F, m, True)
def palmiyev(h=11, tohum=1):
    """toddy palmiyesi: yelpaze yapraklı küre taç"""
    r = np.random.default_rng(tohum); g = malt('kabukp', 'palm_bark', .8, (.6, .55, .5), .6, kutu=True); y = mal('yelpaze', (.055, .075, .028), .6, 0, .5, (.13, .11, .04), 3); P = [(.25 * math.sin(i * .5 + tohum) * i / 6, .2 * math.cos(i * .4) * i / 6, h * i / 6) for i in range(7)]; L = [cubuk(P[i], P[i + 1], .21 - i * .012, g, 10, .20 - i * .012) for i in range(6)]; V = []; F = []; c = np.array(P[-1])
    for i in range(34):
        a, e = r.uniform(0, 6.28), math.asin(r.uniform(-.75, 1)); d = np.array([math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)]); s = np.cross(d, [0, 0, 1]); s /= np.linalg.norm(s) + 1e-6; u = np.cross(s, d); o = c + d * 1.0; b = len(V); V += [c, c + s * .03, o]
        F.append((b, b + 1, b + 2)); n = 15
        for k in range(n):
            t = (k / (n - 1) - .5) * 3.5; q = d * math.cos(t) + s * math.sin(t); R = 1.15 * (.75 + .25 * math.cos(t)); j = len(V); w = np.cross(q, u) * .085; V += [o, o + q * R * .55 + w + u * .05, o + q * R - np.array([0, 0, .18]), o + q * R * .55 - w + u * .05]; F.append((j, j + 1, j + 2, j + 3))
    L.append(ag('yp', V, F, y)); return birlestir(L, 'palmiyev')
def stupa(r=2.5, altin=False, tohum=0):
    """Birmanya stupası: basamaklı kaide, çan, halkalı külah, hti"""
    b = mal('badana', (.62, .59, .53), .75, 0, .6, (.24, .20, .15), .9); a = mal('yaldiz', (.55, .34, .07), .32, .85, .45, (.25, .16, .05), 1.2); m = a if altin else b; L = [kutu((0, 0, .2 + i * .42), ((3 - i * .32) * 1.15,) * 2 + (.44,), b, pah=.04) for i in range(4)]; pr = [(1.32, 1.7), (1.36, 1.85), (1.24, 1.95), (1.26, 2.1), (1.12, 2.2), (1.14, 2.32), (1.02, 2.4), (1.0, 2.6), (.90, 3.0), (.80, 3.4), (.72, 3.65), (.60, 3.8)]; z = 3.8; q = .60
    for i in range(8): pr += [(q, z), (q, z + .07), (q - .06, z + .1)]; z += .13; q -= .052
    pr += [(.17, z), (.20, z + .12), (.15, z + .3), (.11, z + .6), (.13, z + .75), (.03, z + 1.1), (.0, z + 1.5)]; n = 28; pr = [(R * .84, Z - .03 * (R > 1.3)) for R, Z in pr]; V = [(R * math.cos(2 * pi * k / n), R * math.sin(2 * pi * k / n), Z) for R, Z in pr for k in range(n)]; L.append(ag('c', V, [(j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k) for j in range(len(pr) - 1) for k in range(n)], m, True)); L += [silindir((0, 0, z + .5), .16, .05, a, n=16, r2=.05), silindir((0, 0, z + .7), .11, .05, a, n=16, r2=.04)] + [kutu((sx * 1.4, sy * 1.4, 1.55), (.22, .22, .5), b, pah=.03) for sx in (-1, 1) for sy in (-1, 1)]
    o = birlestir(L, 'stupa'); o.scale = (r / 1.7,) * 3; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.transform_apply(scale=True); return o
def pyatthat(g=7.0, kat=5):
    """sur üstü ahşap kule: üst üste küçülen kıvrık saçaklar"""
    t = mal('tikagac', (.10, .055, .032), .75, 0, .5, (.05, .035, .025), 2); c = mal('sacak', (.13, .085, .06), .8, 0, .6, (.06, .05, .045), 2); L = [kutu((x * g * .32, y * g * .32, 1.6), (.28, .28, 3.2), t) for x in (-1, -.33, .33, 1) for y in (-1, -.33, .33, 1) if abs(x) == 1 or abs(y) == 1] + [kutu((0, 0, 1.5), (g * .5, g * .5, 3), t)]; z = 3.2; w = g
    for k in range(kat):
        h = .95 * (1 - k * .10); V = []; F = []; n = 9
        for i in range(4):
            a = i * pi / 2; R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
            for j in range(n):
                u = -1 + 2 * j / (n - 1); up = .38 * abs(u) ** 3 * w / 7
                for q, zz in ((w / 2, up), (w * .30, h)): p = R @ np.array([u * q, -q]); V.append((p[0], p[1], z + zz))
            b = i * n * 2; F += [(b + 2 * j, b + 2 * j + 2, b + 2 * j + 3, b + 2 * j + 1) for j in range(n - 1)]
        o = ag('s', V, F, c); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .12; L.append(o); L.append(kutu((0, 0, z + h + .32), (w * .52, w * .52, .7), t)); z += h + .62; w *= .74
    L += [silindir((0, 0, z + .9), w * .22, 2.2, c, r2=.03, n=12), kure((0, 0, z + 2.1), (.12, .12, .2), mal('yaldiz', (.55, .34, .07), .32, .85, .45, (.25, .16, .05), 1.2), 12)]; return birlestir(L, 'pyatthat')
def tel_hatti(P, f, mat=None, kat=3, tohum=1):
    """dikenli tel: eğri büğrü kazıklar + sarkan teller"""
    r = np.random.default_rng(tohum); m = mat or mal('tel', (.06, .045, .035), .6, .6, .5); L = []; U = []
    for x, y in P: z = float(f(np.array(x), np.array(y))); e = (r.normal() * .10, r.normal() * .10); L.append(cubuk((x, y, z - .3), (x + e[0], y + e[1], z + 1.25), .035, malt('kabukv', 'bark_brown_02', .8, (.55, .5, .45), .5, kutu=True), 8)); U.append((x, y, z, e))
    for a, b in zip(U[:-1], U[1:]):
        for k in range(kat):
            h = .35 + k * .38; p = np.array([a[0] + a[3][0] * h, a[1] + a[3][1] * h, a[2] + h]); q = np.array([b[0] + b[3][0] * h, b[1] + b[3][1] * h, b[2] + h]); Q = [p + (q - p) * t - np.array([0, 0, .12 * 4 * t * (1 - t) * r.uniform(.5, 1.6)]) for t in np.linspace(0, 1, 7)]; L += [cubuk(Q[i], Q[i + 1], .006, m, 4) for i in range(6)]; D = np.linalg.norm(q - p)
            for t in np.arange(.1, D, .28): c = p + (q - p) * t / D - np.array([0, 0, .12 * 4 * (t / D) * (1 - t / D)]); v = r.normal(size=3) * .028; L.append(cubuk(c - v, c + v, .004, m, 3))
    return birlestir(L, 'telhat')
