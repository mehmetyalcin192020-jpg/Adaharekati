"""Dört palmiye: yaprak izli gövde, kesik yaprak dipleri, damarlı yapraklar, hindistan cevizleri. python palmiye.py
Köşe renginin saydamlık kanalı rüzgârda salınma payını taşır (x 2). Eksenler oyununki (y yukarı)."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np, gltf
from mathutils import Vector as V, noise
from mathutils.bvhtree import BVHTree
gltf.OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../public/assets/models/'); PI = math.pi
class Ag:
    def __init__(s): s.P, s.N, s.U, s.C, s.S, s.T = [], [], [], [], [], []
    def v(s, p, n, u, c, w): s.P.append(tuple(p)); s.N.append(tuple(n)); s.U.append(u); s.C.append(c); s.S.append(w); return len(s.P) - 1
    def izgara(s, G): # G[i][j] köşe no
        for a, b in zip(G, G[1:]):
            for j in range(len(a) - 1): s.T += [(a[j], b[j], a[j + 1]), (a[j + 1], b[j], b[j + 1])]
def palmiye(seed):
    r = random.Random(seed); rr = r.uniform; h, lean, kink = rr(5.4, 7.8), rr(.3, 1.5), rr(-.35, .35); at = lambda t: V((lean * t * t + kink * math.sin(t * PI) * .6, h * t, kink * .5 * math.sin(t * PI * 1.3))); top = at(1); G, L, D = Ag(), Ag(), Ag(); C = 10
    # gövde: her halka eski bir yaprağın izi; altta genişler
    n = 17; rows = [(-.25 / h, 1.16, .5)] + [q for i in range(n) for q in (((i + .04) / n, 1.0, .74), ((i + .72) / n, 1.10, 1.06))] + [(1, .95, .7)]; K = []
    for t, k, c in rows:
        q = max(0, t); o = at(q); o.y = h * t; R = (.15 - .045 * q + .15 * math.exp(-q * 16) + .03 * math.exp(-(1 - q) * 14)) * (1 + (k - 1) * (1 - .3 * q)); row = []
        for i in range(C + 1): a = i / C * 2 * PI; e = noise.noise(V((math.cos(a) * 2 + seed, math.sin(a) * 2, t * h * 1.7))) * .13; x, z = math.cos(a), math.sin(a); row.append(G.v((o.x + x * R * (1 + e), o.y + e * .12, o.z + z * R * (1 + e)), (x, .25 if k > 1.05 else -.2, z), (i / C, t * h / 1.25), [c * (.8 + .25 * q) * (1 + e)] * 3, q * q * .22))
        K.append(row)
    # izgara sarımı dışa bakar
    G.izgara([x[::-1] for x in K][::-1] if 0 else K)
    for i in range(13): # kesik yaprak dipleri
        a = i * 2.39996; t = 1 - .05 - .012 * i; o = at(t); d = V((math.cos(a), 0, math.sin(a))); s = d.cross(V((0, 1, 0))); b = o + d * .10; e = b + d * rr(.1, .17) + V((0, rr(.14, .24), 0)); c = [.62, .46, .28]; w = .07
        q = [G.v(b + s * w * u + V((0, y, 0)) + d * z, (d + V((0, .3, 0))).normalized(), (.1 + .2 * (u + 1), y), c, .2) for u, y, z in ((-1, 0, 0), (1, 0, 0), (0, -.03, .035))] + [G.v(e + s * w * .45 * u + d * z, (d + V((0, .6, 0))).normalized(), (.1 + .2 * (u + 1), .3), [.8, .62, .4], .22) for u, z in ((-1, 0), (1, 0), (0, .03))]
        G.T += [(q[0], q[2], q[3]), (q[2], q[5], q[3]), (q[2], q[1], q[5]), (q[1], q[4], q[5]), (q[1], q[0], q[4]), (q[0], q[3], q[4]), (q[3], q[5], q[4])]
    for i in range(7): # hindistan cevizleri
        a = i * .9 + rr(-.2, .2); R = rr(.11, .14); o = V((top.x + math.cos(a) * .25, h - rr(.14, .3), top.z + math.sin(a) * .25)); c = [.42, .62, .22] if r.random() < .5 else [.62, .42, .22]; g = []
        for y in range(6): b = y / 5 * PI; g.append([G.v(o + V((math.sin(b) * math.cos(k / 7 * 2 * PI) * R * (1 + .06 * math.cos(k / 7 * 6 * PI)), math.cos(b) * R * 1.22, math.sin(b) * math.sin(k / 7 * 2 * PI) * R)), (math.sin(b) * math.cos(k / 7 * 2 * PI), math.cos(b), math.sin(b) * math.sin(k / 7 * 2 * PI)), (k / 14, b / 6), [v * (.75 + .3 * math.cos(b)) for v in c], .22) for k in range(8)])
        G.izgara(g[::-1])
    def yaprak(M, az, el, ln, w, droop, shade, kuru):
        x, y, e = .05, 0, el; K = 9; st = ln / K; ca, sa = math.cos(az), math.sin(az); tw = rr(-.35, .35); rows, cen = [], []; yana = rr(-.22, .22)
        for k in range(K + 1):
            t = k / K; ce, se = math.cos(e), math.sin(e); v = .34 - .14 * t; row = []; off = yana * t * t * ln * .35
            for q in (-1, 0, 1):
                wd = q * w * .5; dy = -abs(q) * w * v * (.5 + t) * .9; roll = tw * t * wd; lx, ly = x - se * dy, y + ce * dy + roll; W = wd + off; nx, ny = -se * .7, ce * .8 + .55; g = shade * (.55 + .5 * min(1, t * 1.8)) * (1.06 if q == 0 else 1)
                row.append(M.v((top.x + lx * ca - W * sa, h + .05 + ly, top.z + lx * sa + W * ca), V((nx * ca - q * .45 * sa, ny, nx * sa + q * .45 * ca)).normalized(), (.5 + q * .5, t), [g] * 3, .22 + 1.6 * t * t))
            rows.append(row); cen.append((V((top.x + x * ca - off * sa, h + .05 + y, top.z + x * sa + off * ca)), .22 + 1.6 * t * t)); x += math.cos(e) * st; y += math.sin(e) * st; e -= droop / K * (.6 + t * 1.1)
        M.izgara(rows); g = []; cl = [.62, .48, .3] if kuru else [.66, .74, .3] # orta damar
        for i in range(0, 9, 2):
            p, s = cen[i]; d = (cen[min(i + 1, 9)][0] - cen[max(0, i - 1)][0]).normalized(); a = d.cross(V((0, 1, 0))).normalized(); b = a.cross(d); R = .034 * (1 - i / 9.5) + .005; g.append([G.v(p + a * math.cos(q) * R * 1.3 + b * (math.sin(q) * R - R * .3), a * math.cos(q) + b * math.sin(q), (.05 * j, i * .1), cl, s) for j, q in enumerate((0, 2.1, 4.2, 6.283))])
        G.izgara([x[::-1] for x in g] if 0 else g)
    for i in range(20): t = i / 19; yaprak(L, i * 2.39996 + rr(-.15, .15), 1.28 - 1.35 * t + rr(-.1, .1), rr(2.7, 3.5) * (.78 + .22 * min(1, t * 3)), rr(1.15, 1.45), rr(1, 1.55) + .35 * t, rr(.85, 1.12) * (.92 + .14 * (1 - t)), False)
    for i in range(7): yaprak(D, i * .95 + rr(-.3, .3), rr(-1.05, -.5), rr(1.7, 2.5), rr(.8, 1), rr(.4, .9), rr(.75, 1), True)
    # sarım denetimi: köşe normaliyle ters düşen üçgeni çevir
    for M in (G, L, D):
        P, N = np.array(M.P), np.array(M.N); T = np.array(M.T); fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); T[(fn * N[T].mean(1)).sum(1) < 0] = T[(fn * N[T].mean(1)).sum(1) < 0][:, ::-1]; M.T = T
    # ortam gölgesi: gövde tam, yapraklar yarı geçirgen
    bg = BVHTree.FromPolygons(G.P, G.T.tolist()); bl = BVHTree.FromPolygons(L.P + D.P, np.concatenate([L.T, D.T + len(L.P)]).tolist()); dirs = [V((math.sqrt(1 - y * y) * math.cos(i * 2.4), y, math.sqrt(1 - y * y) * math.sin(i * 2.4))) for i, y in ((i, 1 - (i + .5) / 40 * 2) for i in range(40))]
    for M, yap in ((G, 0), (L, 1), (D, 1)):
        for i, p in enumerate(M.P):
            nn = V(M.N[i]).normalized(); o = V(p) + nn * .03; acc = tot = 0
            for d in dirs:
                w = d.dot(nn)
                if w < .05: continue
                tot += w; f = 1
                if bg.ray_cast(o, d, 2.5)[0]: f = 0
                else:
                    q = o; 
                    for _ in range(3):
                        z = bl.ray_cast(q, d, 3)
                        if z[0] is None: break
                        f *= .66; q = z[0] + d * .02
                acc += w * f
            k = .42 + .58 * (acc / max(tot, 1e-6)) ** .8; M.C[i] = [min(1, c * k * (1.18 if yap else 1.1)) for c in M.C[i]]
    return G, L, D
bpy.ops.wm.read_factory_settings(use_empty=True); g = gltf.G(); ms = [g.mat(n) for n in ('govde', 'yaprak', 'kuru')]
for i, s in enumerate((3, 11, 27, 58)):
    for M, ad, m in zip(palmiye(s), ('govde', 'yaprak', 'kuru'), ms): g.node(f'{ad}{i}', [g.prim(np.array(M.P), np.array(M.N), np.array(M.U), M.T, m, C=np.concatenate([np.array(M.C), np.array(M.S)[:, None] / 2], 1))]); print(ad, i, len(M.T))
g.save('palmiye')
