from cekim import *
import ses as Z
K = K_ + 'v1_'; _m = {}
def mek(*y):
    if y not in _m: _m[y] = Mekan(*[K + q for q in y])
    return _m[y]
def tek(k, f):
    if k not in _m: _m[k] = f()
    return _m[k]
GR = dict(poz=1.05, doy=.68, kont=1.24, golge=(.012, .018, .022), isik=(.98, 1.0, 1.02), vin=.55); SIS = (.30, .33, .35)
D = dict(isik=(.62, .64, .66), ort=(.24, .26, .29), al=(.17, .14, .11))
def yag(n=1500, k='y', **q): return tek(k, lambda: Yagis(n, (22, 26, 13), (-1.6, .6, -9.5), .042, .0017, (.50, .54, .58), .34, tohum=3, **q))
def patlar(img, zb, C, i, L, isik=0):
    for x, y, t0, g in L:
        q = i - t0
        if q < 0: continue
        if isik and q < 9: img += np.exp(-q * .55) * np.array([.07, .04, .016], 'f4') * isik * np.exp(-np.maximum(np.abs(zb - C.izd([x, y, 1.])[2]) - 6, 0) / 30)[..., None]
        oyna(img, zb, C, 'toprak', q, (x, y, -.3), g, yum=8, **D); topak(img, zb, C, q, t0, (x, y, .6), 13, 70, .06)
def kis(img, zb, C):
    """siper dibindeki su göğü ayna gibi yansıtmasın"""
    y = np.arange(C.h, dtype='f4')[:, None] / C.h; l = img.mean(-1); m = np.clip((l - .20) / .10, 0, 1) * (zb < 14) * np.clip((y - .62) / .05, 0, 1); m = cv2.GaussianBlur(m.astype('f4'), (0, 0), 1.5)[..., None]; return img * (1 - m) + np.minimum(img, .10 + .10 * img) * m
def s1(t, u, i):
    M = mek('s1_0', 's1_1'); C = salla(kara(M.K[0][2], M.K[1][2], u), t, .004, .8); img, zb = M.ver(C, u); img = kis(img, zb, C)
    for x, y, g, f in ((-60, 260, 40, 0), (90, 330, 50, 40), (-160, 380, 60, 70)): oyna(img, zb, C, 'sutun', i + f * 2, (x, y, 0), g, True, .5, isik=(.5, .52, .54), ort=(.22, .24, .27), al=(.12, .11, .11), a=.8, yum=30)
    img = sis(img, zb, C, .0042, SIS, t=t, dalga=.4); patlar(img, zb, C, i, ((34, 118, 14, 22), (-46, 96, 47, 20), (12, 150, 74, 24), (-9, 74, 101, 16)), 1); yag().ciz(img, zb, C, t); return renkle(img, kare=i, **GR)
def s2(t, u, i):
    M = mek('s2_0', 's2_1'); C = salla(kara(M.K[0][2], M.K[1][2], u), t, .010, 1.0); q = i - 62; C.m[2, 3] += (.022 * math.exp(-q / 9) * math.sin(q * 1.5) if q > 0 else 0); img, zb = M.ver(C, u); img = kis(img, zb, C); img = sis(img, zb, C, .016, (.24, .26, .27), t=t, dalga=.5); patlar(img, zb, C, i, ((-2.5, 24, 60, 11),), .8)
    if q > 0: topak(img, zb, C, q, 5, (-1.5, 15, 2.4), 7, 130, .022)
    tek('y2', lambda: Yagis(1300, (9, 14, 7), (-.9, .4, -9), .04, .0014, (.50, .54, .58), .34, tohum=5)).ciz(img, zb, C, t); return renkle(img, kare=i, **{**GR, 'poz': 1.25})
