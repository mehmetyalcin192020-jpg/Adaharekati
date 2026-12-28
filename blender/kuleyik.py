# Ardenler: köy kilisesinin taş çan kulesi. Top mermisi alt köşesini keser; kule tek parça yola (+z) devrilir, külahı ve duvarları kırılıp dağılır
from yikimlib import *
W, H, T, S = 4.8, 13.2, .5, 6.2; k = W / 2; taş = (.93, .9, .84); ac = devrilme(H + 3, w0=.1); M0 = (0, .9, k - .2)
def devir(f, i0): 
    for p in PAR[i0:]: p['devir'] = (M0, (1, 0, 0), ac, f); p['birak'] = f + int(R(0, 6))
CAN = [(0, 1.5, 9.2, 11.7)]
for y0, y1, ny, bos, f in ((0, .9, 1, [(0, 1.3, 0, .9)], 0), (.9, 5, 3, [(0, 1.3, .9, 2.4)], 58), (5, 9, 3, [(0, .6, 6.2, 7.6)], 64), (9, H, 3, CAN, 66)):
    i0 = len(PAR)
    for g in (1, -1): duvar('x', g * (k - T / 2), -k, k, y0, y1, bos if g > 0 or y0 > 4 else [], 3, ny, 'tas', T, taş, .12)
    for g in (1, -1): duvar('z', g * (k - T / 2), -k + T, k - T, y0, y1, bos if y0 > 4 else [], 2, ny, 'tas', T, taş, .12)
    if f: devir(f, i0)
    else:
        for p in PAR[i0:]:
            if (p['a'][2] + p['b'][2]) / 2 > 1.2: p['hiz'] = (R(-3, 3), 1, R(4, 7)); p['don_hiz'] = (2, .6, 1)
            else: p['tut'] = -1
i0 = len(PAR)
for g in (-1, 1): parca((-k - .16, H + .01, g * k - .3 * (g > 0) - .16 * (g < 0) + (0 if g > 0 else 0)), (k + .16, H + .26, g * k + .16 * (g > 0) + .3 * (g < 0)), 'tas', (.86, .84, .78))
parca((-k + .6, 8.7, -k + .6), (k - .6, 8.86, k - .6), 'tahta', (.55, .48, .4))  # çan katının döşemesi
n = 5
for j in range(n):  # arduvaz külah
    y0, y1 = H + .28 + S * j / n, H + .28 + S * (j + 1) / n; e = lambda y: max(.03, (k + .3) * (1 - (y - H - .28) / S))
    for a in (-1, 1):
        for b in (-1, 1):
            if j == n - 1 and (a, b) != (1, 1): continue
            q = e(y0); lo, hi = ((-q, y0 + .004, -q), (q, y1, q)) if j == n - 1 else ((min(0, a * q), y0 + .004, min(0, b * q)), (max(0, a * q), y1 - .004, max(0, b * q)))
            parca(lo, hi, 'kiremit', (.40, .43, .48), dal=lambda p: np.zeros(3)); PAR[-1]['sek'] = lambda p, q=q, e=e: (p[0] * e(p[1]) / q, p[1], p[2] * e(p[1]) / q); PAR[-1]['a_'] = 1
parca((-.05, H + S + .2, -.05), (.05, H + S + 1.5, .05), 'pas', (.5, .46, .42)); parca((-.36, H + S + 1.0, -.045), (.36, H + S + 1.1, .045), 'pas', (.5, .46, .42))
devir(68, i0)
for p in PAR[-2:]: p['birak'] = 96
kos('kuleyik', 210, .85)
