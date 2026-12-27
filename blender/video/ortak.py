from cekim import *
import ses as Z
_m = {}
def tek(k, f):
    if k not in _m: _m[k] = f()
    return _m[k]
def mekci(K): return lambda *y: tek(('m', K) + y, lambda: Mekan(*[K + q for q in y]))
def zaman(ses, g): return ses * np.interp(np.arange(len(ses)) / Z.SR, *zip(*g))
def P_(k, u=1.2, yk=1.8, renk=1500): return lambda t, g, y, p=0: k.ek(Z.yanki(Z.patlama(u, 1, y), yk, renk, .35), t, g, p)
def flas(img, zb, C, p, q, renk=(1, .55, .22), guc=1., r=240, dus=.4, z0=0):
    """patlamanın sahneyi ışıtması"""
    if q < 0 or q > 14: return img
    r = r * O; e = math.exp(-q * dus) * guc; P = C.izd(p); yy, xx = np.mgrid[0:H, 0:W]; h = np.exp(-(((xx - P[0]) / r) ** 2 + ((yy - P[1]) / r) ** 2)); return img + (e * h * (zb > z0) + e * .06)[..., None].astype('f4') * np.array(renk, 'f4')
def izli(img, zb, C, a, b, q, hiz=300, renk=(5, 2.6, .9), r=.05, uz=7):
    """a->b giden izli mermi; q saniye"""
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); d /= L; s = q * hiz
    if 0 <= s < L: cizgi(img, zb, C, a + d * s, a + d * min(s + uz, L), r, renk, 1)
