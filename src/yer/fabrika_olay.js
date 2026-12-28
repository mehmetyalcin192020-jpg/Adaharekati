/* Kızıl Ekim'in canlı olayları ve görevleri. Tarihte olanlar: Volga'dan kayıklarla gelen cephane, sürekli kopan telefon hatları, keskin nişancılar ve kukla miğfer hilesi,
   4 numaralı holdeki Martin ocaklarının hiç düşmeyen köşesi, kasımda istihkâmcıların patlayıcıyla açmaya çalıştığı yollar, hol hol geri alış.
   Kurgu olanlar: devrilen baca, petrol tuzağı (yanan petrol deposu Stalingrad'da başka yerde yaşandı), salonun yerleşimi ve siper olarak yürütülen vinç */
import * as THREE from 'three';
import { P } from '../state.js';
import { camera, shadowDirty } from '../scene.js';
import { sfx } from '../audio.js';
import { msg, hurt } from '../game.js';
import { particle } from '../effects.js';
import { rand, clamp } from '../utils.js';
import { yum, kayit, yuz, bos, yolBos, esya, koy3, nesne3, kablo, golet, sarsinti, yolArac, topAt } from './ortak_olay.js';

const V3 = THREE.Vector3, PI = Math.PI, A = new V3(), C = new V3();
/** oyuncunun yol üstündeki yeri */
const nerede = O => O.W.path.project(camera.position.x, camera.position.z, O.S.s, {});
/** havan mermisi: tepeden düşer */
const havan = (O, p, k = 1.2, o = {}) => { O.iz(A.set(p.x + 6, p.y + 60, p.z + 9).clone(), p, 0xffc890, 260); O.patla(p, k, o); };

