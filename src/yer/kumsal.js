/* 1. Omaha Plajı, 6 Haziran 1944 */
import { lerp, sm } from '../world.js';
import { yamac, kiyi, siper, cukur, kenarli } from '../yan.js';
import { dis, ic } from './kumsal_olay.js';

const PI = Math.PI, v0 = () => 0, sig = kiyi(-7, .055, 0), derin = (s, o) => sig(s, o) - Math.max(0, o - 8) * .18; // çıkarma araçlarının batabileceği derinlik
export default {
  name: 'Omaha Plajı', tarih: '6 Haziran 1944', yer: 'Normandiya, Fransa', ordu: 'abd', dusman: 'al',
  desc: 'Çıkarma araçları vurulup batıyor. Bangalor borularıyla teli aç, donanmayı yönlendir, Vierville yokuşundan yukarı çık.',
  son_yazi: 'Vierville yokuşu açıldı, kumsal tutundu. (Damdaki 88’lik, çöken komuta sığınağı ve batarya baskını oyun için kurgulandı.)',
  models: ['lcvp', 'sherman', 'cip', 'torba', 'siginak', 'kule', 'cadir', 'kamyon', 'lastik', 'kayalik1', 'kayalik2', 'kutuk2', 'flak88', 'gorev', 'gorev2', 'siginakyik'], texs: ['kaya', 'tas', 'siva', 'kiremit', 'sac', 'tahta', 'pas', 'bduvar', 'beton', 'tugla', 'cuval', 'oluklu', 'cakilz'],
  sky: 'kargok', skySun: .6201, az: -152, el: 28, skyGain: .92, skyTint: [.97, 1, 1.04], haze: [.55, .58, .60], sun: 0xf2ece0, disc: 0, int: 2.6, hemi: 2.3, hemiC: [.66, .74, .86], env: 2.3, bounce: 1.4, fog: [30, 260], exp: 1.12, cloud: .3, sand: 0xa8997c, sat: .88, con: 1, vig: .34, dust: [.7, .7, .68], tuft: 0xa3a868, shrubC: 0xc2c49a, lamps: true, lampK: 1.4, rockC: 0xb8b0a2, grime: .25,
  ground: { a: 'kum', b: 'cim', c: 'kaya', ca: 0xc4b392, cb: 0x8f9660, puddle: .25, sa: 3.2, sb: 3, sc: 7 }, water: { seaA: 0x5d7f7c, seaB: 0x22363f, spark: .35, waves: 1.35 }, verge: kenarli(1),
  side: [kiyi(-7, .07, 1), yamac(9, 13)],
  bolge: [
    { ad: 'Dog Green kumsalı', disSahne: dis[0], icSahne: ic[0], ana: 'WN 71 kazamatı', gir: 'Kazamatın kapısından gir', ic: 'Kazamatı temizle', cik: 'Dama çık, yamaca geç', len: 235, turns: [[60, 26], [40, -26]], base: s => sm(150, 225, s) * 3.2,
      side: [kiyi(-7, .07, 1), yamac(9, 13)], yollar: [[52, 128, 1, 3.6, 1.7, 'torba']],
      zones: [
        ['kiyi', 160, { name: 'Dog Green kumsalı', w: [12, 11], rough: 2, side: [derin, yamac(9, 12)], floor: cukur(19, 3, .7), verge: v0 }],
        ['mevzi', 75, { name: 'Kıyı seddi siperleri', w: 4.4, rough: .5, side: [siper(2, 4, 9), siper(2.1, 5, 10)], verge: v0 }]] },
    { ad: 'Vierville yokuşu', disSahne: dis[1], icSahne: ic[1], ana: 'Komuta sığınağı', gir: 'Komuta sığınağına gir', ic: 'Üst kattan dolan, sığınağı temizle', cik: 'Alt kattaki tünelden çık', cokme: true, len: 235, turns: [[50, -30], [45, 34]], base: s => sm(20, 150, s) * 4,
      side: [yamac(7, 14), yamac(10, 14)], yollar: [[40, 98, -1, 3.2, 1.4, 'kaya'], [142, 206, 1, 3.4, 0, 'duvar']], bina: [['ciftlikevi', 168, -1]],
      zones: [['yamacyol', 115, { name: 'Vierville yokuşu', w: 7, rough: 1.8 }], ['koy', 120, { name: 'Vierville-sur-Mer', w: 9, rough: 1, side: [yamac(5, 20, 1.2, 9), yamac(7, 20, 1.2, 9)] }]] },
    { ad: 'Batarya siperleri', disSahne: dis[2], icSahne: ic[2], ana: 'Ateş idare kulesi', gir: 'Ateş idare kulesine gir', ic: 'Kuleyi kat kat temizle', cik: 'Dama çıkıp işaret ver', len: 240, turns: [[45, 28], [60, -30]], base: s => sm(30, 90, s) * 2.6,
      side: [yamac(6, 18), yamac(7, 18)], yollar: [[84, 150, 1, 3.4, 1.2, 'torba'], [150, 212, -1, 3.2, 0, 'kaya']],
      zones: [['mevzi', 70, { name: 'Bağlantı siperi', w: 3.6, rough: .4, side: [siper(2.2, 4, 9), siper(2.2, 4, 9)], verge: v0 }], ['karargah', 170, { name: 'Batarya sahası', w: 15, rough: 1.6 }]] },
  ],
  build: {
    kiyi(a, b, K, W) {
      W.hold(136, 146, -18, 14);
      K.siperler(a + 14, b, 14, [(s, l, r) => { K.kirpi(s, l); K.kirpi(s + .6, l + 1.9); }, (s, l, r) => K.torba(s, l, r, 2), (s, l, r) => K.tomruk(s, l, PI / 2 + r, 3), (s, l, r) => K.yuva(s, l, r), (s, l) => K.kaya(s, l, 1.7), (s, l) => K.sandik(s, l)]);
      for (let s = a + 10; s < b; s += 15) { const e = W.edges(s); for (let k = 0; k < 3; k++) K.kirpi(s + W.rr(-5, 5), e[0] - W.rr(1, 12), W.rr(.9, 1.2)); if (W.rnd() < .6) K.tel(s, e[1] - W.rr(1, 2.6), PI / 2 + W.rr(-.2, .2), 3); }
      for (const [s, l, r] of [[4, -21, .12], [62, -24, -.16], [108, -20, .2], [158, -27, -.1], [214, -21, .08], [268, -25, -.2], [322, -20, .14], [372, -26, -.08]]) W.put('lcvp', s, l, { abs: -1.05, ry: PI / 2 + r, rz: r * .3, col: false, blob: false });
      W.put('sherman', 172, 4.6, { ry: 2.6 }); W.put('sherman', 330, -4, { ry: .5 }); W.put('sherman', 86, W.edges(86)[0] - 6, { ry: 2.2, y: -.5, rz: .08 }); W.put('cip', 290, 4.2, { ry: 2.4, tint: 0x6f8a5c });
      for (const [s, l] of [[60, 1], [148, 1], [226, 1], [306, 1], [384, 1]]) K.tabela(s, W.edges(s)[l] - 1.5, 'ACHTUNG|MINEN!', { w: 1.0, h: .56, zemin: '#d9cfb4', renk: '#7c1a12', ry: W.rr(-.5, .2), y: 1.05 }); W.put('lastik', 170, 1.8, { rx: PI / 2, y: .1 }); K.varil(252, 6, 3); K.moloz(332, -4, 5, 14);
      for (const s of [96, 236, 372]) { const e = W.edges(s); W.put('siginak', s, e[1] + 7, { ry: PI / 2, y: -.6 }); K.torba(s - 5, e[1] + 1, PI / 2, 1); }
      K.kenar(a, b, .5, (s, l, o, g) => { if (g > 0) W.rnd() < .5 ? K.ot(s, l, 1.2, 7) : K.cali(s, l); else if (o < 7 && W.rnd() < .3) K.kaya(s, l, W.rr(.7, 1.8)); }, 1, 26); K.kenar(a, b, .4, (s, l, o, g) => g > 0 && K.cali(s, l), 5, 24, 1); K.icine(a, b, .3, (s, l) => W.put(W.pick(['cakil0', 'dal0']), s, l, { ry: W.rr(0, 6) }), 1);
    },
    mevzi(a, b, K, W) {
      K.kaplama(a + 5, b - 5, 'tahta');
      for (let s = a + 16, g = 1; s < b - 12; s += 17, g = -g) { const e = W.edges(s), l = g > 0 ? e[1] - 1.25 : e[0] + 1.25; K.torba(s, l, 0, 1); if (W.rnd() < .5) K.sandik(s + 5, l + g * .2, PI / 2); }
      K.siginak(a + 34, 0, 6.2, 8, { kapi: 1 }); K.kenar(a, b, 1.1, (s, l) => K.ot(s, l, 1.1, 5), 2.5, 22); K.kenar(a, b, .3, (s, l) => K.cali(s, l), 5, 26, 1); K.tabela(a + 9, W.edges(a + 9)[0] + .4, 'WN 71', { w: .8, h: .34, zemin: '#3b3d33', renk: '#d8d2bd' }); K.kenar(a + 6, b - 6, .25, (s, l, o, g) => K.tel(s, l, PI / 2, 2), 4, 7);
    },
    yamacyol(a, b, K, W) {
      W.hold(100, 122, -9, 24);
      K.siperler(a + 12, b, 15, [(s, l) => K.kaya(s, l, W.rr(1.5, 2)), (s, l, r) => K.torba(s, l, r, 2), (s, l) => K.kutuk(s, l, PI / 2), (s, l, r) => K.yuva(s, l, r), (s, l) => K.sandik(s, l), (s, l) => K.kirik(s, l, 0, 4, 1.6, 'tugla')]);
      K.ahsapCit(a + 5, b - 5, s => W.edges(s)[0] + .15); K.kenar(a, b, 1.5, (s, l, o, g) => { if (g > 0 || o < 1.5) K.ot(s, l, 1.3, 8); if (g > 0 && W.rnd() < .25) K.cali(s, l); }, .3, 22); K.kenar(a, b, .22, (s, l, o, g) => g > 0 && K.agac(s, l), 3, 28, 1);
      K.tabela(a + 8, W.edges(a + 8)[1] - .9, 'VIERVILLE-SUR-MER', { w: 1.9, h: .4, ok: 1, zemin: '#e3dfd0', renk: '#1d2430' }); K.tabela(a + 148, W.edges(a + 148)[1] - 1.1, 'Kp.Gef.St.', { w: 1.2, h: .34, ok: 1, zemin: '#c9b98f' }); K.tabela(a + 262, W.edges(a + 262)[1] - 1, 'ACHTUNG|MINEN!', { w: 1, h: .56, zemin: '#d9cfb4', renk: '#7c1a12', y: 1.05 }); K.icine(a, b, .5, (s, l, o) => o < 3.4 && K.ot(s, l, .9, 5), .3);
      for (const s of [a + 60, a + 235]) { const e = W.edges(s); W.put('kayalik2', s, e[0] - 6, { y: -4, ry: s }); W.put('kayalik1', s + 40, e[1] + 6, { y: -1, ry: s * 2 }); W.put('siginak', s + 80, e[1] + 4.5, { ry: PI / 2, y: -.3 }); }
      W.put('cadir', a + 150, 5.4, { ry: -1.4 }); W.put('cadir', a + 158, 5.6, { ry: -1.7 }); K.varil(a + 154, 2.6, 2); W.put('kamyon', a + 185, -3.8, { ry: .3, tint: 0xb8b7ad }); W.put('kule', a + 300, W.edges(a + 300)[1] + 3, { ry: PI / 2 });
    },
    *koy(a, b, K, W) {
      for (let s = a + 14, i = 0; s < b - 8; s += 23, i++) for (const g of [-1, 1]) { yield; const e = W.edges(s), l = g < 0 ? e[0] - 2 : e[1] + 3; if (g < 0 && i % 3 == 2) continue; K.bina(s + g * 3, l + g * 3.2, 7.4, 9.6, W.pick([1, 2, 2]), { m: W.pick(['tas', 'tas', 'siva']), roof: 'cati', ruin: i % 3 == 1 ? W.rr(.35, .6) : 0, kapi: g > 0 ? { sol: 0 } : { sag: 0 } }); W.rnd() < .6 && K.varil(s + 5, l - g * 3.4, 2); }
      K.siperler(a + 8, b, 15, [(s, l) => K.sandik(s, l), (s, l) => K.tekne(s, l), (s, l, r) => K.tomruk(s, l, PI / 2 + r, 3), (s, l, r) => K.torba(s, l, r, 2), (s, l) => K.varil(s, l, 4)]); K.elektrik(a, b, s => W.edges(s)[1] - .6, 38);
      K.kenar(a, b, .9, (s, l, o, g) => g > 0 ? K.ot(s, l, 1.3, 6) : o < 3 && K.ot(s, l, 1, 4), .3, 24); K.kenar(a, b, .16, (s, l, o, g) => (g > 0 || o < 3) && K.agac(s, l), 2, 26, 1);
      K.tabela(a + 5, W.edges(a + 5)[1] - .7, 'VIERVILLE-|SUR-MER', { w: 1.7, h: .74, zemin: '#e9e4d3', renk: '#16203a', cer: '#a02a20' }); K.tabela(a + 92, W.edges(a + 92)[1] - .8, 'GRANDCAMP 11 km', { w: 1.7, h: .36, ok: 1, zemin: '#e3dfd0', renk: '#1d2430' }); K.tabela(a + 93, W.edges(a + 93)[1] - .8, 'COLLEVILLE 5 km', { w: 1.6, h: .36, ok: -1, zemin: '#e3dfd0', renk: '#1d2430', y: 1.33, direk: false }); K.tabela(a + 170, W.edges(a + 170)[0] + .8, 'CAFÉ DE LA MARINE', { w: 1.8, h: .46, zemin: '#26412f', renk: '#e8dcb4', cer: '#c9ad62', ry: .3 }); W.put('sherman', a + 130, 5.6, { ry: 2.95 }); W.put('cip', a + 204, -5.2, { ry: .3, tint: 0x6f8a5c }); for (let k = 0; k < 4; k++) K.tekne(a + 40 + k * 55, W.edges(a + 40 + k * 55)[0] - 11, 0, -.35);
    },
    iskele(a, b, K, W) {
      const Y = W.base((a + b) / 2) + .15; K.kopru(a - 7.5, b + 7.5, 0, 4.1, 0, { abs: Y }); for (let s = a + 14, g = 1; s < b - 8; s += 18, g = -g) W.put(W.pick(['sandik1', 'varil', 'sandik2']), s, g * 1.05, { abs: Y + .04, sc: 1.5, col: .55 }), W.put('sandik1', s + 1.1, g * 1.2, { abs: Y + .04, sc: 1.4, col: .5, ry: .3 });
      for (const [k, g] of [[.22, -1], [.55, 1], [.8, -1]]) { const s = lerp(a, b, k); K.tekne(s, g * 5.4, PI / 2, -.4, true); K.tekne(s + 9, g * 6.6, PI / 2 + .2, -.4, true); }
    },
    karargah(a, b, K, W) {
      W.hold(a + 31, a + 41, -1, 9); W.hold(a + 67, a + 77, -10, 0); W.hold(a + 95, a + 102, 1, 11); W.hold(a + 110, a + 118, -18, 18);
      K.siperler(a + 26, b - 20, 14, [(s, l, r) => K.yuva(s, l, r), (s, l, r) => K.torba(s, l, r, 2), (s, l) => K.sandik(s, l), (s, l) => { K.kirpi(s, l); K.kirpi(s, l + 2); }, (s, l) => K.kaya(s, l, 1.7)]); K.siginak(a + 70, 0, 9, 10, { kapi: 2 }); K.top(a + 118, 5, -.6); K.top(a + 150, -5, .5);
      W.put('kule', a + 40, W.edges(a + 40)[1] + 2, { ry: PI / 2 }); W.put('kule', b - 40, W.edges(b - 40)[0] - 2, { ry: -PI / 2 }); W.put('kamyon', a + 98, -5, { ry: 2.9, tint: 0xb8b7ad }); K.tabela(a + 7, W.edges(a + 7)[1] - 1, 'SPERRGEBIET|BETRETEN VERBOTEN', { w: 1.9, h: .74, zemin: '#d9cfb4', renk: '#1c1a17', cer: '#8c1f16' }); K.tabela(a + 56, W.edges(a + 56)[0] + 1.2, 'BATTERIE', { w: 1.2, h: .36, ok: 1, zemin: '#3b3d33', renk: '#d8d2bd' }); for (const g of [0, 1]) K.tel(a + 62, W.edges(a + 62)[g] - (g ? 1.4 : -1.4), 0, 1);
      K.kenar(a, b, 1.1, (s, l) => K.ot(s, l, 1.3, 7), .5, 22); K.kenar(a, b, .16, (s, l) => K.agac(s, l), 4, 26, 1); K.icine(a, b, .4, (s, l, o) => o < 3 && K.ot(s, l, .8, 4), .3);
    },
  },
};
