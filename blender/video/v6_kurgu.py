from ortak import *
K = K_ + 'v6_'; mek = mekci(K); GR = dict(poz=.95, doy=.86, kont=1.18, golge=(.018, .012, .006), isik=(1.05, 1.0, .92), vin=.5); PUS = (.74, .60, .44); TZ = dict(isik=(1.15, .88, .62), ort=(.40, .36, .32), al=(.64, .50, .36))
def zeytin(k):
    """güneşi yalayan zırh yüzeyi beyaza kaçıyordu: parlaklığı bastırır, tozlu zeytin rengine çeker"""
    k = k.astype('f4').copy(); c = k[..., :3]; L = c @ np.array([.3, .6, .1], 'f4'); y = L * (1 + L * .25) / (1 + 2.6 * L); r = c / np.maximum(L, 1e-4)[..., None]; r = r * .35 + np.array([1.10, 1.0, .60], 'f4') * .65; k[..., :3] = r * y[..., None]; return k
def _zirh():
    for ad in ('v6_lee_a', 'v6_lee_b'):
        K_, g = sp(ad)
        if not _z.get(ad): _z[ad] = 1; K_[:] = zeytin(K_)
_z = {}
def yol(y): S = np.array(tek('yol', lambda: json.load(open(K + 'yol.json')))); return float(np.interp(y, S[:, 1], S[:, 0])), float(np.interp(y, S[:, 1], S[:, 2]))
def tank(img, zb, C, y, i, ad='v6_lee_a', toz=1, kay=0, ton=(1, .95, .87), dx=0):
    _zirh()
    x, z = yol(y); x += dx; ty, tz = yol(y + 7)
    if toz:
        for k, (d, g, a) in enumerate(((13, 14, .55), (8, 10, .6), (5, 7, .5))): X, Z_ = yol(y + d); oyna(img, zb, C, 'toz', i + kay * 11 + k * 23, (X + dx + (k - 1) * 1.6, y + d, Z_ - .5), g, True, .8, a=a * toz, yum=4, **TZ)
    golge(img, zb, C, (x, y, z), (1.8, 3.0), .6); figur(img, zb, C, ad, 0, (x, y, z - .06 + .02 * math.sin(i * .7 + kay)), yum=.5, don=.006 * math.sin(i * .45 + kay), ton=ton)
def ruzg(img, zb, C, t, g=.4):
    """yerden savrulan toz"""
    q = orn(F(7), np.linspace(0, .9, W)[None].repeat(H, 0).astype('f4') + t * .16, np.linspace(0, .7, H)[:, None].repeat(W, 1).astype('f4')); D = isinlar(C.m, C.f, C.w, C.h); z = C.p[2] + D[..., 2] * np.minimum(zb, 60); a = np.clip(q * 2.4 - 1.1, 0, 1) * np.clip(1 - z / 5, 0, 1) * np.clip(zb / 30, 0, 1) * g; return img * (1 - a[..., None]) + np.array(PUS, 'f4') * a[..., None]
def s1(t, u, i):
    M = mek('s1_0', 's1_1'); C = kara(M.K[0][2], M.K[1][2], u); img, zb = M.ver(C, u); img = sis(img, zb, C, .00016, (.64, .56, .47), t=t, dalga=.35)
    for k in range(7): tank(img, zb, C, 288 - k * 26 - t * 5.5, i, 'v6_lee_b', .9, k)
    img = ruzg(img, zb, C, t, .5); return renkle(img, kare=i, **GR)
def s2(t, u, i):
    M = mek('s2_0', 's2_1'); C = salla(kara(M.K[0][2], M.K[1][2], u), t, .012 + .014 * u, 1.1); C.f *= 1.05; img, zb = M.ver(C, u); img = sis(img, zb, C, .0016, PUS, t=t, dalga=.4)
    for k in (3, 2, 1): tank(img, zb, C, 47 + k * 19 - t * 4.6, i, 'v6_lee_a', 1, k)
    for x, y, f in ((3.4, 58, 0), (4.6, 63, 9), (3.8, 69, 16)): X, Z_ = yol(y); figur(img, zb, C, 'v6_kos', i * .8 + f, (X + x, y - t * 2.2, Z_), yum=.4, ton=(1, .93, .84))
    tank(img, zb, C, 47 - t * 4.6, i, 'v6_lee_a', 1, 0); img = ruzg(img, zb, C, t, .45); return renkle(img, kare=i, **{**GR, 'kont': 1.22})
