"""Hikâye mekânlarının çok katlı ana binaları (mekân başına üç). Giriş -y cephesinde, çıkış +y cephesinde.
python anapisir.py <mekân>_<sıra> ... [--hizli] [--resim klasör]"""
from anabina import *
B2 = 0xb0aca0 # açık beton

def beton_kabuk(b, z, h, t=.55, tint=0xb4b0a4, tin=0xc0bcae, **k): b.duvarlar(z, h, t, 'bduvar', 'bduvar', tout=tint, tin=tin, st=1.6, dy=.4, **k)
def ic_duvar(b, z, a, c, h, ops=(), t=.24, m='bduvar', tint=0xbcb8aa, **k): i, b.ic = b.ic, True; b.wall(a, c, h, t, m, m, ops, z0=z, tout=tint, tin=tint, st=1.5, dy=.4, **k); b.ic = i
def bosluk(b, a, z, kork='tahta', kt=0x7a6650, ac='y-', k=.07):
    """merdiven boşluğunun çevresine korkuluk; ac: açık bırakılan (çıkılan) kenar"""
    x0, x1, y0, y1 = a; z += .05
    for ad, q in (('x-', (x0 - .04, y0, x0 - .04, y1)), ('x+', (x1 + .04, y0, x1 + .04, y1)), ('y-', (x0, y0 - .04, x1, y0 - .04)), ('y+', (x0, y1 + .04, x1, y1 + .04))):
        if ad not in ac: b.korkuluk(*q, z, mat=kork, tint=kt, k=k)
def mermi(b, x, y, z=0, n=4, rz=0):
    with b.yerde(x, y, z, rz):
        for i in range(n): b.cyl((i * .22 - n * .11 + .11, 0, .06), .085, .52, 'duz', 0x7a6a3a, n=9); b.cyl((i * .22 - n * .11 + .11, 0, .58), .085, .24, 'duz', 0x4c4a42, n=9, r2=.02)
        b.box((0, 0, .05), (n * .22 + .1, .3, .05), 'tahta', 0x8a7458)
        b.block(0, 0, n * .11, .15, .8)

# ---------------- 1. Omaha ----------------
def kazamat():
    """Kıyı topu kazamatı: giriş siperden, üst katta top odası, çıkış damdan yamaca"""
    b = Ana('kazamat', 17, 18, 401); T, t = 0xb2ada0, .6; b.dip = -3.3; b.damZ = 6.5; E = (-5.2, 2.0, 0, 2.35); MA = (-7.6, -5.9, -4.6, -.25)
    b.box((0, 0, -3.7), (17.1, 18.1, .45), 'beton', 0x9a968a, sub=2.4)
    beton_kabuk(b, -3.3, 3.32, t, 0x8c887c)
    beton_kabuk(b, 0, 3.3, t, T, on=[E, (2.2, 2.2, 1.0, 1.75), (6, 1.2, 1.0, 1.75)], sag=[(-3, 1.2, 1.1, 1.8)], sol=[(2.4, 1.2, 1.1, 1.8)])
    beton_kabuk(b, 3.3, 3.25, t, T, on=[(1.6, 5.6, .85, 2.3), (-6, 1.3, 1.0, 1.75)], sag=[(-2, 1.4, 1.0, 1.8), (4.6, 1.2, 1.0, 1.8)], sol=[(-1, 1.4, 1.0, 1.8)])
    # merdivenler: bodruma, birinci kata, dama
    b.kat(0, -3.3, 'beton', 0x9a968a); m0 = b.merdiven(0, 6.6, -2.3, 'y+', -3.3, 0, 1.6, 'beton', 0xa8a498, km='duz', kt=0x4a4e46, hk='rock'); m1 = b.merdiven(1, -6.9, 1.2, 'y+', 0, 3.3, 1.7, 'beton', 0xa8a498, km='duz', kt=0x4a4e46, hk='rock'); m2 = b.merdiven(2, 6.7, 1.0, 'y+', 3.3, 6.55, 1.7, 'beton', 0xa8a498, km='duz', kt=0x4a4e46, hk='rock')
    b.kat(1, 0, 'beton', 0xa6a296, delik=[m0], alt='bduvar'); b.kat(2, 3.3, 'beton', 0xa6a296, delik=[m1], alt='bduvar', kalin=.34); b.kat(3, 6.55, 'beton', 0xb0aca0, delik=[m2], alt='bduvar', kalin=.5, alan=(-8.58, 8.58, -9.08, 9.08))
    bosluk(b, m0, 0, 'duz', 0x4a4e46, ac='y+'); bosluk(b, m1, 3.3, 'duz', 0x4a4e46, ac='y+'); bosluk(b, m2, 6.55, 'duz', 0x4a4e46, ac='y+')
    # iç bölmeler
    ic_duvar(b, 0, (-3.2, -8.4), (-3.2, 3.6), 3.05, [(7.6, 1.7, 0, 2.2)]); ic_duvar(b, 0, (-3.2, 3.6), (8, 3.6), 3.05, [(2.4, 1.7, 0, 2.2)]); ic_duvar(b, 0, (3.9, -8.4), (3.9, 3.6), 3.05, [(6.2, 1.7, 0, 2.2)])
    ic_duvar(b, 3.3, (-4, 1), (4.6, 1), 2.9, [(1.4, 1.7, 0, 2.2), (6.9, 1.7, 0, 2.2)]); ic_duvar(b, 3.3, (-4, -8.4), (-4, 1), 2.9, [(6.6, 1.7, 0, 2.2)])
    ic_duvar(b, -3.3, (0, -8.4), (0, 8.4), 3.05, [(4, 1.8, 0, 2.2), (12.6, 1.8, 0, 2.2)])
    # mazgalın basamaklı ağzı, siper sacı ve saçak
    for i in range(3): [b.box((1.6 + s * (2.95 + .22 * i), -9.1 - .16 * i, 3.9 - .1 * i), (.3, .5, 2.1 + .2 * i), 'bduvar', T, bev=0) for s in (-1, 1)]; b.box((1.6, -9.1 - .16 * i, 5.62 + .16 * i), (6.2 + .44 * i, .5, .2), 'bduvar', T, bev=0)
    b.box((1.6, -9.5, 6.2), (8.6, 2.4, .5), 'bduvar', T, sub=1.2, hit='rock')
    for s in (-1, 1): b.box((s * 8.75, -8.6, 0), (.9, 1.6, 6.5), 'bduvar', T, sub=1.3, hit='rock')
    [b.box((x, -9.15, 2.92), (1.6, .5, .16), 'bduvar', T) for x in (2.2, 6)]; b.tabela('on', -5.2, 2.55, 1.5, .3, 0x4a4c42, out=.05)
    # dam kenarı: arkada yamaca geçit
    for q in ((-8.35, -8.85, 8.35, -8.85), (-8.35, -8.85, -8.35, 8.85), (8.35, -8.85, 8.35, 8.85), (-8.35, 8.85, -2.2, 8.85), (2.2, 8.85, 8.35, 8.85)): b.korkuluk(*q, 6.6, h=.85, mat='bduvar', tint=T, dolu=True, k=.34)
    b.gecis('giris', 'on', -5.2, 0, 2.0, 2.35, 'celik', t, 'duz', 0x3e443c); b.gecis('cikis', 'arka', 0, 6.55, 4.0, 2.1, 'telkapi', .3, None)
    # top
    with b.yerde(1.6, -5.6, 3.35, 0, esya=False):
        b.cyl((0, 0, 0), 1.25, .22, 'duz', 0x3c4238, n=20, hit='metal'); b.cyl((0, 0, .2), .62, .7, 'duz', 0x4a5044, n=16, hit='metal'); b.box((0, .3, .85), (.75, 1.9, .55), 'duz', 0x4a5044, bev=.05, hit='metal'); b.cyl((0, -.6, 1.12), .15, 3.6, 'duz', 0x434a3e, (PI / 2, 0, 0), n=14, r2=.11, hit='metal'); b.box((0, -.75, .5), (2.3, .09, 1.35), 'duz', 0x505648, (-.18, 0, 0), bev=.02, hit='metal'); b.box((0, 1.35, .95), (.5, .5, .42), 'duz', 0x2e322c, bev=.03); [b.cyl((s * .62, .5, .7), .2, .05, 'duz', 0x2e322c, (0, PI / 2, 0), n=14) for s in (-1, 1)]; b.block(0, 0, 1.0, 1.2, 1.5)
    # eşya
    with b.yerde(0, 0, 0): b.ranza(1, 2.4, PI / 2, bat=0x6a6f58); b.ranza(-2, -4.2, 0, bat=0x6a6f58); b.masa(.6, -5.8, 1.8, .8); b.tabure(.4, -4.9); b.tabure(1.7, -6.2, .4); b.telsiz(.9, -5.8); b.dolap(6.2, -8, 3, PI); b.masa(6.2, -5, 1.7, .8, rz=PI / 2); b.kasa(7.4, 2.7, .8); b.kasa(-4, 8, .8); b.cuvallar(-7.2, -4.4, 5, 3, PI / 2); b.raf(1.5, 8, 2.4, .5); b.fici(5.8, 8, 0x4c5446); b.fici(6.5, 7.6, 0x4c5446); b.kasa(-.6, 4.6, .75)
    with b.yerde(0, 0, 3.3): mermi(b, 4.4, -7.6, 0, 6); mermi(b, 4.6, -4, 0, 5, .3); b.kasa(-1.6, -7.4, .8); b.kasa(-2.6, -7.2, .7, rz=.3); b.masa(-6.6, -6.2, 1.7, .8, rz=PI / 2); b.telsiz(-6.6, -6, rz=PI / 2); b.cuvallar(-6, -8, 5, 2); b.cuvallar(1.8, 2.2, 5, 3); b.dolap(-1.4, 8, 3); b.kasa(-3.4, 5, .8); b.cuvallar(3.8, 6.4, 4, 3, PI / 2)
    with b.yerde(0, 0, -3.3): [mermi(b, -7.4, y, 0, 5, PI / 2) for y in (-6, -3.6, 3.2)]; b.raf(-4, -8, 3, .5); b.raf(3.4, 8, 3, .5); b.kasa(-4.6, 1.2, .9); b.kasa(-3.6, 1.5, .8, rz=.4); b.kasa(-4.2, 6.4, .9); b.fici(2, -7.6, 0x4c5446); b.fici(2.7, -7.4, 0x4c5446); b.cuvallar(3.6, -2.2, 5, 3)
    with b.yerde(0, 0, 6.55): b.cuvallar(-4, -4, 6, 4); b.cuvallar(2.6, -5.4, 6, 4); b.cuvallar(-1.6, 3, 6, 4); b.kasa(-6.4, 2.4, .85); b.kasa(-6.6, 3.4, .7); b.cuvallar(-6, 6.6, 4, 3)
    b.cyl((-7, -7, 6.6), .2, 1, 'duz', 0x54584c, n=10); b.cyl((3.6, 6.9, 6.6), .16, 1.4, 'duz', 0x54584c, n=10)
    for x, y, z in ((-5.6, -5, 2.9), (.4, -4, 2.9), (6.2, -3, 2.9), (-6.6, 6.4, 2.9), (2.4, 6, 2.9), (-1, -5, 6.1), (4.6, -6.6, 6.1), (-6, -3.4, 6.1), (0, 5.4, 6.1), (6.6, 7, 6.1), (-4, -4, -.4), (4, 1, -.4), (-4.2, 5.2, -.4)): b.lamba(x, y, z, k=8, r=10)
    return b


# ---------------- tarifle kurulan binalar ----------------
def K(z, h, m='badana', to=0xffffff, i=None, ti=0xe0d8c8, zm='tahta', zt=0xa89078, pen=(3.2, 1.1, .95, 2.3), kapi=(), bol=(), mer=(), esya=('ev', 8), alan=None, kabuk=None, acik=False, par=None, kapali=(), lamba=5.5, bm='badana', bt=0xd8d0c0, kalin=.26, dolap=.3):
    """bir katın tarifi. z: döşeme, h: duvar yüksekliği, pen: (aralık, en, alt, üst), kapi: [(yüz, x, en, alt, üst)], bol: bölme duvarları, mer: bir üst kata merdivenler [(x, y, yön, en)], acik: dam"""
    return dict(locals())
def pencereler(L, pen, dolu):
    if not pen: return []
    g, w, z0, z1 = pen; n = max(1, int((L - 1.4) / g)); o = []
    for i in range(n):
        x = (i - (n - 1) / 2) * L / n
        if all(abs(x - d[0]) > (d[1] + w) / 2 + .35 for d in dolu): o.append((x, w, z0, z1))
    return o
