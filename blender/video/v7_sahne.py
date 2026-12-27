"""Ardenler, Aralık 1944: sisli ladin ormanı, derin kar, tomruklu avcı çukurları, uzaktan tank sesleri"""
from asker import *
from yapi_v import *
A = sys.argv[1:]; s = temiz(); K = W + '/kare/v7_'; r = np.random.default_rng(7); gok('snowy_forest_path_01' if 0 else 'kloofendal_overcast_puresky', .75, 30, '2k', (.88, .95, 1.06))
kar = malt('karv', 'snow_02', .35, (.92, .95, 1.0), .75, yer=.05); kor = mal('karust', (.72, .75, .80), .8, 0, .3, (.6, .64, .70), 4, kab=.4)
def f(x, y): iz = np.exp(-((np.abs(x - yl(y)) - 1.05) / .32) ** 2); return .5 * gurultu(x, y, .05, 4) + .10 * gurultu(x, y, .4, 4) - .20 * iz + .05 * iz * gurultu(x, y, 2.2, 3) + .35 * np.clip((np.abs(x - yl(y)) - 2.2) / 2.5, 0, 1) - cukur(x, y)
yl = lambda y: 3.2 * np.sin(y * .045); CK = []
def cukur(x, y): return sum((1.15 * np.exp(-(np.hypot((x - a) / rx, (y - b) / ry)) ** 6) - .28 * np.exp(-((np.hypot((x - a) / rx, (y - b) / ry) - 1.35) / .22) ** 2) for a, b, rx, ry in CK), 0 * x)
g0 = lambda x, y: float(f(np.array(x, float), np.array(y, float)))
def karli(o, ad):
    """yukarı bakan yüzeylere kar: malzemelere normal karışımı"""
    for i, m in enumerate(list(o.data.materials)):
        if not m: continue
        m = m.copy(); o.data.materials[i] = m; n = m.node_tree.nodes; l = m.node_tree.links; out = [q for q in n if q.type == 'OUTPUT_MATERIAL'][0]; eski = out.inputs[0].links[0].from_socket; g = n.new('ShaderNodeNewGeometry'); x = n.new('ShaderNodeSeparateXYZ'); t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 5; e = n.new('ShaderNodeMath'); e.operation = 'MULTIPLY_ADD'; e.inputs[1].default_value = .8; e.inputs[2].default_value = -.35; a = n.new('ShaderNodeMath'); a.operation = 'ADD'; c = n.new('ShaderNodeMapRange'); c.inputs[1].default_value = .30; c.inputs[2].default_value = .55; d = n.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (.78, .81, .86, 1); mx = n.new('ShaderNodeMixShader')
        l.new(g.outputs['Normal'], x.inputs[0]); l.new(t.outputs[0], e.inputs[0]); l.new(x.outputs[2], a.inputs[0]); l.new(e.outputs[0], a.inputs[1]); l.new(a.outputs[0], c.inputs[0]); l.new(c.outputs[0], mx.inputs[0]); l.new(eski, mx.inputs[1]); l.new(d.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], out.inputs[0])
    return o
def orman(n=420, y1=150, bos=4.2, dal=True):
    T = [karli(o, 'a') for o in ph_parcalar('fir_tree_01')] + [karli(o, 'b') for o in ph_parcalar('pine_tree_01')]; P = []; q = np.random.default_rng(17); print([(t.name, t.dimensions[:]) for t in T], flush=True)
    kab = malt('kabukk', 'pine_bark', .8, (.44, .43, .42), .85, kutu=True); G = []
    for k in range(4): # çıplak uzun gövde
        h = 17 + 2 * k; o = [cubuk((0, 0, -.4), (q.normal() * .2, q.normal() * .2, h), .19, kab, 10, .05)] + [cubuk((0, 0, z), (math.cos(a) * L, math.sin(a) * L, z - .12 * L + .1), .022, kab, 4, .006) for z, a, L in zip(q.uniform(1.8, h - 1, 46), q.uniform(0, 6.28, 46), q.uniform(.4, 1.9, 46))]; o = karli(birlestir(o, 'gv'), 'g'); o.location = (0, 0, -9999); G.append(o)
    for _ in range(n * 12):
        if len(P) >= n: break
        y = q.uniform(-6, y1); x = q.uniform(-1, 1) * (13 + y * .62)
        if abs(x - yl(y)) < bos or any((x - a) ** 2 + (y - b) ** 2 < 4.2 for a, b in P) or any(np.hypot(x - a, y - b) < 2.6 for a, b, *_ in CK) or (y < 6 and abs(x) < 3): continue
        P.append((x, y)); k = q.random(); H_ = T[0].dimensions[2] if k < .6 else 1
        if k < .38: koy(T[int(k * 100) % len(T)], (x, y, g0(x, y) - .1), q.uniform(0, 6.28), q.uniform(9, 17) / T[int(k * 100) % len(T)].dimensions[2])
        else: koy(G[int(k * 40) % 4], (x, y, g0(x, y)), q.uniform(0, 6.28), q.uniform(.8, 1.25), q.normal() * .02, q.normal() * .02)
    d = karli(ph_model('dry_branches_medium_01'), 'd'); serp([d], 60, (-18, 18, -2, 50), f, (.6, 1.4), 0, lambda x, y: abs(x - yl(y)) > 2.6, 4, .06); return T, G
