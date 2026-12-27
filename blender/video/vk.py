"""Tanıtım videoları için ortak sahne kiti: Poly Haven indirici, malzeme, arazi, serpiştirme, render.
Oyunun modellerini, dokularını ya da görüntülerini kullanmaz."""
import bpy, os, json, math, urllib.request, time, sys
import numpy as np
from mathutils import Vector, Matrix, Euler
W = os.environ.get('CALISMA', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'calisma')); PH = W + '/ph'
BOY = int(os.environ.get('BOY', 1440)); BUYUK = {'2k': '4k', '4k': '8k'} if BOY > 1080 else {}  # resim yüksekliği; büyük boyda doku ve gökyüzü de bir kademe büyür
R = np.random.default_rng(7)
def _get(u):
    for k in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'blender-asset-script/1.0'}), timeout=60).read()
        except Exception as e: er = e; time.sleep(2)
    raise er
def _files(ad):
    p = f'{PH}/f_{ad}.json'
    if not os.path.exists(p): open(p, 'wb').write(_get('https://api.polyhaven.com/files/' + ad))
    return json.load(open(p))
def _dl(u, p):
    if not os.path.exists(p): os.makedirs(os.path.dirname(p), exist_ok=True); b = _get(u); open(p, 'wb').write(b)
    return p
def hdri(ad, res='2k'): res = BUYUK.get(res, res); return _dl(_files(ad)['hdri'][res]['hdr']['url'], f'{PH}/{ad}_{res}.hdr')
def tex(ad, res='2k'):
    f = _files(ad); o = {}; res = BUYUK.get(res, res)
    for k, n in (('Diffuse', 'd'), ('diffuse', 'd'), ('nor_gl', 'n'), ('Rough', 'r'), ('Displacement', 'h')):
        if k in f and n not in o:
            q = f[k].get(res) or f[k][sorted(f[k])[0]]; t = 'jpg' if 'jpg' in q else 'png'; o[n] = _dl(q[t]['url'], f'{PH}/{ad}/{ad}_{n}_{res}.{t}')
    return o
def ph_model(ad, res='1k'):
    """Poly Haven modelini içeri alır, tek ağ hâlinde gizli bir ana kopya döndürür"""
    if ad in bpy.data.objects: return bpy.data.objects[ad]
    g = _files(ad)['gltf'][res]['gltf']; d = f'{PH}/m_{ad}'; p = _dl(g['url'], f'{d}/{ad}.gltf')
    for k, v in g['include'].items(): _dl(v['url'], f'{d}/{k}')
    on = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=p); yeni = [o for o in bpy.data.objects if o not in on]
    ms = [o for o in yeni if o.type == 'MESH']
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in ms: o.select_set(True)
    bpy.context.view_layer.objects.active = ms[0]
    if len(ms) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for x in yeni:
        try:
            if x != o: bpy.data.objects.remove(x)
        except ReferenceError: pass
    o.name = ad; o.location = (0, 0, -9999); return o
def ph_parcalar(ad, res='1k'):
    """Modeli parçalarına ayrı ayrı alır (kendi yerinde değil, her biri kendi kökünde)"""
    g = _files(ad)['gltf'][res]['gltf']; d = f'{PH}/m_{ad}'; p = _dl(g['url'], f'{d}/{ad}.gltf')
    for k, v in g['include'].items(): _dl(v['url'], f'{d}/{k}')
    on = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=p); o = [x for x in bpy.data.objects if x not in on and x.type == 'MESH']
    for x in o:
        mw = x.matrix_world.copy(); mw.translation = 0, 0, 0; x.parent = None; x.data.transform(mw); x.matrix_world = Matrix.Translation((0, 0, -9999))
    return o
def temiz(eevee=False):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
    bpy.ops.preferences.addon_enable(module='cycles')
    s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.max_bounces = 5; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 2; c.transparent_max_bounces = 12; c.volume_bounces = 0
    c.caustics_reflective = c.caustics_refractive = False; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_prefilter = 'FAST'; c.sample_clamp_indirect = 4; c.use_adaptive_sampling = True
    s.render.use_persistent_data = True; s.view_settings.view_transform = 'AgX'; s.render.fps = 24
    s.world = bpy.data.worlds.new('W'); return s
