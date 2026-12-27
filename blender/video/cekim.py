"""Çekimleri videoya çevirir: çok çekirdekli kare üretimi, yazı, geçiş, kodlama."""
from kurgu import *
from fxaa import fxaa
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont, ImageFilter
WK = os.environ.get('CALISMA', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'calisma')); K_ = WK + '/kare/'; BUYUK_ = H > 1080
FONT = os.environ.get('VFONT', WK + '/Oswald.ttf')
_fx = {}
def fx(ad):
    if ad not in _fx:  # benzetim kutusunun kenarında duman düz kesilmesin
        k = np.load(f'{WK}/fx_{ad}.npz')['k']; h, w = k.shape[1:3]; x = np.arange(w); y = np.arange(h); p = lambda q: np.clip(q, 0, 1) ** 2 * (3 - 2 * np.clip(q, 0, 1)); m = p(np.minimum(x, w - 1 - x) / (w * .20))[None] * p(y / (h * .18))[:, None] * p((h - y) / (h * .04))[:, None]; _fx[ad] = (k * m[None, :, :, None]).astype('f2')
    return _fx[ad]
def sp(ad):
    if ad not in _fx: z = np.load(f'{K_}{ad}.npz'); _fx[ad] = (z['k'], float(z['gen']))
    return _fx[ad]
def isikla(k, isik=(1.6, 1.45, 1.3), ort=(.35, .4, .47), al=(.12, .10, .085), ates=1.6):
    """benzetim karesi (ışık, ortam, ışıma, alfa) -> renkli önçarpılı RGBA"""
    k = k.astype('f4'); e = k[..., 2:3]; al = np.array(al, 'f4'); c = (k[..., :1] * np.array(isik, 'f4') + k[..., 1:2] * np.array(ort, 'f4')) * al + np.concatenate([e, e ** 1.25 * .30, e ** 1.8 * .045], -1) * ates; return np.concatenate([c, k[..., 3:]], -1).astype('f4')
def oyna(img, zb, C, ad, kare, p, gen, dongu=False, hiz=1, **kw):
    """fx dizisini dünya noktasında oynatır; kw: isik/ort/al/ates + kart ayarları"""
    K = fx(ad); i = int(kare * hiz)
    if i < 0 or (not dongu and i >= len(K)): return
    if dongu: q = i % (2 * len(K) - 2); i = q if q < len(K) else 2 * len(K) - 2 - q
    L = {k: kw.pop(k) for k in ('isik', 'ort', 'al', 'ates') if k in kw}; s = isikla(K[i], **L)
    if not dongu: s = s * min(1, (len(K) - i) / 14)
    kart(img, zb, C, p, gen, s, **kw)
def figur(img, zb, C, ad, faz, p, boy=1, **kw):
    """kart dizisi; faz: kare numarası (döngü)"""
    K, g = sp(ad); kart(img, zb, C, p, g * boy, K[int(faz) % len(K)].astype('f4'), derin=True, **kw)
def golge(img, zb, C, p, r, a=.5):
    """yere yumuşak gölge: p çevresinde r (rx, ry) metre"""
    r = r if hasattr(r, '__len__') else (r, r); u, v, z = C.izd(np.array(p, float))
    if z < .5: return
    R = int(max(r) / z * C.f * 1.3) + 2; x0, x1, y0, y1 = max(int(u) - R, 0), min(int(u) + R, C.w), max(int(v) - R, 0), min(int(v) + R, C.h)
    if x1 <= x0 or y1 <= y0: return
    Y, X = np.mgrid[y0:y1, x0:x1]; Z = zb[y0:y1, x0:x1]; a_ = (X + .5 - C.w / 2) / C.f * Z; b_ = -(Y + .5 - C.h / 2) / C.f * Z; W_ = [C.m[k, 0] * a_ + C.m[k, 1] * b_ - C.m[k, 2] * Z + C.m[k, 3] for k in range(3)]; d = ((W_[0] - p[0]) / r[0]) ** 2 + ((W_[1] - p[1]) / r[1]) ** 2 + ((W_[2] - p[2]) / .35) ** 2; img[y0:y1, x0:x1] *= (1 - a * np.exp(-d * 2))[..., None]
def saç(kare, tohum, n, p, hiz, yer=(1, 1, 1), g=9.8):
    """patlamadan saçılan parçacıkların t anındaki konumu + bir önceki"""
    r = np.random.default_rng(tohum); v = r.normal(size=(n, 3)) * np.array(yer) * hiz * .45; v[:, 2] = np.abs(r.normal(size=n)) * hiz * yer[2]; t = kare / FPS; f = lambda t: np.array(p) + v * t * np.exp(-t * .35) - np.array([0, 0, .5 * g * t * t]); return f(t), f(max(t - .5 / FPS, 0)), r
def topak(img, zb, C, kare, tohum, p, hiz=14, n=70, r=.05, renk=(.03, .024, .018), yer=(1, 1, 1), parla=None):
    if kare < 0 or kare > 70: return
    A, B, q = saç(kare, tohum, n, p, hiz, yer); R = r * q.uniform(.4, 1.6, n)
    for a, b, k in zip(A, B, R):
        if a[2] < p[2] - .3: continue
        if parla: cizgi(img, zb, C, a, b, k, parla, math.exp(-kare / 22))
        else: cizgi(img, zb, C, a, b, k, renk, .95, True)
_Y = {}
def yazi(s, boy, ara=0):
    k = (s, boy, ara)
    if k not in _Y:
        f = ImageFont.truetype(FONT, boy); wd = int(sum(f.getlength(c) + ara for c in s)) + round(60 * O); im = Image.new('L', (wd, int(boy * 1.9))); d = ImageDraw.Draw(im); x = 30. * O
        for c in s: d.text((x, boy * .25), c, 255, font=f); x += f.getlength(c) + ara
        a = np.asarray(im, 'f4') / 255; g = np.asarray(im.filter(ImageFilter.GaussianBlur(boy * .16)), 'f4') / 255; _Y[k] = (a, np.clip(g * 1.5, 0, 1))
    return _Y[k]