BOS = 0
def _kur(ad, W, D, tohum, kat, giris, cikis, t=.4, cati=None, dog=('tahta', 0xc8bca8), kep=None, kork=('tahta', 0x7a6650), basamak=('tahta', 0xa89078, 0), ek=None, lk=8, lc=0xffd9a0, silme=None, etek=0xa09a8e, hk='wood', bos=()):
    b = Ana(ad, W, D, tohum); b.dip = min(q['z'] for q in kat); b.damZ = max(q['z'] + (0 if q['acik'] else q['h']) for q in kat) - .05; gx, gw, gh, gtip, gm, gt = giris; cy, cx, cz, cw, ch, ctip, cm, ct = cikis; M_ = {}; b.bosalt(*bos)
    tam = (-W / 2 + .1, W / 2 - .1, -D / 2 + .1, D / 2 - .1)
    b.box((0, 0, b.dip - .44), (W + .1, D + .1, .45), 'beton', 0x908a7e, sub=2.4)
    for n, q in enumerate(kat):
        z = q['z']; delik = M_.get(n, []); q['mk'] = []
        b.kat(n, z, q['zm'], q['zt'], delik=[d for d, _ in delik], alt=None if n == 0 else dict(tugla='tahta', ftugla='beton').get(q['bm'], q['bm']), talt=dict(tugla=0x9a8468, ftugla=0xb8b0a4).get(q['bm'], q['bt']), kalin=q['kalin'], alan=q['alan'], surf='wood' if q['zm'] == 'tahta' else 'metal' if q['zm'] in ('sac', 'pas') else 'rock')
        for d, yon in delik: bosluk(b, d, z, *kork, ac=yon)
        for m in q['mer']:
            x, y, yon, en = m[:4]; h = n + 1 if len(m) < 5 else m[4]; r = b.merdiven(n if len(m) < 6 else m[5], x, y, yon, z, kat[h]['z'], en, basamak[0], basamak[1], boy=abs(kat[h]['z'] - z) * 1.2, dolu=not basamak[2], km=kork[0], kt=kork[1], hk='rock' if basamak[0] in ('beton', 'tas') else 'metal' if basamak[0] in ('sac', 'pas') else 'wood'); M_.setdefault(h, []).append((r, yon))
    for n, q in enumerate(kat):
        z, h = q['z'], q['h']; kap = list(q['kapi'])
        if abs(z) < .01: kap.append(('on', gx, gw, 0, gh))
        if abs(z - cz) < .01 and not q['acik']: kap.append((cy, cx, cw, 0, ch))
        if q['acik']:
            pm, pt, ph, pk = q['par'] or ('badana', 0xffffff, .9, .3); x0, x1, y0, y1 = q['alan'] or tam; e = pk / 2 - .1
            for yuz, u0, u1, f in (('on', x0, x1, lambda u: (u, y0 + e)), ('arka', x0, x1, lambda u: (u, y1 - e)), ('sol', y0, y1, lambda u: (x0 + e, u)), ('sag', y0, y1, lambda u: (x1 - e, u))):
                if yuz in q['kapali']: continue
                P = [u0]; [P.extend((c - w / 2, c + w / 2)) for y, c, w in sorted([(cy, cx, cw)] if abs(z - cz) < .01 else []) if y == yuz]; P.append(u1)
                for u, v in zip(P[::2], P[1::2]):
                    if v - u > .3: b.korkuluk(*f(u), *f(v), z + .05, h=ph, mat=pm, tint=pt, dolu=pk > .12, k=pk)
            continue
        w, d = q['kabuk'] or (W, D); o = {}
        for y in ('on', 'arka', 'sol', 'sag'):
            dl = [k[1:] for k in kap if k[0] == y]; o[y] = [(*k, '') for k in dl] + ([] if z < -.5 or y in q['kapali'] else pencereler(w if y in ('on', 'arka') else d - 2 * t, q['pen'], dl))
        dis = 'bduvar' if z < -.5 and q['m'] in ('badana', 'tugla', 'tas', 'oluklu') else q['m']
        b.cephe(z, h, t, dis, q['i'] or q['m'], q['to'], q['ti'], W=w, D=d, dog=dog, kepenk=kep, **o)
        if z < -.5 and isinstance(q['alan'], tuple): # mahzen binadan küçükse çevresi duvarla kapanır
            x0, x1, y0, y1 = q['alan']; Z = dict(z0=z, tout=q['ti'], tin=q['ti']); im = q['i'] or q['m']
            for kosul, p0, p1 in ((x0 > -w / 2 + .9, (x0 - .1, y0 - .1), (x0 - .1, y1 + .1)), (x1 < w / 2 - .9, (x1 + .1, y1 + .1), (x1 + .1, y0 - .1)), (y0 > -d / 2 + .9, (x0 - .1, y0 - .1), (x1 + .1, y0 - .1)), (y1 < d / 2 - .9, (x1 + .1, y1 + .1), (x0 - .1, y1 + .1))):
                if kosul: b.wall(p0, p1, h, .2, im, im, [], **Z)
        if silme and z > .5:
            for sg in (-1, 1): b.box((0, sg * (d / 2 + .04), z - .16), (w + .24, .16, .24), silme[0], silme[1], bev=0); b.box((sg * (w / 2 + .04), 0, z - .16), (.16, d, .24), silme[0], silme[1], bev=0)
        if q['bol']: b.bolme(z, h - .26, q['bm'], q['bt'], *q['bol'], t=.2)
    if kat[1]['z'] >= 0 or True: [b.box((sg * (W / 2 + .05), 0, -.5), (.14, D + .2, .95), 'bduvar', etek, sub=2) for sg in (-1, 1)]
    if cati: cati(b)
    b.gecis('giris', 'on', gx, 0, gw, gh, gtip, t, gm, gt); b.gecis('cikis', cy, cx, cz, cw, ch, ctip, t if not next(q for q in kat if abs(q['z'] - cz) < .01)['acik'] else .3, cm, ct)
    if ek: ek(b)
    b.yapisal = b.yuru(sus=True)
    if b.yapisal: b.rota = getattr(b, 'rota', []) + b.yolN[::2]
    if BOS: return b
    for n, q in enumerate(kat):
        A = q['alan'] or tam; A = A if isinstance(A, list) else [A]
        if q['esya'] and q['esya'][1]:
            for a in A: b.doldur(n, q['z'], max(2, round(q['esya'][1] / len(A))), q['esya'][0], (a[0] + t, a[1] - t, a[2] + t, a[3] - t), orta=q['dolap'])
        if not q['acik'] and q['lamba']:
            for a in A:
                nx, ny = max(1, round((a[1] - a[0]) / q['lamba'])), max(1, round((a[3] - a[2]) / q['lamba']))
                for i in range(nx):
                    for j in range(ny):
                        x, y = a[0] + (i + .5) * (a[1] - a[0]) / nx, a[2] + (j + .5) * (a[3] - a[2]) / ny
                        if q['kabuk'] and (abs(x) > q['kabuk'][0] / 2 - .4 or abs(y) > q['kabuk'][1] / 2 - .4): continue # açık güverteye lamba asılmaz
                        zz = q['z'] + min(q['h'], q.get('lh', 9)) - .85; b.lamba(x + .31, y + .17, zz, k=lk, r=9.5, c=lc, ip=.55)
    return b
def kur(*a, **k):
    """eşya yolu kapatırsa başka dizilişle yeniden dener"""
    for i in range(7):
        b = _kur(a[0], a[1], a[2], a[3] + i * 1000, *a[4:], **k)
        if b.yuru(): return b
    raise SystemExit('yol yok: ' + a[0])
def T(y, x0, x1, *o): return (x0, y, x1, y, list(o)) # enine bölme
def Y(x, y0, y1, *o): return (x, y0, x, y1, list(o)) # boyuna bölme
def besik(W, D, h, rise, mat='kiremit', tint=0xffffff, duvar='badana', dt=0xffffff, eks='x', delik=0, t=.4, inn=None):
    def f(b):
        b.besik(W, D, h, rise, mat, tint, eks=eks, delik=delik, over=.5)
        for sg in (-1, 1): b.kalkan(sg * ((W if eks == 'x' else D) / 2 - t / 2), D if eks == 'x' else W, h, rise, t, duvar, inn, dt, eks=eks)
    return f
def kazik(b, x, y, z, h, a=.22, m='tahta', c=0x7a6450): b.box((x, y, z), (a, a, h), m, c, hit='wood' if m == 'tahta' else 'metal', bev=0); b.block(x, y, a / 2, a / 2, z + h, 0, z)
YEP = ('ahsap', 'tahta', 0x7a6450); CEL = ('celik', 'duz', 0x3e443c)

def komuta():
    g = dict(m='bduvar', to=0xb2ada0, ti=0xc0bcae, zm='beton', zt=0x9e9a8e, bm='bduvar', bt=0xc0bcae, kalin=.3); P = (4.4, 1.2, 1.05, 1.75)
    def ek(b):
        b.box((0, -9.9, 6.15), (12, 1.6, .4), 'bduvar', 0xb0aca0, hit='rock'); [b.box((s * 8.9, y, 0), (.7, 1.5, 6), 'bduvar', 0xb0aca0, hit='rock') for s in (-1, 1) for y in (-8.2, 0, 8.2)]; b.cyl((-6, 6.5, 6.4), .09, 5.5, 'duz', 0x4a4e46); b.tabela('on', 4.6, 2.75, 1.9, .34, 0x4a4c42)
    return _komuta(g, P, ek)
def _komuta(g, P, ek): # ön yarıdan üst kata, üst kattan arka yarıya, oradan tünele inilir
    kt = [K(-3.3, 3.32, **{**g, 'to': 0x8c887c}, bol=[Y(0, -9, 9, (5, 1.8), (13.5, 1.8))], mer=[(6.7, 2, 'y-', 1.7)], esya=('asker', 10)), K(0, 3.2, **g, pen=P, bol=[T(2.6, -8, 8), Y(1.6, -9, 2.6, (4.4, 1.8), (9.6, 1.8))], mer=[(-6.9, -5.6, 'y+', 1.7), (-1.6, 7.4, 'x-', 1.7)], esya=('asker', 12)), K(3.2, 3.1, **g, pen=(3.4, 1.7, .95, 1.75), bol=[T(1.2, -8, 8, (4.6, 1.8), (12, 1.8))], mer=[(6.7, 3, 'y+', 1.6)], esya=('asker', 10)), K(6.3, 1, **g, acik=True, par=('bduvar', 0xb2ada0, .8, .4), esya=('dam', 6))]
    kt[0]['mer'] = [(6.7, 3.6, 'y+', 1.7)]
    return kur('komuta', 17, 19, 402, kt, (4.6, 1.9, 2.3, *CEL), ('arka', -3.5, -3.3, 2.0, 2.3, *CEL), t=.6, kork=('duz', 0x4a4e46), basamak=('beton', 0xa8a498, 0), ek=ek)
def gozetleme():
    g = dict(m='bduvar', to=0xb2ada0, ti=0xc0bcae, zm='beton', zt=0x9e9a8e, bm='bduvar', bt=0xc0bcae, kalin=.3)
    def ek(b): [b.box((0, -7.4 - i * .12, 4.05 + i * 3.2), (11, .6, .22), 'bduvar', 0xb0aca0) for i in (0, 1)]; b.cyl((4.6, 4.6, 9.7), .08, 6, 'duz', 0x4a4e46); b.box((0, -7.9, 9.2), (15, 1.4, .4), 'bduvar', 0xb0aca0, hit='rock')
    return kur('gozetleme', 14, 14, 403, [K(-3, 3.02, **{**g, 'to': 0x8c887c}, mer=[(4.9, -4.4, 'y+', 1.6)], esya=('asker', 7)), K(0, 3.2, **g, pen=(4, 1.2, 1.05, 1.75), bol=[T(1, -6.5, 6.5, (6.5, 1.8))], mer=[(-5.2, -.2, 'y-', 1.6)], esya=('asker', 7)), K(3.2, 3.2, **g, pen=(3.6, 2, .9, 1.75), bol=[Y(0, -6.5, 6.5, (8, 1.8))], mer=[(5.2, 0, 'y+', 1.6)], esya=('asker', 7)), K(6.4, 3.2, **g, pen=(3, 2, .9, 1.75), mer=[(-5.2, 0, 'y-', 1.6)], esya=('asker', 6)), K(9.6, 1, **g, acik=True, par=('bduvar', 0xb2ada0, .85, .4), esya=('dam', 5))],
        (0, 1.9, 2.3, *CEL), ('arka', 0, 9.6, 3, 2.1, 'telkapi', None, None), t=.55, kork=('duz', 0x4a4e46), basamak=('beton', 0xa8a498, 0), ek=ek)

