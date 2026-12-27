"""Berlin, Nisan 1945: yanmış apartmanlar, moloz dolu cadde, U-Bahn girişi, çinili istasyon ve su basan tünel"""
from asker import *
from yapi_v import *
A = sys.argv[1:]; s = temiz(); K = W + '/kare/v8_'; r = np.random.default_rng(8); SIYAH = mal('karanlik', (.008, .008, .009), .9)
siv = [malt('bs1', 'worn_plaster_wall', .32, (.50, .47, .42), .8, kutu=True), malt('bs2', 'red_brick_plaster_patch_02', .32, (.55, .50, .45), .8, kutu=True), malt('bs3', 'plaster_grey_04', .32, (.46, .45, .43), .8, kutu=True)]; cer = mal('cer8', (.26, .24, .21), .75, 0, .6, (.10, .09, .08), 1.5); tug = malt('bt', 'red_brick_03', .33, (.52, .42, .37), .85, kutu=True); mol = malt('bm', 'rubble', .4, (.52, .48, .44), .88); yer8 = malt('by', 'cobblestone_floor_04', .5, (.42, .41, .40), .55, oran=('rubble', .4, .52, .1), islak=.3); demir = mal('demir8', (.05, .055, .05), .6, .6, .6, (.09, .05, .03), 2)
def sokak(n=6, w=17, y0=4, ch=(4, 6), yik=.75, t=3):
    q = np.random.default_rng(t)
    for sg in (-1, 1):
        y = y0
        for i in range(n): L = q.uniform(17, 23); k = q.integers(*ch); b = bina(L, 13, k, siv[(i + (sg > 0)) % 3], q.uniform(yik - .3, yik + .25), t * 10 + i + (sg > 0) * 50, cer, tug, True, ara=2.9, pen=(1.25, 2.3), kh=3.9); b.location = (sg * (w / 2 + 6.5), y + L / 2, 0); b.rotation_euler = (0, 0, sg * math.pi / 2); m = moloz_yig(q.uniform(3, 5), L * .42, q.uniform(1.0, 2.3), mol, tug, 260, t * 9 + i + int(sg), 7); m.location = (sg * (w / 2 - 1.5), y + L / 2, 0); y += L + (q.uniform(0, 5) if q.random() < .3 else 0)
if 'siluet' in A:  # çatı düzeyinden yanan kent
    gok('kloofendal_overcast_puresky', .32, 90, '2k', (1.0, .84, .70)); gunes((30, 7), 2.0, (1, .52, .26), 3); q = np.random.default_rng(2); B = [bina(q.uniform(16, 24), 13, k, siv[i % 3], .95 if i % 4 else .45, i + 3, None, tug, True, ara=2.9, pen=(1.25, 2.3), kh=3.9) for i, k in enumerate((4, 5, 5, 6, 4, 5, 6, 5))]; [setattr(b, 'location', (0, 0, -9999)) for b in B]; arazi('y', -500, 500, -10, 900, lambda x, y: 0 * x, mol, 10, 10)
    for j, y in enumerate(np.arange(46, 640, 26)):
        for x in np.arange(-330, 331, 23.5): koy(B[q.integers(8)], (x + q.normal() * 2, y, 0), q.choice([0, math.pi]), q.uniform(.92, 1.1)) if abs(x + 12) > 9 and abs(x) < 60 + y * .75 else None
    # kilise kulesi ve kubbe
    for x, y, h in ((-70, 270, 62), (96, 340, 70)): kutu((x, y, h / 2), (9, 9, h), siv[2]); [kutu((x + a, y + b, h + 3), (1.2, 1.2, 7), siv[2]) for a in (-3.7, 3.7) for b in (-3.7, 3.7)]; silindir((x, y, h + 11), 4.6, 22, demir, n=8, r2=.2)
    silindir((20, 420, 22), 17, 30, siv[2]); D = [ag('kub', [(20 + 17 * math.cos(e) * math.cos(a), 420 + 17 * math.cos(e) * math.sin(a), 37 + 19 * math.sin(e)) for e in np.linspace(0, 1.45, 7) for a in np.linspace(0, 2 * pi, 20, endpoint=False)], [(j * 20 + i, j * 20 + (i + 1) % 20, (j + 1) * 20 + (i + 1) % 20, (j + 1) * 20 + i) for j in range(6) for i in range(20)], demir)]; w = D[0].modifiers.new('w', 'WIREFRAME'); w.thickness = .7
    kam((4, -8, 27), (-6, 300, 27), 32); print('SURE', ciz(K + 's1_0', spp=56), flush=True); bak(s.camera, (0, 2, 26.2), (-6, 300, 28)); print('SURE', ciz(K + 's1_1', spp=56), flush=True)
