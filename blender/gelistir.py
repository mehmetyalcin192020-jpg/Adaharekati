"""Hazır CC0 modelleri Blender'da geliştirir: python gelistir.py <liste satırı no...>  (kaynak klasörü: KAYNAK ortam değişkeni)
1) asıl yüksek ayrıntılı modelden daha dolgun bir oyun modeli çıkarır, yüzey normallerini asıldan aktarır (köşeli görünüm kaybolur)
2) Cycles ile asıl model üstünde temas gölgesi, kenar aşınması, kir ve akıntı maskelerini pişirir
3) bunları renk ve pürüzlülük dokularına işler"""
import sys, os, json, struct, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np, gltf
from gltf import *
SRC = os.environ.get('KAYNAK', '.'); OUTD = os.environ.get('CIKTI', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../public/assets/'))

# kaynak | ad | üçgen | doku | eksen | metre | tür | [parça süzgeci]   (eksen '-': ölçü ve yer aslındaki gibi kalır, nesneler adıyla ayrı durur)
LISTE = '''mg2/vintage-world-war-tank.glb tank 10500 1024 z 5.8 metal
mg2/amphibious-landing-craft.glb cikarma 10000 1024 z 24 metal
mg2/military-cargo-truck.glb kamyon 10000 1024 z 7 metal
mg2/sandbag-wall-barricade.glb torba 2200 1024 y 1.2 kumas
mg2/concrete-bunker.glb siginak 4500 1024 x 7.5 tas
mg2/destroyed-building-ruins.glb yikik1 10500 1024 y 14 tas
mg2/ruined-brick-wall.glb yikik2 6500 1024 y 4.2 tas
mg2/ruined-house.glb yikik3 9500 1024 x 10 tas
mg2/rusty-abandoned-car.glb araba 8000 1024 z 4.7 metal
mg2/rusty-abandoned-bus.glb otobus 9500 1024 z 10.5 metal
mg2/rusty-abandoned-boxcar.glb vagon1 6500 1024 y 4 metal
mg2/a-frame-canvas-tent.glb cadir 3600 1024 x 4.2 kumas
mg2/shipping-container.glb konteyner 3200 1024 y 2.6 metal
mg2/open-shipping-container.glb konteyner2 4200 1024 y 2.7 metal
mg2/port-container-crane.glb vinc 10000 1024 y 32 metal
mg2/forklift.glb forklift 7500 1024 y 2.3 metal
mg2/vintage-subway-car.glb metro 8500 1024 y 3.5 metal
mg2/vintage-wooden-freight-wagon.glb vagon2 6500 1024 y 3.7 ahsap
mg2/dead-pine-tree.glb olu_cam 3200 1024 y 8 bitki
mg2/historic-timber-log-cabin.glb kulube2 9500 1024 x 7.5 ahsap
mg2/low-poly-wooden-watchtower.glb kule 7500 1024 y 9.5 ahsap
mg2/vintage-propeller-fighter-plane.glb ucak1 9500 1024 x 11 metal
mg2/vintage-four-engine-bomber.glb ucak2 11000 1024 x 30 metal
mg2/aircraft-hangar.glb hangar 9000 1024 x 26 metal
mg2/wooden-cable-spool.glb makara 2400 1024 x 1.5 ahsap
mg2/grain-silo.glb silo 4000 1024 y 12 metal
mg2/jungle-temple-ruins.glb tapinak1 11000 1024 y 9 tas
mg2/ancient-stone-temple.glb tapinak2 11000 1024 x 13 tas
mg2/moai-stone-statue.glb heykel 4200 1024 y 4.6 tas
mg2/saguaro-cactus.glb kaktus 2400 1024 y 4.5 bitki
mg2/desert-sandstone-rock.glb kumtasi 2600 1024 x 2 tas
mg2/mine-cart.glb araba2 6000 1024 x 2 metal
mg2/metal-water-tower.glb su_kulesi 8500 1024 y 17 metal
mg2/black-steam-locomotive.glb lokomotif 12500 1024 z 13 metal
phm/concrete_road_barrier_02/concrete_road_barrier_02.gltf bariyer 1500 1024 y 1.1 tas
phm/concrete_road_barrier/concrete_road_barrier.gltf bariyer2 1700 1024 y .85 tas
phm/covered_car/covered_car.gltf araba3 6500 1024 z 4.4 kumas
phm/street_lamp_01/street_lamp_01.gltf lamba 2600 512 y 4.6 metal
phm/rock_face_01/rock_face_01.gltf kayalik1 6000 1024 x 7 tas
phm/rock_face_02/rock_face_02.gltf kayalik2 5600 1024 x 5 tas
phm/namaqualand_cliff_02/namaqualand_cliff_02.gltf kayalik3 9000 1024 x 20 tas
phm/mountainside/mountainside.gltf kayalik4 9000 1024 y 10.5 tas
phm/dead_tree_trunk_02/dead_tree_trunk_02.gltf kutuk2 3600 1024 x 4.1 ahsap
phm/old_tyre/old_tyre.gltf lastik 2000 512 x .75 kumas
phm/wooden_military_crate/wooden_military_crate.gltf sandik3 4200 1024 x 1.3 ahsap
phm/hanging_industrial_lamp/hanging_industrial_lamp.gltf lamba2 2400 256 y 1.4 metal
phm/industrial_caged_sconce/industrial_caged_sconce.gltf lamba3 2400 256 y .45 metal sconce_c,sconce_light
phm/utility_box_02/utility_box_02.gltf pano 3200 512 y 1.25 metal
phm/metal_jerrycan_green/metal_jerrycan_green.gltf bidon 2800 512 y .5 metal
phm/trashbag/trashbag.gltf cop 1700 512 y .6 kumas
phm/boulder_01/boulder_01.gltf kaya1 5000 1024 - 0 tas
phm/namaqualand_boulder_05/namaqualand_boulder_05.gltf kaya2 4500 1024 - 0 tas
phm/wooden_crate_02/wooden_crate_02.gltf sandik1 4200 1024 - 1 ahsap
phm/old_military_crate/old_military_crate.gltf sandik2 6000 1024 - 1 ahsap _a
phm/barrel_03/barrel_03.gltf varil 1473 1024 - 0 metal
phm/propane_tank/propane_tank.gltf tup 5200 1024 - 0 metal
phm/namaqualand_stones_01/namaqualand_stones_01.gltf cakil 260 512 - 0 tas
phm/dry_branches_medium_01/dry_branches_medium_01.gltf dal 900 512 - 0 ahsap
phm/dead_quiver_trunk/dead_quiver_trunk.gltf kutuk 3400 1024 - 0 ahsap
mg/bamboo-hut.glb kulube 18000 2048 - 0 ahsap'''.split('\n')

def kaynak_dokular(src):
    if src.endswith('.glb'):
        b = open(src, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); o = 28 + n
        def im(i): v = j['bufferViews'][j['images'][i]['bufferView']]; k = o + v.get('byteOffset', 0); return Image.open(io.BytesIO(b[k:k + v['byteLength']]))
    else: j = json.load(open(src)); d = os.path.dirname(src); im = lambda i: Image.open(os.path.join(d, j['images'][i]['uri']))
    def t(x):
        if not x: return None
        q = j['textures'][x['index']]; return im(q.get('source', q.get('extensions', {}).get('EXT_texture_webp', {}).get('source')))
    return {m.get('name') or str(i): dict(base=t(m['pbrMetallicRoughness'].get('baseColorTexture')), orm=t(m['pbrMetallicRoughness'].get('metallicRoughnessTexture')), normal=t(m.get('normalTexture'))) for i, m in enumerate(j['materials'])}
def sec(*L):
    bpy.ops.object.select_all(action='DESELECT')
    for o in L: o.select_set(True)
    bpy.context.view_layer.objects.active = L[0]
def duzenle(f, **k): bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); f(**k); bpy.ops.object.mode_set(mode='OBJECT')

