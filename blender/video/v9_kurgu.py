from ortak import *
from ortak import _m
K = K_ + 'v9_'; mek = mekci(K); GR = dict(poz=1.9, doy=.74, kont=1.16, golge=(.006, .013, .026), isik=(.96, 1.0, 1.05), vin=.6); PUS = (.060, .078, .110); TZ = dict(isik=(.20, .24, .32), ort=(.05, .065, .09), al=(.75, .68, .58)); IZ = (6, 2.4, .7)
def cip(img, zb, C, ad, x, y, z, i, k=0, toz=1, yon=1, ton=(1, 1, 1), tk=TZ, **kw):
    if toz:
        for j, (d, g, a) in enumerate(((8, 9, .45), (4.6, 6, .5))): oyna(img, zb, C, 'toz', i + k * 13 + j * 29, (x + (j - .5) * .8, y - d * yon, z - .4), g, True, 1, a=a * toz, yum=3, **tk)
    golge(img, zb, C, (x, y, z), (1.0, 1.8), .55); figur(img, zb, C, ad, 0, (x, y, z - .02 + .035 * math.sin(i * .55 + k * 2)), yum=.6, don=.014 * math.sin(i * .37 + k), ton=ton, **kw)
def s1(t, u, i):
    M = mek('s1_0', 's1_1'); C = salla(kara(M.K[0][2], M.K[1][2], u), t, .005, .7); img, zb = M.ver(C, u); S = np.array(tek('iz', lambda: json.load(open(K + 'iz.json')))); zz = lambda c, y: float(np.interp(y, *S[np.abs(S[:, 0] - c) < .1][:, 1:].T)); L = []
    for k in range(7): c = -3 if k % 2 else 3.4; L.append((c, 7 + k * 11 + t * 5.2, k))
    for c, y, k in sorted(L, key=lambda q: -q[1]): cip(img, zb, C, 'v9_cip_arka', c, y, zz(c, y), i, k)
    img = sis(img, zb, C, .0017, PUS, t=t, dalga=.4); return renkle(img, kare=i, **GR)
def s2(t, u, i):
    n = min(int(i), 113); a, da = tek(('z', n), lambda: oku(K + f's2_z{n:03d}.exr')); c, _ = tek('s2', lambda: oku(K + 's2_0.exr')); _m.pop(('z', n - 6), None); bg = cv2.resize(cv2.GaussianBlur(a[..., :3], (0, 0), 1.3), (W, H), interpolation=cv2.INTER_CUBIC); bg = np.maximum(bg, 0); Zb = cv2.resize(da, (W, H), interpolation=cv2.INTER_NEAREST); g = np.clip((Zb - 8) / 60, 0, 1)[..., None] * .55; bg = bg * (1 - g) + np.array(PUS, 'f4') * g
    y, x = np.mgrid[0:H, 0:W].astype('f4'); q = orn(F(7), x / W * .8 - t * .55, y / H * .7); toz = np.clip(q * 2.4 - 1.0, 0, 1) * np.clip((y / H - .42) * 3, 0, 1) * .5; bg = bg * (1 - toz[..., None]) + np.array([.10, .105, .12], 'f4') * toz[..., None]; h0, w0 = c.shape[:2]; r = .010 * math.sin(t * 5.1) + .006 * math.sin(t * 8.7 + 1); k = 1.04; X, Y = x - W / 2, y - H / 2; f = cv2.remap(c, (X * math.cos(r) - Y * math.sin(r)) / k + w0 / 2 + O * 6 * math.sin(t * 6.3), (X * math.sin(r) + Y * math.cos(r)) / k + h0 / 2 + O * (11 * math.sin(t * 7.1) + 5 * math.sin(t * 12.7)), cv2.INTER_LINEAR); bg = bg * .8 / (1 + bg.mean(-1, keepdims=True) * 11); img = bg * (1 - f[..., 3:]) + f[..., :3] * .62; return renkle(img.astype('f4'), kare=i, **GR)
