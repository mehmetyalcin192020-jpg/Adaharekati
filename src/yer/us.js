/* 10. Sidi Haneish, Temmuz 1942 gecesi */
import { yamac, duz, kenarli, izli } from '../yan.js';

const PI = Math.PI, v0 = () => 0;
const cam = (a, b, K, W, k = .6, m = 2) => { K.kenar(a, b, k * .5, (s, l) => K.cali(s, l, W.rr(.6, 1.3)), m, 26, 1.1); K.kenar(a, b, k * .7, (s, l) => K.ot(s, l, .8, 4), m, 20, 1.1); K.kenar(a, b, k * .16, (s, l) => K.kaya(s, l, W.rr(.7, 2.2)), m, 26); };
const sip = (K, W) => [(s, l, r) => K.beton(s, l, r, 2), (s, l, r) => K.torba(s, l, r, 2), (s, l) => K.kutular(s, l), (s, l) => K.sandik(s, l), (s, l) => K.varil(s, l, 4), (s, l) => K.bombalar(s, l), (s, l, r) => K.yuva(s, l, r)];
export default {
  name: 'Sidi Haneish', tarih: '26–27 Temmuz 1942 gecesi', yer: 'Batı Çölü, Mısır', ordu: 'sas', dusman: 'alcol',
  desc: 'SAS cipleri ay ışığında çölü geçti. Hava alanına gir, uçakları koruyan garnizonu temizle ve komuta merkezine ulaş.',
  turns: [[90, 40], [120, -52], [130, 46], [140, -40], [150, 42], [120, -50], [90, 36]],
  models: ['bf109', 'ju52', 'cip', 'flak88', 'panzer4', 'hangar', 'kule', 'kamyon', 'torba', 'siginak', 'su_kulesi', 'lamba2', 'araba'], texs: ['kizil', 'kaya', 'asfalt', 'beton', 'camur', 'bduvar', 'oluklu', 'pas', 'sac', 'tahta', 'ftugla', 'cakilz', 'siva', 'cuval'],
  sky: 'kapali', skySun: .5986, az: -118, el: 32, skyGain: .24, skyTint: [.8, .92, 1.15], haze: [.040, .050, .068], sun: 0xa9c4ff, disc: .08, int: .8, hemi: 1.9, hemiC: [.4, .52, .85], env: 2.4, fog: [25, 230], exp: 1.5, lift: [0, .003, .012], sat: .95, con: 1.02, vig: .44, bloom: .32, dust: [.35, .4, .5], sand: 0x6a6252, surf: 'rock', lamps: true, lampK: 2.6, view: 190, wet: 0, grime: .4, tuft: 0x8a8460, rockC: 0x8a8e94,
  ground: { a: 'kizil', b: 'kizil', c: 'kizil', ca: 0xa8c8b0, cb: 0x9cb8a0, cc: 0x9cb8a0, sa: 4, sb: 3.4, sc: 4 }, verge: kenarli(1), bump: .08, side: [duz(5, 20, .5), duz(5, 20, .5)],
  bina: [['kogus', 95, -1], ['kogus', 325, 1], ['kogus', 375, -1], ['kogus', 650, -1], ['komutaodasi', 800, -1], ['komutaodasi', 1040, 1], ['komutaodasi', 1300, 1], ['kogus', 1405, -1], ['komutaodasi', 1490, -1], ['komutaodasi', 1562, 1]],
  zones: [
    ['cevre', 240, { name: 'Çöl yaklaşması', w: 7, rough: 1.6, side: [yamac(6, 18), yamac(6, 18)], verge: izli(1.1) }],
    ['kapi', 180, { name: 'Ana kapı', w: 9, rough: .5 }],
    ['hangar', 150, { name: 'Bakım hangarı', w: 14, rough: 0, roofed: true, dark: .35, verge: v0 }],
    ['apron', 330, { name: 'Apron', w: 19, rough: .5, verge: v0 }],
    ['yakit', 230, { name: 'Yakıt deposu', w: 10, rough: .6 }],
    ['pist', 320, { name: 'Pist', w: 20, rough: 0, verge: (s, l, a, b) => Math.abs(l) > 15 ? 1 : 0 }],
    ['komuta', 200, { name: 'Komuta merkezi', w: 10, rough: .6 }],
  ],
  build: {
    cevre(a, b, K, W) { cam(a, b, K, W, 1, 1.4); K.cit(a + 70, b, s => W.edges(s)[1] - .1); K.siperler(a + 12, b, 13, [(s, l) => K.kaya(s, l, 1.8), (s, l, r) => K.tomruk(s, l, PI / 2 + r, 3), (s, l, r) => K.torba(s, l, r, 2), (s, l) => K.sandik(s, l)]); K.kenar(a, b, .9, (s, l) => K.ot(s, l, 1.2, 6), .2, 12); for (let s = a + 44, g = 1; s < b; s += 42, g = -g) K.projektor(s, g > 0 ? W.edges(s)[1] - .5 : W.edges(s)[0] + .5, g); W.put('kule', a + 150, W.edges(a + 150)[1] + 2.4, { ry: PI / 2 }); W.put('cip', a + 20, 3, { ry: .3 }); W.put('cip', a + 28, -3.2, { ry: -.2 }); W.put('kamyon', a + 60, -3.6, { ry: .3, tint: 0xe8d8ac }); K.yan(a + 96, 1, 'ACHTUNG|MINEN!', 'mayin', { ic: 1 }); K.yonler(a + 170, -1, [['FLUGPLATZ', 1], ['FUKA 20 km', 1], ['MERSA MATRUH', -1]]); },
    kapi(a, b, K, W) {
      const e = s => W.edges(s), s0 = a + 46; for (const g of [0, 1]) K.cit(a, s0 + 40, s => e(s)[g] - (g ? .1 : -.1)); K.bariyerKapi(s0, 0, 9); K.bina(s0 + 6, 7.4, 3.4, 5, 1, { m: 'bduvar', kapi: { sol: 0 } }); W.lamp(s0 + 6, 7.2, 2.4, { r: 9, k: 11 }); for (const g of [-1, 1]) W.put('kule', s0 - 6, g * 11.5, { ry: g * PI / 2 }); cam(a, b, K, W, .5, 14); for (const [s, g] of [[a + 110, 1], [a + 134, 1], [a + 118, -1], [a + 146, -1]]) { K.bina(s, g > 0 ? e(s)[1] + 5.4 : e(s)[0] - 5.4, 10, 18, 1, { m: 'oluklu', roof: 'cati', rm: 'oluklu', tint: 0x8a9888, kapi: { [g > 0 ? 'sol' : 'sag']: 0 } }); K.isik(s, g > 0 ? e(s)[1] - .2 : e(s)[0] + .2, 2.8, { r: 13, k: 14 }); } W.put('panzer4', a + 84, -5, { ry: 2.9, tint: 0xe8dcae }); K.yan(a + 34, 1, 'HALT!|FLUGPLATZ|ZUTRITT VERBOTEN', 'yasak', { h: .95, y: 2 }); K.yonler(a + 70, 1, [['Halle 1', 1], ['Rollfeld', 1], ['Kasino', -1]]); W.put('kamyon', a + 96, 5, { ry: .1 }); K.siperler(a + 8, b, 13, sip(K, W)); K.projektor(s0 - 10, 8.6, 1); K.projektor(s0 + 30, -8.6, -1); K.projektor(b - 20, 8.6, 1);
    },
    hangar(a, b, K, W) {
      K.salon(a + 1, b - 1, -14.4, 14.4, { H: 9, m: 'oluklu', win: [5.4, 7.2], kapi: [0, 0], dw: 13, dh: 6.4, rise: 3.6, tint: 0xa8b2a8 }); W.put('bf109', a + 40, -6.4, { ry: 2.7 }); W.put('bf109', a + 76, 6.6, { ry: -.4 }); W.put('bf109', a + 114, -6.6, { ry: 2.5 }); for (let s = a + 12; s < b; s += 15) for (const l of [-8, 0, 8]) K.asma(s, l, 9.4, { c: 0xfff0d0, r: 18, k: 15 }); for (const [s, l] of [[a + 22, 8], [a + 52, 10], [a + 60, -1], [a + 92, -9], [a + 100, 3], [a + 134, 7]]) W.pick([() => K.kutular(s, l), () => K.makine(s, l, PI / 2), () => K.bombalar(s, l), () => K.varil(s, l, 4)])(); for (let s = a + 20; s < b - 10; s += 13) for (const g of [-1, 1]) if (W.rnd() < .6) K.raf(s, g * 13, 6); K.tabela(a + 2.4, 9.4, 'RAUCHEN VERBOTEN', { ry: 0, y: 2.6, w: 2.4, h: .44, direk: false, zemin: '#ddd4bc', renk: '#7c1a12' });
    },
    apron(a, b, K, W) {
      const e = s => W.edges(s); for (const [d, g] of [[46, 1], [118, 1], [190, 1], [264, 1]]) { W.put('hangar', a + d, e(a + d)[1] + 17, { ry: -PI / 2, y: -.1 }); W.lamp(a + d, e(a + d)[1] - 2, 5, { r: 22, k: 14, c: 0xffe0b0, glow: 2 }); } for (const [d, l, r] of [[34, -10, 1.9], [72, -11, 2], [96, 9, -1.2], [142, -10, 1.8], [176, 10, -1.4], [214, -11, 2.1]]) W.put('bf109', a + d, l, { ry: r }); W.put('ju52', a + 262, -14, { ry: PI / 2 + .2 }); K.siperler(a + 10, b, 12, sip(K, W), { cift: 1 }); W.put('flak88', a + 22, 12, { ry: .4, tint: 0xf0e2b4 }); cam(a, b, K, W, .5, 6); for (let s = a + 24; s < b; s += 36) K.projektor(s, e(s)[0] + .6, -1); W.put('kamyon', a + 156, 3, { ry: .5, tint: 0xe8d8ac }); for (let s = a + 8; s < b; s += 12) K.pistisik(s, e(s)[0] + 1.4);
    },
    yakit(a, b, K, W) {
      const e = s => W.edges(s); cam(a, b, K, W, .5, 12); for (const [d, g, r, h] of [[30, 1, 4.6, 6], [44, -1, 4.6, 6], [70, 1, 4.6, 6], [92, -1, 5.4, 7], [130, 1, 5.4, 7], [150, -1, 4.6, 6], [180, 1, 4.6, 6]]) { K.tankd(a + d, g > 0 ? e(a + d)[1] + r - .4 : e(a + d)[0] - r + .4, r, h, 0xb8c0bc); if (W.rnd() < .7) W.lamp(a + d, g > 0 ? e(a + d)[1] - .9 : e(a + d)[0] + .9, h + .3, { r: 16, k: 12, c: 0xffb060 }); } K.boruhat(a + 14, a + 104, -3.4, 4.6); K.siperler(a + 10, b, 12, [...sip(K, W), (s, l) => K.vana(s, l), (s, l) => K.boruyigin(s, l)], { cift: .9 }); W.put('su_kulesi', a + 205, e(a + 205)[0] - 5); W.put('kamyon', a + 116, 4, { ry: 2.6, tint: 0xe8d8ac }); K.yan(a + 12, 1, 'FEUERGEFAHR!|RAUCHEN VERBOTEN', 'yasak'); K.yan(a + 80, -1, 'Kraftstoff', 'yon', { ok: 1, w: 1.3 }); for (let s = a + 22, g = 1; s < b; s += 40, g = -g) K.projektor(s, g * 9.4, g);
    },
    pist(a, b, K, W) {
      for (let s = a + 6; s < b; s += 9) for (const g of [-1, 1]) K.pistisik(s, g * 14.6, s < a + 40 ? 0x50ff90 : 0xffffff); W.put('ju52', a + 70, 13, { ry: -PI / 2 - .3 }); W.put('ju52', a + 160, -12, { ry: PI / 2 + .5 }); W.put('ju52', a + 252, 13, { ry: -PI / 2 + .2 }); W.put('bf109', a + 118, 4, { ry: .7, rz: .14 }); W.put('bf109', a + 210, 6, { ry: -.6 }); K.atesli(a + 122, 0); K.moloz(a + 118, 3, 5, 18, 'sac'); K.siperler(a + 12, b, 11.5, sip(K, W), { cift: 1 }); cam(a, b, K, W, .5, 8); for (let s = a + 30, g = 1; s < b; s += 44, g = -g) K.projektor(s, g * 18.6, g); W.put('panzer4', a + 292, -5, { ry: 2.6, tint: 0xe8dcae }); W.put('flak88', a + 140, 17, { ry: -.4, tint: 0xf0e2b4 }); W.put('cip', a + 40, -4, { ry: .2 });
    },
    komuta(a, b, K, W) {
      const e = s => W.edges(s); cam(a, b, K, W, .5, 14); W.put('kule', a + 60, e(a + 60)[1] + 3, { ry: PI / 2 }); K.bina(a + 66, e(a + 66)[1] + 8, 8, 9, 1, { m: 'siva', tint: 0xd8c8a8 });
      K.bina(a + 40, e(a + 40)[0] - 6, 11, 22, 2, { m: 'bduvar', kapi: { sag: 0 } }); W.lamp(a + 40, e(a + 40)[0] + .5, 2.8, { r: 13, k: 13 }); K.bina(a + 112, e(a + 112)[1] + 6, 11, 20, 2, { m: 'bduvar', kapi: { sol: 0 } }); W.lamp(a + 112, e(a + 112)[1] - .5, 2.8, { r: 13, k: 13 }); K.siginak(a + 90, 0, 9, 10, { kapi: 1.6 }); K.siginak(b - 14, 0, 9, 10, { kapi: -1.6 }); K.siperler(a + 10, a + 82, 12, sip(K, W)); K.siperler(a + 98, b - 22, 12, sip(K, W)); W.put('flak88', a + 146, e(a + 146)[0] + 4, { ry: .3, tint: 0xf0e2b4 }); K.yan(a + 8, 1, 'Gefechtsstand', 'yon', { ok: 1, w: 1.6 }); K.isildak(a + 150, e(a + 150)[1] + 7, 2.2, .7); for (let s = a + 20, g = 1; s < b; s += 36, g = -g) K.projektor(s, g * 9.4, g); W.put('araba', a + 130, 5, { ry: .2, tint: 0xd8c8a0 });
    },
  },
};