def gok(ad, guc=1, don=0, res='2k', renk=None, goster=True):
    w = bpy.context.scene.world; n = w.node_tree.nodes; l = w.node_tree.links; n.clear()
    t = n.new('ShaderNodeTexEnvironment'); t.image = bpy.data.images.load(hdri(ad, res)); m = n.new('ShaderNodeMapping'); m.inputs['Rotation'].default_value[2] = math.radians(don); c = n.new('ShaderNodeTexCoord')
    b = n.new('ShaderNodeBackground'); o = n.new('ShaderNodeOutputWorld'); b.inputs[1].default_value = guc; l.new(c.outputs['Generated'], m.inputs[0]); l.new(m.outputs[0], t.inputs[0])
    if renk:
        x = n.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; x.inputs[7].default_value = (*renk, 1); l.new(t.outputs[0], x.inputs[6]); l.new(x.outputs[2], b.inputs[0])
    else: l.new(t.outputs[0], b.inputs[0])
    l.new(b.outputs[0], o.inputs[0])
def gunes(yon, guc, renk=(1, .95, .88), aci=1):
    """yon: (azimut°, yükseklik°) güneşin bulunduğu yer"""
    d = bpy.data.lights.new('gunes', 'SUN'); d.energy = guc; d.color = renk; d.angle = math.radians(aci); o = bpy.data.objects.new('gunes', d); a, e = map(math.radians, yon)
    v = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); o.rotation_euler = v.to_track_quat('Z', 'Y').to_euler(); bpy.context.collection.objects.link(o); return o
