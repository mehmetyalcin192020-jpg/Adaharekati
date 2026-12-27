"""Birleştirme motoru: birkaç anahtar Cycles karesinden derinlikle ara kare üretir; su, sis, duman, yağış, ışık huzmesi, iz mermisi, renk ve yazı ekler."""
import os, json, math, subprocess, sys
import numpy as np, cv2
from numba import njit, prange
from exr import oku
cv2.setNumThreads(1)
H = int(os.environ.get('BOY', 1440)); W, FPS = H * 16 // 9, 24; O = H / 1080  # O: 1080p'ye göre verilmiş piksel ölçülerinin çarpanı
UZ = 3e4
class Kam:
    def __init__(s, m, f, w=W, h=H): s.m = np.array(m, 'f8'); s.f = f; s.w, s.h = w, h; s.i = np.linalg.inv(s.m); s.p = s.m[:3, 3]
    @staticmethod
    def oku(p): j = json.load(open(p)); return Kam(j['m'], j['f'], j['w'], j['h'])
    def izd(s, P):
        """dünya noktaları (...,3) -> u, v, z"""
        q = np.asarray(P, float) @ s.i[:3, :3].T + s.i[:3, 3]; z = -q[..., 2]; return s.w / 2 + q[..., 0] / z * s.f, s.h / 2 - q[..., 1] / z * s.f, z
def kara(a, b, t):
    """iki kamera arasında yumuşak geçiş"""
    from scipy.spatial.transform import Rotation as Ro, Slerp
    r = Slerp([0, 1], Ro.from_matrix([a.m[:3, :3], b.m[:3, :3]]))(t).as_matrix(); m = np.eye(4); m[:3, :3] = r; m[:3, 3] = a.m[:3, 3] * (1 - t) + b.m[:3, 3] * t; return Kam(m, a.f * (1 - t) + b.f * t, a.w, a.h)
@njit(parallel=True, fastmath=True, cache=True)
def isinlar(m, f, w, h):
    o = np.empty((h, w, 3), np.float32)
    for y in prange(h):
        for x in range(w):
            a = (x + .5 - w / 2) / f; b = -(y + .5 - h / 2) / f
            for k in range(3): o[y, x, k] = m[k, 0] * a + m[k, 1] * b - m[k, 2]
    return o
@njit(fastmath=True, cache=True)
def _sac(z, M, f, w, h, F, zb):
    H0, W0 = z.shape
    for y in range(H0):
        for x in range(W0):
            d = z[y, x]; a = (x + .5 - W0 / 2) / F * d; b = -(y + .5 - H0 / 2) / F * d; c = -d
            Z = -(M[2, 0] * a + M[2, 1] * b + M[2, 2] * c + M[2, 3])
            if Z < .05: continue
            u = (M[0, 0] * a + M[0, 1] * b + M[0, 2] * c + M[0, 3]) / Z * f + w / 2 - .5; v = -(M[1, 0] * a + M[1, 1] * b + M[1, 2] * c + M[1, 3]) / Z * f + h / 2 - .5
            i = int(math.floor(u)); j = int(math.floor(v))
            for q in range(2):
                for p in range(2):
                    X = i + p; Y = j + q
                    if 0 <= X < w and 0 <= Y < h and Z < zb[Y, X]: zb[Y, X] = Z
@njit(parallel=True, fastmath=True, cache=True)
def _catlak(z, yakin=9.):
    """kameraya yakın, uzayan yüzeylerde piksel araları açılır ve arkası görünür: iki yanı aynı yüzey olan dar yarıkları kapatır"""
    h, w = z.shape; o = z.copy()
    for y in prange(h):
        for x in range(w):
            c = z[y, x]; t = 0
            for dy, dx in ((1, 0), (0, 1)):
                for r in range(1, 4):
                    if y - dy * r < 0 or x - dx * r < 0: break
                    a = z[y - dy * r, x - dx * r]
                    if a < yakin and a < c * .94:
                        for q in range(1, 5 - r):
                            if y + dy * q >= h or x + dx * q >= w: break
                            b = z[y + dy * q, x + dx * q]
                            if b < c * .94 and abs(a - b) < .05 * a: o[y, x] = (a * q + b * r) / (q + r); t = 1; break
                        break
                if t: break
    return o
