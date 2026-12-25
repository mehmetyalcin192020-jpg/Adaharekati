/* 7. Kızıl Kanyon */
import { sm } from '../world.js';
import { ucurum, yamac, kenarli } from '../yan.js';

const PI = Math.PI, v0 = () => 0, UC = 560; // uçurum köprüsünün ortası
const kurak = (a, b, K, W, m = .5) => { K.icine(a, b, .35, (s, l) => W.put(W.pick(['cakil0', 'dal0', 'dal1']), s, l, { ry: W.rr(0, 6), sc: W.rr(.8, 1.6) }), .3); K.icine(a, b, .22, (s, l, o) => o < 3 && K.cali(s, l, W.rr(.5, 1)), .3); K.icine(a, b, .5, (s, l, o) => o < 2 && K.ot(s, l, .7, 3), .2); K.kenar(a, b, .05, (s, l) => W.put('kumtasi', s, l, { sc: W.rr(.9, 2.2), ry: W.rr(0, 6), y: -.2 }), m, 3); K.kenar(a, b, .32, (s, l) => K.kaya(s, l, W.rr(.6, 2.6)), m, 5); };
const sip = (K, W) => [(s, l) => W.put('kumtasi', s, l, { sc: [1.5, .95, 1.15], ry: W.rr(-.4, .4), y: -.15 }), (s, l) => K.kaya(s, l, W.rr(1.6, 2.2)), (s, l) => K.sandik(s, l), (s, l, r) => K.torba(s, l, r, 2), (s, l, r) => K.tomruk(s, l, PI / 2 + r, 3), (s, l) => W.put('araba2', s, l, { ry: PI / 2 + W.rr(-.4, .4) })];
export default {
  name: 'Kızıl Kanyon', desc: 'Kaktüslü çöl ağzı, dar boğaz, uçurum köprüsü, terk edilmiş maden kasabası ve lambalı maden tüneli.',
  turns: [[80, 46], [80, -72], [70, 64], [130, -36], [120, 40], [120, -52], [90, 60]],
  models: ['kaktus', 'kumtasi', 'araba2', 'torba', 'vagon2', 'su_kulesi', 'kule', 'makara', 'ucak1', 'siginak', 'lamba2', 'kamyon', 'kayalik1', 'olu_cam'], texs: ['kizil', 'kaya', 'tahta', 'pas', 'bduvar', 'oluklu', 'beton', 'cakilz', 'sac', 'siva', 'cuval', 'tas'],
  sky: 'acik', skySun: .6001, az: -62, el: 48, skyGain: 1.35, skyTint: [1.02, .98, .92], haze: [.80, .62, .46], sun: 0xffeccc, int: 4.6, hemi: 1.25, hemiC: [.66, .7, .85], env: 1.1, bounce: 1.2, fog: [50, 330], exp: 1, sat: 1, con: 1.1, vig: .32, rays: .3, dust: [1, .8, .58], weather: 'toz', sand: 0xb8704a, lamps: true, view: 200, tuft: 0xc9b068, shrubC: 0xe0c890, rockC: 0xe8ac88, kemerC: 0xe8bca8, grime: .25,
  ground: { a: 'kizil', b: 'kizil', c: 'kaya', ca: 0xf0d0b4, cb: 0xe0b494, cc: 0xe8b8a0, sa: 3.4, sb: 5, sc: 8, band: .75 }, verge: kenarli(1.5), bump: .3, landShadow: true,
  base: s => sm(260, 480, s) * 4 - sm(1160, 1300, s) * 3, side: [ucurum(17, 6), ucurum(19, 6)],
  bina: [['kerpic', 120, 1], ['kerpic', 215, -1], ['salon', 665, 1], ['kerpic', 715, -1], ['salon', 790, -1], ['kerpic', 860, 1], ['kerpic', 1220, 1], ['kerpic', 1345, -1], ['kerpic', 1610, 1]],
  zones: [
    ['agiz', 270, { name: 'Kanyon ağzı', w: 12, rough: 2.5, side: [ucurum(13, 9), ucurum(16, 8)] }],
    ['dar', 250, { name: 'Dar boğaz', w: 3.8, rough: 1, side: [ucurum(22, 3.4, .1), ucurum(24, 3.2, .1)], verge: v0 }],
    ['kopru', 80, { name: 'Uçurum köprüsü', w: 4, rough: 0, floor: s => -15 * sm(17, 11, Math.abs(s - UC)), side: [(s, o, i, W) => { const k = sm(17, 11, Math.abs(s - UC)); return -15 * k + ucurum(20, 4)(s, o - 8 * k, i, W); }, (s, o, i, W) => { const k = sm(17, 11, Math.abs(s - UC)); return -15 * k + ucurum(20, 4)(s, o - 8 * k, i, W); }], noTube: true, verge: v0 }],
    ['maden', 320, { name: 'Maden kasabası', w: 11, rough: 1.5, side: [ucurum(15, 7, 9), ucurum(16, 7, 9)] }],
    ['tunel', 220, { name: 'Maden tüneli', w: 2.7, rough: 0, side: [ucurum(18, 3, 1.5), ucurum(18, 3, 1.5)], roofed: true, dark: .62, verge: v0 }],
    ['yatak', 300, { name: 'Kuru nehir yatağı', w: 13, rough: 3, side: [ucurum(12, 9), ucurum(14, 8)] }],
    ['kapi', 210, { name: 'Kervan kapısı', w: 7.5, rough: 1.2, side: [ucurum(18, 5), ucurum(18, 5)] }],
  ],
  build: {
    agiz(a, b, K, W) { kurak(a, b, K, W); K.icine(a, b, .09, (s, l, o) => o < 5 && W.put('kaktus', s, l, { sc: W.rr(.5, 1.05), ry: W.rr(0, 6) }), .3); K.siperler(a + 14, b, 13, sip(K, W), { cift: 1 }); W.put('kamyon', a + 60, 5, { ry: .8, rz: .06 }); W.put('ucak1', a + 160, -8, { ry: 2.4, rz: .16, y: -.3 }); K.elektrik(a, b, s => W.edges(s)[1] - 1.2, 40); K.ahsapCit(a + 90, a + 140, s => W.edges(s)[1] - 2.4); },
    dar(a, b, K, W) { kurak(a, b, K, W, 0); for (let s = a + 12, g = 1; s < b - 14; s += 13, g = -g) { const e = W.edges(s), l = g > 0 ? e[1] - 1.1 : e[0] + 1.1; W.pick([() => W.put('kumtasi', s, l, { sc: [1.2, 1, 1], y: -.2 }), () => K.kaya(s, l, 1.5), () => K.sandik(s, l, PI / 2), () => K.torba(s, l, 0, 1)])(); } for (const d of [80, 170]) K.kayakemer(a + d, 9, 7.5); K.mesale(a + 125, 3.4, 2.3); },
    kopru(a, b, K, W) { K.kopru(UC - 17, UC + 17, 0, 3.6, .12); for (const s of [UC - 17, UC + 17]) for (const g of [-1, 1]) { W.box('tahta', s, g * 1.95, [.34, 3.4, .34], { abs: W.base(s) - .4, col: false }); } for (const g of [-1, 1]) K.kablo(W.pos(UC - 17, g * 1.95, 3), W.pos(UC + 17, g * 1.95, 3), UC, 1.5, .05); K.sandik(UC - 25, 2); K.torba(UC + 25, -1.4, 0, 1); },
    maden(a, b, K, W) {
      kurak(a, b, K, W, 8); const e = s => W.edges(s); for (const g of [-1, 1]) for (let s = a + 24 + (g > 0 ? 8 : 0), i = 0; s < b - 20; s += W.rr(17, 21), i++) { const w = W.rr(7, 8.4), d = W.rr(9, 12); K.bina(s, g > 0 ? e(s)[1] + w / 2 : e(s)[0] - w / 2, w, d, W.pick([1, 1, 2]), { m: 'tahta', roof: W.rnd() < .6 ? 'cati' : 'duz', rm: W.pick(['oluklu', 'tahta']), t: .2, win: { w: 1, h0: 1, h1: 2.1, gap: 2.8 }, kapi: { [g > 0 ? 'sol' : 'sag']: 0 }, tint: W.pick([0xffffff, 0xe0c8a8, 0xc9b8a8]) }); }
      W.put('su_kulesi', a + 140, e(a + 140)[1] + 12); K.ray(a + 60, b + 4, 0); for (const [d, m] of [[100, 'vagon2'], [180, 'araba2'], [184, 'araba2'], [240, 'vagon2']]) W.put(m, a + d, 0, { y: .16, ry: PI / 2 }); K.siperler(a + 12, b - 10, 13, sip(K, W), { cift: 1 }); { const s = b - 62, l = e(b - 62)[0] - 4; for (const [x, z] of [[-2, -2], [2, -2], [-2, 2], [2, 2]]) W.box('tahta', s + z, l + x, [.4, 11, .4], { rx: -z * .04, rz: x * .04, col: false }); for (const y of [3.4, 7, 10.4]) W.box('tahta', s, l, [4.6, .3, 4.6], { y, col: false }); W.add('pas', new K.T.TorusGeometry(1.5, .12, 6, 22), W.frame(s, l, { y: 12.2 }), s, {}); } for (let s = a + 30; s < b; s += 40) K.isik(s, e(s)[1] - .1, 2.8, { k: 3 });
    },
    tunel(a, b, K, W) {
      K.agiz(a + 3, b - 3, 5, 3.9); K.tunel(a + 2.6, b - 2.6, 5.6, 4.1, { m: 'kaya', yan: 2.3, kab: 0, wob: .7, tint: 0xf0b090 }); for (let s = a + 7; s < b - 4; s += 5) { for (const g of [-1, 1]) W.box('tahta', s, g * 2.35, [.28, 3.2, .3], { col: false }); W.box('tahta', s, 0, [5.2, .3, .34], { y: 3.12, col: false }); } K.ray(a - 4, b + 4, 0);
      for (let s = a + 9, g = 1; s < b - 5; s += 10, g = -g) K.isik(s + 2.5, g * 1.9, 2.75, { c: 0xffb45a, r: 13, k: 20 }); for (let s = a + 16, g = 1; s < b - 8; s += 14, g = -g) W.pick([() => K.kutular(s, g * 1.6, 1, 1.25), () => W.put('sandik1', s, g * 1.6, { sc: 1.9 }), () => K.varil(s, g * 1.7, 2), () => W.put('araba2', s, 0.9 * g, { ry: PI / 2, y: .12, sc: .85 })])();
    },
    yatak(a, b, K, W) { kurak(a, b, K, W); K.siperler(a + 10, b, 12, sip(K, W), { cift: 1 }); K.icine(a, b, .06, (s, l) => W.put('olu_cam', s, l, { sc: W.rr(.5, .8), y: -.35, tint: 0xe8c8a8 }), .5); K.icine(a, b, .06, (s, l, o) => o < 4 && W.put('kaktus', s, l, { sc: W.rr(.5, 1) }), .3); W.put('ucak1', a + 110, 4, { ry: .7, rz: -.2, rx: .05, y: -.4 }); K.kayakemer(a + 205, 26, 13); for (const d of [60, 230]) K.kume(a + d, 6, 4.4, 1.7, 'kizil', 0xf0d0b4); },
    kapi(a, b, K, W) {
      kurak(a, b, K, W); K.kayakemer(a + 40, 15, 10); const s0 = a + 130; K.kemer(s0, 0, 5, 5.4, { m: 'siva', k: 7.4, ust: 2.4, d: 2.4, tint: 0xf0c49a }); for (const g of [-1, 1]) { K.kule4(s0, g * 9, 9.5, 0xf0c49a); K.mesale(s0 - 1.6, g * 3, 2.6); } K.siperler(a + 10, s0 - 6, 12, sip(K, W)); K.siperler(s0 + 8, b, 12, sip(K, W)); for (const [d, g] of [[156, 1], [178, -1]]) { const e = W.edges(a + d); K.bina(a + d, g > 0 ? e[1] + 2 : e[0] - 2, 7, 10, 2, { m: 'siva', tint: 0xf0c8a0, win: { w: .7, h0: 1.2, h1: 2.2, gap: 2.6 }, kapi: { [g > 0 ? 'sol' : 'sag']: 0 } }); }
    },
  },
};
