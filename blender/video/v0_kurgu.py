from cekim import *
import ses as Z
K = K_ + 'v0_'; GR = dict(poz=1.0, doy=.66, kont=1.24, golge=(.012, .020, .030), isik=(.97, 1.0, 1.04), vin=.5)
SIS = (.36, .41, .46); _m = {}
def mek(ad, *y):
    if ad not in _m: _m[ad] = Mekan(*[K + q for q in y])
    return _m[ad]
def su(ad, **k):
    if ad not in _m: _m[ad] = Su(puslu(oku(K + ad + '.exr')[0][..., :3]), **k)
    return _m[ad]
def puslu(p, a=.75, d=9):
    """yansımadaki ufku pusla yumuşat"""
    p = cv2.GaussianBlur(p, (0, 0), p.shape[1] / 300); e = np.abs(np.linspace(90, -90, p.shape[0]))[:, None, None]; m = a * np.exp(-(e / d) ** 2); return (p * (1 - m) + np.array(SIS, 'f4') * m).astype('f4')
def kopuk(t, y0=0, g=5):
    """kıyıya vuran dalgalar"""
    def f(X, Y, d):
        n = orn(F(11), X / 40, Y / 60) * 9; a = np.exp(-np.clip(d, 0, 9) * 1.1) * .55
        for k in range(3): c = y0 + ((t * 2.3 + k * 9) % 27) - 24 + n; a = a + np.exp(-((Y - c) / .9) ** 2) * .9 + .35 * np.exp(-np.clip(c - Y, 0, 99) / 3.4) * (Y < c)
        return a * np.clip((Y + 60) / 20, 0, 1)
    return f
DUM = [(-170, 262, 24, 0), (-60, 275, 30, 20), (62, 255, 22, 41), (165, 270, 34, 60), (260, 260, 26, 33)]
def s1(t, u, i):
    M = mek('s1', 's1_0', 's1_1'); a, b = M.K[0][2], M.K[1][2]; C = salla(kara(a, b, u), t, .006, .55); C.m[2, 3] += .35 * math.sin(t * 1.25); C = Kam(C.m, C.f)
    img, zb = M.ver(C, u); S = su('pano1', boy=70, ruzgar=7.5, yuk=.24, yon=1.2, renk=(.030, .044, .046), kopuk=.62); S.kur(t + 5); img, zb = S.ciz(img, zb, C)
    for x, y, g, f in DUM: oyna(img, zb, C, 'sutun', i + f * 2, (x, y, 14), g * 2.3, True, .5, isik=(.75, .77, .8), ort=(.35, .38, .42), al=(.16, .15, .15), a=.85, yum=30)
    img = sis(img, zb, C, .0015, SIS, t=t, dalga=.35)
    for x, y, t0, g in ((-95, 176, 10, 26), (28, 160, 38, 30), (128, 184, 66, 26), (-20, 170, 92, 24)): oyna(img, zb, C, 'toprak', i - t0, (x, y, .5), g, isik=(.8, .8, .82), ort=(.4, .43, .47), al=(.17, .155, .13), yum=20)
    for x, y, t0 in ((-60, -60, 22), (74, -95, 58), (18, -20, 88)): oyna(img, zb, C, 'su', i - t0, (x, y + 20 * t / 5, -.4), 14, isik=(.62, .66, .7), ort=(.2, .22, .24), al=(1, 1, 1), yum=3)
    for k, (x, y, q, f) in enumerate(((-9.5, -278, 0, 0), (8.5, -262, 2, 1.7), (-31, -225, 0, 3.1), (34, -205, 2, 4.4), (2, -170, 1, 2.2), (-62, -150, 0, .6), (72, -140, 2, 5.2))):
        y += t * 6.2; z = .22 * math.sin(t * 1.9 + f) - .15; d = .035 * math.sin(t * 1.5 + f * 2)
        s = math.exp(-abs(y + 300 + 9) * 0) ; figur(img, zb, C, 'v0_arac', q, (x, y, z - .5), don=d, yum=.5, ton=(.92, .95, 1)); kart(img, zb, C, (x + .2 * math.sin(t * 3 + f), y - 1.2, z - .75), 6.8, _kopuk(i + k * 7) * .85, a=.7, yum=.6)
    img = sis(img, zb, C, .0003, (.42, .46, .50)); return renkle(img, kare=i, **GR)