# ---------------- 2. Anzio ----------------
def ciftlik():
    g = dict(m='tas', to=0xe8dcc8, i='badana', ti=0xe4d8c0, bm='badana', bt=0xe4d8c0)
    def ek(b): b.baca(4, 2, 5.6, 4.2); b.box((-5.6, -8.2, 0), (2.4, 1.1, .5), 'tas', 0xd8ccb8, hit='rock'); [kazik(b, x, -9.4, 0, 2.7) for x in (-1.6, 3.6)]; b.box((1, -8.5, 2.72), (6, 2.3, .1), 'kiremit', 0xffffff, (.14, 0, 0))
    return kur('ciftlik', 14, 15, 411, [K(-2.8, 2.82, **{**g, 'i': 'tas', 'zm': 'beton', 'zt': 0x8c8270, 'bm': 'tas', 'bt': 0xc8bca8}, bol=[Y(.5, -7, 7, (4, 1.8), (11, 1.8))], mer=[(-5.4, 5.6, 'y-', 1.6)], esya=('kiler', 10)), K(0, 3, **g, bol=[T(.6, -6.6, 6.6), Y(-1, -7, .6, (3.6, 1.6)), Y(1.6, .6, 7, (3, 1.6))], mer=[(5.6, -5.4, 'y+', 1.5), (5.6, 2, 'y+', 1.5)], esya=('ev', 9)), K(3, 2.7, **g, bol=[T(0, -6.6, 6.6, (4, 1.6)), Y(0, -7, 0, (3.4, 1.6))], esya=('ev', 8))],
        (1, 1.9, 2.3, *YEP), ('arka', 3.4, -2.8, 1.9, 2.2, *YEP), t=.45, cati=besik(14, 15, 5.7, 3.2, duvar='tas', dt=0xe8dcc8, t=.45), kep=0x5c6a4e, ek=ek)
def ahir():
    g = dict(m='tugla', to=0xf0e0d0, i='tugla', ti=0xe8d8c8)
    def ek(b):
        [kazik(b, x, y, .05, 3.15) for x in (-3, 3) for y in (-6, 0, 6)]
        for y in (-6, -3): b.bolme(0, 1.35, 'tahta', 0x9a7e5c, (-7, y, -3.6, y, []), (3.8, y, 7, y, []), t=.08)
    return kur('ahir', 15, 20, 412, [K(-2.6, 2.62, **{**g, 'zm': 'beton', 'zt': 0x8a8070}, alan=(-7.4, 1, 1, 9.9), mer=[(-6.3, 3.6, 'y+', 1.5)], esya=('kiler', 6)), K(0, 3.4, **{**g, 'zm': 'camur', 'zt': 0xa89478}, pen=(4, .9, 1.4, 2.2), mer=[(6.1, 3.2, 'y+', 1.6)], bol=[T(1.2, -7, 7, (8.4, 2.6, 0, 2.8))], esya=('ahir', 9)), K(3.4, 2.7, **g, zt=0x9a8060, pen=(4, .9, .8, 1.7), mer=[(-6.1, 2, 'y-', 1.5)], esya=('ahir', 9)), K(6.1, 0, **g, acik=True, kapali=('on', 'arka', 'sol', 'sag'), alan=(-7, 7, -9.5, -5.6), esya=('ahir', 3))],
        (0, 2.8, 2.7, 'ahsap', 'tahta', 0x6c5844), ('arka', 0, 3.4, 2.6, 2.2, 'ahsap', 'tahta', 0x6c5844), t=.45, cati=besik(15, 20, 6.1, 4.4, duvar='tugla', dt=0xf0e0d0, eks='y', t=.45), ek=ek)
def fabbrica():
    g = dict(m='tugla', to=0xe8c8b0, i='badana', ti=0xd8d0c0, zm='beton', zt=0xb0a89a)
    def ek(b): [b.box((x, -6.75, 0), (.7, .5, 10.4), 'tugla', 0xe8c8b0, sub=2) for x in (-6.2, -2.2, 2.2, 6.2)]; b.tabela('on', 0, 9.2, 4, .6, 0xc8c0b0)
    return kur('fabbrica', 13, 13, 413, [K(-2.8, 2.82, **{**g, 'to': 0x9a9488}, mer=[(-4.9, -4, 'y+', 1.5)], esya=('kiler', 6)), K(0, 3.4, **g, bol=[T(2.4, -6, 6, (6.4, 1.7))], mer=[(4.9, .4, 'y-', 1.6)], esya=('ev', 6)), K(3.4, 3.4, **g, bol=[Y(0, -6, 6, (3, 1.7), (9.4, 1.7))], mer=[(-4.9, -.4, 'y+', 1.6)], esya=('asker', 6)), K(6.8, 3.4, **g, bol=[T(-1, -6, 6, (5.6, 1.7))], mer=[(4.9, 4.6, 'y-', 1.6)], esya=('asker', 6)), K(10.2, 1, **g, acik=True, par=('tugla', 0xe8c8b0, .95, .35), esya=('dam', 5))],
        (0, 2, 2.4, *YEP), ('arka', 0, 10.2, 3, 2.1, 'telkapi', None, None), silme=('beton', 0xd8d0c0), ek=ek, basamak=('beton', 0xb0a898, 0), kork=('duz', 0x4a4c48), bos=[(-6.4, -3, -1.4, 1.9, 1), (-6.4, -3, -6.4, -3.6, 0)])

# ---------------- 3. Mandalay ----------------
AL, KI = 0xd8b060, 0xb05038
def kirma(b, z, w, d, h, w2, d2, mat, tint, n=5):
    """dört yana eğimli, içbükey Burma çatı kademesi: alttan w x d, üstte w2 x d2"""
    P = []
    for i in range(n + 1): u = i / n; k = 1 - (1 - u) ** 1.7; P.append((w / 2 + (w2 - w) / 2 * u, d / 2 + (d2 - d) / 2 * u, z + h * (1 - k) if False else z + h * u ** 1.45))
    for (a, c, y0), (e, f, y1) in zip(P, P[1:]):
        s0 = math.hypot(y1 - y0, a - e)
        for sg in (-1, 1):
            q = [(-sg * a, -sg * c, y0), (sg * a, -sg * c, y0), (sg * e, -sg * f, y1), (-sg * e, -sg * f, y1)]; m = max(1, round(a / 1.2))
            for r, uz, ic in ((0, a, e), (1, c, f)):
                for v in range(m):
                    u0, u1 = v / m * 2 - 1, (v + 1) / m * 2 - 1; g = lambda t, L, o, y: ((t * L * sg, -sg * o, y) if r == 0 else (sg * o, t * L * sg, y)); o0, o1 = (c, f) if r == 0 else (a, e)
                    b.face([V(g(u0, uz, o0, y0)), V(g(u1, uz, o0, y0)), V(g(u1, ic, o1, y1)), V(g(u0, ic, o1, y1))], [(u0 * uz / 2.4, y0 / 2), (u1 * uz / 2.4, y0 / 2), (u1 * ic / 2.4, y0 / 2 + s0 / 2), (u0 * ic / 2.4, y0 / 2 + s0 / 2)], mat, rgb(tint))
def tapinak_cati(b, z, W, D, kat=3, h=1.0):
    """pyatthat: üst üste çekilen, saçakları altın oymalı Burma çatısı ve sivri tepe"""
    H = h * 1.55; b.box((0, 0, z), (W + .6, D + .6, .12), 'tahta', 0xc8a078, hit='wood'); zz = z + .1
    for i in range(kat):
        k = (1 - i / (kat + .55)) ** 1.15; w, d = W * k + 1.9, D * k + 1.9; k2 = (1 - (i + 1) / (kat + .55)) ** 1.15; w2, d2 = W * k2 + .5, D * k2 + .5
        b.hitbox(M.Translation((0, 0, zz + H * .35)), (w - .8, d - .8, H * .6), 'wood'); b.box((0, 0, zz - .06), (w, d, .07), 'tahta', 0xa05038); kirma(b, zz, w, d, H * .72, w2, d2, 'oluklu', 0xb87858); b.box((0, 0, zz + H * .7), (w2 - .1, d2 - .1, H * .36), 'badana', 0xc86848)
        for sx in (-1, 1):
            for L, o, y in ((w, d, 0), (d, w, 1)):
                at = lambda u, v, e: (u, sx * v, e) if not y else (sx * v, u, e); r = (0, 0, y * PI / 2); b.box(at(0, o / 2, zz - .22), (L, .06, .3), 'duz', AL, r, bev=0); n = max(4, round(L / 1.1))
                for q in range(n): u = (q + .5) * L / n - L / 2; b.box(at(u, o / 2, zz + .06), (.34, .05, .34), 'duz', AL, (0, 0, r[2]), bev=0)
                b.box(at(0, (d2 if not y else w2) / 2 - .02, zz + H * .92), ((w2 if not y else d2), .06, .12), 'duz', AL, r, bev=0)
            for sy in (-1, 1): b.cyl((sx * (w / 2), sy * (d / 2), zz - .1), .13, 1.0, 'duz', AL, (-sy * .42, sx * .42, 0), n=8, r2=.02)
        zz += H
    for r, r2, e in ((1.0, .8, .35), (.78, .5, .5), (.52, .4, .3), (.42, .16, 1.0), (.2, .02, 1.6)): b.cyl((0, 0, zz), r, e, 'duz', AL, n=14, r2=r2); zz += e
def tapinak_yuz(b, W, D, kz, kapi, h):
    """Burma tapınak cephesi: altın başlıklı yarım sütunlar, kırmızı pencere kuşağı, kapı üstünde kademeli alınlık"""
    n = max(2, round(W / 3.6)); xs = [-W / 2 + .2 + i * (W - .4) / n for i in range(n + 1)]
    for k, z in enumerate(kz):
        for x in xs:
            if abs(x) < 1.7 and not k: continue
            y = -D / 2 - .1; b.box((x, y, z + .05), (.46, .24, h - .5), 'badana', 0xfff4e0, bev=.02); b.box((x, y - .02, z + .05), (.6, .34, .34), 'badana', 0xc05840, bev=.02); b.box((x, y - .02, z + h - .55), (.62, .34, .3), 'duz', AL, bev=.02)
        b.box((0, -D / 2 - .06, z + h - .75), (W, .1, .16), 'duz', 0xa83c28, bev=0)
    for i in range(4): k = 1 - i * .24; b.box((0, -D / 2 - .34, 3.0 + i * .52), (3.9 * k, .5 - i * .06, .5), 'badana', 0xc05840 if i % 2 == 0 else 0xfff4e0, bev=.02); b.box((0, -D / 2 - .38, 3.44 + i * .52), (4.1 * k, .56 - i * .06, .1), 'duz', AL, bev=0)
    b.cyl((0, -D / 2 - .34, 5.05), .2, 1.1, 'duz', AL, n=10, r2=.02)
    for s in (-1, 1): b.box((s * 1.55, -D / 2 - .3, 0), (.5, .5, 3.0), 'badana', 0xfff4e0, bev=.02, hit='rock'); b.box((s * 1.55, -D / 2 - .3, 2.7), (.66, .62, .3), 'duz', AL, bev=.02); b.block(s * 1.55, -D / 2 - .3, .25, .25, 3)
def tepe():
    """Mandalay Tepesi'nin örtülü merdivenleri: üç seki, sütunlu tapınak odaları"""
    g = dict(m='badana', to=0xfff6e2, i='badana', ti=0xe8e0cc, zm='tas', zt=0xb8b4a0, bm='badana', bt=0xe8e0cc)
    def ek(b):
        tapinak_yuz(b, 15, 22, (0, 3.2, 6.4), 0, 3.1); [b.sutun(x, y, 3, .36, 'badana', rgb(0xd87858), True) for x in (-2.6, 2.6) for y in (-8, -4.6)]
        for s in (-1, 1): b.box((s * 3.4, -11.7, 0), (1.3, 1.8, 1.5), 'badana', 0xfff4e0, bev=.03, hit='rock'); b.cyl((s * 3.4, -11.7, 1.5), .5, 1.1, 'badana', 0xfff8ec, n=12, r2=.32, hit='rock'); b.cyl((s * 3.4, -11.7, 2.6), .34, .5, 'duz', AL, n=12, r2=.1)
    return kur('tepe', 15, 22, 421, [K(0, 3.2, **g, pen=(3.4, 1.2, .8, 2.4), bol=[T(1.6, -7, 7)], mer=[(-5.8, -4.6, 'y+', 1.9)], esya=('tapinak', 7), alan=(-7.4, 7.4, -10.9, 1.7)), K(3.2, 3.2, **g, pen=(3.4, 1.2, .8, 2.4), bol=[T(-5.8, -7, 7, (3.4, 1.9), (10, 1.9))], mer=[(5.8, 1.6, 'y+', 1.9)], esya=('tapinak', 9)), K(6.4, 3, **g, pen=(3, 1.2, .8, 2.3), bol=[T(1, -7, 7, (7, 2.4))], esya=('tapinak', 8))],
        (0, 2.4, 2.6, 'ahsap', 'tahta', 0x8a4a30), ('arka', 0, 6.4, 2.4, 2.4, 'ahsap', 'tahta', 0x8a4a30), t=.6, cati=lambda b: tapinak_cati(b, 9.4, 15, 22, 3), silme=('duz', AL), basamak=('tas', 0xc0bca8, 0), kork=('duz', 0xb08a48), ek=ek)
