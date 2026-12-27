from ortak import *
K = K_ + 'v8_'; mek = mekci(K); GR = dict(poz=1.05, doy=.72, kont=1.2, golge=(.014, .013, .012), isik=(1.04, 1.0, .94), vin=.58); PD = dict(isik=(.95, .78, .62), ort=(.32, .33, .35), al=(.27, .235, .20))
from v5_kurgu import kul
def s1(t, u, i):
    M = mek('s1_0', 's1_1'); C = kara(M.K[0][2], M.K[1][2], u); img, zb = M.ver(C, u)
    for x, y, g, f in ((-130, 260, 80, 0), (60, 220, 60, 40), (-30, 420, 110, 70), (170, 380, 110, 20), (-240, 460, 120, 55), (-60, 150, 34, 12)): oyna(img, zb, C, 'sutun', i + f, (x, y, 10), g, True, .5, isik=(.85, .58, .38), ort=(.25, .25, .27), al=(.11, .10, .095), a=.95, yum=30)
    for x, y, z, g, f in ((-61, 146, 14, 9, 0), (58, 214, 14, 14, 21), (-128, 252, 15, 14, 44), (24, 108, 11, 6, 33)): oyna(img, zb, C, 'ates', i + f, (x, y, z), g, True, .8, ates=2.2, isik=(.5, .3, .2), ort=(.2, .2, .22), al=(.1, .09, .085), yum=9)
    img = sis(img, zb, C, .0028, (.44, .325, .225), t=t, dalga=.45)
    for x, y, t0, g in ((-24, 190, 30, 26), (44, 160, 76, 24)): q = i - t0; img = flas(img, zb, C, (x, y, 18), q, guc=.3, r=200, z0=90); oyna(img, zb, C, 'patlama', q, (x, y, 8), g, ates=2.4, yum=8, **PD)
    kul(img, zb, C, t, 110); return renkle(img, kare=i, **GR)
def s2(t, u, i):
    M = mek('s2_0', 's2_1'); C = salla(kara(M.K[0][2], M.K[1][2], u), t, .009, 1.1); img, zb = M.ver(C, u)
    for x, y, g, f in ((-7, 78, 26, 0), (6, 110, 36, 40)): oyna(img, zb, C, 'sutun', i + f, (x, y, 0), g, True, .5, isik=(.75, .58, .44), ort=(.28, .28, .29), al=(.13, .12, .115), a=.92, yum=8)
    for x, y, z, g, f in ((-8.6, 40, 4.5, 3.6, 0), (9, 62, 8.5, 5, 30)): oyna(img, zb, C, 'ates', i + f, (x, y, z), g, True, .9, ates=2.4, isik=(.4, .25, .16), ort=(.18, .18, .2), yum=3)
    X, Y = 2.6, 9.0
    for ad, x0, y0, dx, dy, t0, f in (('kosy', -4.9, 5.0, .876, .482, 1.0, 5), ('kos', 1.75, 6.3, .15, .989, 0, 0), ('kos', 1.15, 4.3, .15, .989, 0, 11)):
        if t < t0: continue
        d = (t - t0) * 2.9; x, y = x0 + dx * d, y0 + dy * d; ic = y > Y - .3
        if ic and ad == 'kosy': ad = 'kos'; m_ = (Y - .3 - y0) / dy; x = x0 + dx * m_ + .15 * (d - m_); y = Y - .3 + (d - m_)
        z = -.53 * max(y - Y + .1, 0)
        if z < -2.4: continue
        if z == 0: golge(img, zb, C, (x, y, 0), (.45, .45), .45)
        figur(img, zb, C, 'v8_' + ad, (t * 1.35 % 1) * 24 + f, (x, y, z), yum=.12)
    img = sis(img, zb, C, .0095, (.42, .345, .275), t=t, dalga=.5); q = i - 48
    if q >= 0: img = flas(img, zb, C, (-2, 44, 2), q, guc=.4, r=300, z0=20); oyna(img, zb, C, 'patlama', q, (-2, 44, -.3), 13, ates=2.2, yum=4, **PD); topak(img, zb, C, q, 4, (-2, 42, 1), 15, 110, .06, renk=(.10, .085, .075))
    kul(img, zb, C, t); return renkle(img, kare=i, **GR)
