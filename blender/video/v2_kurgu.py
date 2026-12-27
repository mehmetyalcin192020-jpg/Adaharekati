from cekim import *
import ses as Z
K = K_ + 'v2_'; _m = {}
def mek(*y):
    if y not in _m: _m[y] = Mekan(*[K + q for q in y])
    return _m[y]
def tek(k, f):
    if k not in _m: _m[k] = f()
    return _m[k]
GR = dict(poz=1.0, doy=.88, kont=1.16, golge=(.022, .014, .006), isik=(1.05, 1.0, .92), vin=.5); PUS = (.78, .60, .42)
def s1(t, u, i):
    M = mek('s1_0', 's1_1'); C = kara(M.K[0][2], M.K[1][2], u); img, zb = M.ver(C, u)
    for x, y, z, g, f in ((-210, 800, 30, 90, 0), (190, 760, 40, 70, 40)): oyna(img, zb, C, 'sutun', i + f, (x, y, z), g, True, .5, isik=(1.2, .85, .55), ort=(.40, .36, .34), al=(.2, .18, .17), a=.6, yum=60)
    img = sis(img, zb, C, .00085, PUS, taban=0, sonum=90, t=t, dalga=.35); r = np.random.default_rng(3)  # kuş sürüsü
    for k in range(9):
        x, y, z = -60 + t * 9 + r.normal() * 14, 330 + r.normal() * 12, 82 + r.normal() * 7; w = 1.1 + .5 * math.sin(t * 9 + k * 1.7); [cizgi(img, zb, C, (x, y, z), (x + sg * 1.5, y, z + w * .7 - .4), .10, (.04, .03, .03), .8, True) for sg in (-1, 1)]
    return renkle(parlama(img, 1.2, .08), kare=i, **GR)
def s2(t, u, i):
    M = mek('s2_0', 's2_1'); C = salla(kara(M.K[0][2], M.K[1][2], u), t, .006, .9); img, zb = M.ver(C, u); B = np.array(tek('b', lambda: json.load(open(K + 'basamak.json')))); img = sis(img, zb, C, .0045, (.66, .52, .38), t=t, dalga=.4)
    for k, (s0, dx) in reversed(list(enumerate(((3.4, .8), (6.4, -.7), (9.6, .6), (13.5, -.5), (18, .4))))):
        q = min(s0 + t * 1.5, 42.9); j = int(q); p = B[j] + (B[j + 1] - B[j]) * (q - j); golge(img, zb, C, (p[0] + dx, p[1], p[2]), (.6, .5), .5); figur(img, zb, C, 'v2_cik', i * .92 + k * 5, (p[0] + dx, p[1] - .1, p[2] - .03), yum=.25, ton=(1.0, .93, .84))
    for x, y, t0, g in ((-14, 40, 20, 9), (15, 44, 70, 8)): oyna(img, zb, C, 'toprak', i - t0, (x, y, y * .36), g, isik=(1.2, .95, .7), ort=(.4, .37, .35), al=(.36, .27, .19), yum=3)
    return renkle(img, kare=i, **GR)
def s3(t, u, i):
    M = mek('s3_0', 's3_1'); C = kara(M.K[0][2], M.K[1][2], u); C.f *= 1.06; img, zb = M.ver(C, u); S = tek('su', lambda: Su(oku(K + 'pano3.exr')[0][..., :3], boy=18, ruzgar=2.0, yuk=.012, yon=.3, renk=(.040, .046, .026), kopuk=0)); S.kur(t); img, zb = S.ciz(img, zb, C)
    for x, y, z, g, f in ((40, 130, 2, 34, 0), (-70, 170, 2, 40, 50)): oyna(img, zb, C, 'sutun', i + f, (x, y, z), g, True, .5, isik=(1.1, .85, .6), ort=(.4, .37, .36), al=(.14, .125, .12), a=.85, yum=20)
    img = sis(img, zb, C, .0020, PUS, t=t, dalga=.3)
    for x, z, t0, g in ((21, 3.5, 22, 12), (-14, 5, 74, 11)):
        q = i - t0
        if 0 <= q < 6: img += math.exp(-q) * np.array([.16, .10, .05], 'f4')
        oyna(img, zb, C, 'patlama' if t0 < 50 else 'toprak', q, (x, 60, z), g, isik=(1.2, .9, .68), ort=(.42, .38, .36), al=(.40, .24, .16), ates=2, yum=4); topak(img, zb, C, q, t0, (x, 60, z), 11, 60, .10, renk=(.09, .04, .025))
    return renkle(img, kare=i, **GR)
