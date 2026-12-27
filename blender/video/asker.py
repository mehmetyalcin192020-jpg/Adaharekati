"""Videolar için yeni asker figürleri: MakeHuman (CC0) gövdesi üzerine kumaş hacmi, teçhizat, miğfer; Quaternius (CC0) hareketleri.
Oyundaki asker modelleri kullanılmaz."""
from vk import *
import base64, pickle
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Ro
sys.path.insert(1, os.path.dirname(__file__) + '/../asker')
_c = os.environ.get('CALISMA'); os.environ['CALISMA'] = os.path.dirname(W); import govde as GV
if _c: os.environ['CALISMA'] = _c
IX, PAR, NAMES = GV.IX, GV.PAR, GV.NAMES
E_ = 'expression/units/caucasian/'; M = 'macrodetails/'
GV.TIP['vid'] = {M + 'caucasian-male-young': 1., M + 'universal-male-young-averagemuscle-averageweight': .8, M + 'universal-male-young-averagemuscle-minweight': .2, 'head/head-oval': .4, 'head/head-age-incr': .4, 'head/head-fat-decr': .5}
_J = json.load(open(os.path.dirname(__file__) + '/../../public/assets/models/hareketler.json')); KL = {}
for n, c in _J['clips'].items(): KL[n] = (c['T'], (np.frombuffer(base64.b64decode(c['q']), 'i2').reshape(c['n'], 21, 4) / 32767.), np.frombuffer(base64.b64decode(c['h']), 'i2').reshape(c['n'], 3) / 1e4)
KB = [_J['bones'].index(b) for b in NAMES]
Y2Z = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.]])
def cer(f, n): f = f / np.linalg.norm(f); n = n - f * (n @ f); n = n / np.linalg.norm(n); return np.stack([f, n, np.cross(f, n)], 1)
_G = None
def temel():
    """dinlenme duruşunda gövde + kumaş hacmi (önbellekli)"""
    global _G
    if _G: return _G
    yol = f'{W}/asker_temel.pkl'
    if os.path.exists(yol): _G = pickle.load(open(yol, 'rb')); return _G
    g = GV.govde('vid'); P, Wt, H, T = g['P'], g['W'], g['H'], g['T']; q = np.array([f for f, k in zip(g['F'], g['G']) if k == 'body']); gz = np.array([f for f, k in zip(g['F'], g['G']) if 'eye' in k and 'lash' not in k]) if any('eye' in k for k in g['G']) else None
    BT = np.r_[q[:, [0, 1, 2]], q[:, [0, 2, 3]]]; n = np.zeros_like(P); fn = np.cross(P[BT[:, 1]] - P[BT[:, 0]], P[BT[:, 2]] - P[BT[:, 0]])
    for k in range(3): np.add.at(n, BT[:, k], fn)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); y0 = g['y0']; h = lambda b: H[IX[b]]; w = lambda *b: Wt[:, [IX[x] for x in b]].sum(1)
    kol = w('uaL', 'faL', 'uaR', 'faR'); el = w('handL', 'handR'); bac = w('thL', 'thR', 'shL', 'shR'); ayak = w('ftL', 'ftR', 'toeL', 'toeR'); bas = w('head', 'neck'); y = P[:, 1]; bel = h('hips')[1] + .06
    of = np.full(len(P), .022); of = np.where(y < bel, .026, of); ds = np.minimum(np.linalg.norm(P - h('shL'), axis=1), np.linalg.norm(P - h('shR'), axis=1)); of += bac * .012; of += np.where((y > bel - .17) & (y < bel + .12) & (kol < .3), .014, 0); of += kol * .006
    dz = np.clip((h('shL')[1] - y - .06) / .2, 0, 1) * (bac > .5); of -= dz * .012  # dolak/tozluk altı
    sec = (el < .5) & (bas < .55) & (ayak < .55); C = P + n * of[:, None]; tut = sec[q].all(1); m = ag('k', C, q[tut].tolist()); o = m
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    r = o.modifiers.new('s', 'SOLIDIFY'); r.thickness = -.02; r.offset = 1
    r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = .0075; r = o.modifiers.new('sm', 'SMOOTH'); r.factor = .5; r.iterations = 4
    for k in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=k.name)
    me = o.data; V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); N = np.empty(len(V) * 3); me.vertex_normals.foreach_get('vector', N); N = N.reshape(-1, 3); Fk = np.array([list(p.vertices) for p in me.polygons if len(p.vertices) == 4])
    kd = cKDTree(P[np.unique(q)]); d, i = kd.query(V, k=6); ii = np.unique(q)[i]; ww = 1 / (d + .004); Wk = (Wt[ii] * ww[..., None]).sum(1); Wk /= Wk.sum(1, keepdims=True)
    # kırışıklar: uzuv boyunca sıkışan, eklemlerde yoğunlaşan dalgalar
    B = np.argmax(Wk, 1); K = np.zeros(len(V))
    for b in NAMES:
        s = B == IX[b]
        if not s.any(): continue
        a = T[IX[b]] - H[IX[b]]; a /= np.linalg.norm(a); u = (V[s] - H[IX[b]]) @ a; L = np.linalg.norm(T[IX[b]] - H[IX[b]]); r = V[s] - H[IX[b]] - u[:, None] * a; an = np.arctan2(r[:, 2], r[:, 0]) if abs(a[1]) > .5 else np.arctan2(r[:, 2], r[:, 1])
        t = gurultu(np.cos(an) * 1.3 + u * 3, u * (17 if b[:2] in ('ua', 'fa', 'th', 'sh') else 11) + np.sin(an) * 1.6, 1, 3, IX[b]); K[s] = (1 - np.abs(t) * 2.2) * (.6 + .8 * (np.exp(-(u / .1) ** 2) + np.exp(-((u - L) / .12) ** 2)))
    V = V + N * (K * .0058)[:, None]; bpy.data.objects.remove(o)
    ys = V[:, 1]; bk = Wk[:, [IX[x] for x in ('thL', 'thR', 'shL', 'shR', 'ftL', 'ftR', 'toeL', 'toeR')]].sum(1); parca_ = np.where(bk < .3, 0, 1); etek = bel - .16; parca_ = np.where(ys > etek + .012 * np.sin(V[:, 0] * 60), 0, 1); diz = h('shL')[1] - .13; parca_ = np.where(ys < diz, 2, parca_)
    e = (N * np.where((ys < etek + .02) & (ys > etek - .006), .008, 0)[:, None]); V = V + e; V = V + N * np.where((ys < diz + .02) & (ys > diz - .01), .007, 0)[:, None]
    # ten: baş + eller; ayaklar: bot
    def al(sel, of=0): m = sel[q].any(1); F = q[m]; i, inv = np.unique(F, return_inverse=True); return P[i] + n[i] * of, inv.reshape(-1, 4), Wt[i]
    L_ = []; o = None
    for k in 'LR':  # postal: topuk, tarak ve burun hacimleri + konç
        A, B, C_ = h('ft' + k), h('toe' + k), T[IX['toe' + k]]; ta = y0 - .004; dr = np.array([C_[0] - A[0], 0, C_[2] - A[2]]); dr /= np.linalg.norm(dr); an_ = math.atan2(dr[0], dr[2])
        for c, r in (((A - dr * .035) * [1, 0, 1] + [0, ta + .035, 0], (.036, .040, .045)), ((A + dr * .03) * [1, 0, 1] + [0, ta + .045, 0], (.036, .052, .06)), (B * [1, 0, 1] + [0, ta + .034, 0], (.048, .040, .07)), ((B + dr * .055) * [1, 0, 1] + [0, ta + .031, 0], (.044, .036, .050)), (A + [0, .03, -.012], (.045, .09, .055)), (A + [0, .13, -.02], (.050, .10, .058)), ((A + B) / 2 * [1, 0, 1] + [0, ta + .042, 0], (.041, .05, .075))):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12); e = bpy.context.object; v = np.array([q.co[:] for q in e.data.vertices]); v = v * r @ rot(0, math.degrees(an_), 0).T + c; e.data.vertices.foreach_set('co', v.ravel()); L_.append(e)
    o = birlestir(L_, 'b'); r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = .008; r = o.modifiers.new('s', 'SMOOTH'); r.factor = .5; r.iterations = 8
    for k in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=k.name)
    v = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3); v[:, 1] = np.maximum(v[:, 1], y0 - .006); f_ = [list(p.vertices) for p in o.data.polygons]; u_ = np.unique(q); bt = (v, f_, Wt[u_][cKDTree(P[u_]).query(v)[1]]); bpy.data.objects.remove(o); gz_ = None
    if gz is not None and gz.shape[1] == 4: i, inv = np.unique(gz, return_inverse=True); gz_ = (P[i], inv.reshape(-1, 4), Wt[i])
    _G = dict(kum=(V, Fk, Wk, parca_), ten=al((bas > .3) | (el > .35)), bot=bt, goz=gz_, H=H, T=T, pal=g['pal'], y0=y0, bel=bel); pickle.dump(_G, open(yol, 'wb')); return _G
