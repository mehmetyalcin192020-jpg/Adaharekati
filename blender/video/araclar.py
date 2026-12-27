"""Videolar için dönem araçları: çıkarma aracı, tanklar, cip, uçaklar, muhrip, top. Hepsi burada sıfırdan modellenir."""
from vk import *
pi = math.pi
def loft(ad, kes, mat, kapa=True, yum=True, ters=False):
    """kes: aynı sayıda noktalı kapalı kesitler"""
    n = len(kes[0]); V = [p for k in kes for p in k]; F = [(a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i) for a in range(len(kes) - 1) for i in range(n)]
    if kapa: F += [tuple(range(n))[::-1], tuple(range((len(kes) - 1) * n, len(kes) * n))]
    o = ag(ad, V, F, mat, yum); bm_duz(o); return o
def bm_duz(o):
    import bmesh; b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free()
def panel(V, F, mat, kal=.02, pah=.008):
    o = ag('p', V, F, mat); bm_duz(o); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = kal; m.offset = 0
    if pah: m = o.modifiers.new('b', 'BEVEL'); m.width = pah; m.segments = 1
    return o
def gmal():
    return dict(gri=mal('gemigri', (.17, .20, .215), .6, .1, .55, (.10, .075, .05), 1.6), od=mal('od', (.075, .078, .040), .62, .1, .6, (.16, .125, .08), 1.8), kum=mal('kumr', (.36, .28, .16), .7, .1, .55, (.18, .12, .07), 1.8), pgri=mal('pgri', (.085, .09, .092), .6, .15, .5, (.17, .15, .12), 1.8), pkar=mal('pkar', (.50, .50, .49), .8, 0, .75, (.16, .15, .12), 1.4), lastik=mal('lastik', (.018, .018, .018), .85, 0, .6, (.10, .085, .065), 5), celik=mal('celikk', (.10, .095, .09), .45, .8, .6, (.13, .08, .05), 6), siyah=mal('siyah', (.008, .008, .008), .8), ahsap=mal('ahsap', (.16, .10, .055), .8, 0, .5, (.07, .05, .03), 6), cam=mal('camm', (.02, .025, .03), .08, 0, 0, kab=0), krem=mal('krem', (.35, .32, .24), .8, 0, .4), beyaz=mal('beyazb', (.62, .62, .60), .7, 0, .5, (.2, .17, .13), 3))
def tekerlek(p, r, w, m, jant, eks='x'):
    a = silindir(p, r, w, m, eks, 28, pah=w * .18); b = silindir(p, r * .62, w * 1.05, jant, eks, 24, pah=.01); c = silindir(p, r * .2, w * 1.25, jant, eks, 12, pah=.005); return [a, b, c]
