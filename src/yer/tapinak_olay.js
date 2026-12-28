/* Mandalay'in canlı olayları ve görevleri. Tarihte olanlar: Gurkaların 8–9 Mart gecesi Mandalay Tepesi'ne çıkışı, Berkshire birliğinin tünellere yakıt varilleri yuvarlayıp ateşe vermesi, Kuthodaw'ın 729 mermer kitabesi,
   Dufferin Kalesi'nin 6,9 metrelik tuğla suru ve hendeği, 5,5 inçlik obüslerin suru doğrudan dövmesi, 20 Mart'ta kalede çekilen beyaz bayrak.
   Kurgu olanlar: gedikten kaleye girilmesi (tarihte açılan gedikler küçük kaldı, hücumlar geri çevrildi; Japonlar lağımlardan kaçtı), sık orman, karargâh kampı, pagodadaki el yazmalarının kurtarılması, kapı kulesindeki hücreler */
import * as THREE from 'three';
import { P } from '../state.js';
import { camera, shadowDirty } from '../scene.js';
import { sfx } from '../audio.js';
import { msg, hurt } from '../game.js';
import { particle } from '../effects.js';
import { rand, clamp } from '../utils.js';
import { yum, kayit, bos, yolBos, koy4, dizi, dusen, suYol, topAt, devril } from './ortak_olay.js';

const V3 = THREE.Vector3, PI = Math.PI, A = new V3(), C = new V3(), TOZ = 0x9a8f78, TUGLA = 0xa87058;
/** hiç ışık almayan ağız */
const KARA = new THREE.MeshBasicMaterial({ color: 0x040302 });
const nerede = O => O.W.path.project(camera.position.x, camera.position.z, O.S.s, {});

