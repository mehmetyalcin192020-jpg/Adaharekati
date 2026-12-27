"""Mandalay, Mart 1945: pagodalarla kaplı tepe (~230 m), 8 m tuğla sur, 64 m hendek, ahşap kule köşkler; kurak mevsim, puslu ışık"""
from asker import *
from yapi_v import *
A = sys.argv[1:]; s = temiz(); K = W + '/kare/v2_'
tz = malt('tozlu', 'dry_ground_rocks', .22, (.70, .70, .60), .62, oran=('withered_grass', .2, .47, .05)); r = np.random.default_rng(4); fx_ = None
def yerles(L, P, f, s_=(.8, 1.3), tohum=1):
    q = np.random.default_rng(tohum)
    for x, y in P: koy(L[q.integers(len(L))], (x, y, float(f(np.array(x), np.array(y))) - .1), q.uniform(0, 6.28), q.uniform(*s_))
def agaclar():
    P = [palmiyev(9 + i * 1.6, i) for i in range(3)]; G = [ph_model('jacaranda_tree'), ph_model('tree_small_02')]
    for p in P: p.location = (0, 0, -9999)
    return P, G
if 'tepe' in A:
    gun = (62, 9); gok('kiara_1_dawn', .55, 0, '2k', (1.05, .95, .85)); gunes(gun, 3.0, (1, .74, .50), 1.2)
    def f(x, y):
        a = np.hypot((x - 30) / 330, (y - 900) / 250); h = 215 * np.exp(-(a * 1.25) ** 2.2) + 95 * np.exp(-np.hypot((x + 330) / 230, (y - 960) / 210) ** 2 * 1.4); return h * (1 + .20 * gurultu(x, y, .008, 6)) + 2.2 * gurultu(x, y, .03, 4) * np.clip(h / 40, 0, 1) + .25 * gurultu(x, y, .08, 3)
    arazi('yer', -1500, 1500, -40, 1500, f, tz, 620, 620, 1, 1.35); ST = [stupa(2.6), stupa(3.4, True), stupa(2.2)]
    for q in ST: q.location = (0, 0, -9999)
    PL, G = agaclar(); m = mal('sacakc', (.20, .12, .085), .8, 0, .5, (.09, .07, .06), 1.2); b = mal('badana', (.62, .59, .53), .75, 0, .6, (.24, .20, .15), .9)
    P = [(x, y) for x, y in zip(r.normal(30, 230, 1900), r.normal(840, 130, 1900)) if f(np.array(x), np.array(y)) > 18]; yerles(PL + G * 3, P[560:], f, (.8, 1.6), 3); yerles(G, P[:420], f, (.6, 1.4), 13)
    yerles(ST, [(x + 6, y) for x, y in P[420:560]], f, (1.0, 2.4), 5); B = stupa(9, True); B.location = (30, 892, float(f(np.array(30.), np.array(892.))) - 1); koy(ST[0], (52, 880, float(f(np.array(52.), np.array(880.)))), 0, 3); koy(ST[1], (6, 884, float(f(np.array(6.), np.array(884.)))), 0, 2.6)
    # örtülü merdiven yolu
    Q = [(30 + 34 * math.sin(t * 5.5), 640 + 245 * t) for t in np.linspace(0, 1, 60)]
    for (x, y), (x2, y2) in zip(Q[:-1], Q[1:]):
        z, z2 = (float(f(np.array(u), np.array(v))) for u, v in ((x, y), (x2, y2))); L = math.dist((x, y, z), (x2, y2, z2)); a = math.atan2(x2 - x, y2 - y); e = math.atan2(z2 - z, math.dist((x, y), (x2, y2)))
        o = kutu(((x + x2) / 2, (y + y2) / 2, (z + z2) / 2 + 4.6), (6.4, L + .4, .35), m, -a, .02, e); kutu(((x + x2) / 2, (y + y2) / 2, (z + z2) / 2 + .5), (5.4, L + .3, 1.2), b, -a, .02, e); [cubuk((x + sg * 2.5 * math.cos(a), y - sg * 2.5 * math.sin(a), z), (x + sg * 2.5 * math.cos(a), y - sg * 2.5 * math.sin(a), z + 4.6), .22, b, 8) for sg in (-1, 1)]
    for x, y, g in ((-60, 700, 8), (110, 760, 9), (-10, 830, 7), (75, 850, 7), (-330, 930, 8)): o = pyatthat(g, 4); o.location = (x, y, float(f(np.array(x * 1.), np.array(y * 1.)))); o.scale = (1.3,) * 3
    if 'tepe' in A:
        yerles(PL * 2 + G, [(x, y) for x, y in zip(r.uniform(-420, 420, 150), r.uniform(120, 560, 150)) if abs(x) > 14 + y * .10], f, (.8, 1.5), 9); yerles(ST, [(-46, 120), (-58, 150), (52, 170), (70, 210), (-90, 240)], f, (1, 1.8), 2)
        kam((-10, 18, 2.6), (28, 880, 118), 44); print('SURE', ciz(K + 's1_0', spp=56), flush=True); bak(s.camera, (-6, 26, 9.5), (28, 880, 104)); print('SURE', ciz(K + 's1_1', spp=56), flush=True)
