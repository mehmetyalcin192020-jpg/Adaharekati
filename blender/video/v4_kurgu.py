from ortak import *
K = K_ + 'v4_'; mek = mekci(K); GR = dict(poz=2.3, doy=.72, kont=1.16, golge=(.006, .012, .022), isik=(.98, 1.0, 1.04), vin=.6); AY = (.75, .86, 1.0); GECE = (.0065, .0095, .0150)
def deniz(ad, z=1.6, **k): return tek(('su', ad), lambda: Su(np.minimum(oku(K + ad + '.exr')[0][..., :3], 6) * z + np.array(GECE, 'f4') * .5, **{**dict(boy=46, ruzgar=4.2, yuk=.09, yon=1.2, renk=(.004, .007, .010), kopuk=.35), **k}))
def isinla(img, zb, C, L, t, g=1):
    for p, a, e, ha, hf, k in L:
        a = a + ha * math.sin(t * hf + k); v = (math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)); img = huzme(img, zb, C, p, v, AY, g * .030, 1.3, 2500, t + k, 700); P = C.izd(p)
        if P[2] > 1: cizgi(img, zb, C, np.array(p) - [.5, 0, 0], np.array(p) + [.5, 0, 0], .9, (7, 8, 9), 1)
    return img
def s1(t, u, i):
    M = mek('s1_0', 's1_1'); C = salla(kara(M.K[0][2], M.K[1][2], u), t, .005, .7); C.m[2, 3] += .15 * math.sin(t * 1.3); img, zb = M.ver(C, u); S = deniz('pano1'); S.kur(t); img, zb = S.ciz(img, zb, C); img = sis(img, zb, C, .0010, (.010, .014, .021), t=t, dalga=.4); ac = np.clip((t - 1.7) / .15, 0, 1); ac2 = np.clip((t - 2.6) / .15, 0, 1); ac3 = np.clip((t - 3.4) / .15, 0, 1)
    y = -160 + t * 6.5; figur(img, zb, C, 'v4_gemi_a', 0, (-2, y + 0, -2.2), yum=2, ton=np.array([.5, .62, .85]) * (.16 + .55 * ac3)); kart(img, zb, C, (-2, y - 48, -.2), 13, kop(i) * np.array([.05, .06, .08, .5]), yum=1)
    for x, d, f in ((-24, 20, 0), (22, -8, 2), (-40, -40, 4), (38, -52, 1)): z = .15 * math.sin(t * 1.8 + f); figur(img, zb, C, 'v4_bot', 0, (x, y + d, z - .7), yum=1, don=.03 * math.sin(t * 1.4 + f), ton=np.array([.5, .62, .85]) * (.22 + .4 * ac3)); kart(img, zb, C, (x, y + d - 12, -.2), 7, kop(i + 9) * np.array([.07, .08, .10, .5]), yum=1)
    img = isinla(img, zb, C, [q for q, a in ((((-150, 262, 18), 2.55, .05, .16, .9, 0), ac), (((150, 262, 16), -2.65, .045, .13, .8, 2), ac2), (((-300, 300, 24), 2.4, .30, .3, .5, 1), ac), (((330, 300, 22), -2.2, .5, .3, .4, 3), ac2), (((60, 300, 26), 3.25, .03, .05, .7, 0), ac3)) if a > 0], t); return renkle(img, kare=i, **GR)
def kop(i):
    def f(): n = F(12)[(i % 48) * 5:(i % 48) * 5 + 90, 40:360]; y, x = np.mgrid[0:1:90j, -1:1:320j]; a = np.clip((n * 2.1 - .72) * 1.7, 0, 1) * np.exp(-((x / .62) ** 4)) * np.exp(-((y - .55) / .26) ** 2); return np.dstack([a] * 4).astype('f4')
    return tek(('kop', i % 48), f)
def ates_et(img, zb, C, i, L, r=.05):
    for k0, n, a, b, renk in L:
        for h in range(n):
            q = (i - k0 - h * 2.6) / 24; izli(img, zb, C, np.array(a), np.array(b) + [math.sin(h * 1.7) * 3, 0, math.cos(h * 2.3) * 1.6], q, 260, renk, r)
    return img
