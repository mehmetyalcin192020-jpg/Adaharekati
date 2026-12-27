"""Omaha, 6 Haziran 1944: kumsal, engeller, 30-50 m yamaçlar, çakıl seti, çıkarma araçları"""
from asker import *
from araclar import *
A = sys.argv[1:]; s = temiz(); gok('kloofendal_overcast_puresky', .62, 0, '2k', (.80, .90, 1.04)); K = W + '/kare/v0_'
kum = malt('kum', 'coast_sand_rocks_02', .22, (.62, .58, .52), .75, islak=.75); ot = malt('ot', 'aerial_grass_rock', .035, (.62, .64, .5), .55, oran=('coast_sand_rocks_02', .08, .62, .03))
f = lambda x, y: np.where(y < 190, .020 * y - .35, 3.45 + (y - 190) * .02) + .16 * gurultu(x, y, .05, 4) * np.clip(y / 20 + .5, .3, 1) + .10 * np.sin(y * .55 + 2 * gurultu(x, y, .02, 2)) * (y < 185)
def g(x, y):
    v = np.interp(y, [190, 196, 235, 300, 420], [3.2, 5.6, 6.4, 40, 47]); d = np.exp(-((x - 95) / 26) ** 2) * np.clip((y - 230) / 50, 0, 1); return v * (1 - .62 * d) + 6 * gurultu(x, y, .017, 6) * np.clip((y - 225) / 50, 0, 1) + 1.2 * gurultu(x, y, .09, 4) * np.clip((y - 225) / 50, 0, 1)
if 'ufuk' in A:  # sığınağın önü açık yamaç
    g_ = g; g = lambda x, y: np.where((np.asarray(y) < 299) & (np.asarray(y) > 215), np.minimum(g_(x, y), 36.0 - np.clip(293 - np.asarray(y, float), 0, 99) * .46 + .8 * gurultu(x, y, .12, 4)), g_(x, y))
arazi('kumsal', -320, 320, -70, 197, f, kum, 420, 420, 1, 1); arazi('yamac', -900, 900, 189, 480, g, ot, 700, 260)
cak = mal('cakil', (.30, .28, .25), .8, 0, .5); r = np.random.default_rng(2)
celik = mal('celik', (.075, .060, .05), .75, .4, .85, (.17, .075, .03), 6); tahta = malt('tahta', 'bark_willow', 1.2, (.6, .55, .5), .6, kutu=True)
def kirpi(x, y, z, q):
    L = []; b = 1.05
    for a in ((1, 1, 1), (-1, 1, 1), (1, -1, 1)):
        v = Vector(a).normalized() * b; L += [kutu((0, 0, 0), (.16, .02, b * 2), celik), kutu((0, 0, 0), (.02, .16, b * 2), celik)]; e = v.to_track_quat('Z', 'Y').to_euler(); L[-1].rotation_euler = e; L[-2].rotation_euler = e
    o = birlestir(L, 'kirpi'); return o
KR = kirpi(0, 0, 0, 0); KR.location = (0, 0, -999)
for i in range(170): x, y = r.uniform(-260, 260), r.uniform(14, 120); koy(KR, (x, y, float(f(x, y)) + .52), r.uniform(0, 6), r.uniform(.9, 1.15), .1 * r.normal())
def kapi():
    L = [kutu((x, 0, 1.45), (.14, .14, 2.9), celik) for x in np.linspace(-1.4, 1.4, 5)] + [kutu((0, 0, z), (3.0, .14, .14), celik) for z in (.2, 1.4, 2.8)] + [cubuk((x, 0, 2.7), (x, 2.7, .1), .07, celik) for x in (-1.3, 1.3)] + [kutu((x, 1.4, .12), (.16, 3, .14), celik) for x in (-1.3, 1.3)]; return birlestir(L, 'kapi')