def isik(p, guc, renk=(1, .6, .3), r=.3, tur='POINT', hedef=None, aci=20, yumus=.2):
    d = bpy.data.lights.new('l', tur); d.energy = guc; d.color = renk; d.shadow_soft_size = r; o = bpy.data.objects.new('l', d); o.location = p
    if tur == 'SPOT': d.spot_size = math.radians(aci); d.spot_blend = yumus
    if hedef is not None: o.rotation_euler = (Vector(hedef) - Vector(p)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.collection.objects.link(o); return o
def mal(ad, renk=(.5, .5, .5), pur=.7, met=0, kir=0, kirrenk=(.05, .04, .03), olcek=3, isi=None, gec=1, kab=.15, spec=.5):
    """Yalın malzeme: yordamsal leke, kir ve pürüz"""
    if ad in bpy.data.materials: return bpy.data.materials[ad]
    m = bpy.data.materials.new(ad); n = m.node_tree.nodes; l = m.node_tree.links; p = n['Principled BSDF']; p.inputs['Base Color'].default_value = (*renk, 1); p.inputs['Roughness'].default_value = pur; p.inputs['Metallic'].default_value = met; p.inputs['Specular IOR Level'].default_value = spec
    c = n.new('ShaderNodeTexCoord'); g = n.new('ShaderNodeNewGeometry')
    if kir or kab:
        t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = olcek; t.inputs['Detail'].default_value = 8; t.inputs['Roughness'].default_value = .65; l.new(c.outputs['Object'], t.inputs['Vector'])
        r = n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .42; r.color_ramp.elements[1].position = .68; l.new(t.outputs[0], r.inputs[0])
        k = n.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = kir; l.new(r.outputs[0], k.inputs[0])
        x = n.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[6].default_value = (*renk, 1); x.inputs[7].default_value = (*kirrenk, 1); l.new(k.outputs[0], x.inputs[0]); l.new(x.outputs[2], p.inputs['Base Color'])
        if kab:
            b = n.new('ShaderNodeBump'); b.inputs['Strength'].default_value = kab; b.inputs['Distance'].default_value = .02; t2 = n.new('ShaderNodeTexNoise'); t2.inputs['Scale'].default_value = olcek * 9; t2.inputs['Detail'].default_value = 5; l.new(c.outputs['Object'], t2.inputs['Vector']); l.new(t2.outputs[0], b.inputs['Height']); l.new(b.outputs[0], p.inputs['Normal'])
    if isi: p.inputs['Emission Color'].default_value = (*isi[:3], 1); p.inputs['Emission Strength'].default_value = isi[3]
    if gec < 1: p.inputs['Alpha'].default_value = gec
    return m
def malt(ad, tx, olcek=1, renk=None, carp=1, pur=None, islak=0, res='2k', kutu=False, yer=.03, oran=None):
    """Poly Haven dokulu malzeme. kutu: nesne koordinatlı üç yönlü kaplama; islak: su birikintisi/parlaklık; oran: ikinci doku (ad, ölçek, eşik)"""
    if ad in bpy.data.materials: return bpy.data.materials[ad]
    m = bpy.data.materials.new(ad); n = m.node_tree.nodes; l = m.node_tree.links; p = n['Principled BSDF']; c = n.new('ShaderNodeTexCoord'); g = n.new('ShaderNodeNewGeometry')
    def kat(tx, ol):
        t = tex(tx, res); mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (ol,) * 3; l.new(g.outputs['Position'] if not kutu else c.outputs['Object'], mp.inputs[0]); o = {}
        for k in t:
            i = n.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(t[k], check_existing=True)
            if k != 'd': i.image.colorspace_settings.name = 'Non-Color'
            if kutu: i.projection = 'BOX'; i.projection_blend = .25
            l.new(mp.outputs[0], i.inputs[0]); o[k] = i.outputs[0]
        return o
    a = kat(tx, olcek); col, h, ro = a['d'], a.get('h'), a.get('r')
    def mix(f, x, y, d='RGBA'):
        q = n.new('ShaderNodeMix'); q.data_type = d; i = (6, 7, 2) if d == 'RGBA' else (2, 3, 0)
        if isinstance(f, float): q.inputs[0].default_value = f
        else: l.new(f, q.inputs[0])
        for s, v in ((i[0], x), (i[1], y)):
            if isinstance(v, (tuple, float, int)): q.inputs[s].default_value = v
            else: l.new(v, q.inputs[s])
        return q.outputs[i[2]]
    if oran:
        b = kat(oran[0], oran[1]); t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = oran[3] if len(oran) > 3 else .15; t.inputs['Detail'].default_value = 9; t.inputs['Roughness'].default_value = .6; l.new(g.outputs['Position'], t.inputs['Vector'])
        r = n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = oran[2] - .06; r.color_ramp.elements[1].position = oran[2] + .06; l.new(t.outputs[0], r.inputs[0]); f = r.outputs[0]
        col = mix(f, col, b['d']); h = mix(f, h, b['h'], 'FLOAT') if h and b.get('h') else h; ro = mix(f, ro, b['r'], 'FLOAT') if ro and b.get('r') else ro
    if renk or carp != 1:
        q = n.new('ShaderNodeMix'); q.data_type = 'RGBA'; q.blend_type = 'MULTIPLY'; q.inputs[0].default_value = 1; rr = [x * carp for x in (renk or (1, 1, 1))]; q.inputs[7].default_value = (*rr, 1); l.new(col, q.inputs[6]); col = q.outputs[2]
    if islak:
        t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = .35; t.inputs['Detail'].default_value = 4; l.new(g.outputs['Position'], t.inputs['Vector']); r = n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .62 - .3 * islak; r.color_ramp.elements[1].position = .66 - .3 * islak; l.new(t.outputs[0], r.inputs[0])
        if not kutu:  # su yalnızca düz yerde birikir
            xn = n.new('ShaderNodeSeparateXYZ'); l.new(g.outputs['True Normal'], xn.inputs[0]); mr = n.new('ShaderNodeMapRange'); mr.inputs[1].default_value = .955; mr.inputs[2].default_value = .985; l.new(xn.outputs[2], mr.inputs[0]); mu = n.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; l.new(r.outputs[0], mu.inputs[0]); l.new(mr.outputs[0], mu.inputs[1]); r = mu
        q = n.new('ShaderNodeMix'); q.data_type = 'RGBA'; q.blend_type = 'MULTIPLY'; q.inputs[7].default_value = (.35, .35, .36, 1); l.new(r.outputs[0], q.inputs[0]); l.new(col, q.inputs[6]); col = q.outputs[2]
        ro = mix(r.outputs[0], ro if ro else .8, .06, 'FLOAT'); sh = r.outputs[0]
    l.new(col, p.inputs['Base Color'])
    if pur is not None: p.inputs['Roughness'].default_value = pur
    elif ro: l.new(ro, p.inputs['Roughness'])
    if h:
        b = n.new('ShaderNodeBump'); b.inputs['Distance'].default_value = yer; b.inputs['Strength'].default_value = 1; l.new(h, b.inputs['Height']); l.new(b.outputs[0], p.inputs['Normal'])
        if islak:
            i = n.new('ShaderNodeMath'); i.operation = 'SUBTRACT'; i.inputs[0].default_value = 1; l.new(sh, i.inputs[1]); l.new(i.outputs[0], b.inputs['Strength'])
    return m
def ag(ad, V, F, mat=None, puruz=False, uv=None):
    me = bpy.data.meshes.new(ad); me.from_pydata([tuple(v) for v in V] if not isinstance(V, np.ndarray) else V.tolist(), [], F if not isinstance(F, np.ndarray) else F.tolist()); me.update()
    if puruz: me.shade_smooth()
    o = bpy.data.objects.new(ad, me); bpy.context.collection.objects.link(o)
    if mat: me.materials.append(mat)
    return o
def koy(o, p, rz=0, s=1, rx=0, ry=0):
    """Ana nesnenin aynı veriyi paylaşan kopyası"""
    k = bpy.data.objects.new(o.name + '_k', o.data); k.location = p; k.rotation_euler = (rx, ry, rz); k.scale = (s,) * 3 if not hasattr(s, '__len__') else s; bpy.context.collection.objects.link(k)
    for m in o.modifiers:
        q = k.modifiers.new(m.name, m.type)
        for a in m.bl_rna.properties:
            if not a.is_readonly: setattr(q, a.identifier, getattr(m, a.identifier))
    return k
def kutu(p, b, mat=None, rz=0, pah=.02, rx=0, ry=0, ad='kutu'):
    x, y, z = (q / 2 for q in b); V = [(i * x, j * y, k * z) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]; F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    o = ag(ad, V, F, mat); o.location = p; o.rotation_euler = (rx, ry, rz)
    if pah: m = o.modifiers.new('p', 'BEVEL'); m.width = min(pah, min(b) * .45); m.segments = 2
    return o
def silindir(p, r, h, mat=None, eks='z', n=32, r2=None, pah=0, ad='sil'):
    r2 = r if r2 is None else r2; A = np.linspace(0, 2 * np.pi, n, endpoint=False); V = [(r * math.cos(a), r * math.sin(a), -h / 2) for a in A] + [(r2 * math.cos(a), r2 * math.sin(a), h / 2) for a in A]
    F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n))[::-1], tuple(range(n, 2 * n))]; o = ag(ad, V, F, mat); o.location = p
    if eks == 'x': o.rotation_euler = (0, math.pi / 2, 0)
    if eks == 'y': o.rotation_euler = (-math.pi / 2, 0, 0)
    o.data.polygons.foreach_set('use_smooth', [True] * n + [False] * 2)
    if pah: m = o.modifiers.new('p', 'BEVEL'); m.width = pah; m.segments = 2; m.limit_method = 'ANGLE'
    return o
