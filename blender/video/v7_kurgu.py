from ortak import *
K = K_ + 'v7_'; mek = mekci(K); GR = dict(poz=.86, doy=.62, kont=1.30, golge=(.010, .016, .026), isik=(.96, 1.0, 1.05), vin=.55); PUS = (.56, .61, .67)
def kar(k='kar', n=900, h=(-1.1, .5, -1.25), r=.0045, a=.85, renk=(.80, .84, .90)): return tek(k, lambda: Yagis(n, (16, 22, 9), h, .010, r, renk, a, savrul=.35, tohum=6))
def sars(img, zb, C, q, L):
    """top atışıyla dallardan dökülen kar"""
    for k, (x, y, z) in enumerate(L):
        r = np.random.default_rng(k + 50)
        for j in range(6): e = q - j * 2; oyna(img, zb, C, 'toz', e * .8, (x + r.normal() * .8, y, z - e * .045 - j * .55), 4.6, False, 1, isik=(.80, .85, .92), ort=(.36, .40, .46), al=(.85, .88, .94), a=.15, yum=9)
def s1(t, u, i):
    M = mek('s1_0', 's1_1'); C = salla(kara(M.K[0][2], M.K[1][2], u), t, .005, .7); img, zb = M.ver(C, u); img = sis(img, zb, C, .021, PUS, t=t, dalga=.55, ruz=(1.2, .3)); q = i - 66; img = flas(img, zb, C, (6, 90, 5), q, renk=(1, .72, .45), guc=.16, r=420, z0=25)
    if q >= 4: sars(img, zb, C, q - 4, ((-5, 14, 7), (4.5, 17, 6.5), (-8, 24, 8), (8, 26, 8)))
    kar().ciz(img, zb, C, t); return renkle(img, kare=i, **GR)
def nefes(img, zb, C, i, p, k0):
    q = (i - k0) % 62
    if i >= k0 and q < 34: oyna(img, zb, C, 'toz', 4 + q * .7, (p[0] + .10 * q / 24, p[1] + .25 * q / 24, p[2] - .16 + .10 * q / 24), .45 + .016 * q, isik=(.55, .6, .66), ort=(.36, .4, .45), al=(.9, .93, .98), a=.34 * math.sin(math.pi * min(q / 34, 1)), yum=.6)
def s2(t, u, i):
    M = mek('s2_0', 's2_1'); q = i - 54; C = salla(kara(M.K[0][2], M.K[1][2], u), t, .006, .9); C.m[2, 3] += .016 * math.exp(-q / 9) * math.sin(q * 1.5) if q > 0 else 0; img, zb = M.ver(C, u); img = sis(img, zb, C, .024, PUS, t=t, dalga=.5, ruz=(1.2, .3))
    for p, k in (((-.95, 3.95, .62), 6), ((1.25, 4.05, .62), 27), ((.3, 3.0, .75), 44)): nefes(img, zb, C, i, p, k)
    if q >= 0: img = flas(img, zb, C, (5, 60, 4), q, renk=(1, .72, .45), guc=.20, r=460, z0=18); sars(img, zb, C, q - 3, ((-3.5, 9, 4.5), (3.5, 11, 5), (.5, 14, 5.5))); topak(img, zb, C, q - 5, 7, (.5, 7, .4), 4, 60, .018, renk=(.6, .64, .7))
    kar('kar2', 1000).ciz(img, zb, C, t); return renkle(img, kare=i, **GR)