if 'yamac' in A:  # tepeye çıkan merdiven: iki yanda beyaz ve yaldızlı stupalar
    gok('qwantani_dawn_puresky', .6, 20, '2k', (1.05, .96, .86)); gunes((-118, 17), 3.6, (1, .76, .50), 1.0); PL, G = agaclar(); b = mal('badana', (.62, .59, .53), .75, 0, .6, (.24, .20, .15), .9); tas = malt('basam', 'concrete_wall_008', .5, (.72, .64, .54), .8, kutu=True)
    f = lambda x, y: np.clip(y, -4, 60) * .36 + .35 * gurultu(x, y, .12, 4) * np.clip((np.abs(x) - 2.6) / 3, 0, 1) + .05 * gurultu(x, y, .8, 3) - .25 * (np.abs(x) < 2.5); fz = lambda x, y: float(f(np.array(x * 1.), np.array(y * 1.)))
    arazi('yamac', -60, 60, -14, 64, f, tz, 420, 420, 1.6); N = 44; [kutu((0, i * .86, i * .31 - .10), (4.2, .90, .50), tas, r.normal() * .006, .025) for i in range(-6, N)]
    for sg in (-1, 1):  # basamaklı korkuluk
        for i in range(-2, 13): kutu((sg * 2.45, i * 2.9 + 1.2, i * 1.045 + .75), (.42, 2.92, 1.0), b, 0, .03, .345); kutu((sg * 2.45, i * 2.9 + 1.2, i * 1.045 + 1.32), (.56, 2.94, .14), b, 0, .02, .345)
    ST = [stupa(2.6), stupa(2.8, True), stupa(2.2)]; [setattr(q, 'location', (0, 0, -9999)) for q in ST]
    for x, y, i, sc in ((-7.2, 9, 0, 1.0), (7.0, 11, 1, 1.0), (-7.6, 17, 1, 1.25), (7.8, 19, 0, 1.3), (-13, 13, 2, 1.2), (13.5, 14, 2, 1.2), (-8.5, 26, 0, 1.5), (9, 28, 1, 1.5), (-16, 24, 1, 1.5), (17, 25, 0, 1.5), (-15, 35, 0, 1.7), (16, 37, 2, 1.9)): kutu((x, y, fz(x, y) - .6), (sc * 3.6, sc * 3.6, 1.9), b); koy(ST[i], (x, y, fz(x, y) + .3), 0, sc)
    B = stupa(6.5, True); B.location = (0, 47, fz(0, 47) - .3); yerles(PL * 2 + G * 2, [(sg * r.uniform(11, 40), y) for sg in (-1, 1) for y in np.arange(16, 60, 2.6)], f, (.7, 1.2), 4); serp([ph_model('shrub_02')], 90, (-26, 26, -3, 34), f, (.4, 1.1), 0, lambda x, y: abs(x) > 3.4, 5); serp([ph_model('namaqualand_boulder_05')], 60, (-20, 20, -3, 24), f, (.1, .4), 0, lambda x, y: abs(x) > 3.2, 6)
    kam((-1.35, -4.2, .55), (.5, 18, 8.6), 25); print('SURE', ciz(K + 's2_0', spp=56), flush=True); bak(s.camera, (-1.0, -2.4, 1.15), (.5, 18, 8.9)); print('SURE', ciz(K + 's2_1', spp=56), flush=True); json.dump([[0, i * .86, i * .31 + .15] for i in range(N)], open(K + 'basamak.json', 'w'))
    a = Asker('hint', canta=True); L = [o for o, *_ in a.L] + [a.tf]; kart_ciz(K + 'cik', L, range(24), lambda i: a.uygula(poz('walk', i / 24, (26, 0), (-14, 0), silah='kos'), yon=math.pi - .15), 0, 2.2, 2.0, 420, 20)
if 'sur' in A or 'tank' in A:
    gok('qwantani_dawn_puresky', .6, 150, '2k', (1.05, .97, .88)); gunes((-40, 24), 3.6, (1, .80, .56), 1); PL, G = agaclar()
    tug = malt('surtug', 'red_brick_03', .30, (.92, .62, .48), .68, kutu=True); set_ = malt('settas', 'castle_brick_07', .25, (.62, .60, .56), .7, kutu=True); bd = mal('badana', (.62, .59, .53), .75, 0, .6, (.24, .20, .15), .9)
    def sur(n=9, bolum=42.2, Y=64):
        kutu((0, Y + 1.6, 3.3), (n * bolum, 3, 6.9), tug, pah=0)
        for x in np.arange(-n * bolum / 2, n * bolum / 2, 2.2): kutu((x, Y + .5, 7.5), (1.35, .8, 1.5), tug, pah=.08)
        for i in range(n):
            x = (i - (n - 1) / 2) * bolum; kutu((x, Y - .6, 3.6), (9.6, 5.5, 7.5), tug, pah=.1); q = [kutu((x + d, Y - 3, 8.0), (1.3, .8, 1.3), tug, pah=.08) for d in np.arange(-4.2, 4.3, 2.1)]; p = koy(PY[i % 2], (x, Y - .2, 7.2)) if i % 4 != 1 else None
    PY = [pyatthat(6.4, 3), pyatthat(7.6, 5)]; [setattr(p, 'location', (0, 0, -9999)) for p in PY]