def cubuk(a, b, r, mat=None, n=8, r2=None):
    a, b = Vector(a), Vector(b); d = b - a; o = silindir((a + b) / 2, r, d.length, mat, n=n, r2=r2); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); return o
def birlestir(L, ad):
    for o in bpy.context.selected_objects: o.select_set(False)
    dg = bpy.context.evaluated_depsgraph_get(); bpy.context.view_layer.update(); dg.update()
    for o in L:
        if o.modifiers:
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me
        elif o.data.users > 1: o.data = o.data.copy()
        o.select_set(True)
    bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); o.name = ad; return o
_P = None
def gurultu(x, y, olcek=1, okt=5, tohum=0, kaz=.5):
    """vektörel değer gürültüsü, yaklaşık -1..1"""
    global _P
    if _P is None: _P = np.random.default_rng(5).random((512, 512)) * 2 - 1
    x = np.asarray(x, float) * olcek + 37.7 * tohum; y = np.asarray(y, float) * olcek + 91.3 * tohum; o = 0; g = 1; T = 0
    for k in range(okt):
        i = np.floor(x).astype(int); j = np.floor(y).astype(int); u = x - i; v = y - j; u = u * u * u * (u * (u * 6 - 15) + 10); v = v * v * v * (v * (v * 6 - 15) + 10); P = lambda a, b: _P[(i + a) % 512, (j + b) % 512]
        o = o + g * ((P(0, 0) * (1 - u) + P(1, 0) * u) * (1 - v) + (P(0, 1) * (1 - u) + P(1, 1) * u) * v); T += g; g *= kaz; x = x * 2.03 + 11.3; y = y * 2.03 + 5.7
    return o / T * 1.6
