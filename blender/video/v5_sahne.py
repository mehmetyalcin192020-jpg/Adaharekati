"""Stalingrad, Ekim 1942: Kızıl Ekim çelik fabrikası; delik deşik dökümhaneler, devrilmiş çatı makasları, bacalar, Volga"""
from asker import *
from yapi_v import *
A = sys.argv[1:]; s = temiz(); K = W + '/kare/v5_'; r = np.random.default_rng(5)
tug = malt('fabt', 'broken_brick_wall', .33, (.62, .54, .48), .75, kutu=True); tug2 = malt('fabt2', 'red_brick_03', .33, (.50, .42, .37), .8, kutu=True); bet = malt('fabb', 'concrete_wall_008', .3, (.6, .57, .53), .8, kutu=True); pas = mal('pasv', (.085, .045, .028), .8, .5, .8, (.04, .025, .02), 2); yer = malt('yikyer', 'rubble', .35, (.55, .50, .46), .85, oran=('brown_mud_dry', .3, .52, .08), yer=.08); sac = malt('olukluv', 'corrugated_iron_03', .5, (.5, .45, .42), .7, kutu=True)
def kiris(a, b, h=.45):
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); o = kutu(((a + b) / 2), (h * .55, L, .04), pas, pah=0); q = [o] + [kutu((0, 0, 0), (.03, L, h), pas, pah=0)] + [kutu((0, 0, z), (h * .55, L, .035), pas, pah=0) for z in (-h / 2, h / 2)]; bpy.data.objects.remove(o); q = q[1:]; m = birlestir(q, 'kiris'); m.location = (a + b) / 2; m.rotation_mode = 'QUATERNION'; m.rotation_quaternion = Vector(d).to_track_quat('Y', 'Z'); return m
def makas(y, w, z, h=3.2, egik=0, rx=0):
    """çatı makası: x boyunca, w genişlik"""
    L = [cubuk((-w / 2, 0, 0), (w / 2, 0, 0), .11, pas, 5), cubuk((-w / 2, 0, 0), (0, 0, h), .12, pas, 5), cubuk((w / 2, 0, 0), (0, 0, h), .12, pas, 5)]; n = 8
    for i in range(1, n):
        x = -w / 2 + w * i / n; t = h * (1 - abs(x) / (w / 2)); L.append(cubuk((x, 0, 0), (x, 0, t), .06, pas, 4)); x2 = x + (w / n if x < 0 else -w / n); L.append(cubuk((x, 0, t), (x2, 0, 0), .05, pas, 4)) if abs(x) > .1 else None
    o = birlestir(L, 'makas'); o.location = (0, y, z); o.rotation_euler = (rx, egik, 0); return o