def pagoda():
    g = dict(m='badana', to=0xfff6e2, i='badana', ti=0xe8dcc0, zm='tas', zt=0xb0ac98, bm='badana', bt=0xe8dcc0)
    def cati(b):
        for w, z in ((18.6, 3.25), (13.6, 6.5)):
            for sx in (-1, 1): b.box((sx * (w / 2 + .3), 0, z), (1.2, w + 1.6, .14), 'oluklu', 0xa07850, (0, sx * .22, 0), hit='metal'); b.box((sx * (w / 2 + .85), 0, z - .28), (.07, w + 1.8, .3), 'duz', AL)
            b.box((0, -(w / 2 + .3), z), (w + 1.6, 1.2, .14), 'oluklu', 0xa07850, (.22, 0, 0), hit='metal'); b.box((0, -(w / 2 + .85), z - .28), (w + 1.8, .07, .3), 'duz', AL)
        tapinak_cati(b, 9.6, 11, 11, 3, 1.2)
    def ek(b):
        with b.yerde(0, 1.2, 0, esya=False): b.box((0, 0, .05), (3.4, 2, .9), 'tas', 0xe0d4b8, bev=.03, hit='rock'); b.cyl((0, 0, .95), .75, .5, 'duz', AL, n=16, hit='metal'); b.cyl((0, 0, 1.4), .5, .7, 'duz', AL, n=14, r2=.34); b.cyl((0, 0, 2.1), .24, .42, 'duz', AL, n=12, r2=.12); b.block(0, 0, 1.7, 1, 2)
        tapinak_yuz(b, 17, 18, (0, 3.3, 6.5), 0, 3.15); [b.sutun(x, y, 3.1, .34, 'badana', rgb(0xd87858), True) for x in (-4.4, 4.4) for y in (-5, 5)]
    return _pagoda(g, cati, ek)
def _pagoda(g, cati, ek):
    P = (3.6, 1.1, .8, 2.4)
    return kur('pagoda', 17, 18, 422, [K(-2.8, 2.82, **{**g, 'to': 0x9a9484, 'i': 'tas'}, mer=[(-6.9, -6.4, 'y+', 1.7), (-6.9, 2, 'y+', 1.7)], esya=('tapinak', 7)), K(0, 3.3, **g, pen=P, bol=[T(.2, -8, 8)], mer=[(6.9, 2, 'y+', 1.8)], esya=('tapinak', 8)), K(3.3, 3.2, **g, pen=P, bol=[Y(0, -8.5, 8.5, (5, 1.8), (13, 1.8))], mer=[(-6.9, 2, 'y-', 1.7)], esya=('tapinak', 8)), K(6.5, 3.1, **g, pen=(3, 1.1, .8, 2.3), esya=('tapinak', 7))],
        (0, 2.4, 2.6, 'ahsap', 'tahta', 0x8a4a30), ('arka', -3, 3.3, 2.2, 2.4, 'ahsap', 'tahta', 0x8a4a30), t=.5, cati=lambda b: (cati_sacak(b), tapinak_cati(b, 9.6, 17, 18, 4, 1.3)), silme=('duz', AL), basamak=('tas', 0xc0bca8, 0), kork=('duz', 0xb08a48), ek=ek)
def cati_sacak(b):
    for z in (3.1, 6.3):
        for sx in (-1, 1): b.box((sx * 9.1, 0, z), (1.5, 19.5, .12), 'oluklu', 0xa07850, (0, sx * .25, 0), hit='metal'); b.box((sx * 9.8, 0, z - .34), (.07, 19.7, .28), 'duz', AL)
        b.box((0, -9.6, z), (18, 1.5, .12), 'oluklu', 0xa07850, (.25, 0, 0), hit='metal'); b.box((0, -10.3, z - .34), (19.6, .07, .28), 'duz', AL)
def sur():
    """Mandalay Kalesi surunun kapı kulesi: tuğla burç, seyirdim yolu, ahşap köşk"""
    g = dict(m='tugla', to=0xe0a088, i='tugla', ti=0xd0a890, zm='tas', zt=0xa89c88, bm='tugla', bt=0xd0a890)
    def ek(b):
        for x in range(-9, 10, 2): b.box((x, -6.75, 7.4), (1.1, .5, 1.0), 'tugla', 0xe0a088, hit='rock')
        [kazik(b, x, y, 7.45, 3.1, .3, 'tahta', 0x9a5a3c) for x in (-3.4, 3.4) for y in (-3.2, 3.2)]; b.box((0, 0, 10.5), (8.6, 8.2, .16), 'tahta', 0x8a5a3c, hit='wood'); b.box((0, 0, 10.66), (8, 7.6, .5), 'oluklu', 0xa07850); b.box((0, 0, 11.16), (5, 4.6, .9), 'tahta', 0xa86a44); b.box((0, 0, 12.06), (5.8, 5.4, .3), 'oluklu', 0xa07850); b.cyl((0, 0, 12.3), .7, 2, 'duz', AL, n=12, r2=.05)
    return kur('sur', 20, 14, 423, [K(-2.8, 2.82, **g, mer=[(8.3, -4, 'y+', 1.6)], alan=(-2, 9.9, -6.9, 6.9), esya=('tapinak', 6)), K(0, 3.7, **g, pen=(5, .7, 1.1, 2.2), bol=[Y(-3.4, -6.4, 6.4, (3.4, 1.9), (10, 1.9)), Y(3.4, -6.4, 6.4, (8, 1.9))], mer=[(-8.3, 3.4, 'y-', 1.8)], esya=('asker', 9)), K(3.7, 3.7, **g, pen=(4, .7, 1, 2.1), bol=[Y(0, -6.4, 6.4, (6, 1.9))], mer=[(8.3, -3.4, 'y+', 1.7)], esya=('tapinak', 9)), K(7.4, 1, **g, acik=True, par=('tugla', 0xe0a088, .95, .4), esya=('dam', 7))],
        (0, 2.8, 2.9, 'ahsap', 'tahta', 0x6c4030), ('arka', 0, 7.4, 3, 2.1, 'telkapi', None, None), t=.7, basamak=('tas', 0xb8ac98, 0), kork=('tahta', 0x7a5840), ek=ek)

# ---------------- 4. Arnhem ----------------
TU = 0xe8b8a0
def ev_sirasi():
    """bitişik iki ev: soldakinden çıkılır, çatı arasındaki delikten sağdakine geçilip inilir"""
    g = dict(m='tugla', to=TU, i='badana', ti=0xd8d4c4); P = (2.9, 1.2, .85, 2.35)
    def ek(b):
        b.baca(-3.4, 0, 8.6, 3.2); b.baca(3.4, 0, 8.6, 3.2); b.moloz(0, 0, 1.2, 14, z=6); b.box((0, -8.1, 0), (.36, .3, 8.6), 'beton', 0xd8d4c8); b.box((3.6, -8.6, 0), (2, 1.2, .3), 'beton', 0xb8b4a8, hit='rock')
        for x in (-5.6, 5.6): b.box((x, -8.2, 5.86), (2.6, .5, .16), 'beton', 0xd8d4c8)
    return kur('ev_sirasi', 15, 16, 431, [K(0, 3, **g, pen=P, bol=[Y(0, -7.6, 7.6), T(-1, -7.1, 0, (3, 1.6)), T(1, 0, 7.1, (3.4, 1.6))], mer=[(-6.1, 1, 'y+', 1.5), (6.1, -1, 'y-', 1.5)], esya=('ev', 10)), K(3, 3, **g, pen=P, bol=[Y(0, -7.6, 7.6), T(1, -7.1, 0, (4.4, 1.6)), T(-.6, 0, 7.1, (3, 1.6))], mer=[(-6.1, -.8, 'y-', 1.5), (6.1, 1, 'y+', 1.5)], esya=('ev', 10)), K(6, 2.6, **{**g, 'i': 'tugla'}, pen=(5, 1, .7, 1.8), bol=[Y(0, -7.6, 7.6, (8, 2.2, 0, 2.3))], bm='tugla', esya=('kiler', 8), dolap=.5)],
        (-3.6, 1.6, 2.4, 'ahsap', 'tahta', 0x4a5c50), ('arka', 3.4, 0, 1.7, 2.4, 'ahsap', 'tahta', 0x4a5c50), cati=besik(15, 16, 8.6, 3.4, duvar='tugla', dt=TU, eks='x'), kep=None, silme=('beton', 0xd8d4c8), ek=ek)
def okul():
    g = dict(m='tugla', to=0xd8a890, i='badana', ti=0xd4d8c8, zm='parke', zt=0xb8a890)
    def ek(b): b.box((0, -9.5, 3.0), (5, 1.4, .3), 'beton', 0xd0ccc0, hit='rock'); [b.sutun(x, -9.9, 3, .3, 'beton', rgb(0xd0ccc0)) for x in (-2.2, 2.2)]; b.tabela('on', 0, 3.6, 3.4, .5, 0xd8d0b8); b.box((-4, -.6, 4.2), (2.4, .06, 1.1), 'duz', 0x20302a)
    return kur('okul', 17, 18, 432, [K(-2.9, 2.92, **{**g, 'zm': 'beton', 'zt': 0x8c867a}, bol=[T(0, -8, 8, (6, 1.8), (12, 1.8))], mer=[(-7, -2, 'y-', 1.6), (7, 1.6, 'y+', 1.6)], esya=('kiler', 9)), K(0, 3.4, **g, pen=(3, 1.5, .9, 2.6), bol=[T(.4, -8, 8), Y(-2.6, -8.5, .4, (4, 1.7))], mer=[(-7, 2.4, 'y+', 1.7)], esya=('ev', 9)), K(3.4, 3.4, **g, pen=(3, 1.5, .9, 2.6), bol=[T(-.6, -8, 8, (4, 1.7), (12, 1.7))], esya=('ev', 9))],
        (0, 2.2, 2.5, *YEP), ('arka', 3, 3.4, 2, 2.4, *YEP), cati=besik(17, 18, 6.8, 3.4, duvar='tugla', dt=0xd8a890, eks='x'), silme=('beton', 0xd0ccc0), ek=ek, basamak=('beton', 0xb0a898, 0), kork=('duz', 0x3c443e))
def rampa_evi():
    g = dict(m='tugla', to=TU, i='badana', ti=0xd8ccb8); P = (2.9, 1.2, .85, 2.35)
    def ek(b): b.moloz(4, -8.4, 1.6, 26, h=.5); b.box((0, 8.0, 5.4), (9, 1.2, .5), 'beton', 0xc0bcb0, hit='rock')
    return kur('rampa_evi', 15, 15, 433, [K(-2.7, 2.72, **{**g, 'zm': 'beton', 'zt': 0x8c867a}, mer=[(5.9, 0, 'y+', 1.5)], esya=('kiler', 7)), K(0, 3.2, **g, pen=P, bol=[T(-.6, -7, 7, (8, 1.7))], mer=[(-5.9, 1, 'y+', 1.5)], esya=('ev', 9)), K(3.2, 3.2, **g, pen=P, bol=[Y(0, -7, 7, (4, 1.7), (11, 1.7))], mer=[(5.9, .4, 'y-', 1.5)], esya=('ev', 9)), K(6.4, 2.9, **g, pen=P, bol=[T(0, -7, 7, (5, 1.7))], esya=('asker', 8))],
        (0, 1.9, 2.4, 'ahsap', 'tahta', 0x4a5c50), ('arka', 0, 6.4, 2.4, 2.4, 'agir', 'tahta', 0x5a5448), cati=besik(15, 15, 9.3, 3.2, duvar='tugla', dt=TU, eks='x', delik=.12), silme=('beton', 0xd8d4c8), ek=ek)

# ---------------- 5. Saint-Nazaire ----------------
def boru(b, x, y0, y1, z, r=.32, c=0x5c6a62):
    b.cyl((x, y1, z), r, y1 - y0, 'duz', c, (PI / 2, 0, 0), n=14, hit='metal'); [b.cyl((x, y + .06, z), r + .08, .12, 'duz', c, (PI / 2, 0, 0), n=14) for y in (y0 + .2, (y0 + y1) / 2, y1 - .2)]
