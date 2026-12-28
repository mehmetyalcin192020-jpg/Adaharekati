# Kızıl Ekim: fabrikanın 21 m'lik tuğla bacası. Tabanı vurulur, tek parça devrilmeye başlar, yolda (+z) düşerken havada kırılır
from yikimlib import *
H, R0, R1, T, N, M = 21, 1.55, .98, .34, 8, 13; r = lambda y: R0 + (R1 - R0) * y / H; ac = devrilme(H, w0=.09)
Y = hucre(0, H, M, .16)
for j in range(M):
    kay = (j % 2) * .5; y0, y1 = Y[j], Y[j + 1]
    for i in range(N):
        t = (i + kay) * 2 * math.pi / N; q = r((y0 + y1) / 2); g = 2 * (q + T / 2) * math.tan(math.pi / N)
        def sek(p, t=t):  # düz kutu kesiti çembere büker, yukarı daraltır
            z = p[2]; x = p[0]; e = r(min(H, max(0, p[1]))); f = x / (e + T / 2); f = f * e / r((y0 + y1) / 2) if 0 else f; k = e + z; b = t + f * .985; return (math.sin(b) * k, p[1], math.cos(b) * k)
        w = math.pi / N * (r(y0) + T / 2)
        parca((-w, y0 + .004, -T / 2), (w, y1 - .004, T / 2), 'ftugla', (.96, .9, .85), dal=(lambda p: np.array([0, noise.noise(Vector(p * 2.1)) * .1, 0])) if 0 < j else None); PAR[-1]['sek'] = sek
        m = math.cos(t)
        if j == 0:  # taban: devrilen yandaki parçalar mermiyle savrulur, arkadakiler yerinde kalır
            if m > .3: PAR[-1]['hiz'] = (math.sin(t) * 4, 1.4, 5 * m); PAR[-1]['don_hiz'] = (2, 1, 0)
            else: PAR[-1]['tut'] = -1
        else: PAR[-1]['devir'] = ((0, Y[1], R0 * .75), (1, 0, 0), ac, 0); PAR[-1]['birak'] = [0, 62, 66, 70, 74, 76, 78, 80, 80, 80, 78, 78, 77, 76, 75][j]
for a in range(4):  # tepedeki beton bilezik
    t = a * math.pi / 2; q = R1 + .1
    def sek(p, t=t): k = q + p[2]; b = t + p[0] / q; return (math.sin(b) * k, p[1], math.cos(b) * k)
    parca((-q * .77, H + .01, -.24), (q * .77, H + .34, .24), 'bduvar', (.8, .78, .74), dal=lambda p: np.zeros(3)); PAR[-1]['sek'] = sek; PAR[-1]['devir'] = ((0, Y[1], R0 * .75), (1, 0, 0), ac, 75)
kos('bacayik', 200, .9)
