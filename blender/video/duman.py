"""Ateş, patlama ve duman: küçük bir 3B akışkan çözücü (yarı-Lagrange + vortisite + FFT basınç) ve hacim ışıklandırması.
duman.py tür  ->  fx_tür.npz (önçarpılı RGBA kare dizisi; RGB doğrusal, ışık + kendi ışıması ayrı kanallarda)"""
import numpy as np, sys, os, math, time
from numba import njit, prange, set_num_threads
from scipy.fft import dctn, idctn
W = os.environ.get('CALISMA', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'calisma'))
@njit(parallel=True, fastmath=True, cache=True)
def tasi(q, u, v, w, dt, son):
    nx, ny, nz = q.shape; o = np.empty_like(q)
    for i in prange(nx):
        for j in range(ny):
            for k in range(nz):
                x = min(max(i - dt * u[i, j, k], 0.), nx - 1.001); y = min(max(j - dt * v[i, j, k], 0.), ny - 1.001); z = min(max(k - dt * w[i, j, k], 0.), nz - 1.001); a = int(x); b = int(y); c = int(z); p = x - a; r = y - b; s = z - c
                o[i, j, k] = son * ((1 - p) * ((1 - r) * ((1 - s) * q[a, b, c] + s * q[a, b, c + 1]) + r * ((1 - s) * q[a, b + 1, c] + s * q[a, b + 1, c + 1])) + p * ((1 - r) * ((1 - s) * q[a + 1, b, c] + s * q[a + 1, b, c + 1]) + r * ((1 - s) * q[a + 1, b + 1, c] + s * q[a + 1, b + 1, c + 1])))
    return o
def mac(q, u, v, w, dt, son=1):
    a = tasi(q, u, v, w, dt, 1.); b = tasi(a, u, v, w, -dt, 1.); c = a + .5 * (q - b); return np.clip(np.where(np.abs(c - a) > .3 * np.abs(a) + 1e-3, a, c), 0, q.max()).astype('f4') * son
@njit(parallel=True, fastmath=True, cache=True)
def girdap(u, v, w, e):
    nx, ny, nz = u.shape; X = np.zeros_like(u); Y = np.zeros_like(u); Z = np.zeros_like(u); M = np.zeros_like(u); fx = np.zeros_like(u); fy = np.zeros_like(u); fz = np.zeros_like(u)
    for i in prange(1, nx - 1):
        for j in range(1, ny - 1):
            for k in range(1, nz - 1):
                a = .5 * ((w[i, j + 1, k] - w[i, j - 1, k]) - (v[i, j, k + 1] - v[i, j, k - 1])); b = .5 * ((u[i, j, k + 1] - u[i, j, k - 1]) - (w[i + 1, j, k] - w[i - 1, j, k])); c = .5 * ((v[i + 1, j, k] - v[i - 1, j, k]) - (u[i, j + 1, k] - u[i, j - 1, k])); X[i, j, k] = a; Y[i, j, k] = b; Z[i, j, k] = c; M[i, j, k] = math.sqrt(a * a + b * b + c * c)
    for i in prange(2, nx - 2):
        for j in range(2, ny - 2):
            for k in range(2, nz - 2):
                a = M[i + 1, j, k] - M[i - 1, j, k]; b = M[i, j + 1, k] - M[i, j - 1, k]; c = M[i, j, k + 1] - M[i, j, k - 1]; L = math.sqrt(a * a + b * b + c * c) + 1e-5; a /= L; b /= L; c /= L
                fx[i, j, k] = e * (b * Z[i, j, k] - c * Y[i, j, k]); fy[i, j, k] = e * (c * X[i, j, k] - a * Z[i, j, k]); fz[i, j, k] = e * (a * Y[i, j, k] - b * X[i, j, k])
    return fx, fy, fz
def basinc(u, v, w, L):
    d = np.zeros_like(u); d[:-1] += u[1:]; d -= u; d[:, :-1] += v[:, 1:]; d -= v; d[:, :, :-1] += w[:, :, 1:]; d -= w; d[-1] = 0; d[:, -1] = 0; d[:, :, -1] = 0; p = idctn(dctn(d, type=2, workers=4) / L, type=2, workers=4).astype('f4')
    u[1:] -= p[1:] - p[:-1]; v[:, 1:] -= p[:, 1:] - p[:, :-1]; w[:, :, 1:] -= p[:, :, 1:] - p[:, :, :-1]; w[:, :, 0] = 0; return u, v, w