def baca(x, y, h, kir=False, tohum=1):
    n = 36; m = int(h / .5); V = []; F = []; q = np.random.default_rng(tohum); ust = h - (4 * np.abs(gurultu(np.arange(n) * .3, 0 * np.arange(n), 1, 3, tohum)) if kir else 0) * np.ones(n)
    for j in range(m + 1):
        for i in range(n): a = 2 * pi * i / n; z = min(j * h / m, ust[i]); R = 2.6 - 1.2 * z / h; V.append((x + R * math.cos(a), y + R * math.sin(a), z))
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)]; return ag('baca', V, F, tug2, True)
def hal(x0, y0, w, n, h=11, yik=.6, tohum=1, cati=True):
    """n gözlü dökümhane: kolon, makas, yıkık yan duvarlar (y boyunca uzanır, göz 8 m)"""
    q = np.random.default_rng(tohum); B = n * 8; k = lambda t: (lambda X: h * (1.05 - yik * (.45 + .8 * gurultu(X, 0 * X + t * 9, .10, 3, tohum + t))))
    for sg, t in ((-1, 1), (1, 2)): o = cephe(B, h, tug, 5.4, (2.4, 3.6), 4, k(t), tohum * 9 + t, dip=1.2, coz=.22, kal=.55); o.location = (x0 + sg * w / 2, y0 + B / 2, 0); o.rotation_euler = (0, 0, math.pi / 2)
    for i in range(n + 1):
        y = y0 + i * 8; [kiris((x0 + sg * (w / 2 - .6), y, 0), (x0 + sg * (w / 2 - .6) + q.normal() * .15, y, h - .6), .5) for sg in (-1, 1)]
        if q.random() > yik * .55: o = makas(y, w - 1, h - .6, 3); o.location.x = x0
        elif q.random() < .7: o = makas(y + 1.5, w - 1, h * .34, 3, q.choice([-1, 1]) * .5, .3); o.location.x = x0
    for i in range(n):
        for x in np.arange(-w / 2 + 1.4, w / 2, 2.4):
            z = h - .6 + 3 * (1 - abs(x) / (w / 2)); a = -math.atan2(3, w / 2) * (1 if x < 0 else -1) * -1
            if q.random() > .55: cubuk((x0 + x, y0 + i * 8, z), (x0 + x, y0 + i * 8 + 8, z + q.normal() * .2), .06, pas, 4)
            if cati and q.random() > yik * 1.15: p = kutu((x0 + x, y0 + i * 8 + 4, z + .12), (2.6, 8, .05), sac, ry=-a if x < 0 else -a, pah=0)
def gokyuz(g, renk, gun=None): gok('kloofendal_overcast_puresky', g, 150, '2k', renk); gunes(*gun) if gun else None
if 'volga' in A:  # doğu yakasından/ırmaktan batı kıyısı: yanan silüet
    gokyuz(.42, (1.0, .84, .68), ((25, 9), 1.8, (1, .58, .30), 3)); f = lambda x, y: np.where(y < 215, -3, np.clip((y - 215) / 26, 0, 1) * 17 * (1 + .22 * gurultu(x, y, .02, 4)) - .6 + .6 * gurultu(x, y, .12, 4) + 1.4 * gurultu(x * 2, y * .4, .05, 3) * np.clip((y - 215) / 10, 0, 1) * np.clip((262 - y) / 20, 0, 1)); arazi('kiyi', -520, 520, 205, 420, f, malt('yar', 'brown_mud_dry', .10, (.62, .54, .46), .85, oran=('withered_grass', .15, .54, .1)), 620, 260)
    ln = [baca(x, y, h, i % 3 == 0, i) for i, (x, y, h) in enumerate(((-150, 300, 58), (-118, 304, 52), (-60, 330, 64), (-28, 326, 47), (64, 310, 60), (98, 316, 55), (190, 330, 58)))]; [setattr(o, 'location', (0, 0, 14)) for o in ln]
    for i, x in enumerate(np.arange(-330, 340, 34)): b = bina(r.uniform(20, 32), 14, r.integers(2, 5), [tug, tug2, bet][i % 3], r.uniform(.55, 1), i + 2, None, None, ara=3.2, pen=(1.5, 2.2)); b.location = (x, 268 + r.uniform(0, 30), 15.6); b.rotation_euler = (0, 0, r.normal() * .06)
    for i in range(14): t = ciplak_agac(8, None, i, True); t.location = (r.uniform(-160, 160), 250 + r.uniform(0, 12), 15)
    # ön planda batık mavna ve kırık iskele
    ah = malt('iskele', 'wood_planks_dirt', .4, (.4, .35, .31), .6, kutu=True); [cubuk((-13 + i * .1 + r.normal() * .2, 14 + i * 4.2, -3), (-13 + r.normal() * .5, 14 + i * 4.2, 1.6 + r.normal() * .5), .17, ah, 8) for i in range(9)]; [cubuk((-9.6 + r.normal() * .2, 14 + i * 4.2, -3), (-9.6 + r.normal() * .4, 14 + i * 4.2, 1.5 + r.normal() * .5), .17, ah, 8) for i in range(9)]; [kutu((-11.3 + r.normal() * .1, 14 + i * .55, 1.25 - .02 * i), (4.6, .42, .09), ah, r.normal() * .05, .01, r.normal() * .04, r.normal() * .05) for i in range(62) if r.random() > .3]
    kam((2, 0, 2.3), (-16, 300, 22), 34); print('SURE', ciz(K + 's1_0', spp=56), flush=True); bak(s.camera, (-1.5, 7, 2.1), (-18, 300, 23)); print('SURE', ciz(K + 's1_1', spp=56), flush=True); pano(K + 'pano1', (0, 40, 1))