def maske_malzemesi(boy, kod, imgs, ad):
    """kod 0: R gölge, G kenar, B yakın çukur;  kod 1: R leke gürültüsü, G akıntı, B yükseklik"""
    m = bpy.data.materials.new(ad); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); em = N.new('ShaderNodeEmission'); out = N.new('ShaderNodeOutputMaterial'); c = N.new('ShaderNodeCombineColor'); L.new(c.outputs[0], em.inputs[0]); L.new(em.outputs[0], out.inputs[0])
    if kod == 0:
        for i, d in ((0, min(1.2, boy * .16)), (2, min(.12, boy * .025))): a = N.new('ShaderNodeAmbientOcclusion'); a.samples = 8; a.inputs['Distance'].default_value = d; L.new(a.outputs['AO'], c.inputs[i])
        b = N.new('ShaderNodeBevel'); b.samples = 6; b.inputs['Radius'].default_value = min(.03, boy * .006); g = N.new('ShaderNodeNewGeometry'); d = N.new('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; L.new(b.outputs[0], d.inputs[0]); L.new(g.outputs['Normal'], d.inputs[1]); L.new(d.outputs['Value'], c.inputs[1])
    else:
        g = N.new('ShaderNodeNewGeometry')
        for i, (sx, sz, det) in enumerate(((3.2, 3.2, 7), (9, .55, 5))):
            mp = N.new('ShaderNodeMapping'); k = 5 / max(boy, 2.2); mp.inputs['Scale'].default_value = (sx * k, sx * k, sz * k); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = .62; L.new(g.outputs['Position'], mp.inputs[0]); L.new(mp.outputs[0], n.inputs['Vector']); L.new(n.outputs[0], c.inputs[i])
        s = N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'], s.inputs[0]); q = N.new('ShaderNodeMath'); q.operation = 'DIVIDE'; q.inputs[1].default_value = max(.35, min(1.1, boy * .3)); L.new(s.outputs[2], q.inputs[0]); L.new(q.outputs[0], c.inputs[2])
    t = N.new('ShaderNodeTexImage'); t.image = imgs[ad]; N.active = t; return m

sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def isle(base, orm, M0, M1, tur):
    """maskeleri renge ve pürüzlülüğe işler. Renk 0..1 sRGB, maskeler doğrusal"""
    b = base.astype(np.float32); ao, kenar, cukur = (M0[..., i:i + 1] for i in range(3)); leke, aki, yuk = (M1[..., i:i + 1] for i in range(3)); lum = b.mean(-1, keepdims=True)
    k = dict(metal=.50, ahsap=.46, tas=.44, kumas=.42, bitki=.34)[tur]; b = b * (1 - k * (1 - ao ** .8)) * (1 - .35 * (1 - cukur) * (tur != 'bitki'))
    r = m = None
    if orm is not None: orm = orm.astype(np.float32); r, m = orm[..., 1:2], orm[..., 2:3]
    if tur != 'bitki':
        kn = sm(.004, .055, 1 - kenar) * sm(.45, .8, ao) * sm(.36, .56, leke); kir = sm(.35, .95, 1 - cukur * .75 - ao * .25 + (leke - .5) * .9); yer = (1 - sm(0, 1, yuk + (leke - .5) * 1.3)) * .55
        toz = np.array([.40, .34, .26], np.float32) * (.55 + .5 * lum)
        if tur == 'metal': pas = np.array([.30, .155, .085], np.float32); b = b * (1 - kir * .55) + pas * (.6 + .8 * leke) * kir * .62; b = b * (1 - .22 * sm(.52, .7, aki)); b = b + (np.array([.60, .57, .53], np.float32) - b) * kn * .72
        else: b = b * (1 - kir * .28); b = b * (1 - .13 * sm(.5, .7, aki)); b = b + (np.clip(lum * 1.35 + .1, 0, .85) * np.array([1.02, 1, .95], np.float32) - b) * kn * (.32 if tur != 'kumas' else .14)
        b = b + (toz - b) * yer * dict(metal=.8, tas=.32).get(tur, .5)
        b = b * (.93 + .14 * leke)
        if r is not None: r = np.clip(r + kir * .16 + yer * .2 - kn * (.16 if tur == 'metal' else 0) + (leke - .5) * .16, .08, 1); m = np.clip(m * (1 - .7 * kir) * (1 - .6 * yer), 0, 1)
    if orm is not None: orm = np.concatenate([np.minimum(orm[..., :1], ao), r, m], -1)
    return np.clip(b, 0, 1), orm

def yukle(src, only, ham, metre, ax, birles):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.abspath(src))
    for o in list(bpy.data.objects):
        if o.type == 'MESH' and only and not any(k in o.name if ',' in ','.join(only) or not ham else o.name.endswith(k) and 'cloth' not in o.name for k in only): bpy.data.objects.remove(o)
    L = [o for o in bpy.data.objects if o.type == 'MESH']
    for o in L: o.data = o.data.copy()
    sec(*L)
    if not ham or birles:
        bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        if len(L) > 1: bpy.ops.object.join()
        L = [bpy.context.view_layer.objects.active]
    else:
        for o in L: sec(o); bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    for o in L: sec(o); duzenle(bpy.ops.mesh.remove_doubles, threshold=1e-5)
    if not ham:
        o = L[0]; co = np.array([v.co[:] for v in o.data.vertices]); lo, hi = co.min(0), co.max(0); k = metre / (hi - lo)['xzy'.index(ax)]; c = (lo + hi) / 2; o.data.transform(__import__('mathutils').Matrix.Scale(k, 4) @ __import__('mathutils').Matrix.Translation((-c[0], -c[1], -lo[2])))
    return sorted(L, key=lambda o: o.name)