@njit(parallel=True, fastmath=True, cache=True)
def boya(D, T, G, lx, ly, lz, sig, amb):
    """ortografik: y boyunca (0 kameraya yakın). döner: ışık alan, ortam, ışıma, alfa"""
    nx, ny, nz = D.shape; o = np.zeros((nz, nx, 4), np.float32); S = np.ones_like(D)
    for i in prange(nx):
        for j in range(ny):
            for k in range(nz):
                if D[i, j, k] < .004: continue
                x = i + 0.; y = j + 0.; z = k + 0.; t = 0.
                for s in range(26):
                    q = 1.6 + s * .22; x += lx * q; y += ly * q; z += lz * q; a = int(x); b = int(y); c = int(z)
                    if a < 0 or b < 0 or c < 0 or a >= nx or b >= ny or c >= nz: break
                    t += D[a, b, c] * q
                S[i, j, k] = .7 * math.exp(-t * sig) + .3 * math.exp(-t * sig * .22)
    for i in prange(nx):
        for k in range(nz):
            tr = 1.; r = 0.; a = 0.; e = 0.
            for j in range(ny):
                d = D[i, j, k]; g = G[i, j, k]
                if d < .003 and g < .003: continue
                q = 1 - math.exp(-d * sig); r += tr * q * S[i, j, k]; ust = 0.
                for s in range(1, 9): ust += D[i, j, min(k + s * 3, nz - 1)] + D[i, max(j - s * 2, 0), k]
                a += tr * q * math.exp(-ust * sig * 1.1); e += tr * g; tr *= 1 - q
            o[nz - 1 - k, i, 0] = r; o[nz - 1 - k, i, 1] = a; o[nz - 1 - k, i, 2] = e; o[nz - 1 - k, i, 3] = 1 - tr
    return o
def gur3(X, Y, Z, s): return np.sin(X * 1.7 + s) * np.sin(Y * 1.9 + s * 2.1) * np.sin(Z * 1.3 + s * .7)
def ayrinti(n, tohum=0):
    r = np.random.default_rng(tohum); k = np.sqrt(sum(a * a for a in np.meshgrid(*[np.fft.fftfreq(m) * max(n) for m in n], indexing='ij'))); k[0, 0, 0] = 1; a = np.fft.ifftn(np.fft.fftn(r.normal(size=n)) * k ** -1.9 * (k > 2)).real; return (a / a.std()).astype('f4')
