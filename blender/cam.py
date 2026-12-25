"""Çam ve ladin: iğneli dal Blender'da tek tek iğnelerle modellenir, Cycles ile renk + normal + saydamlık dokusuna işlenir; ağaç bu dallardan kurulur. python cam.py"""
import sys, os, math, random, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh, numpy as np, gltf
from mathutils import Vector as V, noise
from mathutils.bvhtree import BVHTree
from PIL import Image, ImageFilter
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../public/assets/'); gltf.OUT = os.environ.get('CIKTI', A + 'story/'); PI = math.pi; S = 1024; GU = .8

def dal(ad, seed, renk, dik):
    """dal dokusu: u 0..0.8 dal (dipten uca v), 0.82..1 kabuk"""
    bpy.ops.wm.read_factory_settings(use_empty=True); r = random.Random(seed); bm = bmesh.new(); cl = bm.loops.layers.float_color.new('c')
    def yuz(P, c):
        f = bm.faces.new([bm.verts.new(p) for p in P])
        for l in f.loops: l[cl] = (*c, 1)
    def ince(a, b, w, c, z):
        d = (b - a).normalized(); s = V((-d.y, d.x, z)).normalized() * w; yuz([a - s, a + s, b + s * .35, b - s * .35], c)
    def surgun(a, yon, L, w, igne, uc):
        k = max(3, int(L / .05)); p = a.copy(); d = yon.copy()
        for i in range(k):
            t = i / k; d = (d + V((r.uniform(-.05, .05), .05, 0))).normalized(); q = p + d * L / k; ince(p, q, w * (1 - t * .7), (.10, .062, .035), 0)
            for _ in range(int(igne * L / k)):
                e = p.lerp(q, r.random()); g = r.choice((-1, 1)); an = r.uniform(.45, 1.15) * g; h = V((d.x * math.cos(an) - d.y * math.sin(an), d.x * math.sin(an) + d.y * math.cos(an), r.uniform(-.25, .6))).normalized(); n = r.uniform(.030, .046) * dik * (1 - .35 * t); y = r.uniform(.6, 1.3) * (1 + .5 * max(0, t - .6)) ; c = tuple(v * y for v in renk); ince(e + V((0, 0, .002)), e + h * n, .0021, c, r.uniform(-.8, .8))
            p = q
    surgun(V((0, .0, 0)), V((0, 1, 0)), .93, .011, 520, 1)
    for i in range(23):
        t = .05 + i / 23 * .88; g = 1 if i % 2 else -1; L = .40 * (1 - t) ** .75 * (.55 + 1.1 * min(1, t * 3.2)) * r.uniform(.85, 1.1) + .05; a = r.uniform(.72, .95) * g; d = V((math.sin(a), math.cos(a), 0)); b = V((0, t * .93, 0)); L = min(L, (.385 - .0) / abs(math.sin(a))); surgun(b, d, L, .006, 620, 1)
        for j in range(int(L / .075)):
            q = b + d * (.05 + j * .075); h = 1 if j % 2 else -1; e = a + h * r.uniform(.6, .8); surgun(q, V((math.sin(e), math.cos(e), 0)), (L - .05 - j * .075) * .45 + .03, .0035, 640, 1)
    me = bpy.data.meshes.new('d'); bm.to_mesh(me); ob = bpy.data.objects.new('d', me); sc = bpy.context.scene; sc.collection.objects.link(ob); print(ad, 'dal yüzü', len(me.polygons)); m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); me.materials.append(m)
    cam = bpy.data.objects.new('k', bpy.data.cameras.new('k')); cam.data.type = 'ORTHO'; cam.data.ortho_scale = 1; cam.location = (0, .485, 2); sc.collection.objects.link(cam); sc.camera = cam; sc.render.engine = 'CYCLES'; sc.render.film_transparent = True; sc.render.resolution_x, sc.render.resolution_y = int(S * GU), S; sc.cycles.use_denoising = False; sc.view_settings.view_transform = 'Standard'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 2; sc.world = bpy.data.worlds.new('w'); N, L_ = nt.nodes, nt.links; o = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); L_.new(em.outputs[0], o.inputs[0]); T = tempfile.mkdtemp(); R = []
    c = N.new('ShaderNodeVertexColor'); c.layer_name = 'c'; ao = N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = .035; ao.samples = 6; x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = .75; L_.new(c.outputs[0], x.inputs[6]); L_.new(ao.outputs['AO'], x.inputs[7])
    g = N.new('ShaderNodeNewGeometry'); vm = N.new('ShaderNodeVectorMath'); vm.operation = 'MULTIPLY_ADD'; vm.inputs[1].default_value = vm.inputs[2].default_value = (.5, .5, .5); L_.new(g.outputs['Normal'], vm.inputs[0])
    for k, (src, smp) in enumerate(((x.outputs[2], 14), (vm.outputs[0], 6))):
        L_.new(src, em.inputs[0]); sc.cycles.samples = smp; sc.view_settings.view_transform = 'Standard' if not k else 'Raw'; sc.render.filepath = f'{T}/{k}.png'; bpy.ops.render.render(write_still=True); R.append(Image.open(f'{T}/{k}.png').convert('RGBA'))
    # saydam yerlere dalın rengini yay (uzakta açık kenar kalmasın)
    im = R[0]; a = np.asarray(im).astype(np.float32); al = a[..., 3:] / 255; col = a[..., :3]; acc = col * (al > .5); w = (al > .5).astype(np.float32)
    for s in (2, 5, 12, 30, 80):
        bl = lambda z: np.stack([np.asarray(Image.fromarray(np.clip(z[..., i], 0, 255).astype(np.uint8)).filter(ImageFilter.BoxBlur(s))) for i in range(z.shape[-1])], -1).astype(np.float32); q, qw = bl(col * (al > .5)), bl((al > .5) * 255.) / 255; add = (w == 0) & (qw > .03); acc = np.where(add, np.minimum(255, q / np.maximum(qw, .03)), acc); w = np.maximum(w, add)
    acc = np.where(w == 0, np.array([renk]) ** (1 / 2.2) * 200, acc); nm = np.asarray(R[1]).astype(np.float32)[..., :3]; nm = np.where(al > .4, nm, np.array([128, 128, 255])); al2 = np.clip(al * 1.5, 0, 1); W = int(S * GU)
    kb = np.asarray(Image.open(A + 'tex/kabuk_renk.webp').convert('L').resize((S - W, S))).astype(np.float32)[..., None] / 255; kb = kb * np.array([118, 92, 72]) * (1.15 if ad == 'cam1' else .95); kn = np.asarray(Image.open(A + 'tex/kabuk_normal.webp').convert('RGB').resize((S - W, S)))
    F = np.zeros((S, S, 4), np.float32); F[:, :W, :3] = acc; F[:, :W, 3:] = al2 * 255; F[:, W:, :3] = kb; F[:, W:, 3] = 255; Image.fromarray(np.clip(F, 0, 255).astype(np.uint8)).save(f'{gltf.OUT}{ad}_renk.webp', quality=84, method=6, exact=True); NM = np.zeros((S, S, 3), np.float32); NM[:, :W] = nm * .6 + np.array([128, 128, 255]) * .4; NM[:, W:] = kn; gltf.webp(NM, ad + '_normal', 512, 82); print('doluluk', round(float(al2.mean()), 2))
    gltf.webp(np.full((8, 8, 3), (255, 200, 0)), ad + '_orm', 8)

