"""Eğrelti: Poly Haven fern_02 yaprakları Blender'da kemerlenir, dip gölgesi ve taze uç rengi köşelere işlenir. ASIL: işlenmemiş models klasörü. python egrelti.py"""
import sys, os, json, math, shutil, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np, gltf
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
A = os.environ['ASIL']; gltf.OUT = os.environ['CIKTI'] + '/'; d = tempfile.mkdtemp(); j = json.load(open(A + '/egrelti.gltf.json'))
for i in j['images']: shutil.copy(f"{A}/{i['uri']}", d)
json.dump(j, open(d + '/a.gltf', 'w')); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=d + '/a.gltf')
g = gltf.G(); m = g.mat('egrelti', 'egrelti_renk.webp', 'egrelti_normal.webp', 'egrelti_orm.webp', alphaMode='MASK', alphaCutoff=.4, doubleSided=True)
for o in sorted((o for o in bpy.data.objects if o.type == 'MESH'), key=lambda o: o.name):
    me = o.data; me.calc_loop_triangles(); L = np.array([t.loops for t in me.loop_triangles]); lv = np.array([l.vertex_index for l in me.loops]); uv = np.array([tuple(u.uv) for u in me.uv_layers[0].data]); P = np.array([tuple(o.matrix_world @ v.co) for v in me.vertices]); N = np.array([tuple(c.vector) for c in me.corner_normals])
    P = np.stack([P[:, 0], P[:, 2], -P[:, 1]], 1); N = np.stack([N[:, 0], N[:, 2], -N[:, 1]], 1); r = np.hypot(P[:, 0], P[:, 2]); R = r.max(); P[:, 1] += .16 * R * np.sin(np.minimum(r / R, 1) * math.pi) - .10 * R * (r / R) ** 3 # yaprak kemeri
    tri = lv[L]; bv = BVHTree.FromPolygons(P.tolist(), tri.tolist()); D = [V((math.cos(i * 2.4) * math.sqrt(1 - y * y), y, math.sin(i * 2.4) * math.sqrt(1 - y * y))) for i, y in ((i, .1 + .88 * (i + .5) / 28) for i in range(28))]; ao = np.ones(len(P))
    for i, p in enumerate(P):
        s = 0
        for q in D:
            f, x = 1, V(p) + q * .015 * R
            for _ in range(4):
                h = bv.ray_cast(x, q, R)[0]
                if h is None: break
                f *= .72; x = h + q * .01 * R
            s += f
        ao[i] = s / 28
    t = np.clip(r / R, 0, 1); k = (.40 + .75 * ao ** .8) * (.62 + .38 * np.clip(t * 2.2, 0, 1)); C = np.clip(k[:, None] * (1 + t[:, None] ** 2 * np.array([.10, .06, -.12])), 0, 1); up = np.array([0, 1, 0]); N = N * np.where(N[:, 1:2] < 0, -1, 1) * .55 + up * .45
    key = np.round(np.concatenate([P[lv], N, uv], 1), 5); _, a, b = np.unique(key, axis=0, return_index=True, return_inverse=True); b = b.reshape(-1); U = uv[a]; U = np.stack([U[:, 0], 1 - U[:, 1]], 1); g.node(o.name, [g.prim(P[lv[a]], N[a], U, b[L], m, C=C[lv[a]])]); print(o.name, len(L), P.min(0).round(2), P.max(0).round(2), C.min().round(2), C.mean().round(2))
g.save('egrelti')