def klip(ad, faz):
    T, q, h = KL[ad]; f = (faz % 1) * (len(q) - 1); a = int(f); b = min(a + 1, len(q) - 1); t = f - a; Q = q[a] * (1 - t) + q[b] * t; return Ro.from_quat(Q[KB]).as_matrix(), h[a] * (1 - t) + h[b] * t
def rot(x=0, y=0, z=0): return Ro.from_euler('YXZ', [y, x, z], degrees=True).as_matrix()
def iki(A, hd, L1, L2, kutup):
    d = hd - A; D = np.linalg.norm(d); D2 = min(max(D, abs(L1 - L2) + .01), L1 + L2 - .004); d = d / D; a = (L1 ** 2 + D2 ** 2 - L2 ** 2) / (2 * D2); hh = math.sqrt(max(L1 ** 2 - a * a, 0)); k = kutup - d * (kutup @ d); k /= np.linalg.norm(k); return A + d * a + k * hh, A + d * D2
def poz(klp='idle', faz=0, govde=(0, 0), bas=(0, 0), silah='tasi', comel=0, don=0, bacak=None):
    """Kemik dönüşleri + kalça konumu + silah çerçevesi. y yukarı, +z ön. silah: tasi, nisan, omuz, yok, tut (çift el önde), as (paraşüt)"""
    G = temel(); H, T = G['H'], G['T']; R, hs = klip(klp, faz); R = R.copy(); X = np.zeros((21, 3)); GB = rot(*govde)
    for b in NAMES[1:5] + [x + k for k in 'LR' for x in ('clav', 'ua', 'fa', 'hand')]: R[IX[b]] = GB @ R[IX[b]]
    R[IX['head']] = rot(*bas) @ GB.T @ R[IX['head']]
    if klp == 'idle' and govde == (0, 0) and silah == 'nisan': pass
    hip = H[IX['hips']] + hs
    if bacak:  # {'L': (uyluk°, baldır°, açma°), ...}: öne kaldırma ve diz bükme
        for k, (u, d, ac) in bacak.items():
            s = 1 if k == 'L' else -1; A = rot(-u, 0, 0) @ rot(0, 0, s * ac); R[IX['th' + k]] = A; Bd = rot(d - u, 0, 0) @ rot(0, 0, s * ac * .6); R[IX['sh' + k]] = Bd; R[IX['ft' + k]] = rot(0, 0, 0) if u > 5 or d > 5 else R[IX['ft' + k]]; R[IX['toe' + k]] = R[IX['ft' + k]]
    X[0] = hip
    for b in NAMES[1:]: p = IX[PAR[b]]; X[IX[b]] = X[p] + R[p] @ (H[IX[b]] - H[p])
    chest = X[IX['chest']]; C = R[IX['chest']]; S = None
    HP = {'tasi': ((-.05, .02, .30), (.42, -.30, .30)), 'nisan': ((-.10, .20, .30), (.02, .02, 1)), 'tut': ((-.10, -.02, .30), (.30, .25, .9)), 'kos': ((-.12, -.08, .26), (.55, .30, .45)), 'havada': ((-.17, .50, .05), (1, .0, .1))}
    if silah in HP:
        (kx, ky, kz), y = HP[silah]; kab = chest + C @ np.array([kx, ky, kz]); y = C @ np.array(y, float); y /= np.linalg.norm(y); up = np.array([0, 1, 0.]); S = np.eye(4); S[:3, :3] = cer(y, up); S[:3, 3] = kab; eller = {'R': (kab - y * .02 - np.array([0, .03, 0]), y * .35 + S[:3, 1] * -.0 + np.array([.25, 0, 0]), S[:3, 1]), 'L': (kab + y * .36 - S[:3, 1] * .035, y * .6 - np.array([.6, 0, 0]), S[:3, 1])}
    elif silah == 'as': eller = {k: (chest + np.array([s * .2, .62, .04]), np.array([0, 1, 0.]), np.array([0, 0, -1.])) for k, s in (('L', 1), ('R', -1))}
    elif silah == 'direksiyon': eller = {k: (chest + C @ np.array([s * .17, .02, .42]), np.array([-s * .3, .4, .8]), np.array([0, .5, -.8])) for k, s in (('L', 1), ('R', -1))}
    elif silah == 'kabza': eller = {k: (chest + C @ np.array([s * .07, .10, .42]), np.array([0, .3, 1.]), np.array([-s, 0, .1])) for k, s in (('L', 1), ('R', -1))}
    else: eller = {}
    for k, (hd, f, ust) in eller.items():
        s = 1 if k == 'L' else -1; A = X[IX['ua' + k]]; L1 = np.linalg.norm(T[IX['ua' + k]] - H[IX['ua' + k]]); L2 = np.linalg.norm(T[IX['fa' + k]] - H[IX['fa' + k]]); f = f / np.linalg.norm(f); kut = C @ np.array([s * .8, -1, -.35]) if silah != 'as' else np.array([s, -.5, .2]); E, Q = iki(A, hd - f * .085, L1, L2, kut)
        for b, a_, b_ in (('ua', A, E), ('fa', E, Q)):
            r0 = T[IX[b + k]] - H[IX[b + k]]; n0 = np.array([0, 0, 1.]); n1 = np.cross(np.cross(E - A, Q - E), E - A); n1 = n1 if np.linalg.norm(n1) > 1e-4 else C @ n0; R[IX[b + k]] = cer(b_ - a_, n1) @ cer(r0, n0).T
        f0, p0 = G['pal'][k]; av = ust if k == 'L' else -np.cross(f, ust); av = av if abs(av @ f) < .95 else np.array([0, 0, 1.]); R[IX['hand' + k]] = cer(f, av) @ cer(f0, p0).T; X[IX['fa' + k]] = E; X[IX['hand' + k]] = Q
    alt = min((X[IX['toe' + k]] + R[IX['toe' + k]] @ np.array([0, G['y0'] - H[IX['toe' + k]][1], .05]))[1] for k in 'LR'); alt = min(alt, min((X[IX['ft' + k]] + R[IX['ft' + k]] @ np.array([0, G['y0'] - H[IX['ft' + k]][1], -.05]))[1] for k in 'LR'))
    return dict(R=R, X=X, S=S, alt=alt)