def palet(yol, w, mat, adim=.155, kal=.05, x=0):
    """yol: (y,z) kapalı çizgi; pabuçlar tek ağ"""
    P = np.array(yol + yol[:1], float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = int(d[-1] / adim); s = np.arange(n) * d[-1] / n; Y, Z = np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1]); Y2, Z2 = np.interp((s + .01) % d[-1], d, P[:, 0]), np.interp((s + .01) % d[-1], d, P[:, 1]); V = []; F = []
    for i in range(n):
        a = math.atan2(Z2[i] - Z[i], Y2[i] - Y[i]); c, q = math.cos(a), math.sin(a)
        for bx, (ly, lz, oz) in ((w / 2, (adim * .44, kal * .5, 0)), (w / 2 * .9, (adim * .12, kal * .55, -kal * .45)), (.03, (adim * .2, kal * .9, kal * .8))):
            b = len(V)
            for X in (-1, 1):
                for A in (-1, 1):
                    for B in (-1, 1): u, v = A * ly, B * lz + oz; V.append((x + X * bx, Y[i] + u * c - v * q, Z[i] + u * q + v * c))
            F += [tuple(b + k for k in f) for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
    return ag('palet', V, F, mat)
def yay(c, r, a0, a1, n=8): return [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
def kure(p, s, mat, n=32): bpy.ops.mesh.primitive_uv_sphere_add(segments=n, ring_count=n // 2, location=p); o = bpy.context.object; o.scale = s; o.data.materials.append(mat); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); return o
def kabuk(L, vox, it, mat, ad='kabuk'):
    o = birlestir(L, ad); o.data.materials.clear(); o.data.materials.append(mat); m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = vox; m.use_smooth_shade = True; m = o.modifiers.new('s', 'SMOOTH'); m.factor = .5; m.iterations = it; return o
# ------------------------------------------------------------------ çıkarma aracı (LCVP), pruva +Y
def lcvp(rampa=0, no='PA 31-7'):
    M = gmal(); g = M['gri']; L = []; B = 1.62; S = []
    for y, w, z0, z1 in ((-5.4, .92, .05, 1.75), (-4, 1, -.25, 1.72), (-1, 1, -.4, 1.85), (2, 1, -.32, 2.05), (3.6, .97, .05, 2.2), (4.6, .90, .75, 2.32)): S.append([(-B * w, y, z1), (-B * w, y, z0 + .55), (-B * w * .72, y, z0), (0, y, z0 - .12), (B * w * .72, y, z0), (B * w, y, z0 + .55), (B * w, y, z1)])
    n = 7; V = [p for s in S for p in s]; F = [(a * n + i, a * n + i + 1, (a + 1) * n + i + 1, (a + 1) * n + i) for a in range(5) for i in range(6)] + [(0, 1, 2, 3, 4, 5, 6)]; L.append(panel(V, F, g, .09))
    L += [kutu((0, -.4, .28), (2.9, 9.2, .06), M['ahsap']), kutu((0, -4.6, 1.35), (3.0, 1.7, .10), g), kutu((0, -3.75, .85), (3.0, .08, 1.1), g), kutu((0, -4.4, 1.55), (1.1, 1.0, .35), g)]
    for x in (-1, 1): L += [kutu((x * 1.62, -.4, 1.92 + .0), (.16, 9.6, .10), g, rx=.032), kutu((x * 1.70, -.6, 1.15), (.07, 9.6, .14), M['ahsap'], rx=.02)] + [kutu((x * 1.52, y, 1.1), (.07, .09, 1.5), g) for y in np.arange(-3.4, 4.2, .62)]
    for x in (-.95, .95): L += [silindir((x, -4.75, 1.75), .48, .75, g, n=24), cubuk((x, -4.75, 2.1), (x, -3.6, 2.45), .03, M['celik']), kutu((x, -4.7, 2.2), (.12, .5, .16), M['celik'])]
    a = math.radians(-18 + rampa); r = [kutu((0, 0, 1.05), (2.5, .10, 2.15), g)] + [kutu((x, -.08, 1.05), (.10, .10, 2.1), g) for x in (-1.1, -.4, .4, 1.1)] + [kutu((0, -.08, z), (2.4, .08, .09), g) for z in (.3, .9, 1.5, 2.0)]; q = birlestir(r, 'rampa'); q.rotation_euler = (a, 0, 0); q.location = (0, 4.25, .42); L.append(q); L += [cubuk((x * 1.35, 4.3, .4), (x * 1.42, 4.75, 2.35), .07, g) for x in (-1, 1)]
    for s in (-1, 1):
        c = bpy.data.curves.new('y', 'FONT'); c.body = no; c.size = .62; c.extrude = .004; o = bpy.data.objects.new('y', c); bpy.context.collection.objects.link(o); c.materials.append(M['beyaz']); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o); bpy.data.objects.remove(o); t = bpy.data.objects.new('y', me); bpy.context.collection.objects.link(t); t.rotation_euler = (pi / 2, 0, s * pi / 2); t.location = (s * 1.685, 1.0 if s > 0 else 3.4, 1.28); L.append(t)
    return birlestir(L, 'lcvp')
# ------------------------------------------------------------------ tanklar, ön +Y
def _sherman_takim(M, m, L):
    for x in (-1, 1):
        X = x * 1.12; yol = yay((2.35, .72), .40, 60, -50) + yay((1.75, .32), .30, -70, -90, 2) + yay((-1.6, .32), .30, -90, -110, 2) + yay((-2.35, .78), .34, 230, 100) + [(-1, 1.10), (.6, 1.10)]; L.append(palet(yol[::-1], .42, M['celik'], x=X))
        for y in (-1.45, .05, 1.55):
            for d in (-.31, .31): L += tekerlek((X, y + d, .34), .255, .22, M['lastik'], m)
            L += [kutu((X, y, .62), (.26, .30, .42), m), kutu((X, y, .45), (.30, .78, .12), m), silindir((X, y, .92), .12, .24, M['celik'], 'x')]
        L += tekerlek((X, 2.35, .72), .34, .36, m, M['celik']) + tekerlek((X, -2.35, .78), .29, .22, m, m) + [kutu((x * 1.12, 0, 1.24), (.54, 5.3, .05), m)]
def sherman(renk='od', kar=False):
    M = gmal(); m = M[renk]; L = []; _sherman_takim(M, m, L)
    prof = [(-2.75, 1.2), (-2.9, .62), (-2.2, .42), (2.3, .42), (2.75, .62), (2.86, .95), (2.62, 1.28), (1.62, 1.92), (-.6, 1.98), (-2.5, 1.86)]
    a = loft('g', [[(x, y, z) for y, z in [(a, min(b, 1.5)) for a, b in prof]] for x in (-.86, .86)], m, yum=False); b = loft('g', [[(x, y, z) for y, z in prof if z > 1.15] for x in (-1.31, 1.31)], m, yum=False); b.modifiers.new('p', 'BEVEL').width = .04; L += [a, b, silindir((0, 2.42, .80), .43, 1.75, m, 'x', 32, pah=.03)]
    L.append(kabuk([kure((0, .30, 2.28), (.92, 1.12, .44), m), kutu((0, .25, 2.12), (1.62, 1.75, .42), m, pah=.2), kutu((0, -.85, 2.33), (.95, .55, .34), m, pah=.1), kutu((0, 1.28, 2.28), (.80, .42, .46), m, pah=.1)], .035, 5, m, 'kule'))
    L += [silindir((0, 2.55, 2.28), .062, 2.5, m, 'y', pah=.01), silindir((0, 1.55, 2.28), .13, .30, m, 'y', pah=.02), silindir((.35, .15, 2.72), .30, .12, m, pah=.02), silindir((-.38, .2, 2.70), .27, .08, m, pah=.02), cubuk((.35, .15, 2.8), (.35, .15, 3.05), .02, M['celik']), kutu((.35, .35, 3.08), (.07, .9, .11), M['celik']), silindir((.35, 1.15, 3.1), .018, .8, M['celik'], 'y')]
    L += [silindir((x, 1.85, 1.80), .26, .07, m, pah=.02) for x in (-.62, .62)] + [kutu((x * 1.05, 2.45, 1.45), (.10, .12, .14), M['cam']) for x in (-1, 1)] + [kutu((0, -2.55, 1.95), (1.9, .55, .45), M['ahsap']), silindir((-.4, -2.4, 2.25), .2, 1.4, mal('branda', (.13, .12, .08), .95, 0, .5), 'x'), kutu((-1.36, -.8, 1.55), (.10, 1.5, .10), M['celik']), kutu((1.36, .2, 1.6), (.08, 1.1, .16), M['ahsap'])]
    return birlestir(L, 'sherman')
def lee(renk='od'):
    M = gmal(); m = M[renk]; L = []; _sherman_takim(M, m, L)
    prof = [(-2.75, 1.2), (-2.9, .62), (-2.2, .42), (2.3, .42), (2.75, .62), (2.86, .95), (2.5, 1.30), (1.45, 1.62), (1.05, 2.28), (-1.0, 2.28), (-1.6, 1.80), (-2.6, 1.72)]
    L += [loft('g', [[(x, y, z) for y, z in [(a, min(b, 1.5)) for a, b in prof]] for x in (-.86, .86)], m, yum=False)]; ust = [[(x * w, y, z) for y, z in prof if z > 1.15] for x, w in ((-1.30, 1), (1.30, 1))]; b = loft('g', ust, m, yum=False); b.modifiers.new('p', 'BEVEL').width = .04; L += [b, silindir((0, 2.42, .80), .43, 1.75, m, 'x', 32, pah=.03)]
    L.append(kabuk([silindir((.88, 1.45, 1.72), .47, 1.05, m), kure((.88, 1.45, 2.2), (.46, .46, .14), m)], .035, 4, m)); L += [silindir((.88, 2.55, 1.70), .062, 2.0, m, 'y', pah=.01), kutu((.88, 1.92, 1.70), (.42, .25, .40), m, pah=.06)]
    L.append(kabuk([silindir((-.18, .05, 2.52), .70, .52, m, r2=.60), kutu((-.18, .60, 2.52), (.6, .35, .36), m, pah=.08)], .03, 4, m)); L += [silindir((-.18, 1.45, 2.54), .036, 1.6, m, 'y'), silindir((-.38, -.10, 2.93), .34, .34, m, r2=.28, pah=.03), silindir((-.38, .35, 2.95), .022, .5, M['celik'], 'y')]
    for y in (-3, -2, -1, 0, 1, 2): L += [kutu((1.31, y * .35 - .4 + .0, 1.9), (.02, .05, .05), m)]
    L += [kutu((0, -2.55, 1.9), (2.0, .5, .4), mal('branda', (.13, .12, .08), .95, 0, .5), pah=.1), kutu((-1.31, -.2, 1.75), (.06, .75, .85), m), kutu((-1.0, 1.35, 1.95), (.35, .10, .16), M['cam'], rx=-.9)] + [kutu((x * 1.05, 2.6, 1.40), (.12, .12, .14), M['cam']) for x in (-1, 1)]
    return birlestir(L, 'lee')
def pz4(renk='pgri'):
    M = gmal(); m = M[renk]; L = []
    for x in (-1, 1):
        X = x * 1.22; yol = yay((2.35, .72), .34, 70, -40) + yay((1.7, .27), .25, -60, -90, 2) + yay((-1.8, .27), .25, -90, -120, 2) + yay((-2.45, .62), .28, 230, 100) + [(-1.2, 1.0), (0, .97), (1.2, 1.0)]; L.append(palet(yol[::-1], .40, M['celik'], .12, .045, X))
        for i in range(8): L += tekerlek((X, -1.80 + i * .50, .27), .235, .24, M['lastik'], m)
        L += [silindir((X, y, .88), .12, .22, m, 'x') for y in (-1.4, -.45, .5, 1.4)] + tekerlek((X, 2.35, .72), .29, .30, m, M['celik']) + tekerlek((X, -2.45, .62), .23, .22, m, m) + [kutu((x * 1.22, -.05, 1.10), (.56, 5.6, .04), m)]
    p1 = [(-2.75, 1.05), (-2.6, .45), (2.35, .45), (2.75, .85), (2.62, 1.12), (1.70, 1.22), (1.55, 1.72), (-1.2, 1.72), (-2.85, 1.55)]; L.append(loft('g', [[(x, y, z) for y, z in [(a, min(b, 1.3)) for a, b in p1]] for x in (-.92, .92)], m, yum=False)); b = kutu((0, .15, 1.42), (2.86, 2.75, .60), m, pah=.03); L += [b, kutu((0, -1.95, 1.42), (2.5, 1.5, .42), m, pah=.03)]
    k = [[(-.95, 1.0, 1.74), (-.72, 1.12, 2.22), (.72, 1.12, 2.22), (.95, 1.0, 1.74)], ]; V = [(-1.0, .75, 1.74), (1.0, .75, 1.74), (1.02, -.6, 1.74), (.75, -1.15, 1.74), (-.75, -1.15, 1.74), (-1.02, -.6, 1.74), (-.72, .95, 2.28), (.72, .95, 2.28), (.80, -.6, 2.34), (.6, -1.0, 2.32), (-.6, -1.0, 2.32), (-.80, -.6, 2.34)]; o = ag('k', V, [(0, 1, 2, 3, 4, 5)[::-1], (6, 7, 8, 9, 10, 11)] + [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)], m); o.modifiers.new('p', 'BEVEL').width = .03; L.append(o)
    L += [kutu((0, 1.02, 2.0), (.62, .35, .40), m, pah=.06), silindir((0, 2.55, 2.0), .055, 3.0, m, 'y'), silindir((0, 4.1, 2.0), .10, .30, m, 'y', pah=.03), silindir((0, -.62, 2.47), .33, .30, m, r2=.30, pah=.02), kutu((0, -1.35, 2.05), (1.5, .45, .38), m, pah=.04), kutu((-.9, 1.62, 1.45), (.30, .10, .10), M['siyah']), kure((.55, 1.56, 1.42), (.16, .10, .16), m, 16), silindir((0, -2.95, 1.05), .16, 1.5, m, 'x'), kutu((1.0, 2.0, 1.2), (.16, .14, .16), M['cam'])]
    for x in (-1.48, 1.48): L += [kutu((x, -.1 + i * .95 - 1.4, 1.15), (.012, .92, .95), m, pah=0, rz=.01 * ((i * 7) % 3 - 1)) for i in range(4)]
    L += [kutu((.6, 2.3, 1.22), (.7, .14, .05), M['celik'], rx=.2), kutu((-.5, 2.3, 1.22), (.9, .14, .05), M['celik'], rx=.2)]
    return birlestir(L, 'pz4')
def cip(renk='kum'):
    """silahlı uzun menzil cipi (dört Vickers K, su bidonları), ön +Y; tekerlekler ayrı değil"""
    M = gmal(); m = M[renk]; L = []; bid = mal('bidon', (.20, .17, .10), .7, .2, .6)
    for x in (-1, 1):
        for y in (-1.02, 1.02): L += tekerlek((x * .62, y, .36), .36, .17, M['lastik'], m)
        L += [kutu((x * .72, 1.02, .80), (.30, .95, .03), m, rx=0), kutu((x * .72, .50, .62), (.30, .03, .36), m, rx=.4), kutu((x * .70, -.98, .78), (.14, .95, .42), m), kutu((x * .70, -.1, .62), (.06, 1.0, .22), m)]
    prof = [(1.52, .55), (1.52, 1.0), (.35, 1.05), (.35, .55)]; o = loft('k', [[(x * w, y, z) for y, z in prof] for x, w in ((-.52, 1), (.52, 1))], m, yum=False); o.modifiers.new('p', 'BEVEL').width = .04; L.append(o); L += [kutu((0, -.55, .52), (1.35, 1.95, .06), m), kutu((0, -1.5, .75), (1.4, .05, .48), m), kutu((0, .30, .95), (1.35, .05, .32), m), kutu((0, 1.66, .50), (1.3, .08, .14), M['celik'])]
    L += [kutu((-.36 + i * .12, 1.53, .80), (.05, .02, .34), M['siyah'], pah=0) for i in range(7)] + [silindir((x * .36, 1.545, .84), .085, .05, M['cam'], 'y') for x in (-1, 1)] + [kutu((0, 1.60, 1.0), (.75, .16, .30), bid, pah=.05)]
    for x in (-.35, .35): L += [kutu((x, -.25, .80), (.46, .45, .12), bid, pah=.04), kutu((x, -.50, 1.02), (.46, .10, .42), bid, pah=.04, rx=-.15)]
    r = np.random.default_rng(4)
    for i in range(9): L.append(kutu((-.52 + (i % 4) * .34, -1.12 + (i // 4) * .30 - .1, .82 + (i // 4) * .22), (.30, .17, .42), bid, rz=r.normal() * .12, pah=.03))
    L += [silindir((0, -.95, 1.42), .16, 1.1, mal('branda', (.13, .12, .08), .95, 0, .5), 'x'), kutu((.5, -1.2, 1.35), (.4, .5, .25), mal('cuval', (.22, .17, .10), .95, 0, .4), pah=.1)]
    t = bpy.ops.mesh.primitive_torus_add(major_radius=.19, minor_radius=.014, location=(-.35, .15, 1.08), rotation=(-.9, 0, 0)); o = bpy.context.object; o.data.materials.append(M['siyah']); L += [o, cubuk((-.35, .15, 1.08), (-.35, .35, .85), .015, M['celik'])]
    for px, py, pz in ((.36, .38, 1.12), (0, -.68, 1.0)):
        L += [cubuk((px, py, pz - .3), (px, py, pz + .30), .025, M['celik'])]
        for d in (-.10, .10): L += [kutu((px + d, py + .05, pz + .36), (.07, .55, .09), M['celik'], pah=.01), silindir((px + d, py + .62, pz + .37), .016, .62, M['celik'], 'y'), silindir((px + d, py + .05, pz + .44), .13, .05, M['celik'], pah=.01), cubuk((px + d, py - .2, pz + .33), (px + d, py - .28, pz + .22), .015, M['ahsap'])]
    return birlestir(L, 'cip')
# ------------------------------------------------------------------ uçaklar, burun +Y
def kanat(kok, uc, ck, cu, kal, mat, dik=False, ok=0):
    """kök/uç konumu (hücum kenarı), veter; NACA benzeri kesit"""
    n = 16; t = np.linspace(0, 1, n); y = 5 * (.2969 * np.sqrt(t) - .126 * t - .3516 * t ** 2 + .2843 * t ** 3 - .1036 * t ** 4); S = []
    for f in (0, .5, .93, 1):
        p = np.array(kok) * (1 - f) + np.array(uc) * f; c = ck * (1 - f) + cu * f; k = kal
        if f == 1: p = p + np.array([0, -c * .22, 0]); c *= .55; k *= .3
        up = [(-(a * c), b * c * k) for a, b in zip(t, y)]; al = [(-(a * c), -b * c * k * .7) for a, b in zip(t[::-1], y[::-1])]; S.append([(p[0] + (h if dik else 0), p[1] + a, p[2] + (0 if dik else h)) for a, h in up + al[1:-1]])
    return loft('kn', S, mat)
def elips(y, rx, rz, z, n=28, kose=2.0): return [(rx * np.sign(math.cos(a)) * abs(math.cos(a)) ** (2 / kose), y, z + rz * np.sign(math.sin(a)) * abs(math.sin(a)) ** (2 / kose)) for a in np.linspace(0, 2 * pi, n, endpoint=False)]
def motor(p, r, boy, mat, M, kol=3, don=.4, disk=True):
    L = [silindir((p[0], p[1] - boy / 2, p[2]), r * .72, boy, mat, 'y', 28, r2=r, pah=.02), silindir((p[0], p[1] + .01, p[2]), r * .8, .02, M['siyah'], 'y', 28), kure((p[0], p[1] + .22, p[2]), (r * .22, .28, r * .22), M['celik'], 16)]
    if disk:
        d = mal('pervane', (.02, .02, .02), .5, 0, 0, kab=0, gec=.13); L.append(silindir((p[0], p[1] + .28, p[2]), r * 2.35, .01, d, 'y', 48))
    for i in range(kol if not disk else 0): a = don + i * 2 * pi / kol; L.append(kutu((p[0] + math.cos(a) * r * 1.2, p[1] + .28, p[2] + math.sin(a) * r * 1.2), (r * 2.3, .05, .20), M['celik'], ry=-a, pah=.02))
    return L
def c47(serit=True, disk=True):
    M = gmal(); m = M['od']; g = mal('acikgri', (.30, .32, .33), .6, .1, .3); L = []; S = [(9.6, .05, .05, -.15), (9.3, .42, .45, -.12), (8.4, .80, .95, -.02), (7.0, 1.12, 1.25, .05), (4.5, 1.25, 1.32, .1), (-1, 1.25, 1.32, .1), (-4, 1.02, 1.12, .25), (-7, .58, .70, .55), (-9.4, .12, .22, .85)]
    L.append(loft('gv', [elips(*q) for q in S], m)); L += [kutu((0, 7.55, 1.02), (1.35, .9, .42), M['cam'], rx=.42, pah=.1)]
    for x in (-1, 1):
        L += [kanat((x * .4, 3.6, -.75), (x * 4.4, 3.6, -.75), 4.3, 4.2, .16, m), kanat((x * 4.3, 3.6, -.76), (x * 14.4, .7, .15), 4.2, 1.7, .14, m), kanat((x * .1, -6.7, .75), (x * 4.0, -7.7, .80), 2.4, 1.2, .10, m)] + motor((x * 2.85, 5.6, -.55), .74, 2.6, m, M, disk=disk) + [loft('n', [elips(y, r, r, -.6 + z) + [] for y, r, z in ((3.2, .74, 0), (1, .6, -.1), (-.8, .15, .0))], m)]
        L[-1].location.x = x * 2.85
        if serit:
            for i in range(5): X = x * (5.6 + i * .6); o = kutu((X, 1.35 - i * .06, -.62 + i * .053), (.6, 3.9, .02), M['beyaz'] if i % 2 == 0 else M['siyah'], pah=0); z = kutu((X, 1.35 - i * .06, -1.04 + i * .06), (.6, 3.3, .02), M['beyaz'] if i % 2 == 0 else M['siyah'], pah=0); L += [z, o]
        L += [kutu((x * 1.245, 3.6 - i * 1.1, .42), (.04, .42, .36), M['cam'], pah=.02) for i in range(7)]
    if serit: L += [loft('s', [elips(-2.2 - i * .6 + d, 1.19 - .055 * i + (0 if d else .0), 1.27 - .045 * i, .17 + .03 * i) for d in (0, -.6)], M['beyaz'] if i % 2 == 0 else M['siyah']) for i in range(5)]
    L += [kanat((0, -5.6, .9), (0, -7.9, 3.9), 3.6, 1.5, .09, m, True), kutu((1.26, -2.6, .15), (.04, 1.7, 1.5), M['siyah'])]; return birlestir(L, 'c47')
def ju52(yanik=False):
    M = gmal(); m = mal('jugri', (.16, .165, .12), .6, .2, .5, (.24, .20, .13), 1.2); k = mal('jual', (.35, .30, .19), .65, .1, .5, (.2, .16, .1), 1.2); L = []
    S = [(8.2, .55, .55, .0), (7.4, .75, .95, .05), (6.2, .82, 1.25, .1), (5, .82, 1.25, .1), (-2, .82, 1.22, .1), (-6, .5, .8, .35), (-8.8, .12, .3, .6)]; L.append(loft('gv', [elips(*q, kose=5) for q in S], k)); L += [kutu((0, 6.1, 1.35), (1.3, 1.3, .5), M['cam'], pah=.12)]
    for i in range(46): y = 5.2 - i * .24; w = np.interp(y, [-8.8, -6, -2, 9], [.12, .5, .82, .82]); h = np.interp(y, [-8.8, -6, -2, 9], [.3, .8, 1.22, 1.25]); zc = np.interp(y, [-8.8, -6, -2, 9], [.6, .35, .1, .1]); L += [kutu((x * (w + .005), y, zc), (.02, .05, h * 1.7), k, pah=0) for x in (-1, 1)]
    for x in (-1, 1):
        L += [kanat((x * .4, 3.4, -.75), (x * 14.6, .9, .65), 4.6, 2.0, .15, m), kanat((x * .1, -6.6, .7), (x * 4.6, -7.0, .7), 2.2, 1.7, .08, m)] + motor((x * 4.2, 4.9, -.35), .60, 1.6, m, M, 2, .5 + x, False) + [kutu((x * (1.5 + i * .55), 1.6 - i * .10, -.33 + i * .054), (.03, 4.2 - i * .09, .02), m, pah=0) for i in range(22)]
        L += tekerlek((x * 2.0, 3.2, -2.35), .62, .32, M['lastik'], m) + [cubuk((x * 2.0, 3.2, -2.3), (x * 1.7, 3.0, -.9), .10, m), cubuk((x * 1.95, 3.2, -2.35), (x * .5, 3.4, -1.05), .06, m)] + [kutu((x * .83, 3.8 - i * 1.25, .45), (.03, .55, .5), M['cam'], pah=.02) for i in range(6)]
        for ek in ((x * 8, -1.95, .0),): L.append(kutu(ek, (11.6, .55, .05), m, rz=-x * .02, ry=-x * .1, pah=.02))
        # düz Balkan haçı
        for q in (-1,): L += [kutu((x * .86, -4.0, .28), (.03, .9, .2), M['siyah'], pah=0), kutu((x * .86, -4.0, .28), (.03, .2, .9), M['siyah'], pah=0)] + [kutu((x * .85, -4.0 + a * .32, .28 + b * .32), (.03, .44 if 1 else 0, .44), M['beyaz'], pah=0) for a in (-1, 1) for b in (-1, 1)][:0]
    L += motor((0, 9.1, .0), .60, 1.3, m, M, 2, 1.1, False) + [kanat((0, -5.9, .7), (0, -7.6, 3.2), 2.9, 1.9, .08, m, True)]; o = birlestir(L, 'ju52'); return o
def parasut():
    M = gmal(); k = mal('kubbe', (.40, .42, .30), .85, 0, .25, kab=0); b = k.node_tree.nodes['Principled BSDF']; b.inputs['Transmission Weight'].default_value = 0; b.inputs['Subsurface Weight'].default_value = .4; V = []; n = 28 * 4; m = 14
    for j in range(m + 1):
        t = j / m * pi * .53
        for i in range(n): a = 2 * pi * i / n; d = abs(math.sin(a * 14)); r = 4.2 * math.sin(t) * (1 + .035 * d * math.sin(t)); z = 3.1 * math.cos(t) + (.28 * (1 - d) * -1 if j == m else -.05 * (1 - d) * t); V.append((r * math.cos(a), r * math.sin(a), z + 6.2))
    o = ag('kb', V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)], k, True); q = o.modifiers.new('s', 'SOLIDIFY'); q.thickness = .02; L = [o]; ip = mal('ip', (.3, .3, .25), .9, kab=0)
    for i in range(28): a = 2 * pi * i / 28 + pi / 28; L.append(cubuk((4.17 * math.cos(a), 4.17 * math.sin(a), 6.05), (.22 * np.sign(math.cos(a)), .05 * math.sin(a), 1.95), .011, ip, 4))
    L += [cubuk((x * .22, 0, 1.97), (x * .13, 0, 1.45), .018, ip, 6) for x in (-1, 1)]; return birlestir(L, 'parasut')
# ------------------------------------------------------------------ HMS Campbeltown (kılık değiştirmiş hâli), pruva +Y, su hattı z=0
def govde_(T, g, n=56, m=13):
    """yumuşak tekne: T satırları (y, yarı genişlik, su çekimi, güverte yüksekliği, dolgunluk)"""
    from scipy.interpolate import PchipInterpolator as Pc
    f = Pc(T[:, 0], T[:, 1:]); S = []
    for y in np.linspace(T[0, 0], T[-1, 0], n):
        w, d, h, e = f(y); p = []
        for q in np.linspace(0, pi / 2, m): p.append((w * max(math.cos(q), 0) ** (2 / e), y, h - (h + d) * math.sin(q) ** (2 / max(e, 2)) if e >= 2 else h - (h + d) * math.sin(q) ** 1.0))
        S.append([(-x, a, b) for x, a, b in p] + [(x, a, b) for x, a, b in p[-2::-1]])
    o = loft('g', S, g, True, True); bpy.context.view_layer.objects.active = o; o.data.set_sharp_from_angle(angle=math.radians(38)); return [o]
def muhrip():
    M = gmal(); g = mal('muhgri', (.20, .215, .23), .6, .1, .5, (.11, .08, .06), .5); L = []; S = []
    T = np.array([(-47, 1.5, .5, 2.6, 2.6), (-44, 3.1, 1.6, 2.6, 3), (-30, 4.3, 2.4, 2.7, 4.2), (-5, 4.7, 2.7, 2.9, 5), (15, 4.4, 2.7, 3.5, 4.2), (30, 3.2, 2.6, 4.4, 2.1), (40, 1.75, 2.4, 5.1, 1.45), (45, .75, 1.9, 5.5, 1.3), (48, .06, .4, 5.8, 1.3)])
    L += govde_(T, g); dk = lambda y: float(np.interp(y, [-47, -5, 15, 30, 40, 48], [2.6, 2.9, 3.5, 4.4, 5.1, 5.8]))
    L += [kutu((0, 21, 5.2), (6.2, 9, 2.8), g), kutu((0, 22.5, 7.6), (6.6, 5.2, 2.2), g), kutu((0, 22.5, 9.0), (7.2, 5.6, .15), g), kutu((0, 25.15, 8.1), (5.2, .06, .55), M['siyah']), kutu((0, 20.5, 9.6), (3.2, 2.6, 1.2), g), kutu((0, -18, 3.9), (4.6, 12, 2.1), g), kutu((0, 2, 3.8), (4.4, 22, 1.7), g)]
    for y, h in ((9.5, 7.4), (2.5, 6.6)):  # öndeki iki baca, eğik kesik
        V = []; n = 28
        for a in np.linspace(0, 2 * pi, n, endpoint=False): V.append((1.15 * math.cos(a), y + 1.55 * math.sin(a), 4.4))
        for a in np.linspace(0, 2 * pi, n, endpoint=False): V.append((1.05 * math.cos(a), y - .75 + 1.45 * math.sin(a), 4.4 + h + .75 * math.sin(a)))
        o = ag('b', V, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], g, True); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .12; L += [o, silindir((0, y - .6, 4.4 + h - .7), .95, .1, M['siyah'])]
    L += [cubuk((0, 17.2, 6), (0, 16.6, 22), .17, g, r2=.07), cubuk((-2.6, 16.8, 17), (2.6, 16.8, 17), .06, g), cubuk((0, 17, 15), (0, 19, 6.5), .06, g), cubuk((1.6, 14.2, 5), (0, 16.8, 15), .07, g), cubuk((-1.6, 14.2, 5), (0, 16.8, 15), .07, g), cubuk((0, 16.6, 21.5), (0, 47.5, 6), .015, M['celik'], 4), cubuk((0, 16.6, 21.5), (0, -30, 6), .015, M['celik'], 4), kutu((0, 16.8, 15.2), (1.2, 1.2, .9), g)]
    L += [silindir((0, 35, dk(35) + .5), 1.2, 1, g), kutu((0, 35.4, dk(35) + 1.6), (2.2, 1.2, 1.4), g), silindir((0, 38, dk(35) + 1.75), .10, 4.2, g, 'y')]
    for y in (-22, -12, 6, -2, 13, -30):
        for x in (-1, 1): z = 5 if y > -8 else (5 if y > -25 and y < -8 else 2.8); z = z if y != -30 else 2.8; X = x * 1.7; L += [silindir((X, y, z + .45), .8, .9, g, n=20), cubuk((X, y, z + .9), (X, y, z + 1.4), .06, M['celik']), kutu((X, y + .3, z + 1.45), (.5, .06, .7), g), cubuk((X, y - .3, z + 1.45), (X + x * .3, y + 1.6, z + 2.0), .035, M['celik'])]
    for x in (-1, 1):  # güvertedeki zırh perdeleri, küpeşte
        L += [kutu((x * 2.6, -6, 3.6), (.05, 34, 1.5), g), kutu((x * 3.3, 24, dk(24) + .5), (.05, 14, 1.2), g, rz=x * .09)]
        P = [(x * (np.interp(y, [-44, -5, 15, 30, 40, 46], [3.1, 4.7, 4.4, 3.0, 1.5, .45]) - .12), y, dk(y)) for y in np.arange(-43, 47, 1.8)]
        for a, b in zip(P[:-1], P[1:]):
            L += [cubuk(a, (a[0], a[1], a[2] + 1.05), .025, M['celik'], 5)] + [cubuk((a[0], a[1], a[2] + h), (b[0], b[1], b[2] + h), .012, M['celik'], 4) for h in (.55, 1.05)]
        L += [silindir((x * 3.0, -8 + i * 9, 5.6), .5, 1.6, M['krem'], 'y') for i in range(2)] + [kutu((x * (np.interp(38, [30, 40], [3.0, 1.5]) - .1), 38, 4.1), (.5, .9, .7), M['celik'], pah=.1)]
    L += [cubuk((0, -45, 2.6), (0, -46.5, 6.5), .05, g)]; return birlestir(L, 'muhrip')
def motorbot():
    """Fairmile B motorbotu, pruva +Y"""
    M = gmal(); g = mal('muhgri', (.20, .215, .23), .6, .1, .5, (.11, .08, .06), .5); T = np.array([(-16.5, 2.1, .7, 1.5, 3), (-8, 2.7, 1, 1.6, 3), (4, 2.7, 1.1, 1.9, 2.4), (11, 1.8, 1, 2.5, 1.7), (15.5, .55, .5, 2.9, 1.3), (17, .04, .1, 3.0, 1.3)])
    L = govde_(T, g, 34, 9) + [kutu((0, 4.2, 2.6), (2.8, 4.6, 1.6), g), kutu((0, 5.0, 3.9), (2.4, 2.2, 1.2), g), kutu((0, -5, 2.0), (2.4, 7, .9), g), cubuk((0, 2.6, 3), (0, 2.2, 9.5), .07, g), cubuk((-1, 2.4, 7.5), (1, 2.4, 7.5), .03, g), cubuk((0, 9, 2.4), (0, 9, 3.6), .15, g), cubuk((0, 8.6, 3.5), (0, 11, 4.0), .04, M['celik']), silindir((-.9, -1.5, 2.6), .35, 1.6, g, 'y'), silindir((.9, -1.5, 2.6), .35, 1.6, g, 'y')]
    return birlestir(L, 'motorbot')
# ------------------------------------------------------------------ 155 mm top, namlu +Y yükseltilmiş
def obus(yuk=32):
    M = gmal(); m = M['od']; a = math.radians(yuk); c, s = math.cos(a), math.sin(a); p = lambda t, h=0: (0, t * c - h * s, 1.45 + t * s + h * c); L = [cubuk(p(-1.2), p(2.4), .17, m, 20), cubuk(p(2.4), p(5.6), .14, m, 20, .105), cubuk(p(5.45), p(5.6), .14, m, 20), cubuk(p(-1.0, -.26), p(2.2, -.26), .12, m, 16), cubuk(p(-.6, .27), p(1.6, .27), .11, m, 16), kutu(p(-1.25), (.42, .5, .45), M['celik'], rx=a)]
    for x in (-1, 1): L += tekerlek((x * 1.0, 0, .62), .62, .28, M['lastik'], m) + [kutu((x * .36, 0, 1.2), (.10, .8, 1.0), m), kutu((x * .75, -2.2, .38), (.20, 4.6, .28), m, rz=x * .26), kutu((x * 1.4, -4.4, .25), (.7, .12, .55), m, rz=x * .26), kutu((x * .72, .35, 1.35), (.85, .03, 1.1), m, rx=-.18), cubuk((x * .25, .1, .9), (x * .2, 1.0, 1.9), .06, M['celik'])]
    L += [silindir((0, 0, .62), .10, 2.0, M['celik'], 'x'), kutu((0, 0, .8), (.8, .7, .35), m)]; return birlestir(L, 'obus')
