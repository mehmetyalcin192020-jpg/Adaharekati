"""Arnhem, 17-20 Eylül 1944: Ginkel fundalığına iniş, Aşağı Ren üzerindeki çelik kemerli yol köprüsü, kuzey rampası"""
from asker import *
from yapi_v import *
A = sys.argv[1:]; s = temiz(); K = W + '/kare/v3_'; r = np.random.default_rng(5)
celik = mal('kopru', (.115, .135, .12), .6, .3, .6, (.10, .06, .035), 1.5); beton = malt('ayak', 'concrete_wall_008', .25, (.78, .74, .68), .75, kutu=True); asf = malt('asf', 'asphalt_02', .3, (.6, .6, .6), .8)
def kopru(y0=0, z=12.0):
    """x boyunca; orta açıklık 120 m tek kemer"""
    N = 20; X = np.linspace(-60, 60, N + 1); h = lambda x: 1.0 + 19 * (1 - (x / 60) ** 2); L = []
    for sg in (-1, 1):
        y = y0 + sg * 7.2
        for a, b in zip(X[:-1], X[1:]):
            L += [kutu(((a + b) / 2, y, z + (h(a) + h(b)) / 2), (math.dist((a, h(a)), (b, h(b))) + .2, .75, 1.15), celik, ry=-math.atan2(h(b) - h(a), b - a), pah=0), kutu(((a + b) / 2, y, z + max((h(a) + h(b)) / 2 - 3.2, .3)), (math.dist((a, h(a)), (b, h(b))) + .2, .5, .6), celik, ry=-math.atan2(h(b) - h(a), b - a), pah=0)]
        for i, x in enumerate(X[1:-1]): L += [cubuk((x, y, z), (x, y, z + h(x)), .15, celik, 6), cubuk((x, y, z + max(h(x) - 3.2, 0)), (X[i + 2], y, z + h(X[i + 2])), .12, celik, 6)]
        L += [kutu((0, y, z - .6), (124, .5, 2.0), celik, pah=0)]
        for x in np.arange(-190, 190, 2.4): L.append(cubuk((x, y0 + sg * 8.6, z), (x, y0 + sg * 8.6, z + 1.1), .045, celik, 4))
        L += [cubuk((-190, y0 + sg * 8.6, z + q), (190, y0 + sg * 8.6, z + q), .04, celik, 4) for q in (.45, 1.1)]
    for x in X[3:-3]: L += [cubuk((x, y0 - 7.2, z + h(x)), (x, y0 + 7.2, z + h(x)), .2, celik, 6)]
    for a, b in zip(X[3:-4], X[4:-3]): L += [cubuk((a, y0 - 7.2, z + h(a)), (b, y0 + 7.2, z + h(b)), .1, celik, 5), cubuk((a, y0 + 7.2, z + h(a)), (b, y0 - 7.2, z + h(b)), .1, celik, 5)]
    L.append(kutu((0, y0, z - .2), (380, 17.6, .4), asf, pah=0)); L += [kutu((sg * 125, y0 + q, z - 1.5), (130, .8, 2.4), celik, pah=0) for sg in (-1, 1) for q in (-6, 0, 6)]
    for x, w in ((-63, 7), (63, 7), (-105, 3.2), (105, 3.2), (-147, 3.2), (147, 3.2)): L += [kutu((x, y0, (z - 3) / 2 - 3), (w, 19, z + 3), beton, pah=.2), kutu((x, y0, z - 2.6), (w + 1, 20, .8), beton, pah=.1)] + ([silindir((x, y0 + q * 9.5, (z - 3) / 2 - 3), w / 2, z + 3, beton) for q in (-1, 1)])
    return L
