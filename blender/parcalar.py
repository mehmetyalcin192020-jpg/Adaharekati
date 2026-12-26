"""Mekân parçaları: engeller, çitler, direkler, makineler, enkaz, pencere ve kapılar. Çalıştırma: python parcalar.py [--resim klasör]
Çıktı: public/assets/story/parca.gltf.json; her parça adıyla bir düğüm. Oyundaki (x, y, z) = Blender'daki (x, z, -y)."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from yapi import *
from mathutils import noise
Q = PI / 2

class Parca(Bina):
    def __init__(s, name, seed=1): super().__init__(name, 0, 0, seed)
    def icte(s, c): return False
    def xcyl(s, c, r, L, mat, tint=(1, 1, 1), **k): s.cyl((c[0] - L / 2, c[1], c[2]), r, L, mat, tint, (0, Q, 0), **k) # x boyunca, ortalı
    def ycyl(s, c, r, L, mat, tint=(1, 1, 1), **k): s.cyl((c[0], c[1] + L / 2, c[2]), r, L, mat, tint, (Q, 0, 0), **k)
    def ag(s, P, mat, tint=(1, 1, 1), kapa=False, uv=None, smooth=True):
        """nokta ızgarası P[i][j] -> yüzey"""
        if isinstance(tint, int): tint = rgb(tint)
        vs = [[s.bm.verts.new(p) for p in r] for r in P]; U = [0]; [U.append(U[-1] + (V(P[i + 1][0]) - V(P[i][0])).length) for i in range(len(P) - 1)]; m = len(P[0]); W = [0]; k = len(P) // 2; [W.append(W[-1] + (V(P[k][j + 1]) - V(P[k][j])).length) for j in range(m - 1)]
        for i in range(len(P) - 1):
            for j in range(m - 1): s.face(None, [(W[a] if not uv else a * uv, U[b]) for a, b in ((j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1))], mat, tint, smooth, [vs[i][j], vs[i][j + 1], vs[i + 1][j + 1], vs[i + 1][j]])
    def torna(s, prof, mat, tint=(1, 1, 1), n=28, c=(0, 0, 0), rot=(0, 0, 0), boz=0, dalga=None, smooth=True):
        """(yarıçap, yükseklik) kesitini döndürür"""
        m = M.Translation(V(c)) @ Euler(rot).to_matrix().to_4x4(); G = []
        for r, z in prof:
            row = []
            for i in range(n + 1): a = i % n / n * 2 * PI; k = r * (1 + (dalga(a) if dalga else 0)); p = V((math.cos(a) * k, math.sin(a) * k, z)); p *= 1 + boz * noise.noise(p * 2.3 + V((s.r.random() * 0, 3, 1))); row.append(m @ p)
            G.append(row)
        s.ag(G, mat, tint, smooth=smooth)
    def boru(s, P, r, mat, tint=(1, 1, 1), n=0):
        """yol boyunca ince boru"""
        n = max(n or 6, 14 if r > .04 else 8 if r > .015 else 5 if r > .008 else 4)
        P = [V(p) for p in P]; G = []; up = V((.13, .21, 1)).normalized()
        for i, p in enumerate(P):
            d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); a = d.cross(up if abs(d.dot(up)) < .93 else V((1, .1, 0))).normalized(); b = d.cross(a); G.append([p + a * math.cos(k / n * 2 * PI) * r + b * math.sin(k / n * 2 * PI) * r for k in range(n + 1)])
        s.ag([list(reversed(g)) for g in G], mat, tint)
    def civata(s, c, r=.018, h=.012, mat='duz', tint=0x8a8a84, rot=(0, 0, 0)): s.cyl(c, r, h, mat, tint, rot, n=6)
    def halka(s, c, R, r, mat, tint, rot=(0, 0, 0), n=16, k=6):
        n, k = (n * 2, k + 4) if r > .015 else (n, k); m = M.Translation(V(c)) @ Euler(rot).to_matrix().to_4x4(); s.ag([[m @ V(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b))) for b in [j / k * 2 * PI for j in range(k + 1)]] for a in [-i / n * 2 * PI for i in range(n + 1)]], mat, tint)

L = []
def parca(f): L.append(f); return f
def yeni(n, k=1): return Parca(n, k)

@parca
def kirpi():
    b = yeni('kirpi', 3); T = 0x86705f
    for k in range(3):
        R = M.Translation((0, 0, .78)) @ M.Rotation(k * 2 * PI / 3, 4, 'Z') @ M.Rotation(.9, 4, 'X'); e = R.to_euler(); at = lambda x, y, z: R @ V((x, y, z)); bx = lambda x, y, z, sz, t=T, **q: b.box(at(x, y, z), sz, 'pas', t, e, **q)
        for g in (-1, 1): bx(0, g * .092, -1.15, (.21, .026, 2.3), bev=.008); bx(0, g * .073, -1.15, (.07, .018, 2.3))
        bx(0, 0, -1.15, (.028, .17, 2.3)); bx(0, .115, -.24, (.27, .022, .48), 0x9a7a60, bev=.006); bx(0, 0, 1.1, (.24, .22, .03), 0x7a5a48)
        for x in (-.09, .09):
            for z in (-.18, -.06, .06, .18): b.civata(at(x, .127, z), .016, .016, 'pas', 0xb09078, (R @ M.Rotation(-Q, 4, 'X')).to_euler())
    return b
@parca
def tel():
    b = yeni('tel', 2); C = 0x6a6054
    for w, (rr, ph, n) in enumerate(((.43, 0, 9), (.40, 1.9, 7))):
        N = n * 11; P = [(-1.6 + i / N * 3.2, math.sin(i / 11 * 2 * PI + ph) * (rr + .05 * math.sin(i * 1.7)), .45 + math.cos(i / 11 * 2 * PI + ph) * (rr + .05 * math.sin(i * 1.7))) for i in range(N + 1)]; b.boru(P, .009, 'duz', C, 3)
        for i in range(1, N, 3):
            p = V(P[i]); d = (V(P[i + 1]) - p).normalized()
            for q in range(2): v = d.orthogonal().normalized(); v.rotate(M.Rotation(b.r.random() * PI, 3, d)); e = v.to_track_quat('Z', 'Y').to_euler(); b.box(p - v * .05, (.008, .008, .1), 'duz', 0x8a8478, e)
    for x in (-1.5, 0, 1.5):
        t = b.r.uniform(-.06, .06); b.box((x, 0, -.12), (.055, .012, 1.28), 'duz', 0x5a4438, (t, 0, 0)); b.box((x - .022, .022, -.12), (.012, .05, 1.28), 'duz', 0x6a5040, (t, 0, 0))
        for z in (.35, .7, 1.02): b.halka((x, 0, z), .035, .008, 'duz', 0x5a4438, (Q, 0, 0), 6, 3)
    for z in (.72, 1.03): b.boru([(-1.6 + i * .32, .01 * math.sin(i * 2), z - .03 * math.sin(i / 10 * 2 * PI) ** 2) for i in range(11)], .006, 'duz', C, 3)
    return b
@parca
def tomruk():
    b = yeni('tomruk', 5); n, m = 12, 9; G = []
    for i in range(m + 1):
        x = -1.8 + 3.6 * i / m; row = []
        for j in range(n + 1): a = j % n / n * 2 * PI; r = (.225 - .012 * i / m) * (1 + .16 * noise.noise(V((x * 1.1, math.cos(a) * 1.3, math.sin(a) * 1.3))) + .05 * math.sin(a * 5 + x)); row.append((x, math.cos(a) * r, math.sin(a) * r))
        G.append(row[::-1])
    b.ag(G, 'tahta', 0xa08468)
    for g, row in ((-1, G[0]), (1, G[-1])):
        c = V((g * 1.79, 0, 0)); ring = [V(p) for p in row[:-1]]
        for k0, k1, t in ((1, .8, 0x9a7a58), (.8, .45, 0xe8c898), (.45, .02, 0xd0a878)):
            for j in range(n):
                q = [c.lerp(ring[j], k0), c.lerp(ring[(j + 1) % n], k0), c.lerp(ring[(j + 1) % n], k1), c.lerp(ring[j], k1)]; q = q if g < 0 else q[::-1]; b.face([p + V((g * (1 - k1) * .012, 0, 0)) for p in q], [(p.y, p.z) for p in q], 'tahta', rgb(t))
    for x, a in ((-.9, .8), (.5, 2.4), (1.2, 4.4)): b.cyl((x, math.cos(a) * .19, math.sin(a) * .19), .045, .1, 'tahta', 0x8a6c50, (Q - a if False else math.atan2(-math.cos(a), math.sin(a)) * 1, 0, 0), n=7, r2=.035)
    return b
def tasparca(b, c, sz, mat, tint, e, boz=.16, bev=.18):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=sz, verts=bm.verts); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(sz) * bev, segments=1, affect='EDGES'); m = M.Translation(V(c)) @ Euler(e).to_matrix().to_4x4()
    o = V((b.r.random() * 9, b.r.random() * 9, 0))
    for v in bm.verts: v.co += V(noise.noise_vector(v.co * (1.1 / max(sz)) * 2 + o)) * boz * min(sz)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.normal_update(); t = mul(rgb(tint), b.r.uniform(.85, 1.12))
    for f in bm.faces: ax = max(range(3), key=lambda i: abs(f.normal[i])); q = [i for i in range(3) if i != ax]; b.face([m @ v.co for v in f.verts], [(v.co[q[0]] + o.x, v.co[q[1]] + o.y) for v in f.verts], mat, t)
    bm.free()
@parca
def moloz():
    b = yeni('moloz', 8); r = b.r
    for i in range(6): tasparca(b, (r.uniform(-.42, .42), r.uniform(-.42, .42), r.uniform(.02, .11)), (r.choice((.24, .15, .2)), .11, .075), 'tugla', 0xd8c8b8, (r.uniform(-.6, .6), r.uniform(-.6, .6), r.uniform(0, 6)), .12, .09)
    for i in range(3): tasparca(b, (r.uniform(-.35, .35), r.uniform(-.35, .35), .05), (r.uniform(.2, .36), r.uniform(.15, .25), r.uniform(.09, .16)), 'tugla', 0xb8b0a8, (r.uniform(-.4, .4), r.uniform(-.4, .4), r.uniform(0, 6)), .35, .2)
    for i in range(7): tasparca(b, (r.uniform(-.55, .55), r.uniform(-.55, .55), .015), (.07, .06, .04), 'tugla', 0xc0b0a0, (0, 0, r.uniform(0, 6)), .3, .2)
    return b
@parca
def kont():
    b = yeni('kont', 4); H = 2.6; Z = 3.0; F, DK = 0xf0f0f0, 0xb8b8b8
    def rib(p0, d, n, L0, z0, z1, tek=.29, der=.042):
        k = max(1, round(L0 / tek)); w = L0 / k; G = [[], []]
        for i in range(k):
            for u, y in ((0, 0), (.22, 0), (.36, der), (.86, der)): G[0].append((i * w + u * w, y)); 
        G = G[0] + [(L0, 0)]; lo = [V(p0) + V(d) * u - V(n) * y for u, y in G]
        for (a, (ua, _)), (c, (uc, _)) in zip(zip(lo, G), zip(lo[1:], G[1:])): b.face([(a.x, a.y, z0), (c.x, c.y, z0), (c.x, c.y, z1), (a.x, a.y, z1)], [(ua, z0), (uc, z0), (uc, z1), (ua, z1)], 'oluklu', (1, 1, 1))
    rib((1.2, -Z + .1, 0), (0, 1, 0), (1, 0, 0), 2 * Z - .2, .17, H - .12); rib((-1.2, Z - .1, 0), (0, -1, 0), (-1, 0, 0), 2 * Z - .2, .17, H - .12); rib((1.12, Z - .02, 0), (-1, 0, 0), (0, 1, 0), 2.24, .17, H - .12) if 0 else None
    rib((-1.12, -Z + .03, 0), (1, 0, 0), (0, -1, 0), 2.24, .17, H - .12)
    for i in range(20): b.box((0, -Z + .2 + i * (2 * Z - .4) / 19, H - .07 + (.018 if i % 2 else 0)), (2.36, (2 * Z - .3) / 19, .03), 'oluklu', 0xe0e0e0)
    b.box((0, 0, .1), (2.36, 2 * Z - .1, .05), 'duz', 0x6a625a)
    for i in range(9): b.box((0, -Z + .5 + i * .625, .02), (2.3, .06, .1), 'duz', 0x58524c)
    for x in (-1, 1):
        b.box((x * 1.2, 0, .02), (.07, 2 * Z - .2, .16), 'duz', F, bev=.012); b.box((x * 1.2, 0, H - .14), (.06, 2 * Z - .2, .1), 'duz', F, bev=.012)
        for y in (-1, 1):
            b.box((x * 1.18, y * (Z - .06), .1), (.13, .12, H - .2), 'duz', F, bev=.015)
            for z in (0, H - .125): b.box((x * 1.165, y * (Z - .08), z), (.18, .19, .125), 'duz', 0xd0d0d0, bev=.02); b.box((x * 1.25, y * (Z - .08), z + .035), (.02, .1, .055), 'duz', 0x101010); b.box((x * 1.165, y * (Z + .01), z + .035), (.1, .02, .055), 'duz', 0x101010)
        b.box((x * .575, Z - .02, .2), (1.1, .045, H - .36), 'oluklu', (1, 1, 1), bev=.012) # kapı kanadı (oyunda -z)
        for z in (.36, .92, 1.5, 2.1): b.box((x * .575, Z + .008, z), (1.0, .03, .09), 'duz', DK, bev=.01); b.cyl((x * 1.12, Z + .03, z - .02), .025, .13, 'duz', 0x9a9a94, n=6)
        for q in (.3, .82):
            b.cyl((x * q, Z + .055, .14), .019, H - .27, 'duz', 0xb0b0aa, n=7); [b.box((x * q, Z + .04, z), (.09, .05, .05), 'duz', 0x8a8a84) for z in (.18, .85, 1.55, 2.36)]; b.box((x * (q + .1), Z + .075, 1.05 + q * .1), (.26, .018, .035), 'duz', 0xb8b8b0, (0, .06 * x, 0))
    for z in (.02, H - .14):
        for y in (-1, 1): b.box((0, y * (Z - .05), z), (2.2, .1, .15), 'duz', F, bev=.012)
    b.box((.62, Z + .012, 1.75), (.42, .008, .26), 'duz', 0xe8e4d8); b.box((-.6, Z + .012, 1.8), (.3, .008, .2), 'duz', 0xd8d4c4)
    return b
@parca
def kont_u():
    """uzaktan görünen konteyner: oluklar kalır, küçük donanım gider"""
    b = yeni('kont_u', 4); Z, H = 3.0, 2.6; F = 0xf0f0f0
    for g in (-1, 1):
        n = 14; w = (2 * Z - .2) / n; P = [(i * w + u * w, d) for i in range(n) for u, d in ((0, 0), (.36, .042))] + [(n * w, 0)]; P = [((g * (1.2 - d)), g * (-Z + .1 + u), u) for u, d in P]
        for a, c in zip(P, P[1:]): b.face([(a[0], a[1], .15), (c[0], c[1], .15), (c[0], c[1], H - .1), (a[0], a[1], H - .1)], [(a[2], 0), (c[2], 0), (c[2], 2.3), (a[2], 2.3)], 'oluklu', (1, 1, 1))
        b.box((0, g * (Z - .03), .15), (2.3, .04, H - .25), 'oluklu')
        for z in (.02, H - .14): b.box((g * 1.2, 0, z), (.07, 2 * Z - .2, .16), 'duz', F)
        for y in (-1, 1): b.box((g * 1.18, y * (Z - .05), 0), (.14, .14, H), 'duz', F)
        for q in (.3, .82): b.box((g * q, Z + .05, .14), (.035, .03, H - .27), 'duz', 0xb0b0aa)
    b.box((0, 0, H - .07), (2.36, 2 * Z - .1, .04), 'oluklu', 0xe0e0e0); return b
@parca
def cit():
    b = yeni('cit', 2); C = 0x8c9493
    b.cyl((-1.5, 0, -.1), .042, 2.62, 'duz', C, n=8); b.torna([(.052, 2.5), (.05, 2.54), (.03, 2.57), (.004, 2.585)], 'duz', C, 8, (-1.5, 0, 0)); b.box((-1.5, 0, -.08), (.3, .3, .12), 'duz', 0x9a958a, bev=.03)
    for z, r in ((2.36, .025), (1.2, .014), (.08, .02)): b.xcyl((0, 0, z), r, 3, 'duz', C, n=6); b.halka((-1.5, 0, z), .05, .012, 'duz', 0x6a7270, (0, 0, 0), 8, 4)
    b.box((-1.5, -.13, 2.5), (.035, .035, .46), 'duz', C, (.62, 0, 0))
    for i in range(3):
        y, z = -.12 - i * .095, 2.6 + i * .125; b.boru([(-1.5 + k * .5, y, z - .03 * math.sin(k / 6 * PI)) for k in range(7)], .006, 'duz', 0x7a7f7c, 3)
        for k in range(9): b.box((-1.35 + k * .33, y, z - .045 - .03 * math.sin((.15 + k * .33) / 3 * PI)), (.007, .007, .07), 'duz', 0x8a8f8c, (.7, .7, k)); b.box((-1.35 + k * .33, y, z - .045 - .03 * math.sin((.15 + k * .33) / 3 * PI)), (.007, .007, .07), 'duz', 0x8a8f8c, (-.7, .7, k))
    return b
@parca
def acit():
    b = yeni('acit', 6); W = 0xa89078
    b.box((-1.4, 0, -.15), (.13, .12, 1.42), 'tahta', W, (0, .02, 0), bev=.014); b.cyl((-1.4, 0, 1.26), .09, .09, 'tahta', W, (0, 0, PI / 4), n=4, r2=.01)
    for z, r, w in ((.42, .012, .15), (.9, -.03, .14)):
        for i, (x0, x1) in enumerate(((-1.5, .1), (.0, 1.5))): b.box(((x0 + x1) / 2, -.085 - .005 * i, z + r * (x0 + x1) / 2 * -1), (x1 - x0, .032, w), 'tahta', (0xb09a80, 0x9a8268)[i], (0, r, 0), bev=.007, grain=0)
        for x in (-1.43, -1.37): b.civata((x, -.1, z + .08), .009, .008, 'duz', 0x4a4038, (Q, 0, 0))
    b.box((.35, -.115, .3), (.12, .025, .95), 'tahta', 0x9a846a, (0, .03, 0), bev=.006, grain=2)
    return b
@parca
def direk():
    b = yeni('direk', 7); n, m = 10, 8; G = []
    for i in range(m + 1): z = -.3 + 8.7 * i / m; r = .165 - .04 * i / m; G.append([(math.cos(j / n * 2 * PI) * r * (1 + .07 * noise.noise(V((j % n, z * .7, 1)))), math.sin(j / n * 2 * PI) * r, z) for j in range(n + 1)])
    b.ag(G, 'tahta', 0x9a8268); b.cyl((0, 0, 8.38), .125, .05, 'duz', 0x5a5a56, n=10, r2=.09)
    for z, w in ((7.63, 2.3), (7.02, 1.5)):
        b.box((0, -.13, z), (w, .11, .15), 'tahta', 0x8a7258, bev=.012, grain=0); [b.box((g * .3, -.17, z - .5), (.045, .014, .66), 'duz', 0x5a5650, (0, g * .62, 0)) for g in (-1, 1)]; b.civata((0, -.19, z + .075), .03, .03, 'duz', 0x6a6660, (Q, 0, 0))
        for x in ((-1, -.4, .4, 1) if w > 2 else (-.62, .62)): b.cyl((x, -.13, z + .15), .014, .09, 'duz', 0x6a6660, n=6); b.torna([(.012, .09), (.055, .1), (.06, .13), (.036, .15), (.05, .17), (.05, .2), (.03, .215), (.034, .25), (.002, .27)], 'duz', 0xd8e0d8 if x != .4 else 0x7a5038, 8, (x, -.13, z + .1))
    b.cyl((.29, .05, 5.4), .21, .72, 'duz', 0x8a908c, n=12); b.cyl((.29, .05, 6.12), .23, .04, 'duz', 0x747a76, n=12); [b.box((.16, .05, z), (.2, .12, .05), 'duz', 0x5a5650) for z in (5.5, 5.95)]; [b.cyl((.29 + x, .05, 6.14), .03, .17, 'duz', 0xb8c0b8, n=6, r2=.02) for x in (-.09, .09)]
    b.boru([(.25, .05, 6.3), (.35, -.02, 6.8), (.5, -.1, 7.3), (.4, -.13, 7.8)], .01, 'duz', 0x1c1a18, 4)
    for i in range(7): b.xcyl(((-1) ** i * .16, 0, 2.6 + i * .42), .011, .2, 'duz', 0x6a6660, n=5)
    b.box((0, -.155, 1.9), (.18, .01, .24), 'duz', 0xd8c050); return b
@parca
def proj():
    b = yeni('proj', 2); C = 0x7d8380
    b.torna([(.12, -.1), (.115, .5), (.095, 4), (.07, 7.5)], 'duz', C, 10); b.box((0, 0, -.05), (.4, .4, .09), 'duz', 0x8a8a84, bev=.015); [b.civata((x * .15, y * .15, .04), .025, .05) for x in (-1, 1) for y in (-1, 1)]; b.box((0, -.13, .75), (.15, .05, .4), 'duz', 0x656b68, bev=.01)
    b.box((0, 0, 7.45), (1.6, .09, .1), 'duz', C, bev=.012); [b.box((g * .4, 0, 7.15), (.05, .05, .62), 'duz', C, (0, g * -.95, 0)) for g in (-1, 1)]
    for x in (-.55, 0, .55): # başlık -y yönüne ve aşağı bakar
        e = (.55, 0, 0); R = M.Translation((x, -.1, 7.45)) @ M.Rotation(.55, 4, 'X'); at = lambda *p: R @ V(p); b.box(at(0, 0, -.18), (.44, .13, .36), 'duz', 0x5c625f, e, bev=.03)
        for z in (-.18, .165): b.box(at(0, -.085, z), (.46, .08, .025), 'duz', 0x4a504d, e)
        for u in (-.215, .215): b.box(at(u, -.085, -.18), (.02, .08, .36), 'duz', 0x4a504d, e)
        for i in range(5): b.box(at(-.14 + i * .07, .1, -.13), (.012, .07, .26), 'duz', 0x4a504d, e)
        b.box((x, 0, 7.5), (.03, .22, .12), 'duz', C)
    for i in range(12): b.xcyl(((-1) ** i * .13, 0, 1.6 + i * .45), .011, .16, 'duz', 0x656b68, n=5)
    return b
@parca
def travers():
    b = yeni('travers', 3); b.box((0, 0, -.03), (2.5, .26, .17), 'tahta', 0xa09080, bev=.018, grain=0)
    for x in (-.72, .72):
        b.box((x, 0, .138), (.3, .2, .018), 'duz', 0x6a5648)
        for u in (-.075, .075): b.box((x + u, (.06 if u > 0 else -.06), .15), (.045, .04, .03), 'duz', 0x7a6454)
    return b
def duy(ad, r, K):
    b = yeni(ad, 1); b.cyl((0, 0, r * .75), r * .55, r * .9, 'duz', 0x2a2826, n=8); b.cyl((0, 0, r * 1.5), .008, .22, 'duz', 0x181614, n=4); b.torna([(r * 2.6, r * .7), (r * 2.4, r * 1.15), (r * .7, r * 1.9), (.01, r * 2)], 'duz', 0x4c5a50, 14); b.torna([(r * .7, r * 1.85), (r * 2.35, r * 1.1), (r * 2.55, r * .7)], 'duz', 0xd8d4c8, 14)
    if K:
        for i in range(6): a = i / 6 * 2 * PI; b.boru([(math.cos(a) * r * 1.5 * k, math.sin(a) * r * 1.5 * k, z * r) for k, z in ((1, .8), (1.05, -.3), (.8, -1.2), (.1, -1.7))], .005, 'duz', 0x6a6a64, 3)
        b.halka((0, 0, -.35 * r), r * 1.56, .005, 'duz', 0x6a6a64, n=10, k=3)
    return b
@parca
def ampul(): return duy('ampul', .06, False)
@parca
def isik(): return duy('isik', .085, True)
@parca
def flor():
    b = yeni('flor', 1); C = 0xc8ccc8; b.ag([[(x, y, z) for x, z in ((-.13, .0), (-.1, .06), (-.05, .1), (.05, .1), (.1, .06), (.13, .0))] for y in (-.82, .82)], 'duz', C, smooth=False); b.ag([[(x, y, z) for x, z in ((.13, 0), (.095, .05), (-.095, .05), (-.13, 0))] for y in (-.82, .82)], 'duz', 0xf0f0e8, smooth=False)
    for y in (-.8, .8): b.box((0, y, -.03), (.24, .03, .12), 'duz', 0xa8aca8, bev=.008); b.cyl((0, y * .7, .1), .008, .35, 'duz', 0x4a4a48, n=4)
    for i in range(7): b.halka((0, -.6 + i * .2, 0), .075, .004, 'duz', 0x8a8e8a, (Q, 0, 0), 8, 3)
    return b
@parca
def pisti(): b = yeni('pisti', 1); b.torna([(.19, -.03), (.19, .03), (.13, .08), (.09, .14), (.085, .17), (.01, .175)], 'duz', 0xc89a30, 12); [b.civata((math.cos(a) * .155, math.sin(a) * .155, .04), .014, .02) for a in (0, Q, PI, 3 * Q)]; [b.boru([(math.cos(a) * .12 * k, math.sin(a) * .12 * k, z) for k, z in ((1, .12), (1, .26), (.6, .33), (0, .35))], .006, 'duz', 0x8a8a84, 3) for a in (.4, 1.97, 3.54, 5.1)]; return b
@parca
def kalas():
    b = yeni('kalas', 9)
    for i in range(11):
        z = -1.7 + i * .34; e = b.r.uniform(-.012, .004); b.box((b.r.uniform(-.008, .008), z, -.035 + b.r.uniform(-.012, .012)), (1 + e, .318, .07), 'tahta', 0xb0a08c, (0, 0, b.r.uniform(-.006, .006)), bev=.012, grain=0, sh=.2)
        for x in (-.46, .46):
            for u in (-.08, .08): b.box((x, z + u, .034), (.006, .02, .008), 'duz', 0x3a342e)
    return b
@parca
def tekne():
    b = yeni('tekne', 3); N = 14; W = 0xe0d8c8
    def kesit(t, a): # a: 0 omurga .. 1 küpeşte
        w = .86 * max(0, 1 - max(0, t * 1.12 - .12) ** 3.2) ** .75 * (.8 + .2 * min(1, t / .25)); top = .72 + .42 * t ** 3; bot = .34 * max(0, t - .6) ** 1.2; return a ** .62 * w, bot + (top - bot) * a ** 2.2, (t - .5) * 5.4
    S = 5
    for g in (-1, 1):
        for k in range(S): # bindirme kaplama
            a0, a1 = k / S, (k + 1) / S + .03; o = .012 * (1 if k else 0); P = []
            for i in range(N + 1): t = i / N; x0, z0, y = kesit(t, a0); x1, z1, _ = kesit(t, min(1, a1)); P.append([(g * (x0 + .02), y, z0 - .004), (g * (x1 + .0), y, z1)])
            Pi = [[(p[0] - g * .022, q, z + .012) for p, q, z in ((r[0], r[0][1], r[0][2]), (r[1], r[1][1], r[1][2]))] for r in P]
            b.ag(P if g < 0 else [r[::-1] for r in P], 'tahta', mul(rgb(W), .92 + .05 * (k % 3))); b.ag([r[::-1] for r in Pi] if g < 0 else Pi, 'tahta', 0xa08c74)
        P = [kesit(i / N, 1) for i in range(N + 1)]; b.boru([(g * (x + .005), y, z + .01) for x, z, y in P], .032, 'tahta', 0x8a5c3c, 6)
        for i in range(2, 13, 2): t = i / N; b.boru([(g * max(0, kesit(t, a)[0] - .035), kesit(t, a)[2], kesit(t, a)[1] + .03) for a in (0, .3, .55, .8, .98)], .018, 'tahta', 0x8a745c, 4)
        b.box((g * .82, .1, .77), (.05, .1, .1), 'duz', 0x5a5650)
    for y, w in ((-.9, 1.55), (.5, 1.5), (1.7, 1.0)): b.box((0, y, .5), (w, .28, .04), 'tahta', 0xb89c78, bev=.008, grain=0)
    K = [kesit(0, k / 6) for k in range(7)]; P = [(-x - .015, z) for x, z, _ in K[::-1]] + [(x + .015, z) for x, z, _ in K[1:]]
    for y, o in ((-2.715, 1), (-2.665, -1)): q = [(x, y, z) for x, z in P][::-o]; b.face(q[::-1] if 0 else q, [(v[2], v[0]) for v in q], 'tahta', mul(rgb(W), .9))
    b.box((0, -2.69, .7), (1.46, .07, .07), 'tahta', 0x8a5c3c, bev=.01, grain=0)
    for x in (-.2, 0, .2): b.box((x, -.4, .06), (.17, 3.6, .02), 'tahta', 0x9a846a, grain=1)
    for g in (-1, 1): b.boru([(g * .45, -2.1, .62), (g * .3, .8, .6)], .02, 'tahta', 0xc8ac84, 6); b.box((g * .28, 1.1, .585), (.13, .62, .02), 'tahta', 0xc8ac84, bev=.006, grain=1)
    b.halka((0, 2.0, .42), .16, .025, 'cuval' if 0 else 'tahta', 0xd8c8a0, n=14); return b
def teker(b, x, z, R, w, C=0x4a4c3c):
    g = 1 if x > 0 else -1; b.halka((x, 0, z), R - .035, .036, 'duz', 0x2a2826, (0, Q, 0), 24, 6); b.halka((x, 0, z), R - .08, .02, 'duz', C, (0, Q, 0), 20, 4); b.xcyl((x, 0, z), .09, w + .1, 'duz', C, n=12); b.xcyl((x + g * .1, 0, z), .05, .1, 'duz', 0x6a6c58, n=8)
    for i in range(12): a = i / 12 * 2 * PI; b.box((x, -math.sin(a) * 0, z), (.03, .042, R - .06), 'duz', C, (a, 0, 0))
@parca
def top():
    b = yeni('top', 4); G, D = 0x6f7658, 0x4e5440; E = lambda y, z: (0, -y, z)
    for x in (-.85, .85): teker(b, x, .55, .55, .1)
    b.xcyl((0, 0, .55), .07, 1.6, 'duz', D, n=8); b.box((0, -.05, .45), (.62, .5, .3), 'duz', G, bev=.03); b.box((0, 0, .72), (.46, .5, .3), 'duz', D, bev=.03)
    e = (Q - .13, 0, 0); R = M.Translation((0, .35, 1.0)) @ M.Rotation(.13, 4, 'X'); at = lambda *p: R @ V(p) # +y namlu yönü
    b.box(at(0, -.45, -.14), (.36, 1.5, .24), 'duz', G, (.13, 0, 0), bev=.03); b.box(at(0, -.95, -.0), (.34, .34, .34), 'duz', D, (.13, 0, 0), bev=.04); b.box(at(.21, -.95, .1), (.1, .06, .22), 'duz', 0x8a8c80, (.13, .5, 0))
    b.torna([(.15, 0), (.15, .7), (.125, .75), (.115, 1.6), (.095, 1.65), (.085, 3.35), (.135, 3.4), (.135, 3.52), (.115, 3.54), (.115, 3.6), (.135, 3.62), (.135, 3.72), (.06, 3.73), (.055, 3.4)], 'duz', G, 14, at(0, -.8, .18), (-Q + .13, 0, 0)); b.cyl(at(0, -.3, -.02), .07, 1.9, 'duz', D, (-Q + .13, 0, 0), n=10); b.cyl(at(0, -.3, .36), .06, 1.35, 'duz', D, (-Q + .13, 0, 0), n=10)
    for g in (-1, 1):
        b.box((g * .66, .5, .5), (.98, .03, 1.0), 'duz', G, (.1, 0, 0), bev=.01); b.box((g * .56, .39, 1.49), (.78, .03, .3), 'duz', G, (.32, 0, 0), bev=.01); b.box((g * .54, .47, .1), (1.08, .025, .42), 'duz', D, (-.08, 0, 0), bev=.01)
        for x in (.26, .66, 1.06):
            for z in (.62, 1.05, 1.45): b.civata((g * x, .5 - (z - .5) * .1 + .015, z), .02, .02, 'duz', D, (-Q, 0, 0))
        a = g * .3; b.box((g * .75, -1.85, .22), (.13, 3.3, .17), 'duz', G, (.1, 0, g * .3), bev=.02); b.box((g * 1.24, -3.45, 0), (.34, .06, .4), 'duz', D, (.35, 0, a)); b.box((g * 1.0, -2.6, .3), (.2, .3, .03), 'duz', D, (.1, 0, a))
        b.box((0, .5, .5), (.36, .03, .34), 'duz', G, (.1, 0, 0)) if g > 0 else b.box((0, .4, 1.36), (.36, .03, .18), 'duz', G, (.1, 0, 0)); b.halka((g * .36, -.35, .95), .13, .014, 'duz', 0x9a9c90, (0, Q, 0), 14, 4); b.xcyl((g * .3, -.35, .95), .016, .16, 'duz', 0x9a9c90, n=5)
    b.box((-.3, -.2, 1.35), (.09, .16, .14), 'duz', 0x34382c, bev=.015); return b
@parca
def sutun():
    b = yeni('sutun', 5); f = lambda a: -.055 * abs(math.sin(a * 8)) ** .7
    b.torna([(.985, 0), (1.0, .03), (.985, .3), (.96, .65), (.93, .97), (.91, 1)], 'tas', 0xe0dcd4, 32, dalga=f, boz=.05, smooth=True); b.torna([(.91, 1), (.02, 1)], 'tas', 0xe0dcd4, 16); return b
@parca
def blokt():
    b = yeni('blokt', 6)
    for z0, h, w in ((0, .3, 1), (.3, .56, .965), (.86, .14, .93)): b.box((0, 0, z0), (w, w, h + .002), 'tas', 0xe4e0d8, bev=.03, sub=0, sh=.05)
    return b
@parca
def blokk():
    b = yeni('blokk', 7); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=5, use_grid_fill=True)
    for v in bm.verts:
        c = v.co; e = sorted(abs(k) * 2 for k in c); d = max(0, e[1] + e[2] - 1.55) * .1 + max(0, e[0] + e[1] + e[2] - 2.3) * .09; n = noise.fractal(c * 3.1 + V((4, 1, 7)), 1, 2, 4); v.co = c * (1 - d + .035 * n); q = c - V((.5, -.5, .5))
        if q.length < .42: v.co -= V((1, -1, 1)).normalized() * (.42 - q.length) * .42 * (1 + n)
    bm.normal_update()
    for f in bm.faces: ax = max(range(3), key=lambda i: abs(f.normal[i])); q = [i for i in range(3) if i != ax]; b.face([v.co + V((0, 0, .5)) for v in f.verts], [(v.co[q[0]], v.co[q[1]]) for v in f.verts], 'tas', (.88, .86, .83), True)
    bm.free(); return b
@parca
def mesale():
    b = yeni('mesale', 2); b.cyl((0, 0, -.4), .024, .7, 'tahta', 0x9a7a58, n=8, r2=.04); b.torna([(.035, .2), (.075, .24), (.085, .33), (.075, .42), (.03, .46)], 'tahta', 0x4a382c, 9, boz=.3)
    for z in (.23, .37): b.halka((0, 0, z), .08, .01, 'duz', 0x4a4440, n=10, k=4)
    b.halka((0, 0, -.12), .05, .012, 'duz', 0x4a4440, n=8, k=4); b.box((0, .06, -.14), (.03, .13, .03), 'duz', 0x4a4440); return b
@parca
def izgara():
    b = yeni('izgara', 4)
    for x in (-.45, .45): b.box((x, 0, -.01), (.09, 2, .075), 'tahta', 0x8a7862, bev=.01, grain=1)
    for i in range(9):
        x = b.r.uniform(-.02, .02); y = -.9 + i * .225; z = b.r.uniform(0, .008); w = 1.15 - (.35 if i == 6 else 0); b.box((x - (.17 if i == 6 else 0), y, .066 + z), (w, .15, .034), 'tahta', 0xa89880, (0, b.r.uniform(-.012, .012), b.r.uniform(-.04, .04)), bev=.008, grain=0, sh=.2)
        for g in (-1, 1): b.box((g * .45 + .02, y, .1 + z), (.014, .014, .006), 'duz', 0x3a342e)
    return b
@parca
def makine():
    b = yeni('makine', 6); G, D, K = 0x5c7a6e, 0x3c4e48, 0x9a9484
    b.box((0, 0, 0), (2.2, 3.2, .14), 'duz', 0x54524c, bev=.02); b.box((0, 0, .14), (2, 3, .98), 'duz', G, bev=.05); b.box((0, 0, 1.1), (2.06, 3.06, .07), 'duz', D, bev=.02)
    for x in (-1, 1):
        for y in (-.95, 0, .95):
            b.box((x * 1.005, y, .28), (.03, .8, .68), 'duz', mul(rgb(G), .88), bev=.012); [b.civata((x * 1.02, y + u * .35, .33 + v * .58), .016, .014, 'duz', 0xb0aca0, (0, x * Q, 0)) for u in (-1, 1) for v in (0, 1)]
        for i in range(6): b.box((x * 1.022, .95, .4 + i * .075), (.02, .56, .03), 'duz', 0x24302c, (0, x * .5, 0))
    b.box((0, -.7, 1.17), (1.5, 1.3, .86), 'duz', mul(rgb(G), 1.1), bev=.06); b.box((-.2, -1.37, 1.35), (.8, .04, .5), 'duz', D, bev=.01) ; b.box((0, -.7, 2.03), (1.3, 1.1, .05), 'duz', D, bev=.02) # gövde
    for i in range(3): b.cyl((-.45 + i * .27, -1.36, 1.7), .085, .04, 'duz', 0xd8d4c4, (Q, 0, 0), n=12); b.box((-.45 + i * .27, -1.405, 1.7), (.01, .008, .06), 'duz', 0xb03020, (0, i - 1, 0))
    b.box((.45, -1.38, 1.35), (.3, .05, .42), 'duz', 0xb8a040, bev=.012); [b.cyl((.38 + i % 2 * .14, -1.4, 1.42 + i // 2 * .14), .025, .03, 'duz', (0xb03020, 0x3a8a4a, 0x202020, 0xd0a030)[i], (Q, 0, 0), n=8) for i in range(4)]
    b.xcyl((0, .8, 1.62), .5, 1.3, 'duz', K, n=20)
    for i in range(9): b.xcyl((-.5 + i * .125, .8, 1.62), .555, .035, 'duz', mul(rgb(K), .85), n=20)
    for x in (-.72, .72): b.xcyl((x, .8, 1.62), .6, .1, 'duz', D, n=20); b.xcyl((x * 1.1, .8, 1.62), .16, .16, 'duz', 0x8a8678, n=10); [b.civata((x * 1.07, .8 + math.cos(a) * .5, 1.62 + math.sin(a) * .5), .03, .03, 'duz', 0xb0aca0, (0, Q if x > 0 else -Q, 0)) for a in [i / 8 * 2 * PI for i in range(8)]]
    for g in (-1, 1): b.box((g * .4, .8, 1.15), (.16, .9, .2), 'duz', D, bev=.02)
    b.halka((-1.02, .8, 1.62), .62, .05, 'duz', 0x7a3428, (0, Q, 0), 24, 6); [b.box((-1.02, .8, 1.62), (.05, .07, .6), 'duz', 0x7a3428, (i / 6 * 2 * PI, 0, 0)) for i in range(6)]
    b.boru([(.6, -.9, 2.0), (.6, -.9, 3.0), (.6, -.82, 3.2), (.6, -.6, 3.3), (.6, .4, 3.3), (.6, .62, 3.2), (.6, .7, 3.0), (.6, .7, 2.1)], .1, 'duz', 0x8a6a4c, 10)
    for z in (2.15, 2.9): b.cyl((.6, -.9, z), .15, .05, 'duz', 0x6a5440, n=12)
    b.cyl((-.3, -.7, 2.05), .16, .55, 'duz', 0x8a8678, n=12); b.cyl((-.3, -.7, 2.6), .2, .08, 'duz', D, n=12); b.box((-1.06, -.5, .55), (.1, .5, .62), 'duz', 0xb88a30, bev=.015); b.boru([(-1.08, -.5, 1.1), (-1.1, -.5, 1.4), (-.8, -.5, 1.5)], .025, 'duz', 0x202020, 5); return b
@parca
def balya():
    b = yeni('balya', 8); C = 0xe8c878; bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(1.5, .8, .75), verts=bm.verts); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=6, use_grid_fill=True)
    for v in bm.verts:
        c = v.co.copy(); k = sum(max(0, abs(c[i]) / (1.5, .8, .75)[i] * 2 - .8) for i in range(3)); v.co *= 1 - .07 * max(0, k - .2); v.co += V(noise.noise_vector(c * 7)) * .022; d = min(abs(c.x - x) for x in (-.4, .4))
        if d < .07: v.co.y *= .955; v.co.z *= .955
    bm.normal_update()
    for f in bm.faces: ax = max(range(3), key=lambda i: abs(f.normal[i])); q = [i for i in range(3) if i != ax]; b.face([v.co + V((0, 0, .375)) for v in f.verts], [(v.co[q[0]] * 2, v.co[q[1]] * 2) for v in f.verts], 'cuval', mul(rgb(C), 1 + .16 * noise.noise(f.calc_center_median() * 9)), True)
    for x in (-.4, .4): b.boru([(x, y * .388, .375 + z * .365) for y, z in ((-1, -1), (-1, 0), (-1, 1), (0, 1.02), (1, 1), (1, 0), (1, -1))], .009, 'cuval', 0x8a5a38, 4)
    for i in range(46): p = V((b.r.uniform(-.74, .74), b.r.choice((-.39, .39, b.r.uniform(-.38, .38))), b.r.uniform(.04, .74))); p.z = .74 if abs(p.y) < .38 else p.z; b.box(p, (.008, .004, b.r.uniform(.08, .2)), 'cuval', (0xf0d890, 0xd8b868)[i % 2], (b.r.uniform(-1.6, 1.6), b.r.uniform(-1.6, 1.6), 0))
    bm.free(); return b
@parca
def borular():
    b = yeni('borular', 9)
    for y, z in [(-.75, .3), (-.25, .3), (.25, .3), (.75, .3), (-.5, .73), (0, .73), (.5, .73), (-.25, 1.16), (.25, 1.16)]:
        x = b.r.uniform(-.12, .12); t = mul(rgb(0xb0a090), b.r.uniform(.8, 1.15)); b.torna([(.195, .02), (.2, 0), (.238, 0), (.242, .02), (.24, .12), (.24, 3.28), (.242, 3.38), (.238, 3.4), (.2, 3.4), (.195, 3.38)], 'pas', t, 14, (x - 1.7, y, z), (0, Q, 0)); b.ag([[(x + X, y + math.cos(k / 10 * 2 * PI) * .195, z + math.sin(k / 10 * 2 * PI) * .195) for k in range(11)] for X in (-1.68, 1.68)], 'pas', 0x50463c)
    for x in (-1.1, 1.1):
        b.box((x, 0, 0), (.16, 2.3, .07), 'pas', 0x6a5444); [b.box((x, y, .06), (.14, .12, .2), 'pas', 0x6a5444, (0 if abs(y) < 1 else (.4 if y > 0 else -.4), 0, 0)) for y in (-1.03, 1.03)]
        b.boru([(x * .7, 1.02, .1), (x * .7, .98, .45), (x * .7, .7, .95), (x * .7, .4, 1.4), (x * .7, 0, 1.43), (x * .7, -.4, 1.4), (x * .7, -.7, .95), (x * .7, -.98, .45), (x * .7, -1.02, .1)], .018, 'pas', 0x8a7a6a, 4)
    return b
@parca
def vana():
    b = yeni('vana', 3); P, F = 0x8a6448, 0x5c5a54
    b.xcyl((0, 0, .75), .28, 2.7, 'duz', P, n=16); b.torna([(.3, 0), (.36, .1), (.38, .3), (.36, .5), (.3, .6)], 'duz', 0x4c6458, 16, (-.3, 0, .75), (0, Q, 0)); b.cyl((0, 0, .95), .2, .28, 'duz', 0x4c6458, n=12, r2=.13); b.cyl((0, 0, 1.23), .17, .05, 'duz', F, n=12); b.cyl((0, 0, 1.28), .035, .26, 'duz', 0x9a968a, n=8)
    b.halka((0, 0, 1.5), .34, .03, 'duz', 0xa82c20, n=20, k=6); [b.box((math.cos(a) * .16, math.sin(a) * .16, 1.487), (.34, .035, .026), 'duz', 0xa82c20, (0, 0, a)) for a in [i / 5 * 2 * PI for i in range(5)]]; b.cyl((0, 0, 1.46), .055, .1, 'duz', 0xa82c20, n=8)
    for x in (-1.12, -.42, .42, 1.12):
        for u in (-.035, .035): b.xcyl((x + u, 0, .75), .4, .05, 'duz', F, n=18)
        for i in range(8): a = i / 8 * 2 * PI; b.xcyl((x, math.cos(a) * .345, .75 + math.sin(a) * .345), .024, .19, 'duz', 0xa8a498, n=6)
    for g in (-1, 1): b.boru([(g * 1.3, 0, .75), (g * 1.5, 0, .72), (g * 1.62, 0, .6), (g * 1.66, 0, .4), (g * 1.66, 0, -.1)], .28, 'duz', P, 14); b.cyl((g * 1.66, 0, 0), .4, .06, 'duz', F, n=16); b.box((g * .78, 0, 0), (.24, .62, .5), 'duz', 0x8c887c, bev=.03)
    b.cyl((.62, 0, 1.0), .02, .2, 'duz', 0x9a968a, n=6); b.cyl((.62, .03, 1.27), .09, .05, 'duz', 0xd8d4c4, (Q, 0, 0), n=12); return b
@parca
def sarkit():
    b = yeni('sarkit', 11)
    for i in range(11):
        h = b.r.uniform(.35, 1.6); r = .045 + h * .055; x, y = b.r.uniform(-.85, .85), b.r.uniform(-.25, .25); dx, dy = b.r.uniform(-.05, .05), b.r.uniform(-.05, .05); G = []
        for k in range(7): t = k / 6; q = r * (1 - t) ** .8 * (1 + .22 * math.sin(t * 17 + i)) + .003; G.append([(x + dx * t + math.cos(a / 7 * 2 * PI) * q, y + dy * t + math.sin(a / 7 * 2 * PI) * q, .06 - h * t) for a in range(8)][::-1])
        b.ag(G, 'buz')
    return b
@parca
def buz():
    b = yeni('buz', 12); r = b.r
    for c, s, e in (((0, 0, .45), (2.5, 1.05, 1.3), (.1, .06, .1)), ((1, -.5, .5), (1.3, .95, 1.6), (.2, .1, .8)), ((-1.05, .45, .2), (.9, .7, .8), (.3, .2, 1.9)), ((.2, .75, .12), (.7, .5, .5), (.2, .5, .4))):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=s, verts=bm.verts); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True); m = M.Translation(V(c)) @ Euler(e).to_matrix().to_4x4(); o = V((r.random() * 9, 0, 0))
        for v in bm.verts: v.co += V(noise.noise_vector(v.co * 1.3 + o)) * .16
        res = bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.delete(bm, geom=[g for g in res['geom_interior'] + res['geom_unused'] if isinstance(g, bmesh.types.BMVert)], context='VERTS'); bmesh.ops.dissolve_limit(bm, angle_limit=.1, verts=bm.verts, edges=bm.edges); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.025, segments=1, affect='EDGES'); bmesh.ops.triangulate(bm, faces=bm.faces); bm.normal_update()
        for f in bm.faces: b.face([m @ v.co for v in f.verts], [(v.co.x, v.co.z) for v in f.verts], 'buz', mul((1, 1, 1), r.uniform(.85, 1)))
        bm.free()
    return b
@parca
def radar():
    b = yeni('radar', 5); C, D = 0xd0d4d0, 0x6c7470
    b.box((0, 0, 0), (3.5, 3.5, .18), 'duz', 0x9a968c, bev=.03); b.box((0, 0, .18), (3.1, 3.1, 1.5), 'duz', C, bev=.06); b.box((0, 0, 1.68), (3.3, 3.3, .1), 'duz', D, bev=.02); b.box((.6, -1.57, .25), (.85, .05, 1.3), 'duz', D, bev=.02); b.box((.3, -1.61, .85), (.05, .05, .16), 'duz', 0x202020)
    for i in range(6): b.box((-.7, -1.57, .6 + i * .11), (.9, .04, .05), 'duz', 0x444c48, (.5, 0, 0))
    b.torna([(.62, 1.78), (.55, 1.95), (.34, 2.1), (.3, 3.4), (.42, 3.5), (.42, 3.7), (.3, 3.75)], 'duz', C, 16); [b.box((g * .42, 0, 3.6), (.14, .5, .95), 'duz', D, bev=.02) for g in (-1, 1)]
    tilt = -.62; R = M.Translation((0, -.3, 4.35)) @ M.Rotation(Q + tilt, 4, 'X'); f = lambda r: r * r * .125; at = lambda x, y, z: R @ V((x, y, z)); rs = [0.02, .5, 1, 1.5, 2, 2.4, 2.75]; n = 28
    pt = lambda r, i, o=0: at(math.cos(i / n * 2 * PI) * r, math.sin(i / n * 2 * PI) * r, f(r) - o); b.ag([[pt(r, i) for i in range(n + 1)] for r in rs], 'duz', C); b.ag([[pt(r, n - i, .05) for i in range(n + 1)] for r in rs], 'duz', mul(rgb(C), .8)); b.boru([pt(2.75, i, .025) for i in range(n + 1)], .05, 'duz', D, 6)
    for i in range(0, n, 2): b.boru([pt(r, i, .05 + .16 * (1 - r / 2.75)) for r in (.35, 1, 1.7, 2.7)], .03, 'duz', D, 4)
    for r in (1.0, 1.9): b.boru([pt(r, i, .12) for i in range(0, n + 1, 2)], .025, 'duz', D, 4)
    b.cyl(at(0, 0, -.65), .3, .6, 'duz', D, (Q + tilt, 0, 0), n=12); b.cyl(at(0, 0, 1.75), .13, .3, 'duz', 0xb8bcb8, (Q + tilt, 0, 0), n=10, r2=.18)
    for i in range(3): a = i / 3 * 2 * PI + .5; b.boru([at(math.cos(a) * 1.9, math.sin(a) * 1.9, f(1.9)), at(math.cos(a) * .1, math.sin(a) * .1, 1.9)], .03, 'duz', D, 5)
    for g in (-.22, .22): b.cyl((1.35 + g, 1.62, .2), .02, 1.9, 'duz', D, n=5)
    for i in range(6): b.xcyl((1.35, 1.62, .4 + i * .27), .014, .44, 'duz', D, n=5)
    return b
@parca
def ucakb():
    b = yeni('ucakb', 6); O = 0x5c6a48
    for x in (-.75, .75): b.box((x, 0, 0), (.2, 1.6, .12), 'duz', 0x6a5a46, bev=.012); [b.box((x, y, .1), (.16, .1, .2), 'duz', 0x6a5a46, bev=.01) for y in (-.7, -.225, .225, .7)]
    b.box((0, .66, .02), (2.3, .1, .08), 'duz', 0x54503f); b.box((0, -.66, .02), (2.3, .1, .08), 'duz', 0x54503f)
    for z, y in ((.36, -.45), (.36, 0), (.36, .45), (.75, -.225), (.75, .225)):
        z += .02; b.torna([(.02, 0), (.05, .005), (.06, .06), (.11, .13), (.17, .26), (.2, .42), (.203, .8), (.2, 1.15), (.16, 1.45), (.1, 1.72), (.075, 1.85), (.01, 1.86)][::1], 'duz', O, 14, (.95, y, z), (0, -Q, 0)); [b.xcyl((x, y, z), .206, w, 'duz', t, n=14) for x, w, t in ((.44, .05, 0xd8b030), (.36, .02, 0xd8b030), (-.02, .025, 0x48543a))]
        for i in range(4): b.box((-.74, y, z), (.32, .012, .23), 'duz', 0x48543a, (i * Q + PI / 4, 0, 0))
        b.halka((-.82, y, z), .2, .012, 'duz', 0x48543a, (0, Q, 0), 14, 4); [b.halka((x, y, z + .215), .03, .008, 'duz', 0x34382c, (0, Q, 0) if 0 else (Q, 0, 0), 8, 3) for x in (-.1, .22)]
    return b
@parca
def kasa():
    b = yeni('kasa', 7); W, F = 0xc0a888, 0x9a8264; b.box((0, 0, .04), (.93, .93, .92), 'tahta', 0x6a5a48)
    for yuz in range(6):
        R = [M.Identity(4), M.Rotation(Q, 4, 'Z'), M.Rotation(PI, 4, 'Z'), M.Rotation(-Q, 4, 'Z'), M.Rotation(Q, 4, 'X'), M.Rotation(-Q, 4, 'X')][yuz]; at = lambda x, y, z: V((0, 0, .5)) + R @ V((x, y, z)); e = R.to_euler()
        if yuz == 4: continue
        for i in range(5): b.box(at(-.376 + i * .188, -.478, -.47), (.18, .022, .94), 'tahta', W, e, grain=2, sh=.16)
        for x in (-.455, .455): b.box(at(x, -.495, -.5), (.09, .03, 1.0), 'tahta', F, e, bev=.006, grain=2)
        for z in (-.5, .41): b.box(at(0, -.493, z), (.82, .026, .09), 'tahta', F, e, bev=.006, grain=0)
        for x in (-.455, .455):
            for z in (-.44, .44): b.box(at(x, -.512, z), (.045, .004, .045), 'duz', 0x4a443c, e)
    return b
@parca
def tankd():
    b = yeni('tankd', 8); R, H = 3.5, 6; C = 0xe8e4dc; D = 0xa8a498; p = [(R, 0)]
    for i in range(4): z = H / 4 * (i + 1); p += [(R, z - .03), (R + .03, z - .02), (R + .03, z), (R, z + .01)]
    b.torna(p[:-1], 'duz', C, 36); b.torna([(R + .03, H), (R - .02, H + .04), (R * .5, H + .28), (.5, H + .42)], 'duz', 0xd8d4cc, 36); b.torna([(.5, H + .4), (.5, H + .6), (.56, H + .62), (.5, H + .72), (.02, H + .76)], 'duz', D, 16); b.torna([(R + .25, -.1), (R + .25, .12), (R, .14)], 'duz', 0x9a958a, 36)
    for i in range(12): a = i / 12 * 2 * PI; b.box((math.cos(a) * (R + .02), math.sin(a) * (R + .02), .1), (.02, .025, H - .1), 'duz', 0xc8c4ba, (0, 0, a))
    for i in range(20): a, c = i / 20 * 2 * PI, (i + 1) / 20 * 2 * PI; r = R - .1; b.cyl((math.cos(a) * r, math.sin(a) * r, H), .022, 1, 'duz', 0xc8a838, n=4); [b.boru([(math.cos(a) * r, math.sin(a) * r, H + z), (math.cos(c) * r, math.sin(c) * r, H + z)], .02, 'duz', 0xc8a838, 4) for z in (.5, 1)]
    for g in (-.24, .24): b.cyl((g, -R - .2, 0), .028, H + 1, 'duz', 0xc8a838, n=5)
    for i in range(20): b.xcyl((0, -R - .2, .3 + i * .3), .016, .48, 'duz', 0xc8a838, n=4)
    for i in range(6): z = 2.2 + i * .75; b.boru([(math.cos(a) * .4, -R - .22 - math.sin(a) * .62, z) for a in [k / 8 * PI for k in range(9)]], .016, 'duz', 0xc8a838, 4)
    b.boru([(1.4, -R + .3, .9), (1.4, -R - .6, .9), (1.4, -R - .78, .8), (1.4, -R - .85, .6), (1.4, -R - .85, -.1)], .16, 'duz', 0x8a6a4c, 10); b.ycyl((1.4, -R - .25, .9), .26, .08, 'duz', D, n=12); b.halka((1.4, -R - .5, 1.3), .2, .022, 'duz', 0xa82c20, n=14, k=4); b.cyl((1.4, -R - .5, 1), .03, .3, 'duz', D, n=6)
    a = 2.2; b.cyl((math.cos(a) * (R - .05), math.sin(a) * (R - .05), .9), .5, .12, 'duz', D, (0, Q, a), n=18); [b.civata((math.cos(a) * (R + .07) - math.sin(a) * math.cos(k) * .42, math.sin(a) * (R + .07) + math.cos(a) * math.cos(k) * .42, .9 + math.sin(k) * .42), .035, .03, 'duz', 0x8a867c, (0, Q, a)) for k in [i / 10 * 2 * PI for i in range(10)]]; return b
@parca
def cesme():
    b = yeni('cesme', 9); C = 0xe0d8c8; b.torna([(5.55, -.1), (5.55, .1), (5.4, .16), (5.32, .2), (5.3, .58), (5.4, .64), (5.42, .74), (5.36, .8), (4.62, .8), (4.55, .74), (4.55, .1)], 'tas', C, 40, smooth=False)
    for i in range(20): a = i / 20 * 2 * PI; b.box((math.cos(a) * 5.34, math.sin(a) * 5.34, .12), (.1, .36, .52), 'tas', 0xd0c8b8, (0, 0, a), bev=.02)
    b.torna([(1.5, .3), (1.5, .62), (1.1, .7), (.8, .8), (.55, 1.0), (.5, 1.3), (.62, 1.5), (.46, 1.7), (.4, 2.1), (.5, 2.35), (.95, 2.52), (1.6, 2.72), (1.82, 2.9), (1.86, 3.02), (1.74, 3.04), (1.5, 2.86), (.5, 2.76)], 'tas', C, 28)
    b.torna([(.42, 2.7), (.28, 2.9), (.22, 3.3), (.3, 3.5), (.24, 3.62), (.3, 3.8), (.7, 3.98), (.78, 4.08), (.7, 4.1), (.2, 3.98), (.12, 4.15), (.2, 4.32), (.02, 4.5)], 'tas', C, 18); [b.box((math.cos(a) * .52, math.sin(a) * .52, .8), (.3, .12, .75), 'tas', C, (0, 0, a), bev=.03) for a in [i / 8 * 2 * PI for i in range(8)]]; return b
@parca
def raf():
    b = yeni('raf', 10); O, B = 0xb85c1c, 0x2c4868 # boy y: 6 m
    for x in (-.52, .52):
        for y in (-2.9, 0, 2.9): b.box((x, y, 0), (.09, .07, 4.2), 'duz', B, bev=.008); b.box((x, y, 0), (.18, .16, .015), 'duz', B); [b.box((x + (.047 if x > 0 else -.047), y, .2 + i * .2), (.004, .025, .06), 'duz', 0x101418) for i in range(20)]
        for z in (.14, 1.52, 2.92): b.box((x, 0, z), (.05, 5.9, .12), 'duz', O, bev=.008)
    for y in (-2.9, 0, 2.9):
        for i, z in enumerate((.3, 1.0, 1.7, 2.4, 3.1)): b.boru([(-.5 * (-1) ** i, y, z), (.5 * (-1) ** i, y, z + .7)], .018, 'duz', B, 4)
    for z in (.2, 1.58, 2.98): [b.box((0, -2.72 + i * .34, z), (1.06, .3, .025), 'duz', 0xb09a78, sh=.12) for i in range(17)]
    return b
@parca
def pen():
    """pencere: 1.1 x 1.4; dış yüz -y. Orta nokta: boşluğun alt ortası"""
    b = yeni('pen', 11); W, H = 1.1, 1.4; T = 0xb8a890; b.box((0, .06, 0), (W, .012, H), 'duz', 0x26343a); b.box((0, .05, 0), (W, .008, H * .3), 'duz', 0x3c4c52)
    for x in (-W / 2 + .035, W / 2 - .035): b.box((x, 0, 0), (.08, .16, H), 'tahta', T, bev=.01, grain=2)
    for z in (0, H - .08): b.box((0, 0, z), (W - .15, .15, .08), 'tahta', T, grain=0)
    b.box((0, .02, .08), (.07, .07, H - .1), 'tahta', T, bev=.008, grain=2)
    for x in (-.27, .27): b.box((x, .03, H * .62), (.46, .045, .045), 'tahta', T, grain=0); b.box((x, .03, H * .3), (.46, .035, .035), 'tahta', T, grain=0)
    b.box((0, -.13, -.1), (W + .26, .3, .1), 'beton', 0xd0c8ba, bev=.015); b.box((0, -.1, H), (W + .3, .14, .16), 'beton', 0xc8c0b2, bev=.012); return b
@parca
def penk():
    """panjurlu pencere"""
    b = pen(); b.name = 'penk'
    for g in (-1, 1):
        a = .16 if g > 0 else .42; R = M.Translation((g * .57, -.2, .02)) @ M.Rotation(-g * a, 4, 'Z'); at = lambda x, y, z: R @ V((x, y, z)); e = (0, 0, -g * a); T = 0x7c9084
        for x in (.03, .5): b.box(at(g * x, 0, 0), (.06, .035, 1.36), 'tahta', T, e, grain=2)
        for z in (0, .64, 1.29): b.box(at(g * .265, 0, z), (.44, .035, .07), 'tahta', T, e, grain=0)
        for i in range(14): b.box(at(g * .265, 0, .1 + i * .088 + (.02 if i > 5 else -.02)), (.44, .012, .062), 'tahta', T, (-.6, 0, -g * a), grain=0)
        for z in (.2, 1.1): b.box(at(0, .03, z), (.12, .05, .04), 'duz', 0x302c28, e)
    return b
@parca
def kapi():
    """kapalı kapı: 1.6 x 2.3; dış yüz -y"""
    b = yeni('kapi', 12); T, W = 0xa08868, 1.6; b.box((0, .03, 0), (W, .05, 2.3), 'tahta', 0x8a7458, grain=2)
    for i in range(9): b.box((-.71 + i * .1775, -.005, .02), (.172, .035, 2.26), 'tahta', T, bev=.005, grain=2, sh=.12)
    for z in (.22, 1.1, 1.95): b.box((0, -.035, z), (1.5, .035, .14), 'tahta', 0x927a5c, bev=.008, grain=0); [b.box((g * .5, -.056, z + .045), (.56, .012, .05), 'duz', 0x302c28) for g in (-1, 1)]
    b.box((0, -.035, .02), (.03, .03, 2.26), 'tahta', 0x6a563f, grain=2)
    for x in (-W / 2 - .05, W / 2 + .05): b.box((x, -.05, 0), (.14, .22, 2.36), 'tahta', 0x8a765c, bev=.014, grain=2)
    b.box((0, -.05, 2.32), (W + .3, .24, .16), 'tahta', 0x8a765c, bev=.014, grain=0); b.box((0, -.16, -.06), (W + .2, .42, .11), 'beton', 0xb8b0a4, bev=.02); b.halka((.13, -.075, 1.05), .055, .01, 'duz', 0x4a443c, (Q, 0, 0), 10, 4); b.box((.13, -.055, 1.02), (.07, .02, .2), 'duz', 0x3a342e, bev=.006); return b
@parca
def baca():
    b = yeni('baca', 13); C = 0xc8bcae; b.box((0, 0, -.8), (.62, .62, 1.9), 'beton', C, bev=.015); b.box((0, 0, .95), (.76, .76, .1), 'beton', 0xb8b0a4, bev=.015); b.box((0, 0, 1.1), (.84, .84, .07), 'beton', 0xb0a89c, bev=.015); [b.torna([(.12, 1.15), (.105, 1.5), (.13, 1.52), (.13, 1.57), (.09, 1.57), (.085, 1.2)], 'duz', 0x8a5038, 10, (x, 0, 0)) for x in (-.17, .17)]; b.box((0, 0, -.02), (.72, .72, .06), 'duz', 0x6a6c68, bev=.01); return b
@parca
def kol():
    """kırmızı beyaz geçiş kolu; menteşe başlangıçta, +x yönüne kalkık. 9 m genişlik için"""
    b = yeni('kol', 14); a = math.atan2(.72, .55); d = V((math.cos(a), 0, math.sin(a)))
    b.box((-.12, 0, -1.15), (.5, .44, 1.35), 'duz', 0xc8b040, bev=.03); b.box((-.12, 0, .2), (.54, .48, .06), 'duz', 0x54524c, bev=.015); b.box((-.12, -.235, -.75), (.3, .02, .5), 'duz', 0x54524c); b.ycyl((0, 0, .05), .13, .56, 'duz', 0x54524c, n=12)
    for i in range(8): p = d * (.35 + i * .8) + V((0, -.26, .05)); b.box(p, (.1, .07, .8), 'duz', 0xb02818 if i % 2 else 0xe8e4d8, (0, Q - a, 0), bev=.01)
    b.box(V((0, -.26, .05)) - d * .75, (.16, .1, 1.1), 'duz', 0x54524c, (0, Q - a, 0), bev=.015); b.box(V((0, -.26, .05)) - d * 1.05, (.42, .3, .45), 'duz', 0x44423c, (0, Q - a, 0), bev=.03); b.cyl(d * 6.6 + V((0, -.26, .05)), .06, .1, 'duz', 0xc03020, n=8); return b

def resim(bs, yol):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 14; sc.cycles.use_denoising = False; sc.render.resolution_x, sc.render.resolution_y = 330, 250; sc.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('gok'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .68, .85, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .8
    G = bpy.data.objects.new('g', bpy.data.lights.new('g', 'SUN')); G.data.energy = 3; G.rotation_euler = (.8, .1, .3); sc.collection.objects.link(G); cam = bpy.data.objects.new('k', bpy.data.cameras.new('k')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.angle = .55; cam.data.clip_end = 300
    for b in bs:
        for o in bs: o.ob.hide_render = o is not b
        P = [V(q) for q in b.ob.bound_box]; lo = V([min(p[i] for p in P) for i in range(3)]); hi = V([max(p[i] for p in P) for i in range(3)]); d = V((.7, 1 if b.name in ('kont', 'top') else -1, .5)).normalized(); cam.location = (lo + hi) / 2 + d * (hi - lo).length * 1.85; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = f'{yol}/{b.name}.png'; bpy.ops.render.render(write_still=True)

if __name__ == '__main__':
    a = sys.argv[1:]; bpy.ops.wm.read_factory_settings(use_empty=True); sec = a[a.index('--yalniz') + 1].split(',') if '--yalniz' in a else None
    bs = [f().bitir() for f in L if not sec or f.__name__ in sec]
    yaz('/dev/null' if sec else os.path.join(TEXD, 'parca.gltf.json'), bs)
    if '--resim' in a: resim(bs, a[a.index('--resim') + 1])
