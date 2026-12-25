/* 9. Metro Tüneli */
import { lerp, sm } from '../world.js';

const PI = Math.PI, v0 = () => 0, dip = () => 0, S = { side: [dip, dip], verge: v0, rough: 0, roofed: true };
/** istasyon salonu: sol hat çukuru, sağ peron, sütunlar, tonoz */
const istasyon = (a, b, K, W, renk) => {
  const DS = { mat: { side: K.T.DoubleSide } }; K.tunel(a, b, 18.4, 7.4, { m: 'bduvar', yan: 3.4, kab: 9, tint: 0xf6f4ee, kt: 0xd0ccc4 }); K.kapak(a, 18.4, 7.4, 1); K.kapak(b, 18.4, 7.4, -1); K.peron(a + 9, b - 9, -1.6, 8.9, .8, { sag: false, tint: 0xc4bdb0 }); K.ray(a - 6, b + 6, -5.2); W.sweep('duz', [[9.05, .8], [9.05, 2.3]], a + 1, b - 1, { ...DS, tint: renk, flat: true, solid: false }); W.sweep('duz', [[-9.05, .4], [-9.05, 2.6]], a + 1, b - 1, { ...DS, tint: renk, flat: true, solid: false });
  for (let s = a + 16; s < b - 12; s += 9) { W.box('bduvar', s, 1, [.8, 4.4, .8], { tint: 0xe8e4da }); W.box('duz', s, 1, [.86, 1.5, .86], { col: false, solid: false, tint: renk }); W.box('bduvar', s, 1, [1.2, .3, 1.2], { y: 4.2, col: false, tint: 0xe8e4da }); } W.box('bduvar', (a + b) / 2, 1, [.7, .6, b - a - 26], { abs: W.base((a + b) / 2) + 5.2, col: false, solid: false }); for (let s = a + 12; s < b - 8; s += 9) { K.floresan(s, 5, 5.7, { r: 14, k: 13 }); if (W.rnd() < .8) K.floresan(s + 3, -4, 5.9, { r: 14, k: 11 }); }
  for (let s = a + 24, g = 1; s < b - 14; s += 13, g = -g) { W.pick([() => W.box('tahta', s, 7.6, [.6, .95, 3], { blob: true }), () => K.torba(s, 4.6 + g * 1.6, 0, 1), () => K.kutular(s, 4.8 + g * 2, 3, 1), () => K.beton(s, 4.6 + g * 1.4, 0, 2), () => W.box('sac', s, 7.8, [.9, 1.9, 1.4], { tint: 0x8a5040 })])(); } for (let s = a + 20; s < b - 14; s += 24) K.varil(s + 6, -7.6, 2);
};
const lamba = (a, b, K, W, w, y, o = {}) => { for (let s = a + 5, g = 1; s < b; s += 9, g = -g) if (W.rnd() < (o.p ?? .86)) K.isik(s, g * (w - .14), y, { c: 0xffc47a, r: 14, k: 15, ...o }); };
const sip = (K, W, w) => [(s, g) => K.torba(s, g * (w - 1.5), 0, 1), (s, g) => K.kutular(s, g * (w - 1.3), 2, 1.1), (s, g) => K.beton(s, g * (w - 1.1), 0, 1), (s, g) => K.varil(s, g * (w - .9), 3), (s, g) => K.sandik(s, g * (w - 1.1), PI / 2), (s, g) => K.makara(s, g * (w - 1.1))];
export default {
  name: 'Metro Tüneli', desc: 'Lambalı hat tünelleri, üç istasyon, servis koridoru, çökmüş bölüm ve vagon deposu. Tamamı yer altında.',
  turns: [[120, 44], [130, -62], [100, 56], [120, -48], [120, 60], [110, -54], [100, 36]],
  models: ['metro', 'torba', 'bariyer2', 'makara', 'lamba2', 'lamba3', 'pano', 'cop', 'araba2', 'lastik', 'yikik2'], texs: ['beton', 'cakilz', 'bduvar', 'siva', 'tahta', 'pas', 'sac', 'tas', 'ftugla', 'tugla', 'oluklu', 'camur', 'cuval'],
  sky: 'gece', skySun: .78, az: -90, el: 70, noSun: true, skyGain: .5, skyTint: [.8, .9, 1], haze: [.035, .04, .042], sun: 0xffffff, disc: 0, int: 0, hemi: 1, hemiC: [.55, .6, .62], env: 2.2, bounce: .8, sand: 0x5a564e, fog: [14, 125], exp: 1.5, sat: 1, con: 1.08, vig: .46, bloom: .3, dust: [.4, .38, .35], weather: 'toz', surf: 'rock', lamps: true, view: 130, wet: .15, grime: .7, out: [.5, 1.5],
  ground: { a: 'cakilz', b: 'beton', c: 'bduvar', ca: 0x8a827a, cb: 0x9a958c, sa: 2.6, sb: 3, sc: 3, puddle: .7 }, side: [dip, dip], verge: v0, bump: .06, base: s => -sm(170, 420, s) * 3 + sm(660, 700, s) * 3 - sm(1240, 1400, s) * 2,
  bina: [['gise', 62, 1, { l: 6.3 }], ['gise', 120, 1, { l: 6.3 }], ['gise', 700, 1, { l: 6.3 }], ['gise', 765, 1, { l: 6.3 }], ['trafo', 1085, 1, { l: 9.9 }], ['trafo', 1160, -1, { l: -9.9 }], ['trafo', 1230, 1, { l: 9.9 }], ['gise', 1535, 1, { l: 6.3 }], ['gise', 1600, 1, { l: 6.3 }]],
  zones: [
    ['ist', 170, { name: 'Pazar istasyonu', w: 9, ...S, renk: 0x3f7a70 }], ['hat', 270, { name: 'Kuzey tüneli', w: 3.4, ...S }], ['servis', 200, { name: 'Servis koridoru', w: 2.3, ...S, verge: () => 1 }], ['ist', 180, { name: 'Köprübaşı istasyonu', w: 9, ...S, renk: 0xa8503a }],
    ['cokuk', 230, { name: 'Çökmüş bölüm', w: 5.2, ...S }], ['depo', 220, { name: 'Vagon deposu', w: 13, ...S, verge: () => 1 }], ['hat', 200, { name: 'Güney tüneli', w: 3.4, ...S }], ['ist', 180, { name: 'Liman istasyonu', w: 9, ...S, renk: 0x35608a }],
  ],
  build: {
    ist: (a, b, K, W, z) => { istasyon(a, b, K, W, z.renk); const v = [[lerp(a, b, .42), 0], [lerp(a, b, .42) + 14, 0]]; for (const [s] of v) W.put('metro', s, -5.2, { sc: [1, 1.02, 1.68], y: .14 }); if (b > W.len - 5) { K.isik(W.len - 2, 0, 3, { c: 0x9fe0ff, r: 20, k: 30, glow: 4 }); } },
    hat(a, b, K, W) {
      K.tunel(a, b, 7, 5.2, { m: 'bduvar', yan: 2.2, kab: 5 }); K.ray(a, b, 0); lamba(a, b, K, W, 3.5, 2.7); K.pipe('duz', -3.3, 3.2, .1, a, b, { tint: 0x8a6a50 }); K.pipe('duz', -3.35, 2.9, .07, a, b, { tint: 0x6a7a70 }); K.pipe('duz', 3.35, 3.1, .08, a, b, { tint: 0x7a7a70 }); for (let s = a + 13, g = 1; s < b - 8; s += 13, g = -g) W.pick(sip(K, W, 3.4))(s, g);
      for (const k of [.3, .72]) { const s = lerp(a, b, k); W.hold(s - 8, s + 23, .5, 3.4); W.put('metro', s, -.9, { sc: [1, 1.02, 1.6], y: .14, ry: .1 }); W.put('metro', s + 14.4, -.7, { sc: [1, 1.02, 1.6], y: .14, ry: -.02 }); } for (let s = a + 22; s < b; s += 40) W.put('pano', s, 3.3, { ry: -PI / 2, y: .6 });
    },
    servis(a, b, K, W) {
      const DS = { mat: { side: K.T.DoubleSide } }; W.sweep('ftugla', [[-2.4, -.2], [-2.4, 3.1], [2.4, 3.1], [2.4, -.2]], a, b, { ...DS, hard: true, flat: true }); for (const [l, y, r, t] of [[-2, 2.75, .16, 0x9a6a4a], [-1.6, 2.8, .1, 0x6f8078], [2.05, 2.7, .2, 0x8a8a84], [2.15, 2.2, .08, 0xa08050]]) K.pipe('duz', l, y, r, a, b, { tint: t }); for (let s = a + 6; s < b; s += 8) if (W.rnd() < .85) K.floresan(s, .3, 3, { r: 11, k: 10 }); for (const d of [30, 78, 126, 170]) W.wall('bduvar', a + d, 0, 0, 4.8, 3.1, { t: .3, open: [[d % 4 ? .7 : -.7, 1.7, 0, 2.3]] });
      for (let s = a + 12, g = 1; s < b - 5; s += 12, g = -g) W.pick([() => W.box('sac', s, g * 1.75, [1, 1.9, 1.5], { tint: 0x7a8a80 }), () => K.kutular(s, g * 1.6, 1, 1.2), () => K.varil(s, g * 1.7, 2), () => W.put('sandik1', s, g * 1.6, { sc: 1.7, ry: PI / 2 })])(); K.izgara(a + 40, a + 76, 0); K.izgara(a + 130, a + 168, 0);
    },
    cokuk(a, b, K, W) {
      K.tunel(a, b, 10.8, 6.4, { m: 'bduvar', yan: 2.8, kab: 7, wob: .5 }); K.ray(a, a + 70, -1.6); K.ray(b - 60, b, -1.6); lamba(a, b, K, W, 5.3, 3, { p: .6 }); K.kapak(a, 10.8, 6.4, 1); K.kapak(b, 10.8, 6.4, -1); for (let s = a + 14, g = 1; s < b - 8; s += 12, g = -g) { W.pick([() => K.yigin(s, g * 2.6, 2.4, 1.7, 'bduvar'), () => K.yigin(s, g * 2.4, 2.6, 2.1, 'camur'), () => K.kirik(s, g * 2.4, 0, 4, 2, 'bduvar'), () => W.pick(sip(K, W, 4.6))(s, g)])(); if (W.rnd() < .5) W.box('bduvar', s + 4, -g * 3, [1.2, 5.4, .5], { rz: g * .55, ry: W.rr(-.4, .4), y: -.3, col: false, solid: true }); }
      W.put('metro', a + 95, 3, { sc: [1, 1.02, 1.6], ry: .13, rz: .1, y: -.05 }); K.atesli(a + 60, -2); K.atesli(a + 150, 2.6); K.moloz(a + 100, 0, 5, 40, 'bduvar');
    },
    depo(a, b, K, W) {
      K.salon(a + .5, b - .5, -13.3, 13.3, { H: 7.6, m: 'ftugla', win: null, kapi: [-1.6, 0], dw: 5, dh: 4.4, rise: 1.4, cati: 'bduvar', catiT: 0xb0aca4 }); for (const l of [-9.4, -3.6, 3.6, 9.4]) K.ray(a + 8, b - 8, l); for (const [l, L] of [[-9.4, [24, 38, 96, 110, 160, 174]], [-3.6, [58, 72, 140]], [3.6, [30, 100, 114, 178]], [9.4, [50, 64, 130, 144, 190]]]) for (const d of L) W.put('metro', a + d, l, { sc: [1, 1.02, 1.62], y: .14 }); for (let s = a + 10; s < b; s += 13) for (const l of [-6.5, 0, 6.5]) if (W.rnd() < .8) K.asma(s, l, 7.5, { c: 0xffd9a0, r: 14, k: 13 }); for (let s = a + 16; s < b - 8; s += 14) for (const l of [-6.5, 0, 6.5]) if (W.rnd() < .55) W.pick([() => K.kutular(s, l, 3), () => K.varil(s, l, 3), () => K.makara(s, l), () => K.beton(s, l, 0, 1)])();
    },
  },
};