def sehir(P, tohum=1, yik=.3):
    q = np.random.default_rng(tohum); M = [malt(f'cph{i}', t, .3, c, .8, kutu=True) for i, (t, c) in enumerate((('red_brick_03', (.62, .5, .45)), ('brick_wall_006', (.8, .72, .65)), ('worn_plaster_wall', (.72, .68, .6))))]; cer = mal('cerc', (.45, .43, .38), .6, 0, .4); cat = malt('kiremit', 'clay_roof_tiles_02', .35, (.62, .5, .45), .75, kutu=True); koyu = mal('karanlik', (.008, .008, .009), .9)
    for i, (x, y, a) in enumerate(P):
        w, d, k = q.uniform(7, 13), q.uniform(9, 12), q.integers(2, 4); b = bina(w, d, k, M[i % 3], 0 if q.random() > yik else .6, i + 1, cer); L = [b, kutu((0, .2, k * 1.8), (w - 1, d - 1.2, k * 3.5), koyu, pah=0)]; h = k * 3.7 + .6
        if b.name and q.random() > yik * .8: V = [(-w / 2 - .3, -d / 2 - .4, h), (w / 2 + .3, -d / 2 - .4, h), (w / 2 + .3, d / 2 + .4, h), (-w / 2 - .3, d / 2 + .4, h), (-w / 2 - .3, 0, h + d * .42), (w / 2 + .3, 0, h + d * .42)]; L += [ag('cati', V, [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)], cat), kutu((w * .3, d * .15, h + d * .38), (.7, .7, 2.4), M[0])]
        o = birlestir(L, 'ev'); o.location = (x, y, -.1); o.rotation_euler = (0, 0, a)
if 'ucak' in A:  # C-47 düzeni; bulutlar üstünde değil, dağınık bulutlu öğle göğü
    gok('kloofendal_48d_partly_cloudy_puresky', .8, 20, '4k', (1.0, .98, .95)); gunes((140, 44), 4.2, (1, .93, .82), .6); arazi('yer', -6000, 6000, -500, 11000, lambda x, y: -420 + 0 * x, malt('tarla', 'aerial_grass_rock', .004, (.8, .85, .65), .8, oran=('aerial_mud_1', .003, .5, .0015)), 4, 4); u = c47(); u.location = (0, 0, -9999)
    kam((0, 0, 0), (0, 60, 6), 40); print('SURE', ciz(K + 's1_0', spp=40), flush=True); s.world.node_tree.nodes['Background'].inputs[1].default_value = .9
    import bpy as _b
    for o in list(_b.context.scene.objects):
        if o.name.startswith('yer'): o.hide_render = True
    u.location = (0, 0, 0)
    for i, (yaw, e) in enumerate(((-.62, -5), (-.72, -8), (-.55, -3))): u.rotation_euler = (0, 0, yaw); kart_ciz(K + f'ucak{i}', [u], [0], None, 0, 32, 12, 1500, 48, 70, e, (0, 0, -2.5))