if 'fabrika' in A:
    gokyuz(.55, (.98, .93, .88), ((115, 16), 1.6, (1, .80, .60), 4)); f = lambda x, y: .28 * gurultu(x, y, .16, 5) + .10 * gurultu(x, y, .9, 3); arazi('y', -90, 90, -14, 170, f, yer, 620, 700, 1.6, 1.8); hal(-24, 22, 20, 7, 12, .75, 2); hal(24, 34, 24, 7, 13, .6, 4)
    for x, y, h, k in ((-6, 96, 50, 0), (6, 112, 54, 1), (-44, 120, 46, 0), (48, 118, 52, 1)): baca(x, y, h, k, int(h))
    for i, (x, y, a, b, h) in enumerate(((-10, 17, 7, 5, 1.8), (13, 24, 8, 6, 2.4), (-3, 44, 9, 6, 1.9), (9, 62, 8, 7, 2.6), (-14, 8, 4, 3, 1.0))): m = moloz_yig(a, b, h, yer, tug, 300, i, 8); m.location = (x, y, 0)
    [kiris((r.uniform(-12, 12), r.uniform(4, 50), .3), (r.uniform(-12, 12), r.uniform(4, 50), r.uniform(.4, 2.6)), .4) for _ in range(7)]
    [kutu((sg * .72 + 4.2, 30, .16), (.07, 90, .13), pas, .06) for sg in (-1, 1)]; [kutu((4.2 - (y - 30) * .06, y, .05), (2.3, .22, .14), tug2, .06) for y in np.arange(-10, 74, .8)]
    kam((1.6, -10, 1.5), (-3, 60, 13), 24); print('SURE', ciz(K + 's2_0', spp=60), flush=True); bak(s.camera, (1.2, -7.6, 1.9), (-3, 60, 13)); print('SURE', ciz(K + 's2_1', spp=60), flush=True)
    a = Asker('sov', canta=False, ad='k'); L = [o for o, *_ in a.L] + [a.tf]; kart_ciz(K + 'kos', L, range(24), lambda i: a.uygula(poz('sprint', i / 24, (26, 0), (-10, 0), silah='kos'), yon=2.2), 0, 2.6, 2.0, 420, 20)