def arazi(ad, x0, x1, y0, y1, f, mat, nx=400, ny=400, sikx=1, siky=1):
    """f(x,y) yükseklik; sik: >1 ise kameraya yakın (küçük y / orta x) sıklaşır"""
    u = np.linspace(0, 1, nx); v = np.linspace(0, 1, ny); X = x0 + (x1 - x0) * u if sikx == 1 else (x0 + x1) / 2 + (x1 - x0) / 2 * np.sign(u - .5) * np.abs(2 * u - 1) ** sikx; Y = y0 + (y1 - y0) * v ** siky; X, Y = np.meshgrid(X, Y); Z = f(X, Y)
    I = np.arange(nx * ny).reshape(ny, nx); F = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4); return ag(ad, np.stack([X, Y, Z], -1).reshape(-1, 3), F, mat, True)
def serp(o, n, alan, f=None, s=(.8, 1.2), egim=0, kosul=None, tohum=1, gom=0):
    """alan=(x0,x1,y0,y1); o tek nesne ya da liste"""
    r = np.random.default_rng(tohum); O = o if isinstance(o, list) else [o]; L = []
    for i in range(n):
        x = r.uniform(*alan[:2]); y = r.uniform(*alan[2:])
        if kosul and not kosul(x, y): continue
        z = float(f(np.array(x), np.array(y))) if f else 0; q = r.uniform(*s); L.append(koy(O[r.integers(len(O))], (x, y, z - gom * q), r.uniform(0, 6.283), q, r.normal() * egim, r.normal() * egim))
    return L
def kam(p, h, mm=35, odak=None, f=4, rulo=0):
    s = bpy.context.scene; d = bpy.data.cameras.new('kam'); d.lens = mm; d.sensor_width = 36; d.clip_end = 20000; d.clip_start = .05; o = bpy.data.objects.new('kam', d); bpy.context.collection.objects.link(o); s.camera = o; bak(o, p, h, rulo)
    if odak: d.dof.use_dof = True; d.dof.focus_distance = odak; d.dof.aperture_fstop = f
    return o
def bak(o, p, h, rulo=0):
    p, h = Vector(p), Vector(h); o.location = p; q = (h - p).to_track_quat('-Z', 'Y'); o.rotation_euler = (q @ Euler((0, 0, rulo)).to_quaternion()).to_euler()