def deri(V, Wt, p):
    H = temel()['H']; A = np.einsum('bij,vj->vbi', p['R'], V) + (p['X'] - np.einsum('bij,bj->bi', p['R'], H))[None]; o = np.einsum('vb,vbi->vi', Wt, A); o[:, 1] -= p['alt']; return o @ Y2Z.T
# ---------------------------------------------------------------- teçhizat: dinlenme duruşunda, tek kemiğe bağlı (y yukarı)
def _lat(prof, n=48, f=None):
    """profil [(r,y)] döndürülür; f(açı,y)->(r çarpanı, dy)"""
    V = []; A = np.linspace(0, 2 * np.pi, n, endpoint=False)
    for r, y in prof:
        for a in A: k, dy = f(a, y) if f else (1, 0); V.append((r * k * math.sin(a), y + dy, r * k * math.cos(a) * 1.18))
    m = len(prof); F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)]; return np.array(V), F
def miger(tur):
    D = [(.0, .125), (.03, .124), (.06, .116), (.085, .102), (.104, .08), (.114, .055), (.118, .03)]
    if tur == 'abd': return _lat(D + [(.119, .005), (.121, -.012), (.128, -.020), (.129, -.023), (.121, -.018), (.112, .0), (.10, .06)], f=lambda a, y: (1 + (.07 * max(math.cos(a), 0) ** 3 if y < -.01 else 0), -.006 * math.cos(2 * a) if y < 0 else 0))
    if tur == 'ing': return _lat([(r, y * .8 + .02) for r, y in D] + [(.121, .022), (.140, .012), (.158, .004), (.162, .0), (.158, .001), (.12, .016), (.11, .05)])
    if tur == 'para': return _lat(D + [(.120, .0), (.121, -.025), (.120, -.034), (.112, -.03), (.10, .04)])
    if tur == 'sov': return _lat(D + [(.121, .005), (.126, -.015), (.136, -.030), (.137, -.033), (.120, -.02), (.10, .05)])
    if tur == 'alm': return _lat(D + [(.120, .005), (.124, -.018), (.135, -.045), (.138, -.048), (.124, -.03), (.108, .03)], f=lambda a, y: (1 + (.10 * max(-math.cos(a), 0) + .06 * abs(math.sin(a)) if y < -.02 else 0), (.030 * max(math.cos(a), 0) ** 2 if y < -.02 else 0)))
    if tur == 'jap': return _lat([(r, y * 1.05) for r, y in D] + [(.121, .0), (.128, -.02), (.136, -.032), (.12, -.02), (.10, .05)])
    if tur == 'sapka': return _lat([(0, .10), (.05, .10), (.095, .085), (.108, .05), (.112, .0), (.114, -.01), (.10, .0)])
    if tur == 'kefiye': return _lat([(0, .128), (.05, .125), (.09, .108), (.115, .075), (.124, .03), (.128, -.02), (.130, -.07), (.140, -.12), (.155, -.17), (.12, -.15), (.115, -.05)], f=lambda a, y: ((1 + .03 * math.sin(a * 7 + y * 40)) * (1 - (.75 if y < .0 else 0) * max(math.cos(a), 0) ** 1.5), 0))