def pompa():
    """Normandie havuzunun pompa binası: yer üstü motor salonu, altında iki pompa katı"""
    g = dict(m='bduvar', to=0xb8b4a8, ti=0xb0b4a8, zm='beton', zt=0x9a988c, bm='bduvar', bt=0xb0b4a8, kalin=.3)
    def pmp(b, x, y, z):
        with b.yerde(x, y, z, esya=False): b.cyl((0, 0, .05), 1.0, .5, 'duz', 0x48544c, n=18, hit='metal'); b.cyl((0, 0, .55), .8, 1.1, 'duz', 0x5c6a5e, n=18, r2=.55, hit='metal'); b.cyl((0, 0, 1.65), .3, 1.2, 'duz', 0x34383a, n=12); b.block(0, 0, .95, .95, 1.8)
    def ek(b): [pmp(b, x, y, -7) for x, y in ((-4.4, -5), (4.4, -5), (4.4, 5.4))]; [pmp(b, x, y, 0) for x, y in ((3.6, -6), (-2.6, 5.6))]; boru(b, -9, -2.4, 10, -4.4); boru(b, 9, -10, 2.8, -4.4); boru(b, 0, -10.4, 10.4, -.95, .26); [b.box((x, -11.2, 0), (.8, .5, 5), 'bduvar', 0xb8b4a8, sub=2) for x in (-9.4, -4, 4, 9.4)]; b.tabela('on', 0, 3.5, 5, .6, 0xc8c4b4)
    return kur('pompa', 20, 22, 441, [K(-7, 3.52, **g, bol=[Y(0, -10.4, 10.4, (4, 2), (17, 2))], mer=[(-8.4, -3, 'y-', 1.8), (8.4, 7.4, 'y-', 1.8)], esya=('fabrika', 9)), K(-3.5, 3.52, **g, bol=[T(0, -9.4, 9.4), Y(-3, 0, 10.4, (6, 1.9)), Y(3, -10.4, 0, (5, 1.9))], mer=[(8.4, -3, 'y-', 1.8), (-8.4, 1.6, 'y+', 1.8)], esya=('fabrika', 9)), K(0, 4.6, **g, pen=(4, 1.8, 1.4, 3.4), bol=[T(.6, -9.4, 9.4)], esya=('fabrika', 9)), K(4.6, .8, **g, acik=True, par=('bduvar', 0xb8b4a8, .5, .35), esya=None)],
        (0, 3, 3, 'celik', 'duz', 0x46504c), ('arka', 4, 0, 2.6, 2.8, 'celik', 'duz', 0x46504c), t=.6, dog=('duz', 0x4a544e), basamak=('sac', 0x8a8c84, 1), kork=('duz', 0x5a6056), ek=ek, lc=0xffe0b0, lk=9)
def tekne(b, yol, uc, D=13.2, L0=6.05, zd=3.1):
    """geminin orta bölümünden uca uzanan gövde: sac bordalar, küpeşte, güverte. yol: +1 baş, -1 kıç"""
    n = 12; P = []
    for i in range(n + 1):
        u = i / n; x = L0 + (uc - L0) * (1 - (1 - u) ** 1.25); q = (x - L0) / (uc - L0); y = D * (1 - q ** 2.3) if yol > 0 else D * max(0, 1 - q ** 3.2) ** .6; P.append((x * yol, y, D * (1 - q ** 1.7) * (1 - .1 * q) if yol > 0 else y * (1 - .22 * q), zd + (2.5 if yol > 0 else 1.3) * q * q))
    KO, KI_, GR = 0x3c484e, 0x7e3a2c, 0xb4bab0
    for (x0, y0, a0, z0), (x1, y1, a1, z1) in zip(P, P[1:]):
        for sg in (-1, 1):
            k = lambda x, y, a, z, t: V((x, sg * (a + (y - a) * min(1, max(0, (t + 1) / (z + 2.05)))), t)); L = math.hypot(x1 - x0, y1 - y0)
            def lev(z0a, z0b, z1a, z1b, tint, ters=False, m='duz'):
                q = [k(x0, y0, a0, z0, z0a), k(x1, y1, a1, z1, z0b), k(x1, y1, a1, z1, z1b), k(x0, y0, a0, z0, z1a)]; uv = [(x0 / 2.4, z0a / 2.4), (x1 / 2.4, z0b / 2.4), (x1 / 2.4, z1b / 2.4), (x0 / 2.4, z1a / 2.4)]
                if (sg > 0) == (yol > 0): q.reverse(); uv.reverse()
                if ters: q.reverse(); uv.reverse(); q = [p - V((0, sg * .09, 0)) for p in q]
                b.face(q, uv, m, rgb(tint))
            lev(-1, -1, .9, .9, KI_); lev(.9, .9, z0, z1, KO); lev(z0, z1, z0 + 1.05, z1 + 1.05, KO); lev(z0, z1, z0 + 1.05, z1 + 1.05, GR, True)
            c = V(((x0 + x1) / 2, sg * (y0 + y1) / 2, 0)); rz = math.atan2(sg * (y1 - y0), x1 - x0); b.box((c.x, c.y, (z0 + z1) / 2 + 1.02), (L + .06, .2, .09), 'duz', 0xc8c8bc, (0, -math.atan2(z1 - z0, L) * (1 if x1 > x0 else -1), rz), bev=0); b.hitbox(M.Translation((c.x, c.y, (z0 + z1) / 2 - .4)) @ M.Rotation(rz, 4, 'Z'), (L, .14, 3.6 + (z0 + z1) / 2 - 1.2), 'metal'); b.block(c.x, c.y, L / 2, .2, 4, rz)
            if 1.2 < y1 and L > 1.4: p = k((x0 + x1) / 2, (y0 + y1) / 2, (a0 + a1) / 2, (z0 + z1) / 2, 2.1); b.cyl((p.x, p.y, p.z), .24, .07, 'duz', 0x9a8a5a, (-sg * PI / 2, 0, 0), n=12); b.cyl((p.x, p.y + sg * .05, p.z), .17, .05, 'isik', 0xffd9a0, (-sg * PI / 2, 0, 0), n=10)
        q = [V((x0, -y0 + .08, z0)), V((x1, -y1 + min(.08, y1), z1)), V((x1, y1 - min(.08, y1), z1)), V((x0, y0 - .08, z0))]; uv = [(p.x / 2, p.y / 2) for p in q]
        if yol < 0: q.reverse(); uv.reverse()
        b.face(q, uv, 'tahta', rgb(0x8a7a64))
    g = lambda x: zd + (2.5 if yol > 0 else 1.3) * ((x - L0) / (uc - L0)) ** 2
    for x, w in ((12.5, 6.5), (22.5, 5)): b.box((x * yol, 0, g(x) - .1), (w, 9, 1.0), 'duz', 0x5a6266, bev=.04, hit='metal'); b.box((x * yol, 0, g(x) + .9), (w + .2, 9.2, .16), 'cuval', 0x6c6a54)
    x = 17.4 * yol; z = g(17.4); b.cyl((x, 0, z), .3, 10.5, 'duz', 0xa8905c, n=12, r2=.2, hit='metal'); b.box((x, 0, z + 7.6), (.3, 5, .22), 'duz', 0xa8905c, bev=0)
    for sg in (-1, 1): b.cyl((x + .5, sg * 1.2, z + 1), .11, 8.5, 'duz', 0xa8905c, (-sg * .5, .55 * sg, 0), n=8); b.box((x, sg * 3.4, z), (1.1, 1.3, .9), 'duz', 0x4a5456, bev=.03, hit='metal'); b.cyl((x + 2.4 * yol, sg * 5.6, z), .26, 1.7, 'duz', GR, n=12); b.cyl((x + 2.4 * yol, sg * 5.6, z + 1.6), .3, .75, 'duz', GR, (0, 1.2 * yol, 0), n=12, r2=.52)
    if yol > 0: b.box((uc - 5, 0, g(uc - 5)), (1.6, 3, 1), 'duz', 0x4a5456, bev=.04); b.cyl((uc - 1.6, 0, g(uc - 1.6)), .09, 4, 'duz', GR, n=8)
    else: b.box((-uc + 8, 0, g(uc - 8)), (5, 9, 2.5), 'duz', 0xc4c8c0, bev=.05, hit='metal'); b.cyl((-uc + 2, 0, g(uc - 2)), .07, 4.4, 'duz', GR, (0, -.25, 0), n=8)
def gemi():
    """kuru havuza alınmış yük gemisi: bordadan makine dairesine, oradan kamaralara, köprüüstüne ve güverteye"""
    g = dict(m='duz', to=0x4a5358, i='duz', ti=0xb8beb0, zm='sac', zt=0x8a8c88, bm='duz', bt=0xb4bab0, kalin=.16)
    def ek(b):
        for s in (-1, 1):
            b.box((s * 6.6, 14.6, -3), (.3, 3.6, 7.2), 'pas', 0x9a7468, (0, 0, s * .3), sub=2, hit='metal'); b.box((s * 6.15, 0, -3.0), (.3, 26, 3), 'pas', 0x9a6458, sub=2, hit='metal')
        b.cyl((0, 3.4, 9.4), 1.15, 3.6, 'duz', 0x2c2e30, (.1, 0, 0), n=18, hit='metal'); b.cyl((0, 3.05, 12), 1.18, .6, 'duz', 0x8a3228, (.1, 0, 0), n=18); b.cyl((0, -9.6, 3.4), .16, 9, 'duz', 0x8a7a5a, n=10); b.cyl((0, -9.4, 6), .09, 6.4, 'duz', 0x8a7a5a, (-1.0, 0, .7), n=8)
        with b.yerde(0, 2, -3, esya=False): b.box((0, 0, .05), (2.2, 5.4, 1.2), 'duz', 0x55645a, bev=.03, hit='metal'); [b.cyl((0, y, 1.2), .5, .9, 'duz', 0x6a766c, n=14, hit='metal') for y in (-2, -.7, .7, 2)]; b.block(0, 0, 1.1, 2.7, 2)
        for s in (-1, 1): b.box((s * 6.6, -3, 5.4), (1.5, 5, .7), 'tahta', 0xc8c4b8, bev=.05, hit='wood')
        tekne(b, 1, 37); tekne(b, -1, 33)
        for x0, x1, sg in ((-6.05, -3.15, -1), (-.85, 6.05, -1), (-6.05, -4.75, 1), (-2.45, 6.05, 1)): b.box(((x0 + x1) / 2, sg * 13.03, -.4), (x1 - x0, .06, 1.3), 'duz', 0x7e3a2c, bev=0)
    P = (3, .55, 1.3, 1.85); U = {**g, 'to': 0xc4c8c0}
    return kur('gemi', 12, 26, 442, [K(-3, 3.02, **g, bol=[T(-4.6, -5.8, 5.8, (3, 1.6)), T(7, -5.8, 5.8, (8, 1.6))], mer=[(-4.8, 2, 'y+', 1.4)], esya=('fabrika', 7), pen=None), K(0, 3.1, **{**g, 'to': 0x3c484e}, pen=P, bol=[T(3, -5.8, 5.8), T(-4, -5.8, 5.8, (6, 1.7)), Y(-1.6, 3, 12.8, (7.6, 1.5))], mer=[(4.8, 5, 'y+', 1.4), (4.8, -8.4, 'y+', 1.4)], esya=('fabrika', 8)), K(3.1, 3, **U, pen=(3.2, .8, 1.1, 1.9), bol=[T(0, -5.8, 5.8, (4, 1.6)), Y(0, 0, 9, (6, 1.5))], mer=[(-4.8, -2, 'y-', 1.4)], esya=('asker', 9), kabuk=(12, 26)), K(6.1, 2.9, **U, kabuk=(12, 12), pen=(2.6, 1.5, 1, 1.9), kapi=[('arka', 3, 1.6, 0, 2.2), ('on', -4.6, 1.6, 0, 2.2)], esya=('asker', 5), alan=(-5.9, 5.9, -12.9, 12.9)), K(9.0, .8, **g, acik=True, par=('sac', 0xb4bab0, .5, .1), alan=(-6, 6, -6, 6), esya=None)],
        (-2, 2, 2.3, 'celik', 'duz', 0x5a6266), ('arka', -3.6, 0, 2, 2.3, 'celik', 'duz', 0x5a6266), t=.22, dog=('duz', 0x8a7a48), basamak=('sac', 0x7a7c78, 1), kork=('duz', 0xb4bab0), ek=ek, lk=7)
def us_binasi():
    g = dict(m='bduvar', to=0xaca89c, ti=0xb8b4a8, zm='beton', zt=0x9a968a, bm='bduvar', bt=0xb8b4a8, kalin=.4)
    def ek(b):
        [b.box((x, -11.3, 0), (1.2, .8, 8.6), 'bduvar', 0xaca89c, sub=2, hit='rock') for x in (-9, -3.2, 3.2, 9)]; b.box((0, -11.7, 7.6), (20.6, 1.6, .9), 'bduvar', 0xa8a498, sub=2, hit='rock')
        with b.yerde(5, -3, 8, esya=False): b.cyl((0, 0, .05), 1.5, .3, 'duz', 0x48504a, n=18, hit='metal'); b.box((0, 0, .35), (.7, 1.3, .7), 'duz', 0x4c5650, hit='metal'); b.cyl((0, -.3, 1), .07, 2.4, 'duz', 0x34383a, (1.2, 0, 0), n=10); b.block(0, 0, .9, .9, 1.4)
    return kur('us_binasi', 20, 22, 443, [K(-3.4, 3.42, **g, mer=[(8.3, -8, 'y+', 1.8)], bol=[T(0, -9.4, 9.4, (5, 1.9), (13, 1.9))], esya=('fabrika', 9)), K(0, 4, **g, pen=(5, 1.6, 1.4, 2.3), bol=[T(1, -9.4, 9.4, (5, 2.4, 0, 2.6)), Y(0, 1, 10.4, (6, 2))], mer=[(8.3, 2.6, 'y+', 1.8)], esya=('fabrika', 10)), K(4, 4, **g, pen=(5, 1.6, 1.2, 2.1), bol=[Y(0, -10.4, 10.4, (4, 2), (16, 2)), T(0, -9.4, 0, (4, 1.9))], mer=[(-8.3, -1.4, 'y-', 1.8)], esya=('asker', 10)), K(8, 1, **g, acik=True, par=('bduvar', 0xaca89c, .9, .45), esya=('dam', 8))],
        (0, 3, 3, 'celik', 'duz', 0x46504c), ('arka', 0, 8, 3.4, 2.1, 'telkapi', None, None), t=.7, basamak=('beton', 0xa8a498, 0), kork=('duz', 0x4c5450), ek=ek, lk=9)