if 'sur' in A:
    sur(); f = lambda x, y: np.where(y < 0, .45 + .05 * gurultu(x, y, .3, 3), np.where(y > 58, .5, -4)); arazi('kiyi', -260, 260, -60, 0, f, tz, 300, 200); arazi('ic', -260, 260, 58, 62, f, tz, 200, 8); kutu((0, 0, -1.2), (520, .8, 3.4), set_); kutu((0, 58, -1.2), (520, .8, 3.3), set_)
    arazi('uzak', -4000, 4000, 72, 5000, lambda x, y: 230 * np.exp(-((x - 900) / 420) ** 2 - ((y - 2600) / 300) ** 2) * (1 + .2 * gurultu(x, y, .006, 5)), malt('uzakt', 'aerial_grass_rock', .02, (.8, .7, .5), .6), 300, 200)
    yerles(PL * 2 + G * 2, [(r.uniform(-230, 230), r.uniform(76, 210)) for _ in range(90)], lambda x, y: 0 * x, (.8, 1.4), 7); yerles(G, [(-9, -6), (12.5, -9)], f, (.9, 1.1), 8); ST = stupa(4, True); ST.location = (0, 0, -9999); koy(ST, (780, 2480, 175), 0, 9); [koy(ST, (780 + r.normal() * 260, 2450 + r.normal() * 120, 60 + r.uniform(0, 80)), 0, r.uniform(3, 6)) for _ in range(20)]
    # surda gedik
    for i, (x, y) in enumerate(((27, 62),)): m = moloz_yig(9, 7, 5.2, tug, tug, 300, 4, 4); m.location = (x, y, -.8)
    kam((-7, -7.5, 2.1), (9, 64, 6.2), 30); print('SURE', ciz(K + 's3_0', spp=56), flush=True); bak(s.camera, (-3.8, -6.4, 2.0), (11, 64, 6.2)); print('SURE', ciz(K + 's3_1', spp=56), flush=True); pano(K + 'pano3', (0, 20, .3))
if 'tank' in A:
    f = lambda x, y: .10 * gurultu(x, y, .3, 4) - .10 * np.exp(-((np.abs(x - .35) - 1.12) / .30) ** 2) + .30 * np.clip((np.abs(x) - 4.6) / 3, 0, 1); arazi('yol', -60, 60, -14, 70, f, tz, 420, 420, 2.0); arazi('yol2', -400, 400, 69, 420, lambda x, y: 0 * x + .25, tz, 60, 60); sur(9, 42.2, 150)
    yerles(PL * 3 + G, [(sg * r.uniform(8, 46), y) for sg in (-1, 1) for y in np.arange(4, 130, 5.5)], f, (.8, 1.35), 5); c = ph_model('shrub_02'); serp([c], 120, (-34, 34, 0, 80), f, (.6, 1.5), 0, lambda x, y: abs(x) > 5.5, 6); b = bina(9, 7, 1, malt('sivab', 'worn_plaster_wall', .35, (.85, .74, .6), .75, kutu=True), .8, 4); b.location = (12.5, 26, .1); b.rotation_euler = (0, 0, 1.35); ST = stupa(2.6); ST.location = (0, 0, -9999); koy(ST, (-11.5, 21, .1), 0, 1.3); koy(ST, (-15, 27, .1), 0, 1.0)
    kam((-2.9, -7.2, 1.05), (1.0, 20, 1.75), 32); print('SURE', ciz(K + 's4_0', spp=56), flush=True); bak(s.camera, (-3.3, -6.4, .95), (.7, 20, 1.8)); print('SURE', ciz(K + 's4_1', spp=56), flush=True)
    l = lee(); kart_ciz(K + 'lee', [l], [0], None, 13, 5.2, 4.2, 900, 56, 24, 1, (0, 0, -.1)); l.rotation_euler = (0, 0, math.pi); kart_ciz(K + 'lee', [l], [0], None, 7, 4.6, 3.9, 1000, 64, 18, 1.5, (0, 0, -.1)); a = Asker('hint', canta=False); L = [o for o, *_ in a.L] + [a.tf]; kart_ciz(K + 'yuru', L, range(32), lambda i: a.uygula(poz('walk', i / 32, (10, 0), silah='tasi'), yon=.12), 0, 2.2, 2.0, 420, 18)