def tkutu(p, b, ry=0):
    x, y, z = (q / 2 for q in b); V = []; F = []
    for s, k in ((1, 1), ):
        g = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; c = .18
        for h in (-1, -.8, .8, 1): q = 1 - (c if abs(h) == 1 else 0); V += [(i * x * q, h * y, j * z * q) for i, j in g]
        F += [(a * 4 + i, a * 4 + (i + 1) % 4, a * 4 + 4 + (i + 1) % 4, a * 4 + 4 + i) for a in range(3) for i in range(4)] + [(3, 2, 1, 0), (12, 13, 14, 15)]
    return np.array(V) @ rot(0, ry, 0).T + np.array(p), F
def halka(y, rx, rz, h, zc=0, t=.006, n=40, egik=0):
    A = np.linspace(0, 2 * np.pi, n, endpoint=False); V = []; prof = [(0, -h / 2), (t, -h / 2 + .002), (t, h / 2 - .002), (0, h / 2)]
    for r, d in prof: V += [((rx + r) * math.sin(a), y + d + egik * math.sin(a), zc + (rz + r) * math.cos(a)) for a in A]
    return np.array(V), [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(3) for i in range(n)]
KIYAFET = {  # ceket, pantolon, bot/tozluk, teçhizat, miğfer türü, miğfer rengi
    'abd': ((.115, .115, .065), (.105, .080, .045), (.12, .10, .06), (.17, .155, .09), 'abd', (.045, .052, .030)),
    'ing': ((.115, .085, .045), (.115, .085, .045), (.13, .115, .07), (.16, .145, .085), 'ing', (.055, .055, .032)),
    'hint': ((.075, .085, .045), (.075, .085, .045), (.11, .10, .06), (.12, .115, .065), 'ing', (.05, .055, .032)),
    'para': ((.12, .11, .055), (.115, .085, .045), (.13, .115, .07), (.16, .145, .085), 'para', (.05, .055, .03)),
    'kis': ((.08, .075, .05), (.09, .072, .045), (.035, .025, .02), (.15, .14, .085), 'abd', (.05, .055, .035)),
    'sov': ((.135, .105, .06), (.13, .10, .055), (.02, .016, .014), (.10, .07, .04), 'sov', (.045, .055, .035)),
    'alm': ((.055, .062, .052), (.05, .054, .05), (.016, .014, .013), (.018, .015, .013), 'alm', (.045, .05, .045)),
    'sas': ((.24, .19, .115), (.25, .20, .125), (.15, .12, .08), (.20, .17, .11), 'kefiye', (.42, .37, .28)),
    'jap': ((.14, .115, .06), (.14, .115, .06), (.13, .11, .06), (.05, .03, .02), 'jap', (.09, .085, .045))}
