"""Sidi Haneish, 26/27 Temmuz 1942: dolunaylı çöl gecesi, silahlı cipler, pistte Ju 52'ler"""
from asker import *
from yapi_v import *
A = sys.argv[1:]; s = temiz(); K = W + '/kare/v9_'; r = np.random.default_rng(9); gok('qwantani_moonrise_puresky' if 0 else 'qwantani_night_puresky', .20, 40, '4k', (.55, .75, 1.25)); AY = (.62, .78, 1.0)
kum = malt('kumv', 'aerial_sand' if 0 else 'sand_03', .22, (.90, .78, .62), .85); iz = lambda x, y, c: np.exp(-((np.abs(x - c) - .62) / .13) ** 2)
f = lambda x, y: .9 * gurultu(x, y, .012, 4) + .14 * gurultu(x, y, .12, 4) + .03 * gurultu(x, y, .9, 3) - .9 * float(gurultu(np.array(0.), np.array(0.), .012, 4)) - .05 * (iz(x, y, -3) + iz(x, y, 3.4)) ; g0 = lambda x, y: float(f(np.array(x, float), np.array(y, float)))
def col(duz=False):
    global f
    if duz: f = lambda x, y: .10 * gurultu(x, y, .08, 4) + .025 * gurultu(x, y, .9, 3) - .04 * (iz(x, y, -3) + iz(x, y, 3.4))
    arazi('col', -110, 110, -12, 240, f, kum, 620, 760, 1.7, 2.0); uzk = malt('col2', 'sand_03', .05, (.80, .68, .52), .9); arazi('col2', -2600, 2600, 230, 3200, lambda x, y: -.5 + (.5 + 7 * (.5 + gurultu(x, y, .003, 4))) * np.clip((y - 260) / 500, 0, 1), uzk, 160, 100); [arazi('col3', a, b, -12, 240, lambda x, y: f(x, y) - .1, uzk, 90, 70) for a, b in ((-800, -109), (109, 800))]; serp([ph_model('shrub_04'), ph_model('shrub_02')], 700, (-60, 60, 2, 140), f, (.5, 1.5), 0, lambda x, y: abs(x) > 6, 2); serp([ph_model('namaqualand_boulder_05'), ph_model('rock_07')], 150, (-40, 40, -4, 90), f, (.12, .5), 0, lambda x, y: abs(x) > 5, 3, .03); serp([ph_model('rock_07')], 900, (-30, 30, -4, 60), f, (.05, .16), 0, lambda x, y: True, 8, .01)
def ayisi(az=35, yk=38, g=.55): gunes((az, yk), g * 2.3, AY, .6)
def ekip(C, yer=(0, 0, 0), don=0, ad='e'):
    """cip + iki SAS eri: sürücü ve arkada makineli başında"""
    L = [C]; a = Asker('sas', tufek=False, canta=False, ad=ad + 'a'); b = Asker('sas', tufek=False, canta=False, ad=ad + 'b'); T = {'L': (84, 38, 8), 'R': (82, 34, 8)}
    c, q = math.cos(don), math.sin(don); w = lambda x, y, z: (yer[0] + c * x - q * y, yer[1] + q * x + c * y, yer[2] + z); a.uygula(poz('idle', .2, (2, 0), (0, 0), 'direksiyon', bacak=T), w(-.36, -.30, .26), math.pi + don); b.uygula(poz('idle', .5, (16, 0), (4, 0), 'nisan'), w(.34, -.95, .42), math.pi + don); return L + [o for o, *_ in a.L] + [o for o, *_ in b.L]
if 'kol' in A: ayisi(); col(); kam((4.8, -4, 1.5), (-3, 80, 4.4), 28); print('SURE', ciz(K + 's1_0', spp=56), flush=True); bak(s.camera, (4.0, -2.4, 1.6), (-3, 80, 4.6)); print('SURE', ciz(K + 's1_1', spp=56), flush=True); json.dump([[c, float(y), g0(c, y)] for c in (-3, 3.4) for y in np.arange(-12, 240, 2.)], open(K + 'iz.json', 'w'))
if 'kart' in A:
    ayisi(120, 40, 1.1); C = cip('kum'); L = ekip(C)
    def don(a):
        for o in L: o.matrix_world = Matrix.Rotation(a, 4, 'Z')
    for ad, a, bk in (('cip_on', math.pi + .42, 0), ('cip_arka', .30, 0), ('cip_yan', math.pi / 2 + .12, 0)): don(a); kart_ciz(K + ad, L, [0], None, bk, 5.2, 2.7, 1100, 72, 30, 2.5, (0, 0, -.05))
    s.world.node_tree.nodes['Background'].inputs[1].default_value = 0; [setattr(o, 'hide_render', True) for o in s.objects if o.type == 'LIGHT']; isik((14, 22, 5), 24000, (1, .45, .14), 2); don(math.pi / 2 + .12); kart_ciz(K + 'cip_yan_a', L, [0], None, 0, 5.2, 2.7, 1100, 72, 30, 2.5, (0, 0, -.05)); don(.30); kart_ciz(K + 'cip_arka_a', L, [0], None, 0, 5.2, 2.7, 1100, 72, 30, 2.5, (0, 0, -.05))