UC = tek('uc_', lambda: None)
def s3(t, u, i):
    M = mek('s3_0', 's3_1'); C = salla(kara(M.K[0][2], M.K[1][2], u), t, .010, 1.0); img, zb = M.ver(C, u); fl = np.clip((i - 3) / 3, 0, 1) * math.exp(-max(i - 8, 0) / 60); img = img * (1 + .8 * fl)  # işaret fişeği
    U = json.load(open(K + 'uc.json'))['uc'] if ('U',) not in _m else _m[('U',)]; _m[('U',)] = U; YN = ((0, 34), (2, 62), (1, 78), (3, 96)); Y = [(-2.9, 13), (3.0, 11), (-6.3, 21), (6.8, 19)]
    for j, (k, t0) in enumerate(YN):
        x, y = U[k]; q = i - t0
        if q < 0: continue
        P = (x, y, 2.2); e = 1 - math.exp(-q / 10); img = flas(img, zb, C, P, q, guc=.3, r=2600 / y * 6, z0=y * .4); D = np.exp(-np.abs(zb - y) / 24) * e * (.85 + .15 * math.sin(t * 10 + k)); img = img + (img * D[..., None] * np.array([5, 2.4, .9], 'f4')) * .17 / (1 + img.mean(-1, keepdims=True) * 2.5)
        oyna(img, zb, C, 'patlama', q, (x, y, 1), 13, ates=2.6, yum=5, isik=(.6, .33, .18), ort=(.06, .07, .09), al=(.24, .20, .17)); oyna(img, zb, C, 'ates', q + k * 9, (x, y - 4.5, 1.6), 9.5, True, 1, a=e, ates=2.6, yum=4, isik=(.4, .2, .1), ort=(.05, .06, .08)); oyna(img, zb, C, 'sutun', max(q, 0) + 14, (x, y - 3.5, 6), 24, True, .7, a=min(1, q / 26), isik=(.5, .22, .09), ort=(.045, .055, .08), al=(.2, .17, .16), yum=6); topak(img, zb, C, q, k, P, 14, 70, .05, parla=(6, 2.4, .7))
    img = sis(img, zb, C, .0021, np.array(PUS) + np.array([.05, .022, .006]) * min(1, max(0, i - 34) / 50), t=t, dalga=.4)
    for j, (x, y0) in enumerate(Y):
        for h in range(28):
            k0 = 6 + j * 3 + h * 3.4 + (h // 7) * 9; e = (i - k0) / 24
            if 0 <= e < .5: T = U[(j + h // 7) % 4]; izli(img, zb, C, (x + .2, y0 + t * 3 + 2.4, 1.9), (T[0] + math.sin(h * 1.7) * 2.4, T[1], 1.6 + math.cos(h * 2.1) * 1.3), e, 210, IZ, .04, 5)
            if 0 <= i - k0 < 2: p = np.array([x + .2, y0 + t * 3 + 1.0, 1.85]); cizgi(img, zb, C, p, p + [0, .5, .02], .09, (8, 4.6, 1.8), 1.2)
    for j in (2, 3, 0, 1): x, y0 = Y[j]; cip(img, zb, C, 'v9_cip_arka', x, y0 + t * 3, 0, i, j, .8); e = min(1, max(0, i - 34) / 40); figur(img, zb, C, 'v9_cip_arka_a', 0, (x, y0 + t * 3 - .02, -.02 + .035 * math.sin(i * .55 + j * 2)), yum=.6, don=.014 * math.sin(i * .37 + j), ton=(.05 * e,) * 3, a=.999) if 0 else None
    return renkle(parlama(img, 1, .14), kare=i, **{**GR, 'poz': 1.2, 'doy': .85})
def s4(t, u, i):
    M = mek('s4_0', 's4_1'); C = salla(kara(M.K[0][2], M.K[1][2], u), t, .007, .9); img, zb = M.ver(C, u); n = .9 + .13 * math.sin(t * 11) * math.sin(t * 7.3 + 1) + .06 * math.sin(t * 23); img = img * n
    for x, y, z, g, f in ((6, 80, 7, 34, 0), (-31, 57, 7, 32, 30), (19, 40, 7, 26, 60), (-9, 28.5, 6.5, 20, 15)): oyna(img, zb, C, 'sutun', i + f, (x, y, z), g, True, .7, isik=(.62 * n, .27 * n, .11 * n), ort=(.045, .055, .08), al=(.18, .155, .145), a=.95, yum=6)
    for x, y, z, g, f in ((6, 78, 2.0, 11, 50), (-31, 55, 1.8, 11, 9), (18, 36, 2.2, 10.5, 21), (22, 39, 1.6, 6, 66), (-9, 27, 2.4, 8.5, 0), (-12.4, 26.5, 1.8, 5.4, 37), (-5.6, 26.5, 1.4, 4.6, 73)): oyna(img, zb, C, 'ates', i + f, (x, y, z), g, True, 1.0, ates=2.6, isik=(.4, .2, .1), ort=(.05, .06, .08), yum=4)
    img = sis(img, zb, C, .0028, (.105 * n, .058 * n, .038 * n), t=t, dalga=.5); q = i - 52; img = flas(img, zb, C, (18, 40, 3), q, guc=.6, r=420, z0=20); oyna(img, zb, C, 'patlama', q, (18, 40, 1), 14, ates=2.8, yum=5, isik=(.7, .36, .18), ort=(.06, .07, .09), al=(.24, .20, .17)); topak(img, zb, C, q, 3, (18, 40, 2), 15, 110, .05, parla=(6, 2.4, .7))
    TA = dict(isik=(.55 * n, .27 * n, .13 * n), ort=(.05, .055, .07), al=(.72, .62, .50))
    for k, (x0, y, v) in enumerate(((-17, 19, 7.2), (-27.5, 15.5, 7.3), (-40, 17.5, 7.4))):
        x = x0 + v * t; [oyna(img, zb, C, 'toz', i + k * 17 + j * 29, (x - 4 - j * 3.4, y + .3, -.35), 6 + 3 * j, True, 1, a=.5, yum=3, **TA) for j in range(2)]; b = .035 * math.sin(i * .55 + k * 2); d = .016 * math.sin(i * .41 + k); golge(img, zb, C, (x, y, 0), (2, .9), .6); figur(img, zb, C, 'v9_cip_yan', 0, (x, y, b - .02), yum=.6, don=d, ayna=True, ton=(.9, .9, .9)); ark = K_ and sp('v9_cip_yan_a')[0][0]; s_ = ark.astype('f4').copy(); s_[..., 3] = 0; kart(img, zb, C, (x, y - .01, b - .02), 5.2, s_, don=d, ayna=True, ton=(.8 * n,) * 3, yum=.6)
    r = np.random.default_rng(8); P = r.random((200, 3)) * [44, 50, 18]
    for k, p in enumerate(P): q = np.array([-22 + (p[0] + 1.8 * t + .6 * math.sin(t * 2 + k)) % 44, 12 + p[1], (p[2] + t * 2.4) % 18]); cizgi(img, zb, C, q, q + [.03, 0, .06], .015, (5, 1.9, .5), .85)
    return renkle(parlama(img, 1, .15), kare=i, **{**GR, 'poz': 1.5, 'doy': .92})
CEK = [(0, s1), (5.0, s2), (9.7, s3), (14.9, s4)]
BIL = dict(yer='SİDİ HANEİSH', tarih='MISIR  •  26-27 TEMMUZ 1942', alt=[(5.5, 9.3, 'On sekiz cip, ay ışığında farlarını yakmadan ilerliyor.'), (15.4, 19.2, 'Dakikalar içinde pistteki uçaklar alev alıyor.')])
def sesler():
    k = Z.Kayit(); k.ek(Z.ruzgar(20, 1, 520), 0, .24); k.ek(Z.muzik(20, 43.65, ton=(1, 1.498, 2, 2.119, 2.997), vur=(0, 5, 9.7, 14.9)), 0, .36); k.ek(zaman(Z.motor(20, 46, 4, 900, .35) + .7 * Z.motor(20, 51, 4, 800, .35), ((0, .45), (4.8, .5), (5, 1), (9.5, 1), (9.8, .5), (14.9, .5), (17, .85), (20, .4))), 0, .34); P = P_(k)
    for j in range(4):
        for b in range(4): k.ek(Z.yanki(Z.mg(7, 17, .15 + .1 * j), 1.5, 2600, .35), 9.95 + j * .13 + b * 1.28, .34, (-.4, .4, -.6, .6)[j])
    for t, g, y, p in ((11.12, .85, .7, -.3), (12.3, .7, .5, -.2), (12.95, .75, .6, .4), (13.7, .7, .4, .3), (17.07, 1, .9, .4)): P(t, g, y, p)
    k.ek(zaman(Z.ates(9), ((0, 0), (1.5, .4), (4, 1), (9, 1))), 11, .34); k.yaz(f'{WK}/ses/v9.wav')
if __name__ == '__main__': calistir('v9', CEK, BIL, sesler)