def yerk(): arazi('kar', -34, 34, -10, 70, f, kar, 560, 760, 1.5, 1.8); arazi('kar2', -260, 260, 69.5, 420, lambda x, y: f(x, y) * .7, kar, 200, 160); [arazi('kar3', a, b, -10, 70, f, kar, 160, 200) for a, b in ((-140, -33.8), (33.8, 140))]
if 'yol' in A: yerk(); orman(520, 170); kam((yl(-5) + .5, -7, 1.5), (yl(34), 40, 3.0), 28); print('SURE', ciz(K + 's1_0', spp=60), flush=True); bak(s.camera, (yl(-3) + .3, -3.4, 1.6), (yl(34), 40, 3.2)); print('SURE', ciz(K + 's1_1', spp=60), flush=True)
if 'cukur' in A:
    CK.append((0, 3.4, 1.9, 1.15)); yl = lambda y: 60 + 0 * y; yerk(); orman(430, 130); tm = karli(malt and cubuk((0, 0, -999), (1, 0, -999), .1, malt('kabukk', 'pine_bark', .8, (.44, .43, .42), .85, kutu=True), 10), 't')
    for i in range(3): o = cubuk((-2.1 + i * .1, 4.75 + .05 * i, g0(-2, 4.9) + .10 + i * .17), (2.2 - i * .12, 4.72 + .06 * i, g0(2, 4.9) + .10 + i * .17), .10, malt('kabukk', 'pine_bark', .8, (.44, .43, .42), .85, kutu=True), 10); karli(o, 't')
    D = {'L': (86, 98, 6), 'R': (28, 102, 6)}; z = g0(0, 3.4)
    for i, (x, y, p, yn, tur) in enumerate(((-.95, 3.5, poz('idle', .1, (14, 0), (0, 0), 'nisan', bacak=D), math.pi + .10, 'abd'), (.35, 3.3, poz('idle', .6, (20, 0), (-6, 18), 'tut', bacak=D), 2.55, 'kis'), (1.25, 3.6, poz('idle', .3, (14, 0), (2, 6), 'nisan', bacak=D), math.pi - .08, 'abd'))): a = Asker(tur, canta=i == 1, ad=f's{i}'); a.uygula(p, (x, y, z - .02), yn)
    kam((-1.3, -.6, g0(-1.3, -.6) + 1.35), (.5, 14, .75), 28, 4.2, 3.2); print('SURE', ciz(K + 's2_0', spp=72), flush=True); bak(s.camera, (-.9, .1, g0(-.9, .1) + 1.25), (.5, 14, .75)); print('SURE', ciz(K + 's2_1', spp=72), flush=True)
if 'tank' in A:
    yerk(); T, G = orman(460, 150, 4.8); kam((yl(4) - 2.6, 1.5, .75), (yl(30) + .4, 30, 2.6), 34); print('SURE', ciz(K + 's3_0', spp=60), flush=True); bak(s.camera, (yl(4) - 2.3, 2.6, .72), (yl(30) + .4, 30, 2.7)); print('SURE', ciz(K + 's3_1', spp=60), flush=True); json.dump([[float(yl(y)), float(y), g0(yl(y), y)] for y in np.arange(0, 120, 1.)], open(K + 'yol.json', 'w'))
    p = pz4('pgri'); karli(p, 'p'); p.rotation_euler = (0, 0, math.pi + .06); kart_ciz(K + 'pz', [p], [0], None, .05, 4.6, 3.6, 1100, 64, 24, 2, (0, 0, -.1)); p.location = (0, 0, -999); a = Asker('alm', canta=False); L = [o for o, *_ in a.L] + [a.tf]; kart_ciz(K + 'alm', L, range(32), lambda i: a.uygula(poz('walk', i / 32, (12, 0), silah='tasi'), yon=.1), 0, 2.2, 2.0, 420, 18)
if 'son' in A:  # kar altında orman kıyısı, puslu açıklık; karda ilerleyen devriye
    yl = lambda y: 1.5 * np.sin(y * .05); yerk(); orman(300, 60, 5.5); kam((-3.5, -6, 1.7), (3, 60, 5), 30); print('SURE', ciz(K + 's4_0', spp=60), flush=True); bak(s.camera, (-1.9, -4.6, 1.75), (2.6, 60, 5.2)); print('SURE', ciz(K + 's4_1', spp=60), flush=True); json.dump([[float(yl(y)), float(y), g0(yl(y), y)] for y in np.arange(0, 80, 1.)], open(K + 'iz.json', 'w'))
    a = Asker('kis'); L = [o for o, *_ in a.L] + [a.tf]; kart_ciz(K + 'dev', L, range(32), lambda i: a.uygula(poz('walk', i / 32, (12, 0), (0, 0), silah='tasi'), yon=math.pi - .06), 0, 2.2, 2.0, 460, 18)
