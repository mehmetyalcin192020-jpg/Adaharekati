# Arnhem: köprü başındaki üç katlı tuğla ev. Top mermileri ön cepheyi (+z, sokak) alttan keser, cephe ve çatı sokağa yıkılır, arka duvar ayakta kalır
from yikimlib import *
W, D, H, T = 9, 8, 7.4, .4; k = W / 2; u = lambda z: 0; kr = (.92, .82, .74); dog = (1.25, 1.2, 1.08)
P1 = [(x, 1.2, 4.6, 6.5) for x in (-2.9, 0, 2.9)]; P0 = [(-2.8, 1.7, .9, 2.9), (2.7, 1.7, .9, 2.9), (0, 1.3, 0, 2.6)]
duvar('x', D / 2 - T / 2, -k, k, 0, H, P0 + P1, 6, 6, 'tugla', T, kr); duvar('x', -D / 2 + T / 2, -k, k, 0, 2.2, [(-2.8, 1.2, 1, 2.2), (2.8, 1.2, 1, 2.2)], 4, 1, 'tugla', T, kr, tut=-1); duvar('x', -D / 2 + T / 2, -k, k, 2.2, H, P1, 4, 3, 'tugla', T, kr)
# yan duvarlar üçgen alınlıkla: mahya x boyunca
al = lambda z: H + 3.1 * (1 - abs(z) / (D / 2))
for g in (-1, 1): duvar('z', g * (k - T / 2), -D / 2 + T, D / 2 - T, 0, H, [(1.6, 1, 4.6, 6.3), (-1.6, 1, 4.6, 6.3)], 3, 4, 'tugla', T, kr); duvar('z', g * (k - T / 2), -D / 2 + T, D / 2 - T, H, H + 2.9, [], 3, 2, 'tugla', T, kr, ust=al)
for y in (3.5, 7.0):  # döşemeler: kirişler üstünde tahta
    for i in range(4): x = -k + T + (W - 2 * T) / 4 * i; parca((x + .02, y, -D / 2 + T + .02), (x + (W - 2 * T) / 4 - .02, y + .12, -.03), 'tahta', (.6, .55, .5)); parca((x + .02, y, .03), (x + (W - 2 * T) / 4 - .02, y + .12, D / 2 - T - .02), 'tahta', (.6, .55, .5))
parca((-.12, .05, -.12), (.12, 3.45, .12), 'tahta', (.5, .45, .4))
eg = math.atan2(3.1, D / 2); L = math.hypot(3.1, D / 2) + .5
for g in (-1, 1):  # kiremit çatı: eğik levhalar
    for i in range(5):
        for j in range(3):
            l = L / 3; m = l * (j + .5) + .12; z = g * (m * math.cos(eg)); y = H + 3.1 - m * math.sin(eg) + .32; x = -k - .25 + (W + .5) / 5 * (i + .5); a = ((W + .5) / 5 / 2 - .01, .08, l / 2 - .01); parca((x - a[0], y - a[1], z - a[2]), (x + a[0], y + a[1], z + a[2]), 'kiremit', (.95, .9, .86), don=('X', g * eg))
parca((-3.2, H + 2.95, -1.7), (-2.4, H + 4.5, -.9), 'tugla', (.8, .7, .64))  # baca
for x, w, a, b in P0[:2] + P1:  # beyaz ahşap pencere kasaları ve taş denizlikler
    z = D / 2 - .16; parca((x - w / 2 + .01, a + .01, D / 2 - .4), (x + w / 2 - .01, a + .13, D / 2 + .08), 'tas', (.95, .93, .88)); parca((x - .04, a + .15, z - .04), (x + .04, b - .01, z + .04), 'tahta', dog); parca((x - w / 2 + .02, (a + b) / 2 - .04, z - .05), (x - .05, (a + b) / 2 + .04, z + .03), 'tahta', dog); parca((x + .05, (a + b) / 2 - .04, z - .05), (x + w / 2 - .02, (a + b) / 2 + .04, z + .03), 'tahta', dog)
parca((-.62, .02, D / 2 - .3), (.62, 2.56, D / 2 - .2), 'tahta', (.32, .42, .36))
sabit((-30, 0, -34), (30, 9, -D / 2 - .5))
for x in (-3, 0, 3): alan('FORCE', (x, .7, D / 2 - 1.6), 2600, 1, 6, use_max_distance=True, distance_max=4.4)
alan('WIND', (0, 5, -9), 300, 2, 40, yon=(0, 0, 1))
kos('evyik', 165)