def yaz(o, s, x, y, boy, a, ara=0, renk=(.96, .95, .91), orta=False):
    """ölçüler 1080p'ye göre"""
    if a <= 0: return
    x, y, boy, ara = x * O, y * O, round(boy * O), ara * O
    m, g = yazi(s, boy, ara); h, w = m.shape; x = int(x - w / 2 if orta else x - 30 * O); y = int(y); r = o[y:y + h, x:x + w]; r *= 1 - .55 * a * g[..., None]; r += (np.array(renk, 'f4') - r) * (m * a)[..., None]
def pen(t, a, b, g=.5): return float(np.clip(min((t - a) / g, (b - t) / g), 0, 1))
def ustyazi(o, t, B):
    """B: yer, tarih, [(bas, son, altyazı) x2]"""
    a = pen(t, .7, 4.9, .7); e = 1 - math.exp(-max(t - .7, 0) * 2)
    if a: yaz(o, B['yer'], 118, 768, 92, a, 5); r = o[round(921 * O):round(924 * O), round(120 * O):round((120 + 430 * e) * O)]; r += (np.array([.80, .62, .30], 'f4') - r) * a; yaz(o, B['tarih'], 118, 926, 40, a, 3, (.86, .84, .78))
    for b, s, m in B['alt']: yaz(o, m, 960, 948, 46, pen(t, b, s, .35), .6, orta=True)
def _kare(a):
    i, = a; t = i / FPS; k = 0; C = _D['cek']
    while k < len(C) - 1 and t >= C[k + 1][0]: k += 1
    b = C[k][0]; s = C[k + 1][0] if k < len(C) - 1 else 20.; o = C[k][1](t - b, (t - b) / (s - b), i - round(b * FPS)); o = fxaa(o.astype('f4')) if BUYUK_ else o.astype('f4'); ustyazi(o, t, _D['bilgi']); o *= np.clip(t / .8, 0, 1) * np.clip((20 - 1 / FPS - t) / .9, 0, 1); return i, (np.clip(o, 0, 1) * 255 + .5).astype('u1')
_D = {}
def film(ad, cek, bilgi, kareler=None, is_=4):
    """cek: [(başlangıç sn, işlev(t, u, kare) -> 0..1 sRGB)]"""
    _D.update(cek=cek, bilgi=bilgi)
    if kareler is not None:
        for i in kareler: Image.fromarray(_kare((i,))[1]).save(f'{WK}/kare/{ad}_k{i:03d}.png')
        return
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '10', '-pix_fmt', 'yuv444p', f'{WK}/cikti/{ad}_ham.mkv'], stdin=subprocess.PIPE)
    from numba import set_num_threads
    with Pool(is_, initializer=lambda: set_num_threads(1)) as P:
        for i, k in P.imap(_kare, [(i,) for i in range(480)], 2):
            p.stdin.write(k.tobytes())
            if i % 60 == 0: print(ad, i, flush=True)
    p.stdin.close(); p.wait()
def kodla(ad, bayt=float(os.environ.get('BAYT', 9.7e6 if BUYUK_ else 1.68e6)), ses=192 if BUYUK_ else 88, dene=1):
    """son dosya: 24 kare/sn H.264 High, yuv420p, faststart, AAC; tam 20 sn; iki geçişle verilen boyuta sığar. 1440p düzey 5.0, 1080p düzey 4.1"""
    v = int((bayt - 14000) * 8 / 20 / 1000 - ses); g = f'{WK}/cikti/{ad}'; o = ['ffmpeg', '-v', 'error', '-y', '-i', g + '_ham.mkv']; suz = os.environ.get('SUZ', 'hqdn3d=1.5:1.5:6:6' if BUYUK_ else 'hqdn3d=1.2:1.2:5:5')
    c = ['-vf', suz + ',scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'slower', '-b:v', f'{v}k', '-maxrate', f'{min(v * 4, 20000)}k', '-bufsize', f'{min(v * 8, 25000)}k', '-x264-params', 'aq-mode=3:aq-strength=0.9:deblock=0,0:psy-rd=0.9,0.1:keyint=120:rc-lookahead=60', '-profile:v', 'high', '-level', '5.0' if BUYUK_ else '4.1', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-passlogfile', g]
    subprocess.run(o + c + ['-pass', '1', '-an', '-f', 'null', '/dev/null'], check=True); subprocess.run(o + ['-i', f'{WK}/ses/{ad}.wav'] + c + ['-pass', '2', '-c:a', 'aac', '-b:a', f'{ses}k', '-ar', '48000', '-t', '20', '-movflags', '+faststart', g + '.mp4'], check=True)
    b = os.path.getsize(g + '.mp4')
    if BUYUK_ and dene and (b > 9.95e6 or b < bayt * .96): return kodla(ad, bayt * min(bayt / b, 1.12), ses, dene - 1)  # iki geçiş hedefi tutturamadıysa düzelt
    print(ad, b / 1e6, 'MB', subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration:stream=nb_frames,width,height', '-of', 'csv', g + '.mp4'], capture_output=True, text=True).stdout.replace('\n', ' '), flush=True)
def calistir(v, cek, bil, sesler):
    a = sys.argv[1]
    if a == 'kare': film(v, cek, bil, [int(x) for x in sys.argv[2:]])
    if a == 'ses': sesler()
    if a == 'film': film(v, cek, bil); sesler(); kodla(v)
    if a == 'kodla': sesler(); kodla(v)
