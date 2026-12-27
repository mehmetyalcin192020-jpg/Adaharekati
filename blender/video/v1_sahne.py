"""Anzio, kış 1944: kurutulmuş bataklık ovası, çamurlu siperler, yıkık çiftlik evi (podere), uzakta Alban Tepeleri"""
from asker import *
from yapi_v import *
A = sys.argv[1:]; s = temiz(); K = W + '/kare/v1_'; gece = 'top' in A or 'aksam' in A
gok('overcast_soil_puresky', .16 if gece else .5, 40, '2k', (.62, .78, 1.15) if gece else (.86, .93, 1.02))
camur = malt('camurv', 'brown_mud_03', .30, (.86, .68, .50), .72, islak=.42, yer=.10); duvar = malt('toprakduvar', 'excavated_soil_wall', .45, (.62, .54, .46), .62, kutu=True, yer=.06)
mx = lambda y: 2.6 * np.sin(y * .11) + 1.1 * np.sin(y * .29 + 1)
CK = [(q[0], q[1], q[2]) for q in np.random.default_rng(6).uniform([-70, -4, 1.4], [70, 150, 4.2], (90, 3)) if abs(q[0] - mx(q[1])) > q[2] + 2.4]
def f(x, y):
    d = np.abs(x - mx(y)); z = .16 * gurultu(x, y, .12, 5) + .09 * gurultu(x, y, .9, 4, 3) + .03 * gurultu(x, y, 4, 3, 8); z = z + .55 * np.exp(-((d - 1.75) / .62) ** 2) * (1 + .35 * gurultu(x, y, .5, 3, 5)); z = np.where(d < .95, -1.62 + .04 * gurultu(x, y, .8, 2), z + (np.clip((d - .95) / .28, 0, 1) - 1) * 1.62)
    for a, b, r in CK: q = np.hypot(x - a, y - b) / r; z = z - np.where(q < 1.7, .30 * r * np.exp(-(q * 1.25) ** 4) - .12 * r * np.exp(-((q - 1.12) / .22) ** 2), 0)
    return z
arazi('ova', -26, 26, -14, 46, f, camur, 1000, 800, 1.7); arazi('ova2', -420, 420, 45.5, 520, lambda x, y: f(x, y) * np.clip(1 - (y - 45) / 60, 0, 1) - .1 + .25 * gurultu(x, y, .02, 4), malt('uzakc', 'aerial_mud_1', .05, (.62, .60, .48), .6, oran=('withered_grass', .1, .5, .03)), 300, 260); [arazi('yan', a, b, -14, 46, lambda x, y: f(x, y) - .05, camur, 200, 260) for a, b in ((-140, -25.8), (25.8, 140))]
T = arazi('tepe', -5200, 5200, 3000, 6500, lambda x, y: -30 + 760 * np.exp(-((x - 700) / 1700) ** 2 - ((y - 5000) / 900) ** 2) * (1 + .3 * gurultu(x, y, .0011, 6)) + 300 * np.exp(-((x + 2900) / 1200) ** 2 - ((y - 5000) / 900) ** 2) * (1 + .35 * gurultu(x, y, .0014, 6, 2)), mal('tepem', (.05, .06, .055), .9, kab=0), 260, 120)
fz = lambda x, y: float(f(np.array(x), np.array(y))); r = np.random.default_rng(3)
# podere: iki katlı, yıkık
siva = malt('sivav', 'red_brick_plaster_patch_02', .35, (.78, .70, .62), .75, kutu=True); tug = malt('tugv', 'broken_brick_wall', .4, (.8, .75, .7), .7, kutu=True)
for x, y, a, y_, t in ((-24, 68, .3, .75, 3), (52, 120, -.4, .9, 5), (-85, 190, .1, .6, 7)): b = bina(13, 9, 2, siva, y_, t, None, tug); b.location = (x, y, -.4); b.rotation_euler[2] = a; m = moloz_yig(9, 6, 1.6, tug, tug, 200, t, 6); m.location = (x + 3, y - 4, -.2)
for i in range(16): t = ciplak_agac(r.uniform(6, 10), None, i, kirik=i % 3 == 0); x, y = r.uniform(-70, 70), r.uniform(28, 160); t.location = (x, y, -.3); t.rotation_euler = (r.normal() * .08, r.normal() * .08, 0)
tel_hatti([(mx(y) + 5.5 + r.normal() * .4, y) for y in np.arange(-6, 44, 2.6)], f, tohum=2); tel_hatti([(mx(y) - 6.5 + r.normal() * .4, y) for y in np.arange(-4, 44, 2.8)], f, tohum=3)
# siper: kazık, tahta, ızgara, kum torbaları
th = malt('tahtav', 'wood_planks_dirt', .5, (.55, .48, .42), .55, kutu=True)
for y in np.arange(-11, 30, 1.5):
    for sg in (-1, 1): x = mx(y) + sg * .97; cubuk((x, y, -1.7), (x + sg * .06, y, .15), .05, th, 8); [kutu((mx(y + .75) + sg * 1.02, y + .75, -1.35 + k * .30), (.035, 1.54, .20), th, rz=math.atan2(-(mx(y + 1.5) - mx(y)), 1.5), pah=.005) for k in range(5)]
for y in np.arange(-11, 28, .24): kutu((mx(y), y, -1.50 + r.normal() * .008), (.95, .15, .035), th, rz=-.35 * math.cos(y * .11) * .8 + r.normal() * .03, pah=.004)
for y in np.arange(-10, 26, 3.0):
    for sg in (-1, 1):
        if r.random() < .75: torba_duvar((mx(y) + sg * 1.32, y, 0), (mx(y + 2.7) + sg * 1.32, y + 2.7, 0), 2, lambda a, b: np.array(.10), int(y * 7 + sg + 99))
