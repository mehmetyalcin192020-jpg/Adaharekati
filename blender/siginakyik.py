# Omaha: vadinin ağzındaki beton mevzi ve yolu kesen duvar. Donanma mermileri damı patlatır, ön duvar yola (+z) devrilir
from yikimlib import *
W, D, H = 10, 7.5, 3.2; k = W / 2; br = (.86, .84, .78)
duvar('x', D / 2 - .5, -k, k, 0, H, [(0, 3.4, 1.0, 1.9)], 8, 4, 'beton', 1.0, br, .2); duvar('x', -D / 2 + .5, -k, k, 0, H, [(2.6, 1.2, 0, 2.1)], 4, 2, 'beton', 1.0, br, .2, tut=-1)
for g in (-1, 1): duvar('z', g * (k - .5), -D / 2 + 1, D / 2 - 1, 0, H, [], 3, 3, 'beton', 1.0, br, .2)
X, Z = hucre(-k - .3, k + .3, 6), hucre(-D / 2 - .3, D / 2 + .3, 4)
def dal(p): q = noise.noise_vector(Vector(p * .9)) * .3; f = min(1, max(0, min(k + .3 - abs(p[0]), D / 2 + .3 - abs(p[2])) / .5)); return np.array([q.x * f, 0, q.z * f])
for i in range(6):
    for j in range(4): parca((X[i], H + .02, Z[j]), (X[i + 1], H + 1.0, Z[j + 1]), 'beton', (.9, .88, .82), dal=dal, ic=1)
for i in range(7):  # mazgalın önündeki basamaklı saçak
    x = -2.4 + i * .7; parca((x, H - .5, D / 2 + .02), (x + .68, H - .1, D / 2 + .5), 'beton', br)
for i in range(16):  # damın üstündeki kum torbaları
    x = -k + .3 + (i % 8) * 1.2; parca((x, H + 1.03 + (i // 8) * .3, D / 2 - .7), (x + 1.1, H + 1.31 + (i // 8) * .3, D / 2 - .1), 'cuval' if 0 else 'tas', (.7, .62, .46))
for x in (-3, -1, 1, 3): parca((x - .06, .1, -.6), (x + .06, H - .1, -.48), 'pas', (.7, .6, .55))
for p in PAR:  # içeride patlayan cephane: dam havaya kalkar, ön duvar yola savrulur, yanlar açılır
    if p['tut'] < 0: continue
    m = (p['a'] + p['b']) / 2; y = m[1]
    if y > H: v = (m[0] * .5 + R(-.6, .6), R(4.5, 7.5) - abs(m[0]) * .45, m[2] * .7 + 1.6); g = 3
    elif m[2] > D / 2 - 1.1: v = (m[0] * .55, .8 + y * .7, R(4, 7) + y * .5); g = 1
    elif abs(m[0]) > k - 1.1: v = (np.sign(m[0]) * R(2.2, 4), .6, R(0, 1.5)); g = 2
    else: v = (R(-2, 2), 3, 3); g = 2
    p['hiz'] = v; p['gec'] = g; p['don_hiz'] = (R(.4, 2.4), R(-.8, .8), R(-1.2, 1.2))
kos('siginakyik', 150)
