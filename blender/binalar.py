"""On mekânın içine girilebilen binaları. Çalıştırma: python binalar.py [mekân no ...] [--resim] [--blend]
Her mekâna iki bina: public/assets/story/bn<no>.gltf.json. Kapılar cephede (-y); yan ve arka duvarlarda pencere."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from yapi import *

def balikci():
    b = Bina('balikci', 11, 7, 3); H, t = 2.8, .16; b.zemin('tahta', 0xc8b8a0, etek='tahta', te=0x8a7c6c); PT, IC = 0x9cc0c4, 0xd8c8b0
    K, P = [(-3.6, 1.9, 0, 2.3), (3.4, 1.9, 0, 2.3)], [(0, 2, .95, 2.05)]; Y = [(0, 1.5, .95, 2.05)]
    b.odalar(H, t, 'tahta', 'tahta', on=K + P, arka=[(-2.4, 1.3, 1, 2), (2.6, 1.3, 1, 2)], sol=Y, sag=Y, tout=PT, tin=IC, surf='wood')
    for x in (-b.W / 2 + t / 2, b.W / 2 - t / 2): b.kalkan(x, b.D, H, 1.7, t, 'tahta', tint=rgb(PT))
    b.besik(b.W, b.D, H, 1.7, 'oluklu', 0xb0705a, over=.5); b.kirisler(H - .1, b.W, b.D - .3, 1.8)
    for x, w, *_ in K: b.kapi('on', x, w, 2.3, t, tint=0xe8e0d0, kanat=0x4a7a80 if x > 0 else None)
    b.pencere('on', 0, 2, .95, 2.05, t, tint=0xe8e0d0, kepenk=0x3f6f76, denizlik='tahta')
    for y in ('sol', 'sag'): b.pencere(y, 0, 1.5, .95, 2.05, t, tint=0xe8e0d0, kepenk=0x3f6f76, denizlik='tahta')
    for x in (-2.4, 2.6): b.pencere('arka', x, 1.3, 1, 2, t, tint=0xe8e0d0, denizlik='tahta')
    for x in (-5.4, 5.4, -1.6, 1.6): b.box((x, -3.52, 0), (.16, .12, H), 'tahta', 0xe8e0d0)
    b.box((0, -4.1, 2.42), (10.6, 1.4, .06), 'oluklu', 0x9a8a7a, (-.2, 0, 0), grain=1, hit='wood'); [b.box((x, -3.85, 2.02), (.07, .85, .08), 'tahta', 0xc8c0b0, (.75, 0, 0)) for x in (-5.1, -1.6, 1.6, 5.1)]
    b.masa(-.2, .9, 2.2, 1); b.sira(-.2, 1.75, 2); b.tabure(.6, 0, .4); b.tabure(-1.8, .2, .2, yan=True); b.raf(-4.9, 2.95, 1, .4, ne='sise'); b.raf(1.2, 3.12, 1.4, .36, 1.9); b.soba(4.6, 2.5, 3.6); b.fici(-4.9, -1, 0x4a6a72); b.fici(-4.85, -.3, 0x8a4a38); b.kasa(4.8, -1.4, .75); b.kasa(4.75, -.6, .7, rz=.2)
    for i in range(9): b.box((-3.6 + i * .11, 3.33 - .03 * (i % 2), 1), (.1, .05, 1.4), 'cuval', 0x6f8f80, (0, .05 * (i % 3 - 1), 0), sh=.25) # duvara asılı ağ
    for i in range(3): b.cyl((2.4 + i * .3, 3.3, 1.35), .13, .1, 'duz', (0xe07030, 0xe8e0d0, 0xe07030)[i], (PI / 2, 0, 0), n=12)
    b.lamba(-3, 0, 2.3); b.lamba(2.8, 0, 2.3); b.tabela('on', 0, 2.5, 2.2, .3, 0xd8c8a8); b.cuvallar(1.6, -2.2, 3, 2); return b

def batarya():
    b = Bina('batarya', 13, 8, 4); H, t = 2.9, .65; b.zemin('beton', 0xd0c8b8); C = 0xe0dccf
    K, P = [(-4.9, 1.8, 0, 2.2), (4.9, 1.8, 0, 2.2)], [(0, 5.2, 1.05, 1.95)]; Y = [(-.6, 1.8, 1.05, 1.75)]
    b.odalar(H, t, 'bduvar', on=K + P, arka=[], sol=Y, sag=Y, tout=C, tin=C); b.tavan(H, .55, 'bduvar', C, over=.45, alt='bduvar'); b.box((0, .6, H + .55), (9.4, 5.4, .4), 'bduvar', C, sub=1.2, hit='rock')
    b.box((0, -4.35, 1.95), (6, .9, .28), 'bduvar', C, (.12, 0, 0), sub=1); b.box((0, -4.1, .9), (5.8, .5, .16), 'bduvar', C, sub=1)
    for x in (-2.9, 2.9): b.box((x, -4.3, 0), (.5, .8, H), 'bduvar', C, sub=1, hit='rock')
    for x, w, *_ in K: b.kapi('on', x, w, 2.2, t, 'duz', 0x4c564c, km='sac'); b.box((x, -4.3, 2.3), (2.5, .7, .14), 'bduvar', C, (.08, 0, 0))
    b.wall((-2.2, 1), (2.2, 1), H, .3, 'bduvar', ops=[(2.2, 2, 0, 2.2)], tout=C, tin=C)
    b.box((0, -2, .05), (2.2, 1.4, .3), 'beton', 0xb0a898, bev=.03, hit='rock'); b.cyl((0, -2, .35), .45, .5, 'duz', 0x4a5248, n=14, r2=.3, hit='metal', col=True); b.box((0, -2.1, .85), (.7, 1.2, .5), 'duz', 0x4a5248, bev=.05, hit='metal'); b.cyl((0, -2.4, 1.28), .11, 3.1, 'duz', 0x3e463c, (PI / 2 - .05, 0, 0), n=12, r2=.07); b.box((0, -2.75, .9), (1.5, .06, .75), 'duz', 0x4a5248, (.12, 0, 0), hit='metal')
    b.ranza(-4.9, 2.9); b.masa(4.6, 2.9, 1.8, .8); b.telsiz(4.2, 3, .78); b.tabure(4.9, 2.1); b.raf(1.6, 3.05, 1.6, .4, 1.7); b.dolap(-1.6, 3, 2); b.kasa(-2.2, -.6, .7); b.kasa(-2.9, -.7, .7, rz=.1); b.kasa(-2.55, -.65, .6, .77, .3, col=False); b.cuvallar(3, -1.2, 3, 3, PI / 2); b.cuvallar(-5, .4, 2, 3)
    for i in range(5): b.cyl((2.3 + i * .2, .4, .05), .075, .55, 'duz', 0xb09040, n=9, r2=.055)
    b.lamba(-4.4, -.5, 2.45); b.lamba(4.4, -.3, 2.45); b.lamba(0, 2.4, 2.45); [b.cyl((x, 2, H + .95), .12, .7, 'duz', 0x5a5f58, n=8) for x in (-3, 3)]; return b

def ciftlikevi():
    b = Bina('ciftlikevi', 12, 8, 5); H, t = 5.2, .38; b.zemin('tahta', 0xb0a090, etek='tugla', te=0xb0a090); r = random.Random(9); N = [r.uniform(-.35, .35) for _ in range(60)]; n = lambda x: N[int(x * 2.4) % 60]
    K, P = [(-3.8, 1.8, 0, 2.3), (3.4, 1.9, 0, 2.3)], [(-.4, 1.6, .9, 2.1), (-3.8, 1.1, 3.6, 4.7), (-.4, 1.1, 3.6, 4.7)]
    b.odalar(H, t, 'tugla', 'siva', on=K + P, arka=[(-3, 1.3, .9, 2.1), (3, 1.3, .9, 2.1), (-3, 1.1, 3.6, 4.7)], sol=[(-1.4, 1.2, .9, 2.1), (1.6, 1.2, .9, 2.1), (0, 1.1, 3.6, 4.7)], sag=[(-.8, 1.6, .9, 2.1)], tin=0xe0d8c4,
        tops=[lambda x: 5.4 if x < 6.6 else 5.4 - (x - 6.6) * .62 + n(x), lambda x: 5.4 if x > 6 else 1.4 + x * .55 + n(x + 7), lambda x: 1.7 + abs(x - 4) * .3 + n(x + 3), None])
    b.kalkan(-b.W / 2 + t / 2, b.D, H, 2.3, t, 'tugla', 'siva')
    b.ic = True; b.box((-3, 0, 2.95), (5.4, 7.2, .1), 'tahta', 0xa89880, sub=1.2, hit='wood', grain=0); b.ic = False; [b.box((x, 0, 2.72), (.18, 7.3, .24), 'tahta', 0x7c6a58, hit='wood') for x in (-5, -3.6, -2.2, -.8)]; [b.box((x, 1.2 + .3 * i, 2.7 - .28 * i), (.18, 4.6 - i, .22), 'tahta', 0x5c4c40, (.1 + .1 * i, 0, .06)) for i, x in enumerate((.7, 2.2))]
    n2 = 5
    for i in range(n2):
        for sg in (-1, 1):
            if (i, sg) in ((4, -1), (3, 1), (4, 1)): continue
            al = math.atan2(2.3, 4); S = 4.45 / math.cos(al); b.box((-5.9 + i * 1.32, sg * 2.2, H + 2.3 - math.tan(al) * 2.2 + .1), (1.33, S, .1), 'kiremit', 0xb8a8a0, (-sg * al, 0, 0), grain=1, sub=1.5); b.hitbox(M.Translation((-5.9 + i * 1.32, sg * 2.2, H + 2.3 - math.tan(al) * 2.2 + .12)) @ M.Rotation(-sg * al, 4, 'X'), (1.33, S, .14), 'rock')
    for i in range(7): [b.box((-5.8 + i * 1.3, sg * 2, H + 2.3 - 2 * .575 - .08), (.1, 4.75 if i < 5 else 3, .16), 'tahta', 0x6c5a4c, (-sg * math.atan2(2.3, 4), 0, 0)) for sg in (-1, 1) if i < 6 or sg > 0]
    b.box((-2.2, 0, H + 2.12), (8, .16, .2), 'tahta', 0x6c5a4c)
    for x, w, *_ in K: b.kapi('on', x, w, 2.3, t, tint=0x7a6a5a, kanat=0x5a6a58 if x < 0 else None, esik='tas')
    b.pencere('on', -.4, 1.6, .9, 2.1, t, kepenk=0x5a6a58); b.pencere('arka', -3, 1.3, .9, 2.1, t); b.pencere('arka', 3, 1.3, .9, 2.1, t); [b.pencere('sol', y, 1.2, .9, 2.1, t, tahta=k) for y, k in ((-1.4, 0), (1.6, 3))]; b.pencere('sag', -.8, 1.6, .9, 2.1, t, cita=False)
    for y, x in (('on', -3.8), ('on', -.4), ('arka', -3), ('sol', 0)): b.pencere(y, x, 1.1, 3.6, 4.7, t)
    b.wall((-.2, 3.6), (-.2, -.6), 2.72, .16, 'siva', tout=0xd8d0b8, tin=0xd8d0b8, ops=[(2.9, 1.7, 0, 2.2)]); b.masa(-3.6, 1, 2, .95); b.sira(-3.6, 1.8, 1.8); b.tabure(-2.4, .2, .3, yan=True); b.soba(-1, 3.1, 2.6); b.raf(-5.2, 3.35, 1, .4, ne='comlek'); b.ranza(4.6, 2.9, kat=1, bat=0x7a5a50)
    for i in range(16): b.box((2.6 + r.uniform(-1.4, 1.6), 1.2 + r.uniform(-1, 1), .02 + r.random() * .16), (.5, .24, .2), 'tugla', 0xb0a498, (r.uniform(-.5, .5), r.uniform(-.5, .5), r.uniform(0, 3)), grain=0)
    b.kasa(-5, -2.6, .8); b.cuvallar(1.6, -2.6, 3, 2); b.lamba(-3.4, 0, 2.3); return b

def ahir():
    b = Bina('ahir', 13, 8.5, 6); H, t = 3.3, .14; b.zemin('camur', 0xb0a08c, etek='tas', te=0xb0a898); T = 0xa88878
    K = [(-3.6, 2.5, 0, 2.7), (3.6, 2.5, 0, 2.7)]; b.odalar(H, t, 'tahta', on=K + [(0, 1.5, 1, 2)], arka=[(-3, 1.6, 1.1, 2), (3, 1.6, 1.1, 2)], sol=[(-1, 1.6, 1, 2)], sag=[(-1, 1.6, 1, 2)], tout=T, tin=0xb09c88, surf='wood')
    for x in (-b.W / 2 + t / 2, b.W / 2 - t / 2): b.kalkan(x, b.D, H, 2.6, t, 'tahta', tint=rgb(T))
    b.besik(b.W, b.D, H, 2.6, 'tahta', 0x9a8c80, over=.55, delik=.16, mertek=1.3)
    for x in (-6.4, -2.1, 2.1, 6.4): b.box((x, -4.28, 0), (.2, .14, H), 'tahta', 0x8a7464)
    for x in (-2.1, 2.1):
        for y in (-1.3, 2): b.box((x, y, .05), (.22, .22, H + .4), 'tahta', 0x8a7464, hit='wood', col=True); b.box((x, y, H + .1), (.2, .2, 1.4), 'tahta', 0x8a7464)
    b.kirisler(H - .05, b.W, b.D - .2, 4.2, .22, eks='y'); b.box((0, 2.4, H + .15), (12.6, 3.6, .07), 'tahta', 0x9a8878, sub=1.4, hit='wood', grain=1); b.box((0, .6, H + .15), (12.6, .1, .3), 'tahta', 0x8a7464)
    for x, w, *_ in K: b.kapi('on', x, w, 2.7, t, tint=0x8a7464, kanat=0x7a4a3c, acik='dis', esik='tas')
    b.pencere('on', 0, 1.5, 1, 2, t, tahta=0, denizlik=None); [b.pencere(y, -1, 1.6, 1, 2, t, denizlik=None) for y in ('sol', 'sag')]; [b.pencere('arka', x, 1.6, 1.1, 2, t, denizlik=None) for x in (-3, 3)]
    for x in (-4.2, 0, 4.2): # ahır bölmeleri
        for z in (.35, .7, 1.05): b.box((x, 3.1, z), (.06, 2.1, .16), 'tahta', 0x9c8a76, grain=1)
        b.box((x, 2.05, .05), (.12, .12, 1.35), 'tahta', 0x8a7464); b.hitbox(M.Translation((x, 3.1, .7)), (.1, 2.1, 1.3), 'wood'); b.block(x, 3.1, .07, 1.05, 1.3)
    r = random.Random(3)
    for x, y, k in ((-5.2, .2, 2), (5.3, .4, 3), (0, -.2, 2), (1.1, 3.4, 1)):
        for i in range(k): b.box((x + r.uniform(-.08, .08), y, .05 + i * .52), (1.25, .7, .52), 'saman', 0xd8b860, (0, 0, r.uniform(-.1, .1)), bev=.05, hit='wood', sh=.15)
        b.block(x, y, .63, .36, .05 + k * .52)
    b.fici(-5.8, -3, 0x6a5a48, 'tahta'); b.fici(-5.2, -3.3, 0x6a5a48, 'tahta'); b.kasa(5.6, -3, .8); b.box((-2.2, 3.2, .05), (1.8, .5, .45), 'tahta', 0x8a7a68, hit='wood', col=True); b.lamba(-3.6, -.4, 2.7); b.lamba(3.6, -.4, 2.7); [b.box((5 + i * .3, 4.1, .1), (.05, .05, 1.7), 'tahta', 0xa89478, (.1, 0, 0)) for i in range(3)]; return b

def tasev():
    b = Bina('tasev', 12, 8, 7); H, t = 3.2, .8; T = 0xc8ccae; b.zemin('tas', 0xb8bca0, etek='tas', te=0xb0b498)
    K, P = [(-3.6, 1.8, 0, 2.4), (3.6, 1.8, 0, 2.4)], [(0, 1.6, 1, 2)]; b.odalar(H, t, 'tas', on=K + P, arka=[(0, 1, 1.2, 2.2)], sol=[(-.4, 1.3, 1, 2)], sag=[(-.4, 1.3, 1, 2)], tout=T, tin=0xb8bca0)
    r = random.Random(4)
    for i, (o, h) in enumerate(((.35, .4), (-.35, .45), (-1.2, .45))): # basamaklı taş çatı
        W, D = b.W + o * 2, b.D + o * 2; z = H + sum((.4, .45, .45)[:i])
        if i == 0: b.tavan(z, h, 'tas', T, over=o, alt='tas', talt=0xa8ac94)
        else: b.box((0, 0, z), (W, D, h), 'tas', T, sub=1.3, hit='rock')
    b.box((0, 0, H + 1.3), (5, 1.1, 1.1), 'tas', T, sub=1, hit='rock'); [b.box((x, -.62, H + 1.5), (.5, .14, .7), 'tas', 0xa8ac90) for x in (-1.6, -.5, .5, 1.6)]
    for x, w, *_ in K:
        for u in (-1, 1): b.box((x + u * 1.15, -4.12, 0), (.5, .4, 2.5), 'tas', T, sub=1, bev=0)
        b.box((x, -4.18, 2.42), (3, .5, .5), 'tas', 0xd0d4b8, bev=.05); b.box((x, -4.45, 2.52), (.6, .16, .34), 'tas', 0x98a084, bev=.05); b.box((x, -4.1, -.1), (2.4, .7, .14), 'tas', T, bev=.03)
    b.box((0, -4.12, .85), (2.2, .3, .15), 'tas', T, bev=.03); b.box((0, -4.12, 2), (2.2, .3, .25), 'tas', T, bev=.03); [b.box((i * 1.05 - 5.8, -4.08, H - .28), (.6, .2, .24), 'tas', 0xa8ae90) for i in range(12)]
    for x in (-1.9, 1.9):
        for y in (-1.2, 1.3): b.sutun(x, y, H - .05, .62, 'tas', rgb(0xc0c4a8)); b.box((x, y, .05), (.9, .9, .3), 'tas', T, bev=.03); b.box((x, y, H - .35), (.95, .95, .35), 'tas', T, bev=.03)
    b.box((0, 2.5, .05), (2.2, .9, .9), 'tas', 0xd0d4b8, bev=.05, hit='rock', col=True); b.box((0, 2.5, .95), (2.5, 1.1, .16), 'tas', T, bev=.04); b.cyl((0, 2.5, 1.11), .2, .14, 'duz', 0x8a6a30, n=12, r2=.3); b.cyl((0, 2.5, 1.2), .16, .06, 'isik', 0xffa040, n=8); b.lamps.append([0, 2.3, 1.7, 0xffc488, 12, 9, 1.2])
    for x, y, a in ((-4.4, 1.8, 1), (4.4, 2.2, .8), (4.6, -.6, .7), (-4.7, -.3, .6)): b.box((x, y, .05), (a * 1.3, a, a), 'tas', T, (0, 0, r.uniform(-.3, .3)), bev=.07, hit='rock'); b.block(x, y, a * .62, a * .5, a)
    for i in range(14): x = r.uniform(-5.8, 5.8); b.cyl((x, r.choice((-4.12, 4.12, -4.2)), H + .1), .025, r.uniform(1, 2.6), 'tahta', 0x4a6a34, (PI, 0, r.uniform(-.1, .1)), n=5) # sarmaşık
    for x in (-4.9, 4.9): b.cyl((x, -2.6, 1.7), .04, .5, 'tahta', 0x6a5a40, (.3, 0, 0), n=6); b.cyl((x, -2.78, 2.15), .09, .2, 'isik', 0xff8a30, n=7, r2=.02); b.lamps.append([x, -2.4, 2.3, 0xffbc7c, 10, 8, 1])
    return b

def kazievi():
    b = Bina('kazievi', 11, 6.5, 8); H, t = 2.6, .14; T = 0xc0b088; b.zemin('tahta', 0xb8a890, etek='tahta', te=0x8a7a64)
    K, P = [(-3.6, 1.8, 0, 2.2), (3.6, 1.8, 0, 2.2)], [(0, 3.2, .95, 2.05)]; b.odalar(H, t, 'tahta', on=K + P, arka=[(-2.6, 2, 1, 2), (2.6, 2, 1, 2)], sol=[(0, 2, .95, 2.05)], sag=[(0, 2, .95, 2.05)], tout=T, tin=0xd0c0a0, surf='wood')
    for x in (-b.W / 2 + t / 2, b.W / 2 - t / 2): b.kalkan(x, b.D, H, 1.2, t, 'tahta', tint=rgb(T))
    b.besik(b.W, b.D, H, 1.2, 'pas', 0xb8b49c, over=.6); b.kirisler(H - .08, b.W, b.D - .2, 2)
    for x, w, *_ in K: b.kapi('on', x, w, 2.2, t, tint=0x9a8a68)
    b.pencere('on', 0, 3.2, .95, 2.05, t, tint=0x9a8a68, denizlik='tahta', cita=False); b.box((0, -3.75, 2.15), (3.4, 1.1, .04), 'tahta', 0xa89870, (.45, 0, 0), grain=0); [b.pencere('arka', x, 2, 1, 2, t, tint=0x9a8a68, denizlik='tahta', cita=False) for x in (-2.6, 2.6)]; [b.pencere(y, 0, 2, .95, 2.05, t, tint=0x9a8a68, denizlik='tahta') for y in ('sol', 'sag')]
    b.masa(-.4, .4, 2.6, 1.1); r = random.Random(2)
    for i in range(7): b.cyl((-1.5 + i * .36, .4 + r.uniform(-.3, .3), .78), .06, .13, 'duz', (0xa86038, 0xc8b890, 0x8a5030)[i % 3], n=9, r2=.1 if i % 2 else .04)
    b.box((.9, .5, .785), (.5, .4, .01), 'duz', 0xe0d8bc, (0, 0, .2)); b.raf(-3.9, 2.9, 2, .42, ne='comlek'); b.raf(0, 2.95, 1.6, .4, ne='kutu'); b.raf(4.6, 2.9, 1.2, .42, ne='comlek'); b.kasa(-4.8, .5, .8); b.kasa(-4.8, -.4, .7, rz=.2); b.kasa(4.7, .2, .8); b.kasa(4.7, .25, .55, .85, .4, col=False); b.kasa(1.9, -2.3, .7); b.cuvallar(-1.7, -2.4, 2, 2); b.tabure(.6, 1.4); b.tabure(-1.2, 1.4, .5)
    for i in range(4): b.box((5.2, -2 + i * .16, .1), (.05, .05, 1.5), 'tahta', 0xb09a70, (0, -.1, 0)); b.box((5.12, -2 + i * .16, .06), (.03, .2, .28), 'duz', 0x585850)
    b.lamba(-2.8, -.4, 2.2); b.lamba(2.8, -.4, 2.2); b.tabela('on', -5.5 + 7.7, 2.3, .01, .01, 0xd8c8a0); return b

def dukkan():
    b = Bina('dukkan', 12, 8, 9); H, t = 3.3, .36; b.zemin('parke', 0xc8b8a8); C = 0xe8d8b8
    K, P = [(-4.3, 1.8, 0, 2.4), (4.3, 1.8, 0, 2.4)], [(-1.4, 2.4, .9, 2.4), (1.5, 2.4, .9, 2.4)]; b.odalar(H, t, 'siva', on=K + P, arka=[(3, 1.3, 1.1, 2.2)], sol=[(-.8, 1.4, .95, 2.2)], sag=[(-.8, 1.4, .95, 2.2)], tout=C, tin=0xc8d0c0)
    b.tavan(H, .26, 'beton', 0xc0b8ac, alt='siva', talt=0xe0dccf); U = [(x, 1.15, .9, 2.4) for x in (-4.3, -1.45, 1.45, 4.3)]; b.odalar(2.9, t, 'siva', on=U, sol=[(0, 1.15, .9, 2.4)], sag=[(0, 1.15, .9, 2.4)], tout=C, tin=0x504840, z0=H + .26)
    Z = H + .26
    for x in (-b.W / 2 + t / 2, b.W / 2 - t / 2): b.kalkan(x, b.D, Z + 2.9, 2, t, 'siva', tint=rgb(C))
    b.besik(b.W, b.D, Z + 2.9, 2, 'kiremit', 0xc8b8b0, over=.5, mertek=0); b.box((0, 0, Z + 2.85), (11.6, 7.6, .08), 'tahta', 0x807060); b.baca(3.6, 1.6, Z + 3.4, 2.4)
    b.box((0, -4.08, H + .05), (12.2, .3, .28), 'beton', 0xd8d0c0, bev=.05, sub=0); b.box((0, -4.1, Z + 2.72), (12.3, .34, .22), 'beton', 0xd8d0c0, bev=.04); [b.box((s * 5.85, -4.04, 0), (.36, .14, H), 'beton', 0xd0c8b8, sub=1) for s in (-1, 1)]
    for x, *_ in U: b.pencere('on', x, 1.15, Z + .9, Z + 2.4, t, kepenk=0x5a7a68, tint=0xd8d0c0)
    for y in ('sol', 'sag'): b.pencere(y, 0, 1.15, Z + .9, Z + 2.4, t, tint=0xd8d0c0); b.pencere(y, -.8, 1.4, .95, 2.2, t, tint=0xd8d0c0)
    for x in (-1.4, 1.5): b.pencere('on', x, 2.4, .9, 2.4, t, tint=0x5a7060, cita=True); b.pencere
    b.pencere('arka', 3, 1.3, 1.1, 2.2, t); [b.kapi('on', x, w, 2.4, t, tint=0x5a7060, kanat=0x5a7060, km='tahta') for x, w, *_ in K]
    n = 14
    for i in range(n): b.box((-2.75 + i * .43, -4.65, 2.62), (.43, 1.35, .025), 'cuval', (0xc04838, 0xe8e0cc)[i % 2], (.42, 0, 0), grain=1, sh=.03); b.box((-2.75 + i * .43, -5.27, 2.18), (.41, .02, .2), 'cuval', (0xc04838, 0xe8e0cc)[i % 2])
    b.tabela('on', .05, 2.98, 4.6, .42, 0x40584c, out=.1); b.tezgah(-.4, .7, 4.4, .65); b.box((.9, .7, 1.03), (.5, .4, .32), 'duz', 0x2c2c30, bev=.03); b.raf(-2.6, 3.4, 2.6, .42, 2.4, ne='sise'); b.raf(.3, 3.4, 2.6, .42, 2.4); b.raf(-5.4, 1.4, 2, .4, 2.1, PI / 2, ne='kutu'); b.raf(5.4, 1.4, 2, .4, 2.1, -PI / 2); b.cuvallar(-1.2, -2.9, 3, 1, tint=0xb8a888); b.kasa(1.6, -2.8, .7); b.kasa(2.4, -2.85, .65, rz=.15); b.fici(3.9, 2.9, 0x6a5a48, 'tahta')
    b.lamba(-3, -1.2, 2.75); b.lamba(2.6, -1.2, 2.75); b.lamba(0, 2.2, 2.75); return b

def apartman():
    b = Bina('apartman', 14, 8.5, 10); H, t = 3.1, .42; b.zemin('parke', 0xb8b0a4); r = random.Random(6); N = [r.uniform(-.4, .4) for _ in range(80)]; n = lambda x: N[int(x * 2.4) % 80]; T = 0xd0c4b8
    K, P = [(-4.6, 1.8, 0, 2.3), (4.6, 1.8, 0, 2.3)], [(-1.7, 1.4, .9, 2.2), (1.7, 1.4, .9, 2.2)]; b.odalar(H, t, 'tugla', 'siva', on=K + P, arka=[(-4, 1.3, 1, 2.2), (0, 1.3, 1, 2.2), (4, 1.3, 1, 2.2)], sol=[(-.8, 1.4, .95, 2.1)], sag=[(-.8, 1.4, .95, 2.1)], tout=T, tin=0xd8c8a8)
    b.tavan(H, .26, 'beton', 0xb0a89c, alt='siva', talt=0xd8d4c8); Z = H + .26; U = [(x, 1.3, .8, 2.3) for x in (-4.6, -1.7, 1.7, 4.6)]
    b.odalar(3, t, 'tugla', 'siva', on=U, arka=U, sol=[(0, 1.3, .8, 2.3)], sag=[(0, 1.3, .8, 2.3)], tout=T, tin=0xb8a890, z0=Z, tops=[lambda x: 9 if x < 9 else 3.4 - (x - 9) * .55 + n(x), lambda x: 9 if x > 5 else 1 + x * .45 + n(x + 5), lambda x: .8 + n(x + 9) + x * .12, None])
    b.box((-2.2, 0, Z + 3), (9.4, 8.4, .24), 'beton', 0xb0a89c, sub=1.4, hit='rock'); Z3 = Z + 3.24; b.wall((-6.95, -4.04), (2, -4.04), 2.8, t, 'tugla', 'siva', ops=[(2.4, 1.3, .8, 2.2), (5.3, 1.3, .8, 2.2)], z0=Z3, tout=T, top=lambda x: 3.2 - max(0, x - 4.6) * .5 + n(x)); b.wall((-6.79, 3.8), (-6.79, -3.8), 2.8, t, 'tugla', 'siva', z0=Z3, tout=T, top=lambda x: 1 + x * .3 + n(x))
    for x, *_ in U: b.pencere('on', x, 1.3, Z + .8, Z + 2.3, t, tint=0xc8c0b0, kepenk=0x6a7a70 if x < 2 else None)
    for x in (-1.7, 1.7): b.pencere('on', x, 1.4, .9, 2.2, t, tint=0xc8c0b0)
    for x in (-4, 0, 4): b.pencere('arka', x, 1.3, 1, 2.2, t)
    for y in ('sol', 'sag'): b.pencere(y, -.8, 1.4, .95, 2.1, t)
    [b.kapi('on', x, w, 2.3, t, 'beton', 0xc8c0b0, kanat=0x7a5a40) for x, w, *_ in K]; b.box((0, -4.32, H), (14.1, .22, .26), 'beton', 0xc8c0b4)
    for x in (-4.6, 1.7): # balkon
        b.box((x, -4.75, Z - .14), (2.4, 1.1, .14), 'beton', 0xb8b0a4, hit='rock'); [b.box((x + u * .19 - 1.14, -5.26, Z), (.025, .025, .95), 'duz', 0x2a2a28) for u in range(13)]; [b.box((x, -5.26, Z + z), (2.36, .04, .04), 'duz', 0x2a2a28) for z in (.08, .93)]; [b.box((x + s * 1.17, -4.8, Z + .93), (.04, .95, .04), 'duz', 0x2a2a28) for s in (-1, 1)]
    b.wall((-2.6, 4), (-2.6, -1.4), H, .18, 'siva', ops=[(3.6, 1.7, 0, 2.2)], tout=0xc0c8b8, tin=0xc0c8b8); b.wall((2.8, -1.4), (2.8, 4), H, .18, 'siva', ops=[(2, 1.7, 0, 2.2)], tout=0xd0b8a0, tin=0xd0b8a0)
    b.ranza(-5.6, 3.3, kat=1, bat=0x7a4a48); b.dolap(-3.4, 3.7, 2, tint=0x7a6048); b.masa(0, 1.2, 1.9, .95); b.tabure(.3, .3); b.tabure(-1.2, 1.9, .4, yan=True); b.raf(1.4, 3.75, 1.6, .4, 2); b.masa(5.6, 3.3, 1.6, .7); b.raf(6.3, .8, 1.4, .4, 2, -PI / 2, ne='sise'); b.kasa(-5.9, .2, .7); b.cuvallar(0, -3, 3, 2); r = random.Random(3)
    for i in range(14): b.box((r.uniform(2.5, 6), r.uniform(-3, 3), Z + r.random() * .2), (.5, .24, .2), 'tugla', 0xb8aca0, (r.uniform(-.5, .5), r.uniform(-.5, .5), r.uniform(0, 3)), grain=0)
    b.lamba(-4.6, -1, 2.6); b.lamba(4.6, -1, 2.6); b.lamba(0, 0, 2.6); return b

def gumruk():
    b = Bina('gumruk', 14, 8.5, 11); H, t = 4.2, .4; b.zemin('beton', 0xc8c4ba); T = 0xf0e4d8
    K, P = [(-4.4, 2.4, 0, 2.8), (4.4, 2.4, 0, 2.8)], [(-1.2, 1.4, 1, 2.6), (1.2, 1.4, 1, 2.6)]; b.odalar(H, t, 'ftugla', on=K + P, arka=[(-4, 1.5, 1.2, 2.6), (0, 1.5, 1.2, 2.6), (4, 1.5, 1.2, 2.6)], sol=[(-1.2, 1.5, 1, 2.5)], sag=[(-1.2, 1.5, 1, 2.5)], tout=T, tin=0xd8d0c4)
    for x in (-b.W / 2 + t / 2, b.W / 2 - t / 2): b.kalkan(x, b.D, H, 1.9, t, 'ftugla', tint=rgb(T)); 
    b.besik(b.W, b.D, H, 1.9, 'oluklu', 0x88a0a4, over=.35, mertek=0)
    for x in (-4.6, 0, 4.6): # çelik makas
        b.box((x, 0, H - .1), (.14, 8.1, .16), 'duz', 0x5a6668); [b.box((x, s * 2, H + .87), (.1, 4.5, .12), 'duz', 0x5a6668, (-s * math.atan2(1.9, 4.25), 0, 0)) for s in (-1, 1)]; [b.box((x, y, H), (.08, .08, 1.85 * (1 - abs(y) / 4.25)), 'duz', 0x5a6668) for y in (-2.1, 0, 2.1)]
    for x in (-7, -2.6, 2.6, 7): b.box((x, -4.32, 0), (.5, .2, H), 'ftugla', T, sub=1)
    b.box((0, -4.33, H - .25), (14.4, .24, .3), 'beton', 0xd0ccc0, bev=.04); [b.box((x, -4.3, h), (w + .4, .2, .26), 'beton', 0xd0ccc0, bev=.03) for x, w, h in ((-4.4, 2.4, 2.8), (4.4, 2.4, 2.8), (-1.2, 1.4, 2.6), (1.2, 1.4, 2.6))]
    for x, w, *_ in K: b.kapi('on', x, w, 2.8, t, 'duz', 0x3c5a60, kanat=0x4a7078, km='oluklu')
    [b.pencere('on', x, 1.4, 1, 2.6, t, 'duz', 0x3c5a60) for x in (-1.2, 1.2)]; [b.pencere('arka', x, 1.5, 1.2, 2.6, t, 'duz', 0x3c5a60) for x in (-4, 0, 4)]; [b.pencere(y, -1.2, 1.5, 1, 2.5, t, 'duz', 0x3c5a60) for y in ('sol', 'sag')]
    for x, y, rz in ((-3.4, 3.6, 0), (.4, 3.6, 0), (3.6, 3.6, 0), (0, .5, 0)): b.raf(x, y, 2.8, .7, 2.6 if y > 1 else 1.5, rz, n=3, mat='duz', tint=0xb06030)
    b.kasa(-5.9, 1, 1); b.kasa(-5.9, 2.1, .9, rz=.1); b.kasa(-5.85, 1.4, .8, 1.05, .2, col=False); b.kasa(5.9, .4, 1); b.kasa(5.9, 1.6, 1.05); b.kasa(2.6, -1.6, .9); b.kasa(-2.6, -1.8, .85, rz=.2); b.fici(6.2, -3.4, 0x3a6a88); b.fici(-6.2, -3.3, 0xa84830); b.fici(-6.1, -2.6, 0x3a6a88); b.cuvallar(0, -2.9, 4, 2, tint=0xb8a888)
    b.tabela('on', 0, 3.2, 3.4, .5, 0x3a6070); b.lamba(-4.4, -.6, 3.4, 11, 13); b.lamba(4.4, -.6, 3.4, 11, 13); b.lamba(0, 1.8, 3.4, 11, 13); return b

def limanofis():
    b = Bina('limanofis', 12.4, 6.4, 12); H, t = 2.75, .14; b.zemin('sac', 0x90989a, etek='beton'); A, B_ = 0xc86a40, 0x4a7898
    K, P = [(-4.6, 1.8, 0, 2.25), (4.6, 1.8, 0, 2.25)], [(0, 4.4, .95, 2.15)]; b.odalar(H, t, 'oluklu', 'oluklu', on=K + P, arka=[(-3, 2, 1, 2.1), (3, 2, 1, 2.1)], sol=[(0, 2, .95, 2.15)], sag=[(0, 2, .95, 2.15)], tout=A, tin=0xd8dcd4, surf='metal')
    b.tavan(H, .16, 'oluklu', A, over=.02, alt='oluklu', talt=0xd8dcd4, surf='metal'); X = (-6.14, 6.14)
    for x in X: [b.box((x, y, 0), (.16, .16, H + .16), 'duz', mul(rgb(A), .8)) for y in (-3.16, 3.16)]
    for y in (-3.2, 3.2): [b.box((0, y, z), (12.4, .14, .16), 'duz', mul(rgb(A), .8)) for z in (0, H)]
    # üst kat: dik konmuş ikinci konteyner
    Z = H + .16; b.box((2.6, 0, Z), (6.1, 6.9, 2.5), 'oluklu', B_, sub=1.2, grain=2, hit='metal'); [b.box((2.6 + s * 3.02, u * 3.42, Z), (.14, .14, 2.56), 'duz', mul(rgb(B_), .8)) for s in (-1, 1) for u in (-1, 1)]; [b.box((2.6, u * 3.46, Z + z), (6.1, .1, .14), 'duz', mul(rgb(B_), .8)) for u in (-1, 1) for z in (0, 2.44)]
    b.box((2.6, -3.47, Z + .95), (3.6, .04, 1), 'duz', 0x1c2a30); [b.box((2.6 + u, -3.5, Z + .95), (.06, .06, 1), 'duz', 0xd8dcd8) for u in (-1.8, -.6, .6, 1.8)]; [b.box((2.6, -3.5, Z + z), (3.7, .06, .06), 'duz', 0xd8dcd8) for z in (.93, 1.95)]
    b.box((-3.4, -2.9, Z), (5, .04, 1), 'duz', 0xd8b030, sub=0) if 0 else [b.box((-6.1 + i * 1.1, -3.1, Z), (.05, .05, 1), 'duz', 0xd8b030) for i in range(6)]; [b.box((-3.35, -3.1, Z + z), (5.5, .05, .05), 'duz', 0xd8b030) for z in (.5, .98)]
    for x, w, *_ in K: b.kapi('on', x, w, 2.25, t, 'duz', 0xd8dcd8)
    b.pencere('on', 0, 4.4, .95, 2.15, t, 'duz', 0xd8dcd8, denizlik=None, cita=False); [b.box((x, -3.14, .95), (.06, .06, 1.2), 'duz', 0xd8dcd8) for x in (-1.1, 1.1)]; [b.pencere('arka', x, 2, 1, 2.1, t, 'duz', 0xd8dcd8, denizlik=None) for x in (-3, 3)]; [b.pencere(y, 0, 2, .95, 2.15, t, 'duz', 0xd8dcd8, denizlik=None) for y in ('sol', 'sag')]
    b.masa(-1.2, .8, 1.8, .8, mat='duz', tint=0x8a9088); b.masa(1.8, .8, 1.8, .8, mat='duz', tint=0x8a9088); b.box((-1.3, .95, .78), (.5, .12, .36), 'duz', 0x202428, (.1, 0, 0)); b.box((1.7, .95, .78), (.5, .12, .36), 'duz', 0x202428, (.1, 0, 0)); b.tabure(-1, 1.7); b.tabure(1.9, 1.7, .3); b.dolap(-5.4, 2.8, 3, tint=0x7a8a88); b.raf(.2, 2.95, 1.8, .4, 2, mat='duz', tint=0x707c78); b.telsiz(2.3, .9); b.tezgah(-2.9, -1.4, 1.6, .5, 1, PI / 2, 'duz', 0x8a9088, 0xb0a898); b.kasa(5.5, 2.4, .8); b.kasa(3.2, -1.9, .7); b.cuvallar(0, -2.6, 3, 2)
    b.tabela('on', -3, Z + 1.1, 2.6, .5, 0x2c5068, out=-.05); b.floresan(-3.4, 0, 2.6); b.floresan(0, 0, 2.6); b.floresan(3.4, 0, 2.6); b.cyl((-4.6, 1.6, Z), .05, 3.4, 'duz', 0xc8ccc8, n=6); [b.box((-4.6, 1.6, Z + 2 + i * .45), (1.2 - i * .3, .04, .04), 'duz', 0xc8ccc8) for i in range(3)]; return b

def atolye():
    b = Bina('atolye', 15, 9, 13); H, t = 4.2, .4; b.zemin('beton', 0xb0aca4); T = 0xe8d8cc
    K, P = [(-5, 2.4, 0, 2.8), (5, 2.4, 0, 2.8)], [(-1.6, 2.2, 1, 3), (1.6, 2.2, 1, 3)]; b.odalar(H, t, 'ftugla', on=K + P, arka=[(x, 1.8, 1.2, 3) for x in (-5, -1.7, 1.7, 5)], sol=[(-1.4, 1.8, 1, 2.8)], sag=[(-1.4, 1.8, 1, 2.8)], tout=T, tin=0xc8c0b4)
    n = 3; w = b.W / n # testere dişi çatı
    for i in range(n):
        x0 = -b.W / 2 + i * w; al = math.atan2(1.7, w - .2); L = (w - .2) / math.cos(al) + .1; b.box((x0 + w / 2 + .1, 0, H + .85 + .02), (L, 9.4, .12), 'oluklu', 0x98a098, (0, -al, 0), sub=1.4, grain=0, hit='metal'); b.box((x0 + w - .06, 0, H), (.12, 9.2, .5), 'ftugla', T, sub=1.4, hit='rock'); [b.box((x0 + w - .06, -4.5 + k * 1.125, H + .5), (.07, .07, 1.2), 'duz', 0x4a5452) for k in range(9)]; [b.box((x0 + w - .06, 0, H + z), (.09, 9.2, .08), 'duz', 0x4a5452) for z in (.5, 1.1, 1.66)]
        for sg in (-1, 1): p = [(x0 + .02, H), (x0 + w - .1, H), (x0 + w - .1, H + 1.7)]; y = sg * 4.3; q = [(p[k][0], y + sg * .2, p[k][1]) for k in ((0, 1, 2) if sg < 0 else (2, 1, 0))]; b.face(q, [(v[0], v[2]) for v in q], 'ftugla', rgb(T)); q = [(p[k][0], y - sg * .2, p[k][1]) for k in ((2, 1, 0) if sg < 0 else (0, 1, 2))]; b.face(q, [(v[0], v[2]) for v in q], 'ftugla', rgb(0xc8c0b4))
    for x in (-5, 0, 5): b.box((x - 2.5, 0, H - .3), (.16, 8.4, .28), 'duz', 0x5c6460)
    for y in (-3.4, 3.4): b.box((0, y, H - .55), (14.3, .2, .26), 'duz', 0xc89030)
    b.box((1.2, 0, H - .28), (.4, 6.9, .34), 'duz', 0xc89030); b.box((1.2, .6, H - .6), (.5, .5, .34), 'duz', 0x505854); b.cyl((1.2, .6, 2.5), .012, 1.15, 'duz', 0x202020, n=4); b.box((1.2, .6, 2.3), (.12, .05, .22), 'duz', 0x707470)
    for x in (-7.4, -3.4, 3.4, 7.4): b.box((x, -4.56, 0), (.55, .2, H), 'ftugla', T, sub=1)
    b.box((0, -4.56, H - .05), (15.3, .3, .24), 'beton', 0xb8b0a4, bev=.04); [b.box((x, -4.55, h), (w2 + .4, .2, .28), 'beton', 0xb8b0a4, bev=.03) for x, w2, h in ((-5, 2.4, 2.8), (5, 2.4, 2.8), (-1.6, 2.2, 3), (1.6, 2.2, 3))]
    [b.kapi('on', x, w2, 2.8, t, 'duz', 0x4a5452, kanat=0x6a7a70, km='oluklu') for x, w2, *_ in K]
    for y, L in (('on', [(-1.6, 2.2, 1, 3), (1.6, 2.2, 1, 3)]), ('arka', [(x, 1.8, 1.2, 3) for x in (-5, -1.7, 1.7, 5)]), ('sol', [(-1.4, 1.8, 1, 2.8)]), ('sag', [(-1.4, 1.8, 1, 2.8)])):
        for x, w2, z0, z1 in L: b.pencere(y, x, w2, z0, z1, t, 'duz', 0x4a5452); p, rz = b.yer(y, x); [b.box(p + M.Rotation(rz, 4, 'Z') @ V((0, .2, z0 + k * (z1 - z0) / 3 - .02)), (w2 * (1 if k < 2 else .5), .04, .04), 'duz', 0x4a5452, (0, 0, rz)) for k in (1, 2)]
    def torna(x, y, rz=0):
        R = M.Rotation(rz, 4, 'Z'); at = lambda u, v, z: V((x, y, z)) + R @ V((u, v, 0)); r = (0, 0, rz); b.box(at(0, 0, .05), (2.1, .6, .7), 'duz', 0x4f6a5c, r, bev=.03, hit='metal'); b.box(at(-.75, 0, .75), (.6, .55, .5), 'duz', 0x4f6a5c, r, bev=.05, hit='metal'); b.cyl(at(-.45, 0, 1.02), .17, .16, 'duz', 0x9a9c98, (0, PI / 2, rz), n=12); b.cyl(at(-.3, 0, 1.02), .05, 1.1, 'duz', 0xb0b0a8, (0, PI / 2, rz), n=8); b.box(at(.85, 0, .75), (.35, .4, .4), 'duz', 0x4f6a5c, r, bev=.04); b.box(at(.2, -.1, .75), (.35, .5, .16), 'duz', 0x80847c, r); b.block(x, y, 1.05, .32, 1.2, rz)
    torna(-2.6, .8); torna(2.4, .8); torna(0, -1.7); b.tezgah(-5.4, 3.8, 2.6, .7, .95, 0, 'duz', 0x5a6058); b.tezgah(1, 3.85, 3, .65, .95, 0, 'duz', 0x5a6058); b.raf(5.4, 3.8, 2.4, .5, 2.2, mat='duz', tint=0x5a6460); b.dolap(6.9, .6, 3, -PI / 2, 0x5a6a80); b.kasa(-6.7, .8, .9); b.fici(-6.8, -3.9, 0x9a4a28); b.fici(-6.75, 1.8, 0x3a5a48); b.kasa(-3.3, -3.4, .8); b.cuvallar(3.2, -3.3, 2, 3)
    for i in range(5): b.box((-6.3 + i * .42, 4.27, 1.5 + (i % 2) * .1), (.08, .04, .4), 'duz', 0x707468, (0, i * .2, 0))
    b.lamba(-5, -.4, 3.4, 10, 12, 0xffc27a, .8); b.lamba(5, -.4, 3.4, 10, 12, 0xffc27a, .8); b.lamba(0, 2.2, 3.4, 10, 12, 0xffc27a, .8); return b

def kumanda():
    b = Bina('kumanda', 12, 7, 14); H, t = 3, .36; b.zemin('sac', 0x9a9a90); C = 0xd8d4c8
    K, P = [(-4.5, 1.8, 0, 2.3), (4.5, 1.8, 0, 2.3)], [(0, 5, 1, 2.3)]; b.odalar(H, t, 'bduvar', on=K + P, arka=[(-3.6, 1.4, 1.2, 2.2)], sol=[(-.4, 1.8, 1, 2.2)], sag=[(-.4, 1.8, 1, 2.2)], tout=C, tin=0xb8c4b8); b.tavan(H, .3, 'bduvar', C, over=.4, alt='bduvar', talt=0xc8ccc0)
    [b.box((x, y, H + .3), s, 'bduvar', C) for x, y, s in ((0, -3.75, (12.8, .2, .4)), (0, 3.75, (12.8, .2, .4)), (-6.3, 0, (.2, 7.4, .4)), (6.3, 0, (.2, 7.4, .4)))]; b.box((-3, 1, H + .3), (2, 1.6, 1.1), 'duz', 0x8a928c, bev=.04, hit='metal'); [b.box((-3, .19, H + .45 + i * .14), (1.7, .03, .06), 'duz', 0x505854) for i in range(6)]; b.cyl((2.6, 1.6, H + .3), .45, 2.4, 'pas', 0xb0a498, n=14, hit='metal'); b.cyl((2.6, 1.6, H + 2.7), .6, .2, 'pas', 0xa09488, n=14)
    b.box((0, -3.6, .86), (5.4, .5, .14), 'bduvar', C); b.box((0, -3.6, 2.3), (5.4, .5, .2), 'bduvar', C); [b.box((x, -3.5, 1), (.09, .12, 1.3), 'duz', 0x404a48) for x in (-1.25, 0, 1.25)]
    for z, r, c in ((2.62, .13, 0xb07048), (2.92, .09, 0x7a8a80)): b.cyl((-6.2, -3.68, z), r, 12.4, 'duz', c, (0, PI / 2, 0), n=10); [b.cyl((x, -3.68, z), r * 1.35, .08, 'duz', mul(rgb(c), .8), (0, PI / 2, 0), n=10) for x in (-5, -2.4, 0, 2.4, 5)]
    [b.kapi('on', x, w, 2.3, t, 'duz', 0x8a5030, km='sac') for x, w, *_ in K]; b.pencere('arka', -3.6, 1.4, 1.2, 2.2, t, 'duz', 0x404a48); [b.pencere(y, -.4, 1.8, 1, 2.2, t, 'duz', 0x404a48) for y in ('sol', 'sag')]
    b.panel(0, 2.95, 4.2, 2, 0, 0x74867c, masa=True); b.panel(4.6, 3, 1.6, 1.9, 0, 0x74867c); b.tezgah(0, .2, 3, .7, 1.02, 0, 'duz', 0x6a7870, 0x808a80); [b.box((x, .2, 1.03), (.5, .36, .22), 'duz', 0x3a4440, (.0, 0, 0), bev=.02) for x in (-.9, .8)]; [b.box((x, .015, 1.08), (.36, .012, .1), 'isik', 0x40a080) for x in (-.9, .8)]; b.dolap(-5.4, 1, 3, PI / 2, 0x7a6a50); b.masa(5.1, -.2, 1.5, .7, rz=PI / 2, mat='duz', tint=0x707a74); b.tabure(4.2, .2); b.fici(-3, 2.9, 0xb03828); b.cuvallar(0, -2.7, 4, 2); b.kasa(-2.5, -1.4, .7)
    for i in range(3): b.cyl((-5.75, -3 + i * .1, 2.5 - i * .15), .06, 5.9, 'duz', (0xb07048, 0x7a8a80, 0xa09048)[i], (-PI / 2, 0, 0), n=8)
    b.floresan(-3, 0, 2.85, c=0xffe8c0); b.floresan(3, 0, 2.85, c=0xffe8c0); b.floresan(0, 1.8, 2.85, c=0xffe8c0); b.box((-6.15, -3.62, 1.2), (.01, .01, .01), 'duz', 0); return b

def salon():
    b = Bina('salon', 13, 8.5, 15); H, t = 3.3, .16; T = 0xd8b898; b.zemin('tahta', 0xc0a890, etek='tahta', te=0x9a8470)
    K, P = [(-3.9, 1.9, 0, 2.4), (3.9, 1.9, 0, 2.4)], [(-1.2, 1.3, .95, 2.2), (1.2, 1.3, .95, 2.2)]; Y = [(-1.2, 1.3, .95, 2.2), (1.6, 1.3, .95, 2.2)]; b.odalar(H, t, 'tahta', on=K + P, arka=[(-4, 1.2, 1, 2.1), (4, 1.2, 1, 2.1)], sol=Y, sag=Y, tout=T, tin=0xc8a888, surf='wood')
    for x in (-b.W / 2 + t / 2, b.W / 2 - t / 2): b.kalkan(x, b.D, H, 1.7, t, 'tahta', tint=rgb(T))
    b.besik(b.W, b.D - .3, H, 1.7, 'oluklu', 0xa07858, over=.15, mertek=1.6); b.kirisler(H - .1, b.W, b.D - .2, 2.1)
    # yalancı cephe
    b.wall((-6.6, -4.28), (6.6, -4.28), 2.3, .14, 'tahta', z0=H, tout=T, tin=0xa88868, surf='wood'); b.wall((-3, -4.28), (3, -4.28), .9, .14, 'tahta', z0=H + 2.3, tout=T, tin=0xa88868, surf='wood'); [b.box((s * 4.8, -4.32, H + 2.28), (3.7, .32, .14), 'tahta', 0x8a5a3c, grain=0) for s in (-1, 1)]; b.box((0, -4.32, H + 3.18), (6.3, .36, .16), 'tahta', 0x8a5a3c, grain=0); b.tabela('on', 0, H + 1.05, 6.4, 1.05, 0x7a3a28, out=.14); [b.box((-2.35 + i * .94, -4.44, H + 1.25), (.5, .03, .62), 'duz', 0xe8d8a8) for i in range(6)]; [b.box((-2.35 + i * .94, -4.452, H + 1.4), (.2, .03, .3), 'duz', 0x7a3a28) for i in range(6) if i in (0, 1, 3, 4)]; [b.box((s * 2.8, 0 - 3.4, H + .1), (.1, 1.9, .1), 'tahta', 0x8a6a50, (.9, 0, 0)) for s in (-1, 1)]
    b.box((0, -5, 2.72), (13, 1.5, .07), 'tahta', 0xa88468, (.14, 0, 0), grain=1, hit='wood', sub=1.6); [b.box((x, -4.7, 2.25), (.09, .9, .09), 'tahta', 0x8a5a3c, (.75, 0, 0)) for x in (-6.2, -2.5, 0, 2.5, 6.2)]
    [b.kapi('on', x, w, 2.4, t, tint=0x8a5a3c) for x, w, *_ in K]; [b.box((x + u * .68, -4.1 + .42, .75), (.8, .04, 1.05), 'tahta', 0xa86a44, (0, 0, -u * 1.2), grain=2) for x in (-3.9, 3.9) for u in (-1, 1)]
    [b.pencere('on', x, 1.3, .95, 2.2, t, tint=0x8a5a3c, denizlik='tahta') for x in (-1.2, 1.2)]; [b.pencere(y, x, 1.3, .95, 2.2, t, tint=0x8a5a3c, denizlik='tahta', kepenk=0x8a5a3c) for y in ('sol', 'sag') for x in (-1.2, 1.6)]; [b.pencere('arka', x, 1.2, 1, 2.1, t, denizlik='tahta', tahta=2) for x in (-4, 4)]
    b.tezgah(0, 1.9, 6, .7, 1.1, 0, 'tahta', 0x8a4a30, 0xc08a60); b.cyl((-3, 1.5, .28), .025, 6, 'duz', 0xb89048, (0, PI / 2, 0), n=6); b.raf(-1.6, 3.95, 2.8, .4, 2.3, ne='sise', tint=0x8a5a40); b.raf(1.6, 3.95, 2.8, .4, 2.3, ne='sise', tint=0x8a5a40); [b.tabure(x, 1.15) for x in (-2, -.7, .8, 2.1)]
    def yuvarlak(x, y, dev=False):
        if dev: b.cyl((x, y - .35, .55), .62, .05, 'tahta', 0xb08a64, (PI / 2 - .1, 0, .3), n=16, hit='wood'); b.box((x + .1, y, .5), (.1, .7, .1), 'tahta', 0x9a7454, (0, 0, .3)); b.block(x, y - .2, .62, .3, 1.15, .3); return
        b.cyl((x, y, .75), .62, .05, 'tahta', 0xb08a64, n=16, hit='wood'); b.cyl((x, y, .05), .09, .7, 'tahta', 0x9a7454, n=8); b.cyl((x, y, .05), .3, .06, 'tahta', 0x9a7454, n=8); b.block(x, y, .5, .5, .8); b.cyl((x + .2, y, .8), .04, .22, 'duz', 0x6a4020, n=7, r2=.02); [b.cyl((x - .15 + k * .12, y - .2, .8), .03, .07, 'duz', 0xc8d0c8, n=7) for k in range(2)]
    yuvarlak(-5, -.4); yuvarlak(5, -.6, True); yuvarlak(.1, -1.8); b.tabure(-5.4, -1.4, .3); b.tabure(-4.2, .4, .2); b.tabure(1, -2.4, .5); b.tabure(5.7, .6, .2, yan=True); b.box((5.7, 2.9, .05), (.65, 1.6, 1.25), 'tahta', 0x6a3a28, bev=.02, hit='wood', col=True); b.box((5.3, 2.9, .72), (.35, 1.45, .1), 'tahta', 0x6a3a28); b.box((5.28, 2.9, .82), (.24, 1.35, .02), 'duz', 0xe8e4d8); b.fici(-5.9, 3.3, 0x8a5a3c, 'tahta'); b.fici(-5.3, 3.6, 0x8a5a3c, 'tahta'); b.fici(-5.8, 2.6, 0x8a5a3c, 'tahta')
    b.lamba(-3.8, -.8, 2.6); b.lamba(3.8, -.8, 2.6); b.lamba(0, .8, 2.6); return b

def kerpic():
    b = Bina('kerpic', 11.5, 7.5, 16); H, t = 3, .55; C = 0xf0b888; b.zemin('kizil', 0xf0d8b8, etek='siva', te=0xc89868)
    K, P = [(-3.6, 1.8, 0, 2.2), (3.6, 1.8, 0, 2.2)], [(0, 1.5, 1, 2)]; b.odalar(H, t, 'siva', on=K + P, arka=[(-3, 1, 1.1, 2), (3, 1, 1.1, 2)], sol=[(-.6, 1.3, 1, 2)], sag=[(-.6, 1.3, 1, 2)], tout=C, tin=0xf0d0a8)
    b.tavan(H, .3, 'siva', C, alt='tahta', talt=0xa88868); [b.box((x, y, H + .3), s, 'siva', C, bev=.08, hit='rock') for x, y, s in ((0, -3.5, (11.6, .5, .55)), (0, 3.5, (11.6, .5, .55)), (-5.5, 0, (.5, 6.5, .55)), (5.5, 0, (.5, 6.5, .55)))]; [b.box((s * 5.45, -3.45, H + .4), (.8, .75, .85), 'siva', C, bev=.12) for s in (-1, 1)]
    for i in range(9): b.cyl((-5 + i * 1.25, -4.35, H - .15), .1, 8.7, 'tahta', 0x9a7a5c, (-PI / 2, 0, 0), n=8)
    for x, w, *_ in K: b.box((x, -3.75, 2.2), (2.5, .5, .24), 'tahta', 0x8a6a4c, bev=.02, grain=0); b.box((x, -3.72, -.1), (2.2, .7, .14), 'tas', 0xe0c8a8, bev=.03)
    b.box((0, -3.74, 2), (2, .44, .2), 'tahta', 0x8a6a4c, grain=0); b.pencere('on', 0, 1.5, 1, 2, t, tint=0x3f8088, kepenk=0x3f8088, denizlik=None); [b.pencere('arka', x, 1, 1.1, 2, t, tint=0x3f8088, denizlik=None) for x in (-3, 3)]; [b.pencere(y, -.6, 1.3, 1, 2, t, tint=0x3f8088, denizlik=None) for y in ('sol', 'sag')]
    b.wall((1.3, 3.2), (1.3, -1.2), H, .3, 'siva', ops=[(2.4, 1.7, 0, 2.2)], tout=0xf0d0a8, tin=0xf0d0a8); b.box((-4.6, 2.5, .05), (1.2, 1.2, 1), 'siva', C, bev=.15, hit='rock', col=True); b.cyl((-4.6, 2.5, 1.05), .55, .6, 'siva', C, n=14, r2=.25); b.box((-4.6, 1.88, .3), (.5, .04, .4), 'isik', 0xff7a30); b.cyl((-4.6, 2.5, 1.6), .2, 1.5, 'siva', C, n=10); b.lamps.append([-4.4, 1.5, .8, 0xff8a40, 6, 6, .5])
    b.masa(-1.4, .4, 1.7, .9); b.tabure(-.4, -.4, .2); b.tabure(-2.6, .6, .4); b.raf(-1.4, 2.98, 2, .4, 1.9, ne='comlek'); b.ranza(4, 2.7, kat=1, bat=0xa84838); b.kasa(4.7, .4, .7); b.cuvallar(2.6, -2.7, 2, 2, tint=0xc0a078); b.cuvallar(-1.5, -2.7, 3, 2, tint=0xc0a078)
    for x, y, s in ((-4.8, -.3, 1), (-4.7, .5, .8), (2, 1.9, .9), (-5, -1.1, .7)): b.cyl((x, y, .05), .16 * s, .35 * s, 'duz', 0xb06840, n=12, r2=.32 * s, col=False); b.cyl((x, y, .05 + .35 * s), .32 * s, .32 * s, 'duz', 0xa86038, n=12, r2=.16 * s); b.cyl((x, y, .05 + .67 * s), .2 * s, .06, 'duz', 0xb87048, n=12); b.block(x, y, .26 * s, .26 * s, .75 * s)
    for i in range(6): b.cyl((-3.4 + i * .5, -3.8, 2.75), .05, .4, 'duz', 0xb83020, (PI, 0, 0), n=6, r2=.015)
    b.lamba(-2.6, -.8, 2.5); b.lamba(3.2, -.4, 2.5); return b

def dagevi():
    b = Bina('dagevi', 12, 7.8, 17); H, t = 2.8, .26; b.zemin('tahta', 0xb8a088, etek='tas', te=0xc0c0c0); T = 0xb08c6c
    K, P = [(-4, 1.8, 0, 2.2), (4, 1.8, 0, 2.2)], [(0, 1.8, .95, 2)]; A = [(-3.6, 1.2, 1, 2)]; Y = [(-1, 1.3, .95, 2)]; b.odalar(H, .14, 'tahta', on=K + P, arka=A, sol=Y, sag=Y, tout=0x6a5444, tin=0xc8a888, surf='wood', W=11.8, D=7.6)
    # tomruklar: açıklıklarda kesilir
    R = .145; nz = round(H / (R * 1.86))
    def tomruk(yuz, L, ops, W, D):
        for i in range(nz):
            z = .1 + i * R * 1.86; e = [-L / 2 - .3, L / 2 + .3]; cut = sorted((o[0] - o[1] / 2, o[0] + o[1] / 2) for o in ops if o[2] - R * .4 < z + R < o[3] + R * .9); a = e[0]
            for c0, c1 in [*cut, (e[1], e[1])]:
                if c0 - a > .1: p, rz = b.yer(yuz, 0, W, D); sg = -1 if yuz in ('arka', 'sol') else 1; m = sg * a if sg > 0 else sg * c0; q = p + M.Rotation(rz, 4, 'Z') @ V((m, .06, z + R)); b.cyl(q, R, c0 - a, 'tahta', T, (0, PI / 2, rz), n=8)
                a = c1
    tomruk('on', 12, K + P, 12, 7.8); tomruk('arka', 12, A, 12, 7.8); tomruk('sol', 7.6, Y, 12, 7.8); tomruk('sag', 7.6, Y, 12, 7.8)
    for x in (-5.9, 5.9): b.kalkan(x, 7.6, H, 3, .16, 'tahta', tint=rgb(0xa08468))
    b.besik(12, 7.8, H, 3, 'tahta', 0x8a7868, over=.75, t=.14, mertek=1.5); b.kirisler(H - .12, 11.6, 7.4, 2.2, .2)
    b.baca(4.9, 3.1, .05, 6.8, 'tas', 1.1, rgb(0xd0d0d0)); b.block(4.9, 3.1, .6, .55, 2.8)
    b.box((2.6, 3.3, .05), (1.9, .9, 1.35), 'tas', 0xd0d0d0, sub=.7, hit='rock', col=True); b.box((2.6, 3.3, 1.4), (.9, .8, 1.5), 'tas', 0xd0d0d0, sub=.7, hit='rock'); b.box((2.6, 2.82, .2), (.95, .03, .75), 'duz', 0x100c0a); b.box((2.6, 2.79, .22), (.6, .03, .34), 'isik', 0xff7a28); [b.cyl((2.3 + i * .12, 2.74, .22 + i * .05), .05, .5, 'tahta', 0x4a3828, (0, PI / 2, .2 * i), n=6) for i in range(3)]; b.box((2.6, 3.15, 1.38), (2.2, 1, .1), 'tahta', 0x9a7a5c); b.lamps.append([2.6, 2.2, .7, 0xff8a40, 9, 12, .8])
    [b.kapi('on', x, w, 2.2, t, tint=0x7a5c44, kanat=0x8a5a3c) for x, w, *_ in K]; b.pencere('on', 0, 1.8, .95, 2, t, kepenk=0x7a3a2c, tint=0xe0d4c0, denizlik='tahta'); b.pencere('arka', -3.6, 1.2, 1, 2, t, tint=0xe0d4c0, denizlik='tahta'); [b.pencere(y, -1, 1.3, .95, 2, t, kepenk=0x7a3a2c, tint=0xe0d4c0, denizlik='tahta') for y in ('sol', 'sag')]
    b.masa(-.6, .5, 2.2, 1); b.sira(-.6, 1.35, 2); b.sira(-.6, -.35, 2); b.ranza(-4.7, 3, kat=2, tint=0x7a5c44, bat=0x9a3a30); b.raf(-1.8, 3.45, 1.6, .4, 1.9, ne='comlek'); b.kasa(5.1, .8, .7); b.kasa(-5.3, .2, .75); b.cuvallar(1.9, -2.9, 2, 2); b.box((.9, 1.9, .06), (2.6, 1.7, .02), 'cuval', 0xa84838)
    for i in range(12): b.cyl((-6.2 + (i % 4) * .02, 1 + (i % 4) * .29 + (i // 4 % 2) * .12, .12 + (i // 4) * .24), .13, .05, 'tahta', 0xc8a880, (0, -PI / 2, 0), n=8)
    b.lamba(-3.4, -.6, 2.35); b.lamba(3.2, -.6, 2.35); return b

def karakol():
    b = Bina('karakol', 12.5, 7.4, 18); H, t = 3, .5; C = 0xe0e0e0; b.zemin('beton', 0xb8b8b8, etek='tas', te=0xc0c0c0)
    K, P = [(-4.5, 1.8, 0, 2.25), (4.5, 1.8, 0, 2.25)], [(-1.4, 1.7, 1, 2), (1.4, 1.7, 1, 2)]; b.odalar(H, t, 'tas', 'siva', on=K + P, arka=[(-3, 1.2, 1.1, 2), (3, 1.2, 1.1, 2)], sol=[(-.6, 1.6, 1, 2)], sag=[(-.6, 1.6, 1, 2)], tout=C, tin=0xd8dcd8)
    for x in (-b.W / 2 + t / 2, b.W / 2 - t / 2): b.kalkan(x, b.D, H, 1.7, t, 'tas', 'siva', tint=rgb(C))
    b.besik(b.W, b.D, H, 1.7, 'oluklu', 0x5a7a68, over=.5, mertek=1.4); b.kirisler(H - .1, b.W - .8, b.D - .6, 2.1); [b.box((x, -3.75, h), (w + .6, .16, .28), 'beton', 0xc8c8c8, bev=.03) for x, w, h in ((-4.5, 1.8, 2.25), (4.5, 1.8, 2.25), (-1.4, 1.7, 2), (1.4, 1.7, 2))]
    [b.kapi('on', x, w, 2.25, t, 'duz', 0x4a5a50, kanat=0x4a6a58) for x, w, *_ in K]; [b.pencere('on', x, 1.7, 1, 2, t, tint=0x4a5a50) for x in (-1.4, 1.4)]; [b.pencere('arka', x, 1.2, 1.1, 2, t, tint=0x4a5a50, tahta=2) for x in (-3, 3)]; [b.pencere(y, -.6, 1.6, 1, 2, t, tint=0x4a5a50) for y in ('sol', 'sag')]
    b.wall((-2.2, 3.2), (-2.2, -1.2), H - .1, .16, 'tahta', ops=[(2.6, 1.7, 0, 2.2)], tout=0xb8a890, tin=0xb8a890, surf='wood'); b.ranza(-4.9, 2.7); b.ranza(-3.4 + .1, 2.7 - 9) if 0 else None; b.dolap(-5.6, .4, 2, PI / 2, 0x5a6a5c); b.masa(1, .8, 2.4, 1.2); b.box((1, .8, .785), (1.8, .9, .01), 'duz', 0xd8d0a8); b.telsiz(2, 2.75, .8, 0); b.masa(2, 2.8, 1.6, .7); b.tabure(1.9, 2); b.tabure(-.4, .4, .3); b.soba(5.2, 2.5, 4); b.raf(-.6, 2.95, 1.6, .4, 1.9)
    b.box((4.2, 3.05, .05), (1.1, .25, 1.4), 'tahta', 0x6a5a48, hit='wood', col=True); [b.box((3.85 + i * .23, 2.88, .2), (.05, .06, 1.15), 'duz', 0x24261f) for i in range(4)]; [b.box((3.85 + i * .23, 2.88, .16), (.055, .09, .4), 'tahta', 0x8a5a38) for i in range(4)]; b.kasa(5.4, -.2, .75); b.kasa(5.4, .65, .7, rz=.15); b.cuvallar(0, -2.7, 4, 2); b.kasa(-5.4, -.9, .7)
    b.lamba(-4, -.8, 2.5); b.lamba(1.2, -.8, 2.5); b.lamba(4.4, -.4, 2.5); b.tabela('on', 0, 2.42, 1.8, .4, 0x3a5a6a); b.cyl((6, -3.4, 4), .04, 3, 'duz', 0x9aa0a0, n=6); return b

def gise():
    b = Bina('gise', 10, 4.6, 19); H, t = 2.8, .16; b.zemin('duz', 0x8a8a84, etek='beton'); C, S = 0xe8e4d4, 0x3f7a70
    K, P = [(-3.8, 1.7, 0, 2.2), (3.8, 1.7, 0, 2.2)], [(-1, 1.6, 1.05, 2.1), (1, 1.6, 1.05, 2.1)]; b.odalar(H, t, 'duz', on=K + P, sol=[(0, 1.6, 1, 2.1)], sag=[(0, 1.6, 1, 2.1)], tout=C, tin=0xd0d4c8); b.tavan(H, .2, 'duz', 0x4a5450, over=.25, alt='duz', talt=0xd8d8cc, surf='metal')
    b.box((0, -2.33, 2.35), (10.1, .06, .42), 'duz', S); [b.box((-3.6 + i * 1.2, -2.37, 2.44), (.7, .02, .24), 'isik', 0xe8e0c0) for i in (2, 3, 4)]
    for y, s, L in ((-2.32, 0, 10), ): # çini kuşağı
        for x0, x1 in ((-5, -4.7), (-2.9, 2.9), (4.7, 5)):
            n = max(1, round((x1 - x0) / .2)); [b.box((x0 + (i + .5) * (x1 - x0) / n, y, .02 + k * .2), ((x1 - x0) / n - .012, .025, .188), 'duz', mul(rgb(S if k < 4 else C), 1), sh=.12) for i in range(n) for k in range(5)]
    [b.kapi('on', x, w, 2.2, t, 'duz', 0x384440, km='sac') for x, w, *_ in K]
    for x in (-1, 1): b.pencere('on', x, 1.6, 1.05, 2.1, t, 'duz', 0xb09048, denizlik='duz', cita=False); [b.box((x + (i - 3) * .24, -2.24, 1.3), (.025, .025, .8), 'duz', 0xb09048) for i in range(7) if (i + x) % 4 != 1]
    [b.pencere(y, 0, 1.6, 1, 2.1, t, 'duz', 0x384440, denizlik=None) for y in ('sol', 'sag')]; b.tezgah(0, -1.75, 4.6, .5, 1.02, 0, 'tahta', 0x7a5a44); b.box((-1, -1.75, 1.03), (.4, .3, .26), 'duz', 0x303838, bev=.02); b.box((1, -1.75, 1.03), (.4, .3, .26), 'duz', 0x303838, bev=.02); b.dolap(-1.6, 1.95, 3, tint=0x6a7a70); b.raf(.8, 1.98, 1.6, .38, 2); b.masa(3.2, 1.75, 1.5, .7); b.telsiz(3, 1.8); b.tabure(-.6, -.8); b.tabure(1.2, -.7, .3); b.kasa(-4.4, 1.7, .7); b.kasa(-3.6, 1.8, .6, rz=.2)
    b.floresan(-3, 0, 2.7); b.floresan(0, 0, 2.7); b.floresan(3, 0, 2.7); return b

def trafo():
    b = Bina('trafo', 10, 6, 20); H, t = 3.2, .32; b.zemin('beton', 0xa8a49c); T = 0xd8ccc0
    K, P = [(-3.7, 1.8, 0, 2.3), (3.7, 1.8, 0, 2.3)], [(0, 2.4, 1, 2.2)]; b.odalar(H, t, 'ftugla', on=K + P, arka=[(0, 2, 1.1, 2.2)], sol=[(-.4, 1.4, 1, 2.1)], sag=[(-.4, 1.4, 1, 2.1)], tout=T, tin=0xb8b4a8); b.tavan(H, .26, 'bduvar', 0xc0bcb0, over=.2, alt='bduvar')
    [b.kapi('on', x, w, 2.3, t, 'duz', 0xb08a28, kanat=0x5a6460, km='sac') for x, w, *_ in K]; b.pencere('on', 0, 2.4, 1, 2.2, t, 'duz', 0x3c4644); b.pencere('arka', 0, 2, 1.1, 2.2, t, 'duz', 0x3c4644); [b.pencere(y, -.4, 1.4, 1, 2.1, t, 'duz', 0x3c4644) for y in ('sol', 'sag')]
    [b.box((x, -3.04, h), (w + .4, .18, .24), 'beton', 0xb8b4a8, bev=.03) for x, w, h in ((-3.7, 1.8, 2.3), (3.7, 1.8, 2.3), (0, 2.4, 2.2))]
    for x in (-1.5, 1.5): # trafo
        b.box((x, .7, .05), (1.4, 1, 1.35), 'duz', 0x5f6e64, bev=.04, hit='metal', col=True); [b.box((x + (i - 4) * .15, .12, .25), (.05, .18, 1), 'duz', 0x54625a) for i in range(9)]; [b.cyl((x + u * .4, .7, 1.4), .06, .4, 'duz', 0x8a4a34, n=8) for u in (-1, 0, 1)]; [b.cyl((x + u * .4, .7, 1.48 + k * .1), .1, .03, 'duz', 0x8a4a34, n=8) for u in (-1, 0, 1) for k in range(3)]; [b.cyl((x + u * .4, .7, 1.8), .02, 1.4, 'duz', 0x202020, n=5) for u in (-1, 0, 1)]
    b.panel(-3.4, 2.5, 1.8, 2, 0, 0x74807a); b.panel(3.4, 2.5, 1.8, 2, 0, 0x74807a); b.kasa(-4.3, .3, .7); b.fici(4.4, .4, 0x3a5a48); b.cuvallar(0, -2, 4, 2); [b.box((x, -3.2, 1.5), (.4, .02, .36), 'duz', 0xe8c020, (0, PI / 4, 0)) for x in (-2.2, 2.2)]
    for i in range(4): b.cyl((-4.7, 2.76 - i * .08, 2.7 + i * .08), .035, 9.4, 'duz', (0x202020, 0x8a4030, 0x303848, 0x202020)[i], (0, PI / 2, 0), n=6)
    b.lamba(-3, -.8, 2.7, c=0xffc47a); b.lamba(3, -.8, 2.7, c=0xffc47a); return b

def kogus():
    b = Bina('kogus', 9, 11, 21); t = .2; R = 4.42; b.zemin('beton', 0xa0a49c); T = 0x8a9a84
    # yarım silindir sac kabuk; ön ve arka yüzler tuğla
    n, m = 20, 11
    for i in range(n):
        a0, a1 = PI * i / n, PI * (i + 1) / n
        for sg, r in ((1, R + .05), (-1, R)):
            for k in range(m):
                y0, y1 = -5.6 + k * 11.2 / m, -5.6 + (k + 1) * 11.2 / m; q = [(r * math.cos(a0), y0, r * math.sin(a0)), (r * math.cos(a1), y0, r * math.sin(a1)), (r * math.cos(a1), y1, r * math.sin(a1)), (r * math.cos(a0), y1, r * math.sin(a0))]; uv = [(a0 * r, y0), (a1 * r, y0), (a1 * r, y1), (a0 * r, y1)]; uv = [(v, u) for u, v in uv]
                if sg > 0: q.reverse(); uv.reverse()
                q = [(x, y, z) for x, y, z in q]; b.ic = sg < 0; b.face(q[::-1] if False else q, uv, 'oluklu', rgb(T if sg > 0 else 0xb8bcb0), True); b.ic = False
        a = (a0 + a1) / 2; b.hitbox(M.Translation((R * math.cos(a), 0, R * math.sin(a))) @ M.Rotation(-(a - PI / 2), 4, 'Y'), (PI * R / n + .02, 11.2, .1), 'metal')
    for y in (-5.6, -2.8, 0, 2.8, 5.6):
        for i in range(n): a = PI * (i + .5) / n; b.box((R * 1.005 * math.cos(a), y, R * 1.005 * math.sin(a) - (0 if abs(y) > 5 else .07)), (PI * R / n + .03, .1, .12), 'duz', 0x4a5248, (0, -(a - PI / 2), 0))
    for y in (-5.36, 5.36):
        for i in range(n): a = PI * (i + .5) / n; b.box(((R - .3) * math.cos(a), y, (R - .3) * math.sin(a)), (PI * R / n + .03, .34, .36), 'ftugla', 0xb0a89c, (0, -(a - PI / 2), 0), grain=1)
    f = lambda x: math.sqrt(max(0, R * R - (x - 4.4) ** 2)) - .02
    K = [(-2.1, 1.7, 0, 2.25), (2.1, 1.7, 0, 2.25)]
    for y, sg, ops in ((-5.3, 1, K + [(0, 1.3, 1, 2.1)]), (5.3, -1, [(-1.8, 1.3, 1.1, 2.1), (1.8, 1.3, 1.1, 2.1)])): b.wall((-4.4 * sg, y), (4.4 * sg, y), R, .24, 'ftugla', 'siva', [(4.4 + sg * o[0], *o[1:]) for o in ops], tout=0xc0b8ac, tin=0xb8c0b0, top=f, dy=.11)
    for s in (-1, 1): b.block(s * 3.95, 0, .35, 5.4, 2)
    [b.kapi('on', x, w, 2.25, .24, 'duz', 0x4a5a48, D=10.84, kanat=None) for x, w, *_ in K]; b.pencere('on', 0, 1.3, 1, 2.1, .24, 'duz', 0x4a5a48, D=10.84); [b.pencere('arka', x, 1.3, 1.1, 2.1, .24, 'duz', 0x4a5a48, D=10.84) for x in (-1.8, 1.8)]
    [b.ranza(s * 2.75, y, PI / 2, bat=0x5f6848) for s in (-1, 1) for y in (-1.4, 1.2, 3.8)]; b.dolap(0, 4.8, 3, 0, 0x5a6a5c, 1.8); b.masa(0, 1.6, 1.5, .8, rz=PI / 2); b.tabure(.1, .3); b.soba(0, -1.2, 4.2); b.kasa(0, 3.4, .7); b.kasa(-2.9, -3.2, .7); b.cuvallar(0, -4.2, 2, 2); b.kasa(2.9, -3.1, .75); b.lamba(0, -3.2, 2.9); b.lamba(0, .4, 2.9); b.lamba(0, 3.2, 2.9); b.tabela('on', 0, 2.45, 1.7, .4, 0x4a5a48, D=10.84, out=.04); return b

def komutaodasi():
    b = Bina('komutaodasi', 13, 8, 22); H, t = 3.2, .42; b.zemin('beton', 0x9aa09c); C = 0xc8ccc4
    K, P = [(-4.8, 1.8, 0, 2.3), (4.8, 1.8, 0, 2.3)], [(0, 5, 1.05, 2)]; b.odalar(H, t, 'bduvar', on=K + P, arka=[(-4, 1.3, 1.2, 2.1), (4, 1.3, 1.2, 2.1)], sol=[(-.8, 1.7, 1.05, 2)], sag=[(-.8, 1.7, 1.05, 2)], tout=C, tin=0xa8b8ac); b.tavan(H, .36, 'bduvar', C, over=.35, alt='bduvar', talt=0xb8beb4)
    b.box((1.2, .8, H + .36), (5.4, 4.2, 2.1), 'bduvar', C, sub=1.2, hit='rock'); b.box((1.2, .8, H + 2.46), (6, 4.8, .26), 'bduvar', C, sub=1.4, hit='rock'); b.box((1.2, -1.34, H + 1.15), (4.6, .06, .8), 'isik', 0x5a7868); [b.box((1.2 + (i - 2.5) * .92, -1.4, H + 1.1), (.08, .1, .9), 'duz', 0x384440) for i in range(6)]
    b.cyl((-4, 1, H + .36), .16, 2.6, 'duz', 0x8a928c, n=10); b.cyl((-4, .85, H + 3), .16, .35, 'duz', 0xc8ccc8, (1, 0, .4), n=16, r2=1.2, cap=False); b.cyl((-4, .85, H + 3), .16, .34, 'duz', 0xa0a4a0, (1, 0, .4), n=16, r2=1.18); b.cyl((3.4, 2.4, H + 2.7), .05, 4.6, 'duz', 0xa03830, n=6); [b.box((3.4, 2.4, H + 3.8 + i * .7), (1.1 - i * .2, .04, .04), 'duz', 0xb0b4b0) for i in range(4)]; b.cyl((3.4, 2.4, H + 7.3), .09, .14, 'isik', 0xff3020, n=8)
    b.box((0, -4.05, .9), (5.5, .5, .15), 'bduvar', C); b.box((0, -4.1, 2), (5.6, .6, .2), 'bduvar', C); [b.box((x, -3.95, 1.05), (.1, .16, .95), 'duz', 0x384440) for x in (-1.25, 1.25)]; [b.kapi('on', x, w, 2.3, t, 'duz', 0x3c4a44, kanat=0x4a5c50, km='sac') for x, w, *_ in K]; [b.pencere('arka', x, 1.3, 1.2, 2.1, t, 'duz', 0x3c4a44) for x in (-4, 4)]; [b.pencere(y, -.8, 1.7, 1.05, 2, t, 'duz', 0x3c4a44) for y in ('sol', 'sag')]
    b.box((0, .4, .05), (3, 1.7, .82), 'duz', 0x4a5650, bev=.04, hit='metal', col=True); b.box((0, .4, .87), (2.8, 1.5, .03), 'isik', 0x2a5a4a); r = random.Random(1); [b.box((r.uniform(-1.2, 1.2), .4 + r.uniform(-.6, .6), .9), (r.uniform(.05, .5), .03, .006), 'isik', r.choice((0x90d0a0, 0xd07030, 0x90d0a0)), (0, 0, r.uniform(0, 3))) for _ in range(16)]
    b.panel(0, 3.35, 4.6, 2.2, 0, 0x56645e, masa=True); b.panel(5.75, 2.2, 1.8, 2, -PI / 2, 0x56645e); b.panel(-5.75, 2.2, 1.8, 2, PI / 2, 0x56645e); [b.box((x, 3.76, 2.35), (1.3, .06, .62), 'isik', c) for x, c in ((-1.5, 0x3a6a88), (0, 0x3a7a58), (1.5, 0x3a6a88))]; b.dolap(-2.9, -3.45 + 6.9, 2, 0, 0x5a6a60) if 0 else None; b.kasa(5.6, -.6, .75); b.kasa(-5.6, -.5, .75); b.cuvallar(0, -2.9, 5, 2); b.tabure(-1.8, 1.8); b.tabure(1.9, 1.7, .4); b.tezgah(-2.9, -1, 1.6, .5, 1, PI / 2, 'duz', 0x56645e, 0x707c74); b.tezgah(2.9, -1, 1.6, .5, 1, PI / 2, 'duz', 0x56645e, 0x707c74)
    b.floresan(-3.6, 0, 3.05, c=0xd8f0e8); b.floresan(0, .4, 3.05, c=0xd8f0e8); b.floresan(3.6, 0, 3.05, c=0xd8f0e8); return b

YER = [(ciftlikevi, batarya), (ciftlikevi, ahir), (tasev, kazievi), (dukkan, apartman), (gumruk, limanofis), (atolye, kumanda), (tasev, kerpic), (dagevi, karakol), (gise, trafo), (kogus, komutaodasi)]

def resim(bs, yol):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 20; sc.cycles.use_denoising = False; sc.render.resolution_x, sc.render.resolution_y = 560, 380; sc.view_settings.view_transform = 'AgX'
    w = bpy.data.worlds.new('gok'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.6, .72, .95, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .9
    L = bpy.data.objects.new('gunes', bpy.data.lights.new('gunes', 'SUN')); L.data.energy = 4; L.data.angle = .02; L.rotation_euler = (.85, .2, -.6); sc.collection.objects.link(L); bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, 0)); cam = bpy.data.objects.new('kam', bpy.data.cameras.new('kam')); sc.collection.objects.link(cam); sc.camera = cam
    for b in bs:
        for o in bs: o.ob.hide_render = o is not b
        for k, (p, h, f) in enumerate((((b.W * .75, -b.D / 2 - 10.5, 3.2), (0, 0, 2), 26), ((-b.W / 2 + .75, -b.D / 2 + .9, 1.75), (b.W * .3, b.D * .3, 1), 17))): cam.location = p; cam.rotation_euler = (V(h) - V(p)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = f; sc.render.filepath = f'{yol}/{b.name}{k}.png'; bpy.ops.render.render(write_still=True)

if __name__ == '__main__':
    a = sys.argv[1:]; no = [int(v) for v in a if v.isdigit()] or range(10); bpy.ops.wm.read_factory_settings(use_empty=True); hepsi = []
    for i in no: bs = [f().bitir() for f in YER[i]]; hepsi += bs; yaz(os.path.join(TEXD, f'bn{i}.gltf.json'), bs)
    if '--resim' in a: resim(hepsi, a[a.index('--resim') + 1])
    if '--blend' in a:
        for k, b in enumerate(hepsi): b.ob.location = ((k // 2) * 20, (k % 2) * 18, 0)
        bpy.ops.file.make_paths_relative() if bpy.data.filepath else None; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(DIR, 'binalar.blend'), compress=True, relative_remap=True)