def calis(satir):
    src, name, tri, size, ax, metre, tur, *r = satir.split(); src = os.path.join(SRC, src); tri, size, metre = int(tri), int(size) * 2, float(metre); tri = 9000 if name == 'olu_cam' else 10 ** 6 if src.startswith(os.path.join(SRC, 'mg2')) else min(tri * 4, 32000); only = r[0].split(',') if r else None; ham = ax == '-'; kl = 'models/' if ham else 'story/'; gltf.OUT = os.path.join(OUTD, kl); os.makedirs(gltf.OUT, exist_ok=True)
    L = yukle(src, only, ham, metre, ax, ham and metre == 1); I = kaynak_dokular(src); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.render.threads_mode = 'FIXED'; s.render.threads = 1; s.render.bake.use_clear = False; s.world = bpy.data.worlds.new('w')
    mats = []; [mats.append(m.name) for o in L for m in o.data.materials if m and m.name not in mats]; boy = max(max(o.dimensions) for o in L)
    # ---- maskeleri asıl modelde pişir ----
    yari = size // 2  # maskeler yarı boyda pişer, büyütülür
    R = {}; asil = {o.name: list(o.data.materials) for o in L}
    for kod in (0, 1):
        imgs = {}
        for q in mats: im = bpy.data.images.new(f'{q}|{kod}', yari, yari, float_buffer=True, is_data=True); im.generated_color = (1, 1, 1, 1) if not kod else (.5, .5, 1, 1); imgs[f'{q}|{kod}'] = im
        mm = {q: maske_malzemesi(boy, kod, imgs, f'{q}|{kod}') for q in mats}; s.cycles.samples = 12 if not kod else 1
        for o in L:
            for x in bpy.data.objects: x.hide_render = ham and metre != 1 and x is not o
            for i, m in enumerate(asil[o.name]): o.data.materials[i] = mm[m.name]
            sec(o); bpy.ops.object.bake(type='EMIT', margin=8, use_clear=False)
        for q in mats: R[q, kod] = np.array(imgs[f'{q}|{kod}'].pixels[:], np.float32).reshape(yari, yari, 4)[::-1, :, :3].repeat(2, 0).repeat(2, 1); R[q, kod] = (R[q, kod] + np.roll(R[q, kod], 1, 0) + np.roll(R[q, kod], 1, 1) + np.roll(R[q, kod], 1, (0, 1))) / 4
    # ---- dokular ----
    g = G(); gm = {}; tek = len(mats) == 1
    for i, q in enumerate(mats):
        key = q.split('.')[0]; key = key if key in I else list(I)[min(i, len(I) - 1)]; d = I[key]; sx = '' if tek else str(i); B = d['base'] or Image.new('RGB', (8, 8), (235, 225, 200)); al = B.mode == 'RGBA' and np.asarray(B)[..., 3].min() < 200; f = name + sx
        a = np.asarray(B.convert('RGBA').resize((size, size), Image.LANCZOS)).astype(np.float32) / 255; O = np.asarray(d['orm'].convert('RGB').resize((size, size), Image.LANCZOS)).astype(np.float32) / 255 if d['orm'] else None; blur = lambda x: x
        c, O = isle(a[..., :3], O, R[q, 0], R[q, 1], tur); im = Image.fromarray((c * 255).astype(np.uint8))
        if al: im.putalpha(Image.fromarray((a[..., 3] * 255).astype(np.uint8)))
        im.save(gltf.OUT + f + '_renk.webp', quality=88, method=5, **({'exact': True} if al else {}))
        gm[q] = g.mat(f, f + '_renk.webp', webp(d['normal'], f + '_normal', size, 88) if d['normal'] else None, webp(O * 255, f + '_orm', max(256, size // 2), 84) if O is not None else None, ao=ham, **({'alphaMode': 'MASK', 'alphaCutoff': .4, 'doubleSided': True} if al else {}))
    # ---- oyun modeli ----
    for o in L:
        for i, m in enumerate(asil[o.name]): o.data.materials[i] = m
        n = sum(len(p.vertices) - 2 for p in o.data.polygons); sec(o); bpy.ops.object.duplicate(); lo = bpy.context.object
        if n > tri: x = lo.modifiers.new('d', 'DECIMATE'); x.ratio = tri / n; x.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier='d')
        x = lo.modifiers.new('n', 'DATA_TRANSFER'); x.object = o; x.use_loop_data = True; x.data_types_loops = {'CUSTOM_NORMAL'}; x.loop_mapping = 'POLYINTERP_NEAREST'; bpy.ops.object.modifier_apply(modifier='n'); me = lo.data
        me.calc_loop_triangles(); T = np.array([t.loops[:] for t in me.loop_triangles]); MI = np.array([t.material_index for t in me.loop_triangles]); FN = np.repeat(np.array([t.normal[:] for t in me.loop_triangles]), 3, 0); lv = np.array([l.vertex_index for l in me.loops]); P = np.array([v.co[:] for v in me.vertices])[lv][T].reshape(-1, 3); Nn = np.array([c.vector[:] for c in me.corner_normals])[T].reshape(-1, 3); uv = np.array([u.uv[:] for u in me.uv_layers[0].data])[T].reshape(-1, 2); uv[:, 1] = 1 - uv[:, 1]
        bad = (Nn * FN).sum(1) < .25; Nn[bad] = FN[bad]; c = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1); P, Nn = c(P), c(Nn)
        if name == 'kulube': P[:, 1] -= P[:, 1].min(); uv %= 1.0000001
        sl = [m.name for m in asil[o.name]]
        for i in sorted(set(MI)):
            f = np.repeat(MI == i, 3); w, t = weld(P[f], Nn[f], uv[f]); q = sl[i]; g.node(o.name if ham and name != 'kulube' else name + ('' if tek else str(mats.index(q))), [g.prim(P[f][w], Nn[f][w], uv[f][w], t, gm[q])])
        print(name, n, '->', len(T), 'boyut', (P.max(0) - P.min(0)).round(2), 'düzeltilen normal', round(float(bad.mean()), 3), flush=True); bpy.data.objects.remove(lo)
    g.save(name)
for a in sys.argv[1:] if __name__ == '__main__' else []:
    for l in LISTE:
        if l.split()[1] == a or a == 'hepsi': calis(l)
