# Berlin: metro tünelinin tavanı. Bomba yemiş sokağın altındaki kemer önce ortadan çatlar, sonra döşeme, toprak ve kaldırım taşlarıyla hattın üstüne iner.
# z: tünel boyunca (12 m), x: enine (10,8 m), duvar üstü y = 2,8, tepe y = 6,4. Sağ kenar (x > 2,6) yıkılmaz: geçit orada kalır
from yikimlib import *
L, K0, YAN, TEP = 12, 5.4, 2.8, 6.4; acik = (.8, .78, .72)
def kemer(t): return np.array([K0 * math.sin(t), YAN + (TEP - YAN) * math.cos(t), 0])
n = 9; T0 = np.linspace(-math.pi / 2, math.pi / 2, n + 1); Z = hucre(-L / 2, L / 2, 6, .12)
for i in range(n):
    a, b = kemer(T0[i]), kemer(T0[i + 1]); m = (a + b) / 2; g = np.linalg.norm(b - a); ac = math.atan2(b[1] - a[1], b[0] - a[0]); nr = np.array([-math.sin(ac), math.cos(ac), 0]); m = m + nr * .24
    for j in range(6):
        z0, z1 = Z[j], Z[j + 1]; kal = T0[i] > .15; uc = j in (0, 5) and (i < 2)
        parca((m[0] - g / 2 - .02, m[1] - .22, z0 + .005), (m[0] + g / 2 + .02, m[1] + .22, z1 - .005), 'bduvar', (.95, .93, .88), don=('Z', ac), tut=-1 if kal or uc else 1 + int(abs((z0 + z1) / 2) * 4 + abs(m[0] + 1.4) * 3 + R(0, 6)))
for j in range(4):  # kemerin üstündeki çelik kirişler
    z = -L / 2 + 1.5 + j * 3; parca((-5.6, 6.95, z - .12), (2.2, 7.25, z + .12), 'pas', (.8, .7, .62), tut=10 + j * 5)
for i in range(8):  # toprak ve sokağın parke taşları
    for j in range(6):
        x, z = -5.4 + i * .97, -L / 2 + .15 + j * 1.95; d = R(.75, 1.0); f = 12 + int(abs(z + d) * 3 + abs(x + 1.6) * 3 + R(0, 9)); parca((x, 7.32, z), (x + .92, 7.32 + d, z + 1.9), 'camur', (.62, .55, .46), tut=f)
        if (i + j) % 2: parca((x + .02, 7.36 + 1.0, z + .1), (x + .9, 7.36 + 1.24, z + 1.8), 'parke', (.75, .73, .7), tut=f)
sabit((3.0, 0, -L), (3.24, 2.4, L)); sabit((K0, 0, -L), (K0 + 2, 12, L)); sabit((-K0 - 2, 0, -L), (-K0, 12, L))
kos('tavanyik', 190, .9)
