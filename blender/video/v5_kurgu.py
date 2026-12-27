from ortak import *
K = K_ + 'v5_'; mek = mekci(K); GR = dict(poz=1.05, doy=.66, kont=1.22, golge=(.016, .014, .012), isik=(1.04, 1.0, .94), vin=.58)
SD = dict(isik=(.75, .56, .40), ort=(.24, .24, .25), al=(.10, .09, .085)); PD = dict(isik=(.95, .80, .66), ort=(.33, .34, .36), al=(.26, .21, .17))
def kul(img, zb, C, t, n=90, parla=False):
    r = np.random.default_rng(4); P = r.random((n, 3)) * [22, 30, 11]
    for k, p in enumerate(P):
        q = np.array([C.p[0] - 11 + (p[0] + .9 * t + .4 * math.sin(t * 1.7 + k)) % 22, C.p[1] + 1.5 + p[1], C.p[2] - 4 + (p[2] - .7 * t) % 11 if not parla else C.p[2] - 4 + (p[2] + 1.6 * t) % 11]); cizgi(img, zb, C, q, q + [.02, 0, .02], .012, (4, 1.5, .4) if parla else (.09, .085, .08), .8, not parla)
def s1(t, u, i):
    M = mek('s1_0', 's1_1'); C = salla(kara(M.K[0][2], M.K[1][2], u), t, .006, .7); C.m[2, 3] += .10 * math.sin(t * 1.2); img, zb = M.ver(C, u); S = tek('su', lambda: Su(oku(K + 'pano1.exr')[0][..., :3], boy=52, ruzgar=4.6, yuk=.075, yon=.3, renk=(.026, .030, .026), kopuk=.25)); S.kur(t); img, zb = S.ciz(img, zb, C)
    for x, y, g, f, a in ((-190, 330, 90, 0, .95), (-88, 318, 70, 30, .9), (10, 340, 95, 60, .95), (130, 330, 80, 15, .9), (230, 350, 100, 77, .95), (-40, 300, 40, 44, .85)): oyna(img, zb, C, 'sutun', i + f, (x, y, 14), g, True, .5, a=a, yum=30, **SD)
    for x, y, z, g, f in ((-92, 281, 17, 13, 0), (8, 284, 17, 17, 21), (122, 283, 17, 12, 44), (-190, 283, 18, 15, 33)): oyna(img, zb, C, 'ates', i + f, (x, y, z), g, True, .8, ates=2.2, isik=(.5, .3, .2), ort=(.2, .2, .22), al=(.1, .09, .085), yum=9)
    img = sis(img, zb, C, .0021, (.46, .36, .27), t=t, dalga=.45)
    for x, y, t0, g in ((-22, 120, 28, 13), (34, 90, 70, 12), (-50, 150, 96, 14)): oyna(img, zb, C, 'su', i - t0, (x, y, -.3), g, isik=(.72, .58, .46), ort=(.26, .26, .28), al=(1, 1, 1), yum=3)
    return renkle(img, kare=i, **GR)
def s2(t, u, i):
    M = mek('s2_0', 's2_1'); C = salla(kara(M.K[0][2], M.K[1][2], u), t, .006, .8); img, zb = M.ver(C, u)
    for x, y, g, f in ((-34, 92, 40, 0), (30, 104, 48, 40), (4, 130, 60, 70)): oyna(img, zb, C, 'sutun', i + f, (x, y, 1), g, True, .5, a=.9, yum=14, **{**SD, 'isik': (.62, .52, .42)})
    img = sis(img, zb, C, .0058, (.40, .355, .31), t=t, dalga=.5)
    for x, y, t0, g in ((9, 52, 22, 15), (-8, 38, 74, 12)): q = i - t0; img = flas(img, zb, C, (x, y, 2), q, guc=.35, z0=15); oyna(img, zb, C, 'patlama' if t0 < 50 else 'toprak', q, (x, y, 0), g, ates=2.2, yum=4, **PD); topak(img, zb, C, q, t0, (x, y, 1), 14, 80, .07)
    for x, y, k, v in ((-7.5, 15.5, 0, 3.3), (-10.5, 17, 11, 3.2), (-14.5, 16, 5, 3.4)): q = x + t * v; golge(img, zb, C, (q, y - .25 * t * v * .3, .2), (.7, .5), .5); figur(img, zb, C, 'v5_kos', i * 1.15 + k, (q, y - .08 * t * v, .2), yum=.4)
    kul(img, zb, C, t); return renkle(img, kare=i, **GR)
