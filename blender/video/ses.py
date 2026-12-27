"""Videoların sesleri: bütünüyle sentez (gürültü süzme, titreşim, zarf). Hazır kayıt kullanılmaz."""
import numpy as np, math, wave
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000
_r = np.random.default_rng(11)
def sn(t): return np.arange(int(t * SR)) / SR
def bey(n): return _r.normal(size=n)
def suz(x, a=None, b=None, d=2):
    if a and b: s = butter(d, [a, b], 'band', fs=SR, output='sos')
    elif a: s = butter(d, a, 'high', fs=SR, output='sos')
    else: s = butter(d, b, 'low', fs=SR, output='sos')
    return sosfilt(s, x)
def n1(x): return x / (np.abs(x).max() + 1e-9)
def yavas(n, hz, lo=0, hi=1):
    k = max(4, int(n / SR * hz) + 4); return np.interp(np.arange(n), np.linspace(0, n, k), _r.uniform(lo, hi, k))
def yanki(x, sure=1.6, renk=2600, oran=.35, tohum=0):
    n = int(sure * SR); r = np.random.default_rng(tohum); h = np.stack([suz(r.normal(size=n), None, renk) * np.exp(-np.arange(n) / SR * 5 / sure) for _ in range(2)], 1); h /= np.sqrt((h ** 2).sum(0)); x = np.atleast_2d(x.T).T; x = np.repeat(x, 2, 1) if x.shape[1] == 1 else x; w = np.stack([fftconvolve(x[:, k], h[:, k])[:len(x) + n] for k in range(2)], 1); w[:len(x)] = w[:len(x)] * oran + x; w[len(x):] *= oran; return w
class Kayit:
    def __init__(s, t=20.0): s.x = np.zeros((int(t * SR), 2))
    def ek(s, x, t=0, g=1, pan=0):
        x = np.asarray(x); x = np.stack([x, x], 1) if x.ndim == 1 else x; i = int(t * SR)
        if i < 0: x = x[-i:]; i = 0
        n = min(len(x), len(s.x) - i)
        if n > 0: s.x[i:i + n] += x[:n] * g * np.array([math.cos((pan + 1) * math.pi / 4), math.sin((pan + 1) * math.pi / 4)]) * 1.41
    def yaz(s, p, tepe=.89):
        x = s.x; x = np.stack([suz(x[:, k], 28) for k in range(2)], 1); x = np.tanh(x * 1.15); x *= tepe / np.abs(x).max(); n = len(x); g = np.minimum(1, np.arange(n) / (SR * .25)) * np.minimum(1, (n - np.arange(n)) / (SR * .7)); x *= g[:, None]
        w = wave.open(p, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes()); w.close()
def patlama(uz=1.0, boy=1.0, yakin=1.0):
    """yakin 1: tok ve keskin; 0: uzakta gürleme"""
    t = sn(3.2 * uz); f = 62 * np.exp(-t * 5) + 27; dip = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.4 / uz); g = suz(bey(len(t)), None, 180 + 2600 * yakin) * np.exp(-t * (3.4 + 3 * yakin) / uz); u = suz(bey(len(t)), None, 160) * np.exp(-t * 1.5 / uz) * 2.2; c = suz(bey(len(t)), 900) * np.exp(-t * 26) * yakin * .8; x = n1(dip * 1.1 + n1(g) * .9 + n1(u) * .55 + c); m = np.minimum(1, t / (.002 + .05 * (1 - yakin))); return x * m * boy
def tufek(uzak=.5):
    t = sn(.9); x = suz(bey(len(t)), 300, 5200 - 3600 * uzak) * np.exp(-t * (38 - 16 * uzak)) + .5 * suz(bey(len(t)), None, 420) * np.exp(-t * 16) + .25 * suz(bey(len(t)), None, 900) * np.exp(-t * 5); return n1(x) * (1 - .55 * uzak)
def mg(n=9, hiz=13, uzak=.5):
    a = tufek(uzak); p = SR / hiz; x = np.zeros(int(n * p + len(a) + 50))
    for i in range(n): j = int(i * p + _r.normal() * 60) if i else 0; x[j:j + len(a)] += a * _r.uniform(.8, 1)
    return x
def ruzgar(T, g=1, ton=420): n = int(T * SR); x = suz(bey(n), 90, ton) * yavas(n, .6, .35, 1) + .35 * suz(bey(n), 500, 1400) * yavas(n, 1.1, 0, .8) ** 2; return n1(x) * g
def deniz(T):
    n = int(T * SR); o = 0
    for k in range(3): e = (np.sin(2 * np.pi * (np.arange(n) / SR / (5.2 + k * 1.3) + k * .37)) * .5 + .5) ** 2.2; o = o + suz(bey(n), 120, 1500 + 900 * k) * (.25 + e)
    return n1(o)
def yagmur(T):
    n = int(T * SR); x = suz(bey(n), 1400, 9000) * .5; d = np.zeros(n); i = _r.integers(0, n, int(T * 420)); d[i] = _r.exponential(1, len(i)); x = n1(x) * .35 + n1(suz(d, 900, 5200)) * .8 + n1(suz(bey(n), 200, 700)) * .12; return n1(x)