def yol(y): S = np.array(tek('yol', lambda: json.load(open(K + 'yol.json')))); return float(np.interp(y, S[:, 1], S[:, 0])), float(np.interp(y, S[:, 1], S[:, 2]))
def s3(t, u, i):
    M = mek('s3_0', 's3_1'); C = salla(kara(M.K[0][2], M.K[1][2], u), t, .005 + .012 * u, 1.0); C.f *= 1.04; img, zb = M.ver(C, u); Y = 40 - t * 4.6; sg = lambda y: math.exp(-.036 * max(y - C.p[1], 0))
    x, z = yol(Y); golge(img, zb, C, (x, Y, z), (1.7, 2.8), .5); figur(img, zb, C, 'v7_pz', 0, (x, Y, z - .1 + .015 * math.sin(i * .8)), yum=.6, don=.006 * math.sin(i * .5), ton=(.34, .35, .38))
    for sd in (-1, 1): oyna(img, zb, C, 'toz', i + 20 * sd + 20, (x + sd * 1.6, Y + 1.0, z - .3), 3.6, True, 1, isik=(.75, .8, .86), ort=(.36, .4, .45), al=(.85, .88, .94), a=.22, yum=3)
    for dx, dy, k in ((-3.1, 2.0, 0), (3.3, 3.2, 13), (-3.6, 6.5, 21), (3.0, 8, 7)): y = Y + dy; X, Z_ = yol(y); figur(img, zb, C, 'v7_alm', i * 1.05 + k, (X + dx, y, Z_ + .30), yum=.4)
    D = max(Y - C.p[1], 1); img = sis(img, zb, C, .029, tuple(.80 * c for c in PUS), t=t, dalga=.5, ruz=(1.2, .3)); far = max(0, 1 - D / 40)
    for sx in (-1.45, .32):  # kısılmış farlar
        P = np.array([x + sx, Y - 2.75, z + 1.05]); g = math.exp(-.030 * D) * 1.2; cizgi(img, zb, C, P, P + [.05, 0, 0], .055, (7, 6.2, 4.6), g); p = C.izd(P); yy, xx = np.mgrid[0:H:4, 0:W:4]; h = np.exp(-(((xx - p[0]) ** 2 + (yy - p[1]) ** 2) / (30 + 1500 / D) ** 2 / O ** 2) * .5) * .11 + np.exp(-(((xx - p[0]) ** 2 + (yy - p[1]) ** 2) / (90 + 4000 / D) ** 2 / O ** 2) * .5) * .035; img += cv2.resize(h.astype('f4'), (W, H))[..., None] * np.array([1, .88, .66], 'f4')
    kar('kar3', 900).ciz(img, zb, C, t); return renkle(img, kare=i, **GR)
def s4(t, u, i):
    M = mek('s4_0', 's4_1'); C = salla(kara(M.K[0][2], M.K[1][2], u), t, .005, .7); img, zb = M.ver(C, u); S = np.array(tek('iz', lambda: json.load(open(K + 'iz.json')))); L = [(9 + k * 5.4 + (k % 2) * .8, (-.55 if k % 2 else .55), k * 7) for k in range(6)]
    for y0, dx, k in sorted(L, reverse=True):
        y = y0 + t * 1.15; x = float(np.interp(y, S[:, 1], S[:, 0])) + dx; z = float(np.interp(y, S[:, 1], S[:, 2])); tn = math.exp(-.018 * (y + 5)); golge(img, zb, C, (x, y, z), (.6, .5), .3); figur(img, zb, C, 'v7_dev', i * 1.02 + k, (x, y, z + .02), yum=.4)
    img = sis(img, zb, C, .019, PUS, t=t, dalga=.6, ruz=(1.2, .3)); q = i - 40; img = flas(img, zb, C, (-6, 120, 6), q, renk=(1, .72, .45), guc=.14, r=520, z0=30); q = i - 78; img = flas(img, zb, C, (12, 120, 6), q, renk=(1, .72, .45), guc=.17, r=520, z0=30); kar('kar4', 1100).ciz(img, zb, C, t); return renkle(img, kare=i, **GR)
CEK = [(0, s1), (5.0, s2), (10.0, s3), (15.2, s4)]
BIL = dict(yer='ARDENLER', tarih='BELÇİKA  •  ARALIK 1944', alt=[(5.6, 9.5, 'Sis ve alçak bulut, uçakları yere bağlıyor.'), (10.6, 14.6, 'Ormanın içinden önce palet sesleri geliyor.')])
def sesler():
    k = Z.Kayit(); k.ek(Z.ruzgar(20, 1, 520), 0, .34); k.ek(Z.muzik(20, 36.7, ton=(1, 1.498, 2, 2.378, 2.828), vur=(0, 5, 10, 15.2)), 0, .34); x = Z.tank(15.5, 26); k.ek(zaman(x, ((0, 0), (1.5, .05), (5, .12), (9.8, .26), (10.2, .5), (14.8, 1.3), (15.2, .5), (15.5, 0))), 0, .72); P = P_(k, 1.2, 2.4, 900)
    for t, g, y, p in ((2.75, .55, .15, .2), (3.6, .3, .05, -.4), (7.25, .75, .4, .2), (8.9, .3, .05, -.3), (16.9, .5, .12, -.3), (18.45, .6, .15, .4)): P(t, g, y, p)
    k.ek(Z.adim(4.6, 1.9, .35), 15.3, .24); k.yaz(f'{WK}/ses/v7.wav')
if __name__ == '__main__': calistir('v7', CEK, BIL, sesler)