def s3(t, u, i):
    M = mek('s3_0', 's3_1'); q = i - 58; C = salla(kara(M.K[0][2], M.K[1][2], u), t, .008, 1.0); C.m[2, 3] += .025 * math.exp(-q / 9) * math.sin(q * 1.4) if q > 0 else 0; img, zb = M.ver(C, u); D = isinlar(C.m, C.f, C.w, C.h)
    # çatı deliklerinden inen huzmeler: güneş yönü boyunca adımla
    g = np.array([math.sin(math.radians(-70)) * math.cos(math.radians(34)), math.cos(math.radians(-70)) * math.cos(math.radians(34)), math.sin(math.radians(34))]); d = np.minimum(zb, 60)[::4, ::4]; D4 = D[::4, ::4]; T = 0; n = 40
    for k in range(n): s = d * (k + .5) / n; X, Y, Z_ = (C.p[j] + D4[..., j] * s for j in range(3)); h = (11 - Z_) / g[2]; xt, yt = X + g[0] * h, Y + g[1] * h; a = orn(F(6), (xt + 50) / 23, (yt + 9) / 26); T = T + np.clip(a * 5 - 2.75, 0, 1) * (Z_ < 11) * d / n
    img = sis(img, zb, C, .011, (.13, .125, .125), t=t, dalga=.4); T = cv2.resize(cv2.GaussianBlur(T, (0, 0), 1.5), (W, H)); img = img + (T * .013 * (.8 + .4 * orn(F(7), np.linspace(0, 1, W)[None].repeat(H, 0).astype('f4') + t * .02, np.linspace(0, .6, H)[:, None].repeat(W, 1).astype('f4'))))[..., None] * np.array([1, .84, .64], 'f4')
    if q >= 0: img = flas(img, zb, C, (3, 46, 3), q, guc=.6, r=320, z0=9); oyna(img, zb, C, 'patlama', q, (3, 46, 0), 13, ates=2.2, yum=4, **PD); topak(img, zb, C, q, 4, (3, 44, 2), 15, 100, .06); topak(img, zb, C, q - 6, 6, (0, 9, 11), 2.0, 110, .025, renk=(.10, .09, .08))
    for k0, x, z in ((12, -.62, .98), (30, 1.02, 1.0), (84, -.62, .98), (97, 1.02, 1.0)):
        e = i - k0
        if 0 <= e < 3: cizgi(img, zb, C, (x, 3.5, z), (x + .02, 3.95, z + .02), .02, (8, 5, 2), 1.3 * math.exp(-e)); img += math.exp(-e * 1.2) * np.array([.06, .04, .02], 'f4') * np.exp(-zb / 5)[..., None]
        izli(img, zb, C, (x, 4, z), (x * 2 + 1, 58, 3), e / 24, 330, r=.016)
    kul(img, zb, C, t); return renkle(img, kare=i, **{**GR, 'poz': .92, 'doy': .78, 'kont': 1.3})