KIR, YES = (6, 1.5, .5), (1.2, 4.2, 1.6)
def s2(t, u, i):
    M = mek('s2_0', 's2_1'); C = salla(kara(M.K[0][2], M.K[1][2], u), t, .009, 1.0); C.m[2, 3] += .12 * math.sin(t * 1.5); img, zb = M.ver(C, u); S = deniz('pano2'); S.kur(t); img, zb = S.ciz(img, zb, C, 0, lambda X, Y, d: .8 * np.exp(-((np.abs(X) - 5.2 - .08 * (30 - Y)) / 1.6) ** 2) * ((Y < 40) & (Y > -70)))
    img = isinla(img, zb, C, [((-150, 190, 12), math.atan2(150, -184) + 0, -.030, .02, .8, 0), ((170, 200, 12), math.atan2(-170, -210), -.02, .03, .9, 2), ((-260, 230, 20), 2.2, .35, .3, .5, 1)], t, .9)
    ates_et(img, zb, C, i, ((6, 10, (-150, 190, 9), (-3, 12, 6), YES), (30, 9, (170, 200, 9), (3, 8, 7), YES), (14, 8, (2, 13, 7), (-140, 190, 12), KIR), (52, 10, (-2, -12, 7), (160, 200, 12), KIR), (70, 12, (-150, 190, 9), (-3, 20, 7), YES), (88, 10, (2, 6, 7), (-150, 190, 10), KIR)))
    for k0, p in ((18, (-4.4, 8, 4)), (47, (-4, 18, 6)), (64, (4, -4, 5)), (90, (-4, 2, 5))): q = i - k0; img = flas(img, zb, C, p, q, guc=.10, r=170); topak(img, zb, C, q, k0, p, 8, 50, .02, parla=(5, 2.2, .6)); oyna(img, zb, C, 'patlama', q, (p[0], p[1], p[2] - 1), 4, isik=(.12, .13, .15), ort=(.03, .035, .045), al=(.5, .5, .5), ates=2, yum=2)
    img = sis(img, zb, C, .0016, (.012, .016, .023), t=t, dalga=.5); return renkle(img, kare=i, **{**GR, 'poz': 1.8})
def s3(t, u, i):
    M = mek('s3_0', 's3_1'); C = salla(kara(M.K[0][2], M.K[1][2], u ** 1.2), t, .010, 1.2); C.m[2, 3] += .14 * math.sin(t * 1.7); img, zb = M.ver(C, u ** 1.2); S = deniz('pano3', boy=34); S.kur(t); y1 = 48.; dal = lambda X, Y: .9 * np.exp(-((np.abs(X) - .4 - .20 * np.clip(y1 - Y, 0, 60)) / 1.0) ** 2) * np.clip((y1 + 2 - Y) / 4, 0, 1) * np.exp(-np.clip(y1 - Y, 0, 99) / 18)
    img, zb = S.ciz(img, zb, C, dal, lambda X, Y, d: 1.3 * np.exp(-((np.abs(X) - .6 - .20 * np.clip(y1 - Y, 0, 60)) / 1.4) ** 2) * (Y < y1 + 1.5) * np.exp(-np.clip(y1 - Y, 0, 99) / 26))
    for sg in (-1, 1): kart(img, zb, C, (sg * 2.3, y1 - 1.5, -.2), 6.5, isikla(fx('serpinti')[8 + (i + 9 * (sg > 0)) % 18], (.22, .25, .29), (.05, .06, .08), (1, 1, 1)), a=.7, yum=1.5)
    img = isinla(img, zb, C, [((-90, 150, 9), 2.0, .02, .05, .9, 0), ((-60, -170, 14), .30, .02, .10, .8, 0), ((75, -180, 14), -.35, .04, .12, .7, 2)], t, .8)
    ates_et(img, zb, C, i, ((4, 12, (-60, -160, 12), (-1, 60, 5), YES), (26, 12, (70, -170, 12), (6, 90, 6), YES), (40, 10, (2, 22, 8), (90, 130, 9), KIR), (62, 14, (-60, -160, 12), (3, 80, 4), YES), (84, 10, (-2, 14, 8), (-60, 130, 8), KIR)))
    for k0, p in ((34, (-1.6, 40, 5)), (72, (1.8, 30, 6)), (96, (-1.5, 24, 8))): q = i - k0; img = flas(img, zb, C, p, q, guc=.16, r=220); topak(img, zb, C, q, k0, p, 9, 70, .02, parla=(5, 2.2, .6)); oyna(img, zb, C, 'patlama', q, (p[0], p[1], p[2] - 1), 4.6, isik=(.12, .13, .15), ort=(.03, .035, .045), al=(.5, .5, .5), ates=2, yum=2)
    img = sis(img, zb, C, .0020, (.012, .016, .023), t=t, dalga=.5); return renkle(img, kare=i, **{**GR, 'poz': 1.9})