def _kopuk(i):
    """pervane suyu / köpük yaması"""
    k = ('kop', i % 48)
    if k not in _m:
        n = F(12)[(i * 5) % 400:(i * 5) % 400 + 90, 40:360]; y, x = np.mgrid[0:1:90j, -1:1:320j]; a = np.clip((n * 2.1 - .72) * 1.7, 0, 1) * np.exp(-((x / .62) ** 4)) * np.exp(-((y - .55) / .26) ** 2); _m[k] = np.dstack([a * .62, a * .66, a * .70, a]).astype('f4')
    return _m[k]
def s2(t, u, i):
    M = mek('s1', 's1_0', 's1_1'); a, b = M.K[0][2], M.K[1][2]; rl = .030 * math.sin(t * 1.35) + .012 * math.sin(t * 2.9); pt = .020 * math.sin(t * 1.7 + 1)
    from scipy.spatial.transform import Rotation as Ro
    m = b.m.copy(); m[1, 3] = b.m[1, 3] - 6 + t * 2; m[2, 3] = 2.6; m[:3, :3] = m[:3, :3] @ Ro.from_euler('xyz', [pt * 1.4 - .01, 0, rl * 1.5]).as_matrix(); C = Kam(m, b.f * 1.06); img, zb = M.ver(C, 1); S = su('pano1', boy=70, ruzgar=7.5, yuk=.24, yon=1.2, renk=(.030, .044, .046), kopuk=.62); S.kur(t + 11); img, zb = S.ciz(img, zb, C)
    for x, y, g, f in DUM: oyna(img, zb, C, 'sutun', i + f * 2 + 90, (x, y, 14), g * 2.3, True, .5, isik=(.75, .77, .8), ort=(.35, .38, .42), al=(.16, .15, .15), a=.85, yum=30)
    img = sis(img, zb, C, .0015, SIS, t=t, dalga=.3)
    for x, y, t0, g in ((-35, 215, 14, 30), (22, 225, 50, 30), (-10, -160, 80, 14)): oyna(img, zb, C, 'toprak', i - t0, (x, y, 2), g, isik=(.95, .95, 1), ort=(.45, .48, .52), al=(.3, .29, .27), yum=20)
    if 'tek' not in _m: c, z = oku(K + 's2_0.exr'); _m['tek'] = (c, z)
    c, z = _m['tek']; h0, w0 = c.shape[:2]; yy, xx = np.mgrid[0:H, 0:W].astype('f4'); r = rl * .35; X = (xx - W / 2) * math.cos(r) - (yy - H / 2) * math.sin(r); Y = (xx - W / 2) * math.sin(r) + (yy - H / 2) * math.cos(r); q = 1.06 - .05 * u
    dx = O * (7 * math.sin(t * 1.9) + 5 * np.sin(xx / 260 / O + t * 2.3)); dy = O * (11 * math.sin(t * 2.3 + .6) + 5 * np.sin(xx / 210 / O + t * 1.8 + 2) * np.clip((yy / O - 250) / 300, 0, 1)); k = cv2.remap(c, (X / q + dx + w0 / 2).astype('f4'), (Y / q + dy + h0 / 2).astype('f4'), cv2.INTER_LINEAR)
    for t0, x in ((20, -1.0), (66, 1.4), (96, -.3)):  # pruvadan aşan serpinti
        if 0 <= i - t0 < 40: s = isikla(fx('serpinti')[i - t0], (.66, .70, .74), (.2, .22, .24), (1, 1, 1)); kart(img, np.full((H, W), 9e3, 'f4'), Kam(np.array([[1, 0, 0, 0], [0, 0, -1, -9.], [0, 1, 0, 0], [0, 0, 0, 1]], float), W * .8), (x, 0, .1), 7.5, s, a=.75)
    img = img * (1 - k[..., 3:]) + k[..., :3] * np.array([.88, .92, .98], 'f4')
    dz = np.full((H, W), 1e3, 'f4')
    if '_y' not in _m: _m['_y'] = Yagis(420, (9, 9, 6), (.8, -7, -2.2), .016, .0016, (.50, .55, .60), .42, tohum=4)
    _m['_y'].ciz(img, dz, Kam(np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float), W * .75), t); return renkle(img, kare=i, **{**GR, 'vin': .75})
