from cekim import *
import ses as Z
K = K_ + 'v3_'; _m = {}
def mek(*y):
    if y not in _m: _m[y] = Mekan(*[K + q for q in y])
    return _m[y]
def tek(k, f):
    if k not in _m: _m[k] = f()
    return _m[k]
GR = dict(poz=.95, doy=.82, kont=1.18, golge=(.010, .016, .020), isik=(1.02, 1.0, .96), vin=.5)
def pervane(img, C, p): pass
def s1(t, u, i):
    M = mek('s1_0'); C0 = M.K[0][2]; C = salla(Kam(C0.m, C0.f), t, .006, 1.1); a = .0175 - .035 * u; R = np.eye(4); R[:2, :2] = [[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]; C = Kam(R @ C.m, C.f * 1.085); img, zb = M.ver(C, 0); img = sis(img, np.where(zb > 9e3, UZ, zb), C, .000045, (.62, .70, .80))
    L = [(-9, 150, 15, 2), (30, 128, 8, 1), (-44, 118, 4, 0), (4, 62, 3.4, 0), (62, 190, 22, 1), (-70, 215, 26, 2), (18, 250, 24, 0)]
    for k, (x, y, z, q) in enumerate(sorted(L, key=lambda e: -e[1])): figur(img, zb, C, f'v3_ucak{q}', 0, (x - 5.5 * (t - 2.5) * (1 + .1 * math.sin(k)), y + .4 * math.sin(t * .8 + k * 2), z - 2.5 + .5 * math.sin(t * .9 + k * 1.7)), don=.02 * math.sin(t * .7 + k), yum=5, ton=(.98, 1, 1.02))
    q = F(9); xx = np.linspace(0, 1, W)[None]; yy = np.linspace(0, 1, H)[:, None]; b = np.clip(orn(q, np.repeat(xx * .5 + t * .16, H, 0).astype('f4'), np.repeat(yy * .4, W, 1).astype('f4')) * 2.2 - 1.25, 0, 1)[..., None] * .5; img = img * (1 - b) + np.array([.80, .82, .85], 'f4') * b  # önden geçen bulut
    return renkle(img, kare=i, **GR)
def s2(t, u, i):
    M = mek('s2_0', 's2_1'); C = salla(kara(M.K[0][2], M.K[1][2], u), t, .005, .8); img, zb = M.ver(C, u); r = np.random.default_rng(12); L = []
    for k in range(64):
        y = r.uniform(26, 270); x = r.uniform(-.75, .75) * y; z0 = r.uniform(.04, .62) * y + 9; L.append((x, y, z0, r.uniform(0, 6.28), r.random()))
    L += [(-7.5, 24, 14.5, 1, .2), (8.5, 32, 20, 2, .7)]
    for k, (x, y, z0, f, q) in enumerate(sorted(L, key=lambda e: -e[1])):
        z = max(z0 - 5.6 * t, .4); yy = y; a = .07 * math.sin(t * 1.4 + f) * (z > .5); figur(img, zb, C, 'v3_par', 0, (x + t * .9, yy, z), don=a, yum=4, ayna=q > .5, ton=(1.06, 1.02, .98) if q > .3 else (.8, .86, .74)) if z > .5 else None
    img = sis(img, zb, C, .0010, (.62, .66, .70), t=t, dalga=.2)
    for x, y, k, v in ((-6, 17, 0, 2.6), (4, 25, 9, 2.4), (10, 34, 15, 2.7), (-14, 38, 5, 2.5)): q = x + t * v; golge(img, zb, C, (q, y, .1), (.7, .5), .5); figur(img, zb, C, 'v3_kos', i * 1.1 + k, (q, y, .25), yum=.5, boy=1.0)
    # ufukta uçaklar
    for k in range(6): figur(img, zb, C, 'v3_ucak1', 0, (-120 + k * 62 - 26 * t, 560 + 20 * (k % 2), 150 + 9 * (k % 3)), yum=5, ton=(.7, .74, .8))
    return renkle(img, kare=i, **GR)
def s3(t, u, i):
    M = mek('s3_0', 's3_1'); C = kara(M.K[0][2], M.K[1][2], u); img, zb = M.ver(C, u); S = tek('su', lambda: Su(oku(K + 'pano3.exr')[0][..., :3], boy=34, ruzgar=3.4, yuk=.045, yon=.2, z=-.2, renk=(.040, .050, .042), kopuk=.15)); S.kur(t); img, zb = S.ciz(img, zb, C)
    for x, y, g, f in ((-98, 176, 46, 0), (-104, 262, 60, 40), (-92, 116, 24, 71)): oyna(img, zb, C, 'sutun', i + f, (x, y, 6), g, True, .5, isik=(.85, .70, .55), ort=(.34, .35, .37), al=(.10, .09, .088), a=.92, yum=18)
    img = sis(img, zb, C, .0017, (.50, .50, .50), t=t, dalga=.45)
    for x, y, z, t0, g in ((-70, 128, 12, 24, 15), (20, 150, 0, 58, 14), (-82, 150, 4, 90, 20)):
        q = i - t0
        if 0 <= q < 5: img += math.exp(-q) * np.array([.12, .08, .045], 'f4')
        oyna(img, zb, C, 'su' if t0 == 58 else 'patlama', q, (x, y, z - .5), g, isik=(.8, .72, .62), ort=(.34, .35, .37), al=(.25, .23, .21) if t0 != 58 else (1, 1, 1), ates=2.4, yum=5)
    return renkle(img, kare=i, **{**GR, 'poz': 1.15, 'doy': .72})
def s4(t, u, i):
    M = mek('s4_0', 's4_1'); A = tek('ates', lambda: Mekan(K + 's4_ates0', K + 's4_ates1')); C = salla(kara(M.K[0][2], M.K[1][2], u), t, .007, 1.0); img, zb = M.ver(C, u); at, _ = A.ver(C, u); n = .85 + .22 * math.sin(t * 11) * math.sin(t * 7.3 + 1) + .12 * math.sin(t * 23); img = img + at * n * .9
    for x, y, z, g, f in ((-17, 47, 9, 26, 0), (18, 84, 8, 34, 50), (-6, 175, 0, 50, 20)): oyna(img, zb, C, 'sutun', i + f, (x, y, z), g, True, .6, isik=(.40, .22, .12), ort=(.10, .11, .14), al=(.16, .14, .13), a=.95, yum=10)
    for x, y, z, g, f in ((3.0, 40, 1.6, 4.2, 0), (-3.8, 58, 1.6, 5.2, 23), (-3.5, 30, .7, 2.4, 41), (-14.5, 45, 6.5, 5.5, 12), (-14.5, 49, 2.5, 3.5, 55)): oyna(img, zb, C, 'ates', i + f, (x, y, z), g, True, 1, ates=2.6, isik=(.3, .18, .1), ort=(.08, .09, .11), yum=2)
    img = sis(img, zb, C, .0052, (.105, .100, .110), t=t, dalga=.5); r = np.random.default_rng(3)
    for k in range(5):  # izli mermiler, iki yönlü
        for h in range(3):
            q = (i - (8 + k * 25) - h * 3) / 24
            if 0 <= q < .55: yo = 1 if k % 2 else -1; a = np.array([1.2 + .4 * k, 4, 1.2]) if yo > 0 else np.array([-2 + k, 130, 3.0]); b = a + yo * np.array([.03 * (k - 2), 1, .006]) * 230 * q; cizgi(img, zb, C, b, b + yo * np.array([0, 5.5, 0]), .035, (5, 2.6, .9) if yo > 0 else (1.6, 4, 1.6), 1)
    for k0, x, z in ((8, -1.42, .95), (15, -1.42, .95), (58, -1.42, .95), (83, .42, .95), (90, .42, .95)):
        q = i - k0
        if 0 <= q < 3: cizgi(img, zb, C, (x, 2.3, z), (x, 2.75, z + .02), .06, (8, 5, 2), 1.4 * math.exp(-q)); img += math.exp(-q * 1.2) * np.array([.05, .034, .018], 'f4') * np.exp(-zb / 5)[..., None]
    r = np.random.default_rng(8); P = r.random((140, 3)) * [26, 60, 14]
    for k, p in enumerate(P): q = np.array([-13 + (p[0] + 1.4 * t + .5 * math.sin(t * 2 + k)) % 26, 6 + p[1], (p[2] + t * 1.9) % 14]); cizgi(img, zb, C, q, q + [.02, 0, .05], .012, (4, 1.6, .45), .8)
    return renkle(parlama(img, .9, .14), kare=i, **{**GR, 'poz': 1.55, 'doy': .85})
CEK = [(0, s1), (4.9, s2), (10.2, s3), (15.0, s4)]
BIL = dict(yer='ARNHEM', tarih='HOLLANDA  •  17-20 EYLÜL 1944', alt=[(5.5, 9.7, 'Binlerce paraşütçü, köprüden kilometrelerce uzağa iniyor.'), (15.4, 19.2, 'Kuzey ucundaki küçük birlik dört gün dayanıyor.')])
def sesler():
    k = Z.Kayit(); x = Z.ucak(10.8); k.ek(x * np.interp(np.arange(len(x)) / Z.SR, [0, .5, 4.8, 5.2, 10, 10.8], [.6, 1, 1, .42, .25, 0]), 0, .55); k.ek(Z.ruzgar(20), 0, .16); k.ek(Z.muzik(20, 41.2, vur=(0, 4.9, 10.2, 15)), 0, .36); P = lambda t, g, y, p=0: k.ek(Z.yanki(Z.patlama(1.1, 1, y), 1.7, 1500, .35), t, g, p)
    P(11.2, .6, .4, -.4); P(12.6, .5, .4, .2); P(13.95, .6, .45, -.3); P(17.4, .4, .2, .4)
    for t, n, p, g in ((15.35, 7, -.1, .5), (16.4, 9, .3, .22), (17.4, 6, -.1, .4), (18.45, 8, .15, .5)): k.ek(Z.yanki(Z.mg(n, 9, .15 if g > .3 else .7), 1.3, 2800, .35), t, g, p)
    k.ek(Z.ates(5), 15, .28); k.yaz(f'{WK}/ses/v3.wav')
if __name__ == '__main__': calistir('v3', CEK, BIL, sesler)