/* ---------- 1. Fabrika kapısı: cephane, devrilen baca, kopan telefon hattı ---------- */
function kapi(O) {
  O.agda = true; const { W } = O, S0 = 147, L0 = -13.4, bas = O.yol(S0, L0, 0), ry = O.aci(S0) + .92, bc = O.yikim('bacayik', bas, ry), BE = O.engel(bas, 1.7, 1.7, ry, 0, 21), T0 = 1.3; bas.y = W.h(S0, L0); O.sinir = 121;
  const sn = [[18, 6], [45, -6.4], [74, 6.6]].map(([s, l]) => { const p = yolBos(O, s, l), g = koy3(O, 7, p, O.aci(s) + rand(-.4, .4), [.46, .28, .4]); return { p, g }; });
  /* telefon hattı: yolun sağ kenarında; bacanın parçaları iki yerden koparır */
  const hat = (s0, s1) => { const L = []; for (let s = s0; s <= s1; s += 3) L.push(O.yol(s, 8.4 + .35 * Math.sin(s * .9), .05)); return kablo(O, L, .018); }; hat(100, 121); hat(127, 157); hat(163, 196); const kop = [[121, 127], [157, 163]].map(([p, q]) => { const m = hat(p, q); m.visible = true; return { m, p: yolBos(O, (p + q) / 2, 7.4) }; }), mk = koy3(O, 4, O.yol(119, 9.2), O.aci(119) + 1.2);
  return {
    olay: { baca: { sure: bc.sure + T0 + .4, an: [[.2, () => { const p = A.copy(bas).setY(bas.y + 1.6).clone(); O.iz(O.yol(S0 + 60, 0, 30), p, 0xffc890, 300); O.patla(p, 2.2, { hasar: 150, r: 5 }); sfx.carpma(p); O.toz(p, 22, 2, 0xa8785c); O.sars(p, 1.2); msg('Baca vuruldu, devriliyor: geri dur!', 3.2); }], [1.5, () => sfx.inilti(bas, 3, .8)], [T0 + 3.1, () => { const d = [Math.sin(ry), Math.cos(ry)]; for (const k of [4, 9, 14, 19]) { const p = new V3(bas.x + d[0] * k, bas.y + .5, bas.z + d[1] * k); O.toz(p, 18, 2.2, 0x9a7260); if (k == 14) { sfx.carpma(p); sfx.cokme(p); O.sars(p, 1.8); } } for (const q of kop) q.m.visible = false; const c = nerede(O); if (!O.S.icerde && c.s > 124 && c.s < 152 && c.l < 5) hurt(200); }], [T0 + 4.6, () => msg('Enkaz yolun solunu kapattı. Telefon hattı da koptu', 3.4)]],
      kare: t => bc.oyna(t - T0), son: () => { bc.oyna(99); for (const q of kop) q.m.visible = !!q.ok; O.kaldir(O.col, BE); O.enkaz(bc, ry); O.sinir = null; O.yolAgi(); shadowDirty(); } } },
    adim: [
      { t: 'isle', ad: 'Volga’dan gelen cephaneyi topla', duyur: 'Kayıklar gece üç sandık bıraktı: cephaneyi topla', yazi: 'Sandığı al', tut: 1.3, nokta: sn.map(q => ({ p: q.p, r: 2.3, dy: .8, yap: hemen => { if (!hemen) { O.S.ikmal(); msg('Cephane alındı', 1.6); } } })) },
      { t: 'git', ad: 'Fabrika bacasına doğru ilerle', s: 108, yer: O.yol(112, 2), kayit: kayit(O, 76, 2) },
      { t: 'bekle', ad: 'Baca devriliyor: geri dur', olay: 'baca', yer: O.yol(S0 - 10, 0, 3), dy: 3, bas: O => O.baslat('baca') },
      { t: 'isle', ad: 'Kopan telefon hattını onar', duyur: 'Alay komutanlığıyla hat koptu: sağ kenardaki iki kopuğu bağla', yazi: 'Kabloyu bağla', tut: 2, kayit: kayit(O, 112, 4), nokta: kop.map(q => ({ p: q.p, r: 2.3, dy: .5, yap: hemen => { q.ok = true; q.m.visible = true; if (!hemen) O.kivilcim(A.copy(q.p).setY(q.p.y + .1), 8, 2); } })) },
    ],
  };
}
/** Martin dökümhanesi: bodrumdaki hücum grubu ve köşedeki ocak */
function dokumhane(O) {
  const p = bos(O, 7.6, .1, -5), c = O.canta(p, O.B.a), kose = bos(O, -7, .1, -8), alt = [[9, -3, 4], [4, -3, -4], [-3, -3, 2], [-6, -3, -7]].map(q => O.ic(q[0], q[1] + .5, q[2])), sar = sarsinti(O, 3, 4); let dT = 2; c.g.rotation.x = -.1;
  return { olay: { bodrum: { sure: 4.6, bas: hemen => { if (!hemen) { sfx.pin?.(); msg('Fitil yandı: uzaklaş!', 2); } }, an: [[2.6, () => { c.kalk(); O.patla(A.copy(p).setY(p.y - 1.4).clone(), 1.8, { hasar: 160, r: 4 }); O.toz(p, 20, 1.6, 0x8a8278); O.sars(p, 1.5); }], ...alt.map((q, i) => [2.8 + i * .28, () => { O.patla(q, 1.1, { hasar: 420, r: 6.5 }); sfx.cokme(q); }])], son: hemen => { c.kalk(); if (!hemen) msg('Bodrumdaki hücum grubu dağıldı', 2.8); } } },
    adim: [
      { t: 'isle', ad: 'Bodrum merdivenine demet bomba bırak', duyur: 'Almanlar bodrumdan sızıyor: merdiven boşluğuna demet el bombası bırak', yazi: 'Bombayı bırak', tut: 1.6, nokta: [{ p, r: 2.3, dy: .7, yap: hemen => { if (!hemen) c.tak(); } }] },
      { t: 'bekle', ad: 'Uzaklaş!', olay: 'bodrum', yer: p, dy: 1, bas: O => O.baslat('bodrum') },
      { t: 'savun', ad: 'Köşedeki ocağı tut', duyur: 'Güneydoğu köşesindeki ocak düşmeyecek: yerini koru', sure: 18, r: 7, yer: kose, kayit: { x: kose.x, z: kose.z, y: kose.y, a: O.B.a }, kare: (O, dt) => { sar(dt); if ((dT -= dt) < 0) { dT = 6; const q = O.S.squad; q.dalga(q.ilerleme()); } }, son: () => msg('Ocaklar elimizde. Asma kattan çık', 3) },
    ] };
}