@njit(parallel=True, fastmath=True, cache=True)
def _dol(z):
    h, w = z.shape; o = z.copy()
    for y in prange(h):
        for x in range(w):
            if z[y, x] > 1e8:
                m = 0.
                for r in (1, 2, 4, 8, 16, 32):
                    for a in range(-1, 2):
                        for b in range(-1, 2):
                            Y = y + a * r; X = x + b * r
                            if 0 <= Y < h and 0 <= X < w and z[Y, X] < 1e8 and z[Y, X] > m: m = z[Y, X]
                    if m > 0: break
                o[y, x] = m if m > 0 else 3e4
    return o
@njit(parallel=True, fastmath=True, cache=True)
def _topla(zt, renk, zk, M, F, ft, ag, out, top):
    """hedef pikseli anahtar kareye geri izdüşürür, derinliği tutuyorsa rengini ekler"""
    h, w = zt.shape; H0, W0 = zk.shape
    for y in prange(h):
        for x in range(w):
            d = zt[y, x]; a = (x + .5 - w / 2) / ft * d; b = -(y + .5 - h / 2) / ft * d; c = -d
            Z = -(M[2, 0] * a + M[2, 1] * b + M[2, 2] * c + M[2, 3])
            if Z < .05: continue
            u = (M[0, 0] * a + M[0, 1] * b + M[0, 2] * c + M[0, 3]) / Z * F + W0 / 2 - .5; v = -(M[1, 0] * a + M[1, 1] * b + M[1, 2] * c + M[1, 3]) / Z * F + H0 / 2 - .5
            kenar = 1.
            if u < 0 or v < 0 or u > W0 - 1.001 or v > H0 - 1.001: kenar = 1e-5; u = min(max(u, 0.), W0 - 1.001); v = min(max(v, 0.), H0 - 1.001)
            i = int(u); j = int(v); p = u - i; q = v - j; T = 0.; r0 = r1 = r2 = 0.
            for m in range(2):
                for n in range(2):
                    g = (p if n else 1 - p) * (q if m else 1 - q); e = abs(zk[j + m, i + n] - Z) / Z; g *= 1. if e < .06 else 1e-4 / (1 + e); T += g
                    r0 += g * renk[j + m, i + n, 0]; r1 += g * renk[j + m, i + n, 1]; r2 += g * renk[j + m, i + n, 2]
            s = ag * kenar; out[y, x, 0] += s * r0; out[y, x, 1] += s * r1; out[y, x, 2] += s * r2; top[y, x] += s * T
@njit(parallel=True, fastmath=True, cache=True)
def _kenar_temizle(c, z):
    """derinlik kenarının arka yanındaki karışık renkli pikseller, kamera kayınca ince çizgi bırakır: kendi yüzeylerinin temiz renginden alınır"""
    h, w = z.shape; K = np.zeros((h, w), np.uint8); o = c.copy()
    for y in prange(1, h - 1):
        for x in range(1, w - 1):
            for a in range(-1, 2):
                for b in range(-1, 2):
                    if z[y + a, x + b] < z[y, x] * .94: K[y, x] = 1
                    elif z[y + a, x + b] > z[y, x] * 1.3 and K[y, x] == 0: K[y, x] = 2  # ön kenar: parlak gökle karışan piksel, sis eklenince açık çizgi olur
    for y in prange(3, h - 3):
        for x in range(3, w - 3):
            if K[y, x]:
                n = 0; r = np.zeros(3, np.float32)
                for a in range(-3, 4):
                    for b in range(-3, 4):
                        if not K[y + a, x + b] and abs(z[y + a, x + b] - z[y, x]) < .05 * z[y, x]:
                            n += 1
                            for k in range(3): r[k] += c[y + a, x + b, k]
                if n > 5 and (K[y, x] == 1 or c[y, x, 1] * n > r[1] * 1.15):
                    for k in range(3): o[y, x, k] = r[k] / n
    return o