# ---------------- 6. Stalingrad ----------------
FT = 0xd8b0a0
def dokumhane():
    """Kızıl Ekim'in döküm salonu: ocaklar, asma kat, altında kablo bodrumu"""
    g = dict(m='ftugla', to=FT, ti=0xc8b0a4, zm='beton', zt=0x8c8478, bm='ftugla', bt=0xc8b0a4)
    def ek(b):
        for x, y in ((-5, -5), (5, -4)):
            with b.yerde(x, y, 0, esya=False): b.box((0, 0, .05), (3.4, 3.4, 1.5), 'ftugla', 0xb0988c, hit='rock', sub=1.5); b.cyl((0, 0, 1.55), 1.4, 1.5, 'pas', 0xa08878, n=18, r2=1.0, hit='metal'); b.cyl((0, 0, 3), .6, 5.2, 'pas', 0x8c7870, n=14, hit='metal'); b.box((0, -1.72, .5), (1, .08, .7), 'isik', 0xff6a20); b.lamps.append([0, -2.3, 1.1, 0xff7a30, 8, 9, .8]); b.block(0, 0, 1.75, 1.75, 3.2)
        with b.yerde(2, 6, 0, esya=False): b.cyl((0, 0, .5), .8, 1.3, 'pas', 0x988478, n=16, r2=1.0, hit='metal'); b.block(0, 0, .95, .95, 1.8)
        [kazik(b, x, y, .05, 4, .32, 'pas', 0x907c70) for x in (-7.4, 7.4) for y in (-9, -1.4, 6)]; b.moloz(-3, 9, 2, 30, 'ftugla'); b.baca(9, 9, 8.4, 7, 'ftugla', 1.6, rgb(FT))
    A = [(-11.9, -7, -11.9, 11.9), (7, 11.9, -11.9, 11.9), (-7, 7, 8, 11.9), (-7, 7, -2, 0)]
    return _dokumhane(g, ek, A)
def _dokumhane(g, ek, A):
    def cev(b): # asma katın iç kenarı, üst duvar sırası
        for q in ((-7, -11.4, -7, -2), (-7, 0, -7, 8), (7, -11.4, 7, -2), (7, 0, 7, 8), (-7, 8, 7, 8), (-7, -2, 7, -2), (-7, 0, 7, 0)): b.korkuluk(*q, 4.25, mat='duz', tint=0x5c544c)
        b.besik(24, 24, 8.4, 3.6, 'oluklu', 0xb0a098, eks='y', delik=.1, surf='metal', mertek=3, alt='pas', tm=0x907c70); [b.kalkan(sg * 11.75, 24, 8.4, 3.6, .5, 'ftugla', None, FT, eks='y') for sg in (-1, 1)]; ek(b)
    return kur('dokumhane', 24, 24, 451, [K(-3.2, 3.22, **g, bol=[Y(0, -11.5, 11.5, (6, 2), (17, 2))], mer=[(9.8, 3, 'y+', 1.8)], esya=('fabrika', 9)), K(0, 4.2, **g, pen=(4.4, 2.2, 1.2, 3.2), mer=[(-9.8, 1, 'y+', 1.8)], esya=('fabrika', 9)), K(4.2, 4.2, **g, alan=A, kalin=.3, pen=(4.4, 2.2, 1.2, 3.2), esya=('fabrika', 9), dolap=.1, kapi=[('arka', 0, 2.4, 0, 2.4)])],
        (0, 3.4, 3.2, 'kepenk', 'duz', 0x4a4844), ('arka', 6, 4.2, 2.4, 2.4, 'celik', 'duz', 0x4a4844), t=.5, dog=('duz', 0x4c4844), basamak=('sac', 0x807870, 1), kork=('duz', 0x5c544c), cati=cev, lk=9)
def vinc_yolu():
    g = dict(m='ftugla', to=FT, ti=0xc0aca0, zm='beton', zt=0x8a8276, bm='ftugla', bt=0xc0aca0)
    def cev(b):
        for s in (-1, 1): b.box((s * 6.4, 0, 7.3), (.4, 25, .5), 'pas', 0x907c70, hit='metal')
        b.box((0, 5, 7.8), (13.2, 1.3, .9), 'pas', 0xa08a5a, hit='metal'); b.box((2, 5, 7.2), (1.4, 1.6, .7), 'duz', 0x6a6040, hit='metal'); b.cyl((2, 5, 5.4), .05, 1.9, 'duz', 0x2c2a28, n=6)
        for q in ((-5.4, -12.4, -5.4, -1), (-5.4, 1.4, -5.4, 12.4), (5.4, -12.4, 5.4, -1), (5.4, 1.4, 5.4, 12.4), (-5.4, -1, 5.4, -1), (-5.4, 1.4, 5.4, 1.4)): b.korkuluk(*q, 4.25, mat='duz', tint=0x5c544c)
        b.besik(20, 26, 9, 3, 'oluklu', 0xb0a098, eks='y', delik=.14, surf='metal', mertek=3, alt='pas', tm=0x907c70); [b.kalkan(sg * 12.75, 20, 9, 3, .5, 'ftugla', None, FT, eks='y') for sg in (-1, 1)]; [kazik(b, x, y, .05, 4, .3, 'pas', 0x907c70) for x in (-5.6, 5.6) for y in (-9, -4.4, 4.6, 9)]; b.moloz(0, -6, 2, 30, 'ftugla', h=.6)
    A = [(-9.9, -5.4, -12.9, 12.9), (5.4, 9.9, -12.9, 12.9), (-5.4, 5.4, -1, 1.4)]
    return kur('vinc_yolu', 20, 26, 452, [K(-3, 3.02, **g, alan=(-9.9, 9.9, 0, 12.9), mer=[(0, 9.6, 'y-', 1.8)], esya=('fabrika', 6)), K(0, 4.2, **g, pen=(4.6, 2.2, 1.2, 3.2), bol=[T(.2, -9.4, 9.4)], mer=[(-8.2, -8, 'y+', 1.7), (8.2, 9, 'y-', 1.7)], esya=('fabrika', 11)), K(4.2, 4.8, **g, alan=A, kalin=.3, pen=(4.6, 2.2, 1.2, 3.4), esya=('fabrika', 8), dolap=.1)],
        (3, 3.4, 3.2, 'kepenk', 'duz', 0x4a4844), ('arka', -3, 0, 2.8, 2.8, 'agir', 'duz', 0x4a4844), t=.5, dog=('duz', 0x4c4844), basamak=('sac', 0x807870, 1), kork=('duz', 0x5c544c), cati=cev, lk=9)
def buro():
    g = dict(m='tugla', to=0xe0c0b0, i='badana', ti=0xb8b4a0); P = (3, 1.4, .9, 2.4)
    def ek(b): b.moloz(5, -3, 2.2, 36, h=.6, z=6.8); b.moloz(-4, -9.8, 2, 30, h=.7); [b.kalas(x, 3, 7, 4, .4 * x) for x in (-1, 1)]
    return kur('buro', 16, 18, 453, [K(-3, 3.02, **{**g, 'zm': 'beton', 'zt': 0x8a8276}, bol=[T(0, -7.6, 7.6, (4, 1.8), (12, 1.8))], mer=[(6.5, -2, 'y-', 1.6), (-6.5, 2, 'y+', 1.6)], esya=('kiler', 9)), K(0, 3.4, **g, pen=P, bol=[T(.8, -7.6, 7.6), Y(0, .8, 8.6, (5, 1.7))], mer=[(6.5, 2, 'y+', 1.6)], esya=('ev', 10)), K(3.4, 3.4, **g, pen=P, bol=[T(-1, -7.6, 7.6, (3, 1.7), (12, 1.7))], mer=[(-6.5, 1, 'y+', 1.6)], esya=('ev', 9)), K(6.8, 1, **g, acik=True, zm='beton', zt=0x9a9488, par=('tugla', 0xe0c0b0, 1, .4), esya=('dam', 6))],
        (0, 2, 2.4, *YEP), ('arka', 2, 6.8, 2.8, 2.1, 'telkapi', None, None), silme=('beton', 0xc0b8a8), ek=ek, basamak=('beton', 0xa89f90, 0), kork=('duz', 0x4a4844))

# ---------------- 7. Kasserine ----------------
KE = 0xf4d4a0
def kerpic():
    """dağ köyünün kerpiç evi: avlulu dam, üstte küçük oda"""
    g = dict(m='badana', to=KE, ti=0xe8d0a8, zm='kizil', zt=0xa8c49c, bm='badana', bt=0xe8d0a8); P = (3.6, .8, 1.1, 2.0)
    def ek(b):
        for z, w, y0 in ((2.75, 16, -8), (5.75, 16, -8)): [b.cyl((x, y0 + .3, z), .08, .9, 'tahta', 0x7a6048, (PI / 2, 0, 0), n=8) for x in [i * 1.1 - 7 for i in range(14)]]
        b.box((-5.6, -8.6, 0), (3, 1, .5), 'badana', KE, bev=.05, hit='rock'); b.cyl((5.6, -8.9, 0), .4, .9, 'duz', 0xa86038, n=14, r2=.28, hit='rock')
    return kur('kerpic', 16, 16, 461, [K(-2.6, 2.62, **{**g, 'to': 0xc8b088}, mer=[(-6.4, 0, 'y+', 1.5)], esya=('kiler', 6), alan=(-7.9, 3, -5, 7.9)), K(0, 3, **g, pen=P, bol=[T(-1.2, -7.6, 7.6, (10, 1.7)), Y(-1.6, -7.6, -1.2, (3.4, 1.7))], mer=[(6.4, 2, 'y+', 1.5)], esya=('ev', 8)), K(3, 3, **g, pen=P, bol=[T(.6, -7.6, 7.6, (3.4, 1.7), (11, 1.7))], mer=[(-6.4, -1.6, 'y-', 1.5)], esya=('ev', 7)), K(6, 1, **g, acik=True, par=('badana', KE, .8, .35), esya=('dam', 6))],
        (1.6, 1.8, 2.3, 'ahsap', 'tahta', 0x5c7a80), ('arka', -2, 3, 1.9, 2.3, 'ahsap', 'tahta', 0x5c7a80), t=.5, basamak=('tas', 0xe0c8a0, 0), kork=('tahta', 0x8a6c4c), dog=('tahta', 0x6a8a90), ek=ek)
def maden():
    """dağın içine inen kurşun madeni: iki galeri ve arka yamaca açılan alt ağız"""
    g = dict(m='tas', to=0xd8b088, i='kaya', ti=0xc8a47c, zm='kizil', zt=0x98ae88, bm='kaya', bt=0xc8a47c, kalin=.4)
    def ek(b):
        for z in (-6.4, -3.2, 0):
            for y in (-9, -5, -.2, 4.6, 9):
                for x in (-7.9, -2.6, 2.6, 7.9): kazik(b, x, y, z + .05, 2.62, .22)
                for x in (-5.25, 5.25): b.box((x, y, z + 2.6), (5.7, .24, .24), 'tahta', 0x7a6450, hit='wood')
        for z, x in ((-6.4, 0), (-3.2, 0)):
            [b.box((x + s * .35, 0, z + .05), (.07, 22, .08), 'pas', 0x907c70) for s in (-1, 1)]; [b.box((x, y * 1.2 - 10, z + .05), (1.1, .2, .04), 'tahta', 0x6c5644) for y in range(17)]
        b.box((0, -12.4, 2.8), (8, 1, .5), 'tahta', 0x7a6450, hit='wood'); b.tabela('on', 0, 3.4, 3, .5, 0x8a6c4c)
    return kur('maden', 17, 24, 462, [K(-6.4, 3.22, **g, bol=[T(1, -8, 8, (4, 2), (13, 2))], mer=[(-6.6, -8, 'y+', 1.7)], esya=('kiler', 10)), K(-3.2, 3.22, **g, bol=[Y(-1.8, -11.5, 11.5, (5, 2), (18, 2)), T(0, -1.8, 8, (6, 2))], mer=[(6.6, 9, 'y-', 1.7)], esya=('kiler', 10)), K(0, 3.6, **g, pen=(6, .8, 1.4, 2.2), bol=[T(-3, -8, 8, (7, 2.4, 0, 2.5))], esya=('fabrika', 9))],
        (0, 2.6, 2.6, 'ahsap', 'tahta', 0x7a6048), ('arka', 0, -6.4, 2.4, 2.4, 'agir', 'tahta', 0x7a6048), t=.6, cati=besik(17, 24, 3.6, 2.4, 'oluklu', 0xc8a080, 'tahta', 0xb09070, eks='y', delik=.05), basamak=('tahta', 0x9a8060, 0), ek=ek)