A = {'patlama': ((120, 96, 168), 60, 3), 'toprak': ((104, 72, 136), 60, 3), 'ates': ((88, 64, 136), 96, 2), 'sutun': ((144, 72, 200), 96, 2), 'toz': ((160, 64, 72), 72, 2)}
def yap(tur, dene=False, Q=1.5):
    (nx, ny, nz), N, alt = A[tur]; nx, ny, nz = (int(n * Q) for n in (nx, ny, nz)); sh = (nx, ny, nz); X, Y, Z = np.meshgrid(*[np.arange(n, dtype='f4') for n in sh], indexing='ij'); X /= Q; Y /= Q; Z /= Q; f = [np.cos(np.pi * np.arange(n) / n) for n in sh]; L = 2 * (f[0][:, None, None] + f[1][None, :, None] + f[2][None, None]) - 6; L[0, 0, 0] = 1
    u, v, w, D, T, Yk = (np.zeros(sh, 'f4') for _ in range(6)); cx, cy = nx / 2 / Q, ny / 2 / Q; r = np.random.default_rng(3); K = []; t0 = time.time(); on = {'ates': 40, 'sutun': 130, 'toz': 0}.get(tur, 0); ay = ayrinti(sh, 5); ay2 = ayrinti(sh, 9)
    U0 = np.zeros(sh, 'f4'); parca = [(r.normal() * .9, r.normal() * .6, r.uniform(.35, 1.5), r.uniform(.5, 1)) for _ in range(26)]
    for kare in range(-on, N):
        for s in range(alt):
            t = (kare + s / alt)
            if tur == 'patlama' and t < 3:
                d = np.sqrt((X - cx) ** 2 + (Y - cy) ** 2 + (Z - 8) ** 2); m = np.exp(-(d / 13) ** 2) * (1 + .5 * gur3(X / 5, Y / 5, Z / 5, 1) + .25 * ay); T = np.maximum(T, m * 3.2); Yk = np.maximum(Yk, m * 1.6); D = np.maximum(D, m * .8); q = (1 + .7 * gur3(X / 7, Y / 7, Z / 7, 4)) * m * 3.6 * Q; u += (X - cx) / (d + 2) * q; v += (Y - cy) / (d + 2) * q; w += (.35 + (Z - 4) / (d + 2)) * q * 1.1
            if tur == 'toprak' and t < 3.4:
                for a, b, h, g in parca:
                    px, py = cx + a * 4, cy + b * 4; m = np.exp(-(((X - px) ** 2 + (Y - py) ** 2) / 3.6 + (Z - 5) ** 2 / 40)) * (1 + .4 * ay); D = np.maximum(D, m * 2.6); w += Q * m * 15 * h * (1 - .2 * t); u += Q * m * a * 5; v += Q * m * b * 5
            if tur == 'ates':
                for i in range(6): px = cx + (i - 2.5) * 7 + 2 * math.sin(t * .13 + i * 2); py = cy + 5 * math.sin(i * 2.3); g = .75 + .35 * math.sin(t * .31 + i * 1.7) * math.sin(t * .17 + i); m = np.exp(-(((X - px) ** 2 + (Y - py) ** 2) / 34 + (Z - 3) ** 2 / 9)); T = np.maximum(T, m * 2.4 * g); Yk = np.maximum(Yk, m * 2.6 * g); D = np.maximum(D, m * .3)
            if tur == 'sutun':
                for i in range(3): px = 24 + i * 6 + 2 * math.sin(t * .09 + i); m = np.exp(-(((X - px) ** 2 + (Y - cy - 3 * math.sin(i * 2)) ** 2) / 30 + (Z - 4) ** 2 / 12)) * (.75 + .4 * math.sin(t * .21 + i * 2)); T = np.maximum(T, m * 1.5); D = np.maximum(D, m * 1.5); w += Q * m * .25
                u += Q * .012 * np.clip(Z / 60, 0, 2.2)
            if tur == 'toz' and True:
                px = 14 + t * 1.7; m = np.exp(-(((X - px) ** 2) / 40 + (Y - cy) ** 2 / 90 + (Z - 3) ** 2 / 10)) * (.8 + .5 * math.sin(t * 1.3)); D = np.maximum(D, m * .9); w += Q * m * .8; u += Q * m * .5; T = np.maximum(T, m * .25)
            bu = {'patlama': .044, 'toprak': -.012, 'ates': .085, 'sutun': .038, 'toz': .03}[tur]; w += Q * (bu * T - (.018 if tur == 'toprak' else .004) * D); vk = {'patlama': .28, 'toprak': .18, 'ates': .20, 'sutun': .26, 'toz': .22}[tur]; a, b, c = girdap(u, v, w, vk); u += a; v += b; w += c
            u, v, w = basinc(u, v, w, L); dt = .55 if tur in ('patlama', 'toprak') else .8; so = .988 if tur in ('patlama', 'toprak') else .997
            u0, v0, w0 = u, v, w; u, v, w = tasi(u0, u0, v0, w0, dt, so), tasi(v0, u0, v0, w0, dt, so), tasi(w0, u0, v0, w0, dt, so)
            yan = np.minimum(Yk, .05 if tur != 'patlama' else .030); D = mac(D, u, v, w, dt, {'patlama': .9945, 'toprak': .987, 'ates': .985, 'sutun': .9985, 'toz': .992}[tur]) + yan * .35 * (tur == 'patlama'); T = mac(T, u, v, w, dt, .972 if tur in ('ates', 'patlama') else .99); Yk = np.maximum(mac(Yk, u, v, w, dt) - yan, 0)
            for q in (u, v, w): np.clip(q, -9 * Q, 9 * Q, out=q)
            if tur != 'toprak': D[:, :, -4:] *= .8; D[-3:] *= .8; D[:3] *= .8
        if kare >= 0 and (not dene or kare in (int(N * .08), int(N * .25), int(N * .55), N - 2)):
            kay = int(kare * .5); n = np.clip(1 + .42 * np.roll(ay, kay, 2) + .25 * np.roll(ay2[::-1], kay * 2, 2), .05, 2.6); G = np.clip(T - .25, 0, 4) * np.clip(Yk * 3, 0, 1) * n * (.16 if tur == 'ates' else .22); sig = {'patlama': .42, 'toprak': .34, 'ates': .10, 'sutun': .30, 'toz': .10}[tur] / Q
            K.append(boya((D * n).astype('f4'), T, (G / Q).astype('f4'), *(-.55, -.45, .70), sig, 1).astype('f2'))
        if kare % 12 == 0: print('SURE', tur, kare, round(time.time() - t0), D.max(), T.max(), flush=True)
    np.savez_compressed(f'{W}/fx_{tur}{"_dene" if dene else ""}.npz', k=np.array(K))
if __name__ == '__main__': yap(sys.argv[1], '-dene' in sys.argv)
