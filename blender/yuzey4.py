"""Yakından görülen yüzeylerin 4K dokuları: python yuzey4.py <kaynak klasörü> <çıktı klasörü> [ad ...]
Renk ve genel ton oyundaki 2K dokudan, ince ayrıntı Poly Haven'ın 4K aslından gelir; böylece görünüm aynı kalır, yalnızca keskinleşir."""
import sys, os, numpy as np
from multiprocessing import Pool
from PIL import Image, ImageFilter
Image.MAX_IMAGE_PIXELS = None
AD = dict(camur='brown_mud_02', kar='snow_02', asfalt='worn_asphalt', parke='cobblestone_floor_04', beton='concrete_floor_worn_001', cakilz='gravel_floor_02', kizil='red_sand', kaya='rock_face_03', tugla='red_brick_03', siva='worn_plaster_wall', badana='painted_plaster_wall', bduvar='concrete_wall_008', oluklu='corrugated_iron', pas='rusty_metal_02', tahta='weathered_planks', sac='metal_plate', ftugla='factory_brick', tas='rock_wall_10', kum='coast_sand_01', cim='leafy_grass', orman='forest_leaves_02')
KABART = 'tugla ftugla tas tahta parke siva badana bduvar oluklu'.split()  # kabartması da 4K olanlar: duvarlar, kapılar, döşemeler (src/assets.js DORT ile aynı)
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public', 'assets')
def yol(n, m): p = f'{A}/story/z_{n}_{m}.webp'; return p if os.path.exists(p) else f'{A}/tex/{n}_{m}.webp'
def buyut(a, N): return np.stack([np.asarray(Image.fromarray(a[..., i].astype('f4')).resize((N, N), Image.BICUBIC)) for i in range(a.shape[-1])], -1)
def bulan(a, r):  # döşenen dokuda kenarı sarmalayan yumuşatma
    F = np.fft.rfft2(a, axes=(0, 1)); n = a.shape[0]; y = np.fft.fftfreq(n)[:, None]; x = np.fft.rfftfreq(n)[None]; return np.fft.irfft2(F * np.exp(-2 * (np.pi * r) ** 2 * (x * x + y * y))[..., None], s=a.shape[:2], axes=(0, 1))
def is_(a):
    n, K, C = a; out = [n]
    for m, s in (('renk', 'Diffuse'),) + ((('normal', 'nor_gl'),) if n in KABART else ()):
        im = Image.open(f'{K}/{AD[n]}_{s}.jpg').convert('RGB').resize((4096, 4096), Image.LANCZOS); src = np.asarray(im).astype('f4'); es = np.asarray(Image.open(yol(n, m)).convert('RGB').resize((2048, 2048))).astype('f4'); kucuk = np.asarray(im.resize((2048, 2048), Image.LANCZOS)).astype('f4')
        # 2K katman aynen kalır; 4K aslının yalnızca 2K'da görünmeyen ince ayrıntısı eklenir
        alt = buyut(es, 4096); ince = src - buyut(kucuk, 4096)
        if m == 'renk': g = bulan(es, 6) / np.maximum(bulan(kucuk, 6), 4); ince = ince * buyut(np.clip(g, .3, 3), 4096)
        y = np.clip(alt + ince, 0, 255)
        if m == 'normal': v = y / 127.5 - 1; v[..., 2] = np.maximum(v[..., 2], .05); y = (v / np.linalg.norm(v, axis=-1, keepdims=True) * .5 + .5) * 255
        f = f'{C}/{os.path.basename(yol(n, m))[:-5]}4.webp'; r = Image.fromarray((y + .5).astype('u1'))
        for q in (84, 78, 72, 66):  # taneli yüzeylerde dosya büyümesin
            r.save(f, quality=q, method=4)
            if os.path.getsize(f) < 2.7e6: break
        out += [m, f'{os.path.getsize(f) / 1e6:.2f} MB', 'ince/alt std', round(float(ince.std()), 2), round(float(es.std()), 1), f'q{q}']
    print(*out, flush=True)
if __name__ == '__main__':
    K, C, *L = sys.argv[1:]
    with Pool(3) as p: p.map(is_, [(n, K, C) for n in (L or AD)], 1)
