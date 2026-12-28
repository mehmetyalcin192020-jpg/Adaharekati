# Kasserine, Hatab vadisi: topçu ateşiyle kopan kaya yüzü. Kayalar yamaçtan (x<0) yola yuvarlanır ve yığılıp yolun sol üç çeyreğini kapatır; z yol boyu
from yikimlib import *
kr = [(.86, .70, .54), (.78, .62, .47), (.92, .77, .60)]
def kaya(x, y, z, r, k):
    s = R(0, 50); q = np.array((r * R(.8, 1.25), r * R(.7, 1.0), r * R(.8, 1.25))); m = np.array((x, y, z))
    parca(m - q, m + q, 'kaya', kr[k % 3]); a = PAR[-1]
    def sek(p, m=m, q=q, s=s):
        d = (np.array(p) - m) / q; n = np.linalg.norm(d) + 1e-6; u = d / n; b = max(abs(d)); g = b * (.98 + .30 * noise.noise(Vector(u * 1.7 + s)) + .10 * noise.noise(Vector(u * 4.1 + s))); w = u * g + d * .0; return m + w * q * 1.05
    a['sek'] = sek; a['dal'] = lambda p: np.zeros(3); return a
i = 0
for j in range(5):  # yamacın yüzü: beş sıra, geriye yatık
    for t in range(9):
        r = R(.75, 1.35) if j < 3 else R(.6, 1.1); z = -9 + t * 2.25 + R(-.4, .4) + (j % 2) * .9; y = .9 + j * 1.95; x = -7.4 - j * 1.35 + R(-.2, .2); p = kaya(x, y, z, r, i); i += 1
        if j == 0: p['tut'] = int(30 + R(0, 20)); continue
        k = 1 - abs(z) / 13; p['hiz'] = (R(3.2, 6.6) * k + j * .75 * k + 1, R(.2, 1.6), R(-.8, .8)); p['gec'] = 1 + int((4 - j) * 5 + R(0, 6)); p['don_hiz'] = (R(-1, 1), R(-1, 1), -R(1, 3))
for t in range(34): p = kaya(R(-9, -7), R(3.5, 10.4), R(-8, 8), R(.24, .5), t); p['hiz'] = (R(3, 10), R(1, 4), R(-1.5, 1.5)); p['gec'] = 1 + int(R(0, 16)); p['don_hiz'] = (R(-3, 3), R(-3, 3), -R(2, 6))
for j in range(8): sabit((-30, 0, -14), (-9.0 - j * 1.3, 1.2 + j * 1.35, 14))
kos('yamacyik', 200, .75, .05)