def ac(img, us=.62, k=.62):
    """yer altı: gölgeleri açar, lambaları patlatmaz"""
    L = np.maximum(img @ np.array([.3, .6, .1], 'f4'), 1e-5); return img * (k * L ** (us - 1))[..., None].clip(0, 14)
def s3(t, u, i):
    M = mek('s3_0', 's3_1'); C = salla(kara(M.K[0][2], M.K[1][2], u), t, .009, 1.0); img, zb = M.ver(C, u); a = i - 40; tit = 1 - (.45 * abs(math.sin(a * 1.7)) * math.exp(-a / 16) if a > 0 else 0) - .04 * abs(math.sin(t * 13)); img = img * tit; C.m[2, 3] += 0
    img = sis(img, zb, C, .018, np.array([.040, .031, .020]) * tit, t=t, dalga=.6)
    if a > 0:  # yukarıdaki patlamayla tavandan dökülen toz
        r = np.random.default_rng(5)
        for k in range(7): x, y = r.uniform(-3, 3), r.uniform(5, 26); oyna(img, zb, C, 'toz', (a - k) * .8, (x, y, 2.7 - a * .025), 2.6, isik=(.30 * tit, .22 * tit, .13 * tit), ort=(.05, .045, .035), al=(.7, .62, .52), a=.5, yum=1.5)
        topak(img, zb, C, a, 5, (.4, 9, 3.3), 1.4, 70, .012, renk=(.10, .085, .06))
    for k0 in (62, 68, 74, 80):  # karanlıktan gelen ateş
        e = i - k0
        if 0 <= e < 3: P = np.array([1.2, 52, 1.2]); cizgi(img, zb, C, P, P + [.1, 0, 0], .22, (9, 6, 2.6), math.exp(-e)); img += math.exp(-e) * np.array([.03, .021, .011], 'f4') * np.exp(-np.abs(zb - 45) / 22)[..., None]
        izli(img, zb, C, (1.2, 50, 1.2), (-1.9 + (k0 % 5) * .4, -4, 1.9), e / 24, 260, (4, 2.4, 1), .03, 4)
    for k0 in (87, 95, 103):
        e = i - k0
        if 0 <= e < 3: cizgi(img, zb, C, (-.72, 5.55, 1.42), (-.70, 5.95, 1.43), .06, (8, 5, 2), 1.5 * math.exp(-e)); img += math.exp(-e * 1.2) * np.array([.05, .034, .017], 'f4') * np.exp(-np.abs(zb - 7) / 5)[..., None]
        izli(img, zb, C, (-.7, 6, 1.42), (1, 60, 1.3), e / 24, 330)
    r = np.random.default_rng(6); P = r.random((120, 3)) * [6.5, 26, 3]
    for k, p in enumerate(P): q = np.array([-3.2 + (p[0] + .12 * t) % 6.5, -1 + p[1], .2 + (p[2] - .1 * t) % 3]); cizgi(img, zb, C, q, q + [.004, 0, .004], .004, (.18, .14, .09), .8)
    return renkle(parlama(ac(img), .8, .03), kare=i, **{**GR, 'poz': 1.9, 'doy': .85})
def s4(t, u, i):
    M = mek('s4_0', 's4_1'); C = salla(kara(M.K[0][2], M.K[1][2], u), t, .008, .8); img, zb = M.ver(C, u); S = tek('su4', lambda: Su(oku(K + 'pano4.exr')[0][..., :3], boy=9, ruzgar=1.5, yuk=.011, yon=1.5, z=-.10, renk=(.004, .0045, .0035), kopuk=0)); S.kur(t * 1.2); w = lambda X, Y: .012 * np.sin(np.hypot(X + 1.55, Y - 9.3) * 7 - t * 7) * np.exp(-np.hypot(X + 1.55, Y - 9.3) / 3); img, zb = S.ciz(img, zb, C, w); tit = 1 - .06 * abs(math.sin(t * 9))
    for x, y, f in ((1.75, 11.0, 11), (-2.3, 12.4, 19), (-1.55, 9.5, 3)): figur(img, zb, C, 'v8_yuru', i * .8 + f, (x + .03 * math.sin(t * 5 + f), y + t * .62, -.68 + .02 * math.sin(t * 10 + f)), yum=.25, ton=(.30, .30, .30))
    img = sis(img, zb, C, .015, np.array([.022, .0185, .0125]) * tit, t=t, dalga=.6)
    # el fenerlerinin havada görünen konileri
    for p, h, g in (((-1.4, 10.1 + t * .62, 1.15), (.4 + .5 * math.sin(t * .9), 34, .6 + .3 * math.sin(t * 1.3)), 1), ((1.9, 11.6 + t * .62, 1.2), (-1.5 + .5 * math.sin(t * .7 + 2), 30, 1.6), .7)): img = koni(img, zb, C, p, np.array(h) - np.array(p), g * .055, t)
    for k in range(9):  # tavandan damlalar
        r = np.random.default_rng(k); q = (t * 1.0 + r.random() * 1.5) % 1.5; z = 3.5 - 4.9 * q * q; x, y = r.uniform(-2.8, 2.8), r.uniform(5, 16)
        if z > -.1: cizgi(img, zb, C, (x, y, z), (x, y, z + .10), .006, (.35, .30, .22), .8)
    return renkle(parlama(ac(img), .8, .03), kare=i, **{**GR, 'poz': 2.0, 'doy': .8})
