# Kasserine: uçurumun üstündeki tahta köprü. Ortasına konan iki patlayıcı kirişleri keser; iki yarısı aşağı sallanır, tahtalar ve direkler 15 m derine dökülür
# y=0 uçurumun dibi; tabliye y=15, köprü z -17..17 (tank ve oyun olay.js ile yönetilir)
from yikimlib import *
Y = 15; L = 17; ko = (.78, .66, .52)
n = 34; ton = lambda k, a, b: (ko[0] * k, ko[1] * k * a, ko[2] * k * b)  # tahtalar koyu-açık değişir, rengi kaymaz
for i in range(n):  # tabliye kalasları
    z = -L + (i + .5) * 2 * L / n; w = L / n; parca((-1.8 + R(-.05, .05), Y - .09, z - w + .02), (1.8 + R(-.05, .05), Y, z + w - .02), 'tahta', ton(R(.85, 1.1), R(.97, 1.03), R(.97, 1.03)))
for g in (-1, 1):  # boyuna kirişler, korkuluk, direkler
    for i in range(6): a = -L + i * 2 * L / 6; parca((g * 1.35 - .15, Y - .5, a + .03), (g * 1.35 + .15, Y - .1, a + 2 * L / 6 - .03), 'tahta', (.55, .46, .36))
    for i in range(9): z = -L + .2 + i * (2 * L - .4) / 8; parca((g * 1.72 - .06, Y + .01, z - .06), (g * 1.72 + .06, Y + 1.0, z + .06), 'tahta', (.6, .5, .4))
    for i in range(8): z = -L + .2 + i * (2 * L - .4) / 8; parca((g * 1.72 - .04, Y + 1.01, z + .02), (g * 1.72 + .04, Y + 1.1, z + (2 * L - .4) / 8 - .02), 'tahta', (.6, .5, .4))
for z0 in (-5.6, 5.6):  # iki ayak: çapraz bağlı sehpa
    for g in (-1, 1):
        for j in range(4): y = j * 3.6; parca((g * 1.35 - .17, y + .02, z0 - .17), (g * 1.35 + .17, min(Y - .52, y + 3.58), z0 + .17), 'tahta', (.5, .42, .33))
    for j in range(4): y = 1.8 + j * 3.6; parca((-1.8, y, z0 + .19), (1.8, y + .22, z0 + .29), 'tahta', (.55, .46, .36))
sabit((-40, 0, -60), (40, Y - .6, -15.6)); sabit((-40, 0, 15.6), (40, Y - .6, 60))
for p in PAR:
    m = (p['a'] + p['b']) / 2; z = abs(m[2])
    if z > 13.6 and m[1] > 14: p['tut'] = -1 if z > 15.8 else int(26 + R(0, 12)); continue
    if z < 7.4: v = (R(-3, 3), R(3, 8) * (1 - z / 11) if m[1] > 12 else R(-1, 1), np.sign(m[2] or 1) * R(1, 5)); p['hiz'] = v; p['gec'] = 1 + int(z * .5); p['don_hiz'] = (R(-2, 2), R(-1, 1), R(-2, 2))
    else: p['tut'] = int(6 + (z - 7) * 3 + R(0, 4))
kos('kopruyik', 170, .8)
