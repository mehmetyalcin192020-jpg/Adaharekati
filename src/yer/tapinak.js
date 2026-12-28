/* 3. Mandalay, Mart 1945 */
import { sm, lerp } from '../world.js';
import { yamac, ucurum, kiyi, kenarli } from '../yan.js';
import { dis, ic, SUR } from './tapinak_olay.js';

const PI = Math.PI, v0 = () => 0;
/** sık orman örtüsü */
const orman = (a, b, K, W, k = 1, m = .6) => {
  K.kenar(a, b, .8 * k, (s, l) => K.agac(s, l), m + 1, 28, 1.2); K.kenar(a, b, .26 * k, (s, l) => K.palmiye(s, l), m + 1.5, 28, 1); K.kenar(a, b, 1.5 * k, (s, l) => K.bitki(s, l, 1, .5), m, 14, 2); K.kenar(a, b, 1.7 * k, (s, l) => K.ot(s, l, 1.3, 7), m, 16, 1.6); K.kenar(a, b, .16, (s, l) => K.kaya(s, l, W.rr(.8, 2)), m, 16); K.icine(a, b, .8, (s, l, o) => o < 2.2 && K.bitki(s, l, 1, .3), .2); K.icine(a, b, .5, (s, l) => W.put(W.pick(['cakil0', 'dal0', 'dal1']), s, l, { ry: W.rr(0, 6) }), .4);
};
const orta = 146; // köprü yeri
export default {
  name: 'Mandalay', tarih: 'Mart 1945', yer: 'Burma', ordu: 'hint', dusman: 'ja',
  desc: 'On Dördüncü Ordu İravadi Irmağı’nı geçti. Köprüyü kurtar, tuzakları sök, obüslerle kale surunda gedik açıp içeri gir.',
  son_yazi: 'Beyaz bayrak çekildi: 20 Mart 1945, Mandalay kurtuldu. (Gedikten kaleye giriş, sık orman, karargâh kampı, el yazmaları ve hücreler oyun için kurgulandı; gerçekte Japonlar kaleyi gece lağımlardan boşalttı.)',
  models: ['stupa', 'pagoda', 'aslan', 'sherman', 'cip', 'flak88', 'kutuk2', 'kayalik2', 'cadir', 'torba', 'kule', 'kamyon', 'gorev', 'gorev2', 'gorev4', 'toplar', 'suryik'], texs: ['badana', 'kaya', 'tas', 'tahta', 'beton', 'pas', 'camur', 'cuval', 'siva', 'oluklu', 'tugla', 'sac'],
  sky: 'sis', skySun: .603, az: -58, el: 47, skyGain: .8, skyTint: [.92, 1.02, .95], haze: [.42, .5, .45], sun: 0xf6ffdc, disc: 0, int: 3.1, hemi: 2.4, hemiC: [.6, .75, .7], env: 2.2, fog: [10, 135], exp: 1.34, sand: 0x6d6848, sat: 1.04, con: 1.02, vig: .42, rays: .4, cloud: .3, dust: [.62, .68, .56], weather: 'toz', wet: .15, lamps: true, tuft: 0x86a348, shrubC: 0x9acc80, rockC: 0x8f9c80, stoneC: 0xb4b69c, view: 150,
  ground: { a: 'camur', b: 'orman', c: 'kaya', ca: 0xb7a184, cb: 0x7fc08a, cc: 0x8c9a78, sa: 3, sb: 3.4, sc: 6, puddle: .5 }, water: { seaA: 0x4a8a72, seaB: 0x17403a, spark: .3, waves: .12 }, verge: kenarli(2),
  side: [yamac(7, 16), yamac(8, 16)],
  bolge: [
    { ad: 'İravadi patikası', disSahne: dis[0], icSahne: ic[0], ana: 'Tepe merdivenleri', gir: 'Aslanlı kapıdan merdivenlere gir', ic: 'Sekileri temizle, yukarı çık', cik: 'Üst sekiden tepeye çık', len: 235, turns: [[45, 34], [60, -34]], base: s => .6 + sm(200, 228, s) * 1.6, side: [yamac(7, 16), yamac(8, 16)], yollar: [[34, 88, 1, 3.2, 1.3, 'kaya'], [172, 212, -1, 3, 0, 'kaya']],
      zones: [['patika', 95, { name: 'İravadi patikası', w: 6.5, rough: 2.2 }], ['dere', 140, { name: 'Dere geçidi', w: 8, rough: 2, side: [(s, o, i, W) => s < orta ? kiyi(-2.4, .22, .4)(s, o, i, W) + sm(12, 26, o) * 9 : yamac(7, 14)(s, o, i, W), (s, o, i, W) => s > orta && s < 185 ? kiyi(-2.4, .22, .4)(s, o, i, W) + sm(12, 26, o) * 9 : yamac(7, 14)(s, o, i, W)], floor: s => -2.1 * sm(9, 5, Math.abs(s - orta)) }]] },
    { ad: 'Yıkık pagodalar', disSahne: dis[1], icSahne: ic[1], ana: 'Kuthodaw pagodası', gir: 'Pagodaya gir', ic: 'Mahzenden dolan, pagodayı temizle', cik: 'Birinci kat terasından çık', len: 235, turns: [[50, -32], [55, 34]], base: s => sm(30, 180, s) * 3, side: [yamac(8, 15, 1.2, 3), yamac(8, 15, 1.2, 3)], yollar: [[44, 104, -1, 3.4, 0, 'duvar'], [130, 200, 1, 3.4, 1.4, 'kaya']],
      zones: [['harabe', 235, { name: 'Yıkık pagodalar', w: 15, rough: 1.6 }]] },
    { ad: 'Muhafızlar geçidi', disSahne: dis[2], icSahne: ic[2], ana: 'Mandalay Kalesi suru', gir: 'Sur kapısından gir', ic: 'Kapı kulesini temizle', cik: 'Surun üstüne çık', len: 240, turns: [[50, 28], [55, -30]], base: s => sm(20, 90, s) * 2.4, yollar: [[104, 154, 1, 3.4, 0, 'torba']],
      zones: [['gecit', 90, { name: 'Muhafızlar geçidi', w: 4.6, rough: .8, side: [ucurum(13, 4.5), ucurum(14, 4.5)], verge: v0 }], ['kamp', 150, { name: 'Japon karargâhı', w: 11, rough: 1.6, floor: s => -.85 * sm(7.4, 4.6, Math.abs(s - 190)) }]] },
  ],
  build: {
    patika(a, b, K, W) {
      orman(a, b, K, W); K.siperler(a + 14, b, 13, [(s, l) => W.put('kutuk2', s, l, { ry: PI / 2 + W.rr(-.4, .4) }), (s, l) => K.kaya(s, l, W.rr(1.5, 2.1)), (s, l) => { K.agac(s, l, 1.6); K.kaya(s + .4, l + 1.3, 1.2); }, (s, l) => K.blok(s, l, 2.2, 1.2, 1.1), (s, l, r) => K.tomruk(s, l, PI / 2 + r, 3)]);
      for (const s of [70, 160]) { const e = W.edges(s); W.put('kayalik2', s, e[W.rnd() < .5 ? 0 : 1] * 1.6, { ry: s, y: -.6, tint: 0xa8b494 }); } K.kemer(a + 195, 0, 4.4, 4.2, { ry: .1, kirik: true, tint: 0xa8b08c }); W.put('aslan', a + 187, 4.6, { ry: 0, sc: .85 }); W.hold(180, 192, -7, 3.4);
      K.yonler(a + 12, 1, [['MANDALAY 11 MI', 1], ['IRRAWADDY', -1]], { zemin: '#4c5236', renk: '#e4dfca' }); K.yan(a + 90, -1, 'DANGER|MINES', 'mayin'); W.put('cip', a + 34, -4.4, { ry: .25, tint: 0x6f8a5c }); W.put('sherman', a + 120, 4.2, { ry: 2.7, tint: 0xc4c4a4 });
    },
    dere(a, b, K, W) {
      for (const [s, l] of [[orta - 6.2, 2.7], [orta, -2.6], [orta + 6.2, 2.7]]) W.hold(s - 1.5, s + 1.5, l - 1.8, l + 1.8); W.hold(178, 192, -7, 3.4); orman(a, b, K, W, .8, 1.6); K.kopru(orta - 9, orta + 9, 0, 3.6, .1); K.siperler(a + 10, orta - 14, 13, [(s, l) => K.kaya(s, l, 1.8), (s, l) => W.put('kutuk2', s, l, { ry: PI / 2 }), (s, l) => K.sandik(s, l)]); K.siperler(orta + 14, b, 13, [(s, l) => K.kaya(s, l, 1.8), (s, l) => W.put('kutuk2', s, l, { ry: PI / 2 }), (s, l) => K.blok(s, l, 2, 1.2, 1)]);
      for (let s = orta - 7; s < orta + 8; s += 3) for (const g of [-1, 1]) W.rnd() < .7 && K.kaya(s, g * W.rr(3, 7.5), W.rr(.8, 1.7)); K.tekne(orta + 2, -5, .7, 0, true);
    },
    harabe(a, b, K, W) {
      for (const [s, l] of [[46, 1.5], [82, -2.5], [118.6, -3]]) W.hold(s - 2.6, s + 1, l - 1.9, l + 1.9); for (const l of [-10.5, 10.5]) W.hold(144, 192, l - 1.6, l + 1.6);
      orman(a, b, K, W, .8, 1.4); const e = s => W.edges(s); W.put('stupa', a + 60, e(a + 60)[1] + .5, { ry: -PI / 2, tint: 0xd2d4bc, sc: .9 }); W.put('stupa', a + 150, e(a + 150)[1] + 2.5, { ry: -PI / 2, tint: 0xc8ccb0, sc: .7 }); W.put('stupa', a + 190, e(a + 190)[0] - .5, { ry: PI / 2, tint: 0xd2d4bc }); W.put('pagoda', a + 290, e(a + 290)[1] + 4, { ry: -PI / 2, tint: 0xd8d8c4 }); for (const g of [0, 1]) W.put('aslan', a + 268, e(a + 268)[g] * .9, { sc: .8 }); K.yan(a + 10, 1, 'PAGODA', 'haki', { ok: 1, w: 1.2, h: .38 });
      K.siperler(a + 10, b, 12, [(s, l) => K.blok(s, l, 2.4, 1.25, 1.1, W.rr(-.2, .2)), (s, l) => { K.sutun(s, l, W.rr(2, 5.4)); K.blok(s + 1.7, l + .6, 1.4, .8, .9); }, (s, l) => W.wall('tas', s, l, W.rr(-.15, .15), 4.4, 2.2, { ruin: .7, t: .5, step: .5, tint: 0xb9bea0 }), (s, l) => { K.sutun(s, l, 1.6); K.sutun(s + .5, l + 2.4, 3.6); }, (s, l) => K.kaya(s, l, 1.8)]);
      for (let s = a + 20; s < b; s += 11) for (const g of [0, 1]) if (W.rnd() < .7) K.sutun(s, e(s)[g] + (g ? .3 : -.3), W.rr(1.6, 6)); for (const d of [120, 240]) { W.wall('tas', a + d, 0, 0, 19, 4.6, { t: .8, ruin: .45, step: .6, open: [[-3, 2.6, 0, 3]], tint: 0xb4ba9c }); K.moloz(a + d + 2, 3, 4, 20, 'tas'); }
    },
    gecit(a, b, K, W) {
      for (let s = a + 12, g = 1; s < b - 8; s += 13, g = -g) { const e = W.edges(s); K.mesale(s, g > 0 ? e[1] - .1 : e[0] + .1, 2.5); } for (const d of [24, 96, 168]) K.kemer(a + d, 0, 4.6, 4.8, { kirik: d == 96, tint: 0xa7ad92, k: 2.6 });
      K.siperler(a + 8, b, 14, [(s, l) => K.blok(s, l, 2, 1.25, 1, W.rr(-.2, .2)), (s, l) => K.kaya(s, l, 1.5), (s, l) => K.sutun(s, l, 2.2)]); for (const d of [60, 132]) for (const g of [0, 1]) W.put('aslan', a + d, W.edges(a + d)[g] * .92, { ry: g ? -PI / 2 : PI / 2, sc: .72, tint: 0xd4d6c0 }); K.kenar(a, b, .7, (s, l) => K.agac(s, l), 9, 26, 1); K.kenar(a, b, .8, (s, l) => K.bitki(s, l, 1), 0, 2); K.icine(a, b, .7, (s, l, o) => o < 1 && K.bitki(s, l, 1, .2), .15);
    },
    avlu(a, b, K, W) {
      orman(a, b, K, W, .75, 5); W.put('pagoda', a + 70, W.edges(a + 70)[0] - 5, { ry: PI / 2 }); W.put('pagoda', a + 165, W.edges(a + 165)[1] + 5, { ry: -PI / 2 }); W.put('stupa', a + 255, W.edges(a + 255)[0] - 2, { ry: PI / 2, sc: 1.3 }); W.put('stupa', a + 100, W.edges(a + 100)[1] + 1, { sc: .8 }); W.put('stupa', a + 300, W.edges(a + 300)[1] + 2, { sc: 1 }); W.put('flak88', a + 136, 1.5, { ry: PI + .2, tint: 0xb4b890 });
      for (let s = a + 12; s < b - 6; s += 9) for (const g of [0, 1]) { const l = W.edges(s)[g] * .93; if (W.rnd() < .85) K.sutun(s, l, W.rnd() < .55 ? 5.6 : W.rr(1.4, 3.4)); if (W.rnd() < .3) K.mesale(s + 1.2, l * .95, 2.2); }
      K.siperler(a + 14, b - 6, 12, [(s, l) => K.blok(s, l, 2.6, 1.2, 1.2, W.rr(-.1, .1)), (s, l) => { W.put('aslan', s, l, { sc: .62, ry: 0 }); }, (s, l) => W.wall('tas', s, l, W.rr(-.1, .1), 5, 1.9, { ruin: .5, t: .55, step: .5, tint: 0xb9bea0 }), (s, l) => { K.sutun(s, l, 1.5); K.blok(s + .2, l + 1.8, 1.5, 1.1, 1.2); }]);
      for (const d of [6, 118, 214, 318]) K.kemer(a + d, 0, 5.4, 5.6, { k: 7, ust: 1.2, kirik: d != 6, tint: 0xb4ba9c, d: 1.6 });
    },
    kamp(a, b, K, W) {
      W.hold(156, 200, -7.6, 7.6); W.hold(180, SUR + 9, -9.6, 9.6); W.hold(SUR - 4, SUR + 5, -30, 30);
      orman(a, b, K, W, .9, 1); for (const [d, g] of [[30, 1], [38, 1], [54, -1], [62, -1]]) { const e = W.edges(a + d); W.put('cadir', a + d, g > 0 ? e[1] - 1.4 : e[0] + 1.4, { ry: g > 0 ? -PI / 2 : PI / 2 }); } W.put('kamyon', a + 20, -6.6, { ry: .3, tint: 0xc8c79c }); K.yan(a + 6, 1, '司令部', 'yasak', { w: 1.3, h: .5 }); K.yan(a + 58, -1, '立入禁止', 'yasak', { w: 1.4, h: .46 }); K.yan(a + 140, 1, '弾薬', 'taktik', { ok: 1, w: 1, h: .38 }); W.put('kule', a + 180, W.edges(a + 180)[0] + .6, { ry: -PI / 2 });
      K.siperler(a + 10, b - 8, 12, [(s, l) => K.sandik(s, l), (s, l) => K.kutular(s, l), (s, l, r) => K.torba(s, l, r, 2), (s, l) => K.kutular(s, l, 4), (s, l) => K.yigin(s, l, 2, 1.2, 'camur'), (s, l) => K.varil(s, l, 4)]); K.atesli(a + 46, 6); const tg = 0xf4b49c; W.own = true; const yk = l => W.base(SUR) - .06 - W.h(SUR, l); for (const g of [-1, 1]) { W.box('tugla', SUR, g * 21, [24, 6.9, 1.5], { tint: tg, y: yk(g * 21) }); for (let l = 10; l < 32; l += 2) W.box('tugla', SUR + .1, g * l, [1.24, 1.28, .8], { tint: tg, y: yk(g * l) + 6.9 }); } W.own = false; K.elektrik(a + 20, b, s => W.edges(s)[1] + 1, 40);
    },
  },
};