def s3(t, u, i):
    M = mek('s3', 's3_0', 's3_1'); a, b = M.K[0][2], M.K[1][2]; C = salla(kara(a, b, u), t, .011, .9); img, zb = M.ver(C, u); img *= .92; S = su('pano3', boy=26, ruzgar=4.5, yuk=.075, yon=1.35, renk=(.05, .055, .05), kopuk=.5); S.kur(t); w = lambda X, Y: .16 * np.exp(-((((Y - t * 2.3 + orn(F(11), X / 40, Y / 60) * 9) % 9) - 4.5) / 1.1) ** 2); img, zb = S.ciz(img, zb, C, w, kopuk(t))
    for x, y, g, f in DUM: oyna(img, zb, C, 'sutun', i + f * 2 + 30, (x * .8, y - 8, 10), g * 2, True, .5, isik=(.75, .77, .8), ort=(.35, .38, .42), al=(.14, .13, .13), a=.9, yum=30)
    img = sis(img, zb, C, .0026, (.33, .37, .41), t=t, dalga=.4); r = np.random.default_rng(9)
    for x, y, t0, g in ((-14, 34, 16, 13), (17, 48, 46, 15), (-3, 66, 74, 17), (30, 30, 96, 13)):
        q = i - t0
        if 0 <= q < 5: img += np.exp(-q) * np.array([.5, .4, .28], 'f4')
        oyna(img, zb, C, 'toprak', q, (x, y, .5), g, isik=(.8, .8, .82), ort=(.4, .43, .47), al=(.26, .235, .20), yum=5); topak(img, zb, C, q, t0, (x, y, 1), 13, 60, .05)
    L = [(x, y, k) for k, (x, y) in enumerate(((-3.6, 7.5), (2.7, 9.2), (6.4, 13), (-8.5, 12.5), (-1.0, 14.5), (9.8, 19), (-12, 21), (3.8, 24), (-5, 28), (14, 31), (-19, 33), (0, 39), (8, 46), (-10, 50)))]
    for x, y, k in sorted(L, key=lambda q: -q[1]):
        y += t * (1.35 if k < 6 else 2.1); z = float(.020 * y - .35); ad, n, h = ('v0_yuru', 32, 1.0) if k < 6 and k % 2 == 0 else ('v0_kos', 24, 1.15); f = i * h * (1 if k < 6 else 1.1) + k * 7; golge(img, zb, C, (x, y, max(z, .0)), (.7, .5), .45); figur(img, zb, C, ad, f, (x, y, z - .02), ayna=k % 3 == 1, yum=.4, ton=(.8, .82, .84))
        if k < 6 and z < .1: kart(img, zb, C, (x, y - .3, .0), 1.5, _kopuk(i * 2 + k * 9) * .8, a=.35, yum=.5)
    img = sis(img, zb, C, .0016, (.36, .39, .42)); return renkle(img, kare=i, **{**GR, 'kont': 1.3})