if 'kosan' in A:  # caddede koşanlar ve tünelde yürüyenler: ayrı kart dizileri
    gok('kloofendal_overcast_puresky', .5, 90, '2k', (.98, .92, .86)); gunes((12, 14), 1.6, (1, .70, .46), 5); a = Asker('sov', canta=False, ad='kc'); L = [o for o, *_ in a.L] + [a.tf]
    for ad, yn in (('kos', math.pi - .15), ('kosy', math.pi - 1.07)): kart_ciz(K + ad, L, range(24), lambda i: a.uygula(poz('sprint', i / 24, (20, 0), silah='kos'), yon=yn), 0, 2.4, 2.0, 640, 24)
    s.world.node_tree.nodes['Background'].inputs[1].default_value = .012; [setattr(o, 'hide_render', True) for o in s.objects if o.type == 'LIGHT']; isik((.5, 3.2, 1.7), 90, (1, .86, .62), .3); b = Asker('sov', ad='ty'); L = [o for o, *_ in b.L] + [b.tf]
    kart_ciz(K + 'yuru', L, range(32), lambda i: b.uygula(poz('walk', i / 32, (14, 0), (0, 0), 'tasi'), yon=math.pi), 0, 2.0, 2.0, 640, 24)
if 'cadde' in A:  # U-Bahn girişi
    gok('kloofendal_overcast_puresky', .5, 90, '2k', (.98, .92, .86)); gunes((12, 14), 1.6, (1, .70, .46), 5); arazi('y', -30, 30, -12, 170, lambda x, y: .05 * gurultu(x, y, .3, 4), yer8, 300, 500, 1, 1.5); sokak(6, 19, 2, (4, 6), .75, 3); arka = bina(40, 13, 5, siv[1], .9, 77, cer, tug, True, 2.9, (1.25, 2.3), 3.9); arka.location = (0, 150, 0)
    X, Y = 2.6, 9.0  # merdiven ağzı: 3 m geniş, taş korkuluk, tabela
    ts = malt('taskor', 'concrete_wall_008', .5, (.55, .53, .50), .7, kutu=True); [kutu((X + sg * 1.9, Y + 2.4, .5), (.36, 5.6, 1.0), ts) for sg in (-1, 1)]; kutu((X, Y + 5.3, .5), (4.2, .36, 1.0), ts); bpy.ops.object.select_all(action='DESELECT')
    o = [q for q in bpy.context.scene.objects if q.name.startswith('y') and q.type == 'MESH' and len(q.data.vertices) > 50000][0]; v = np.zeros(len(o.data.vertices) * 3, 'f4'); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3); m = (np.abs(v[:, 0] - X) < 1.72) & (v[:, 1] > Y - .3) & (v[:, 1] < Y + 5.1); v[m, 2] = -4; o.data.vertices.foreach_set('co', v.ravel()); o.data.update(); [kutu((X, Y - .2 + i * .32, -.10 - i * .17), (3.5, .33, .17), ts) for i in range(17)]; kutu((X, Y + 5.2, -2.2), (3.6, .2, 4.2), SIYAH)
    for sg in (-1, 1): cubuk((X + sg * 1.9, Y - .3, 0), (X + sg * 1.9, Y - .3, 3.7), .055, demir, 10)
    kutu((X, Y - .3, 3.35), (4.3, .16, .78), mal('tabmavi', (.012, .035, .16), .45, 0, .5, (.05, .04, .03), 3))
    for yy in (-.40, -.20): bpy.ops.object.text_add(location=(X, Y + yy, 3.12), rotation=(math.pi / 2, 0, 0 if yy < -.3 else math.pi)); t = bpy.context.object; t.data.body = 'U-BAHN'; t.data.font = bpy.data.fonts.load(W + '/Oswald.ttf'); t.data.size = .66; t.data.align_x = 'CENTER'; t.data.extrude = .012; t.data.materials.append(mal('yaziak', (.62, .60, .54), .6, 0, .4))
    a = Asker('sov', canta=False, ad='a'); a.uygula(poz('idle', .2, (12, 0), (0, 0), 'nisan', bacak={'L': (70, 80, 6), 'R': (20, 80, 6)}), (X - 2.6, Y + 1.8, -.24), math.pi + .15)
    kam((-1.4, .2, 1.55), (1.6, 30, 3.5), 25); print('SURE', ciz(K + 's2_0', spp=64), flush=True); bak(s.camera, (-.7, 1.8, 1.55), (1.7, 30, 3.4)); print('SURE', ciz(K + 's2_1', spp=64), flush=True)
