"""Ana binaların ışığını pişirir ve an<mekân>_<sıra>.gltf.json yazar. python anapisir.py 0_0 0_1 ... | hepsi  [--hizli] [--ham] [--resim klasör]
--ham: pişirmeden (motor denemesi için)"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, isik, yapi, anayapilar as A
from mathutils import Vector as V

def cerceve(b):
    """zemin: binanın altı boş, çevresi toprak"""
    w, d, R = b.W / 2 - .05, b.D / 2 - .05, 150; me = bpy.data.meshes.new('yer'); v = [(-R, -R), (R, -R), (R, R), (-R, R), (-w, -d), (w, -d), (w, d), (-w, d)]
    me.from_pydata([(x, y, -.02) for x, y in v], [], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); o = bpy.data.objects.new('yer', me); m = bpy.data.materials.new('zemin'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.2, .18, .15, 1); me.materials.append(m); bpy.context.scene.collection.objects.link(o)
def resim(b, yol):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 14; sc.cycles.use_denoising = False; sc.render.resolution_x, sc.render.resolution_y = 640, 400; sc.view_settings.view_transform = 'AgX'
    w = bpy.data.worlds.new('gok'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.6, .72, .95, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .9; L = bpy.data.objects.new('gunes', bpy.data.lights.new('gunes', 'SUN')); L.data.energy = 4; L.rotation_euler = (.85, .2, -.6); sc.collection.objects.link(L); cam = bpy.data.objects.new('kam', bpy.data.cameras.new('kam')); sc.collection.objects.link(cam); sc.camera = cam
    for x, y, z, c, r, k, g in b.lamps: o = bpy.data.objects.new('l', bpy.data.lights.new('l', 'POINT')); o.data.energy = k * 6; o.location = (x, y, z); o.data.shadow_soft_size = .1; sc.collection.objects.link(o)
    H = max(p[6] for p in b.plakalar); S = max(b.W, b.D); K = [((b.W * .8, -b.D / 2 - S * .95, H * .55 + 2.5), (0, 0, H * .45), 24), ((-b.W * .8, b.D / 2 + S * .9, H + 5), (0, 0, H * .4), 24)]
    for i, (p, h, f) in enumerate(K): cam.location = p; cam.rotation_euler = (V(h) - V(p)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = f; sc.render.filepath = f'{yol}/{b.name}{i}.png'; bpy.ops.render.render(write_still=True)
    cam.data.clip_start = .05; sc.view_settings.exposure = 3; ks = sorted({p[0] for p in b.plakalar})
    for i, no in enumerate(ks): # kat planı: tepeden kesit
        z = min(p[5] for p in b.plakalar if p[0] == no and p[5] == p[6]); cam.data.type = 'ORTHO'; cam.data.ortho_scale = S * 1.55; cam.location = (0, 0, z + 2.45); cam.data.clip_end = 6; cam.rotation_euler = (0, 0, 0); sc.render.filepath = f'{yol}/{b.name}k{i}.png'; bpy.ops.render.render(write_still=True)
if __name__ == '__main__':
    a = sys.argv[1:]; ad = [tuple(map(int, v.split('_'))) for v in a if '_' in v and v[0].isdigit()] or list(A.YER)
    for k in ad:
        t = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); ham = '--ham' in a or '--resim' in a
        if not ham: gok = isik.ortam(); W1 = isik.olcek(gok)
        b = A.YER[k](); b.golge = b.golge if ham else lambda me: None; b.bitir(); cerceve(b); yol = os.path.join(isik.OUT, f'an{k[0]}_{k[1]}.gltf.json')
        if '--resim' in a: resim(b, a[a.index('--resim') + 1])
        elif ham: yapi.yaz(yol, [b])
        else: D = [isik.isle(b, gok, W1)]; isik.yaz(k[0], [b], D, f'an{k[0]}_{k[1]}')
        print(k, b.name, round(time.time() - t), 'sn', flush=True)
