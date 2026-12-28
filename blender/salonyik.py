# Kızıl Ekim: fabrika salonunun orta gözü (20 m). Makaslar kopar, tepe camlı oluklu çatı ve köprülü vinç yere iner; vincin sağ ucu ocakların üstünde asılı kalır.
# x: enine (-9,3..9,3), z: salon boyunca. Sağdaki ocak sırası (x 4,7..6,2) ve arkasındaki dar geçit oyunda durağandır. İlk 11 parça vinç: oyunda çöküşten önce rayda yürür
from yikimlib import *
K0, HS, RI, L = 9.3, 7.6, 2.1, 20; sar = (.92, .72, .28); pas = (.72, .62, .54); ZV = -4; yy = lambda x: HS + RI * (1 - abs(x) / K0)
VT = 34
for g in (-1, 1): parca((-8.7, 5.72, ZV + g * .95 - .16), (8.7, 6.42, ZV + g * .95 + .16), 'sac', sar, tut=VT)       # ana kirişler
for g in (-1, 1): parca((g * 8.72 - .14, 5.6, ZV - 1.5), (g * 8.72 + .14, 6.05, ZV + 1.5), 'sac', (.5, .42, .3), tut=VT)       # tekerlek kirişleri
parca((-1.5, 6.44, ZV - 1.2), (.5, 7.1, ZV + 1.2), 'sac', (.45, .47, .44), tut=VT)                                          # araba
for x in (-1.15, .15): parca((x - .03, 2.44, ZV - .03), (x + .03, 5.7, ZV + .03), 'pas', (.4, .38, .36), tut=VT)                  # halatlar
parca((-1.7, .35, ZV - .55), (.7, 2.3, ZV + .55), 'pas', (.62, .5, .42), dal=lambda p: np.zeros(3), tut=VT)                    # dökme demir kalıp
parca((-1.5, 2.31, ZV - .1), (.5, 2.43, ZV + .1), 'sac', (.4, .38, .34), tut=VT)
for g in (-1, 1): parca((g * 1.1 - .5 - .09, .16, ZV - .5), (g * 1.1 - .5 + .09, .34, ZV + .5), 'pas', (.5, .42, .36), tut=VT)
assert len(PAR) == 11
zs = lambda z: abs(z + 1) * 1.7
for i in range(5):  # çatı makasları
    z = -L / 2 + 2 + i * 4; f = 12 + int(zs(z)); q = i % 2 * .7
    for a, b in ((-9.1, -3.4 + q), (-3.4 + q, 2.4 + q), (2.4 + q, 5.2)): parca((a + .01, HS - .3, z - .1), (b - .01, HS - .04, z + .1), 'pas', pas, tut=f + int(R(0, 6)))
    parca((5.22, HS - .3, z - .1), (9.1, HS - .04, z + .1), 'pas', pas, tut=-1)
    for a, b, d in ((-9.1, -4.6, 0), (-4.6, -.06, 0), (.06, 5.2, 0), (5.22, 9.1, -1)):
        m = (a + b) / 2; e = math.atan2(yy(b) - yy(a), b - a); l = math.hypot(b - a, yy(b) - yy(a)) / 2; parca((m - l, yy(m) - .09, z - .08), (m + l, yy(m) + .07, z + .08), 'pas', pas, don=('Z', e), tut=d or f + int(R(0, 5)))
    for x in (-4.6, 0, 3): parca((x - .05, HS, z - .05), (x + .05, yy(x) - .12, z + .05), 'pas', pas, tut=f)
X = [-9.75, -7.2, -4.8, -2.4, 0, 2.6, 5.25, 9.75]
for i in range(7):  # oluklu saç levhalar; mahyanın iki yanı camlı
    a, b = X[i], X[i + 1]; m = (a + b) / 2; e = math.atan2(yy(b) - yy(a), b - a); l = math.hypot(b - a, yy(b) - yy(a)) / 2 - .01
    for j in range(5):
        z0 = -L / 2 + j * 4; f = 8 + int(zs(z0 + 2) + abs(m) * .7 + R(0, 8)); parca((m - l, yy(m) + .1, z0 + .01), (m + l, yy(m) + .15, z0 + 3.99), 'oluklu', (.74, .72, .7), don=('Z', e), tut=-1 if i == 6 else f)
for j in range(5):  # sol vinç rayı ve duvarın üst kuşağı içeri düşer
    z0 = -L / 2 + j * 4; parca((-9.0, 5.1, z0 + .01), (-8.5, 5.55, z0 + 3.99), 'pas', pas, tut=30 + int(R(0, 4)))
i0 = len(PAR); duvar('z', -K0, -L / 2 + .02, L / 2 - .02, 5.0, HS - .06, [], 9, 2, 'ftugla', .36, (.9, .84, .8), .14)
for p in PAR[i0:]: p['tut'] = 26 + int(zs(p['a'][2])); p['hiz_'] = 1
sabit((4.7, 0, -L), (6.2, 3.45, L)); sabit((-K0 - .5, 0, -L), (-K0 + .18, 4.95, L)); sabit((8.5, 5.0, -L), (9.6, 5.55, L))
alan('WIND', (-14, 5, 0), 170, 26, 44, yon=(1, -.1, 0))
kos('salonyik', 190, .85)
