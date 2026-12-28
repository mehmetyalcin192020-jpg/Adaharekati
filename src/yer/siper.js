/* 2. Anzio köprübaşı, Şubat 1944. Siper Hattı */
import { yamac, duz, siper, cukur, kenarli, izli } from '../yan.js';
import { dis, ic } from './siper_olay.js';

const PI = Math.PI, v0 = () => 0;
/** cephe arazisi: ölü ağaçlar, tel, çukur kenarı molozu */
const cephe = (a, b, K, W, m = 5) => {
  K.kenar(a, b, .16, (s, l) => W.put('olu_cam', s, l, { sc: W.rr(.6, 1.05), y: -.35, ry: W.rr(0, 6), rx: W.rr(-.12, .12) }), m, 32, 1); K.kenar(a, b, .16, (s, l) => K.tel(s, l, W.rr(-.4, .4) + PI / 2, 2), m, 16); K.kenar(a, b, .08, (s, l) => K.kirpi(s, l), m, 22); K.kenar(a, b, .3, (s, l) => W.put('dal0', s, l, { ry: W.rr(0, 6), sc: 1.6 }), m, 12);
};
export default {
  name: 'Anzio Köprübaşı', tarih: 'Şubat 1944', yer: 'Lazio, İtalya', ordu: 'abd', dusman: 'al',
  desc: 'Bataklık geri döndü, siperler suyla doluyor. Tulumbayı çalıştır, kumandalı mayın aracını durdur, çamurdaki tankı yak ve Aprilia’ya ulaş.',
  son_yazi: 'Aprilia’daki binalar 11–12 Şubat’ta geri alındı ama elde tutulamadı; köprübaşı mayısa kadar kuşatmada kaldı. (Su kapakları, Podere 47’nin yerleşimi ve ahırdaki Goliath deposu oyun için kurgulandı.)',
  models: ['torba', 'olu_cam', 'sherman', 'panzer4', 'cip', 'flak88', 'kamyon', 'cadir', 'yikik3', 'kutuk2', 'siginak', 'kule', 'gorev', 'gorev2', 'gorev3', 'ciftyik'], texs: ['badana', 'camur', 'tahta', 'pas', 'bduvar', 'beton', 'tugla', 'oluklu', 'siva', 'sac', 'cuval', 'kiremit', 'cakilz', 'tas', 'parke'],
  sky: 'kargok', skySun: .6201, az: -118, el: 24, skyGain: .78, skyTint: [.95, 1, 1.04], haze: [.40, .43, .45], sun: 0xe6e9ea, disc: 0, int: 1.9, hemi: 2.85, hemiC: [.62, .7, .8], env: 2.3, fog: [12, 150], exp: 1.7, sand: 0x5b5042, sat: .82, con: 1.0, vig: .42, dust: [.6, .6, .58], weather: 'yagmur', wet: .3, grime: .3, tuft: 0x8b8a58, lamps: true, lampK: 1.4, rockC: 0x9a938a, view: 165,
  ground: { a: 'camur', b: 'camur', c: 'camur', ca: 0xb9a68e, cb: 0x8f8a6c, cc: 0xa89478, sa: 3, sb: 4.2, sc: 4, puddle: 1 }, verge: kenarli(1), bump: .3,
  side: [duz(4, 26, 1), duz(4, 26, 1)],
  bolge: [
    { ad: 'Birinci siper hattı', disSahne: dis[0], icSahne: ic[0], ana: 'Podere 47 çiftlik evi', gir: 'Çiftlik evine gir', ic: 'Evi temizle, üst kattan dolan', cik: 'Mahzenden dışarı çık', cokme: true, len: 235, turns: [[50, -30], [55, 36]], side: [duz(4, 26, 1), duz(4, 26, 1)], yollar: [[132, 204, 1, 3.4, 0, 'duvar'], [162, 206, -1, 3, 1.2, 'torba']],
      zones: [['hat', 110, { name: 'Birinci siper', w: 3, rough: .4, side: [siper(2.1), siper(2.1)], verge: v0 }], ['ciftlik', 125, { name: 'Çiftlik yolu', w: 10, rough: 1.5, side: [yamac(4, 20, 1.2, 8), yamac(5, 20, 1.2, 8)] }]] },
    { ad: 'Tarafsız bölge', disSahne: dis[1], icSahne: ic[1], ana: 'Büyük ahır', gir: 'Ahıra gir', ic: 'Ahırı ve samanlığı temizle', cik: 'Samanlık kapısından çık', len: 235, turns: [[45, 34], [60, -34]], side: [duz(4, 26, 1), duz(4, 26, 1)], yollar: [[60, 130, -1, 3.4, -1.1, 'torba'], [140, 206, 1, 3.4, 1.1, 'kaya']],
      zones: [['tarafsiz', 235, { name: 'Tarafsız bölge', w: 15, rough: 2, floor: cukur(13, 3.4, 1), verge: v0 }]] },
    { ad: 'Alman siperleri', disSahne: dis[2], icSahne: ic[2], ana: 'Aprilia kulesi', gir: 'Belediye kulesine gir', ic: 'Kuleyi kat kat temizle', cik: 'Kulenin damına çık', len: 240, turns: [[50, -28], [55, 30]], side: [duz(4, 26, 1), duz(4, 26, 1)], yollar: [[134, 204, -1, 3.4, 0, 'duvar'], [36, 92, 1, 2.6, 0, 'torba']],
      zones: [['karsi', 112, { name: 'Alman siperleri', w: 3.2, rough: .4, side: [siper(2.2), siper(2.2)], verge: v0 }], ['ciftlik', 128, { name: 'Aprilia yıkıntıları', w: 11, rough: 1.5, side: [yamac(4, 20, 1.2, 8), yamac(5, 20, 1.2, 8)] }]] },
  ],
  build: {
    geri(a, b, K, W) {
      K.siperler(a + 14, b - 6, 14, [(s, l) => K.sandik(s, l), (s, l, r) => K.torba(s, l, r, 2), (s, l) => K.kutular(s, l), (s, l) => K.varil(s, l, 4), (s, l, r) => K.tomruk(s, l, PI / 2 + r, 3)]);
      W.put('kamyon', a + 30, 5.6, { ry: .1 }); W.put('cip', a + 100, 5.2, { ry: .4, tint: 0x6f8a5c }); W.put('sherman', a + 190, 5.4, { ry: 3 }); K.yonler(a + 9, 1, [['ANZIO 9 MI', -1], ['CISTERNA', 1], ['ROMA 33 MI', 1]], { zemin: '#4c5236', renk: '#e4dfca' }); K.yan(a + 44, -1, 'AID STATION', 'haki', { ok: 1, h: .4 }); K.yan(a + 128, 1, 'VIA ANZIATE', 'yol', { h: .42 }); K.yan(a + 196, -1, 'DANGER|MINES', 'mayin'); W.put('kamyon', a + 118, -5.4, { ry: 3 }); for (const [d, g] of [[52, 1], [60, 1], [84, -1], [92, -1], [150, 1]]) { const e = W.edges(a + d); W.put('cadir', a + d, g > 0 ? e[1] + .6 : e[0] - .6, { ry: g > 0 ? -PI / 2 : PI / 2 }); } K.top(a + 135, 5.5, -.5); K.top(a + 172, -5, .3); K.atesli(a + 72, 3.2);
      K.kenar(a, b, .35, (s, l) => W.put('olu_cam', s, l, { sc: W.rr(.7, 1.15), y: -.35, ry: W.rr(0, 6) }), 3, 30, 1); K.kenar(a, b, .8, (s, l) => K.ot(s, l, 1.2, 5), .5, 14); K.elektrik(a, b, s => W.edges(s)[0] - 1.5, 36);
    },
    hat(a, b, K, W) { W.hold(15, 25, -3, 3); W.hold(52, 60, -3, 3); W.hold(94, 102, -3, 3);
      K.kaplama(a + 5, b - 5, 'tahta'); K.izgara(a + 3, b - 3); for (let s = a + 15, g = 1; s < b - 12; s += W.rr(13, 17), g = -g) { const e = W.edges(s), l = g > 0 ? e[1] - 1.15 : e[0] + 1.15; if (W.rnd() < .6) K.torba(s, l, 0, 1); else K.sandik(s, l, PI / 2); if (W.rnd() < .5) W.put('sandik2', s + 4, (g > 0 ? e[0] : e[1]) + g * .5, { ry: PI / 2, sc: 1.4 }); if (W.rnd() < .5) K.varil(s - 4, (g > 0 ? e[0] : e[1]) + g * .5, 1); }
      for (const d of [.3, .72]) { const s = a + (b - a) * d; K.siginak(s, 0, 4.9, 9, { m: 'tahta', kapi: .4 }); } K.yan(a + 8, 1, 'KEEP YOUR|HEAD DOWN', 'haki', { w: 1.1, h: .56, y: 1.35, ic: .75 }); K.yan(b - 14, -1, "NO MAN'S LAND", 'haki', { ok: 1, w: 1.5, h: .36, y: 1.4, ic: .75 }); cephe(a, b, K, W, 4);
    },
    tarafsiz(a, b, K, W) { W.hold(98, 118, -5, 5);
      K.siperler(a + 12, b, 12, [(s, l) => { K.kirpi(s, l); K.kirpi(s + .8, l + 1.8); }, (s, l) => W.put('kutuk2', s, l, { ry: PI / 2 + W.rr(-.3, .3) }), (s, l, r) => K.torba(s, l, r, 2), (s, l) => K.kirik(s, l, W.rr(-.3, .3), 4, 1.5), (s, l) => K.yigin(s, l, 2, 1.25, 'camur')]);
      W.put('sherman', a + 62, 6, { ry: .7, rz: .1, tint: 0x8d7f70 }); W.put('panzer4', a + 160, -6.5, { ry: 2.2, tint: 0x8d7f70 }); W.put('sherman', a + 238, 5, { ry: -.4, rx: -.08, tint: 0x8d7f70 }); for (const [d, g] of [[30, 1], [120, -1], [205, 1], [275, -1]]) K.yan(a + d, g, 'ACHTUNG|MINEN!', 'mayin', { ic: 2.5 }); K.moloz(a + 62, 5, 4, 16, 'pas'); K.moloz(a + 160, -5, 4, 16, 'pas'); K.atesli(a + 110, 8);
      K.icine(a, b, .11, (s, l) => W.put('olu_cam', s, l, { sc: W.rr(.45, .85), y: -.35, ry: W.rr(0, 6) }), .5); K.icine(a, b, .12, (s, l, o) => o < 5 && K.tel(s, l, W.rr(-.3, .3), 1), .5); cephe(a, b, K, W, 1);
    },
    karsi(a, b, K, W) { W.hold(34, 42, -3, 3); W.hold(92, 100, -3, 3);
      K.kaplama(a + 5, b - 5, 'oluklu', { tint: 0x9a8c80 }); K.izgara(a + 3, b - 3); for (let s = a + 13, g = -1; s < b - 12; s += W.rr(13, 17), g = -g) { const e = W.edges(s), l = g > 0 ? e[1] - 1.2 : e[0] + 1.2; W.pick([() => K.torba(s, l, 0, 1), () => K.sandik(s, l, PI / 2), () => K.kutular(s, l, 2, 1.1)])(); }
      K.siginak(a + 60, 0, 5.6, 10, { kapi: .8 }); K.siginak(b - 40, 0, 5.6, 8, { kapi: -.8 }); K.yan(a + 12, -1, 'Kp.Gef.St.', 'yon', { ok: 1, w: 1.2, h: .34, y: 1.4, ic: .75 }); K.yan(a + 120, 1, 'Munition', 'yon', { ok: 1, w: 1.1, h: .34, y: 1.4, ic: .75 }); for (const d of [100, 170]) { const e = W.edges(a + d); W.put('siginak', a + d, e[1] + 6, { ry: PI, y: -.5, col: false }); W.put('siginak', a + d + 30, e[0] - 6, { ry: PI, y: -.5, col: false }); } cephe(a, b, K, W, 4);
    },
    ciftlik(a, b, K, W) { const ilk = a < 111; if (ilk) W.hold(130, 159, -14, 6); else W.hold(150, 200, -1, 10);
      const L = (s, g, d) => { const e = W.edges(s); return g > 0 ? e[1] + d : e[0] - d; }; W.put('yikik3', a + 45, L(a + 45, 1, ilk ? 6 : 3), { ry: -PI / 2 }); K.bina(a + 105, L(a + 105, -1, 4), 8, 11, 2, { m: 'tas', ruin: .6, roof: null, kapi: { sag: 0 } }); W.put('yikik3', a + 190, L(a + 190, -1, 3), { ry: PI / 2 }); K.bina(a + 150, L(a + 150, 1, 1), 9, 13, 2, { m: 'tugla', ruin: .7, kapi: { sol: 0 } }); K.bina(a + 225, L(a + 225, 1, 0), 9, 11, 1, { m: 'tugla', ruin: .5, roof: null });
      K.siperler(a + 10, b, 13, [(s, l) => K.kirik(s, l, W.rr(-.2, .2), 4.5, 1.8), (s, l) => K.saman(s, l), (s, l, r) => K.torba(s, l, r, 2), (s, l) => K.sandik(s, l), (s, l) => K.yigin(s, l, 1.9, 1.3)]); W.put('cip', a + 80, 4, { ry: .7, rz: .12, tint: 0x5d6650 }); W.put('panzer4', a + 122, 5, { ry: 2.8 }); W.put('flak88', a + 236, -5, { ry: .2 }); K.yonler(a + 14, 1, [['CISTERNA 3 km', 1], ['ANZIO 18 km', -1]], { zemin: '#e6e1d0', renk: '#1b2233' }); K.yan(a + 172, 1, 'PODERE 47', 'yol', { w: 1.3, h: .4 }); K.ahsapCit(a + 5, a + 90, s => W.edges(s)[0] - .2); K.ahsapCit(a + 170, b - 5, s => W.edges(s)[1] + .1); K.atesli(a + 130, -2);
      K.kenar(a, b, .8, (s, l) => K.ot(s, l, 1.2, 6), .5, 22); K.kenar(a, b, .2, (s, l) => W.put('olu_cam', s, l, { sc: W.rr(.8, 1.2), y: -.35, ry: W.rr(0, 6) }), 9, 32, 1);
    },
    koru(a, b, K, W) {
      K.siperler(a + 10, b - 30, 12, [(s, l) => W.put('kutuk2', s, l, { ry: PI / 2 + W.rr(-.3, .3) }), (s, l) => K.kaya(s, l, W.rr(1.5, 1.9)), (s, l, r) => K.yuva(s, l, r), (s, l, r) => K.tomruk(s, l, PI / 2 + r, 3), (s, l) => K.yigin(s, l, 2, 1.2, 'camur')]); K.siginak(b - 14, 0, 8, 9); W.put('kule', b - 46, W.edges(b - 46)[1] + 1, { ry: PI / 2 }); K.tel(b - 26, W.edges(b - 26)[0] + 1.6, 0, 1); K.yan(a + 10, -1, 'PADIGLIONE', 'yol', { ok: 1, w: 1.5, h: .38 }); K.yan(a + 96, 1, 'ACHTUNG|MINEN!', 'mayin'); K.yan(b - 40, 1, 'SPERRGEBIET|BETRETEN VERBOTEN', 'yasak'); W.put('kamyon', a + 150, 5.4, { ry: 2.7, tint: 0xa8a69a }); K.tel(b - 26, W.edges(b - 26)[1] - 1.6, 0, 1);
      K.kenar(a, b, .75, (s, l) => W.put('olu_cam', s, l, { sc: W.rr(.7, 1.4), y: -.35, ry: W.rr(0, 6) }), .8, 32, 1); K.icine(a, b, .09, (s, l) => W.put('olu_cam', s, l, { sc: W.rr(.6, 1), y: -.35, ry: W.rr(0, 6) }), .6); K.kenar(a, b, .5, (s, l) => K.kutuk(s, l), 1, 16); K.kenar(a, b, .9, (s, l) => K.ot(s, l, 1.2, 5), .3, 18); K.icine(a, b, .4, (s, l) => W.put('dal1', s, l, { ry: W.rr(0, 6), sc: 1.5 }), .4);
    },
  },
};