def s4(t, u, i):
    M = mek('s4', 's4_0', 's4_1'); C = salla(kara(M.K[0][2], M.K[1][2], u), t, .003, .6); img, zb = M.ver(C, u); S = su('pano4', boy=110, ruzgar=8, yuk=.28, yon=-1.9, renk=(.030, .044, .046), kopuk=.75); S.kur(t); img, zb = S.ciz(img, zb, C, 0, lambda X, Y, d: kopuk(t)(X, Y, d) * (Y > -40)); uz = zb > 20
    for x, y, g, f in ((-60, 60, 40, 3), (70, 90, 46, 30), (-130, 120, 50, 60)): oyna(img, zb, C, 'sutun', i + f * 2, (x, y, 1), g, True, .5, isik=(.75, .77, .8), ort=(.35, .38, .42), al=(.13, .125, .125), a=.85, yum=30)
    img = np.where(uz[..., None], sis(img, zb, C, .00058, (.52, .57, .62), t=t, dalga=.3), img)
    for x, y, t0, g in ((-30, 70, 8, 22), (20, 40, 34, 24), (-70, 30, 58, 24), (45, 95, 84, 24)): oyna(img, zb, C, 'toprak', i - t0, (x, y, 1), g, isik=(.85, .85, .88), ort=(.42, .45, .5), al=(.27, .25, .22), yum=20)
    for k, (x, y, t0) in enumerate(((-420, -1900, 12), (260, -2100, 40), (-900, -2400, 63), (620, -1800, 88))):
        q = i - t0
        if 0 <= q < 5: p = np.array([x, y, 14.]); cizgi(img, zb, C, p, p + [16, 0, 0], 9, (6, 3.6, 1.4), 1.2 * math.exp(-q * .6))
    return renkle(img, kare=i, **{**GR, 'vin': .8, 'poz': 1.0})
CEK = [(0, s1), (5.2, s2), (10.2, s3), (15.4, s4)]
BIL = dict(yer='OMAHA KUMSALI', tarih='NORMANDİYA  •  6 HAZİRAN 1944, 06.30', alt=[(6.0, 9.8, 'İlk dalga, kurşuni bir sabahta kıyıya yaklaşıyor.'), (15.8, 19.2, 'Önlerinde 300 metre açık kumsal ve ateş kusan yamaçlar var.')])
def sesler():
    k = Z.Kayit(); k.ek(Z.deniz(20), 0, .30); k.ek(Z.ruzgar(20), 0, .12); k.ek(Z.motor(10.4, 27, 7, 620, .5), 0, .22); k.ek(Z.muzik(20, 41.2, vur=(0, 5.2, 10.2, 15.4)), 0, .34)
    for t, g, y, p in ((.4, .3, .1, -.5), (1.6, .35, .1, .2), (2.75, .3, .1, .5), (3.9, .35, .15, -.1), (5.8, .3, .15, -.3), (7.3, .35, .2, .4), (8.5, .5, .45, 0), (10.9, .7, .8, -.4), (12.1, .75, .85, .4), (13.3, .65, .75, 0), (14.2, .6, .7, .5), (15.9, .35, .2, -.3), (17, .35, .2, .2), (18, .4, .2, -.4), (19, .3, .2, .3)): k.ek(Z.yanki(Z.patlama(1.1, 1, y), 1.5, 1500, .3), t, g, p)
    for t, n, p in ((10.4, 12, .3), (12.6, 14, -.4), (14.4, 10, .1)): k.ek(Z.yanki(Z.mg(n, 18, .7), 1.4, 2200, .4), t, .28, p)
    k.ek(Z.adim(5, 3.2, .9), 10.2, .22); k.ek(Z.yanki(Z.mg(16, 19, .15), 1.2, 3000, .3), 16.3, .30, .1); k.ek(Z.yanki(Z.mg(12, 19, .15), 1.2, 3000, .3), 18.1, .28, .1); k.yaz(f'{WK}/ses/v0.wav')
if __name__ == '__main__': calistir('v0', CEK, BIL, sesler)