serp([ph_model('dry_branches_medium_01')], 26, (-14, 14, -6, 30), f, (.6, 1.3), 0, lambda x, y: abs(x - mx(y)) > 2.5)
def er(tur, y, dx, p, yon, ad, **k): a = Asker(tur, ad=ad, **k); a.uygula(p, (mx(y) + dx, y, -1.47), yon); return a
CM = {'L': (62, 88, 5), 'R': (20, 78, 5)}; OT = {'L': (95, 112, 6), 'R': (88, 102, 8)}
if 'genis' in A:
    er('ing', 4.4, .55, poz('idle', .2, (16, 0), (-14, 0), 'nisan'), math.pi, 'a'); er('ing', 7.4, -.5, poz('idle', .6, (8, 10), (4, 0), 'tasi'), 2.6, 'b')
    kam((mx(-7) + 2.6, -8.6, 1.55), (-1, 60, 1.2), 28); print('SURE', ciz(K + 's1_0', spp=56), flush=True); bak(s.camera, (mx(-7) + 2.0, -6.2, 1.35), (-1.6, 60, 1.4)); print('SURE', ciz(K + 's1_1', spp=56), flush=True)
if 'siper' in A:
    gunes((70, 35), .35, (.85, .92, 1), 25); a = er('ing', 2.0, -.55, poz('idle', .1, (30, 0), (18, 8), 'tut', bacak=OT), 1.5, 'a', canta=False); er('ing', 3.9, .5, poz('idle', .5, (22, 0), (22, 0), 'tut', bacak=OT), -1.4, 'b', canta=False); er('ing', 6.2, -.35, poz('idle', .9, (14, 0), (4, 0), 'tasi', bacak=CM), 2.7, 'c'); er('ing', 9.0, .3, poz('idle', .2, (12, 0), (-10, 0), 'nisan'), 3.3, 'd'); er('ing', 12, -.3, poz('idle', .7, (10, 0), (6, 0), 'tasi'), 3.0, 'e')
    kam((mx(-1.6) + .12, -1.9, -.28), (mx(9), 11, -.62), 26, 4.2, 3.5); print('SURE', ciz(K + 's2_0', spp=80), flush=True); bak(s.camera, (mx(-1) + .05, -1.15, -.34), (mx(9), 11, -.60)); print('SURE', ciz(K + 's2_1', spp=80), flush=True)
if 'top' in A:
    for o in list(bpy.context.scene.objects):
        if o.type == 'MESH' and o.name.startswith(('torba', 'telhat')): o.hide_render = True
    P = arazi('meydan', -30, 30, -60, -14.02, lambda x, y: .10 * gurultu(x, y, .25, 4) - .05 + .5 * np.exp(-((np.hypot(x, (y + 38) * 1.0) - 7.5) / .9) ** 2) * (y > -39), camur, 300, 260); T_ = obus(34); T_.location = (0, -38, 0); T_.rotation_euler = (0, 0, -.55); koy(T_, (17, -30, 0), -.55); koy(T_, (-19, -27, 0), -.55)
    for x, y, a in ((-4.5, -34, .5), (5, -33, -.6)): torba_duvar((x - 1.6, y, 0), (x + 1.6, y + a, 0), 5, lambda a, b: np.array(0.), int(x + 40))
    v = np.array([math.sin(.55), math.cos(.55), 0]); q = lambda a, b: (a * v[0] + b * v[1], -38 + a * v[1] - b * v[0], .0)
    for i, (a, b, p, y_, kw) in enumerate(((-1.8, 1.25, poz('idle', .1, (28, 0), (0, 0), 'as'), 2.2, {}), (-3.9, -1.2, poz('idle', .4, (14, 0), (0, 0), 'tut'), 2.9, {}), (-3.2, 2.3, poz('idle', .7, (4, 0), (0, 0), 'yok'), 2.4, {}), (-5.6, .6, poz('walk', .3, (24, 0), (0, 0), 'tut'), 3.0, {}))): x = Asker('abd', tufek=False, canta=False, ad=f't{i}'); x.uygula(p, q(a, b), y_)
    serp([ph_model('wooden_crate_01')], 7, (-7, -3.2, -44, -39), None, (.9, 1.1), 0, tohum=4); kam((-8.6, -47.5, 1.35), (1.4, -35, 2.5), 30); print('SURE', ciz(K + 's3_0', spp=64), flush=True)
    m = T_.matrix_world; a = math.radians(34); n = Vector((0, 5.9 * math.cos(a), 1.45 + 5.9 * math.sin(a))); bpy.context.view_layer.update(); p = T_.matrix_world @ n; json.dump([list(p), list(T_.matrix_world.to_3x3() @ Vector((0, math.cos(a), math.sin(a))))], open(K + 'namlu.json', 'w')); s.world.node_tree.nodes['Background'].inputs[1].default_value = .0; isik(p, 26000, (1, .60, .28), .5); print('SURE', ciz(K + 's3_isik', spp=64), flush=True)
if 'aksam' in A:
    er('abd', -3.2, .1, poz('idle', .2, (16, 0), (-14, 0), 'nisan'), math.pi, 'a'); er('abd', -1.2, -.35, poz('idle', .6, (18, 0), (-16, 10), 'nisan'), 2.9, 'b'); er('abd', 1.9, .2, poz('idle', .6, (12, 0), (-10, 10), 'tasi'), 3.3, 'c')
    kam((mx(-7.6) + .1, -7.7, .55), (.5, 60, 4.5), 28); print('SURE', ciz(K + 's4_0', spp=64), flush=True); bak(s.camera, (mx(-7.4) + .02, -7.0, .5), (.3, 60, 4.7)); print('SURE', ciz(K + 's4_1', spp=64), flush=True)