def PAR(): p = parasut(); a = Asker('para', tufek=False, ad='pr'); B = bacak = {'L': (22, 34, 4), 'R': (16, 26, 4)}; a.uygula(poz('idle', .2, (4, 0), (-4, 0), 'havada', bacak=B), (0, 0, 0), .3); L = [p] + [o for o, *_ in a.L] + [a.tf]; kart_ciz(K + 'par', L, [0], None, .15, 10, 13, 900, 56, 34, 5, (0, 0, 0)); bpy.data.objects.remove(p)
if 'par' in A: gok('kloofendal_48d_partly_cloudy_puresky', .8, 200, '4k', (1.0, .97, .92)); gunes((215, 40), 3.8, (1, .90, .76), .6); PAR()
if 'inis' in A:
    gok('kloofendal_48d_partly_cloudy_puresky', .8, 200, '4k', (1.0, .97, .92)); gunes((215, 40), 3.8, (1, .90, .76), .6)
    f = lambda x, y: .9 * gurultu(x, y, .012, 4) + .16 * gurultu(x, y, .2, 4) - .9 * float(gurultu(np.array(0.), np.array(0.), .012, 4))
    arazi('funda', -160, 160, -8, 330, f, malt('funday', 'forrest_ground_01', .35, (.70, .62, .52), .85, oran=('withered_grass', .3, .5, .12)), 500, 600, 1.4, 2); arazi('funda2', -900, 900, 325, 900, lambda x, y: 0 * x + 1.5, malt('uz', 'aerial_grass_rock', .02, (.8, .7, .6), .8), 20, 20)
    c = mal('fundam', (.105, .062, .070), .95, 0, .9, (.050, .052, .024), 6, spec=.1); H_ = []
    for k in range(4):
        q = np.random.default_rng(k); V = []; F = []
        for i in range(1500): a = q.uniform(0, 6.28); R = .42 * math.sqrt(q.random()); h = q.uniform(.22, .52); p = np.array([R * math.cos(a), R * math.sin(a), 0]); e = p * 1.4 + [q.normal() * .10, q.normal() * .10, h]; w = np.array([-math.sin(a), math.cos(a), 0]) * .0048; b = len(V); V += [p - w * .4, p + w * .4, e + w, e - w]; F.append((b, b + 1, b + 2, b + 3))
        o = ag(f'fd{k}', V, F, c); o.location = (0, 0, -9999); H_.append(o)
    serp(H_, 5200, (-40, 40, -3, 75), f, (.6, 1.4), 0, lambda x, y: gurultu(np.array(x), np.array(y), .12, 3) > -.22 and abs(x) < 6 + y * .75, 2, .03); T = ph_parcalar('pine_tree_01') + ph_parcalar('fir_tree_01'); [koy(T[i % 6], (x, 285 + r.uniform(0, 60), 0), r.uniform(0, 6), r.uniform(.8, 1.3)) for i, x in enumerate(np.arange(-260, 260, 1.1))]; [koy(T[0], (x, y, float(f(np.array(x), np.array(y)))), r.uniform(0, 6), r.uniform(.5, .9)) for x, y in ((-46, 120), (62, 150), (75, 170), (-80, 190))]
    kam((0, -5, 1.15), (0, 60, 8.5), 26); print('SURE', ciz(K + 's2_0', spp=56), flush=True); bak(s.camera, (.5, -3.4, 1.2), (.4, 60, 8.0)); print('SURE', ciz(K + 's2_1', spp=56), flush=True)
    PAR(); q = Asker('para', ad='kos'); L = [o for o, *_ in q.L] + [q.tf]
    kart_ciz(K + 'kos', L, range(24), lambda i: q.uygula(poz('sprint', i / 24, (18, 0), silah='kos'), yon=1.1), 0, 2.4, 2.0, 420, 18)
if 'kopru' in A:
    gok('kloofendal_overcast_puresky', .65, 60, '2k', (1.0, .95, .88)); gunes((60, 12), 1.3, (1, .74, .5), 3); kopru(120); f = lambda x, y: np.where(np.abs(x) < 62, -4, 1.4 + .5 * gurultu(x, y, .04, 4) + 3.5 * np.clip((np.abs(x) - 75) / 30, 0, 1)); cim = malt('cayir', 'forrest_ground_01', .3, (.72, .74, .58), .75, oran=('withered_grass', .3, .5, .06)); arazi('kiy', 58, 420, -160, 620, f, cim, 260, 300); arazi('kiy2', -420, -58, -160, 620, f, cim, 260, 300)
    sehir([(x, y, a) for x, y, a in [(-92 - r.uniform(0, 4) - 14 * (i % 2), 145 + i * 11, math.pi / 2) for i in range(12)] + [(-96 - 14 * (i % 2), 92 - i * 12, math.pi / 2) for i in range(8)]], 3, .25)
    L = [kutu((-140, 215, 24), (13, 13, 56), malt('kule', 'castle_brick_07', .2, (.7, .64, .56), .8, kutu=True)), silindir((-140, 215, 60), 5.5, 18, malt('kule', 'castle_brick_07', .2, (.7, .64, .56), .8, kutu=True), n=8), silindir((-140, 215, 73), 5, 11, mal('kursun', (.08, .10, .10), .5, .4), n=8, r2=.1)]
    kam((46, -34, 3.6), (-22, 120, 13), 27); print('SURE', ciz(K + 's3_0', spp=56), flush=True); bak(s.camera, (36, -26, 5.6), (-22, 120, 13)); print('SURE', ciz(K + 's3_1', spp=56), flush=True); pano(K + 'pano3', (20, 20, 1))