def _boy(w, h):
    """1080p'ye göre verilen boy -> BOY; tam sayı çıkmayan 16:9 boylar bir büyük tam orana gider"""
    k = BOY / 1080; return (round(w * k), round(h * k)) if w * 9 != h * 16 or (w * k).is_integer() and (h * k).is_integer() else (w * 3 // 2, h * 3 // 2)
def ciz(yol, w=1920, h=1080, spp=64, derin=True, saydam=False, kutu_=None, gurul=.03):
    """renk (yarım duyarlı EXR, doğrusal) ve derinlik + kamera dizeyi yazar; süreyi döndürür. ONIZ=1: küçük ön izleme"""
    w, h = _boy(w, h)
    if os.environ.get('ONIZ'): yol = yol.replace('/kare/', '/oniz/'); w, h, spp = w // 3, h // 3, 30
    s = bpy.context.scene; s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100; s.cycles.samples = max(12, int(spp * float(os.environ.get('ORNEK', .5)))); s.cycles.adaptive_threshold = gurul * 1.6; s.render.film_transparent = saydam; vl = s.view_layers[0]; vl.use_pass_z = derin
    s.render.use_border = bool(kutu_); s.render.use_crop_to_border = False
    if kutu_: s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = kutu_
    im = s.render.image_settings; im.media_type = 'MULTI_LAYER_IMAGE'; im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '16'; im.exr_codec = 'DWAA'; s.render.filepath = yol + '.exr'; t = time.time(); bpy.ops.render.render(write_still=True)
    c = s.camera; json.dump(dict(m=[list(r) for r in c.matrix_world], f=c.data.lens / c.data.sensor_width * w, w=w, h=h), open(yol + '.json', 'w')); return time.time() - t
def kamyaz(yol, w=1920, h=1080):
    w, h = _boy(w, h); c = bpy.context.scene.camera; bpy.context.view_layer.update(); json.dump(dict(m=[list(r) for r in c.matrix_world], f=c.data.lens / c.data.sensor_width * w, w=w, h=h), open(yol, 'w'))
def pano(yol, p, w=1024, spp=24):
    """su yansıması için eşdikdörtgen çevre görüntüsü (+Y ortada)"""
    s = bpy.context.scene; e = s.camera; d = bpy.data.cameras.new('p'); d.type = 'PANO'; d.panorama_type = 'EQUIRECTANGULAR'; d.clip_end = 20000; o = bpy.data.objects.new('p', d); bpy.context.collection.objects.link(o); o.location = p; o.rotation_euler = (math.pi / 2, 0, 0); s.camera = o; t = ciz(yol, w, w // 2, spp, False); s.camera = e; return t
def yalniz(L):
    """yalnızca L çizilsin; geri alan işlev döndürür"""
    L = set(L); K = [(o, o.hide_render) for o in bpy.context.scene.objects if o.type in ('MESH', 'CURVE', 'FONT')]
    for o, h in K: o.hide_render = o not in L
    return lambda: [setattr(o, 'hide_render', h) for o, h in K]
def kart_ciz(yol, L, kareler, hazirla, bak_yon, gen, yuk, px=400, spp=20, uzak=60, egim=4, merkez=(0, 0, 0)):
    """Figürü saydam zemine tek tek çizer: bak_yon = kameranın baktığı azimut (0: +Y). Taban ortası = merkez. npz: k (N,H,W,4) önçarpılı doğrusal"""
    from exr import oku
    if os.environ.get('ONIZ'): kareler = list(kareler)[:1]
    g = yalniz(L); s = bpy.context.scene; e = s.camera; a, b = math.radians(bak_yon), math.radians(egim); v = Vector((math.sin(a) * math.cos(b), math.cos(a) * math.cos(b), -math.sin(b))); m = Vector(merkez) + Vector((0, 0, yuk / 2)); f = uzak * 36 / gen; k = kam(m - v * uzak, m, f); s.camera.data.sensor_fit = 'HORIZONTAL'; K = []; h = int(px * yuk / gen); t = time.time()
    for i in kareler:
        if hazirla: hazirla(i)
        ciz(yol + '_t', px, h, spp, False, True, gurul=.06); K.append(oku((yol.replace('/kare/', '/oniz/') if os.environ.get('ONIZ') else yol) + '_t.exr')[0].astype('f2'))
    if os.environ.get('ONIZ'): s.camera = e; g(); return
    np.savez_compressed(yol + '.npz', k=np.array(K), gen=gen); os.remove(yol + '_t.exr'); s.camera = e; g(); print('SURE kart', yol.split('/')[-1], len(K), round(time.time() - t, 1), flush=True)