def karakol():
    g = dict(m='tas', to=0xf0d4a8, i='badana', ti=0xe8d4b0, zm='tas', zt=0xc8ac84, bm='badana', bt=0xe8d4b0)
    def ek(b):
        for x in range(-8, 9, 2): b.box((x, -8.75, 7.7), (1, .5, .7), 'tas', 0xf0d4a8, hit='rock')
        for s in (-1, 1): b.cyl((s * 8.6, -8.6, 0), 1.7, 8.6, 'tas', 0xe8cca0, n=18, hit='rock')
        b.cyl((-6, 6, 6.85), .08, 6, 'duz', 0x4c4a44)
    return kur('karakol', 18, 18, 463, [K(-2.8, 2.82, **{**g, 'to': 0xb89c78}, mer=[(7.3, -1, 'y+', 1.7)], esya=('kiler', 7), alan=(-2, 8.9, -8.9, 8.9)), K(0, 3.4, **g, pen=(4, .8, 1.1, 2.1), bol=[T(-2.2, -8.5, 8.5, (9, 2)), Y(1.8, -8.5, -2.2, (3, 1.8))], mer=[(-7.3, 1.4, 'y+', 1.7)], esya=('asker', 10)), K(3.4, 3.4, **g, pen=(4, .8, 1.0, 2.0), bol=[Y(0, -8.5, 8.5, (4, 1.9), (13, 1.9))], mer=[(7.3, .4, 'y-', 1.7)], esya=('asker', 9)), K(6.8, 1, **g, acik=True, par=('tas', 0xf0d4a8, .95, .4), esya=('dam', 7))],
        (0, 2.4, 2.6, 'ahsap', 'tahta', 0x6c5440), ('arka', 0, 6.8, 3, 2.1, 'telkapi', None, None), t=.6, basamak=('tas', 0xd8bc94, 0), kork=('tahta', 0x7a6048), ek=ek)

# ---------------- 8. Ardenler ----------------
def ahsap_cerceve(b, W, D, z0, h, c=0x5a4636, n=4):
    """Ardenler evlerinin çapraz ahşap iskeleti"""
    for sg in (-1, 1):
        for i in range(n + 1): b.box(((i / n - .5) * W, sg * (D / 2 + .03), z0), (.17, .09, h), 'tahta', c); b.box((sg * (W / 2 + .03), (i / n - .5) * D, z0), (.09, .17, h), 'tahta', c)
        for z in (z0, z0 + h - .17): b.box((0, sg * (D / 2 + .03), z), (W, .09, .17), 'tahta', c); b.box((sg * (W / 2 + .03), 0, z), (.09, D, .17), 'tahta', c)
def koy_evi():
    g = dict(m='tas', to=0xd8d4cc, i='badana', ti=0xd8ccb0); u = {**g, 'm': 'badana', 'to': 0xe8e4d8}
    def ek(b): ahsap_cerceve(b, 14, 15, 3, 2.9); b.baca(4.4, -2, 8.2, 3.4, 'tas'); [b.box((x, -8.4, 2.5), (2.6, 1.5, .1), 'tahta', 0x6c5644, (.3, 0, 0)) for x in (0,)]
    return kur('koy_evi', 14, 15, 471, [K(-2.7, 2.72, **{**g, 'i': 'tas', 'zm': 'beton', 'zt': 0x8c867c, 'bm': 'tas'}, bol=[T(-.6, -6.6, 6.6, (4, 1.8), (10, 1.8))], mer=[(5.6, 1.6, 'y+', 1.5)], esya=('kiler', 9)), K(0, 3, **g, pen=(3.2, 1, .95, 2.2), bol=[T(.2, -6.6, 6.6), Y(-1, -7, .2, (3.4, 1.6))], mer=[(-5.6, -5, 'y+', 1.5), (-5.6, 5.6, 'y-', 1.5)], esya=('ev', 9)), K(3, 2.9, **u, pen=(3.2, 1, .9, 2.1), bol=[T(.4, -6.6, 6.6), Y(1, .4, 7, (4, 1.6))], mer=[(5.6, -5, 'y+', 1.5), (5.6, 5.4, 'y-', 1.5)], esya=('ev', 8)), K(5.9, 2.1, **u, pen=(5, .9, .6, 1.5), kapali=('on', 'arka'), esya=('kiler', 6), lamba=7)],
        (1, 1.8, 2.3, *YEP), ('arka', -2, -2.7, 1.9, 2.2, *YEP), t=.45, cati=besik(14, 15, 8.0, 4.0, 'kiremit', 0x90949c, 'tahta', 0x8a7866, eks='x', t=.45), kep=0x4c5e58, ek=ek)
def kilise():
    """taş köy kilisesi: nef, mahzen (kripta) ve çan kulesi"""
    g = dict(m='tas', to=0xd4d0c8, i='badana', ti=0xdcd8cc, zm='tas', zt=0xa8a49c, bm='badana', bt=0xdcd8cc)
    def cev(b):
        b.besik(15, 26, 6.8, 4.4, 'kiremit', 0x80848c, eks='y', over=.4); b.kalkan(12.75, 15, 6.8, 4.4, .5, 'tas', 'badana', 0xd4d0c8, eks='y'); b.kalkan(-12.75, 15, 6.8, 4.4, .5, 'tas', 'badana', 0xd4d0c8, eks='y')
        for x0, y0, x1, y1 in ((-3.3, -12.9, 3.3, -12.9), (3.3, -12.9, 3.3, -7), (3.3, -7, -3.3, -7), (-3.3, -7, -3.3, -12.9)): b.wall((x0, y0), (x1, y1), 9, .5, 'tas', 'tas', [(3.3 if abs(x1 - x0) > 1 else 2.95, 1.3, 5.6, 8)], z0=6.8, tout=0xd4d0c8, tin=0xc8c4bc, st=1.6, dy=.4)
        b.box((0, -9.95, 15.75), (7.3, 6.6, .22), 'tas', 0xb8b4ac, hit='rock'); b.cyl((0, -9.95, 15.95), 4.0, 6.6, 'kiremit', 0x80848c, (0, 0, .3927), n=8, r2=.1, hit='wood', cap=False)
        b.box((0, -9.95, 22.2), (.12, .12, 1.7), 'duz', 0x3a3834); b.box((0, -9.95, 23), (.9, .12, .12), 'duz', 0x3a3834); b.cyl((0, -9.95, 11.6), .75, 1.1, 'duz', 0x8a6c3a, n=16, r2=.4)
        for s in (-1, 1): [b.box((s * 7.75, y, 0), (.8, .7, 4.6), 'tas', 0xc8c4bc, hit='rock') for y in (-4, 0, 4, 8)]
        with b.yerde(0, 9.6, 0, esya=False): b.box((0, 0, .05), (3, 1, 1), 'tas', 0xe0dcd0, bev=.02, hit='rock'); b.block(0, 0, 1.5, .5, 1.05); b.box((0, .9, 1.6), (.16, .1, 2.2), 'tahta', 0x5c4432); b.box((0, .9, 3), (1.3, .1, .16), 'tahta', 0x5c4432)
    return _kilise(g, cev)
def _kilise(g, cev):
    def cev2(b):
        cev(b)
        for q in ((-7, -4, -4.6, -4), (-4.6, -4, 7, -4), (-4.6, -4, -4.6, 4.4), (-4.6, 4.4, 7, 4.4)):
            if q[0] != -7: b.korkuluk(*q, 3.45, mat='tahta', tint=0x6c5442)
    return kur('kilise', 15, 26, 472, [K(-2.8, 2.82, **{**g, 'i': 'tas'}, bol=[T(3, -7, 7, (4, 1.9), (11, 1.9))], mer=[(6, 0, 'y-', 1.6), (6, 5, 'y+', 1.6)], esya=('kiler', 8), alan=(-7.4, 7.4, -7, 12.9)), K(0, 3.4, **g, pen=(3.8, 1.2, 1.3, 3.0), bol=[T(4.4, -7, 7), T(-7, -7, 7, (7, 2.6, 0, 2.8))], mer=[(1.7, -8.1, 'x+', 1.5)], esya=('kilise', 10)), K(3.4, 3.4, **g, pen=(3.8, 1.2, .8, 2.6), alan=[(-7.4, 7.4, -12.9, -4), (-7.4, -4.6, -4, 4.4), (-7.4, 7.4, 4.4, 12.9)], esya=('kilise', 7), dolap=.1, kapali=('on',))],
        (0, 2.4, 2.7, 'ahsap', 'tahta', 0x5c4432), ('arka', -3, 0, 1.9, 2.4, 'ahsap', 'tahta', 0x5c4432), t=.55, cati=cev2, basamak=('tas', 0xb8b4ac, 0), kork=('tahta', 0x6c5442), lk=9)
def depo_ciftligi():
    g = dict(m='tas', to=0xd0ccc4, i='tas', ti=0xc0bab0); u = {**g, 'm': 'tahta', 'to': 0x8a7866, 'i': 'tahta', 'ti': 0xa08c74}
    def ek(b): [kazik(b, x, y, .05, 3.1) for x in (-2.6, 2.6) for y in (-5, 5)]; b.kapi('sag', 4, 1.9, 2.2, .1, 'tahta', 0x5c4c3c)
    return kur('depo_ciftligi', 16, 18, 473, [K(-2.8, 2.82, **{**g, 'zm': 'beton', 'zt': 0x8c867c}, bol=[Y(0, -8.5, 8.5, (4, 1.9), (13, 1.9))], mer=[(-6.4, -5, 'y+', 1.6), (6.4, 4, 'y-', 1.6)], esya=('kiler', 9)), K(0, 3.2, **{**g, 'zm': 'beton', 'zt': 0x9a948a}, pen=(4, 1, 1.2, 2.1), bol=[Y(.4, -8.5, 8.5)], mer=[(6.4, -2.4, 'y-', 1.6)], esya=('ahir', 10)), K(3.2, 2.6, **u, pen=(4, 1, .8, 1.8), bol=[T(0, -7.4, 7.4, (4, 2), (11, 2))], esya=('ahir', 9))],
        (-3.6, 2.8, 2.6, 'ahsap', 'tahta', 0x6c5644), ('arka', -3, 3.2, 2.4, 2.1, 'ahsap', 'tahta', 0x6c5644), t=.4, cati=besik(16, 18, 5.8, 4.4, 'kiremit', 0x90949c, 'tahta', 0x8a7866, eks='y'), ek=ek)

# ---------------- 9. Berlin ----------------
def apartman():
    g = dict(m='badana', to=0xd8ccb4, ti=0xc8c0a8); P = (2.9, 1.2, .85, 2.4)
    def ek(b):
        b.box((-4.2, -9.6, 3.0), (3.4, 1.3, .2), 'beton', 0xc0b8a8, hit='rock'); b.korkuluk(-5.8, -10.2, -2.6, -10.2, 3.2, .9, 'duz', 0x3a3a38); b.moloz(5, -10, 2.4, 40, h=.8); b.moloz(4, 4, 2.4, 30, h=.6, z=9.6)
        for x, h in ((-8.3, 2.2), (-6.4, 1.4), (6.8, 1.8), (8.2, 2.8)): b.wall((x - .9, -8.8), (x + .9, -8.8), h, .4, 'badana', 'tugla', (), z0=10.4, tout=0xd8ccb4, solid=False)
    return kur('apartman', 18, 18, 481, [K(-3, 3.02, **{**g, 'i': 'tugla', 'zm': 'beton', 'zt': 0x8a8478, 'bm': 'tugla'}, bol=[T(0, -8.6, 8.6, (5, 1.8), (13, 1.8))], mer=[(7.4, 2, 'y+', 1.6)], esya=('kiler', 10)), K(0, 3.2, **g, pen=P, bol=[T(.4, -8.6, 8.6), Y(-2, -8.6, .4, (4, 1.7)), Y(1, .4, 8.6, (4, 1.7))], mer=[(-7.4, -1, 'y-', 1.6), (-7.4, 2.4, 'y+', 1.6)], esya=('ev', 10)), K(3.2, 3.2, **g, pen=P, kapi=[('on', -4.2, 1.6, 0, 2.3)], bol=[T(-.2, -8.6, 8.6), Y(2, -8.6, -.2, (5, 1.7)), Y(-1, -.2, 8.6, (5, 1.7))], mer=[(7.4, -7, 'y+', 1.6), (7.4, 7, 'y-', 1.6)], esya=('ev', 10)), K(6.4, 3.2, **g, pen=P, bol=[T(0, -8.6, 8.6, (4, 1.9), (12, 1.9))], mer=[(-7.4, 2, 'y+', 1.5)], esya=('ev', 8)), K(9.6, 1, **g, acik=True, zm='beton', zt=0x9a9488, par=('badana', 0xd8ccb4, .8, .4), esya=('dam', 5))],
        (0, 2.2, 2.6, 'ahsap', 'tahta', 0x4c4438), ('arka', 3, -3, 2, 2.3, 'celik', 'duz', 0x4a4e4c), silme=('beton', 0xb8b0a0), ek=ek, basamak=('beton', 0xa8a094, 0), kork=('duz', 0x3a3a38))
