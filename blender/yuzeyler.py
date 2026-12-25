"""İskeletli ve elde tutulan modellerin (askerler, tüfek, kollar, el bombası) yüzeyini geliştirir: python yuzeyler.py <model> ...
Ağ ve iskelet aynen kalır; gölge, çukur kiri, kenar aşınması ve kumaş lekesi Cycles ile pişirilip dokulara işlenir. ASIL: işlenmemiş dokuların klasörü."""
import sys, os, json, shutil, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from PIL import Image
from gelistir import maske_malzemesi, sm, sec
ASIL, CIKTI = os.environ['ASIL'], os.environ['CIKTI']
def isle(b, O, M0, M1, tur):
    ao, ken, cuk = (M0[..., i:i + 1] for i in range(3)); leke, aki, yuk = (M1[..., i:i + 1] for i in range(3)); lum = b.mean(-1, keepdims=True); r, m = O[..., 1:2], O[..., 2:3]
    if tur == 'yuz': b = b * (1 - .22 * (1 - ao)) * (1 - .16 * (1 - cuk)); return b, O
    if tur == 'asker':
        b = b * (1 - .34 * (1 - ao)) * (1 - .30 * (1 - cuk)); kir = sm(.45, 1, 1 - cuk * .7 - ao * .3 + (leke - .5) * .9); ust = sm(.004, .05, 1 - ken) * sm(.5, .85, ao); toz = np.array([.42, .35, .26]) * (.5 + .6 * lum)
        b = b * (1 - .22 * kir); b = b + (np.minimum(lum * 1.5 + .06, .8) * np.array([1.03, 1, .94]) - b) * ust * .22; yer = (1 - sm(0, .55, yuk + (leke - .5) * .7)); b = b + (toz - b) * yer * .55; b = b * (.9 + .2 * leke) * (1 - .1 * sm(.55, .7, aki)); r = np.clip(r + .12 * kir + .12 * yer + (leke - .5) * .14, .1, 1)
    else:
        ust = sm(.003, .05, 1 - ken) * sm(.35, .8, ao) * sm(.36, .55, leke); kir = sm(.4, 1, 1 - cuk + (leke - .5) * .6); b = b * (1 - .24 * (1 - ao)) * (1 - .3 * kir); b = b + (np.array([.56, .54, .51]) * (.45 + .55 * m) + b * .55 * (1 - m) - b) * ust * .42; r = np.clip(r + .14 * kir - .10 * ust + (leke - .5) * .16, .08, 1)
    return b, np.concatenate([np.minimum(O[..., :1], .35 + .65 * ao), r, m], -1)
for n in sys.argv[1:]:
    d = tempfile.mkdtemp(); j = json.load(open(f'{ASIL}/{n}.gltf.json'))
    for i in j['images']: shutil.copy(f"{ASIL}/{i['uri']}", d)
    json.dump(j, open(f'{d}/a.gltf', 'w')); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{d}/a.gltf'); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.render.threads_mode = 'FIXED'; s.render.threads = 1; s.world = bpy.data.worlds.new('w'); L = [o for o in bpy.data.objects if o.type == 'MESH' and len(o.data.materials) and o.data.uv_layers]; J = {m['name']: m for m in j['materials']}; mats = []; [mats.append(m.name) for o in L for m in o.data.materials if m.name not in mats]; asil = {o.name: [m.name for m in o.data.materials] for o in L}
    zs = [(o.matrix_world @ __import__('mathutils').Vector(q)).z for o in L for q in o.bound_box]; boy = max(zs) - min(zs) if n in ('rusher', 'gunner', 'heavy', 'boss') else max(max(o.dimensions) for o in L); R = {}; S = 1024
    for kod in (0, 1):
        im = {}
        for q in mats: x = bpy.data.images.new(f'{q}|{kod}', S, S, float_buffer=True, is_data=True); x.generated_color = (1, 1, 1, 1) if not kod else (.5, .5, 1, 1); im[f'{q}|{kod}'] = x
        M = {q: maske_malzemesi(boy, kod, im, f'{q}|{kod}') for q in mats}; s.cycles.samples = 14 if not kod else 1
        for o in L:
            for i, q in enumerate(asil[o.name]): o.data.materials[i] = M[q]
            sec(o); bpy.ops.object.bake(type='EMIT', margin=6, use_clear=False)
        for q in mats: R[q, kod] = np.array(im[f'{q}|{kod}'].pixels[:], np.float32).reshape(S, S, 4)[::-1, :, :3]
    U = lambda t: j['images'][j['textures'][t['index']]['source']]['uri']
    for q in mats:
        if q.startswith('kumas'): continue # döşenen doku, pişirilmez
        m = J[q.split('.')[0]]; p = m['pbrMetallicRoughness']; f = U(p['baseColorTexture']); im = Image.open(f'{ASIL}/{f}'); a = np.asarray(im.convert('RGBA')).astype(np.float32) / 255; h, w = a.shape[:2]; o = U(p['metallicRoughnessTexture']) if 'metallicRoughnessTexture' in p else None; O = np.asarray(Image.open(f'{ASIL}/{o}').convert('RGB').resize((w, h))).astype(np.float32) / 255 if o else np.ones((h, w, 3), np.float32)
        z = lambda A: np.stack([np.asarray(Image.fromarray(A[..., i]).resize((w, h), Image.BILINEAR)) for i in range(3)], -1); tur = 'yuz' if 'yuz' in f or q.startswith('ten') else 'asker' if boy > 1 else 'silah'
        c, O2 = isle(a[..., :3], O, z(R[q, 0]), z(R[q, 1]), tur); r = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8))
        if im.mode == 'RGBA': r.putalpha(im.split()[3])
        r.save(f'{CIKTI}/{f}', quality=84, method=6, exact=True)
        if o and tur != 'yuz': k = Image.open(f'{ASIL}/{o}').size; Image.fromarray((np.clip(O2, 0, 1) * 255).astype(np.uint8)).resize(k, Image.LANCZOS).save(f'{CIKTI}/{o}', quality=80, method=6)
        print(n, q, f, tur, w, flush=True)