def s4(t, u, i):
    M = mek('s4_0', 's4_1'); C = salla(kara(M.K[0][2], M.K[1][2], u), t, .010 + .012 * u, 1.2); img, zb = M.ver(C, u); img = sis(img, zb, C, .0034, PUS, t=t, dalga=.4)
    def tank(y, x, k, a=1): golge(img, zb, C, (x, y, .02), (1.7, 3.0), .6); figur(img, zb, C, 'v2_lee', 0, (x, y, -.03 + .012 * math.sin(t * 17 + k)), yum=.5, don=.004 * math.sin(t * 11 + k), ton=(1.02, .95, .86))
    toz = lambda x, y, g, f, a=.7: oyna(img, zb, C, 'toz', i + f, (x, y, -.2), g, True, .8, isik=(1.05, .82, .60), ort=(.42, .37, .32), al=(.62, .48, .34), a=a, yum=4)
    y = 62 - t * 4.2; toz(-2, y + 9, 15, 20); tank(y, .5, 1); toz(1, y + 3.0, 7, 0, .5)
    y = 34 - t * 4.2; toz(-2.6, y + 8, 11, 33); toz(3.6, y + 7, 11, 8)
    for x, yy, k in ((-4.6, 24, 0), (4.4, 21, 9), (-5.2, 31, 17)): q = yy - t * 1.3; golge(img, zb, C, (x, q, .05), (.7, .5), .5); figur(img, zb, C, 'v2_yuru', i * 1.05 + k, (x, q, .0), yum=.3, ton=(1.02, .94, .85))
    tank(y, .35, 2); [toz(.35 + sg * 1.9, y + .6, 4.6, 14 + 9 * sg, .45) for sg in (-1, 1)]; img = sis(img, zb, C, .0007, PUS); return renkle(img, kare=i, **{**GR, 'kont': 1.2})
CEK = [(0, s1), (5.1, s2), (10.1, s3), (15.1, s4)]
BIL = dict(yer='MANDALAY', tarih='BURMA  •  MART 1945', alt=[(5.7, 9.6, 'Pagodalarla kaplı tepe, basamak basamak alınıyor.'), (15.6, 19.2, 'Sırada sekiz metrelik surları ve hendeğiyle Fort Dufferin var.')])
def sesler():
    k = Z.Kayit(); k.ek(Z.ruzgar(20), 0, .18); k.ek(Z.muzik(20, 43.65, ton=(1, 1.498, 2, 2.245, 2.997), vur=(0, 5.1, 10.1, 15.1)), 0, .40); P = lambda t, g, y, p=0: k.ek(Z.yanki(Z.patlama(1.1, 1, y), 1.6, 1600, .35), t, g, p)
    for f, t in ((523, 1.0), (392, 6.2), (523, 10.6)): n = np.arange(int(4 * Z.SR)) / Z.SR; k.ek(sum(np.sin(2 * np.pi * f * m * n) * np.exp(-n * (1 + m * .6)) / (1 + j) for j, m in enumerate((1, 2.76, 5.4))), t, .05, .3)
    P(2.6, .3, .1, -.4); P(5.95, .5, .45, .2); P(8.0, .45, .4, .4); P(11.05, .85, .8, .2); P(13.2, .7, .6, -.3); k.ek(Z.adim(4.8, 2.3, .15), 5.2, .24)
    for t, n in ((6.8, 8), (8.7, 10), (14.0, 9)): k.ek(Z.yanki(Z.mg(n, 9, .6), 1.4, 2400, .4), t, .24, .2)
    x = Z.tank(5.2); k.ek(x * np.linspace(.35, 1.1, len(x)) ** 1.5, 14.9, .62, .05); k.yaz(f'{WK}/ses/v2.wav')
if __name__ == '__main__': calistir('v2', CEK, BIL, sesler)
