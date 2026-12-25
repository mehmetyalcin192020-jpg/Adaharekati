/* 5. Liman */
import { rihtim, duz, kiyi } from '../yan.js';

const PI = Math.PI, v0 = () => 0;
/** iki yanda konteyner duvarı */
const duvar = (a, b, K, W, g, o = 1.4, kat = 3) => { for (let s = a + 3.2; s < b - 2; s += 6.25) { const e = W.edges(s); K.konteyner(s, g > 0 ? e[1] + o : e[0] - o, W.rr(-.03, .03), { n: 1 + (W.rnd() * kat | 0) }); if (W.rnd() < .7) K.konteyner(s, g > 0 ? e[1] + o + 2.7 : e[0] - o - 2.7, 0, { n: 1 + (W.rnd() * (kat + 1) | 0) }); } };
const sip = K => [(s, l) => K.konteyner(s, l, PI / 2, { len: 4.4 }), (s, l) => K.kutular(s, l), (s, l, r) => K.beton(s, l, r, 2), (s, l) => K.varil(s, l, 4), (s, l) => K.makara(s, l), (s, l, r) => K.torba(s, l, r, 2)];
export default {
  name: 'Liman', desc: 'Rıhtım vinçleri, konteyner labirenti, raflı ambar, yük treni hattı ve dalgakıran.',
  turns: [[120, 36], [120, -60], [90, 52], [110, -48], [100, 58], [100, -62], [110, 40]],
  models: ['konteyner2', 'vinc', 'forklift', 'cikarma', 'makara', 'bariyer', 'vagon1', 'lamba', 'silo', 'su_kulesi', 'kamyon', 'torba', 'bidon', 'pano', 'araba', 'lamba2', 'lokomotif', 'kayalik2'], texs: ['asfalt', 'beton', 'bduvar', 'oluklu', 'pas', 'sac', 'tahta', 'ftugla', 'cakilz', 'cuval', 'tugla'],
  sky: 'acik', skySun: .6001, az: -140, el: 38, skyGain: 1.5, skyTint: [.96, 1, 1.04], haze: [.62, .75, .88], sun: 0xfff1d8, int: 4, hemi: 1, hemiC: [.58, .74, 1], fog: [70, 420], exp: 1.02, sat: 1.06, vig: .28, cloud: .35, sand: 0x9a968c, surf: 'rock', lamps: true, view: 200, grime: .5, tuft: 0x9aa060, rockC: 0xb0aca4,
  ground: { a: 'asfalt', b: 'beton', c: 'bduvar', ca: 0xb8b4ac, cb: 0xc4c0b6, sa: 4, sb: 4, sc: 3, puddle: .25, ra: .9 }, water: { seaA: 0x2f8f92, seaB: 0x0b3f5e, spark: 1, waves: .45 }, verge: (s, l, a, b) => l < a + 2.2 ? 1 : 0, bump: .05,
  base: () => 1.3, side: [rihtim(-6.5), duz(0, 50, .1)],
  bina: [['gumruk', 100, 1], ['limanofis', 215, 1], ['limanofis', 420, -1], ['gumruk', 560, 1], ['gumruk', 900, 1], ['limanofis', 1010, -1], ['limanofis', 1395, 1], ['gumruk', 1510, 1], ['limanofis', 1595, 1]],
  zones: [
    ['rihtim', 330, { name: 'Rıhtım', w: [9, 10], rough: 0 }],
    ['labirent', 360, { name: 'Konteyner sahası', w: 8, rough: .3, side: [duz(0, 50, .1), duz(0, 50, .1)], verge: v0 }],
    ['ambar', 130, { name: 'Ambar', w: 10, rough: 0, side: [duz(0, 50, .1), duz(0, 50, .1)], roofed: true, dark: .3, verge: v0 }],
    ['ray', 270, { name: 'Yük istasyonu', w: 10, rough: .5, side: [duz(0, 50, .1), duz(0, 50, .1)], verge: v0 }],
    ['mendirek', 250, { name: 'Dalgakıran', w: 5, rough: 0, side: [(s, o) => -o * .75 < -7 ? -7 : -o * .75, (s, o) => -o * .75 < -7 ? -7 : -o * .75], verge: () => 1 }],
    ['tersane', 310, { name: 'Tersane', w: 11, rough: .5, side: [rihtim(-6.5), duz(0, 50, .1)] }],
  ],
  build: {
    rihtim(a, b, K, W) {
      for (let s = a + 6; s < b; s += 9) { const l = W.edges(s)[0] + .7; W.box('pas', s, l, [.45, .5, .45], { col: false, tint: 0x5a5450 }); W.box('pas', s, l, [.7, .14, .7], { y: .5, col: false, tint: 0x5a5450 }); } for (let s = a + 4; s < b; s += 6) W.put('bidon', s, W.edges(s)[0] - .05, { y: -1.1, rx: 0, col: false, sc: 1.2, tint: 0x222222 });
      for (const [d, r] of [[70, .1], [190, -.1], [300, .05]]) W.put('vinc', a + d, W.edges(a + d)[1] + 12, { ry: PI / 2, sc: .8 }); W.put('cikarma', a + 95, W.edges(a + 95)[0] - 11, { abs: -1.6, sc: 1.25, col: false, blob: false }); W.put('cikarma', a + 235, W.edges(a + 235)[0] - 12, { abs: -1.6, sc: 1.25, ry: PI, col: false, blob: false });
      duvar(a, b, K, W, 1, 1.6, 3); K.siperler(a + 14, b, 14, [...sip(K), (s, l) => W.put('forklift', s, l, { ry: W.rr(0, 6) })]); for (let s = a + 20; s < b; s += 38) K.lamba(s, W.edges(s)[1] - .4, 1, false); W.put('kamyon', a + 128, 5, { ry: .1 }); W.put('konteyner2', a + 160, -4, { ry: .4, sc: 1 });
    },
    labirent(a, b, K, W) {
      duvar(a, b, K, W, 1, 1.5, 3); duvar(a, b, K, W, -1, 1.5, 3);
      for (let s = a + 16, i = 0; s < b - 8; s += 14, i++) { const k = i % 4, e = W.edges(s), w = e[1] - e[0]; if (k == 0) { K.konteyner(s, e[0] + 3.1, PI / 2, { n: 1 + (W.rnd() * 2 | 0) }); } else if (k == 1) { K.konteyner(s, e[1] - 3.1, PI / 2, { n: 1 + (W.rnd() * 2 | 0) }); } else if (k == 2) { K.konteyner(s, 0, W.rr(-.2, .2), { n: 2 }); } else { K.konteyner(s, e[0] + 3, PI / 2, { len: 5 }); K.kutular(s + 3, e[1] - 2, 3); } if (W.rnd() < .7) W.pick(sip(K).slice(1))(s + 7, W.rr(-3, 3), W.rr(-.2, .2)); }
      W.put('vinc', a + 180, W.edges(a + 180)[1] + 18, { ry: 0, sc: .85 }); for (let s = a + 24, g = 1; s < b; s += 52, g = -g) K.projektor(s, g * 7.6, g, { k: 8 }); W.put('forklift', a + 122, 2, { ry: 1 });
    },
    ambar(a, b, K, W) {
      K.salon(a + 1, b - 1, -10.4, 10.4, { H: 7.4, m: 'oluklu', win: [4.8, 6.4], kapi: [3, -3], dw: 4.4, dh: 4, rise: 2.2, tint: 0xa9b6b8 }); for (let s = a + 13, i = 0; s < b - 10; s += 10.5, i++) for (const l of i % 2 ? [-7.4, 0, 7.4] : [-7.4, 3.4, 7.4]) K.raf(s, l + (l == 3.4 ? .2 : 0), 6.4); for (let s = a + 9; s < b; s += 13) for (const l of [-3.6, 5.2]) K.asma(s, l, 7.4, { c: 0xffe0b0, r: 15, k: 11 }); K.kutular(a + 60, -3.4, 4); K.kutular(b - 14, 4, 5); W.put('forklift', a + 36, -3.6, { ry: .4 }); W.put('forklift', b - 30, -3.8, { ry: 2 });
    },
    ray(a, b, K, W) {
      for (const l of [-6.4, 0, 6.4]) K.ray(a + 6, b - 14, l); for (const [l, L] of [[-6.4, [18, 23, 52, 57, 62, 120, 125, 160, 200, 205]], [0, [36, 41, 80, 85, 140, 145, 184, 230]], [6.4, [20, 60, 65, 102, 107, 112, 165, 170, 212, 217]]]) for (const d of L) W.put('vagon1', a + d * (b - a - 25) / 245, l, { y: .2, tint: W.pick([0xffffff, 0xc9b8a4, 0xa9b4b8]) }); W.put('lokomotif', a + 118, 0, { y: .12 });
      K.siperler(a + 12, b - 8, 15, [(s, l) => K.kutular(s, l > 0 ? 3.2 : -3.2, 3), (s, l) => K.beton(s, l > 0 ? 3.2 : -3.2, 0, 1), (s, l) => K.varil(s, l > 0 ? 3.2 : -3.2, 3)], { cift: .9 }); duvar(a, b, K, W, 1, 3.4, 2); for (let s = a + 10; s < b; s += 17) { const e = W.edges(s); K.bina(s, e[0] - 7, 11, 15.6, 2, { m: 'ftugla', roof: 'duz', win: { w: 1.5, h0: 1.1, h1: 2.5, gap: 3 } }); } for (let s = a + 24; s < b; s += 48) K.projektor(s, 9.4, 1, { k: 8 });
    },
    mendirek(a, b, K, W) {
      for (let s = a - 2; s < b + 2; s += 1.3) for (const g of [0, 1]) for (let k = 0; k < 2; k++) { const e = W.edges(s)[g], o = W.rr(.9, 8); K.tasparca(s + W.rr(-1, 1), g ? e + o : e - o, { ry: W.rr(0, 6), rx: W.rr(-.5, .5), rz: W.rr(-.5, .5), sc: W.rr(1.1, 2.1), y: -.5 }); } for (const g of [0, 1]) for (let s = a + 2; s < b - 1; s += 4) W.box('bduvar', s, W.edges(s)[g] + (g ? .25 : -.25), [.5, .55, 3.98], { col: false, y: -.1 });
      K.siperler(a + 10, b, 12, [(s, l) => K.beton(s, l, 0, 2), (s, l) => K.kutular(s, l, 4), (s, l) => K.torba(s, l, 0, 2), (s, l) => K.makara(s, l), (s, l) => K.varil(s, l, 4), (s, l) => W.box('bduvar', s, l, [3, 1.15, 1.1], { blob: true })]); for (let s = a + 20; s < b; s += 30) K.lamba(s, W.edges(s)[1] - .3, 1, false); W.put('cikarma', a + 120, -34, { abs: -1.6, sc: 1.4, ry: .3, col: false, blob: false }); { const s = a + 210, l = 11, p = W.pos(s, l); K.baca(s, l, 15, 2.4, 'bduvar'); W.box('sac', s, l, [2.4, 1.6, 2.4], { abs: 13.4, col: false, tint: 0xc23a2a }); }
    },
    tersane(a, b, K, W) {
      const e = s => W.edges(s); W.put('vinc', a + 60, e(a + 60)[1] + 10, { ry: PI / 2, sc: .8 }); W.put('vinc', a + 220, e(a + 220)[1] + 12, { ry: PI / 2, sc: .75 }); for (const d of [110, 118, 126]) W.put('silo', a + d, e(a + d)[1] + 4.5, {}); W.put('su_kulesi', a + 170, e(a + 170)[1] + 5); W.put('cikarma', a + 60, e(a + 60)[0] - 11, { abs: -1.6, sc: 1.25, col: false, blob: false }); W.put('cikarma', a + 250, e(a + 250)[0] - 11, { abs: -1.6, sc: 1.25, col: false, blob: false });
      { const s = a + 160; for (const g of [-1, 1]) for (let k = 0; k < 9; k++) W.box('pas', s - 16 + k * 4, g * 4.4, [.3, 6.4 - Math.abs(k - 4) * .5, .3], { rz: g * .22, col: false }); for (let k = 0; k < 9; k++) W.box('pas', s - 16 + k * 4, 0, [7, .3, .3], { y: 6.3 - Math.abs(k - 4) * .5, col: false }); for (const g of [-1, 1]) for (const y of [2, 4]) W.box('pas', s, g * (4.4 - y * .22), [.12, .9, 33], { y, col: false, tint: 0xc0a090 }); }
      K.siperler(a + 10, b, 12, [...sip(K), (s, l) => W.box('sac', s, l, [3.4, 1.2, 1.2], { blob: true, tint: 0xa85a3a }), (s, l) => { for (const y of [0, .5]) for (let i = 0; i < 3 - y * 2; i++) W.box('pas', s, l + (i - 1 + y) * .55, [.5, .5, 5], { y }); }], { cift: .9 }); for (let s = a + 20; s < b; s += 20) if (![100, 120, 140, 160].includes(s - a)) K.bina(s, e(s)[1] + 7, 11, 17, 2, { m: 'oluklu', roof: 'duz', tint: 0xa8b2ae, win: { w: 1.4, h0: 1.4, h1: 2.4, gap: 3.4 } }); for (let s = a + 30; s < b; s += 44) K.projektor(s, e(s)[1] - .4, 1, { k: 8 });
    },
  },
};