def koni(img, zb, C, p, yon, guc, t):
    p = np.array(p, float); n = np.array(yon, float); n /= np.linalg.norm(n); D = isinlar(C.m, C.f, C.w, C.h)[::3, ::3]; L = np.sqrt((D ** 2).sum(-1)); d = D / L[..., None]; o = np.zeros(L.shape, 'f4'); Zb = np.minimum(zb[::3, ::3] * L, 45); N = 48
    for k in range(N): s = Zb * ((k + .5) / N) ** 1.4; ds = Zb * (((k + 1) / N) ** 1.4 - (k / N) ** 1.4); P = C.p + d * s[..., None] - p; a = P @ n; r2 = (P ** 2).sum(-1) - a * a; R = .03 + np.maximum(a, 0) * .20; o += np.where(a > 0, np.exp(-r2 / (R * R)) / (.25 + a * a * .10) * np.exp(-a / 16), 0) * ds * (.55 + .9 * orn(F(8), (P[..., 1] / 11 - t * .02).astype('f4'), (P[..., 0] / 5 + P[..., 2] / 7 + t * .015).astype('f4')))
    return img + cv2.resize(cv2.GaussianBlur(o.astype('f4'), (0, 0), 1), (W, H))[..., None] * guc * np.array([1, .87, .64], 'f4')
CEK = [(0, s1), (4.9, s2), (9.9, s3), (14.8, s4)]
BIL = dict(yer='BERLİN', tarih='NİSAN 1945', alt=[(5.4, 9.4, 'Sokaklarda ilerleyemeyenler yer altına iniyor.'), (15.3, 19.2, 'Metro tünellerinde ışık yok, yerler su içinde.')])
def sesler():
    k = Z.Kayit(); k.ek(zaman(Z.ruzgar(10), ((0, 1), (9.6, 1), (10, 0))), 0, .22); k.ek(zaman(Z.ates(10), ((0, 1), (9.6, 1), (10, 0))), 0, .24); k.ek(Z.muzik(20, 38.9, ton=(1, 1.498, 2, 2.378, 2.828), vur=(0, 4.9, 9.9, 14.8)), 0, .40); P = P_(k)
    for t, g, y, p in ((1.25, .6, .4, -.2), (3.15, .6, .4, .3), (4.3, .3, .1, -.4), (6.9, .9, .85, -.1), (8.6, .4, .2, .4)): P(t, g, y, p)
    k.ek(Z.yanki(Z.patlama(1.4, 1, .1), 2.4, 700, .4), 11.55, .75); k.ek(Z.damla(10, 2.4), 10, .20); x = Z.motor(10, 19, 3, 160, .2); k.ek(x, 10, .10)
    for t in (12.48, 12.73, 12.98, 13.23): k.ek(Z.yanki(Z.tufek(.6), 2.6, 1700, .6), t, .42, .2)
    for t in (13.53, 13.86, 14.19): k.ek(Z.yanki(Z.tufek(.05), 2.6, 2300, .55), t, .6, -.2)
    k.ek(Z.adim(4.8, 2.7, .1), 5, .22); k.ek(Z.yanki(Z.adim(5, 1.35, 1), 1.8, 1500, .5), 14.9, .30); k.yaz(f'{WK}/ses/v8.wav')
if __name__ == '__main__': calistir('v8', CEK, BIL, sesler)