def s4(t, u, i):
    M = mek('s4_0', 's4_1'); C = salla(kara(M.K[0][2], M.K[1][2], u), t, .007, .9); img, zb = M.ver(C, u); n = .85 + .2 * math.sin(t * 9) * math.sin(t * 6.1 + 1); S = np.array(tek('sirt', lambda: json.load(open(K + 'sirt.json'))))
    for x, y, g, f in ((-26, 62, 34, 0), (8, 86, 46, 30), (36, 66, 36, 66)): oyna(img, zb, C, 'sutun', i + f, (x, y, 5), g, True, .6, isik=(.62 * n, .30 * n, .13 * n), ort=(.09, .10, .13), al=(.2, .17, .16), a=.95, yum=12)
    for x, y, z, g, f in ((-24, 45, 7, 9, 0), (7, 66, 4, 13, 21), (34, 50, 9, 10, 44), (-3, 33, .5, 6, 60)): oyna(img, zb, C, 'ates', i + f, (x, y, z), g, True, .9, ates=2.4, isik=(.4, .22, .12), ort=(.08, .09, .11), yum=6)
    img = sis(img, zb, C, .0105, (.17 * n, .098 * n, .062 * n), t=t, dalga=.5)
    for k, (x0, v, f) in enumerate(((-11.5, 1.5, 0), (-8.6, 1.5, 12), (-5.2, 1.45, 6), (-1.4, 1.5, 17), (2.6, 1.4, 3))): x = x0 + v * t * 1.9; z = float(np.interp(x, S[:, 0], S[:, 2])); figur(img, zb, C, 'v5_kos', i * 1.1 + f, (x, 18.4, z - .15), yum=.4, ton=(.34, .30, .30))
    for x, y, t0, g in ((14, 40, 40, 15),): q = i - t0; img = flas(img, zb, C, (x, y, 4), q, guc=.5, r=380, z0=16); oyna(img, zb, C, 'patlama', q, (x, y, 1), g, ates=2.4, yum=4, isik=(.6, .36, .2), ort=(.09, .10, .12), al=(.26, .21, .17)); topak(img, zb, C, q, t0, (x, y, 3), 15, 80, .07, parla=(4, 1.6, .5))
    kul(img, zb, C, t, 120, True); return renkle(parlama(img, 1, .14), kare=i, **{**GR, 'poz': 1.35, 'doy': .9})
CEK = [(0, s1), (5.1, s2), (10.0, s3), (15.0, s4)]
BIL = dict(yer='STALİNGRAD', tarih='KIZIL EKİM FABRİKASI  •  EKİM 1942', alt=[(5.7, 9.6, 'Çelik fabrikası, salon salon süren bir savaş alanı.'), (15.5, 19.2, 'Arkalarında yalnızca Volga var.')])
def sesler():
    k = Z.Kayit(); k.ek(Z.ruzgar(20), 0, .20); k.ek(zaman(Z.deniz(5.2), ((0, 1), (4.6, .8), (5.2, 0))), 0, .16); k.ek(Z.ates(20), 0, .20); k.ek(Z.muzik(20, 38.9, ton=(1, 1.498, 2, 2.378, 2.828), vur=(0, 5.1, 10, 15)), 0, .42); P = P_(k)
    for t, g, y, p in ((.8, .4, .1, -.5), (2.2, .35, .1, .4), (3.4, .4, .15, -.2), (6.0, .8, .8, .3), (8.2, .7, .7, -.3), (12.42, .95, .9, .1), (16.65, .85, .8, .4), (18.9, .4, .2, -.4)): P(t, g, y, p)
    for t, p in ((10.5, -.2), (11.25, .2), (13.5, -.2), (14.04, .2)): k.ek(Z.yanki(Z.tufek(.1), 1.8, 2600, .45), t, .6, p)
    for t, n in ((7.0, 9), (13.0, 8), (17.6, 11)): k.ek(Z.yanki(Z.mg(n, 13, .7), 1.6, 2200, .45), t, .26, .4)
    k.ek(Z.adim(4.8, 3, .1), 5.2, .2); k.ek(Z.adim(4.8, 2.8, .1), 15.1, .18); k.yaz(f'{WK}/ses/v5.wav')
if __name__ == '__main__': calistir('v5', CEK, BIL, sesler)