def kumas(ad, renk, k=1):
    m = mal(ad, renk, .92, 0, .45, tuple(x * .45 for x in renk), 7, None, 1, 0, .2)
    if 'dk' not in m.node_tree.nodes:
        n = m.node_tree.nodes; l = m.node_tree.links; c = n.new('ShaderNodeTexCoord'); t = n.new('ShaderNodeTexNoise'); t.name = 'dk'; t.inputs['Scale'].default_value = 38; t.inputs['Detail'].default_value = 6; b = n.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .5; b.inputs['Distance'].default_value = .006; l.new(c.outputs['Object'], t.inputs[0]); l.new(t.outputs[0], b.inputs['Height']); l.new(b.outputs[0], n['Principled BSDF'].inputs['Normal'])
        n['Principled BSDF'].inputs['Sheen Weight'].default_value = .25; n['Principled BSDF'].inputs['Sheen Roughness'].default_value = .5
    return m
def tenmal():
    """ten + kısa kesilmiş saç: saç çizgisi 'sac' özniteliğinden, tel tel düzensiz"""
    if 'ten' in bpy.data.materials: return bpy.data.materials['ten']
    m = mal('ten', (.42, .235, .155), .55, 0, .5, (.20, .10, .06), 9, kab=.1); n = m.node_tree.nodes; l = m.node_tree.links; p = n['Principled BSDF']; a = n.new('ShaderNodeAttribute'); a.attribute_name = 'sac'; c = n.new('ShaderNodeTexCoord')
    w = n.new('ShaderNodeMapping'); w.inputs['Scale'].default_value = (520, 520, 70); g = n.new('ShaderNodeTexNoise'); g.inputs['Detail'].default_value = 3; l.new(c.outputs['Object'], w.inputs[0]); l.new(w.outputs[0], g.inputs['Vector'])
    k = n.new('ShaderNodeMath'); k.operation = 'MULTIPLY_ADD'; k.inputs[1].default_value = .016; k.inputs[2].default_value = -.008; l.new(g.outputs[0], k.inputs[0]); t = n.new('ShaderNodeMath'); l.new(a.outputs['Fac'], t.inputs[0]); l.new(k.outputs[0], t.inputs[1])
    r = n.new('ShaderNodeMapRange'); r.inputs[1].default_value = -.004; r.inputs[2].default_value = .008; l.new(t.outputs[0], r.inputs[0]); h = n.new('ShaderNodeMix'); h.data_type = 'RGBA'; h.inputs[6].default_value = (.040, .025, .016, 1); h.inputs[7].default_value = (.018, .011, .008, 1); l.new(g.outputs[0], h.inputs[0])
    x = n.new('ShaderNodeMix'); x.data_type = 'RGBA'; l.new(r.outputs[0], x.inputs[0]); l.new(p.inputs['Base Color'].links[0].from_socket, x.inputs[6]); l.new(h.outputs[2], x.inputs[7]); l.new(x.outputs[2], p.inputs['Base Color']); return m