/* ---------- 1. İravadi patikası: köprünün altındaki barut, devrilen aslan ---------- */
function patika(O) {
  O.agda = true; const { W } = O, KS = 146, AS = 187, a = O.aci(AS), b = [[KS - 6.2, 2.7], [KS, -2.6], [KS + 6.2, 2.7]].map(([s, l], i) => { const p = O.yol(s, l), g = koy4(O, 8, p, O.aci(s) + [.3, -.4, 1.2][i]), lb = O.lamba(p.clone().add(new V3(0, .42, 0)), { boy: .5, yan: 11 }); return { g, lb, p: yolBos(O, s, l + (l > 0 ? 1 : -1)) }; });
  /* aslan, tabanının iç kenarından devrilir */
  const sc = .85, w = 1.02 * sc, kok = new THREE.Group(), as = O.model('aslan', { renk: 0xd4d6c0 }); O.g.add(kok); kok.add(as); as.scale.setScalar(sc); as.position.x = -w; const kp = O.yol(AS, -4.6 + w); O.koy(kok, kp, a); as.updateMatrixWorld(true); O.isikla(as); const vk = as.children.map(m => O.kati(m)), en = O.engel(O.yol(AS, -4.6), w, w, a, 0, 3.6);
  const par = dusen(O, 'tas', [[AS - 1.5, -2.2], [AS + 7.4, 1.6], [AS + 6.6, -2.4], [AS + 9, 3.2]].map(([s, l]) => O.yol(s, l)), 4.6, { ara: .5, k: .7, n: 3 }), T0 = 3.4, T = 2.3, dev = t => { const u = devril(t - T0, T); O.koy(kok, C.copy(kp).setY(kp.y + (1 - Math.cos(u * PI / 2)) * -.12), a, 0, -PI / 2 * .985 * u); for (const m of as.children) m.updateMatrixWorld(true); };
  let bT = 0;
  return {
    olay: { aslan: { sure: T0 + T + 1.6, bas: hemen => { if (!hemen) { msg('Havan ateşi: yere yat!', 2); sfx.duduk(O.yol(AS, 0)); } },
      an: [...[[.9, 176, 6], [1.8, 193, -7], [2.6, 181, -8]].map(([t, s, l]) => [t, () => { const p = O.yol(s, l, .2); O.patla(p, 1.2, { hasar: 30, r: 3 }); O.toz(p, 7, 1.3, TOZ); }]), [T0, () => { const p = O.yol(AS, -5.4, 1); O.patla(p, 2); O.toz(p, 18, 1.8, TOZ); O.kivilcim(p, 20, 9); O.sars(p, 1.2); sfx.cokme(p); O.kaldir(O.col, en); for (const k of vk) O.kaldir(O.sol, k); msg('Aslan devriliyor: sağa kaç!', 2.4); }],
        [T0 + T - .02, () => { const p = O.yol(AS, -1.8, .4); O.toz(p, 24, 1.8, TOZ); O.sars(p, 1.5); sfx.carpma(p); sfx.cokme(p); if (!O.S.icerde && Math.hypot(camera.position.x - p.x, camera.position.z - p.z) < 2.2) hurt(70); }]],
      kare: (t, dt) => { dev(t); par.kare(t - T0 - .3, dt); }, son: hemen => { if (hemen) { O.kaldir(O.col, en); for (const k of vk) O.kaldir(O.sol, k); } dev(99); par.kare(99, 0); for (const m of as.children) O.kati(m); O.engel(O.yol(AS, -4.6 + w + 1.75), 1.85, .85, a, 0, 1.7); O.yolAgi(); shadowDirty(); if (!hemen) msg('Aslan yolu kesti. Sağından, kemerin altından geç', 3); } } },
    adim: [
      { t: 'isle', ad: 'Köprünün altındaki barutu sök', duyur: 'Köprüye patlayıcı bağlamışlar: dereye in, üç sandığın fitilini sök', yazi: 'Fitili sök', tut: 1.8, nokta: b.map(q => ({ p: q.p, r: 2.4, dy: .8, yap: () => { q.g.visible = q.lb.on = false; } })) },
      { t: 'git', ad: 'Aslanlı kapıya yaklaş', duyur: 'Köprü bizim. Tepenin eteğindeki aslanlı kapıya yürü', s: AS - 15, yer: O.yol(AS - 13, 1), kayit: kayit(O, KS + 13) },
      { t: 'bekle', ad: 'Havan ateşi: sağda kal', olay: 'aslan', yer: O.yol(AS, -3, 2), dy: 2, kayit: kayit(O, AS - 16, 2), bas: O => { O.sinir = AS - 6; O.baslat('aslan'); }, son: O => { O.sinir = null; } },
    ],
  };
}
/** Tepe merdivenleri: tünellere yakıt varili yuvarlanır */
function merdiven(O) {
  const a = O.B.a, T = [[-1, .1, 6.24], [1, 3.3, 6.24]].map(([g, y, z]) => {
    const p = bos(O, g * 4.1, y, z), q = O.B.local(p.x, p.z, {}), lz = z, m = O.ic(g * 6.76, y, lz), kap = O.kutu('tas', [[.5, 1.75, .45, 0, 0, -.95, 0, 0xa8ac94], [.5, 1.75, .45, 0, 0, .95, 0, 0xa8ac94], [.55, .4, 2.4, 0, 1.75, 0, 0, 0x9aa088]]), ic = O.kutu('duz', [[.06, 1.75, 1.5, g * .1, 0, 0, 0, 0x060504]]); ic.children.forEach(m => { m.material = KARA; }); for (const k of [kap, ic]) { O.koy(k, m, a); O.isikla(k); } O.kati(kap, null, 'rock');
    const x0 = q.x - g * .2 + g * .9, v = koy4(O, 5, O.ic(x0, y + .3, lz), a + PI / 2, [.3, .46, .6]), e = O.col[O.col.length - 1]; return { g, y, z: lz, p, m, v, x0, x1: g * 6.4, e, t: -1, k: 0 };
  }), kare = q => { const u = clamp(q.t / 1.5, 0, 1), x = q.x0 + (q.x1 - q.x0) * u * (.4 + .6 * u); O.koy(q.v, O.ic(x, q.y + .3, q.z), a + PI / 2, (x - q.x0) / .29); };
  O.her = dt => { for (const q of T) if (q.t >= 0 && q.t < 3) { const o = q.t; q.t += dt; kare(q); if (o < 1.55 && q.t >= 1.55) { q.v.visible = false; const p = A.copy(q.m).setY(q.m.y + .8).clone(); O.patla(p, 1.1, { hasar: 50, r: 2.2 }); O.toz(p, 6, .7, 0x3a3632); O.sars(p, .8); O.ates(p.setY(p.y - .6), { k: .9, r: .45, duman: 1.4 }); } } };
  return { olay: {}, adim: [
    { t: 'isle', ad: 'Tünellere yakıt varili yuvarla', duyur: 'Sekilerin altındaki tünellerden çıkıp duruyorlar: ağızlarına yakıt varili yuvarla, geri çekil', yazi: 'Varili yuvarla', tut: 1.5, nokta: T.map(q => ({ p: q.p, r: 2.5, dy: .9, yap: hemen => { O.kaldir(O.col, q.e); if (hemen) { q.t = 9; q.v.visible = false; O.ates(A.copy(q.m).setY(q.m.y + .2).clone(), { k: .9, r: .45, duman: 1.4 }); } else { q.t = 0; msg('Geri çekil!', 1.4); } } })) },
  ] };
}