@njit(parallel=True, fastmath=True, cache=True)
def _buda(c, T, z):
    """ön yüzeyin bir piksel taşan kenarında renk bulunamaz: arkadaki komşunun derinliği ve rengi alınır"""
    h, w = z.shape; o = c.copy(); q = z.copy(); t = T.copy()
    for y in prange(1, h - 1):
        for x in range(1, w - 1):
            if T[y, x] < .3:
                m = z[y, x]; Y = -1; X = -1
                for a in range(-1, 2):
                    for b in range(-1, 2):
                        if T[y + a, x + b] > .5 and z[y + a, x + b] > m * 1.02: m = z[y + a, x + b]; Y = y + a; X = x + b
                if Y >= 0:
                    q[y, x] = m; t[y, x] = 1
                    for k in range(3): o[y, x, k] = c[Y, X, k]
    return o, t, q
class Mekan:
    """anahtar kareler: ad_0, ad_1 ... (EXR + kamera)"""
    def __init__(s, *yol, su=None):
        s.K = []
        for y in yol:
            c, z = oku(y + '.exr'); z = np.minimum(np.where(np.isfinite(z), z, UZ), UZ); s.K.append((_kenar_temizle(c[..., :3].astype('f4'), z.astype('f4')), z, Kam.oku(y + '.json')))
    def ver(s, C, t):
        n = len(s.K); q = t * (n - 1); i = min(int(q), max(n - 2, 0)); Q = [(s.K[i], 1 - (q - i))] + ([(s.K[i + 1], q - i)] if n > 1 else [])
        zb = np.full((C.h, C.w), 1e9, 'f4')
        for (c, z, k), a in Q: _sac(z, C.i @ k.m, C.f, C.w, C.h, k.f, zb)
        bos = zb > 1e8; bos[:int(C.h * .55)] = False; zb = _dol(_catlak(zb)); o = np.zeros((C.h, C.w, 3), 'f4'); T = np.zeros((C.h, C.w), 'f4')
        for (c, z, k), a in Q: _topla(zb, c, z, k.i @ C.m, k.f, C.f, a + .02, o, T)
        o, T, zb = _buda(o / np.maximum(T, 1e-9)[..., None], T, zb.astype('f4')); b = T < .012; g = bos & (zb >= 2.9e4); b |= g
        if g.any():  # boşluğun derinliği en yakın görülen yüzeyden (su çekimlerinde bu gök uzaklığıdır, su üstüne çizilir)
            from scipy.ndimage import distance_transform_edt as edt
            j = edt(b, return_distances=False, return_indices=True); zb = np.where(g, zb[j[0], j[1]], zb)
        if .00002 < b.mean() < .2:  # hiçbir anahtar karede görünmeyen yerler: çevredeki renkten
            a = (~cv2.dilate(b.astype('u1'), np.ones((3, 3), 'u1')).astype(bool)).astype('f4'); P = [(o * a[..., None], a)]
            for _ in range(7): P.append(tuple(cv2.resize(x, (max(P[-1][1].shape[1] // 2, 1), max(P[-1][1].shape[0] // 2, 1)), interpolation=cv2.INTER_AREA) for x in P[-1]))
            f = P[-1][0] / np.maximum(P[-1][1], 1e-4)[..., None]
            for c, m in P[-2::-1]: f = cv2.resize(f, (m.shape[1], m.shape[0]), interpolation=cv2.INTER_LINEAR); m = m[..., None]; f = c + f * (1 - m)
            k = cv2.GaussianBlur(cv2.dilate(b.astype('f4'), np.ones((3, 3), 'u1')), (0, 0), 1.2)[..., None]; k = np.maximum(k, b[..., None]); o = o * (1 - k) + f * k
        e = np.minimum(zb, 9e3); e = (cv2.dilate(e, np.ones((3, 3), 'u1')) > cv2.erode(e, np.ones((3, 3), 'u1')) * 1.06).astype('f4')[..., None] * .75  # kenar yumuşatma
        return o * (1 - e) + cv2.GaussianBlur(o, (0, 0), .75) * e, zb
# --- gürültü dokuları -------------------------------------------------------
def fbm(n, okt=6, tohum=0, us=1.8):
    """döşenebilir bulut gürültüsü 0..1"""
    r = np.random.default_rng(tohum); f = np.fft.fftfreq(n) * n; k = np.hypot(*np.meshgrid(f, f)); k[0, 0] = 1; a = np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n))) * k ** -us * (k > 1)).real; a -= a.mean(); a /= a.std(); return np.clip(a * .2 + .5, 0, 1).astype('f4')
_F = {}
def F(i, n=1024, us=1.8):
    if (i, us) not in _F: _F[i, us] = fbm(n, tohum=i, us=us)
    return _F[i, us]
def orn(t, u, v): return cv2.remap(t, (np.mod(u, 1) * (t.shape[1] - 1)).astype('f4'), (np.mod(v, 1) * (t.shape[0] - 1)).astype('f4'), cv2.INTER_LINEAR)
# --- su ----------------------------------------------------------------------
class Su:
    """FFT deniz: yükseklik + eğim dokuları, panoramadan yansıma, köpük"""
    def __init__(s, pano, boy=60, ruzgar=7, yon=0, yuk=.25, z=0, renk=(.02, .035, .035), kopuk=.5, n=512, kes=.0):
        s.boy, s.z, s.renk, s.kopuk, s.n, s.yuk = boy, z, np.array(renk, 'f4'), kopuk, n, yuk; s.pano = pano
        r = np.random.default_rng(3); k = 2 * np.pi * np.fft.fftfreq(n, boy / n); KX, KY = np.meshgrid(k, k); K = np.hypot(KX, KY); K[0, 0] = 1e-6; L = ruzgar ** 2 / 9.81; c = (KX * math.cos(yon) + KY * math.sin(yon)) / K
        P = np.exp(-1 / (K * L) ** 2) / K ** 4 * (c * c * .85 + .15) * np.exp(-(K * .03) ** 2); P[0, 0] = 0; h = (r.normal(size=(n, n)) + 1j * r.normal(size=(n, n))) * np.sqrt(P); h /= np.fft.ifft2(h).real.std(); s.h0 = h * yuk; s.w = np.sqrt(9.81 * K); s.KX, s.KY, s.K = KX, KY, K; s.t = None
    def kur(s, t):
        e = np.exp(1j * s.w * t); hk = s.h0 * e; f = lambda a: np.fft.ifft2(a).real.astype('f4'); s.y = f(hk); s.gx = f(1j * s.KX * hk); s.gy = f(1j * s.KY * hk); J = f(-(s.K ** 2) * hk / np.maximum(s.K, .3)); s.J = J / (J.std() + 1e-6)
    def ciz(s, img, zb, C, ek=0, golge=None, isik=None):
        """img üzerine su yüzeyini derinlik sınamasıyla çizer; ek: eklenecek yükseklik fonksiyonu (X,Y)->z ; golge: kıyı köpüğü f(X,Y,derinlik)"""
        D = isinlar(C.m, C.f, C.w, C.h); p = C.p; dz = D[..., 2]; m = dz < -1e-4; t = np.where(m, (s.z - p[2]) / np.minimum(dz, -1e-4), UZ).astype('f4'); t0_ = t
        for _ in range(3):
            X, Y = p[0] + D[..., 0] * t, p[1] + D[..., 1] * t; y = orn(s.y, X / s.boy, Y / s.boy) + (ek(X, Y) if callable(ek) else 0); t2 = np.where(m, (s.z + y - p[2]) / np.minimum(dz, -1e-4), UZ); so = np.clip(1.15 - t0_ / 140, 0, 1); t = np.where(t < 400, np.clip(t0_ + (np.clip(t2, .05, UZ) - t0_) * so, .05, UZ), t).astype('f4')
        g = m & (t < zb) & (t < 2.5e4)
        if not g.any(): return img, zb
        X, Y = p[0] + D[..., 0] * t, p[1] + D[..., 1] * t; uz = np.clip(t * 1.0 / C.f, 0, 9); sf = 1 / (1 + (uz * 25) ** 1.2)
        gx = orn(s.gx, X / s.boy, Y / s.boy) * sf + orn(s.gx, X / s.boy * 5.3 + .3, Y / s.boy * 5.3) * .35 / (1 + (uz * 120) ** 1.2); gy = orn(s.gy, X / s.boy, Y / s.boy) * sf + orn(s.gy, X / s.boy * 5.3 + .3, Y / s.boy * 5.3) * .35 / (1 + (uz * 120) ** 1.2)
        nz = 1 / np.sqrt(1 + gx * gx + gy * gy); nx, ny = -gx * nz, -gy * nz; L = np.sqrt((D ** 2).sum(-1)); d = D / L[..., None]; c = -(d[..., 0] * nx + d[..., 1] * ny + d[..., 2] * nz); c = np.sqrt(c * c * (c > 0) + .0009); c = np.minimum(c, 1)
        rx, ry, rz = d[..., 0] + 2 * c * nx, d[..., 1] + 2 * c * ny, np.sqrt((d[..., 2] + 2 * c * nz) ** 2 + .0016); fr = .02 + .98 * (1 - c) ** 5; fr = fr / (1 + 1.2 * np.clip(uz * 20, 0, 1) * fr)
        r = pano_al(s.pano, rx, ry, rz); o = r * fr[..., None] + s.renk * (1 - fr[..., None])
        k = np.clip(orn(s.J, X / s.boy, Y / s.boy) * s.kopuk - 1.15, 0, 1) * (.3 + .7 * orn(F(4), X / 7, Y / 7)) * 1.6
        if golge: k = np.clip(k + golge(X, Y, zb - t), 0, 1)
        dok = orn(F(5, us=1.2), X / 5, Y / 5); k = np.clip(k * (dok * 2.2 - .35), 0, 1) * .85; ort = s.pano.mean((0, 1)) if isik is None else isik; o = o * (1 - k[..., None]) + k[..., None] * ort * .75
        yum = np.clip((zb - t) / .25, 0, 1)[..., None]; o = o * yum + img * (1 - yum); return np.where(g[..., None], o, img).astype('f4'), np.where(g, t, zb).astype('f4')
def pano_al(P, x, y, z):
    h, w = P.shape[:2]; r = np.sqrt(x * x + y * y + z * z); u = (np.arctan2(-x, y) / (2 * np.pi)); u = (.5 - u) % 1 ; v = np.arccos(np.clip(z / r, -1, 1)) / np.pi; return cv2.remap(P, (u * (w - 1)).astype('f4'), (v * (h - 1)).astype('f4'), cv2.INTER_LINEAR)
# --- hava -----------------------------------------------------------------------
def sis(img, zb, C, yog, renk, taban=None, sonum=30, dalga=0, t=0, gunes=None, gr=(1, .8, .5), gg=1, enfazla=1, ruz=(.6, .1)):
    """yog: metre başına; taban: verilirse yükseklikle seyrelir; gunes: sisi aydınlatan yön"""
    D = isinlar(C.m, C.f, C.w, C.h); L = np.sqrt((D ** 2).sum(-1)); 
    if _SD[0] is zb and zb is not None:
        zb_, inv, A, arka = _SD; _SD[:] = [None] * 4; kw = dict(taban=taban, sonum=sonum, dalga=dalga, t=t, gunes=gunes, gr=gr, gg=gg, enfazla=enfazla, ruz=ruz); s_ = lambda z: sis(np.zeros_like(img), z, C, yog, (1, 1, 1) if gunes is None else renk, **kw)
        if gunes is None:
            Tb, Tc = 1 - s_(zb)[..., :1], 1 - s_(1 / inv)[..., :1]; A = A[..., None]; r = np.array(renk, 'f4'); T = Tb * (1 - A) + Tc * A; return ((arka * Tb + r * (1 - Tb)) * (1 - A) + (img - arka * (1 - A)) * T + r * (1 - T) * A).astype('f4')
    d = np.minimum(zb, UZ) * L; a = yog * d
    if taban is not None:
        z0 = (C.p[2] - taban) / sonum; k = D[..., 2] / L / sonum; kd = k * d; a = yog * np.exp(-max(z0, -2)) * d * np.where(np.abs(kd) < 1e-3, 1, (1 - np.exp(-np.clip(kd, -8, 40))) / np.where(np.abs(kd) < 1e-3, 1, kd))
    if dalga:
        q = np.minimum(d, 160); X, Y, Z = (C.p[i] + D[..., i] / L * q for i in range(3)); a = a * (1 - dalga + 2 * dalga * orn(F(7), (X + t * ruz[0]) / 90 + Z / 70, (Y + t * ruz[1]) / 90 + Z / 40))
    T = np.maximum(np.exp(-a), 1 - enfazla)[..., None]; r = np.array(renk, 'f4')
    if gunes is not None:
        g = np.array(gunes, float); g /= np.linalg.norm(g); c = np.clip((D @ g.astype('f4')) / L, 0, 1); r = r + np.array(gr, 'f4') * (gg * (.25 * c ** 4 + .75 * c ** 40))[..., None]
    return (img * T + r * (1 - T)).astype('f4')
@njit(cache=True, fastmath=True)
def _cizgi(img, zb, u0, v0, u1, v1, z, r, R, G, B, a):
    h, w = zb.shape; x0 = int(max(0, min(u0, u1) - 2 * r - 1)); x1 = int(min(w - 1, max(u0, u1) + 2 * r + 1)); y0 = int(max(0, min(v0, v1) - 2 * r - 1)); y1 = int(min(h - 1, max(v0, v1) + 2 * r + 1)); dx = u1 - u0; dy = v1 - v0; L = dx * dx + dy * dy + 1e-6
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if zb[y, x] < z: continue
            t = ((x - u0) * dx + (y - v0) * dy) / L; t = min(max(t, 0.), 1.); e = (x - u0 - t * dx) ** 2 + (y - v0 - t * dy) ** 2; g = math.exp(-e / (r * r)) * a
            if g > .004: img[y, x, 0] = img[y, x, 0] * (1 - min(g, 1.) * (B >= 0) * 0) + R * g; img[y, x, 1] += G * g; img[y, x, 2] += B * g
@njit(cache=True, fastmath=True)
def _ort(img, zb, u0, v0, u1, v1, z, r, R, G, B, a):
    """örten (karışan) çizgi/nokta: yağmur, kar, toprak parçası"""
    h, w = zb.shape; x0 = int(max(0, min(u0, u1) - 2 * r - 1)); x1 = int(min(w - 1, max(u0, u1) + 2 * r + 1)); y0 = int(max(0, min(v0, v1) - 2 * r - 1)); y1 = int(min(h - 1, max(v0, v1) + 2 * r + 1)); dx = u1 - u0; dy = v1 - v0; L = dx * dx + dy * dy + 1e-6
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if zb[y, x] < z: continue
            t = ((x - u0) * dx + (y - v0) * dy) / L; t = min(max(t, 0.), 1.); e = (x - u0 - t * dx) ** 2 + (y - v0 - t * dy) ** 2; g = math.exp(-e / (r * r)) * a
            if g > .004: img[y, x, 0] += (R - img[y, x, 0]) * g; img[y, x, 1] += (G - img[y, x, 1]) * g; img[y, x, 2] += (B - img[y, x, 2]) * g
def cizgi(img, zb, C, a, b, r, renk, guc=1, ort=False, rmin=.7):
    """dünya uzayında çizgi: iz mermisi, kıvılcım, damla"""
    u, v, z = C.izd(np.array([a, b], float))
    if z.min() < .2: return
    if not np.isfinite(u).all() or max(abs(u).max(), abs(v).max()) > 9000: return
    q = z.mean(); R = r / q * C.f; k = min(1, R / rmin); (_ort if ort else _cizgi)(img, zb, u[0], v[0], u[1], v[1], q, max(R, rmin), *[float(x) for x in renk], guc * k)
class Yagis:
    """kameranın çevresindeki kutuda dönen damla / tane bulutu"""
    def __init__(s, n, kutu=(24, 24, 14), hiz=(-1, 0, -9), boy=.045, r=.0016, renk=(.6, .65, .7), a=.35, savrul=0, tohum=1):
        g = np.random.default_rng(tohum); s.P = g.random((n, 3)); s.kutu, s.v = np.array(kutu, float), np.array(hiz, float); s.boy, s.r, s.renk, s.a, s.sv = boy, r, renk, a, savrul; s.f = g.random((n, 3)) * 6.28; s.o = .6 + .8 * g.random(n); s.hk = .75 + .5 * g.random(n)
    def ciz(s, img, zb, C, t):
        P = s.P * s.kutu + s.v * t * s.hk[:, None]
        if s.sv: P = P + s.sv * np.sin(s.f + t * np.array([1.3, 1.7, .9]))
        o = C.p - C.m[:3, 2] * s.kutu[1] * .42; P = np.mod(P - o + s.kutu / 2, s.kutu) - s.kutu / 2 + o; Q = P + s.v * s.boy; u, v, z = C.izd(P); U, V, _ = C.izd(Q)
        for i in np.nonzero((z > 1.6) & (u > -60) & (u < C.w + 60) & (v > -200) & (v < C.h + 60))[0]:
            R = s.r * s.o[i] / z[i] * C.f; bl = 1 + 2.5 / z[i]; R2 = max(R * bl, .75); _ort(img, zb, u[i], v[i], U[i], V[i], z[i], R2, *s.renk, s.a * min(1, R / R2 * 1.6))
_SD = [None] * 4
def on_katman(img, zb):
    """kartlar için ayrı sis: ilk karttan önceki görüntü (arka), kartların örtme payı ve 1/z derinliği tutulur; sis() ikisini ayrı uzaklıkla sisler"""
    if _SD[0] is not zb: _SD[:] = [zb, 1 / np.clip(zb, .05, UZ), np.zeros(zb.shape, 'f4'), img.copy()]
    return _SD
def kart(img, zb, C, p, gen, sp, ofs=(0, 0), don=0, a=1, ton=(1, 1, 1), ek=0, yum=1.5, ayna=False, uzat=1, derin=False):
    """p noktasında (taban ortası) duran, gen metre genişliğinde RGBA (önçarpılı) kart. ek: 0 örter, 1 toplanır"""
    u, v, z = C.izd(np.array(p, float))
    if z < .3: return
    if uzat != 1: sp = cv2.resize(sp, (sp.shape[1], int(sp.shape[0] * uzat)))
    h, w = sp.shape[:2]; k = gen / z * C.f / w; c, s = math.cos(don) * k, math.sin(don) * k; ax = -c if ayna else c
    M = np.array([[ax, s, u - ax * w * (.5 + ofs[0]) - s * h * (1 + ofs[1])], [-(s if not ayna else -s), c, v + (s if not ayna else -s) * w * (.5 + ofs[0]) - c * h * (1 + ofs[1])]])
    kos = np.array([[0, 0, 1], [w, 0, 1], [0, h, 1], [w, h, 1]]) @ M.T; x0, y0 = np.floor(kos.min(0)).astype(int) - 1; x1, y1 = np.ceil(kos.max(0)).astype(int) + 1; x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, C.w), min(y1, C.h)
    if x1 <= x0 + 1 or y1 <= y0 + 1: return
    g_ = on_katman(img, zb); M[:, 2] -= x0, y0; q = cv2.warpAffine(sp, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR if k > .5 else cv2.INTER_AREA); m = np.clip((zb[y0:y1, x0:x1] - z) / yum + .5, 0, 1) * a; r = img[y0:y1, x0:x1]; r *= (1 - q[..., 3:] * m[..., None] * (1 - ek)); r += q[..., :3] * np.array(ton, 'f4') * m[..., None]
    b = np.clip(q[..., 3], 0, 1) * m * (1 - ek); b2 = np.clip(q[..., 3] + q[..., :3].mean(-1) * .4, 0, 1) * m; g, A = g_[1][y0:y1, x0:x1], g_[2][y0:y1, x0:x1]; g += (1 / z - g) * b2 / np.maximum(1 - (1 - A) * (1 - b2), 1e-4); A[:] = 1 - (1 - A) * (1 - b)
    if derin: d = zb[y0:y1, x0:x1]; d[(q[..., 3] * m > .5) & (d > z)] = z  # sis ve sonraki kartlar için