KP = kapi(); KP.location = (0, 0, -999)
for i in range(26): x, y = r.uniform(-250, 250), r.uniform(4, 40); koy(KP, (x, y, float(f(x, y)) - .1), math.pi + r.normal() * .2)
def kutuk():
    L = [cubuk((0, 0, 0), (0, 4.6, 2.2), .15, tahta, 14), cubuk((-.5, 3.6, 0), (0, 3.7, 1.75), .11, tahta, 12), cubuk((.5, 3.6, 0), (0, 3.7, 1.75), .11, tahta, 12), silindir((0, 4.55, 2.40), .16, .10, celik, pah=.02)]; return birlestir(L, 'kutuk')
KT = kutuk(); KT.location = (0, 0, -999)
for i in range(60): x, y = r.uniform(-250, 250), r.uniform(8, 60); koy(KT, (x, y, float(f(x, y)) - .1), math.pi + r.normal() * .15)
koy(KR, (-2.6, 5.2, float(f(-2.6, 5.2)) + .55), .4, 1.1); koy(KR, (4.4, 9.5, float(f(4.4, 9.5)) + .55), 1.7, 1.05); koy(KR, (1.2, 17, float(f(1.2, 17)) + .55), 2.3); koy(KP, (9.5, 12, float(f(9.5, 12)) - .1), 3.3); koy(KT, (-7.5, 14, float(f(-7.5, 14)) - .1), 3.0); koy(KR, (-5.8, 11, float(f(-5.8, 11)) + .55), .9)
# yamaçta sığınak
bet = malt('beton', 'concrete_floor_worn_001', .5, (.75, .73, .68), .8, kutu=True)
for x, y, z in ((60, 262, 0), (-120, 258, 0), (150, 262, 0)): z = float(g(x, y)); kutu((x, y, z + 1.0), (9, 7, 3.6), bet, rz=.2); kutu((x, y - 3.52, z + 1.7), (3.0, .1, .7), mal('siyah', (.004, .004, .004), 1))
if 'plaka' in A:
    kam((0, -330, 5.2), (6, 200, 17), 38); print('SURE', ciz(K + 's1_0', spp=48), flush=True); bak(s.camera, (4, -296, 4.6), (10, 200, 17)); print('SURE', ciz(K + 's1_1', spp=48), flush=True); pano(K + 'pano1', (0, -300, 1.0))
if 'kumsal' in A:
    L = lcvp(98, 'PA 26-9'); L.location = (11.5, -1.5, .15); L.rotation_euler = (.03, .02, .08); L2 = koy(L, (-16, 1, .2), -.1, 1, .03, -.02); koy(L, (-46, 3, .2), .12)
    kam((-1.6, -7.5, 1.55), (1.6, 60, 5.2), 30); print('SURE', ciz(K + 's3_0', spp=56), flush=True); bak(s.camera, (.6, -4.4, 1.5), (3.2, 60, 5.0)); print('SURE', ciz(K + 's3_1', spp=56), flush=True); pano(K + 'pano3', (0, -4, .6))
if 'tekne' in A:  # çıkarma aracının içi: rampaya bakan erler
    for o in list(bpy.context.scene.objects):
        if o.type == 'MESH': o.hide_render = True
    L = lcvp(0); L.location = (0, 0, 0); q = np.random.default_rng(8); n = 0
    for j, y in enumerate((-2.35, -1.45, -.55, .35, 1.25, 2.15, 3.0)):
        for x in (-.98, -.32, .34, 1.0):
            if q.random() < .1: continue
            a = Asker('abd', tufek=n % 3 != 0, canta=n % 4 != 1, ad=f'a{n}'); a.uygula(poz('idle', q.random(), (6 + q.uniform(0, 14), q.normal() * 9), (q.uniform(-4, 18), q.normal() * 14), 'tasi', bacak={'L': (18, 30, 3), 'R': (14, 26, 3)}), (x + q.normal() * .05, y + q.normal() * .06, .30), math.pi + q.normal() * .18); n += 1
    kam((.12, -4.15, 2.62), (.05, 4.3, 1.75), 26, 2.6, 4.5); print('SURE', ciz(K + 's2_0', 2112, 1188, 72, saydam=True), flush=True)