/* ---------- 2. Kömür siloları: keskin nişancı ve petrol tuzağı ---------- */
function silolar(O) {
  O.agda = true; const { W } = O, e = W.edges(39), yuva = O.yol(107.5, W.edges(107.5)[0] - 3.4, 11.4), D0 = 52, dp = yolBos(O, D0, 5.4); let av = true, nT = 4;
  /* kukla: sopanın ucundaki miğfer, kırık duvarın ardında */
  const kuk = new THREE.Group(); O.g.add(kuk); { const h = new THREE.LatheGeometry([[.001, .17], [.07, .162], [.115, .12], [.135, .05], [.15, -.005], [.158, -.012], [.15, -.014], [.128, .04], [.001, .15]].map(q => new THREE.Vector2(...q)), 24); O.kendi.push(h); const m = new THREE.Mesh(h, W.mat('duz', { tint: 0x3a4230, roughness: .7 })); m.position.y = 1.02; m.castShadow = true; kuk.add(m); O.kutu('tahta', [[.04, 1.1, .04, 0, 0, 0, 0, 0x9a8260]], { ust: kuk }); } const kp = O.yol(D0 + 1.5, 5.4); O.kutu('ftugla', [[3.4, 1.05, .5, 0, 0, 0, 0, 0xc8b8a8], [1.6, .3, .48, -.6, 1.05, 0, .03, 0xb8a898]], {}); const du = O.g.children.at(-1); O.koy(du, kp, O.aci(D0)); O.isikla(du); O.engel(kp, 1.7, .28, O.aci(D0), 0, 1.3); O.kati(du, null, 'rock'); const kk = y => O.koy(kuk, A.copy(kp).setY(kp.y + y).addScaledVector(C.set(Math.sin(O.aci(D0)), 0, Math.cos(O.aci(D0))), .5).clone(), O.aci(D0), 0, .06); kk(-.75);
  const vur = h => { O.iz(yuva, h, 0xffe0a0, 480); for (let i = 0; i < 4; i++) particle(yuva, { color: 0xffc060, hdr: 5, size: .7, grow: 3, life: .12, a: .9 }); sfx.boom(yuva); };
  /* petrol: vana açılınca yola yayılır, tank üstündeyken tutuşur */
  const G0 = golet(O, 163, 3.6, 17, 9.6, { puruz: .2, yansi: .14, opak: .95 }), VS = 146, vp = yolBos(O, VS, 11), vn = O.nesne(2, O.yol(VS, 12.6), yuz(O, VS, 1)); O.isikla(vn); O.engel(O.yol(VS, 12.6), .3, .8, O.aci(VS), 0, 1.2); O.kati(vn.children[0]);
  const tank = yolArac(O, 'panzer4', { s: 222 }), cy = tank.c.y1, T = 9.5, HS = 167; tank.git(222, 2); tank.g.visible = false; tank.c.y1 = -99; O.sinir = null; const yan = [[152, 6], [158, 0], [166, 8], [160, 9], [171, -1.5], [175, 5], [154, 1.5]].map(([s, l], i) => O.ates(O.yol(s, l, .1), { k: 1.5 + (i % 3) * .3, r: 2.1, duman: 2, on: false })); let bT = 0, yT = 0;
  O.her = dt => {
    if (O.S.icerde) return; const c = nerede(O);
    if (av && c.s > 34 && c.s < 104 && (nT -= dt) < 0) { nT = rand(3.4, 5); const ac = !P.low && Math.abs(c.l) < 9; vur(A.copy(camera.position).add(C.set(rand(-.6, .6), rand(-.4, .3), rand(-.6, .6))).clone()); if (ac) { hurt(13); msg('Keskin nişancı! Eğil, siper al', 1.8); } }
    if (O.yanar && (bT -= dt) < 0 && G0.ic(camera.position.x, camera.position.z) && P.y - 1.7 - W.floor(camera.position.x, camera.position.z) < .8) { bT = .45; hurt(16); msg('Alevlerin içindesin!', .8); }
    if (O.yanar && (yT -= dt) < 0) { yT = 3; sfx.su?.(O.yol(163, 3), 2.6, .5); }
  };
  return {
    olay: {
      kukla: { sure: 5.4, an: [[1.1, () => { const h = A.copy(kp).setY(kp.y + 1.55).clone(); vur(h); O.kivilcim(h, 16, 4); sfx.headshot?.(); }], [1.7, () => msg('Vurdu! Namlu alevi soldaki silonun tepesinde', 2.6)], [3.6, () => { havan(O, yuva, 2.2); O.toz(yuva, 20, 2); }], [4, () => { havan(O, A.copy(yuva).add(C.set(3, -2, 1)).clone(), 1.6); av = false; msg('Havan yuvayı susturdu', 2.4); }]], kare: t => { const v = yum((t - .3) / .6); kk(-.75 + .75 * v); if (t > 1.1) O.koy(kuk, kuk.position, O.aci(D0) + (t - 1.1) * 2 * (t < 1.7 ? 1 : 0), -1.35 * yum((t - 1.1) / .5), 0); }, son: () => { av = false; } },
      petrol: { sure: T + 4.5, bas: hemen => { tank.g.visible = true; if (!hemen) { sfx.su(vn.position, 3, 1.4); msg('Petrol yola yayılıyor. Tank geliyor: alevden uzak dur!', 3.4); } }, an: [[T, () => { const p = O.yol(HS, 2, .4); O.yanar = true; for (const q of yan) q.on = true; O.patla(p, 2.6, { hasar: 260, r: 9 }); sfx.carpma(p); O.sars(p, 1.6); msg('Petrol tutuştu, tank alevlerin içinde!', 3); }], [T + 1.3, () => { O.patla(O.yol(HS, 2, 2), 2, { hasar: 200, r: 6 }); O.patla(O.yol(HS - 8, 6, .4), 1.6); }], [T + 2.6, () => O.patla(O.yol(HS + 6, 5, .4), 1.6)]],
        kare: (t, dt) => { if (t < T + .3 || !dt) G0.git(yum(.08 + t / T)); const u = Math.min(1, t / T); tank.git(222 - (222 - HS) * u, 2, .25 * yum((t - T) / .8), t < T ? dt : 0); if (dt && t < T) tank.ez(); if (dt && t < T && Math.random() < dt * 20) O.kopuk(O.yol(VS + 4, 10, .2), 1, .3, .6); },
        son: () => { G0.git(1); O.yanar = true; tank.g.visible = true; tank.c.y1 = cy; tank.git(HS, 2, .25); for (const q of yan) q.on = true; O.ates(new V3(0, 1.9, -1), { ust: tank.g, k: 1.8, r: 1, duman: 2.8 }); O.agEk = []; for (const s of [151, 157, 163, 169, 175]) for (const l of [-1.4, 3, 8]) { const p = O.yol(s, l); O.agEk.push({ x: p.x, z: p.z, r: 2.4, hx: 2.6, hz: 3, c: Math.cos(O.aci(s)), n: Math.sin(O.aci(s)), y0: p.y, y1: p.y + 2, tall: 2 }); } O.yolAgi(); shadowDirty(); } },
    },
    adim: [
      { t: 'isle', ad: 'Kukla miğferi duvarın üstünden göster', duyur: 'Siloların tepesinde bir keskin nişancı var. Eğilerek ilerle, kırık duvarda kukla miğferi kaldır', yazi: 'Miğferi kaldır', tut: 1.6, nokta: [{ p: dp, r: 2.4, dy: 1.5 }] },
      { t: 'bekle', ad: 'Nişancı yerini belli edecek', olay: 'kukla', yer: yuva, dy: 1, kayit: kayit(O, 46, 5), bas: O => O.baslat('kukla') },
      { t: 'isle', ad: 'Petrol deposunun vanasını aç', duyur: 'Bir tank yaklaşıyor. Sağdaki deponun vanasını aç, petrol yola aksın', yazi: 'Vanayı çevir', tut: 2.4, kayit: kayit(O, 108, 0), ses: p => { sfx.kur(p); sfx.inilti(p, 1.4, .4); }, nokta: [{ p: vp, r: 2.4, dy: 1.3 }] },
      { t: 'bekle', ad: 'Tank petrolün içine giriyor: geri çekil', olay: 'petrol', yer: O.yol(HS - 6, 2, 1), dy: 2.4, kayit: kayit(O, 138, 4), bas: O => O.baslat('petrol') },
      { t: 'git', ad: 'Alevlerin solundan geç', duyur: 'Yolun ortası yanıyor: sol kenardan geç', s: 184, yer: O.yol(186, -9), kayit: kayit(O, 136, -6) },
    ],
  };
}
/** Vinç yolu holü: istihkâmcıların bıraktığı patlayıcılar */
function hol(O) {
  const N = [[-5, .1, 5], [4, -3, -7], [6, .1, -10]].map(q => bos(O, ...q)), c = N.map((p, i) => { const q = O.canta(A.copy(p).add(C.set(.3, 0, 0)).clone(), O.B.a + i); q.tak(); return q; }); let tT = 0;
  O.her = dt => { if (!O.S.icerde) return; if ((tT -= dt) < 0) { tT = 1; const q = c.filter(q => q.l.on).sort((a, b) => a.g.position.distanceTo(camera.position) - b.g.position.distanceTo(camera.position))[0]; if (q && q.g.position.distanceTo(camera.position) < 14) sfx.tik(false); } };
  return { olay: {}, adim: [{ t: 'isle', ad: 'Patlayıcıların fitilini sök', duyur: 'Alman istihkâmcılar holü uçurmaya hazırlanıyor: üç patlayıcıyı etkisiz hâle getir', yazi: 'Fitili sök', tut: 1.9, nokta: N.map((p, i) => ({ p, r: 2.2, dy: .7, yap: hemen => { c[i].l.on = false; if (!hemen) O.kivilcim(A.copy(p).setY(p.y + .5), 8, 2); } })) }] };
}