def agac(ad, seed, H, RAD, kat, dus, us):
    r = random.Random(seed); P, Nn, U, C, T = [], [], [], [], []; lean = r.uniform(-.12, .12)
    def ekle(p, n, u, c): P.append(tuple(p)); Nn.append(tuple(V(n).normalized())); U.append(u); C.append(c); return len(P) - 1
    ek = lambda y: V((lean * (y / H) ** 2, y, .06 * math.sin(y * .8)))
    G = []
    for i in range(9): # gövde
        t = i / 8; y = H * .97 * t - .1; R = .17 * (1 - t) ** .85 + .012 + .10 * math.exp(-t * 14); G.append([ekle(ek(max(y, 0)) + V((math.cos(j / 7 * 2 * PI) * R, y - max(y, 0), math.sin(j / 7 * 2 * PI) * R)), (math.cos(j / 7 * 2 * PI), .1, math.sin(j / 7 * 2 * PI)), (.83 + .15 * j / 7, y / 1.6), .85) for j in range(8)])
    for a, b in zip(G, G[1:]):
        for j in range(7): T += [(a[j], b[j], a[j + 1]), (a[j + 1], b[j], b[j + 1])]
    def yelpaze(y, az, L, el, w, k=4):
        o = ek(y); ca, sa = math.cos(az), math.sin(az); rows = []; x, q, e = .02, 0, el; roll = r.uniform(-.3, .3); tn = r.uniform(.86, 1.1); g = r.choice((0, 1))
        for i in range(k + 1):
            t = i / k; row = []
            for s in (-1, 0, 1):
                W = s * w * .5; dy = -abs(s) * w * .16 * (1 - .3 * t) + W * roll * .35; lx, ly = x - math.sin(e) * dy, q + math.cos(e) * dy; p = o + V((lx * ca - W * sa, ly, lx * sa + W * ca)); d = V((p.x - o.x, 0, p.z - o.z)); d = d.normalized() if d.length > .01 else V((ca, 0, sa)); n = V((0, 1, 0)) * .8 + d * .55 + V((-sa, 0, ca)) * s * .3
                row.append(ekle(p, n, (((s if g else -s) * .5 + .5) * GU * .985 + .004, 1 - (.012 + t * .975)), tn * (.42 + .58 * min(1, (x / max(.6, RAD * (1 - y / H) + .3)) * 1.05))))
            rows.append(row); x += math.cos(e) * L / k; q += math.sin(e) * L / k; e += dus / k
        for a, b in zip(rows, rows[1:]):
            for j in (0, 1): T.append((a[j], b[j], a[j + 1])); T.append((a[j + 1], b[j], b[j + 1]))
    az = 0
    for i in range(kat):
        t = i / (kat - 1); y = H * (.09 + .85 * t ** .92); L = RAD * (1 - t) ** us * r.uniform(.9, 1.08) + .30; n = 7 if t < .45 else 6 if t < .75 else 4
        for j in range(n): az += 2 * PI / n + r.uniform(-.2, .2); yelpaze(y + r.uniform(-.13, .13), az, L * r.uniform(.82, 1.1), .28 * t + (.9 * t ** 4) - (.10 if t < .5 else 0) - dus * .15, L * .74 + .12, 4 if t < .6 else 3)
        az += .5
    for j in range(3): yelpaze(H * .93, j * 2.1, .62, 1.25, .34, 3)
    # gövdeye yakın dallar koyu; BVH ile üstten kapananlar da koyulaşır
    bv = BVHTree.FromPolygons(P, T); D = [V((math.cos(i * 2.4) * math.sqrt(1 - y * y), y, math.sin(i * 2.4) * math.sqrt(1 - y * y))) for i, y in ((i, .12 + .86 * (i + .5) / 22) for i in range(22))]; c = []
    for p, k in zip(P, C):
        s = 0
        for d in D:
            f, q = 1, V(p) + d * .06
            for _ in range(4):
                h = bv.ray_cast(q, d, 4)[0]
                if h is None: break
                f *= .66; q = h + d * .03
            s += f
        c.append([k * (.36 + .72 * (s / 22) ** .7)] * 3)
    P, Nn, U, T = map(np.array, (P, Nn, U, T)); g = gltf.G(); m = g.mat(ad, ad + '_renk.webp', ad + '_normal.webp', ad + '_orm.webp', ao=False, alphaMode='MASK', alphaCutoff=.4, doubleSided=True); g.node(ad, [g.prim(P, Nn, U, T, m, C=np.clip(np.array(c), 0, 1))]); g.save(ad); print(ad, 'üçgen', len(T), P.min(0).round(1), P.max(0).round(1))
for a in sys.argv[1:] or ('cam1', 'cam2'):
    if a == 'cam1': dal('cam1', 4, (.060, .115, .038), 1.25); agac('cam1', 6, 7.5, 2.35, 13, .25, .82)
    else: dal('cam2', 9, (.036, .085, .044), .95); agac('cam2', 12, 7.5, 2.0, 16, -.35, .95)