class Asker:
    """tur: KIYAFET anahtarı; canta/tufek seçimlik. poz(...) çağrısının sonucu .uygula ile işlenir"""
    def __init__(s, tur='abd', tufek=True, canta=True, ad=None, miger_=None):
        G = temel(); K = KIYAFET[tur]; H = G['H']; s.L = []; ad = ad or tur; M0 = [kumas(f'{tur}_c', K[0]), kumas(f'{tur}_p', K[1]), kumas(f'{tur}_t', K[2])]
        def ek(V, F, Wt, m, yum=True, idx=None):
            V = np.asarray(V, float); o = ag('as', V, F, None, yum)
            for x in (m if isinstance(m, list) else [m]): o.data.materials.append(x)
            if idx is not None: o.data.polygons.foreach_set('material_index', idx)
            s.L.append((o, V, Wt)); return o
        def bir(b, n): w = np.zeros((n, 21)); w[:, IX[b]] = 1; return w
        V, F, Wt, pr = G['kum']; ek(V, F, Wt, M0, True, pr[F[:, 0]].astype('i4'))
        ten = tenmal(); V, F, Wt = G['ten']; q = np.asarray(V) - H[IX['head']]; x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]
        sac = np.minimum(np.minimum(y - .012 + .35 * np.clip(z + .02, 0, 1), .012 - z), np.maximum(.070 - x, np.minimum(-.045 - z, .11 - x)))  # saç sınırına işaretli uzaklık: çizgi yüzlere değil dokuya göre kesilir
        o = ek(V, F, Wt, ten); o.data.attributes.new('sac', 'FLOAT', 'POINT').data.foreach_set('value', sac.astype('f4'))
        V, F, Wt = G['bot']; ek(V, F, Wt, mal('bot', (.045, .028, .018), .55, 0, .7, (.10, .085, .06), 12))
        kay = kumas(f'{tur}_k', K[3]); by = G['bel']; x = KIYAFET[tur]; ek(*halka(by + .005, .168, .128, .05, .012), bir('hips', 160), kay)
        for sx in (-1, 1):  # omuz askıları
            c = []; n = 14; ch = H[IX['chest']]; ust = H[IX['neck']][1] - .055
            for i in range(n):
                t = i / (n - 1); a = t * math.pi; zz = .012 + .150 * math.cos(a) * (1 if a < math.pi / 2 else 1.02); yy = by + (ust + .045 - by) * math.sin(a) ** .55; xx = sx * (.075 + .035 * math.sin(a)); c.append((xx, yy, zz))
            V = []; [V.extend([(p[0] - .02, p[1], p[2]), (p[0] + .02, p[1], p[2])]) for p in c]; o = ek(V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)], bir('chest', 2 * n), kay); m = o.modifiers.new('k', 'SOLIDIFY'); m.thickness = .006
        for a in ((-50, -28, 28, 50) if tur not in ('sov',) else (-35, 35)):
            r = math.radians(a); ek(*tkutu((.182 * math.sin(r), by - .01, .012 + .150 * math.cos(r)), (.075, .085, .04), a), bir('hips', 16), kay, False)
        if canta:
            sk = H[IX['chest']]; V, F = tkutu((0, sk[1] + .03, -.205), (.27, .36, .13)); o = ek(V, F, bir('chest', 16), kay, False); ek(*tkutu((0, sk[1] + .225, -.20), (.36, .085, .10)), bir('chest', 16), kumas('battaniye', (.10, .085, .055)), False); ek(*tkutu((.16, by - .10, -.07), (.09, .17, .09), 60), bir('hips', 16), kay, False)
        for o, *_ in s.L[5:]:
            if not o.modifiers and len(o.data.vertices) == 16: m = o.modifiers.new('p', 'BEVEL'); m.width = .012; m.segments = 3
        V, F = miger(miger_ or K[4]); V = V * .99 + H[IX['head']] + np.array([0, .098, .020]); ek(V, F, bir('head', len(V)), kumas(f'{tur}_m', K[5]) if K[4] == 'kefiye' else mal(f'{tur}_m', K[5], .62, 0, .6, tuple(q * 1.7 for q in K[5]), 14, kab=.12))
        s.tf = None
        if tufek:
            a = bpy.data.objects.get('bolt_action_rifle_7_62') or ph_model('bolt_action_rifle_7_62'); s.tf = koy(a, (0, 0, -999)); v = np.array([c[:] for c in a.bound_box]); s.tb = (v.min(0), v.max(0))
        s.kok = np.eye(4)
    def uygula(s, p, yer=(0, 0, 0), yon=0, olc=1):
        """yon: 0 = -Y'ye bakar; saat yönünün tersine radyan"""
        c, q = math.cos(yon), math.sin(yon); Rz = np.array([[c, -q, 0], [q, c, 0], [0, 0, 1]]) * olc; t = np.array(yer, float); s.p = p
        for o, V, Wt in s.L: v = deri(V, Wt, p) @ Rz.T + t; o.data.vertices.foreach_set('co', v.astype('f4').ravel()); o.data.update()
        if s.tf:
            if p['S'] is None: s.tf.location = (0, 0, -999)
            else:
                S = p['S'].copy(); S[1, 3] -= p['alt']; m = np.eye(4); m[:3, :3] = Rz @ Y2Z @ S[:3, :3] @ TUFEK[:3, :3]; m[:3, 3] = Rz @ Y2Z @ (S[:3, 3] + S[:3, :3] @ TUFEK[:3, 3]) + t; s.tf.matrix_world = Matrix(m.tolist())
        return s
    def don(s, gizle=True):
        for o, *_ in s.L: o.hide_render = gizle
        if s.tf: s.tf.hide_render = gizle
    def birles(s, ad):
        """durağan sahne için tek nesne"""
        return birlestir([o for o, *_ in s.L] + ([s.tf] if s.tf and s.p['S'] is not None else []), ad)
TUFEK = np.array([[1, 0, 0, .12], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]])