def huzme(img, zb, C, p, yon, renk, guc=1, aci=1.2, boy=3000, t=0, sonum=900, iz=None):
    """projektör: dumanda görünen koni; ışına en yakın yaklaşma ile analitik toplanır"""
    p = np.array(p, float); n = np.array(yon, float); n /= np.linalg.norm(n); D = isinlar(C.m, C.f, C.w, C.h); L = np.sqrt((D ** 2).sum(-1)); d = D / L[..., None]; w0 = (C.p - p); b = d @ n.astype('f4'); d0 = d @ w0.astype('f4'); e0 = float(n @ w0); q = np.maximum(1 - b * b, 1e-5)
    sc = (b * e0 - d0) / q; tc = np.clip((e0 - b * d0) / q, 0, boy); sc = np.clip(sc, .1, None); P = C.p + d * sc[..., None] - (p + n * tc[..., None]); r = np.sqrt((P ** 2).sum(-1)); R = .4 + tc * math.tan(math.radians(aci)); yo = np.exp(-(r / R) ** 2 * 1.5) / np.sqrt(q) * R / (R * R * .12 + 1) * np.exp(-tc / sonum); g = np.clip((zb * L - sc) / 8 + .5, 0, 1) * (tc < boy)
    s = .55 + .9 * orn(F(8), (tc + t * 9) / 420, r / 260 + p[0] / 97 + t * .01); o = (yo * g * s * guc * .22)[..., None] * np.array(renk, 'f4'); return img + o.astype('f4')
