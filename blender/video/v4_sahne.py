"""Saint-Nazaire, 28 Mart 1942 01.34: Normandie havuzunun güney kapısı, projektörler, bacaları kesilmiş HMS Campbeltown"""
from asker import *
from yapi_v import *
A = sys.argv[1:]; s = temiz(); K = W + '/kare/v4_'; r = np.random.default_rng(5); gok('kloofendal_overcast_puresky', .012, 40, '2k', (.55, .76, 1.12)); AY = (1, .95, .82)
tas = malt('rihtim', 'concrete_wall_008', .22, (.62, .60, .55), .7, kutu=True); koyu = mal('cat_', (.05, .055, .06), .7, 0, .5); cel = mal('kapicel', (.12, .11, .10), .55, .4, .7, (.10, .05, .03), .7); tug = malt('depotug', 'red_brick_03', .3, (.6, .5, .45), .8, kutu=True)
def vinc(x, y, a=0, h=26):
    L = []
    for sx in (-1, 1):
        for sy in (-1, 1): L.append(cubuk((sx * 3.5, sy * 3.5, 0), (sx * 1.6, sy * 1.6, h * .7), .28, koyu, 6))
    for k in range(6): z = k * h * .7 / 6; w = 3.5 - 1.9 * k / 6; L += [cubuk((-w, -w, z), (w, -w, z + 3), .10, koyu, 4), cubuk((w, w, z), (-w, w, z + 3), .10, koyu, 4), cubuk((-w, w, z), (-w, -w, z + 3), .10, koyu, 4), cubuk((w, -w, z), (w, w, z + 3), .10, koyu, 4)]
    L.append(kutu((0, 1, h * .74), (4, 7, 3.6), koyu)); J = [np.array([0, -2, h * .74]), np.array([0, -24, h * 1.25])]
    for sx in (-.9, .9): L += [cubuk(J[0] + [sx, 0, 0], J[1], .16, koyu, 5), cubuk(J[0] + [sx, 0, 2.6], J[1], .12, koyu, 5)]
    L += [cubuk(J[0] + (J[1] - J[0]) * t + [-.9 * (1 - t), 0, 0], J[0] + (J[1] - J[0]) * (t + .08) + [.9 * (1 - t), 0, 2.6 * (1 - t)], .08, koyu, 4) for t in np.linspace(0, .9, 12)]; L.append(cubuk(J[1], J[1] - [0, 0, h * .7], .05, koyu, 4)); o = birlestir(L, 'vinc'); o.location = (x, y, 4.2); o.rotation_euler = (0, 0, a); return o
def liman(Y=260):
    """güney kapısı (genişlik 52 m) + rıhtımlar, pompa binası, sarma dairesi, depolar, denizaltı sığınağı"""
    kutu((-226, Y + 60, -2), (400, 122, 12), tas, pah=.2); kutu((226, Y + 60, -2), (400, 122, 12), tas, pah=.2); kutu((0, Y + 6, -.5), (53, 10, 9.6), cel, pah=.1); [kutu((x, Y + .8, -.5), (.35, .6, 9), cel) for x in np.arange(-25, 26, 2.5)]; [kutu((0, Y + .7, z), (52, .5, .3), cel) for z in (-1, .8, 2.6)]
    for x in np.arange(-26, 27, 2.6): cubuk((x, Y + 1.6, 4.3), (x, Y + 1.6, 5.4), .04, koyu, 4)
    cubuk((-26, Y + 1.6, 5.4), (26, Y + 1.6, 5.4), .03, koyu, 4); K_ = [(-46, Y + 24, 16, 14, 2), (52, Y + 26, 20, 16, 2), (92, Y + 40, 34, 18, 2), (-100, Y + 42, 40, 18, 2), (-165, Y + 48, 44, 20, 3), (160, Y + 50, 60, 20, 3)]; kar = mal('karanlik', (.008, .008, .009), .9)
    for i, (x, y, w, d, k) in enumerate(K_): b = bina(w, d, k, tug, 0, i + 1, None, ara=4, pen=(1.6, 2.2), kh=4.4); b.location = (x, y, 4); kutu((x, y, 4 + k * 2.1), (w - 1, d - 1.4, k * 4.2), kar, pah=0); h = k * 4.4 + .6; o = ag('ct', [(-w / 2 - .4, -d / 2 - .4, h), (w / 2 + .4, -d / 2 - .4, h), (w / 2 + .4, d / 2 + .4, h), (-w / 2 - .4, d / 2 + .4, h), (-w / 2 - .4, 0, h + 4), (w / 2 + .4, 0, h + 4)], [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)], koyu); o.location = (x, y, 4)
    kutu((-290, Y + 80, 9), (130, 90, 18), tas); [vinc(x, y, a) for x, y, a in ((-66, Y + 14, .5), (74, Y + 12, -.6), (130, Y + 16, .3), (-128, Y + 18, -.2))]; [silindir((x, y, 20), 1.6, 36, tug, r2=1.1) for x, y in ((116, Y + 74), (-190, Y + 78))]
    for x, y in ((-34, Y + 8), (36, Y + 9)): silindir((x, y, 5.4), 2.6, 2.4, tas); cubuk((x, y, 6.8), (x, y - 3, 8.2), .07, koyu, 6)