def s4(t, u, i):
    """gemi 0,75 sn boyunca yaklaşır, kapıya çarpar"""
    M = mek('s4_0', 's4_1'); V = 18; q = i - V; sar = .075 * math.exp(-q / 10) * math.sin(q * 1.35) if q >= 0 else 0; C = salla(kara(M.K[0][2], M.K[1][2], u), t, .006, 1.0); C.m[2, 3] += sar; C.m[0, 3] += sar * .6; img, zb = M.ver(C, u); li, _ = tek('s4i', lambda: oku(K + 's4_isik.exr')); e = (math.exp(-q * .20) + .16 * math.exp(-q / 40) * (.8 + .3 * math.sin(i * 1.3))) if q >= 0 else 0
    A = M.K[0][2]; img = img + li[..., :3] * e * 1.3; S = deniz('pano4', boy=30); S.kur(t); img, zb = S.ciz(img, zb, C, 0, lambda X, Y, d: 1.2 * np.exp(-((np.abs(X - 3) - 4.5) / 2.2) ** 2) * (Y < 258) + (q > 0) * .8 * np.exp(-((Y - 256) / 5) ** 2))
    P = np.array([3, 257, 5.2])
    if q >= 0:
        img = flas(img, zb, C, P, q, guc=.7, r=420, dus=.28)
        for p, g, d in ((P, 13, 0), (P + [-3, -2, -2], 10, 3), (P + [2, -5, 3], 9, 8)): oyna(img, zb, C, 'patlama', q - d, p, g, hiz=.8, isik=(.55 * e + .15, .33 * e + .14, .2 * e + .14), ort=(.035, .04, .05), al=(.42, .40, .38), ates=2.6, yum=3)
        for k in range(4): topak(img, zb, C, q - k * 2, 40 + k, P + [0, 0, k * .7 - 1], 15 - k * 2, 130, .028, parla=(8, 3.6, .9))
        oyna(img, zb, C, 'su', q, (-1.5, 254, -1.5), 17, isik=(.13 + .42 * e, .14 + .26 * e, .16 + .13 * e), ort=(.03, .036, .048), al=(1, 1, 1), yum=3); oyna(img, zb, C, 'sutun', q, (P[0], P[1] + 2, 6), 24, False, .9, isik=(.14 + .4 * e, .13 + .22 * e, .14 + .1 * e), ort=(.03, .035, .045), al=(.4, .4, .4), a=min(1, q / 30), yum=4)
    img = isinla(img, zb, C, [((-140, 262, 14), 1.75, -.03, .02, .8, 0), ((150, 262, 14), -1.82, -.03, .02, .7, 1)], t, .7); ates_et(img, zb, C, i, ((4, 8, (-60, 264, 8), (3, 215, 6), YES), (40, 12, (2, 220, 7), (-70, 268, 9), KIR), (66, 12, (70, 270, 9), (4, 220, 7), YES))); img = sis(img, zb, C, .0030, (.012 + .03 * e, .016 + .02 * e, .023 + .01 * e), t=t, dalga=.5); return renkle(parlama(img, 1, .14), kare=i, **{**GR, 'poz': 1.9, 'doy': .85})
CEK = [(0, s1), (5.0, s2), (10.0, s3), (14.6, s4)]
BIL = dict(yer='SAINT-NAZAIRE', tarih='FRANSA  •  28 MART 1942, 01.34', alt=[(5.6, 9.6, 'HMS Campbeltown, projektörlerin altında tam yol ilerliyor.'), (15.9, 19.3, 'Hedef: Normandie havuzunun çelik kapısı.')])
def sesler():
    k = Z.Kayit(); k.ek(Z.deniz(20), 0, .22); k.ek(zaman(Z.motor(15.6, 25, 7, 520, .5), ((0, .5), (5, .8), (14.6, 1.2), (15.3, 1), (15.6, 0))), 0, .34); k.ek(Z.muzik(20, 36.7, vur=(0, 5, 10, 14.6)), 0, .42); k.ek(zaman(Z.siren(18), ((0, 0), (1.5, 1), (12, 1), (18, .4))), 2, .10, -.4); P = P_(k)
    for t, n, g, p in ((5.3, 9, .34, -.5), (6.3, 9, .30, .5), (7.2, 10, .40, 0), (8.0, 10, .30, -.4), (8.8, 9, .38, .1), (10.2, 12, .32, -.4), (11.1, 12, .30, .4), (11.8, 9, .42, 0), (12.6, 14, .34, -.3), (16.8, 12, .30, -.3), (17.8, 10, .28, .4)): k.ek(Z.yanki(Z.mg(n, 9.2, .35), 1.5, 2400, .4), t, g, p)
    for t in (5.75, 6.95, 7.65, 8.75, 11.4, 13.0, 14.0): P(t, .42, .5, .1)
    k.ek(Z.yanki(Z.patlama(2.2, 1.6, 1), 2.6, 1300, .45), 15.33, 1.15); n = np.arange(int(2.6 * Z.SR)) / Z.SR; g = Z.suz(Z.bey(len(n)), 140, 900) * np.exp(-n * 1.7) * (.6 + .4 * np.sin(n * 61) * np.sin(n * 17)); k.ek(Z.yanki(Z.n1(g) + .4 * sum(np.sin(2 * np.pi * f * n) * np.exp(-n * 2.6) for f in (97, 163, 241)) / 3, 2.2, 1800, .4), 15.36, .6); k.yaz(f'{WK}/ses/v4.wav')
if __name__ == '__main__': calistir('v4', CEK, BIL, sesler)