def istasyon():
    """orta peronlu istasyon: perçinli çelik kolonlar, çinili duvar, kirişli basık tavan; ray çukurunda su"""
    s.world.node_tree.nodes.clear() if 0 else None; cini = malt('cini', 'long_white_tiles', .45, (.55, .56, .46), .35, kutu=True); bet = malt('tb', 'concrete_wall_008', .4, (.42, .41, .38), .8, kutu=True); per = malt('per', 'concrete_floor_worn_001', .5, (.45, .43, .40), .45, islak=.4, kutu=True); yes = mal('yesilc', (.035, .085, .055), .45, .2, .6, (.06, .04, .025), 3); L = 90
    kutu((0, L / 2 - 6, -.5), (7.2, L, 1.0), per, pah=.02); [kutu((sg * 3.5, L / 2 - 6, .012), (.28, L, .03), mal('kenar', (.5, .48, .42), .7, 0, .6)) for sg in (-1, 1)]
    for sg in (-1, 1): kutu((sg * 7.4, L / 2 - 6, 1.2), (.3, L, 5.2), cini, pah=0); kutu((sg * 7.2, L / 2 - 6, 2.62), (.12, L, .14), yes); [kutu((sg * x, L / 2 - 6, -1.02), (.075, L, .15), mal('ray', (.12, .09, .07), .4, .9, .5), pah=.01) for x in (4.75, 6.2)]
    kutu((0, L / 2 - 6, -1.6), (15, L, .6), bet, pah=0); kutu((0, L / 2 - 6, 3.75), (15.2, L, .3), bet, pah=0)
    for i, y in enumerate(np.arange(-3, L - 8, 4.5)):
        kutu((0, y, 3.45), (15, .32, .45), yes, pah=.01)
        for x in ((0,)): kutu((x, y, 1.7), (.10, .42, 3.4), yes, pah=.01); [kutu((x + q, y, 1.7), (.05, .42, 3.4), yes, pah=.01) for q in (-.17, .17)]; [kutu((x, y, z), (.52, .52, .10), yes, pah=.02) for z in (.05, 3.18)]; [kure((x + .20, y + e, z), (.018,) * 3, yes, 8) for z in np.arange(.3, 3.1, .3) for e in (-.14, .14)] if y < 25 else None
    if 1:
        for y, sg in ((9.4, 1), (9.4, -1), (31.8, 1), (31.8, -1)): kutu((sg * 7.2, y, 1.75), (.06, 4.4, .82), mal('tabbeyaz', (.52, .50, .44), .5, 0, .6, (.20, .16, .12), 2)); bpy.ops.object.text_add(location=(sg * 7.16, y, 1.52), rotation=(math.pi / 2, 0, -sg * math.pi / 2)); t = bpy.context.object; t.data.body = 'STADTMITTE'; t.data.font = bpy.data.fonts.load(W + '/Oswald.ttf'); t.data.size = .62; t.data.align_x = 'CENTER'; t.data.materials.append(mal('yazikara', (.02, .02, .022), .5))
    for i, (x, y, a, b, h) in enumerate(((-2.2, 12, 1.4, 1.8, .5), (2.4, 21, 1.3, 2.4, .7), (-5.4, 26, 1.8, 3, 1.4))): m = moloz_yig(a, b, h, bet, tug, 140, i + 30, 3, (.06, .4)); m.location = (x, y, 0 if abs(x) < 4 else -1.2)
    return bet, per
