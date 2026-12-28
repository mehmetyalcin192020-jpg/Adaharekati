# Anzio: podere, düz ovadaki iki katlı taş çiftlik evi. Topçu mermileri sağ köşeden başlar; çatı içeri göçer, duvarlar sırayla dışarı açılır, sol arka köşe ve baca ayakta kalır
from yikimlib import *
W, D, H, T = 10.4, 8, 5.9, .45; k = W / 2; mv = (.80, .88, .93); taş = (.9, .86, .78); ye = (.38, .5, .4)
P1 = [(x, 1.0, 3.9, 5.2) for x in (-3.4, 0, 3.4)]; P0 = [(-3.4, 1.0, 1, 2.3), (0, 1.3, 0, 2.4), (3.4, 1.0, 1, 2.3)]
duvar('x', D / 2 - T / 2, -k, k, 0, .9, [(0, 1.3, 0, .9)], 7, 1, 'tas', T, taş); duvar('x', D / 2 - T / 2, -k, k, .9, H, [(a, b, max(.9, c), d) for a, b, c, d in P0] + P1, 7, 5, 'siva', T, mv); duvar('x', -D / 2 + T / 2, -k, k, 0, H, P1, 5, 4, 'siva', T, mv)
al = lambda z: H + 2.5 * (1 - abs(z) / (D / 2))
for g in (-1, 1): duvar('z', g * (k - T / 2), -D / 2 + T, D / 2 - T, 0, H, [(1.5, .9, 3.9, 5.2), (-1.5, .9, 1, 2.3)], 3, 4, 'siva', T, mv); duvar('z', g * (k - T / 2), -D / 2 + T, D / 2 - T, H, H + 2.3, [], 3, 2, 'siva', T, mv, ust=al)
for i in range(5):  # ara kat döşemesi
    x = -k + T + (W - 2 * T) / 5 * i; w = (W - 2 * T) / 5
    for a, b in ((-D / 2 + T + .02, -.03), (.03, D / 2 - T - .02)): parca((x + .02, 2.95, a), (x + w - .02, 3.1, b), 'tahta', (.62, .54, .46))
eg = math.atan2(2.5, D / 2); L = math.hypot(2.5, D / 2) + .5
for g in (-1, 1):
    for i in range(6):
        for j in range(3): l = L / 3; m = l * (j + .5) + .1; z = g * m * math.cos(eg); y = H + 2.5 - m * math.sin(eg) + .3; x = -k - .25 + (W + .5) / 6 * (i + .5); a = ((W + .5) / 12 - .01, .08, l / 2 - .01); parca((x - a[0], y - a[1], z - a[2]), (x + a[0], y + a[1], z + a[2]), 'kiremit', (1, .92, .84), don=('X', g * eg))
for y0 in (0, 2.4, 4.8, 7.2): parca((-4.55, y0 + .01, -3.4), (-3.45, y0 + 2.39, -2.5), 'tugla', (.8, .7, .62), tut=-1)  # mutfak bacası ayakta kalır
for x, w, a, b in P0[::2] + P1:
    for g in (-1, 1): parca((x + g * (w / 2 + .27) - .25, a, D / 2 + .02), (x + g * (w / 2 + .27) + .25, b, D / 2 + .07), 'tahta', ye)
parca((-.62, .02, D / 2 - .32), (.62, 2.36, D / 2 - .22), 'tahta', ye)
for p in PAR:  # çöküş sağdan sola ilerler
    if p['tut'] < 0: continue
    m = (p['a'] + p['b']) / 2; f = 2 + int((k - m[0]) / W * 62 + (0 if m[2] > 0 else 9) + R(0, 5))
    if m[0] < -2.6 and m[2] < -1.2 and m[1] < 2.6 + R(0, 1.2): p['tut'] = -1
    elif m[2] > D / 2 - .5 and m[1] > .9: p['hiz'] = (R(-.5, .5), .3, 1.5 + m[1] * .55 + R(0, .6)); p['gec'] = f; p['don_hiz'] = (R(.5, 1.1), R(-.3, .3), 0)
    elif m[0] > k - .5 and m[1] > 1: p['hiz'] = (1.2 + m[1] * .4, .3, R(-.4, .8)); p['gec'] = f; p['don_hiz'] = (0, 0, -R(.4, .9))
    elif m[2] < -D / 2 + .5 and m[1] > 3 and m[0] > -2: p['hiz'] = (R(-.4, .4), 0, 1.1 + R(0, .6)); p['gec'] = f + 6; p['don_hiz'] = (.5, 0, 0)
    else: p['tut'] = f
alan('WIND', (0, 4, -9), 90, 4, 80, yon=(0, 0, 1))
kos('ciftyik', 210)
