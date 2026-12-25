/* 6. Fabrika */
import { duz, kenarli } from '../yan.js';

const PI = Math.PI, v0 = () => 0;
const sip = (K, W) => [(s, l) => K.kutular(s, l), (s, l) => K.varil(s, l, 4), (s, l, r) => K.beton(s, l, r, 2), (s, l) => K.makara(s, l), (s, l) => K.boruyigin(s, l), (s, l) => W.box('sac', s, l, [2.6, 1.25, 1.1], { blob: true, tint: 0x9aa58c }), (s, l, r) => K.torba(s, l, r, 2)];
/** yanlarda fabrika blokları */
const blok = (a, b, K, W, o = 8) => { for (const g of [-1, 1]) for (let s = a + 2; s < b - 8;) { const d = W.rr(16, 24), S = s + d / 2; if (S + d / 2 > b) break; const e = W.edges(S), w = W.rr(11, 14); K.bina(S, g > 0 ? e[1] + w / 2 + .4 : e[0] - w / 2 - .4, w, d, W.pick([2, 3]), { m: W.pick(['ftugla', 'ftugla', 'oluklu', 'bduvar']), fh: 3.6, roof: W.rnd() < .4 ? 'cati' : 'duz', rm: 'oluklu', win: { w: 1.8, h0: 1.2, h1: 2.9, gap: 3 } }); if (W.rnd() < .4) K.baca(S, g > 0 ? e[1] + w + 5 : e[0] - w - 5, W.rr(20, 30), W.rr(1.2, 1.9)); if (W.rnd() < .6) W.put('pano', S, g > 0 ? e[1] - .1 : e[0] + .1, { ry: g > 0 ? -PI / 2 : PI / 2, y: .1 }); s += d + W.rr(1, 4); } };
export default {
  name: 'Fabrika', desc: 'Gün batımında ağır sanayi: makine salonu, boru hatları, silolar, dökümhane ve yükleme rayları.',
  turns: [[90, -40], [120, 62], [80, -56], [130, 48], [90, -64], [100, 50], [100, -36]],
  models: ['kamyon', 'silo', 'su_kulesi', 'makara', 'bariyer', 'torba', 'forklift', 'pano', 'lamba2', 'lamba', 'lokomotif', 'vagon2', 'vagon1', 'araba3', 'cop', 'bidon', 'kule'], texs: ['asfalt', 'cakilz', 'ftugla', 'oluklu', 'pas', 'sac', 'beton', 'bduvar', 'tahta', 'tugla', 'siva', 'kiremit', 'cuval'],
  sky: 'gunbatimi', skySun: .6011, az: -112, el: 9, skyGain: 1.1, skyTint: [1.05, .96, .88], haze: [.50, .36, .26], sun: 0xffb478, int: 5.2, hemi: 1.5, hemiC: [.62, .56, .55], env: 1.6, fog: [30, 260], exp: 1.32, lift: [.01, .003, .014], sat: 1, con: 1.1, vig: .4, bloom: .22, rays: .7, dust: [.85, .66, .48], weather: 'kul', sand: 0x6a5c4c, surf: 'rock', lamps: true, view: 190, grime: .6, tuft: 0xb09a58,
  ground: { a: 'asfalt', b: 'cakilz', c: 'cakilz', ca: 0xa09a92, cb: 0x9a8c7c, cc: 0x9a8c7c, sa: 4, sb: 3, sc: 3, puddle: .35 }, verge: kenarli(1), bump: .1, side: [duz(4, 30, .4), duz(4, 30, .4)],
  bina: [['kumanda', 140, 1], ['atolye', 190, -1], ['atolye', 500, 1], ['kumanda', 600, -1], ['atolye', 770, -1], ['kumanda', 895, 1], ['atolye', 1230, 1], ['kumanda', 1330, -1], ['atolye', 1470, -1]],
  zones: [
    ['giris', 220, { name: 'Fabrika kapısı', w: 9, rough: .6 }],
    ['makine', 200, { name: 'Makine salonu', w: 11, rough: 0, roofed: true, dark: .2 }],
    ['boru', 270, { name: 'Boru avlusu', w: 8, rough: .5 }],
    ['silo', 270, { name: 'Silolar', w: 12, rough: .8 }],
    ['dokum', 210, { name: 'Dökümhane', w: 11, rough: 0, roofed: true, dark: .3 }],
    ['baca', 230, { name: 'Kazan dairesi', w: 9, rough: .6 }],
    ['yukleme', 250, { name: 'Yükleme rayları', w: 10, rough: .6 }],
  ],
  build: {
    giris(a, b, K, W) {
      for (const g of [0, 1]) K.cit(a, a + 88, s => W.edges(s)[g]); K.bariyerKapi(a + 52, 0, 9); K.bina(a + 57, 7.6, 3.4, 5, 1, { m: 'siva', kapi: { sol: 0 } }); W.put('kamyon', a + 28, 4.5, { ry: .1 }); W.put('kamyon', a + 78, -4.8, { ry: 3 }); W.put('araba3', a + 112, 5, { ry: .3 }); blok(a + 92, b, K, W); W.put('su_kulesi', a + 40, -20); W.put('kule', a + 48, -11, { ry: -PI / 2 }); K.siperler(a + 12, b - 8, 14, sip(K, W)); for (let s = a + 16, g = 1; s < b; s += 30, g = -g) K.lamba(s, W.edges(s)[g > 0 ? 1 : 0] - g * .5, g, true, { c: 0xffb060 }); K.kenar(a, a + 90, .5, (s, l) => K.ot(s, l, 1.2, 5), .6, 14); K.kenar(a, a + 90, .05, (s, l) => K.baca(s, l, W.rr(20, 32), 1.7), 22, 34);
    },
    makine(a, b, K, W) {
      K.salon(a + 1, b - 1, -11.3, 11.3, { H: 9, m: 'ftugla', win: [4.4, 7.4], kapi: [-4, 4], dw: 4, dh: 3.8, rise: 2.6 }); for (let s = a + 14, i = 0; s < b - 10; s += 12, i++) for (const l of i % 2 ? [-7.6, 0, 7.6] : [-8.4, -3.2, 3.6, 8.4]) if (W.rnd() < .84) W.rnd() < .7 ? K.makine(s + W.rr(-1.5, 1.5), l, W.pick([0, PI / 2, PI])) : W.pick(sip(K, W))(s, l, 0);
      for (let s = a + 10; s < b; s += 14) for (const l of [-6, 6]) K.asma(s, l, 8.9, { c: 0xffc27a, r: 16, k: 15 }); K.pipe('duz', -10.6, 6.8 - 3, .3, a + 2, b - 2, { tint: 0xb07a4a }); K.pipe('duz', 10.7, 3.6, .22, a + 2, b - 2, { tint: 0x8aa08c }); K.pipe('duz', 10.7, 3, .16, a + 2, b - 2, { tint: 0xb8a060 });
    },
    boru(a, b, K, W) {
      blok(a, b, K, W); K.boruhat(a + 10, a + 118, -4.4, 4.6); K.boruhat(a + 132, b - 12, 4.6, 5); for (const d of [40, 92, 150, 214]) { for (const l of [-8, 8]) W.box('pas', a + d, l, [.3, 5.8, .3], {}); for (const [y, r, t] of [[5.6, .3, 0xa9774b], [6.3, .2, 0x8b9890]]) W.add('sac', new K.T.CylinderGeometry(r, r, 17, 12).rotateZ(PI / 2), W.frame(a + d, 0, { y }), a + d, { tint: t }); } K.siperler(a + 10, b, 12, [...sip(K, W), (s, l) => K.vana(s, l)], { cift: 1 }); for (let s = a + 14, g = 1; s < b; s += 26, g = -g) K.isik(s, g * 7.8, 3.6, { c: 0xffb060, r: 14, k: 12 });
    },
    silo(a, b, K, W) {
      const e = s => W.edges(s); for (const d of [24, 31.5, 39]) W.put('silo', a + d, e(a + d)[1] + 3.6, {}); for (const d of [100, 107.5, 115, 122.5]) W.put('silo', a + d, e(a + d)[0] - 3.6, {}); for (const [d, g, r, h, t] of [[70, 1, 4.2, 7, 0xcfcabd], [160, 1, 5, 8, 0xb9a48c], [172, 1, 3.4, 6, 0xc7c9c0], [195, -1, 4.6, 7.4, 0xc9b9a4], [235, 1, 4, 9, 0xb8b4aa]]) K.tankd(a + d, g > 0 ? e(a + d)[1] + r : e(a + d)[0] - r, r, h, t); for (const [d, l, r, h] of [[58, -8, 4.4, 2.8], [88, 7, 4, 2.4], [142, -7, 5, 3], [212, 7, 4.6, 2.8]]) K.kume(a + d, l, r, h, W.pick(['cakilz', 'kizil', 'cakilz']).replace('kizil', 'cakilz'), W.pick([0x6a625c, 0xc0a888, 0x8a8078]));
      for (const [s0, l0] of [[a + 45, -9], [a + 150, 9]]) { const L = 26; W.add('oluklu', new K.T.BoxGeometry(1.6, 1.3, L), W.frame(s0 + L / 2, l0, { y: 5.2, rx: .3 }), s0, { surf: 'metal', tint: 0xb0a090 }); for (const k of [.3, .6, .9]) for (const g of [-1, 1]) W.box('pas', s0 + L * k, l0 + g * .8, [.18, 1.6 + k * 7, .18], { col: g < 0 }); } K.siperler(a + 10, b, 12, sip(K, W), { cift: 1 }); K.elektrik(a, b, s => e(s)[0] - .5, 34); W.put('forklift', a + 130, 3, { ry: 2 }); W.put('kamyon', a + 180, -4, { ry: .6 }); for (let s = a + 20; s < b; s += 40) K.projektor(s, e(s)[1] - .2, 1, { c: 0xffd0a0 }); K.kenar(a, b, .3, (s, l) => K.ot(s, l, 1, 4), .3, 9);
    },
    dokum(a, b, K, W) {
      K.salon(a + 1, b - 1, -11.3, 11.3, { H: 10, m: 'bduvar', win: [6, 8.2], kapi: [4, -4], dw: 4, dh: 4, rise: 2.4 }); for (const [d, g] of [[36, -1], [76, 1], [116, -1], [156, 1]]) { const l = g * 7.6; K.tankd(a + d, l, 2.5, 5.4, 0xa08070); W.box('tugla', a + d, l - g * 2.6, [1, 2.2, 2.6], {}); W.box(K.glow(0xff7a2a, 6), a + d, l - g * 3.12, [.06, 1.1, 1.5], { y: .5, col: false, solid: false, uv: false }); W.lamp(a + d, l - g * 3.6, 1.2, { c: 0xff7a30, r: 19, k: 26, glow: 2.6 }); W.add('sac', new K.T.CylinderGeometry(.7, .7, 5, 14), W.frame(a + d, l, { y: 7.7 }), a + d, { tint: 0xa08870 }); W.box(K.glow(0xff8a35, 3.2), a + d + 5, l - g * 3, [.5, .05, 7], { y: .03, col: false, solid: false, uv: false }); }
      for (let s = a + 16, i = 0; s < b - 8; s += 12, i++) W.pick([...sip(K, W), (s, l) => K.makine(s, l, PI / 2)])(s, [0, -3.4, 3.4][i % 3], 0); for (let s = a + 18; s < b; s += 26) K.asma(s, 0, 9.9, { c: 0xffc27a, r: 16, k: 10 }); for (let s = a + 40; s < b; s += 62) { W.box('pas', s, 0, [22, .7, .5], { y: 8, col: false, tint: 0xd0a040 }); W.box('sac', s, 2, [1.2, .8, 1.2], { y: 7.3, col: false }); }
    },
    baca(a, b, K, W) { blok(a, b, K, W); for (const [d, g] of [[50, 1], [56, 1], [130, -1], [190, 1]]) K.tankd(a + d, g * 5.6, 1.6, 3.4, 0xa8927c); K.boruhat(a + 70, a + 160, 3.6, 4.8); K.siperler(a + 10, b, 12, sip(K, W), { cift: 1 }); for (let s = a + 12, g = 1; s < b; s += 28, g = -g) K.isik(s, g * 8.7, 3.8, { c: 0xffb060, r: 15, k: 12 }); W.put('cop', a + 30, -8); W.put('cop', a + 100, 8); },
    yukleme(a, b, K, W) {
      K.ray(a, W.len + 40, -5.6); K.ray(a + 20, W.len + 40, 1.2); K.peron(a + 30, b - 40, 4.6, 10, .8, { sag: false }); W.put('lokomotif', a + 150, 1.2, { y: .12 }); for (const d of [26, 34, 42, 88, 96, 170, 178, 186]) W.put(d % 3 ? 'vagon1' : 'vagon2', a + d, -5.6, { y: .2, ry: d % 3 ? 0 : PI / 2 }); for (const d of [110, 118, 166, 174]) W.put('vagon2', a + d, 1.2, { y: .2, ry: PI / 2 }); for (let s = a + 38, g = 1; s < b - 44; s += 11, g = -g) W.pick([() => K.kutular(s, 7.2 + g * 1.6, 4), () => K.varil(s, 7.2 + g * 1.6, 4), () => K.makara(s, 7.2 + g * 1.4)])(); K.siperler(a + 8, b, 15, [(s, l) => K.beton(s, -2.4, 0, 1), (s, l) => K.boruyigin(s, -2.4), (s, l) => K.kutular(s, -2.2, 2)]); blok(a, b, K, W); for (let s = a + 36; s < b; s += 24) K.projektor(s, 9.4, 1, { c: 0xffd8a8 });
    },
  },
};