/* ---------- 2. Yıkık pagodalar: tuzak telleri, mermer kitabeler, Gurkalara kadar tutunma ---------- */
function pagoda(O) {
  O.agda = true; const { W } = O, D = 168; let dT = 1;
  const N = [[46, 1.5], [82, -2.5], [118.6, -3]].map(([s, l]) => { const p = O.yol(s, l), g = koy4(O, 6, p, O.aci(s)), q = { g, s, l, on: true, n: null }; q.n = { p: yolBos(O, s - 1.5, l), r: 2.2, dy: .5, yap: () => { q.on = false; g.visible = false; } }; return q; });
  /* 729 kitabeden birkaçı: sıra sıra mermer levhalar */
  const yer = []; for (const l of [-10.5, 10.5]) for (let s = 146; s <= 190; s += 5.5) { const p = O.yol(s, l), kir = (s * 7 | 0) % 5 == 0; yer.push([p.x, p.y - (kir ? .05 : .02), p.z, O.aci(s) + (l > 0 ? -.5 : .5), kir ? .14 : 0, kir ? .1 : 0]); O.engel(p, .5, .22, O.aci(s) + (l > 0 ? -.5 : .5), 0, 1.5); }
  const lev = dizi(O, 2, yer, { ad: 'gorev4', golge: true }); O.isikla(lev); for (const m of lev.children) O.kati(m);
  O.her = dt => { void dt; if (O.S.icerde || P.y - 1.7 > W.ground(camera.position.x, camera.position.z) + .55) return; const c = nerede(O); for (const q of N) if (q.on && Math.abs(c.s - q.s) < .32 && Math.abs(c.l - q.l) < 1.35) { q.on = false; q.g.visible = false; q.n.bitti = true; const p = O.yol(q.s, q.l + 1.2, .3); O.patla(p, 1); O.toz(p, 6, 1, TOZ); hurt(38); msg('Tuzak teline bastın! Ötekileri önce sök', 2.4); } };
  return { olay: {}, adim: [
    { t: 'isle', ad: 'Tuzak tellerini sök', duyur: 'Harabeye tuzak telleri germişler: üstünden geçme, kazıktaki pimi güvene al', yazi: 'Tuzağı sök', tut: 1.6, nokta: N.map(q => q.n) },
    { t: 'savun', ad: 'Gurkalar gelene kadar kitabelerin arasında tutun', duyur: 'Gurka taburu tepeden iniyor: mermer kitabelerin arasında dayan', sure: 28, r: 12, yer: O.yol(D, 0), kayit: kayit(O, 124), kare: (O, dt) => { if ((dT -= dt) < 0) { dT = 6; O.S.squad.dalga(D); } }, son: () => { const p = O.yol(D + 34, 0, 1); O.toz(p, 6, 1.4, TOZ); msg('Gurkalar yetişti. Kuthodaw pagodası önünüzde!', 3.2); } },
  ] };
}
/** Kuthodaw pagodası: karanlık mahzende kandiller, kurtarılan el yazmaları */
function kuthodaw(O) {
  const K = [[2, -2.8, 3.5], [-2.5, -2.8, 0], [3, -2.8, -4]].map(q => { const p = bos(O, ...q), g = koy4(O, 3, p, O.B.a, [.24, .24, .6]), al = A.set(0, .7, .145).applyMatrix4(g.matrixWorld).clone(); return { p, al, l: O.lamba(al.clone(), { c: 0xffa648, boy: 1.6, on: false }), f: O.ates(al, { k: .16, r: .02, duman: .25, on: false, hiz: .7 }) }; });
  const Y = [[4, .1, 1], [-3, 3.4, 4]].map(q => bos(O, ...q)), y = Y.map((p, i) => { const s = O.kutu('tas', [[.8, .62, .5, 0, 0, 0, 0, 0xb8bca4], [.9, .08, .6, 0, .62, 0, 0, 0xc8ccb4]]), r = O.B.a + [.4, -.7][i]; O.koy(s, p, r); O.isikla(s); O.kati(s, null, 'rock'); O.engel(p, .42, .28, r, 0, .7); return koy4(O, 7, A.copy(p).setY(p.y + .7).clone(), r); });
  return { olay: {}, adim: [
    { t: 'isle', ad: 'Mahzendeki kandilleri yak', duyur: 'Mahzen loş, köşeler görünmüyor: üç yağ kandilini yak', yazi: 'Kandili yak', tut: 1.2, nokta: K.map(q => ({ p: q.p, r: 2.3, dy: 1, yap: () => { q.l.on = q.f.on = true; } })) },
    { t: 'isle', ad: 'Palmiye yaprağı el yazmalarını kurtar', duyur: 'Çatışma pagodayı yakabilir: iki el yazmasını güvene al', yazi: 'El yazmasını al', tut: 1.4, nokta: Y.map((p, i) => ({ p, r: 2.3, dy: 1.1, yap: () => { y[i].visible = false; } })) },
  ] };
}

