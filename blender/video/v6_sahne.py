"""Kasserine Geçidi, Şubat 1943: çıplak kayalık sırtlar arasında ~3 km'lik geçit, tozlu yol, M3 ve Panzer IV"""
from asker import *
from yapi_v import *
A = sys.argv[1:]; s = temiz(); K = W + '/kare/v6_'; r = np.random.default_rng(6)
def hav(g=.6, az=70, yk=15): gok('kloofendal_48d_partly_cloudy_puresky' if 'gecit' in A else 'syferfontein_18d_clear_puresky', g, 40, '2k', (1.0, .97, .93)); gunes((az, yk), 3.2, (1, .92, .82), .7)
kaya = malt('kayav', 'aerial_rocks_02', .006, (.62, .56, .50), .9, oran=('rocky_trail', .010, .52, .004)); top = malt('topv', 'dry_ground_rocks', .22, (.56, .58, .58), .92, oran=('rocky_trail', .16, .56, .05))
def mat_(m):
    """tam mat: alçak güneşte toprak ayna gibi parlamasın"""
    p = m.node_tree.nodes['Principled BSDF']; p.inputs['Specular IOR Level'].default_value = 0
    for l in list(p.inputs['Roughness'].links): m.node_tree.links.remove(l)
    p.inputs['Roughness'].default_value = 1
mat_(kaya); mat_(top)
def dag(x, y):
    """Semmama (sağ) ve Chambi (sol) sırtları"""
    a = 520 * np.exp(-((x - 1500) / 620) ** 2) + 640 * np.exp(-((x + 1650) / 640) ** 2); m = np.clip((y - 700) / 900, 0, 1); n = 1 - np.sqrt(gurultu(x, y, .0016, 4) ** 2 + .02) * 1.5; return a * m * np.clip(.55 + .6 * n, .1, 1.4) * (1 + .10 * gurultu(x, y, .006, 4)) + 34 * gurultu(x, y, .004, 4) * np.clip(a / 200, 0, 1) * m
f = lambda x, y: .30 * gurultu(x, y, .05, 5) + .06 * gurultu(x, y, .6, 3) - .10 * np.exp(-((np.abs(x - yl(y)) - 1.25) / .35) ** 2) + dag(x, y); yl = lambda y: 7 * np.sin(y * .012) + 3 * np.sin(y * .031)
def zemin(nx=520):
    mat_(malt('ortav', 'aerial_rocks_02', .02, (.62, .58, .53), .92))
    arazi('on', -160, 160, -12, 330, f, top, 620, 700, 1.8, 2.2); arazi('orta', -1500, 1500, 325, 1500, lambda x, y: f(x, y) - .3, malt('ortav', 'aerial_rocks_02', .02, (.62, .56, .49), .92), 420, 260); arazi('uzak', -4200, 4200, 1480, 6000, lambda x, y: dag(x, y) - 2 + 300 * np.exp(-((y - 5200) / 600) ** 2) * (1 + .4 * gurultu(x, y, .001, 5)), kaya, 620, 420)
    d = [ph_model('shrub_02')]; k = [ph_model('namaqualand_boulder_02'), ph_model('namaqualand_boulder_05'), ph_model('rock_07')]
    serp(d, 260, (-60, 60, -4, 150), f, (.25, .6), 0, lambda x, y: abs(x - yl(y)) > 4, 2); serp(k, 160, (-50, 50, -2, 120), f, (.15, .7), 0, lambda x, y: abs(x - yl(y)) > 3.4, 3, .08)
if 'gecit' in A:
    hav(.7); zemin(); kam((3.5, -9, 2.6), (30, 1500, 95), 32); print('SURE', ciz(K + 's1_0', spp=56), flush=True); bak(s.camera, (2.6, -5, 4.4), (20, 1500, 90)); print('SURE', ciz(K + 's1_1', spp=56), flush=True); json.dump([[float(yl(y)), float(y), float(f(np.array(yl(y)), np.array(y)))] for y in np.arange(-10, 330, 2.)], open(K + 'yol.json', 'w'))