if 'yakin' in A:  # yan yana ilerleyen cipten: mürettebat yakın çekim (saydam), zemin ayrı kaydırılır
    ayisi(200, 34, 1.3); C = cip('kum'); L = ekip(C); geri = yalniz(L); kam((-2.35, 3.0, 1.75), (.15, -.4, 1.18), 38, 3.6, 3.2); print('SURE', ciz(K + 's2_0', 2112, 1188, 110, saydam=True), flush=True); geri(); [setattr(o, 'hide_render', True) for o in L]; col(True); C2 = [koy(o, (0, 0, 0)) for o in L]; P = koy(L[0], (0, 0, 0))
    s.render.use_persistent_data = True
    for i in range(0, 114):  # arka plan zaten odak dışında: küçük ve bulanık çizilir
        y = i * .30; kam((-2.35, 3.0 + y, 1.75 + g0(0, y)), (.15, -.4 + y, 1.18 + g0(0, y)), 38)
        for o in C2 + [P]: o.location = (5.4, -15.5 + y + .8 * math.sin(i * .03), g0(5.4, y - 15.5))
        P.location = (-3.0, -38 + y, 0); ciz(K + f's2_z{i:03d}', 640, 360, 24)
    print('zemin', flush=True)
if 'pist' in A:  # havaalanı: iki sıra Ju 52, ateş açan ciplerin arkasından
    ayisi(300, 36, .7); col(True); J = ju52(); J.location = (-13, 30, 2.72); J.rotation_euler = (.085, 0, -.95); bb = [np.array(c) for c in J.bound_box]; print('JU', np.min(bb, 0), np.max(bb, 0), flush=True)
    for x, y, a in ((21, 40, .9), (-21, 66, -1.0), (27, 74, 1.05), (-28, 100, -.9), (33, 110, .9), (-36, 138, -1), (40, 146, 1)): koy(J, (x, y, g0(x, y) + 2.72), a, 1, .085)
    [koy(ph_model('barrel_03'), (-9 + i * .7, 27 + (i % 2) * .6, 0), i, 1) for i in range(5)]; tn = kumasv('cadir', (.20, .17, .11)); [ag('cadir', [(x - 3, y - 4, 0), (x + 3, y - 4, 0), (x + 3, y + 4, 0), (x - 3, y + 4, 0), (x, y - 4, 2.8), (x, y + 4, 2.8)], [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5)], tn) for x, y in ((62, 90), (70, 96), (-64, 80))]
    kam((1.4, -3, 1.7), (0, 70, 2.8), 28); print('SURE', ciz(K + 's3_0', spp=64), flush=True); bak(s.camera, (1.0, -.4, 1.7), (0, 70, 3.0)); print('SURE', ciz(K + 's3_1', spp=64), flush=True); json.dump(dict(uc=[[-15, 34], [21, 40], [-21, 66], [27, 74], [-28, 100], [33, 110]]), open(K + 'uc.json', 'w'))
if 'yangin' in A:  # yanan uçaklar, önden geçen cip silüetleri
    ayisi(300, 36, .30); col(True); J = ju52(True); J.location = (-10, 29, 2.1); J.rotation_euler = (.10, .09, -2.2); koy(J, (18, 40, 2.3), 2.4, 1, .09, -.07); koy(J, (-31, 62, 2.6), -.7, 1, .085); koy(J, (6, 84, 2.7), .6, 1, .085); isik((-8, 30, 5), 9000, (1, .42, .12), 2.4); isik((18, 45, 5), 9000, (1, .42, .12), 2.4); isik((-30, 60, 5), 9000, (1, .42, .12), 2.4); isik((6, 82, 5), 7000, (1, .42, .12), 2.4)
    kam((-3.2, -4, 1.15), (1.5, 50, 5.0), 30); print('SURE', ciz(K + 's4_0', spp=72), flush=True); bak(s.camera, (-1.8, -3.4, 1.15), (2.2, 50, 5.2)); print('SURE', ciz(K + 's4_1', spp=72), flush=True)