def ara_kare(a, b, q):
    """iki çizim arasındaki kare: optik akışla kaydırıp birleştirir, çift görüntü bırakmaz"""
    g = lambda k: (np.clip(k[..., :3].mean(-1) + (1 - k[..., 3]) * .9, 0, 1) ** .45 * 255).astype('u1'); D = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); F0, F1 = D.calc(g(a), g(b), None), D.calc(g(b), g(a), None); y, x = np.mgrid[:H, :W].astype('f4')
    w = lambda k, f, s: cv2.remap(k, x - f[..., 0] * s, y - f[..., 1] * s, cv2.INTER_LINEAR); m = q * (1 - np.clip(x / W * 14 - 13, 0, 1))[..., None]; return w(a, F0, q) * (1 - m) + w(b, F1, 1 - q) * m
def _tk(n): c, z = oku(K + f's3_t{n * 3:03d}.exr'); return zeytin(c), z
def s3(t, u, i):
    M = mek('s3_0'); A = M.K[0]; img, zb = A[0][..., :3].copy(), A[1].copy(); n_ = np.clip((zb - 6e3) / 1e3, 0, 1)[..., None]; img = sis(img, zb, A[2], .0011, (.56, .47, .36), t=t, dalga=.4) * (1 - n_) + np.array(PUS, 'f4') * (np.linspace(.72, 1.12, H)[:, None, None].astype('f4')) * n_; j_ = i * .85; k = min(j_, 120) / 3; a, b = int(k), min(int(k) + 1, 40); q = k - a; oku_ = lambda n: tek(('t', n), lambda: _tk(n)); X, dx = oku_(a); Y, dy = oku_(b)
    def buy(im, z0, z1):  # iki kare arasında ölçekleyerek kaydırma
        s = cv2.resize(im[..., :4], (W, H), interpolation=cv2.INTER_LINEAR); r = z0 / z1; cx, cy = C0.izd([1.5, 1e4, 0.42])[:2]; return cv2.warpAffine(s, np.float32([[r, 0, cx * (1 - r)], [0, r, cy * (1 - r)]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    C0 = A[2]; za, zb_, zt = (24 - (n * 3) * .172 for n in (a, b, 0)); z = 24 - min(j_, 120) * .172
    P = X if q == 0 else None; f = ara_kare(buy(X, max(za - 2.6, .8), max(z - 2.6, .8)), buy(Y, max(zb_ - 2.6, .8), max(z - 2.6, .8)), q) if q else cv2.resize(X[..., :4], (W, H)); img = img * (1 - f[..., 3:4]) + f[..., :3]
    dt = np.where(f[..., 3] > .5, max(z, .5), zb).astype('f4')
    for k, (d, g, a_) in enumerate(((9, 11, .7), (5.5, 8, .6), (3.5, 6, .45))): oyna(img, dt, C0, 'toz', i + k * 23, (1.5 + (k - 1) * 2.2, z + d, -.3), g, True, 1, a=a_, yum=3, **TZ)
    if z < 9:  # palet yanından savrulan toz
        for sg in (-1, 1): oyna(img, dt, C0, 'toz', i + 9 * sg + 20, (1.5 + sg * 1.6, max(z - .8, 1.5), -.4), 3.2, True, 1.2, a=.55 * min(1, (9 - z) / 4), yum=1.5, **TZ)
    topak(img, dt, C0, (i * 2) % 40, i // 20, (.4, max(z - 1, 2), 0), 3, 26, .018, renk=(.30, .22, .14)); g = .006 * min(1, 4 / max(z, 1)); C = C0; img = ruzg(img, dt, C, t, .4); A_ = np.float32([[1.03, 0, -.015 * W + 900 * O * g * math.sin(i * 1.9)], [0, 1.03, -.015 * H + 1200 * O * g * math.sin(i * 2.7)]]); img = cv2.warpAffine(img.astype('f4'), A_, (W, H), borderMode=cv2.BORDER_REPLICATE); return renkle(img, kare=i, **{**GR, 'kont': 1.24, 'doy': .74})
def s4(t, u, i):
    M = mek('s4_0', 's4_1'); C = salla(kara(M.K[0][2], M.K[1][2], u), t, .007, 1.0); img, zb = M.ver(C, u)
    for x, y, g, f in ((-60, 260, 50, 0), (70, 300, 60, 40), (16, 200, 30, 70)): oyna(img, zb, C, 'sutun', i + f, (x, y, 0), g, True, .5, isik=(.8, .62, .46), ort=(.28, .27, .27), al=(.10, .09, .085), a=.92, yum=14)
    img = sis(img, zb, C, .0017, (.62, .51, .39), t=t, dalga=.45)
    for x, y0, k in ((-26, 235, 0), (26, 215, 1), (-6, 260, 2)):
        y = y0 - t * 3.6; oyna(img, zb, C, 'toz', i + k * 19, (x, y + 7, -.4), 13, True, .8, a=.8, yum=4, **TZ); figur(img, zb, C, 'v6_pz', 0, (x, y, -.1 + .02 * math.sin(i * .6 + k)), yum=.5, ayna=k == 1, ton=(.85, .78, .70)); e = (i - 14 - k * 31) % 200
        if e < 4: img = flas(img, zb, C, (x, y - 5, 2.4), e, guc=.5, r=90, dus=.8, z0=60); oyna(img, zb, C, 'patlama', e * 2, (x, y - 5, 1.6), 5, ates=3, yum=4, **TZ)
    for x, y, t0, g in ((-11, 42, 22, 13), (13, 58, 54, 15), (-3, 30, 88, 10)): q = i - t0; img = flas(img, zb, C, (x, y, 1), q, guc=.3, z0=12); oyna(img, zb, C, 'toprak', q, (x, y, -.3), g, isik=(1.1, .85, .6), ort=(.36, .33, .3), al=(.42, .32, .22), yum=4); topak(img, zb, C, q, t0, (x, y, .6), 13, 90, .05, renk=(.12, .085, .055))
    for k0, x in ((34, -1.05), (70, 1.45), (98, -1.05)):
        e = i - k0; z = C.p[2] - .45
        if 0 <= e < 3: cizgi(img, zb, C, (x, 3.6, z), (x + .02, 4.0, z + .02), .05, (8, 5, 2), 1.5 * math.exp(-e))
        izli(img, zb, C, (x, 4.2, z), (x * 4, 230, 2), e / 24, 420)
    img = ruzg(img, zb, C, t, .35); return renkle(img, kare=i, **{**GR, 'kont': 1.22})
CEK = [(0, s1), (5.0, s2), (9.9, s3), (14.9, s4)]
BIL = dict(yer='KASSERİNE GEÇİDİ', tarih='TUNUS  •  ŞUBAT 1943', alt=[(5.6, 9.5, 'Dağların arasında üç kilometrelik çıplak bir geçit.'), (15.4, 19.2, 'ABD birliklerinin Alman zırhlılarına karşı ilk büyük sınavı.')])
def sesler():
    k = Z.Kayit(); k.ek(Z.ruzgar(20, 1, 700), 0, .30); k.ek(Z.muzik(20, 41.2, ton=(1, 1.498, 2, 2.119, 2.997), vur=(0, 5, 9.9, 14.9)), 0, .38); x = Z.tank(15.4); k.ek(zaman(x, ((0, .10), (5, .22), (9.6, .5), (9.9, .4), (13.6, 1.25), (14.9, 1.1), (15.3, 0))), 0, .72); k.ek(zaman(Z.tank(5, 27), ((0, 0), (.4, .3), (5, .35))), 14.9, .5, -.2); P = P_(k)
    for t, g, y, p in ((15.5, .4, .2, -.3), (15.85, .8, .8, -.4), (16.8, .4, .2, .4), (17.2, .75, .75, .4), (18.1, .4, .2, 0), (18.6, .9, .9, 0)): P(t, g, y, p)
    for t, p in ((16.32, -.2), (17.82, .3), (18.98, -.2)): k.ek(Z.yanki(Z.tufek(.1), 1.4, 2800, .3), t, .5, p)
    k.yaz(f'{WK}/ses/v6.wav')
if __name__ == '__main__': calistir('v6', CEK, BIL, sesler)