/* ---------- 3. Kale suru: üç atış, bir gedik ---------- */
export const SUR = 206;
function sur(O) {
  O.agda = true; const { W } = O, a = O.aci(SUR), yer = O.yol(SUR, 0); yer.y = W.base(SUR) - .06; const kr = O.yikim('suryik', yer, a), dv = new THREE.BoxGeometry(18, 7.6, 1.6).translate(0, 3.8, 0), VUR = [[.2, 4], [.2, 5.6], [-.4, 2.6]]; O.kendi.push(dv); const vk = O.kati(kr.g, dv, 'rock'), en = O.engel(yer, 9, 1.4, a, 0, 7); O.sinir = null;
  const hen = suYol(O, 183.2, 196.8, -15, 15, { renk: 0x1c2618 }); hen.git(-.34); hen.m.visible = true;
  const OB = [[168, -4.6], [172, 4.4]].map(([s, l]) => { const p = O.yol(s, l), hd = O.yol(SUR, 0), r = Math.atan2(hd.x - p.x, hd.z - p.z), g = O.model('toplar', { dilim: 1 }); O.koy(g, p, r); O.isikla(g); O.kati(g.children[0]); O.engel(p, 1.15, 1, r, 0, 1.7); O.engel(new V3(p.x - Math.sin(r) * 2.4, p.y, p.z - Math.cos(r) * 2.4), .5, 1.5, r, 0, .8); const b = A.set(l > 0 ? -1.7 : 1.7, 0, -1.1).applyMatrix4(g.matrixWorld), q = W.path.project(b.x, b.z, s, {}); return { g, p, r, n: yolBos(O, q.s, q.l), t: 9 }; });
  O.her = dt => { for (const q of OB) if (q.t < 1.2) { q.t += dt; const k = q.t < .08 ? q.t / .08 : Math.exp(-(q.t - .08) * 4) * (q.t < 1.15 ? 1 : 0); O.koy(q.g, C.set(q.p.x - Math.sin(q.r) * .28 * k, q.p.y, q.p.z - Math.cos(q.r) * .28 * k), q.r, -.02 * k); } };
  const at = (i, ob) => { const son = i == 2, sure = son ? 5.2 : 4.1, B = i * 4; return { sure, bas: hemen => { if (hemen) return; const q = OB[ob], n = A.set(0, 2.25, 3.3).applyMatrix4(q.g.matrixWorld).clone(), h = C.set(VUR[i][0], VUR[i][1], .9).applyMatrix4(kr.g.matrixWorld).clone(); q.t = 0; topAt(O, n, h, son ? 2.8 : 2.2, { hasar: 200, r: 6 }); for (let k = 0; k < 14; k++) particle(n, { color: 0xb8b0a0, size: 1.4, grow: 3, life: rand(.7, 1.6), a: .4, vx: Math.sin(q.r) * rand(3, 9) + rand(-2, 2), vy: rand(0, 2), vz: Math.cos(q.r) * rand(3, 9) + rand(-2, 2), drag: 2 }); O.sars(n, 1); O.toz(h, 22, 2, TUGLA); O.sars(h, 1.3); sfx.carpma(h); O.kopuk?.(h, 0); },
    an: [[.5, () => sfx.cokme(yer)], [1.3, () => { O.toz(O.yol(SUR - 4, 0, .5), 16, 2, TUGLA); if (son) { O.kaldir(O.sol, vk); O.kaldir(O.col, en); msg('Sur yıkılıyor!', 2.4); } }], ...(son ? [[2.6, () => { sfx.cokme(yer); O.toz(O.yol(SUR - 5, 0, .4), 20, 2.4, TUGLA); O.sars(yer, 1.2); }]] : [])], kare: t => kr.oyna(Math.min(B + t, son ? 99 : B + 3.95)), son: hemen => { kr.oyna(son ? 99 : B + 3.95); if (!son) return; if (hemen) { O.kaldir(O.sol, vk); O.kaldir(O.col, en); } O.enkaz(kr, a); O.yolAgi(); shadowDirty(); if (!hemen) msg('Gedik açıldı! Hendeği geç, içeri gir', 3.2); } }; };
  const ates = (ob, ad, duyur, s) => ({ t: 'isle', ad, duyur, yazi: 'Obüsü ateşle', tut: 1.7, ses: p => sfx.kur(p), kayit: kayit(O, s), nokta: [{ p: OB[ob].n, r: 2.6, dy: 1.3 }] }), bek = (olay, ad) => ({ t: 'bekle', ad, olay, yer: O.yol(SUR, 0, 4), dy: 3, bas: O => O.baslat(olay) });
  return { olay: { atis1: at(0, 0), atis2: at(1, 1), atis3: at(2, 0) }, adim: [
    ates(0, 'Soldaki obüsle surun ortasına ateş et', '6,9 metrelik tuğla sur: 5,5 inçlik obüsleri doğrudan üstüne çevirdik. Ateş!', 154), bek('atis1', 'Birinci atış'),
    ates(1, 'Sağdaki obüsle aynı yere ateş et', 'Mazgallar uçtu, duvar duruyor. Öteki obüse geç', 160), bek('atis2', 'İkinci atış'),
    ates(0, 'Son atış: gediği aç', 'Üst yarısı çöktü. Bir atış daha!', 160), bek('atis3', 'Sur yıkılıyor'),
    { t: 'git', ad: 'Hendeği geç, gedikten gir', duyur: 'Tuğla yığınının üstünden içeri!', s: SUR + 8, yer: O.yol(SUR + 9, 0), kayit: kayit(O, 176) },
  ] };
}
/** Sur kapısı kulesi: hücreler açılır, beyaz bayrak çekilir */
function kule(O) {
  const a = O.B.a, H = [[-.2, -2.8], [5.6, -2.8]].map(([x, y], i) => { const z = -6.2, g = new THREE.Group(); O.g.add(g); O.koy(g, O.ic(x - .55, y, z + .14), a); O.kutu('sac', [...Array.from({ length: 7 }, (_, k) => [.035, 2, .035, .08 + k * .16, 0, 0, 0, 0x6a625a]), [1.12, .06, .05, .55, .1, 0, 0, 0x6a625a], [1.12, .06, .05, .55, 1.05, 0, 0, 0x6a625a], [1.12, .06, .05, .55, 1.95, 0, 0, 0x6a625a]], { ust: g }); O.isikla(g); const k = O.kutu('tahta', [[.14, 2.2, .3, -.66, 0, 0, 0, 0x7a664c], [.14, 2.2, .3, .66, 0, 0, 0, 0x7a664c], [1.46, .16, .3, 0, 2.1, 0, 0, 0x7a664c]]), d = O.kutu('duz', [[1.2, 2.1, .04, 0, 0, -.08, 0, 0x070605]]); d.children.forEach(m => { m.material = KARA; }); for (const q of [k, d]) { O.koy(q, O.ic(x, y, z), a); O.isikla(q); } return { g, x, y, z, t: -1, p: bos(O, x, y + .02, z + 1.5), l: O.lamba(O.ic(x, y + 1.2, z + .1), { c: 0xffb060, boy: .8, on: false }), i }; }), kap = q => { O.koy(q.g, O.ic(q.x - .55, q.y, q.z + .14), a - 1.9 * yum(q.t / 1.1)); };
  const bp = bos(O, 0, 7.5, 5.2), bd = O.ic(0, 8.36, 6.72), dir = O.kutu('tahta', [[.09, 4.4, .09, 0, 0, 0, 0, 0x8a7656], [.5, .1, .5, 0, 0, 0, 0, 0x6a5a44]]); O.koy(dir, bd, a); O.isikla(dir); O.kati(dir, null, 'wood'); const bz = new THREE.PlaneGeometry(1.9, 1.2, 14, 6).translate(.98, 0, 0); O.kendi.push(bz); const B0 = bz.attributes.position.array.slice(), bay = new THREE.Mesh(bz, new THREE.MeshStandardMaterial({ color: 0xe9e6dc, roughness: 1, side: THREE.DoubleSide })); O.kendi.push(bay.material); O.g.add(bay); let yk = 0, uy = 0, cek = 0; const bk = () => { O.koy(bay, C.set(bd.x, bd.y + .7 + 2.95 * yk, bd.z), a + .25); bay.visible = yk > .02; }; bk();
  O.her = dt => { for (const q of H) if (q.t >= 0 && q.t < 1.2) { q.t += dt; kap(q); } if (cek && yk < 1) { yk = Math.min(1, yk + dt / 1.6); bk(); } if (bay.visible && O.S.icerde) { uy += dt; const bg = bay.geometry, V = bg.attributes.position; for (let i = 0; i < V.count; i++) { const x = B0[i * 3]; V.setZ(i, Math.sin(x * 3.2 - uy * 5 + B0[i * 3 + 1]) * .12 * x); V.setY(i, B0[i * 3 + 1] - x * x * .05 + Math.sin(x * 2 - uy * 4) * .03 * x); } V.needsUpdate = true; bg.computeVertexNormals(); } };
  return { olay: {}, adim: [
    { t: 'isle', ad: 'Mahzendeki hücreleri aç', duyur: 'Mahzende kaleye kapatılmış siviller var: iki hücrenin sürgüsünü kır', yazi: 'Sürgüyü kır', tut: 1.7, ses: p => sfx.kur(p), nokta: H.map(q => ({ p: q.p, r: 2.4, dy: 1.1, yap: hemen => { q.t = hemen ? 1.1 : 0; if (hemen) kap(q); q.l.on = true; } })) },
    { t: 'isle', ad: 'Kulenin tepesine beyaz bayrak çek', duyur: 'Kale düştü: tepeye çık, uçaklar bombalamadan beyaz bayrağı çek', yazi: 'Bayrağı çek', tut: 2.4, nokta: [{ p: bp, r: 2.5, dy: 1.4, kare: q => { if (!cek) { yk = Math.max(yk, q * .5); bk(); } }, yap: hemen => { cek = 1; if (hemen) { yk = 1; bk(); } else msg('Beyaz bayrak göründü: 20 Mart, Mandalay kurtuldu!', 3.6); } }] },
  ] };
}

export const dis = [patika, pagoda, sur], ic = [merdiven, kuthodaw, kule];
