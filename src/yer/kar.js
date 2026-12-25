/* 8. Karlı Geçit */
import { sm } from '../world.js';
import { ucurum, yamac, duz, kenarli, izli } from '../yan.js';

const PI = Math.PI, v0 = () => 0;
const cam = (a, b, K, W, k = .5, m = 1.5) => { K.kenar(a, b, k, (s, l) => W.put(W.pick(['cam1', 'cam2']), s, l, { sc: W.rr(.7, 1.6), ry: W.rr(0, 6), y: -.15 }), m, 34, 1.1); K.kenar(a, b, .12, (s, l) => K.kaya(s, l, W.rr(1, 2.4)), .5, 20); };
const sip = (K, W) => [(s, l) => K.kaya(s, l, W.rr(1.6, 2.1)), (s, l, r) => K.torba(s, l, r, 2), (s, l) => W.put('kutuk2', s, l, { ry: PI / 2 + W.rr(-.3, .3) }), (s, l, r) => K.tomruk(s, l, PI / 2 + r, 3), (s, l) => K.sandik(s, l), (s, l) => K.kume(s, l, 2.4, 1.7, 'kar'), (s, l, r) => K.yuva(s, l, r)];
export default {
  name: 'Karlı Geçit', desc: 'Kar altında çam ormanı, dağ köyü, buz tutmuş göl, kontrol noktası ve karayolu tüneli.',
  turns: [[90, -44], [90, 66], [90, -58], [120, 40], [120, -50], [100, 62], [90, -40]],
  models: ['cam1', 'cam2', 'kulube2', 'olu_cam', 'kutuk2', 'torba', 'kule', 'siginak', 'kamyon', 'bariyer2', 'tank', 'hangar', 'kayalik1', 'kayalik4', 'lamba3', 'lamba', 'araba3', 'cadir'], texs: ['kar', 'camur', 'kaya', 'tahta', 'bduvar', 'beton', 'pas', 'sac', 'oluklu', 'asfalt', 'tas', 'siva', 'cuval'],
  sky: 'kargok', skySun: .6201, az: -128, el: 26, skyGain: 1.15, skyTint: [.96, 1, 1.06], haze: [.62, .67, .73], sun: 0xfff2e4, disc: 0, int: 2.3, hemi: 1.25, hemiC: [.74, .82, 1], env: 1.1, fog: [12, 165], exp: .84, sat: .94, con: 1.02, vig: .3, dust: [.95, .97, 1], weather: 'kar', snow: 1, sand: 0xc4ccd6, lamps: true, view: 175, tuft: 0xc8c6a8, rockC: 0xd0d2d6, kemerC: 0xb4b8be, grime: .2,
  ground: { a: 'camur', b: 'kar', c: 'kaya', ca: 0xa8a4a4, cb: 0xf2f5ff, cc: 0xa0a4ac, sa: 3, sb: 4, sc: 7, rb: .85 }, verge: (s, l, a, b) => Math.max(kenarli(1.5)(s, l, a, b), izli(1.2)(s, l, a, b)), bump: .28,
  base: s => sm(60, 560, s) * 9 - sm(560, 830, s) * 7 + sm(1040, 1500, s) * 6, side: [yamac(9, 18, 1.6), yamac(10, 18, 1.6)],
  bina: [['dagevi', 130, 1], ['dagevi', 245, -1], ['dagevi', 365, 1], ['dagevi', 440, -1], ['dagevi', 520, 1], ['karakol', 905, 1], ['karakol', 1060, -1], ['karakol', 1195, 1], ['karakol', 1465, -1], ['karakol', 1575, 1]],
  zones: [
    ['orman', 320, { name: 'Çam ormanı', w: 8, rough: 2.2 }],
    ['koy', 260, { name: 'Dağ köyü', w: 11, rough: 1.5, side: [yamac(8, 20, 1.2, 9), yamac(9, 20, 1.2, 9)] }],
    ['bogaz', 250, { name: 'Buzul boğazı', w: 5, rough: 1.2, side: [ucurum(18, 5), ucurum(20, 5)] }],
    ['gol', 180, { name: 'Donmuş göl', w: 17, rough: 2, verge: () => 1, floor: s => -.35, side: [yamac(9, 16, 1.2, 4), yamac(9, 16, 1.2, 4)] }],
    ['kontrol', 230, { name: 'Kontrol noktası', w: 9.5, rough: 1 }],
    ['tunel', 160, { name: 'Karayolu tüneli', w: 4, rough: 0, side: [ucurum(18, 3, 1.4), ucurum(18, 3, 1.4)], roofed: true, dark: .5, verge: v0 }],
    ['us', 250, { name: 'Radar üssü', w: 12, rough: 1 }],
  ],
  build: {
    orman(a, b, K, W) { cam(a, b, K, W, .95); K.icine(a, b, .05, (s, l, o) => o < 3 && W.put('cam1', s, l, { sc: W.rr(.6, 1) }), .3); K.siperler(a + 12, b, 13, sip(K, W)); W.put('kamyon', a + 90, 4, { ry: .5, rz: .06, tint: 0xd8dce0 }); K.icine(a, b, .2, (s, l) => W.put('dal0', s, l, { ry: W.rr(0, 6) }), .3); W.put('kulube2', a + 210, W.edges(a + 210)[1] + 3, { ry: -PI / 2, y: -.3 }); K.isik(a + 206, W.edges(a + 206)[1] - 1, 2.3, { r: 12, k: 10 }); },
    koy(a, b, K, W) {
      const e = s => W.edges(s); cam(a, b, K, W, .6, 9); for (const g of [-1, 1]) for (let s = a + 18 + (g > 0 ? 9 : 0); s < b - 10; s += W.rr(20, 25)) { if (W.rnd() < .6) W.put('kulube2', s, g > 0 ? e(s)[1] + 3.6 : e(s)[0] - 3.6, { ry: g > 0 ? -PI / 2 : PI / 2, y: -.15, sc: W.rr(.95, 1.15) }); else K.bina(s, g > 0 ? e(s)[1] + 4 : e(s)[0] - 4, 8, 11, 2, { m: W.pick(['tahta', 'tas']), roof: 'cati', rm: 'tahta', tint: W.pick([0xf0e2cc, 0xe0c0a0, 0xc8d0d4]), kapi: { [g > 0 ? 'sol' : 'sag']: 0 } }); K.isik(s + 1.4, g > 0 ? e(s)[1] - .7 : e(s)[0] + .7, 2.4, { r: 12, k: 13 }); }
      K.siperler(a + 10, b, 12, [...sip(K, W), (s, l) => W.wall('tas', s, l, 0, 4.4, 1.15, { t: .5, tint: 0xc8ccd0 })], { cift: .9 }); K.ahsapCit(a + 8, b - 8, s => e(s)[0] + .1); K.elektrik(a, b, s => e(s)[1] - .8, 36); W.put('araba3', a + 70, 4, { ry: .3 }); W.put('araba3', a + 180, -5, { ry: 2.8 }); K.atesli(a + 120, 1);
    },
    bogaz(a, b, K, W) { K.siperler(a + 10, b, 13, sip(K, W).filter((x, i) => i != 6)); K.kenar(a, b, .4, (s, l) => W.put('cam2', s, l, { sc: W.rr(.8, 1.4) }), 12, 30, 1); for (const d of [60, 180]) K.kayakemer(a + d, 12, 9); for (let s = a + 6; s < b; s += 5) for (const g of [0, 1]) if (W.rnd() < .5) K.sarkit(s, W.edges(s)[g] + (g ? .8 : -.8), W.rr(2.5, 6)); W.put('tank', a + 120, -2.4, { ry: .2, tint: 0xd0d4d8 }); },
    gol(a, b, K, W) {
      cam(a, b, K, W, .7, 5); const ice = W.mat('kar', { map: null, normalMap: null, tint: 0x8fb4c8, roughness: .12, metalness: 0, envMapIntensity: 1.3 }); W.sweep(ice, s => { const e = W.edges(s); return [-1.1, -.5, 0, .5, 1.1].map(k => [k * (k < 0 ? -e[0] : e[1]), -.18]); }, a + 6, b - 6, { flip: true, flat: true, step: 3, cast: false, solid: true, surf: 'rock' }); K.siperler(a + 10, b, 11, [(s, l) => K.kaya(s, l, 1.8), (s, l) => K.kume(s, l, 2.5, 1.8, 'kar'), (s, l) => K.buzblok(s, l), (s, l) => W.put('kutuk2', s, l, { ry: PI / 2 }), (s, l) => K.sandik(s, l)], { cift: 1 }); W.put('kamyon', a + 84, 5, { ry: .6, rx: -.22, y: -.8, tint: 0xd8dce0 }); K.tekne(a + 30, -13, .4); K.tekne(a + 36, -14, .2); W.put('kulube2', a + 60, W.edges(a + 60)[1] + 7, { ry: -PI / 2 });
    },
    kontrol(a, b, K, W) { cam(a, b, K, W, .7, 3); const s0 = a + 80; for (const g of [0, 1]) { K.cit(a + 30, a + 200, s => W.edges(s)[g] - (g ? .1 : -.1)); } K.bariyerKapi(s0, 0, 8); K.bina(s0 + 6, 7, 3.4, 5, 1, { m: 'bduvar', kapi: { sol: 0 } }); W.put('kule', s0 + 14, -11.5, { ry: -PI / 2 }); W.put('kule', a + 180, 12, { ry: PI / 2 }); W.put('siginak', a + 130, 9, { ry: -PI / 2, y: -.4 }); W.put('tank', a + 118, -6, { ry: PI - .2, tint: 0xd0d4d8 }); W.put('kamyon', a + 160, 5, { ry: .1, tint: 0xd8dce0 }); K.siperler(a + 10, b, 12, [...sip(K, W), (s, l, r) => K.beton(s, l, r, 2), (s, l) => { K.kirpi(s, l); K.kirpi(s, l + 2); }]); for (let s = a + 40, g = 1; s < b; s += 44, g = -g) K.projektor(s, g * 8.8, g, { k: 18 }); W.put('cadir', a + 196, -6, { ry: PI / 2 }); K.atesli(s0 + 22, -2); },
    tunel(a, b, K, W) { K.agiz(a + 3, b - 3, 8, 5.6, 40, 18); K.tunel(a + 2.6, b - 2.6, 8.3, 5.8, { m: 'bduvar', yan: 2.6, kab: 8 }); W.sweep('asfalt', [[-3.6, .04], [0, .06], [3.6, .04]], a, b, { flat: true, surf: 'rock' }); for (const g of [-1, 1]) W.sweep('beton', g < 0 ? [[-4.2, .2], [-3.5, .2], [-3.5, 0]] : [[3.5, 0], [3.5, .2], [4.2, .2]], a + 3, b - 3, { hard: true, flat: true }); for (let s = a + 10; s < b; s += 9) for (const l of [-1.6, 1.6]) if (W.rnd() < .8) K.floresan(s, l, 5.1, { c: 0xffd9a0, r: 13, k: 11 }); W.put('araba3', a + 34, 1.8, { ry: .2 }); W.put('araba3', a + 92, -2, { ry: 2.8 }); for (let s = a + 18, g = -1; s < b - 6; s += 14, g = -g) W.pick([() => K.beton(s, g * 2.3, 0, 2), () => K.torba(s, g * 2.4, 0, 1), () => K.sandik(s, g * 2.6)])(); },
    us(a, b, K, W) {
      const e = s => W.edges(s); cam(a, b, K, W, .6, 14); W.put('hangar', a + 96, e(a + 96)[1] + 16, { ry: -PI / 2, y: -.2 }); K.radar(a + 60, e(a + 60)[0] - 6); K.radar(a + 170, e(a + 170)[1] + 8, 1.4); for (const g of [0, 1]) K.cit(a + 10, b, s => e(s)[g] + (g ? .1 : -.1)); K.siginak(b - 20, 0, 8, 9, { kapi: 1.4 }); W.put('siginak', a + 130, e(a + 130)[0] - 2, { ry: PI / 2, y: -.4 }); W.put('kule', b - 40, e(b - 40)[0] - 2, { ry: -PI / 2 }); K.siperler(a + 10, b - 30, 12, [...sip(K, W), (s, l, r) => K.beton(s, l, r, 2)], { cift: 1 }); for (let s = a + 20, g = 1; s < b; s += 40, g = -g) K.projektor(s, g * 11, g, { k: 18 }); for (const d of [66, 74]) W.put('cadir', a + d, -7, { ry: PI / 2 }); W.put('tank', a + 150, 7, { ry: 2.9, tint: 0xd0d4d8 });
    },
  },
};
