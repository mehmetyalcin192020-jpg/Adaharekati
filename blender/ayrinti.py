"""Yakın ayrıntı dokusu: python ayrinti.py <kaynak klasörü> <çıktı.webp>
Taranmış betonun ve sıvanın yalnızca ince pürüzü (Poly Haven, CC0). Kırmızı ve yeşil: kabartma, mavi: açıklık-koyuluk. Kendi içinde döşenir"""
import sys, numpy as np
from PIL import Image
K, C = sys.argv[1:]; N = 1024 + 128
def oku(ad, x): return np.asarray(Image.open(f'{K}/{ad}').convert('RGB').crop((x, x, x + 2 * N, x + 2 * N)).resize((N, N), Image.LANCZOS)).astype('f4') / 255
def yuksek(a, r):  # geniş lekeler gider, tane kalır; kenarı sarmalar
    F = np.fft.fft2(a, axes=(0, 1)); y = np.fft.fftfreq(N)[:, None]; x = np.fft.fftfreq(N)[None]; g = 1 - np.exp(-2 * (np.pi * r) ** 2 * (x * x + y * y)); return np.fft.ifft2(F * g.reshape(g.shape + (1,) * (a.ndim - 2)), axes=(0, 1)).real
def dose(a, m=128):  # dikişsiz: kenar payı karşı kenarın devamıyla karışır
    for e in (0, 1):
        a = np.moveaxis(a, e, 0); w = np.linspace(0, 1, m).reshape(m, *[1] * (a.ndim - 1)); q = a[m:].copy(); k = q[-m:] * np.sqrt(1 - w) + a[:m] * np.sqrt(w); q[-m:] = k; a = np.moveaxis(np.roll(q, m // 2, 0), 0, e)
    return a
n = yuksek(oku('concrete_floor_worn_001_nor_gl.jpg', 300), 14)[..., :2] + .8 * yuksek(oku('painted_plaster_wall_nor_gl.jpg', 900), 10)[..., :2]; l = yuksek(oku('concrete_floor_worn_001_Diffuse.jpg', 300).mean(-1), 14) + .6 * yuksek(oku('coast_sand_01_Diffuse.jpg', 700).mean(-1), 8)
a = dose(np.dstack([n, l])); a /= a.std((0, 1)); a = np.clip(.5 + a * .13, 0, 1); im = Image.fromarray((a * 255 + .5).astype('u1')); assert im.size == (1024, 1024); im.save(C, quality=90, method=6)
