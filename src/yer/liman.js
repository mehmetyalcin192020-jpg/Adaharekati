/* 5. Saint-Nazaire, 28 Mart 1942 gecesi */
import { rihtim, duz, kiyi } from '../yan.js';

const PI = Math.PI, v0 = () => 0;
/** iki yanda sandık istifi */
const duvar = (a, b, K, W, g, o = 1.4, kat = 3) => { for (let s = a + 3.2; s < b - 2; s += 6.25) { const e = W.edges(s); K.konteyner(s, g > 0 ? e[1] + o : e[0] - o, W.rr(-.03, .03), { n: 1 + (W.rnd() * kat | 0) }); if (W.rnd() < .7) K.konteyner(s, g > 0 ? e[1] + o + 2.7 : e[0] - o - 2.7, 0, { n: 1 + (W.rnd() * (kat + 1) | 0) }); } };
const sip = K => [(s, l) => K.konteyner(s, l, PI / 2, { len: 4.4 }), (s, l) => K.kutular(s, l), (s, l, r) => K.beton(s, l, r, 2), (s, l) => K.varil(s, l, 4), (s, l) => K.makara(s, l), (s, l, r) => K.torba(s, l, r, 2)];
export default {
  name: 'Saint-Nazaire', tarih: '28 Mart 1942, 01.34', yer: 'Loire ağzı, Fransa', ordu: 'komando', dusman: 'al',
  desc: 'HMS Campbeltown havuz kapağına bindirdi. Işıldaklar altında karaya çık, limanı işlemez hâle getir ve tersaneye ulaş.',
  models: ['vinc2', 'gemi', 'flak88', 'makara', 'vagon1', 'lamba', 'silo', 'su_kulesi', 'kamyon', 'torba', 'bidon', 'lamba2', 'buharli'], texs: ['badana', 'asfalt', 'beton', 'bduvar', 'oluklu', 'pas', 'sac', 'tahta', 'ftugla', 'cakilz', 'cuval', 'tugla', 'siva', 'kiremit', 'tas'],
  disc: .08, lift: [0, .003, .012], con: 1.03, bloom: .32, dust: [.35, .4, .5], lampK: 2.6, wet: .2,
  sky: 'kapali', skySun: .5986, az: -140, el: 34, skyGain: .22, skyTint: [.8, .92, 1.15], haze: [.036, .048, .07], sun: 0xa9c4ff, int: .8, hemi: 2.1, hemiC: [.4, .52, .85], fog: [25, 240], exp: 1.6, sat: .95, vig: .42, cloud: 0, sand: 0x9a968c, surf: 'rock', lamps: true, view: 200, grime: .5, tuft: 0x9aa060, rockC: 0xb0aca4, env: 2.4,
  ground: { a: 'asfalt', b: 'beton', c: 'bduvar', ca: 0xb8b4ac, cb: 0xc4c0b6, sa: 4, sb: 4, sc: 3, puddle: .25, ra: .9 }, water: { seaA: 0x16323a, seaB: 0x06141e, spark: 1, waves: .45 }, verge: (s, l, a, b) => l < a + 2.2 ? 1 : 0, bump: .05,
  side: [rihtim(-6.5), duz(0, 50, .1)],
  bolge: [
    { ad: 'Normandie havuzu', ana: 'Pompa binası', gir: 'Pompa binasına gir', ic: 'Pompa katlarından dolan', cik: 'Arka kapıdan yük sahasına çık', len: 235, turns: [[55, 24], [60, -26]], base: () => 1.3, side: [rihtim(-6.5), duz(0, 50, .1)], set: 0, cephe: { m: 'ftugla' }, yollar: [[60, 130, 1, 3.6, 0, 'konteyner']], bina: [['gumruk', 165, 1]],
      zones: [['rihtim', 235, { name: 'Normandie havuzu', w: [9, 11], rough: 0 }]] },
    { ad: 'Penhoët tersanesi', ana: 'Kuru havuzdaki yük gemisi', gir: 'Borda kapısından gemiye gir', ic: 'Makine dairesinden dolan, gemiyi temizle', cik: 'Baş kapıdan iskeleye çık', len: 240, son: false, turns: [[60, -26], [55, 28]], side: [duz(0, 50, .1), duz(0, 50, .1)], set: 0, cephe: { m: 'oluklu' }, yollar: [[30, 92, -1, 3.4, 0, 'konteyner'], [146, 214, 1, 3.4, 1.2, 'duvar']],
      zones: [['labirent', 110, { name: 'Yük sahası', w: 9, rough: .3, verge: v0 }], ['tersane', 130, { name: 'Penhoët tersanesi', w: 15, rough: .5 }]] },
    { ad: 'Yük istasyonu', ana: 'Denizaltı üssü', gir: 'Üssün demir kapısından gir', ic: 'Üssü temizle', cik: 'Uçaksavar damına çık', len: 235, bas: false, turns: [[60, 26], [50, -26]], side: [duz(0, 50, .1), duz(0, 50, .1)], set: 0, cephe: { m: 'bduvar' }, yollar: [[44, 106, 1, 3.4, 0, 'konteyner'], [140, 206, -1, 3.4, 1.2, 'duvar']],
      zones: [['ray', 125, { name: 'Yük istasyonu', w: 10, rough: .5, verge: v0 }], ['labirent', 110, { name: 'Bunker sahası', w: 10, rough: .3, verge: v0 }]] },
  ],
  build: {
    rihtim(a, b, K, W) {
      for (let s = a + 6; s < b; s += 9) { const l = W.edges(s)[0] + .7; W.box('pas', s, l, [.45, .5, .45], { col: false, tint: 0x5a5450 }); W.box('pas', s, l, [.7, .14, .7], { y: .5, col: false, tint: 0x5a5450 }); } for (let s = a + 4; s < b; s += 6) W.put('bidon', s, W.edges(s)[0] - .05, { y: -1.1, rx: 0, col: false, sc: 1.2, tint: 0x222222 });
      for (const d of [70, 190, 300]) W.put('vinc2', a + d, W.edges(a + d)[1] + 12, { ry: -PI / 2 });
      { const S = a + 150, l = W.edges(S)[0] - 14; W.put('gemi', S, l, { ry: PI, rx: .03, abs: .5, col: false, blob: false, shade: 1, lit: true }); // HMS Campbeltown, burnu havuz kapağında
        W.box('sac', S + 27, l, [22, 9, 5], { abs: -6, col: false, tint: 0x6b6a62 }); for (let k = -4; k < 5; k++) W.box('pas', S + 24.4, l + k * 2.4, [.3, 8.6, .3], { abs: -6, col: false }); W.box('beton', S + 27, l - 16, [10, 10, 34], { abs: -7.6, col: false, tint: 0xa8a49a }); for (const [d, x, y] of [[18, 1, 5], [6, -2, 6], [-10, 1, 6]]) W.lamp(S + d, l + x, 0, { c: 0xff7a30, r: 6, k: 14, glow: 3, abs: y }); }
      K.tekne(a + 40, W.edges(a + 40)[0] - 7, 1.4, 0, true); K.tekne(a + 226, W.edges(a + 226)[0] - 9, .4, 0, true); K.isildak(a + 96, W.edges(a + 96)[1] + 9, 2.4, .75); K.isildak(a + 215, W.edges(a + 215)[1] + 9, 2, .95); W.put('flak88', a + 242, 5.4, { ry: 2.6 });
      K.yan(a + 12, 1, 'FORME JOUBERT', 'mavi', { w: 2, ic: .5 }); K.yan(a + 56, 1, 'DOCKGEBIET|ZUTRITT VERBOTEN', 'yasak', { ic: .5 }); K.yonler(a + 118, 1, [['Schleuse', 1], ['Pumpenhaus', 1], ['Hafenkdtr.', -1]], { ic: .5 });
      duvar(a, b, K, W, 1, 1.6, 3); K.siperler(a + 14, b, 14, [...sip(K)]); for (let s = a + 20; s < b; s += 38) K.lamba(s, W.edges(s)[1] - .4, 1, false); W.put('kamyon', a + 128, 5, { ry: .1 }); K.konteyner(a + 172, -4, .4);
    },
    labirent(a, b, K, W) {
      duvar(a, b, K, W, 1, 1.5, 3); duvar(a, b, K, W, -1, 1.5, 3);
      for (let s = a + 16, i = 0; s < b - 8; s += 14, i++) { const k = i % 4, e = W.edges(s), w = e[1] - e[0]; if (k == 0) { K.konteyner(s, e[0] + 3.1, PI / 2, { n: 1 + (W.rnd() * 2 | 0) }); } else if (k == 1) { K.konteyner(s, e[1] - 3.1, PI / 2, { n: 1 + (W.rnd() * 2 | 0) }); } else if (k == 2) { K.konteyner(s, 0, W.rr(-.2, .2), { n: 2 }); } else { K.konteyner(s, e[0] + 3, PI / 2, { len: 5 }); K.kutular(s + 3, e[1] - 2, 3); } if (W.rnd() < .7) W.pick(sip(K).slice(1))(s + 7, W.rr(-3, 3), W.rr(-.2, .2)); }
      W.put('vinc2', a + 180, W.edges(a + 180)[1] + 18, { ry: -PI / 2 }); K.isildak(a + 90, W.edges(a + 90)[0] - 12, -.8, .8); K.isildak(a + 270, W.edges(a + 270)[1] + 12, 2.2, .7); K.yan(a + 6, -1, 'QUAI DES FRÉGATES', 'mavi', { w: 2.2 }); K.yan(a + 150, 1, 'RAUCHEN|VERBOTEN', 'yasak', { w: 1.3 }); K.yan(a + 300, -1, 'Lager 4', 'yon', { ok: 1, w: 1.1 }); for (let s = a + 24, g = 1; s < b; s += 52, g = -g) K.projektor(s, g * 7.6, g, { k: 8 }); K.makara(a + 122, 2);
    },
    ambar(a, b, K, W) {
      K.salon(a + 1, b - 1, -10.4, 10.4, { H: 7.4, m: 'oluklu', win: [4.8, 6.4], kapi: [3, -3], dw: 4.4, dh: 4, rise: 2.2, tint: 0xa9b6b8 }); for (let s = a + 13, i = 0; s < b - 10; s += 10.5, i++) for (const l of i % 2 ? [-7.4, 0, 7.4] : [-7.4, 3.4, 7.4]) K.raf(s, l + (l == 3.4 ? .2 : 0), 6.4); for (let s = a + 9; s < b; s += 13) for (const l of [-3.6, 5.2]) K.asma(s, l, 7.4, { c: 0xffe0b0, r: 15, k: 11 }); K.kutular(a + 60, -3.4, 4); K.kutular(b - 14, 4, 5); K.makara(a + 36, -3.6); K.varil(b - 30, -3.8, 4);
    },
    ray(a, b, K, W) {
      for (const l of [-6.4, 0, 6.4]) K.ray(a + 6, b - 14, l); for (const [l, L] of [[-6.4, [18, 23, 52, 57, 62, 120, 125, 160, 200, 205]], [0, [36, 41, 80, 85, 140, 145, 184, 230]], [6.4, [20, 60, 65, 102, 107, 112, 165, 170, 212, 217]]]) for (const d of L) W.put('vagon1', a + d * (b - a - 25) / 245, l, { y: .2, tint: W.pick([0xffffff, 0xc9b8a4, 0xa9b4b8]) }); W.put('buharli', a + 112, 0, { y: .16 }); K.yan(a + 8, 1, 'GARE MARITIME', 'mavi', { w: 2, ic: 1 }); K.yan(a + 200, 1, 'ACHTUNG|ZUGVERKEHR', 'yasak', { w: 1.5, ic: 1 }); K.isildak(a + 60, W.edges(a + 60)[1] + 14, 2.6, .6);
      K.siperler(a + 12, b - 8, 15, [(s, l) => K.kutular(s, l > 0 ? 3.2 : -3.2, 3), (s, l) => K.beton(s, l > 0 ? 3.2 : -3.2, 0, 1), (s, l) => K.varil(s, l > 0 ? 3.2 : -3.2, 3)], { cift: .9 }); duvar(a, b, K, W, 1, 3.4, 2); for (let s = a + 10; s < b; s += 17) { const e = W.edges(s); K.bina(s, e[0] - 7, 11, 15.6, 2, { m: 'ftugla', roof: 'duz', win: { w: 1.5, h0: 1.1, h1: 2.5, gap: 3 } }); } for (let s = a + 24; s < b; s += 48) K.projektor(s, 9.4, 1, { k: 8 });
    },
    mendirek(a, b, K, W) {
      for (let s = a - 2; s < b + 2; s += 1.3) for (const g of [0, 1]) for (let k = 0; k < 2; k++) { const e = W.edges(s)[g], o = W.rr(.9, 8); K.tasparca(s + W.rr(-1, 1), g ? e + o : e - o, { ry: W.rr(0, 6), rx: W.rr(-.5, .5), rz: W.rr(-.5, .5), sc: W.rr(1.1, 2.1), y: -.5 }); } for (const g of [0, 1]) for (let s = a + 2; s < b - 1; s += 4) W.box('bduvar', s, W.edges(s)[g] + (g ? .25 : -.25), [.5, .55, 3.98], { col: false, y: -.1 });
      K.siperler(a + 10, b, 12, [(s, l) => K.beton(s, l, 0, 2), (s, l) => K.kutular(s, l, 4), (s, l) => K.torba(s, l, 0, 2), (s, l) => K.makara(s, l), (s, l) => K.varil(s, l, 4), (s, l) => W.box('bduvar', s, l, [3, 1.15, 1.1], { blob: true })]); for (let s = a + 20; s < b; s += 30) K.lamba(s, W.edges(s)[1] - .3, 1, false); K.tekne(a + 120, -16, .5, 0, true); K.tekne(a + 64, 14, 1, 0, true); K.isildak(b - 16, -11, .4, 1.1); { const s = a + 210, l = 11, p = W.pos(s, l); K.baca(s, l, 15, 2.4, 'bduvar'); W.box('sac', s, l, [2.4, 1.6, 2.4], { abs: 13.4, col: false, tint: 0xc23a2a }); }
    },
    tersane(a, b, K, W) {
      const e = s => W.edges(s); W.put('vinc2', a + 60, e(a + 60)[1] + 10, { ry: -PI / 2 }); W.put('vinc2', a + 220, e(a + 220)[1] + 12, { ry: -PI / 2 }); W.put('flak88', a + 40, 6, { ry: 2.4 }); K.isildak(a + 90, e(a + 90)[1] + 14, 2.2, .8); K.isildak(b - 20, e(b - 20)[1] + 12, 1.2, .7); K.yan(a + 10, 1, 'CHANTIERS|DE PENHOËT', 'mavi', { w: 2, h: .7 }); K.yan(a + 200, 1, 'U-Boot-Bunker', 'yon', { ok: 1, w: 1.7, h: .36 }); for (const d of [110, 118, 126]) W.put('silo', a + d, e(a + d)[1] + 4.5, {}); W.put('su_kulesi', a + 170, e(a + 170)[1] + 5); K.tekne(a + 60, e(a + 60)[0] - 8, .2, 0, true); K.tekne(a + 250, e(a + 250)[0] - 9, 1.2, 0, true);
      { const s = a + 160; for (const g of [-1, 1]) for (let k = 0; k < 9; k++) W.box('pas', s - 16 + k * 4, g * 4.4, [.3, 6.4 - Math.abs(k - 4) * .5, .3], { rz: g * .22, col: false }); for (let k = 0; k < 9; k++) W.box('pas', s - 16 + k * 4, 0, [7, .3, .3], { y: 6.3 - Math.abs(k - 4) * .5, col: false }); for (const g of [-1, 1]) for (const y of [2, 4]) W.box('pas', s, g * (4.4 - y * .22), [.12, .9, 33], { y, col: false, tint: 0xc0a090 }); }
      K.siperler(a + 10, b, 12, [...sip(K), (s, l) => W.box('sac', s, l, [3.4, 1.2, 1.2], { blob: true, tint: 0xa85a3a }), (s, l) => { for (const y of [0, .5]) for (let i = 0; i < 3 - y * 2; i++) W.box('pas', s, l + (i - 1 + y) * .55, [.5, .5, 5], { y }); }], { cift: .9 }); for (let s = a + 20; s < b; s += 20) if (![100, 120, 140, 160].includes(s - a)) K.bina(s, e(s)[1] + 7, 11, 17, 2, { m: 'oluklu', roof: 'duz', tint: 0xa8b2ae, win: { w: 1.4, h0: 1.4, h1: 2.4, gap: 3.4 } }); for (let s = a + 30; s < b; s += 44) K.projektor(s, e(s)[1] - .4, 1, { k: 8 });
    },
  },
};