if 'kol' in A:
    hav(.7, 110, 14); zemin(); kam((yl(20) + 9, 6, 1.7), (yl(90) - 4, 90, 3.2), 50); print('SURE', ciz(K + 's2_0', spp=56), flush=True); bak(s.camera, (yl(20) + 8.2, 7.6, 1.6), (yl(90) - 4, 90, 3.3)); print('SURE', ciz(K + 's2_1', spp=56), flush=True); json.dump([[float(yl(y)), float(y), float(f(np.array(yl(y)), np.array(y)))] for y in np.arange(-10, 330, 2.)], open(K + 'yol.json', 'w'))
if 'kart' in A:
    hav(.7, 110, 14); t = lee()
    for ad, a, px in (('lee_a', .16, 1000), ('lee_b', .10, 700)): t.rotation_euler = (0, 0, math.pi + a); kart_ciz(K + ad, [t], [0], None, 0, 4.6, 3.8, px, 60, 26, 2.2, (0, 0, -.1))
    t.location = (0, 0, -999); p = pz4('kum'); p.rotation_euler = (0, 0, math.pi - .5); kart_ciz(K + 'pz', [p], [0], None, 0, 6.8, 3.6, 900, 60, 40, 1.5, (0, 0, -.1)); p.location = (0, 0, -999); a = Asker('abd', canta=False); L = [o for o, *_ in a.L] + [a.tf]; kart_ciz(K + 'kos', L, range(24), lambda i: a.uygula(poz('sprint', i / 24, (22, 0), (-10, 0), silah='kos'), yon=.5), 0, 2.6, 2.0, 420, 18)
if 'yakin' in A:  # yer seviyesinde: palet kameranın yanından geçiyor (tank ayrı dizi)
    hav(.7, 120, 13); zemin(); kam((-2.2, 0, .42), (1.4, 14, 1.5), 24, 6, 2.8); print('SURE', ciz(K + 's3_0', spp=56), flush=True); L = [o for o in bpy.context.scene.objects if o.type == 'MESH']; t = lee(); P = lambda i: (1.5 + .0 * i, 24 - i * .172, -.05)
    for o in L: o.is_holdout = True if o.name.startswith('on') else o.is_holdout
    s.render.use_persistent_data = True
    for i in range(0, 121, 3): t.location = P(i); t.rotation_euler = (0, 0, math.pi + .05); geri = yalniz([t] + [o for o in L if o.name.startswith('on')]); ciz(K + f's3_t{i:03d}', 1280, 720, 14, True, True); geri()
    print('SURE yakin', flush=True)
if 'mevzi' in A:  # kaya siperinde Amerikan piyadesi, geçitte patlamalar
    hav(.55, 205, 11); zemin(); g0 = lambda x, y: float(f(np.array(x), np.array(y))); k = ph_model('namaqualand_boulder_03'); [koy(k, (x, y, g0(x, y) - .25), a, q) for x, y, a, q in ((-2.3, 3.6, 0, 1.0), (.2, 4.0, 1.3, .9), (2.7, 3.8, 2.6, 1.1), (5.2, 4.8, .7, 1.3), (-5, 4.6, 2, 1.3))]; D = {'L': (88, 98, 6), 'R': (30, 104, 6)}
    for i, (x, y, p, yn) in enumerate(((-1.15, 2.2, poz('idle', .1, (12, 0), (0, 0), 'nisan', bacak=D), math.pi + .05), (1.35, 2.45, poz('idle', .6, (14, 0), (0, 8), 'nisan', bacak=D), math.pi - .1), (3.7, 2.7, poz('idle', .3, (22, 0), (-8, 14), 'tut', bacak=D), 2.7))): a = Asker('abd', canta=i != 0, ad=f's{i}'); a.uygula(p, (x, y, g0(x, y) - .38), yn)
    kam((.2, -2.6, g0(.2, -2.6) + 1.75), (4, 200, -9), 28); print('SURE', ciz(K + 's4_0', spp=60), flush=True); bak(s.camera, (.5, -1.8, g0(.5, -1.8) + 1.7), (4, 200, -9)); print('SURE', ciz(K + 's4_1', spp=60), flush=True)