if 'ufuk' in A:  # mazgaldan denize bakış
    for o in list(bpy.context.scene.objects):
        if o.type == 'MESH' and o.name.startswith('yamac'): pass
    L = lcvp(98); z0 = float(g(0, 292)); r2 = np.random.default_rng(5); L.location = (20, -4, 0); L.rotation_euler = (0, 0, .1)
    for i in range(16): koy(L, (r2.uniform(-230, 230), r2.uniform(-14, 3), .1), r2.normal() * .15)
    for i in range(20): koy(L, (r2.uniform(-300, 300), r2.uniform(-420, -60), .0), r2.normal() * .1)
    D = muhrip(); D.location = (-260, -1500, 0); D.rotation_euler = (0, 0, 1.4)
    for i in range(16): koy(D, (r2.uniform(-1700, 1700), r2.uniform(-3600, -1500), 0), r2.uniform(1.1, 2.0), r2.uniform(.9, 1.4))
    y0 = 291.; z = 38.2
    for b in ((0, 5.2, 3.0), ): pass
    kutu((0, y0 - 1.0, z + 1.55), (16, 1.6, 2.0), bet); kutu((0, y0 - 1.0, z - 1.65), (16, 1.6, 2.5), bet); kutu((-4.6, y0 - 1, z), (5, 1.6, 4), bet, rz=.25); kutu((4.7, y0 - 1, z), (5, 1.6, 4), bet, rz=-.25); kutu((0, y0 + 4, z), (12, .3, 6), bet)
    M = gmal(); mgl = [kutu((0, 0, 0), (.09, .55, .11), M['celik']), silindir((0, .62, .015), .032, .75, M['celik'], 'y'), silindir((0, 1.02, .015), .018, .18, M['celik'], 'y'), kutu((0, -.42, -.02), (.05, .32, .10), M['ahsap']), kutu((0, .05, .075), (.08, .28, .03), M['celik']), kutu((0, -.12, -.10), (.03, .05, .13), M['ahsap']), cubuk((0, .5, 0), (.2, .55, -.38), .012, M['celik']), cubuk((0, .5, 0), (-.2, .55, -.38), .012, M['celik'])]; o = birlestir(mgl, 'mg'); o.rotation_euler = (-.07, 0, math.pi + .12); o.location = (.55, y0 - .75, z - .02)
    kam((.0, y0 + 1.9, z + .34), (-6, -200, 0), 24); print('SURE', ciz(K + 's4_0', spp=64), flush=True); bak(s.camera, (.12, y0 + 1.55, z + .30), (-6, -200, 0)); print('SURE', ciz(K + 's4_1', spp=64), flush=True); pano(K + 'pano4', (0, -200, 3))
if 'kart' in A:
    a = Asker('abd', canta=True); L = [o for o, *_ in a.L] + [a.tf]; b = Asker('abd', canta=False, ad='abd2'); L2 = [o for o, *_ in b.L] + [b.tf]
    kart_ciz(K + 'kos', L, range(24), lambda i: a.uygula(poz('jog', i / 24, (14, 0), silah='kos'), yon=math.pi + .15), 0, 2.3, 2.1, 300, 16)
    kart_ciz(K + 'yuru', L2, range(32), lambda i: b.uygula(poz('walk', i / 32, (12, 0), silah='havada'), yon=math.pi - .2), 0, 2.3, 2.5, 300, 16)
    l = lcvp(0, 'PA 31-7'); kart_ciz(K + 'arac', [l], [0, 1, 2], lambda i: setattr(l, 'rotation_euler', (-.05, 0, (-.12, .1, .3)[i])), 0, 7, 4.2, 640, 32, 90, 3, (0, 0, -.5))