def istasyon():
    """U-Bahn istasyonu: gişe salonu, ara kat ve tünele açılan peron"""
    g = dict(m='badana', to=0xd0ccb8, i='beton', ti=0xc8d0c0, zm='beton', zt=0x9c988c, bm='beton', bt=0xc8d0c0, kalin=.34)
    def ek(b):
        [b.sutun(x, y, 3.2, .42, 'beton', rgb(0x7a9484)) for x in () for y in ()]
        for x in (-3.4, 3.4):
            for y in (-8, -3, 3, 8): kazik(b, x, y, -6.75, 3.1, .42, 'duz', 0x4e7060)
        b.box((0, -13.4, 3.5), (8, .3, .9), 'duz', 0x24458a); b.box((0, -13.6, 3.62), (7, .1, .6), 'duz', 0xe8e8e0); [b.box((s * 9.88 - s * .55, y, -4.9), (.06, 2.6, .7), 'duz', 0xe0ddd0) for s in (-1, 1) for y in (-7, 5)]
        with b.yerde(-4.4, -2.4, 0, esya=False): b.box((0, 0, .05), (3, 1.6, 1.1), 'tahta', 0x7a5c40, hit='wood'); b.box((0, 0, 1.15), (3, 1.6, 1.1), 'duz', 0x6a8078, hit='metal'); b.block(0, 0, 1.5, .8, 2.3)
    return kur('istasyon', 20, 26, 482, [K(-6.8, 3.42, **g, mer=[(-8, 9, 'y-', 2), (8, -8, 'y+', 2)], bol=[T(-10, -9.6, 9.6, (4, 2), (14, 2))], esya=('asker', 11)), K(-3.4, 3.42, **g, bol=[T(0, -9.6, 9.6, (4, 2.2), (15, 2.2))], mer=[(8, -1, 'y-', 2)], esya=('asker', 10)), K(0, 4, **g, pen=(3.8, 1.8, 1, 3), bol=[T(4, -9.6, 9.6, (10, 2.4))], esya=('asker', 10)), K(4, .8, **g, acik=True, par=('badana', 0xd0ccb8, .6, .35), esya=None)],
        (0, 3.2, 2.8, 'celik', 'duz', 0x4a5a50), ('arka', 0, -6.8, 4, 3, 'agir', 'beton', 0x8a867a), t=.4, dog=('duz', 0x4a5a50), basamak=('beton', 0xa8a498, 0), kork=('duz', 0x4a5a50), ek=ek, lk=9, lc=0xe8f0e0)
def cikis_binasi():
    g = dict(m='badana', to=0xc8bca8, i='beton', ti=0xc0c4b8, zm='beton', zt=0x9a968a, bm='beton', bt=0xc0c4b8); P = (3, 1.2, .85, 2.4)
    def ek(b): b.moloz(4, 5, 2, 30, h=.6, z=6.8); [b.kalas(x, 2, 7, 5, .5 * x) for x in (-1, 1.4)]
    return kur('cikis_binasi', 17, 18, 483, [K(0, 3.4, **g, pen=None, bol=[T(0, -8, 8, (4, 2), (12, 2)), Y(0, 0, 8.6, (5, 1.8))], mer=[(-7, 2, 'y+', 1.7)], esya=('asker', 10)), K(3.4, 3.4, **{**g, 'i': 'badana', 'bm': 'badana'}, pen=P, bol=[Y(0, -8.6, 8.6, (4, 1.8), (13, 1.8)), T(0, 0, 8, (3.4, 1.8))], mer=[(7, -1.2, 'y-', 1.7)], esya=('ev', 10)), K(6.8, 3.2, **{**g, 'i': 'badana', 'bm': 'badana'}, pen=P, bol=[T(0, -8, 8, (5, 1.8))], mer=[(-7, 1.6, 'y+', 1.6)], esya=('ev', 8)), K(10, 1, **g, acik=True, par=('badana', 0xc8bca8, .85, .4), esya=('dam', 6))],
        (0, 3.2, 2.8, 'celik', 'duz', 0x4a5a50), ('arka', 0, 10, 3, 2.1, 'telkapi', None, None), silme=('beton', 0xb0a898), ek=ek, basamak=('beton', 0xa8a094, 0), kork=('duz', 0x3a3a38))

# ---------------- 10. Sidi Haneish ----------------
def hangar():
    g = dict(m='oluklu', to=0xc8b490, i='oluklu', ti=0xb8b0a0, zm='beton', zt=0xa8a08e, bm='oluklu', bt=0xb8b0a0)
    def cev(b):
        for q in ((-8, -11.6, -8, -1.4), (-8, 1.2, -8, 11.6), (8, -11.6, 8, -1.4), (8, 1.2, 8, 11.6), (-8, -1.4, 8, -1.4), (-8, 1.2, 8, 1.2)): b.korkuluk(*q, 3.45, mat='duz', tint=0x6a6250)
        b.besik(25, 24, 7.4, 3.2, 'oluklu', 0xc8b490, eks='y', surf='metal', mertek=3, alt='pas', tm=0x8a7c6c); [b.kalkan(s * 11.88, 25, 7.4, 3.2, .24, 'oluklu', None, 0xc8b490, eks='y') for s in (-1, 1)]; [kazik(b, x, y, .05, 3.1, .22, 'pas', 0x8a7c6c) for x in (-8, 8) for y in (-9, -4.6, 4.6, 9)]
        with b.yerde(-2, -6.4, 0, esya=False): # sökülmüş avcı uçağı motoru ve kanat
            b.box((0, 0, .7), (1, 2.4, .9), 'duz', 0x3c3e3c, bev=.03, hit='metal'); [b.box((x, y, .05), (.12, .12, .7), 'duz', 0x6a5a30) for x in (-.6, .6) for y in (-1, 1)]; b.block(0, 0, .6, 1.3, 1.6); b.box((3.6, .4, .8), (2, 5, .2), 'duz', 0xb8a47c, (0, .1, .2), bev=.05, hit='metal'); b.box((3.6, .4, .05), (.8, 3, .75), 'tahta', 0x9a8060); b.block(3.6, .4, .95, 2.4, 1, .2)
    A = [(-12.4, -8, -11.9, 11.9), (8, 12.4, -11.9, 11.9), (-8, 8, -1.4, 1.2)]
    return kur('hangar', 25, 24, 491, [K(-2.8, 2.82, **{**g, 'm': 'bduvar', 'i': 'bduvar', 'bm': 'bduvar'}, alan=(-12.4, 0, 0, 11.9), mer=[(-4, 9, 'y-', 1.7)], esya=('fabrika', 5)), K(0, 3.4, **g, pen=(5, 1.8, 1.3, 2.6), bol=[T(-.1, -12.2, 12.2)], mer=[(-10.4, -8, 'y+', 1.7), (10.4, 8.4, 'y-', 1.7)], esya=('fabrika', 12)), K(3.4, 4, **{**g, 'zm': 'sac', 'zt': 0x908c80}, alan=A, kalin=.2, pen=(5, 1.8, 1.0, 2.6), esya=('fabrika', 7), dolap=.1)],
        (0, 4.4, 3.1, 'kepenk', 'duz', 0x6a6250), ('arka', 2, 0, 3.4, 3, 'kepenk', 'duz', 0x6a6250), t=.24, dog=('duz', 0x5c5646), basamak=('sac', 0x807a6c, 1), kork=('duz', 0x6a6250), cati=cev, lk=9)
def yeralti():
    """gömülü cephane ve yakıt deposu: iki kat iner, arka rampadan çıkar"""
    g = dict(m='bduvar', to=0xc0b090, ti=0xb0ac9c, zm='beton', zt=0x989284, bm='bduvar', bt=0xb0ac9c, kalin=.34)
    def ek(b): boru(b, -8.4, -10, 10, -4.3, .2, 0x8a4a34); boru(b, 8.4, -10, 10, -.75, .16, 0x5c6a62); b.cyl((-5, 3, 3.3), .22, 1.3, 'duz', 0x6a6656, n=12); b.cyl((5, -3, 3.3), .22, 1.3, 'duz', 0x6a6656, n=12); [b.box((s * 9.6, -9, 0), (1.4, 2.6, 2.4), 'cuval', 0xc8b490, bev=.05, hit='sand') for s in (-1, 1)]
    return kur('yeralti', 18, 22, 492, [K(-6.6, 3.32, **g, bol=[Y(-3, -10.4, 10.4, (5, 2), (16, 2)), Y(3, -10.4, 10.4, (5, 2), (16, 2))], mer=[(7.4, -8, 'y+', 1.8), (-7.4, 3, 'y+', 1.8)], esya=('asker', 11)), K(-3.3, 3.32, **g, bol=[T(.6, -8.4, 8.4), Y(0, -10.4, .6, (5, 2))], mer=[(-7.4, -4, 'y-', 1.8), (7.4, 3, 'y+', 1.8)], esya=('asker', 10)), K(0, 3.2, **g, pen=(5, 1.2, 1.2, 1.9), bol=[T(0, -8.4, 8.4)], esya=('fabrika', 9)), K(3.2, .8, **g, acik=True, par=('bduvar', 0xc0b090, .4, .5), esya=None)],
        (2, 2.4, 2.5, 'celik', 'duz', 0x5c5646), ('arka', -2, 0, 2.4, 2.5, 'celik', 'duz', 0x5c5646), t=.6, basamak=('beton', 0xa8a294, 0), kork=('duz', 0x6a6250), ek=ek, lk=8, lc=0xe8f0ff)
def ucus_kulesi():
    g = dict(m='badana', to=0xe8dcc0, ti=0xd0ccb8, zm='beton', zt=0xa09a8c, bm='badana', bt=0xd0ccb8)
    def ek(b): b.cyl((5, 5, 10), .07, 7, 'duz', 0x6a6656); b.cyl((-4.6, -4.6, 10), .5, .9, 'duz', 0x3c4040, n=16, hit='metal'); b.cyl((-4.6, -5.05, 10.5), .46, .06, 'isik', 0xf0f4ff, (PI / 2, 0, 0), n=16); b.box((0, -7.6, 6.45), (14.4, 1.3, .18), 'beton', 0xc8c0b0, hit='rock')
    return kur('ucus_kulesi', 14, 14, 493, [K(-2.8, 2.82, **{**g, 'to': 0xa89c84}, mer=[(-5.4, -4, 'y+', 1.5)], esya=('asker', 7)), K(0, 3.3, **g, pen=(3.6, 1.2, .95, 2.2), bol=[T(2.4, -6.6, 6.6, (6.6, 1.8))], mer=[(5.4, .4, 'y-', 1.6)], esya=('asker', 8)), K(3.3, 3.3, **g, pen=(3.6, 1.2, .95, 2.2), bol=[Y(0, -6.6, 6.6, (3.4, 1.8), (10, 1.8))], mer=[(-5.4, -.4, 'y+', 1.6)], esya=('asker', 8)), K(6.6, 3.3, **g, pen=(2.6, 1.9, .85, 2.4), mer=[(5.4, 1, 'y-', 1.6)], esya=('asker', 7)), K(9.9, 1, **g, acik=True, par=('badana', 0xe8dcc0, .9, .3), esya=('dam', 5))],
        (0, 2, 2.4, 'ahsap', 'tahta', 0x6a7060), ('arka', 0, 9.9, 3, 2.1, 'telkapi', None, None), basamak=('beton', 0xb0a898, 0), kork=('duz', 0x6a6250), dog=('duz', 0x6a7060), ek=ek, silme=('beton', 0xd0c8b4))

YER = {(0, 0): kazamat, (0, 1): komuta, (0, 2): gozetleme, (1, 0): ciftlik, (1, 1): ahir, (1, 2): fabbrica, (2, 0): tepe, (2, 1): pagoda, (2, 2): sur, (3, 0): ev_sirasi, (3, 1): okul, (3, 2): rampa_evi, (4, 0): pompa, (4, 1): gemi, (4, 2): us_binasi, (5, 0): dokumhane, (5, 1): vinc_yolu, (5, 2): buro, (6, 0): kerpic, (6, 1): maden, (6, 2): karakol, (7, 0): koy_evi, (7, 1): kilise, (7, 2): depo_ciftligi, (8, 0): apartman, (8, 1): istasyon, (8, 2): cikis_binasi, (9, 0): hangar, (9, 1): yeralti, (9, 2): ucus_kulesi}