def motor(T, hz=34, uy=6, ton=700, tirt=.4, kay=0, dal=.03):
    """pistonlu motor: ateşleme darbeleri + gövde tınısı"""
    n = int(T * SR); f = hz * (1 + dal * (yavas(n, 2, -1, 1))) * np.linspace(1, 1 + kay, n); p = np.cumsum(f) / SR; x = sum(np.sin(2 * np.pi * p * k + k * k) / k ** .75 for k in range(1, uy + 8)); x = np.tanh(x * .9) + tirt * suz(bey(n), 80, ton) * (.5 + .5 * np.sin(2 * np.pi * p)) ** 2 * 2; return n1(suz(x, 30, ton))
def ucak(T): return n1(motor(T, 53, 5, 900, .5) + motor(T, 54.1, 5, 900, .5) + .8 * motor(T, 52.2, 6, 700, .4))
def palet(T, hz=11):
    n = int(T * SR); x = np.zeros(n); a = sn(.12); g = np.sin(2 * np.pi * 1720 * a) * np.exp(-a * 60) * .5 + np.sin(2 * np.pi * 2630 * a) * np.exp(-a * 80) * .35 + suz(bey(len(a)), 700, 4200) * np.exp(-a * 55); i = 0.
    while i < n - len(a): j = int(i); x[j:j + len(a)] += g * _r.uniform(.3, 1); i += SR / hz * _r.uniform(.8, 1.2)
    return n1(x)
def tank(T, hz=30): return n1(motor(T, hz, 9, 620, .7) + .35 * palet(T))
def ates(T):
    n = int(T * SR); d = np.zeros(n); i = _r.integers(0, n, int(T * 26)); d[i] = _r.exponential(1, len(i)); return n1(n1(suz(bey(n), 60, 420) * yavas(n, 5, .5, 1)) * .55 + n1(suz(d, 700, 6000)) * .7)
def ıslik(T=1.4):
    t = sn(T); f = 1700 * np.exp(-t / T * 1.25) + 260; return np.sin(2 * np.pi * np.cumsum(f) / SR) * (t / T) ** 1.4 * .5 + suz(bey(len(t)), 500, 1800) * (t / T) ** 2 * .3
def siren(T):
    n = int(T * SR); f = 330 + 110 * np.sin(2 * np.pi * np.arange(n) / SR / 5.5 - 1.3); p = 2 * np.pi * np.cumsum(f) / SR; return n1(suz(np.sin(p) + .5 * np.sin(2 * p) + .3 * np.sin(3 * p), 200, 1500))
def damla(T, s=2.2):
    n = int(T * SR); x = np.zeros(n); i = 0
    while True:
        i += int(SR / s * _r.uniform(.4, 1.9)); a = sn(.09)
        if i + len(a) >= n: return x
        f = _r.uniform(900, 2100); x[i:i + len(a)] += np.sin(2 * np.pi * f * a * (1 + 2.5 * a)) * np.exp(-a * 55) * _r.uniform(.2, 1)
def adim(T, hz=2.6, camur=.5):
    n = int(T * SR); x = np.zeros(n + SR); i = .1 * SR
    while i < n: a = sn(.22); g = suz(bey(len(a)), 90, 900 + 1800 * (1 - camur)) * np.exp(-a * (18 + 14 * (1 - camur))) * np.minimum(1, a / .012); x[int(i):int(i) + len(a)] += n1(g) * _r.uniform(.5, 1); i += SR / hz * _r.uniform(.8, 1.2)
    return x[:n]
def muzik(T, kok=43.65, ton=(1, 1.498, 2, 2.378, 2.997), koyu=700, vur=None):
    """ağır, gerilimli yaylı/pes ses yatağı; vur: saniyelerde davul"""
    n = int(T * SR); t = np.arange(n) / SR; L = np.zeros(n); R = np.zeros(n)
    for i, k in enumerate(ton):
        for d in (-1, 0, 1):
            f = kok * k * (1 + d * .0032); v = .0025 * np.sin(2 * np.pi * (4.6 + .3 * i) * t + i); p = 2 * np.pi * f * (t + v / 6); s = sum(np.sin(p * h + h * d) / h for h in range(1, 9)); e = yavas(n, .35, .25, 1) * np.clip((t - i * 1.1) / 3.2, 0, 1); L += s * e * (1 - .35 * d) / (1 + i * .5); R += s * e * (1 + .35 * d) / (1 + i * .5)
    x = np.stack([suz(L, 35, koyu), suz(R, 35, koyu)], 1); x /= np.abs(x).max()
    for v in vur or []:
        a = sn(2.4); f = 48 * np.exp(-a * 7) + 38; d = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-a * 3.2) + .12 * suz(bey(len(a)), 60, 500) * np.exp(-a * 9); i = int(v * SR); m = min(len(d), n - i)
        if m > 0: x[i:i + m] += d[:m, None] * .9
    return x
