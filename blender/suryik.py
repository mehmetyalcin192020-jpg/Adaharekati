# Mandalay Kalesi'nin suru: 8 m tuğla duvar, mazgallar, arkasında toprak dolgu. Üç atışta yıkılır: 0. kare sıva ve mazgal, 120. kare üst yarı, 240. kare gedik ve toprak kayması. Dış yüz +z (oyuncu)
from yikimlib import *
H, T = 6.9, 1.5; k = 9.0; tg = (.80, .47, .37); tp = (.66, .50, .36); F = (2, 120, 240)
for q, z in enumerate((T / 2 - .38, -T / 2 + .38)): duvar('x', z, -k, k, 0, H, [], 9 if q == 0 else 7, 6 if q == 0 else 5, 'tugla', T / 2 - .01, tuple(c * (1 if q == 0 else .82) for c in tg), .16)
for i in range(9): x = -k + 1 + i * 2; parca((x - .62, H + .02, -.3), (x + .62, H + 1.3, .5), 'tugla', tg)
parca((-k, H + .01, .55), (k, H + .015, .56), 'tugla', tg)
PAR.pop()
for i in range(6):  # toprak dolgu: arkadaki rampanın gövdesi
    for j in range(4): x = -k + i * 3; y = j * 1.45; parca((x + .03, y + .02, -T / 2 - 3.2 + j * .55), (x + 2.97, y + 1.43, -T / 2 - .04), 'camur', tuple(c * R(.9, 1.1) for c in tp), dal=lambda p: np.array(noise.noise_vector(Vector(p * 1.3))[:]) * .16)
for p in PAR:
    m = (p['a'] + p['b']) / 2; d = abs(m[0]); g = p['mat'] == 'tugla'; ust = m[1] > H
    if ust and d < 3.4: f, v = 0, (R(-1.5, 1.5), R(2, 5), R(-3, 3))
    elif g and m[2] > 0 and d < 1.6 and 2.6 < m[1] < 4.6: f, v = 0, (R(-1, 1), R(0, 2), R(3, 6))
    elif g and d < 4.4 - (H - m[1]) * .28 and m[1] > 3.2: f, v = 1, (m[0] * .3 + R(-.6, .6), R(0, 2), R(1.8, 4.5) if m[2] > 0 else R(.6, 2.4))
    elif g and d < 2.9: f, v = 2, (np.sign(m[0]) * R(.8, 2.6), R(0, 1.5), R(2.5, 5.5))
    elif ust and d < 5.4: f, v = 1, (R(-1, 1), 1, 2)
    elif not g and d < 3.1: f, v = 2, (np.sign(m[0]) * R(.2, .8), 0, R(1.2, 2.6) * (.4 + m[1] / 5))
    else: p['tut'] = -1; continue
    p['hiz'] = v; p['gec'] = F[f] + (0 if ust else int((H - m[1]) * 1.2)) + (0 if m[2] > 0 else 4) + int(R(0, 3)); p['don_hiz'] = (R(.2, 1.6), R(-.6, .6), R(-.8, .8))
kos('suryik', 380, .85)