def parlama(img, esik=1, guc=.12, s=(6, 24, 80)):
    k = cv2.resize(np.maximum(img - esik, 0), (C2 := img.shape[1] // 4, img.shape[0] // 4), interpolation=cv2.INTER_AREA); o = 0
    for q in s: o = o + cv2.GaussianBlur(np.minimum(k, 40), (0, 0), q / 4 * img.shape[1] / 1920 + .3)
    return img + cv2.resize(o, (img.shape[1], img.shape[0])) * guc
def agx(x, doy=1., kont=1.):
    """yumuşak film eğrisi (Hable/ACES arası) -> 0..1 sRGB"""
    x = np.maximum(x, 0); L = x @ np.array([.2126, .7152, .0722], 'f4'); x = L[..., None] + (x - L[..., None]) * doy; x = np.maximum(x, 0); y = (x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14); y = np.clip(y, 0, 1) ** (1 / 2.2); return np.clip((y - .5) * kont + .5, 0, 1) if kont != 1 else y
def renkle(img, poz=1, doy=.85, kont=1.05, golge=(0, 0, 0), isik=(1, 1, 1), vin=.35, gren=.009, kare=0, para=1):
    if para: img = parlama(img)
    h, w = img.shape[:2]; y, x = np.mgrid[-1:1:h * 1j, -1:1:w * 1j].astype('f4'); v = 1 - vin * np.clip(x * x * .55 + y * y * .45, 0, 1) ** 1.3; o = agx(img * poz * v[..., None] * np.array(isik, 'f4'), doy, kont); o = o + np.array(golge, 'f4') * (1 - o) ** 3
    if gren: r = np.random.default_rng(kare); g = r.normal(size=(h // 2, w // 2)).astype('f4'); g = cv2.resize(g, (w, h), interpolation=cv2.INTER_LINEAR); o = o + g[..., None] * gren * (.4 + 1.2 * (o.mean(-1, keepdims=True) * (1 - o.mean(-1, keepdims=True)) * 2))
    return np.clip(o, 0, 1)
def salla(C, t, g=.004, h=1.0, y=0):
    """el kamerası / sarsıntı: açısal gürültü"""
    from scipy.spatial.transform import Rotation as Ro
    n = lambda k: math.sin(t * h * 5.1 + k * 1.7) * .5 + math.sin(t * h * 8.3 + k * 4.1) * .3 + math.sin(t * h * 14.9 + k * 2.3) * .2; m = C.m.copy(); m[:3, :3] = m[:3, :3] @ Ro.from_euler('xyz', [g * n(1), g * n(2), g * .6 * n(3)]).as_matrix(); return Kam(m, C.f, C.w, C.h)
