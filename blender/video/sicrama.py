"""Su fışkırması: binlerce damlanın balistik izi, yoğunlukla saydamlaşır -> fx_su.npz (mermi düşüşü), fx_serpinti.npz (pruva)"""
import numpy as np, os
from scipy.ndimage import gaussian_filter as gf
W = os.environ.get('CALISMA', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'calisma'))
def yap(ad, N, w, h, hiz, tohum, yan=0):
    r = np.random.default_rng(tohum); n = 90000; J = r.integers(0, 26, n); jx = r.normal(size=26) * .16; jv = r.uniform(.35, 1, 26) ** 1.2; q = r.random(n) ** .55; vx = (jx[J] * (1.1 - .5 * jv[J]) + r.normal(size=n) * .035) * hiz + yan; vy = jv[J] * q * hiz * (1 + r.normal(size=n) * .06); t0 = r.random(n) ** 2 * .22; b = r.uniform(.25, 1.3, n); k = r.uniform(.3, 1.5, n); K = []
    for f in range(N):
        a = np.zeros((h, w), 'f4')
        for s in range(3):
            t = np.maximum((f + s / 3) / 24 - t0, 0); e = (1 - np.exp(-b * t)) / b; x = vx * e; y = vy * e - 4.9 * t * t * .85; m = (y > 0) & (t > 0); X = (w / 2 + x[m] * w / 1.6).astype(int); Y = (h - 2 - y[m] * w / 1.6).astype(int); i = (X >= 0) & (X < w) & (Y >= 0) & (Y < h); np.add.at(a, (Y[i], X[i]), k[m][i])
        a = .45 * gf(a, .7) + .55 * gf(a, 2.2) + .35 * gf(a, 6 + f * .12); al = 1 - np.exp(-a * (.55 if ad != 'su' else .20)); b_ = gf(a, 2.5); g = np.clip(1 - .45 * gf(al, 5), 0, 1) * (.55 + .45 * np.clip(.5 + (b_ - gf(a, 14)) / (b_.max() * .25 + 1e-6), 0, 1)); y = np.linspace(1, .82, h)[:, None]; ke = np.clip(np.minimum(np.arange(w), w - 1 - np.arange(w)) / (w * .16), 0, 1)[None] * np.clip(np.arange(h) / (h * .12), 0, 1)[:, None] * (np.clip((h - np.arange(h)) / (14 if ad != 'su' else 70), 0, 1) ** (1 if ad != 'su' else 1.4))[:, None]; al = al * ke; K.append(np.stack([al * g * y, al * .9, 0 * al, al], -1).astype('f2'))
    np.savez_compressed(f'{W}/fx_{ad}.npz', k=np.array(K))
yap('su', 58, 260, 420, 5.2, 3); yap('serpinti', 40, 420, 240, 2.6, 7)