if 'hol' in A:  # holün içi: çatı deliklerinden ışık huzmeleri, siperlenmiş erler
    gokyuz(.35, (.85, .93, 1.05), ((-70, 34), 7, (1, .86, .66), .6)); f = lambda x, y: .22 * gurultu(x, y, .25, 5) + .08 * gurultu(x, y, 1.3, 3) + 1.3 * np.clip((np.abs(x) - 6.5) / 5, 0, 1); arazi('y', -13, 13, -8, 80, f, yer, 420, 900, 1, 1.6); hal(0, -8, 24, 9, 12, .42, 7); ARK = cephe(26, 15, tug2, 5.4, (2.4, 3.6), 4, lambda X: 13 - 3 * gurultu(X, 0 * X, .15, 3, 2), 3); ARK.location = (0, 64, 0)
    for i, (x, y, a, b, h) in enumerate(((-6.5, 14, 5, 6, 2.0), (6, 24, 5, 6, 2.6), (-4, 40, 6, 6, 2.2), (4.2, 3.4, 2.2, 1.5, .8))): m = moloz_yig(a, b, h, yer, tug, 260, i + 9, 7); m.location = (x, y, 0)
    # dökümhane: devrik pota, vinç köprüsü, kazanlar
    [silindir((x, y, 1.5), 1.4, 3.0, pas, r2=1.7) for x, y in ((7.6, 11), (-8, 27))]; o = silindir((3.4, 14, 1.0), 1.1, 2.4, pas, r2=1.35); o.rotation_euler = (1.5, .2, .4); [kiris((-11, y, 9.6), (11, y, 9.6 - q), .9) for y, q in ((20, 0), (21.6, 0), (38, 4.5))]; [cubuk((x, y, 11), (x + r.normal() * .3, y, r.uniform(4, 8)), .025, pas, 4) for x, y in zip(r.uniform(-9, 9, 14), r.uniform(8, 44, 14))]
    D = {'L': (88, 98, 6), 'R': (30, 104, 6)}; torba_duvar((-1.6, 3.0, 0), (1.9, 3.3, 0), 5, lambda a, b: np.array(.05), 3)
    for i, (x, y, p, yn) in enumerate(((-.7, 2.1, poz('idle', .1, (12, 0), (0, 0), 'nisan', bacak=D), math.pi + .1), (1.0, 2.35, poz('idle', .6, (14, 0), (2, 10), 'nisan', bacak=D), math.pi - .1), (-4.0, 5.2, poz('idle', .3, (14, 0), (0, -8), 'tasi'), 2.7))): a = Asker('sov', canta=i == 2, ad=f's{i}'); a.uygula(p, (x, y, -.30 if i < 2 else .1), yn)
    kam((-1.6, -2.6, 1.5), (1.0, 30, 3.6), 24); print('SURE', ciz(K + 's3_0', spp=96), flush=True); bak(s.camera, (-1.1, -1.7, 1.45), (.8, 30, 3.8)); print('SURE', ciz(K + 's3_1', spp=96), flush=True)
if 'sokak' in A:  # son: yıkıntı sırtında silüetler, alev ışığı
    gokyuz(.16, (.80, .84, 1.05), ((10, 5), 1.0, (1, .45, .20), 4)); f = lambda x, y: .35 * gurultu(x, y, .14, 5) + .10 * gurultu(x, y, .9, 3) + 3.0 * np.exp(-((y - 19) / 6) ** 2) * (1 + .25 * gurultu(x, y, .12, 3)); arazi('y', -80, 80, -8, 160, f, yer, 620, 620, 1.6, 1.8)
    for i, (x, y, k, a) in enumerate(((-24, 52, 5, .2), (6, 74, 4, -.1), (34, 58, 6, -.3), (-52, 80, 5, .1), (62, 90, 5, 0))): b = bina(22, 13, k, [tug, bet, tug2][i % 3], .95, i + 20, None, tug, ara=3.2, pen=(1.5, 2.2)); b.location = (x, y, -.5); b.rotation_euler = (0, 0, a)
    baca(-6, 110, 52, 1, 3); baca(22, 118, 47, 0, 4); serp([kutu((0, 0, -999), (.5, .25, .18), tug2)], 900, (-26, 26, -4, 30), f, (.4, 1.6), 1, tohum=3); [kiris((x, y, float(f(np.array(x), np.array(y)))), (x + r.normal() * 2.5, y + 2, float(f(np.array(x), np.array(y))) + r.uniform(1, 3.4)), .35) for x, y in ((-9, 15), (8.5, 17), (13, 14), (-15, 18))]
    kam((-.5, -5, 1.2), (0, 40, 8.2), 28); print('SURE', ciz(K + 's4_0', spp=60), flush=True); bak(s.camera, (.2, -3.4, 1.35), (0, 40, 8.4)); print('SURE', ciz(K + 's4_1', spp=60), flush=True); json.dump([[x, 18.5, float(f(np.array(x), np.array(18.5)))] for x in np.arange(-14, 14.1, .5)], open(K + 'sirt.json', 'w'))