def lamba(x, y, z, g, renk=(1, .74, .42)): cubuk((x, y, 3.5), (x, y, z), .012, demir, 5); kure((x, y, z - .08), (.06, .06, .08), mal('ampul', (1, .8, .5), .3, isi=(1, .74, .42, 60)), 12); silindir((x, y, z + .02), .2, .1, demir, r2=.06, n=20); return isik((x, y, z - .16), g, renk, .06)
if 'peron' in A:
    gok('kloofendal_overcast_puresky', .0, 0); istasyon(); [lamba(x, y, 2.75, g) for x, y, g in ((-1.7, 6, 80), (1.7, 19.5, 150), (-1.7, 37, 120), (1.7, 56, 100))]; D = {'L': (88, 98, 6), 'R': (30, 104, 6)}; S_ = kumasv('bank', (.09, .06, .035)); th = malt('banko', 'wood_planks_dirt', .7, (.42, .30, .2), .6, kutu=True)
    for y in (4.6, 14.6): kutu((1.9, y, .45), (.5, 2.2, .06), th); kutu((2.15, y, .78), (.05, 2.2, .4), th); [kutu((1.9, y + q, .22), (.42, .06, .44), demir) for q in (-.9, .9)]
    serp([ph_model('wooden_crate_01')], 5, (-2.6, -1.4, 3.6, 6.4), None, (.8, 1), 0, tohum=3)
    for i, (x, y, p, yn) in enumerate(((-.75, 4.7, poz('idle', .1, (12, 0), (0, 0), 'nisan'), math.pi + .05), (.75, 9.2, poz('idle', .6, (14, 0), (0, 8), 'nisan', bacak=D), math.pi - .1), (-2.6, 9.8, poz('walk', .3, (14, 0), (0, 10), 'tasi'), math.pi))): a = Asker('sov', canta=i != 1, ad=f's{i}'); a.uygula(p, (x, y, 0 if i != 1 else -.36), yn)
    kam((-2.0, -3.4, 1.5), (.7, 24, 1.55), 24); print('SURE', ciz(K + 's3_0', spp=128), flush=True); bak(s.camera, (-1.75, -2.2, 1.45), (.7, 24, 1.55)); print('SURE', ciz(K + 's3_1', spp=128), flush=True)
if 'tunel' in A:  # çift hatlı dikdörtgen tünel, bel hizasına yakın su; fenerli askerler
    gok('kloofendal_overcast_puresky', .0, 0); bet = malt('tb2', 'concrete_wall_008', .35, (.36, .34, .31), .6, kutu=True, islak=.2); L = 140; kutu((0, L / 2 - 8, -.9), (8, L, .4), bet, pah=0); kutu((0, L / 2 - 8, 3.9), (8, L, .4), bet, pah=0); [kutu((sg * 3.8, L / 2 - 8, 1.5), (.4, L, 5), bet, pah=0) for sg in (-1, 1)]
    for y in np.arange(-4, L - 10, 3.4): cubuk((0, y, -.8), (0, y, 3.7), .13, demir, 10); kutu((0, y, 3.58), (7.4, .26, .3), demir); [kutu((sg * 3.5, y, 1.5), (.22, .3, 4.6), bet) for sg in (-1, 1)]
    kutu((0, L / 2 - 8, 3.42), (.24, L, .26), demir); [cubuk((sg * 3.55, -8, z), (sg * 3.55, 130, z), .035, demir, 6) for sg in (-1, 1) for z in (2.5, 2.65, 2.8)]; [kutu((x, L / 2 - 8, -.58), (.07, L, .14), demir) for x in (-2.6, -1.15, 1.15, 2.6)]
    fen = [(-1.55, 9.5, math.pi + .08, .1), (-2.3, 12.4, math.pi - .1, .6), (1.75, 11.0, math.pi + .02, .35)]; bacak = {'L': (24, 14, 4), 'R': (-12, 12, 4)}
    isik((-1.4, 10.1, 1.15), 2600, (1, .86, .62), .04, 'SPOT', (.4, 34, .6), 36, .5); isik((1.9, 11.6, 1.2), 1600, (1, .86, .62), .04, 'SPOT', (-1.5, 30, 1.6), 32, .5); lamba(-1.8, 44, 3.0, 220); lamba(1.8, 78, 3.0, 420); isik((-1, 27, 2.2), 26, (1, .8, .55), .6)
    kam((-.95, 2.2, .95), (.25, 40, 1.35), 26); print('SURE', ciz(K + 's4_0', spp=128), flush=True); bak(s.camera, (-.85, 3.6, .95), (.25, 40, 1.35)); print('SURE', ciz(K + 's4_1', spp=128), flush=True); pano(K + 'pano4', (-1.6, 8.0, .9), spp=40)