/* ---------- 3. Haddehane salonu: yürüyen vinç, çöken çatı, Volga rayları ---------- */
function salon(O) {
  const { W } = O, S0 = 122, a = O.aci(S0), yer = O.yol(S0, 0), sl = O.yikim('salonyik', yer, a, { oluklu: 0x8c8882 }), Z1 = 11, T = 7.5, LS = 106, kol = O.nesne(3, O.yol(LS, -7.9), yuz(O, LS, -1)), kp = yolBos(O, LS, -6.6), Tk = 4.2, yan = O.yol(196, 1); O.isikla(kol); O.engel(O.yol(LS, -7.9), .4, .4, a, 0, 1.4); O.kati(kol.children[0]);
  /* asılı kalıp: vinçle birlikte yürüyen siper */
  const kg = new THREE.BoxGeometry(2.4, 2.1, 1.1).translate(-.5, 1.25, -4); O.kendi.push(kg); const ky = new THREE.Group(); O.g.add(ky); const kv = O.kati(ky, kg), ke = O.engel(yer, 1.25, .6, a, .1, 2.4), it = z => { sl.it(11, 0, 0, z); O.koy(ky, A.set(yer.x + Math.sin(a) * z, yer.y, yer.z + Math.cos(a) * z), a); O.tasi(kv); const p = O.yol(S0 + 4 - z, -.5); ke.x = p.x; ke.z = p.z; };
  /* ocakların arkasındaki geçidin demir kapağı: düşen vinç kirişi devirir */
  const kap = new THREE.Group(); O.g.add(kap); O.kutu('sac', [[2.76, 3.3, .1, 0, 0, 0, 0, 0x8a7a6c], [2.7, .14, .16, 0, .5, .02, 0, 0x6a5c50], [2.7, .14, .16, 0, 1.7, .02, 0, 0x6a5c50], [2.7, .14, .16, 0, 2.9, .02, 0, 0x6a5c50], [.12, 3.2, .16, -1.3, 0, .02, 0, 0x6a5c50], [.12, 3.2, .16, 1.3, 0, .02, 0, 0x6a5c50]], { ust: kap }); const GS = 109.4, gp = O.yol(GS, 7.72), gc = O.engel(gp, 1.4, .2, a, 0, 3.3), dk = r => O.koy(kap, A.copy(gp).setY(gp.y + .04 * r).clone(), a, PI / 2 * .97 * r, 0); dk(0); O.isikla(kap); const gk = O.kati(kap.children[0]); O.agda = true; it(Z1); let sT = 0, dT = 2, hT = 2;
  const vurus = [[.5, 3, -3], [1.8, -4, 4], [3.1, 1, -1]];
  return {
    olay: {
      vinc: { sure: T + .3, bas: hemen => { if (!hemen) { sfx.inilti(O.yol(S0 - 8, 0, 6), 3, 1); msg('Vinç yürüyor: kalıbın arkasında ilerle', 3); } }, kare: (t, dt) => { it(Z1 * (1 - yum(t / T))); if (dt && (hT -= dt) < 0) { hT = .9; sfx.makine(O.yol(S0 + 4 - Z1 * (1 - t / T), 0, 5), .7); O.kivilcim(O.yol(S0 + 4 - Z1 * (1 - t / T), -8.6, 5.5), 6, 3); } } },
      cati: { sure: sl.sure + Tk + .5, an: [[.1, () => msg('Top ateşi! Çatı çöküyor: girişe geri çekil!', 3.4)], ...vurus.map(([t, x, z]) => [t, () => { const h = O.yol(S0 - z, x, 8.4); O.iz(O.yol(S0 + 50, 20, 60), h, 0xffc890, 300); O.patla(h, 1.7); O.toz(h, 14, 1.8); O.kivilcim(h, 40, 10); sfx.inilti(h, 1.6, 1.2); O.sars(h, 1.2); }]), [Tk + .5, () => sfx.inilti(O.yol(S0, 0, 6), 3, 1.8)], [Tk + 1.9, () => { const p = O.yol(S0, -1); sfx.carpma(p); sfx.cokme(p); O.sars(p, 1.9); for (const s of [-8, -3, 3, 8]) { O.toz(O.yol(S0 + s, -2, .5), 18, 2.2, 0x9a9286); O.kivilcim(O.yol(S0 + s, 1, 1), 24, 9); } const c = nerede(O); if (!O.S.icerde && c.s > S0 - 11 && c.s < S0 + 11) hurt(200); }], [Tk + 2.6, () => { sfx.carpma(gp); O.toz(gp, 8, 1); }], [Tk + 4.2, () => msg('Orta yol kapandı. Ocakların arkasındaki geçit açıldı', 3.4)]],
        kare: (t, dt) => { const u = t - Tk; if (u > 0) sl.oyna(u); dk(yum((u - 2) / .6)); if (dt && u > 0 && u < 5 && (sT -= dt) < 0) { sT = .06; O.toz(O.yol(S0 + rand(-10, 10), rand(-8, 4), rand(0, 3)), 1, 2, 0x9a9286); } },
        son: hemen => { it(0); sl.oyna(99); dk(1); O.kaldir(O.sol, kv); O.kaldir(O.col, ke); O.kaldir(O.col, gc); O.tasi(gk); O.enkaz(sl, a); O.yolAgi(); O.ates(O.yol(S0 - 4, -3, 1), { k: 1.2, r: 1.2, duman: 1.8 }); O.ates(O.yol(S0 + 6, 0, .8), { k: 1, r: 1 }); shadowDirty(); } },
    },
    adim: [
      { t: 'git', ad: 'Haddehane salonuna ulaş', s: 98, yer: O.yol(103, -1), duyur: 'Boru avlusunu geç, haddehane salonuna gir' },
      { t: 'isle', ad: 'Tavan vincini çalıştır', duyur: 'Salonun sonunda makineli tüfek var: vinçteki kalıbı kendine siper yap', yazi: 'Kolu indir', tut: 1.8, kayit: kayit(O, 97, -1), nokta: [{ p: kp, r: 2.4, dy: 1.4 }] },
      { t: 'bekle', ad: 'Kalıbın arkasında ilerle', olay: 'vinc', yer: O.yol(S0 + 2, -.5, 2.4), dy: 1, bas: O => O.baslat('vinc') },
      { t: 'bekle', ad: 'Çatı çöküyor: geri çekil', olay: 'cati', yer: O.yol(S0, 0, 5), dy: 1, bas: O => O.baslat('cati') },
      { t: 'git', ad: 'Ocakların arkasındaki geçitten geç', s: S0 + 12.5, yer: O.yol(S0 + 15, 6.5), kayit: kayit(O, 105, 2) },
      { t: 'savun', ad: 'Volga raylarını tut', duyur: 'Raylar Volga’ya bağlanıyor: takviye gelene kadar tut', sure: 20, r: 12, yer: yan, kayit: kayit(O, 158, 1), kare: (O, dt) => { if ((dT -= dt) < 0) { dT = 6; const q = O.S.squad; q.dalga(q.ilerleme()); } }, son: () => msg('39. Muhafız Tümeni raylara ulaştı!', 3) },
    ],
  };
}
/** Fabrika bürosu: plan dolabı ve dam */
function buro(O) {
  const p = bos(O, 3, 3.5, 4), h = esya(O, 3, p, { ry: O.B.a + .2 }), t = bos(O, 0, 6.8, -3), f = new V3(), l = O.lamba(f, { c: 0x60ff70, boy: 2.6, on: false }), y0 = t.y + 1.8;
  return { olay: { fisek: { sure: 7, an: [[.05, () => { sfx.nade?.(t); sfx.boom(t); }]], kare: t0 => { l.on = t0 > .1 && t0 < 6.6; f.set(t.x + t0 * 1.6, y0 + 34 * (1 - Math.exp(-t0 * 1.4)) - Math.max(0, t0 - 2.5) * 1.8, t.z - t0 * 1.2); for (let i = 0; i < 2 && l.on; i++) particle(f, { color: 0x70ff80, hdr: 3, size: .3, grow: .8, life: .8, a: .5, vy: -rand(0, 2) }); }, son: hemen => { l.on = false; if (!hemen) msg('Yeşil fişek: fabrika geri alındı', 3); } } },
    adim: [
      { t: 'isle', ad: 'Fabrikanın tünel planını al', duyur: 'Büroda holleri bağlayan geçitlerin planı var: bul', yazi: 'Planı al', tut: 1.4, nokta: [{ p, r: 2.3, dy: .9, yap: () => h.al() }] },
      { t: 'isle', ad: 'Damdan yeşil fişek at', duyur: 'Dama çık ve fabrikanın alındığını yeşil fişekle bildir', yazi: 'Fişeği ateşle', tut: 1.4, ses: q => sfx.pin?.(q), nokta: [{ p: t, r: 2.8, dy: 1.4 }] },
      { t: 'bekle', ad: 'İşaret verildi', olay: 'fisek', yer: t, dy: 3, bas: O => O.baslat('fisek') },
    ] };
}

export const dis = [kapi, silolar, salon], ic = [dokumhane, hol, buro];