def s3(t, u, i):
    a, da = tek('s3', lambda: oku(K + 's3_0.exr')); b, _ = tek('s3i', lambda: oku(K + 's3_isik.exr')); g = Kam.oku(K + 's3_0.json'); n, v = tek('nm', lambda: [np.array(q) for q in json.load(open(K + 'namlu.json'))]); T = (9, 78); q = min((i - k for k in T if i >= k), default=999); C = Kam(g.m, g.f); s = 9 * O * math.exp(-q / 7) * math.sin(q * 1.9) if q < 40 else 0; e = math.exp(-q * .62) if q < 14 else 0
    img = a[..., :3] * 1.0 + b[..., :3] * e * 1.0; z = da.copy(); k = 1.035 - .03 * u; A = np.float32([[k, 0, (1 - k) * W / 2 + 4 * O * math.sin(t * 1.3)], [0, k, (1 - k) * H / 2 + s]]); img = cv2.warpAffine(img, A, (W, H), borderMode=cv2.BORDER_REPLICATE); z = cv2.warpAffine(z, A, (W, H), flags=cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE); img = sis(img, z, C, .009, (.085, .10, .125), t=t, dalga=.4); img += e * np.array([.05, .028, .012], 'f4') * np.exp(-z / 60)[..., None]
    for j, k0 in enumerate(T):
        q = i - k0
        if 0 <= q < 60: L = 1 + 9 * math.exp(-q * .6); oyna(img, z, C, 'patlama', q, n + v * (1 + 5 * (1 - math.exp(-q / 8))) + np.array([0, 0, -2.2]), 5.4, isik=(.20 * L, .18 * L, .16 * L), ort=(.09, .10, .13), al=(.5, .5, .5), a=.85 * math.exp(-q / 34), ates=3, yum=2)
        if 0 <= q < 3: r = np.random.default_rng(k0); [cizgi(img, z, C, n, n + v * r.uniform(1.2, 2.6) + r.normal(size=3) * .28, .10, (9, 5.2, 2), 1.5 * math.exp(-q)) for _ in range(12)]
        if 0 <= q < 40: topak(img, z, C, q, 3 + j, n, 9, 34, .010, parla=(6, 2.6, .7))
    yag().ciz(img, z, C, t); img = parlama(img, 1, .16); return renkle(img, kare=i, **{**GR, 'poz': 1.55, 'doy': .8})
def s4(t, u, i):
    M = mek('s4_0', 's4_1'); C = salla(kara(M.K[0][2], M.K[1][2], u), t, .006, 1.0); img, zb = M.ver(C, u); T = ((-60, 210, 4, 30), (50, 170, 26, 28), (-22, 130, 48, 24), (90, 230, 62, 34), (14, 95, 80, 20), (-75, 160, 96, 28)); img = sis(img, zb, C, .0055, (.075, .088, .11), t=t, dalga=.4); G = 0
    for x, y, t0, g in T:
        q = i - t0
        if q < 0: continue
        e = math.exp(-q * .33); P = C.izd([x, y, 3.]); yy, xx = np.mgrid[0:H, 0:W]; h = np.exp(-(((xx - P[0]) / 330 / O) ** 2 + ((yy - P[1]) / 200 / O) ** 2)) + .12; img += (h * e * (zb > 40) * .9 + h * e * .10)[..., None].astype('f4') * np.array([1, .52, .20], 'f4'); L = 1 + 14 * e; oyna(img, zb, C, 'toprak', q, (x, y, -.3), g, isik=(.12 * L, .10 * L, .09 * L), ort=(.07, .08, .10), al=(.30, .26, .22), ates=4, yum=10); topak(img, zb, C, q, t0, (x, y, 1), 15, 60, .07, parla=(4, 1.7, .5)); G += e / (1 + y / 60)
    yag().ciz(img, zb, C, t); img = parlama(img, 1, .16); return renkle(img, kare=i, **{**GR, 'poz': 1.9, 'doy': .8})
CEK = [(0, s1), (5.2, s2), (10.2, s3), (15.2, s4)]
BIL = dict(yer='ANZİO', tarih='İTALYA  •  ŞUBAT 1944', alt=[(5.8, 9.7, 'Kurutulmuş bataklıkta siperler suyla doluyor.'), (15.7, 19.2, 'Çıkarma birlikleri dört ay boyunca top ateşi altında kalacak.')])
def sesler():
    k = Z.Kayit(); k.ek(Z.yagmur(20), 0, .34); k.ek(Z.ruzgar(20), 0, .12); k.ek(Z.muzik(20, 38.9, vur=(0, 5.2, 10.2, 15.2)), 0, .36); P = lambda t, g, y, p: k.ek(Z.yanki(Z.patlama(1.2, 1, y), 1.8, 1500, .35), t, g, p)
    for q in ((.6, .45, .3, .3), (1.95, .5, .35, -.4), (3.1, .4, .25, .1), (4.2, .5, .4, -.1), (7.7, .85, .85, -.1), (15.4, .4, .2, -.4), (16.3, .45, .25, .3), (17.2, .5, .35, -.2), (17.8, .4, .25, .5), (18.55, .55, .45, .1), (19.2, .4, .3, -.4)): P(*q)
    k.ek(Z.ıslik(1.3), 6.45, .22, -.2); k.ek(Z.adim(4.8, 1.7, 1), 5.3, .20); P(10.57, 1, 1, .1); P(13.45, 1, 1, .1); k.yaz(f'{WK}/ses/v1.wav')
if __name__ == '__main__': calistir('v1', CEK, BIL, sesler)