if 'rampa' in A:  # köprünün kuzey rampası: alacakaranlık, yanmış araçlar, savunan paraşütçüler
    gok('kloofendal_overcast_puresky', .20, 120, '2k', (.75, .85, 1.1)); f = lambda x, y: .02 * gurultu(x, y, .4, 3); arazi('yol', -8, 8, -14, 260, f, asf, 100, 500); kal = malt('kald', 'cobblestone_floor_04', .5, (.6, .58, .55), .7)
    for sg in (-1, 1): kutu((sg * 9.4, 120, .06), (3, 270, .24), kal); [cubuk((sg * 10.7, y, 0), (sg * 10.7, y, 1.15), .05, celik, 5) for y in np.arange(-12, 170, 2)]; [cubuk((sg * 10.7, -12, z), (sg * 10.7, 170, z), .04, celik, 5) for z in (.5, 1.15)]
    # ileride kemer
    for o in kopru(0, 0): o.rotation_euler = o.rotation_euler; o.matrix_world = Matrix.Translation((0, 165, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'Z') @ (bpy.context.view_layer.update() or o.matrix_world)
    P = [(sg * (17 + (i % 2) * 2), 8 + i * 12.5, -sg * math.pi / 2) for sg in (-1, 1) for i in range(7)]; sehir(P, 8, .7); yan = mal('yanik', (.030, .024, .021), .9, .2, .8, (.11, .05, .025), 2)
    ps = pz4(); y_ = ps
    for o in [ps]:
        for i in range(len(o.data.materials)): o.data.materials[i] = yan
    ps.location = (3.0, 40, 0); ps.rotation_euler = (0, 0, 2.7); koy(ps, (-3.8, 58, 0), .5); koy(ps, (4.4, 78, 0), 2.2); c = cip('pgri')
    for i in range(len(c.data.materials)): c.data.materials[i] = yan
    c.location = (-3.5, 30, .1); c.rotation_euler = (0, .18, 1.9); koy(c, (1, 66, 0), .7); [setattr(koy(moloz_yig(2.2, 1.6, .55, beton, malt('tg', 'red_brick_03', .6, (.6, .5, .45), .8, kutu=True), 90, i), (x, y, 0), i), 'name', f'm{i}') for i, (x, y) in enumerate(((-7, 18), (7.5, 26), (-6.8, 44)))]
    torba_duvar((-3.4, 1.6, 0), (3.2, 2.4, 0), 5, lambda a, b: np.array(0.), 3); D = {'L': (88, 96, 6), 'R': (30, 104, 6)}
    for i, (x, y, p, yn) in enumerate(((-1.5, .75, poz('idle', .1, (12, 0), (0, 0), 'nisan', bacak=D), math.pi + .05), (.35, .95, poz('idle', .6, (14, 0), (0, 6), 'nisan', bacak=D), math.pi - .1), (2.1, 1.25, poz('idle', .3, (18, 0), (-6, 16), 'tut', bacak=D), 2.6))): a = Asker('para', canta=i != 1, ad=f'p{i}'); a.uygula(p, (x, y, -.36), yn)
    kam((-1.0, -3.4, 1.35), (.4, 40, 2.6), 27); print('SURE', ciz(K + 's4_0', spp=64), flush=True); bak(s.camera, (-.7, -2.7, 1.3), (.5, 40, 2.6)); print('SURE', ciz(K + 's4_1', spp=64), flush=True)
    s.world.node_tree.nodes['Background'].inputs[1].default_value = 0; [isik(p, g, (1, .42, .12), 1.0) for p, g in (((3, 40, 3.6), 9000), ((-3.8, 58, 4), 14000), ((-3.5, 30, 2.6), 3500), ((-17, 45, 9), 9000))]; bak(s.camera, (-1.0, -3.4, 1.35), (.4, 40, 2.6)); ciz(K + 's4_ates0', spp=64); bak(s.camera, (-.7, -2.7, 1.3), (.5, 40, 2.6)); ciz(K + 's4_ates1', spp=64)
