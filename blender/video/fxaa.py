"""Bitmiş karede kenar yumuşatma: basamaklı kenarın iki ucunu bulup pikseli alt piksel kadar kaydırır (FXAA yöntemi, kendi yazımımız)."""
import numpy as np
from numba import njit, prange
@njit(parallel=True, fastmath=True, cache=True)
def fxaa(c, esik=.09, taban=.035, uz=24, yum=.6):
    """c: (H, W, 3) 0..1 sRGB"""
    h, w = c.shape[:2]; o = c.copy(); L = np.empty((h, w), np.float32)
    for y in prange(h):
        for x in range(w): L[y, x] = .299 * c[y, x, 0] + .587 * c[y, x, 1] + .114 * c[y, x, 2]
    for y in prange(2, h - 2):
        for x in range(2, w - 2):
            m = L[y, x]; n = L[y - 1, x]; s = L[y + 1, x]; e = L[y, x + 1]; b = L[y, x - 1]; ust = max(m, n, s, e, b); fark = ust - min(m, n, s, e, b)
            if fark < max(taban, ust * esik): continue
            nw = L[y - 1, x - 1]; ne = L[y - 1, x + 1]; sw = L[y + 1, x - 1]; se = L[y + 1, x + 1]
            yatay = abs(nw + sw - 2 * b) + 2 * abs(n + s - 2 * m) + abs(ne + se - 2 * e) >= abs(nw + ne - 2 * n) + 2 * abs(b + e - 2 * m) + abs(sw + se - 2 * s)
            ort = (2 * (n + s + e + b) + nw + ne + sw + se) / 12; q = min(abs(ort - m) / fark, 1.); alt = (q * q * (3 - 2 * q)) ** 2 * yum
            l1, l2 = (n, s) if yatay else (b, e); g1 = abs(l1 - m); g2 = abs(l2 - m); yon = -1 if g1 >= g2 else 1; g = max(g1, g2) * .25; k = .5 * ((l1 if yon < 0 else l2) + m)
            dy, dx = (yon, 0) if yatay else (0, yon); ty, tx = (0, 1) if yatay else (1, 0); d1 = d2 = uz; f1 = f2 = 0.
            for i in range(1, uz + 1):
                Y = y - ty * i; X = x - tx * i
                if Y < 1 or X < 1 or Y >= h - 1 or X >= w - 1: d1 = i; break
                f1 = .5 * (L[Y, X] + L[Y + dy, X + dx]) - k
                if abs(f1) >= g: d1 = i; break
            for i in range(1, uz + 1):
                Y = y + ty * i; X = x + tx * i
                if Y < 1 or X < 1 or Y >= h - 1 or X >= w - 1: d2 = i; break
                f2 = .5 * (L[Y, X] + L[Y + dy, X + dx]) - k
                if abs(f2) >= g: d2 = i; break
            f = f1 if d1 < d2 else f2; a = .5 - min(d1, d2) / (d1 + d2) if (f < 0) != (m - k < 0) else 0.; a = max(a, alt)
            for z in range(3): o[y, x, z] = c[y, x, z] * (1 - a) + c[y + dy, x + dx, z] * a
    return o