def karsi():
    """halicin karşı kıyısı ve limanın iki yanı: alçak, karanlık silüet"""
    kk = mal('kiyi', (.010, .012, .014), .95); g_ = lambda x, k: 9 + 7 * float(gurultu(np.array(x * 1.), np.array(k * 9.), .012, 4)) + 3 * float(gurultu(np.array(x * 1.), np.array(k * 5.), .08, 3))
    for k, (a, b) in enumerate((((-2600, -1500), (2600, -1700)), ((-2600, 900), (-420, 470)), ((420, 470), (2600, 900)))):
        X = np.linspace(0, 1, 260); V = []
        for t in X: q = np.array(a) + (np.array(b) - a) * t; V += [(q[0], q[1], -4), (q[0], q[1], max(2, g_(q[0], k + 1)))]
        ag('ky', V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(259)], kk)
def liman_isigi():
    isik((30, 120, 120), 900000, (.40, .58, 1), 40); [isik(p, g, (1, .42, .12), 1.5) for p, g in (((-118, 292, 14), 26000), ((116, 288, 12), 16000), ((-205, 285, 18), 30000), ((20, 330, 16), 22000))]
def pr(p, h, g=60000, aci=4.5): return isik(p, g * 18, AY, .8, 'SPOT', h, aci, .25)
karsi()
if 'uzak' in A or 'gemi' in A or 'kapi' in A: liman(); liman_isigi()
if 'uzak' in A:  # halicin ağzından liman ışıkları; gemi ve botlar kart
    G = muhrip(); G.rotation_euler = (0, 0, 0)
    kam((16, -330, 3.2), (-4, 260, 14), 34); G.location = (-9999, 0, 0); print('SURE', ciz(K + 's1_0', spp=40), flush=True); bak(s.camera, (12, -312, 3.0), (-4, 260, 14)); print('SURE', ciz(K + 's1_1', spp=40), flush=True); pano(K + 'pano1', (0, -200, 3), spp=16); L_ = isik((60, 260, 60), 400000, (.6, .75, 1), 20); G.location = (0, 0, 0); kart_ciz(K + 'gemi_a', [G], [0], None, 0, 24, 26, 1200, 48, 300, 1, (0, 0, -2)); m = motorbot(); kart_ciz(K + 'bot', [m], [0], None, .06, 9, 8, 700, 48, 100, 1.5, (0, 0, -.6))
if 'gemi' in A or 'pruva' in A:
    G = muhrip(); bpy.context.view_layer.update(); P = [np.array(G.matrix_world @ Vector(c)) for c in G.bound_box]; print('GEMI', np.min(P, 0), np.max(P, 0), flush=True); G.rotation_euler = (0, 0, 0)
if 'gemi' in A:  # iki kıyıdan projektör: gemi yandan
    pr((-150, 190, 12), (0, 6, 5), 60000, 7); pr((170, 200, 12), (0, -10, 6), 30000, 8); kam((46, -58, 3.0), (-2, 10, 6.5), 27); print('SURE', ciz(K + 's2_0', spp=72), flush=True); bak(s.camera, (43, -50, 2.8), (-2, 14, 6.8)); print('SURE', ciz(K + 's2_1', spp=72), flush=True); pano(K + 'pano2', (30, -30, 2), spp=20)
if 'pruva' in A:  # pruvaya karşı: gemi üstümüze geliyor
    pr((-90, 150, 9), (0, 40, 5), 26000, 13); pr((120, 160, 9), (0, 30, 6), 12000, 12); isik((0, -90, 60), 260000, (.45, .6, 1), 12); y1 = max(p[1] for p in P); kam((9.5, y1 + 46, 2.6), (-1.0, y1 - 20, 7.0), 40); print('SURE', ciz(K + 's3_0', 1920, 1080, 72), flush=True); bak(s.camera, (7.0, y1 + 24, 2.5), (-1.0, y1 - 20, 7.6)); print('SURE', ciz(K + 's3_1', 1920, 1080, 72), flush=True); pano(K + 'pano3', (4, y1 + 20, 2), spp=20)
if 'kapi' in A:  # çarpma anı: rıhtımdan, gemi kapıya binmiş
    G = muhrip(); bpy.context.view_layer.update(); y1 = max((G.matrix_world @ Vector(c))[1] for c in G.bound_box); G.location = (3, 263 - y1, .4); G.rotation_euler = (.012, 0, 0); pr((-140, 262, 14), (3, 225, 6), 34000, 12); pr((150, 262, 14), (3, 215, 7), 16000, 12); L = [isik((-40, 262, 9), 5000, (1, .8, .55), .4)]
    for i, (x, y, yn) in enumerate(((-33, 256.6, 1.7), (-36.5, 258.4, 1.4))): pass
    kam((-35, 247.5, 7.3), (4, 246, 6.8), 27); print('SURE', ciz(K + 's4_0', spp=72), flush=True); bak(s.camera, (-32.6, 246.8, 7.0), (4, 246, 6.9)); print('SURE', ciz(K + 's4_1', spp=72), flush=True); pano(K + 'pano4', (-22, 240, 2), spp=20)
    for o in list(bpy.context.scene.objects):
        if o.type == 'LIGHT': o.hide_render = True
    s.world.node_tree.nodes['Background'].inputs[1].default_value = 0; isik((3, 257, 6.5), 60000, (1, .55, .22), 1.2); bak(s.camera, (-35, 247.5, 7.3), (4, 246, 6.8)); ciz(K + 's4_isik', spp=64)
