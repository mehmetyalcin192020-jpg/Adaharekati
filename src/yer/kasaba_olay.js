/* Arnhem'in canlı olayları ve görevleri. Tarihte olanlar: çalışmayan telsizler, elle bırakılan tanksavar mayınları, paraşütle atılan ve çoğu Almanların eline geçen ikmal,
   köprübaşındaki evlerin tank toplarıyla tek tek yıkılması, 20 Eylül'de yaralılar için yapılan iki saatlik ateşkes.
   Kurgu olanlar: kanal ve kanal köprüsü, köprüdeki patlayıcı kabloları, evdeki telefon santrali, evlerin ve okulun yerleşimi */
import * as THREE from 'three';
import { P } from '../state.js';
import { camera, shadowDirty } from '../scene.js';
import { sfx } from '../audio.js';
import { msg, hurt } from '../game.js';
import { rand, clamp } from '../utils.js';
import { yum, kayit, bos, yolBos, nesne2, yolArac, topAt } from './ortak_olay.js';

const V3 = THREE.Vector3, PI = Math.PI, A = new V3(), C = new V3();

/* ---------- 1. Utrecht yolu: susan telsiz, mayın, Panzer ---------- */
function utrecht(O) {
  const { W } = O, tp = yolBos(O, 34, -6), _ = O.agda = true, ra = O.aci(34) + .5, tel = O.nesne(4, tp, ra); O.isikla(tel); O.engel(tp, .4, .5, ra, 0, .9); O.kati(tel.children[0]);
  const MS = 98, may = [-2.4, 0, 2.4].map(l => { const p = O.yol(MS, l), g = nesne2(O, 2); O.koy(g, p, O.aci(MS) + rand(-.3, .3)); g.visible = false; return { g, p }; }), tank = yolArac(O, 'panzer4', { s: 200 }), T0 = 192, T = 11.5; tank.git(T0, 0); tank.g.visible = false; const cy = tank.c.y1; tank.c.y1 = -99; let atT = 2.4;
  const yer = t => T0 - (T0 - MS - 2.6) * Math.min(1, t / T), namlu = (s, l) => O.yol(s - 4.4, l, 1.9);
  O.sinir = null;
  return {
    olay: { panzer: { sure: T + 3.4, bas: () => { tank.g.visible = true; }, an: [[.3, () => msg('Panzer geliyor! Mayınların arkasına geçme, kenarda siper al', 3.4)], [T, () => { const p = O.yol(MS + 1, 0, .3); O.patla(p, 2.2, { hasar: 200, r: 6 }); sfx.carpma(p); O.sars(p, 1.4); O.kivilcim(p, 80, 13); O.toz(p, 24, 2); may.forEach(q => { q.g.visible = false; }); msg('Palet koptu: tank durdu!', 2.6); }], [T + 1.7, () => { const p = A.copy(tank.g.position).setY(tank.g.position.y + 1.8).clone(); O.patla(p, 1.6, { hasar: 200, r: 5 }); }]],
      kare: (t, dt) => { const k = yum((t - T) / 1.1), s = yer(t); tank.git(s, .9 * k, .34 * k, t < T ? dt : 0); if (!dt) return; if (t < T) { tank.ez(); if ((atT -= dt) < 0) { atT = rand(2.6, 3.6); const c = W.path.project(camera.position.x, camera.position.z, O.S.s, {}), h = O.yol(clamp(c.s + rand(-3, 6), 8, s - 12), clamp(c.l + (c.l > 0 ? 1 : -1) * rand(2.4, 5), -9, 9), .6); topAt(O, namlu(s, 0), h, 1); if (h.distanceTo(camera.position) < 3) hurt(12); } } },
      son: () => { tank.g.visible = true; tank.git(MS + 2.6, .9, .34); may.forEach(q => { q.g.visible = false; }); O.yolAgi(); O.ates(new V3(0, 1.9, -1.2), { ust: tank.g, k: 1.5, r: .9, duman: 2.6 }); shadowDirty(); } } },
    adim: [
      { t: 'isle', ad: 'Köprüyle telsiz bağlantısı kur', duyur: 'Tabur köprüde. Önce telsizi dene', yazi: 'Çağrı yap', tut: 2.6, ses: () => sfx.mors(), nokta: [{ p: tp, r: 2.4, dy: 1.1, yap: hemen => { if (!hemen) msg('Yalnızca cızırtı. Telsizler Arnhem’de çalışmıyor!', 3.2); } }] },
      { t: 'isle', ad: 'Yola tanksavar mayını bırak', duyur: 'Palet sesi geliyor: yola üç mayın bırak', yazi: 'Mayını bırak', tut: 1.3, kayit: kayit(O, 40), nokta: may.map(q => ({ p: q.p, r: 2.3, dy: .5, yap: () => { q.g.visible = true; } })) },
      { t: 'bekle', ad: 'Panzer mayınlara geliyor: yoldan çekil', olay: 'panzer', yer: tank.g.position, dy: 3, bas: O => { tank.c.y1 = cy; O.baslat('panzer'); } },
      { t: 'git', ad: 'Yanan tankın yanından geç', s: MS + 14, yer: O.yol(MS + 16, -3.4), kayit: kayit(O, 84, -3) },
    ],
  };
}
/** bitişik evler: direnişin telefon hattı */
function evler(O) {
  const p = bos(O, -3, 3, 5), g = O.nesne(1, p, O.B.a); O.isikla(g); O.engel(p, .45, .25, O.B.a, 0, 1.9); O.kati(g.children[0]); let dT = 1;
  return { olay: {}, adim: [
    { t: 'isle', ad: 'Telefon santralini dene', duyur: 'Telsiz sustu ama şehrin telefonu çalışıyor: üst kattaki santrali dene', yazi: 'Hattı bağla', tut: 2.6, ses: () => sfx.mors(), nokta: [{ p, r: 2.4, dy: 1.4 }] },
    { t: 'savun', ad: 'Hat bağlanana kadar odayı tut', sure: 16, r: 7, yer: p, kare: (O, dt) => { if ((dT -= dt) < 0) { dT = 6; const q = O.S.squad; q.dalga(q.ilerleme()); } }, son: () => msg('Direniş cevap verdi: köprünün kuzey ucu hâlâ bizde!', 3.6) },
  ] };
}

/* ---------- 2. Meydan ve kanal: paraşütle ikmal, köprüdeki kablolar ---------- */
function meydan(O) {
  const { W } = O, Y = [[34, 7], [84, -9], [104, 8]].map(([s, l]) => yolBos(O, s, l)), H = 46, kap = Y.map((p, i) => { const g = nesne2(O, 4, { golge: true }), c = nesne2(O, 8, { golge: true }), ry = O.aci(60) + [.5, 2.1, -.7][i]; for (const m of c.children) m.material = Object.assign(m.material, { side: THREE.DoubleSide }); g.visible = c.visible = false; return { g, c, p, ry, t0: i * 2.2, T: 11, x: rand(-9, 9), z: rand(-9, 9), i }; }), KS = 170, cn = [[KS - 9, -3.5], [KS + 8, 3.5]].map(([s, l]) => { const p = O.yol(s, l); p.y = W.floor(p.x, p.z); const q = O.canta(p, O.aci(s)); q.tak(); return { ...q, p }; });
  const kare = t => { for (const q of kap) { const u = clamp((t - q.t0) / q.T, 0, 1), w = Math.sin(t * 1.3 + q.i * 2) * .16 * (1 - u * .4), yer = u >= 1, k = 1 - u, d = clamp((t - q.t0 - q.T) / 3.4, 0, 1); if (t < q.t0) continue; q.g.visible = true; q.c.visible = true; const y = H * k; if (!yer) { O.koy(q.c, A.set(q.p.x + q.x * k, q.p.y + y + 2.2, q.p.z + q.z * k), q.ry, w, w * .7); O.koy(q.g, A.set(q.p.x + q.x * k - w * 1.6, q.p.y + y + .9, q.p.z + q.z * k + w), q.ry, -PI / 2 + w * .5); } else { O.koy(q.g, q.p, q.ry, 0, .06); /* kubbe söner, yana serilir */ const e = yum(d); O.koy(q.c, A.set(q.p.x + Math.sin(q.ry) * 4.4 * e, q.p.y + 2.2 * (1 - e) - .2 * e, q.p.z + Math.cos(q.ry) * 4.4 * e), q.ry, .8 * Math.sin(e * PI), .1 * Math.sin(e * PI)); q.c.scale.set(1 + .1 * e, 1 - .93 * e, 1 + .1 * e); q.c.updateMatrixWorld(true); } } };
  return {
    olay: { ikmal: { sure: 19, an: [[.2, () => { msg('İkmal uçakları! Kaplar meydana iniyor', 3.2); for (let i = 0; i < 6; i++) sfx.makine?.(O.yol(60 + i * 8, 0, 60), 1.4); }], ...kap.map(q => [q.t0 + q.T, () => { O.toz(q.p, 8, 1); sfx.fall?.(q.p, true); O.sars(q.p, .3); }])], kare, son: () => { kare(99); for (const q of kap) { O.engel(q.p, .3, 1, q.ry, 0, .55); O.kati(q.g.children[0]); } shadowDirty(); } } },
    adim: [
      { t: 'git', ad: 'Meydana ulaş', s: 14, yer: O.yol(18, 0), duyur: 'Meydanı geç, kanala ulaş' },
      { t: 'bekle', ad: 'İkmal kapları iniyor', olay: 'ikmal', yer: O.yol(62, 0, 8), dy: 2, bas: O => O.baslat('ikmal') },
      { t: 'isle', ad: 'İkmal kaplarını aç', duyur: 'Çoğu Almanların tarafına düştü: yakındaki üç kabı aç', yazi: 'Kabı aç', tut: 1.6, kayit: kayit(O, 20), nokta: kap.map(q => ({ p: q.p, r: 2.3, dy: 1, yap: hemen => { if (!hemen) { O.S.ikmal(); msg('Cephane ve sargı bezi alındı', 1.8); } } })) },
      { t: 'isle', ad: 'Köprüdeki patlayıcı kablolarını kes', duyur: 'Kanal köprüsü patlatılmak üzere hazırlanmış: iki fünyenin kablosunu kes', yazi: 'Kabloyu kes', tut: 1.8, kayit: kayit(O, 128), nokta: cn.map(q => ({ p: q.p, r: 2.2, dy: .7, yap: hemen => { q.l.on = false; if (!hemen) O.kivilcim(A.copy(q.p).setY(q.p.y + .5), 14, 3); } })) },
    ],
  };
}
/** kanal okulu: pencereler kapatılır, bina savunulur */
function okul(O) {
  const N = [[-6, 5], [5, 6], [6, -3]].map(([x, z]) => bos(O, x, 3.5, z)), br = N.map((p, i) => { const g = O.kutu('tahta', [[1.5, .75, .5, 0, 0, 0, .05, 0xb09a78], [1.2, .5, .5, .1, .75, 0, -.1, 0xa8906c], [1.9, .16, .06, 0, .5, .32, 0, 0xc0a880, 0, .14], [1.8, .16, .06, 0, .95, .32, 0, 0xb09a78, 0, -.1]]); O.koy(g, A.copy(p).clone(), O.B.a + [PI / 2, 0, PI / 2][i]); O.isikla(g); g.visible = false; return g; }), or = bos(O, 0, 3.5, 1); let dT = 1, sT = 3;
  return { olay: {}, adim: [
    { t: 'isle', ad: 'Üst kattaki sıraları barikat yap', duyur: 'Almanlar okula yükleniyor: üst katta üç barikat kur', yazi: 'Barikat kur', tut: 1.5, nokta: N.map((p, i) => ({ p, r: 2.3, dy: 1, yap: hemen => { br[i].visible = true; O.engel(p, .5, .5, O.B.a, 0, 1.2); if (!hemen) O.toz(p, 4, .5); } })) },
    { t: 'savun', ad: 'Okulu savun', duyur: 'Geliyorlar: takviye yetişene kadar dayan', sure: 28, r: 9.5, yer: or, kayit: { x: or.x, z: or.z, y: or.y, a: O.B.a }, kare: (O, dt) => { if ((dT -= dt) < 0) { dT = 6; const q = O.S.squad; q.dalga(q.ilerleme()); } if ((sT -= dt) < 0) { sT = rand(4, 7); const p = O.ic(rand(-12, 12), 4, rand(12, 18)); O.patla(p, .8); } }, son: () => msg('Saldırı kırıldı: rampaya çık!', 3) },
  ] };
}

/* ---------- 3. Köprü yaklaşımı: köprübaşındaki ev yıkılır, rampa savunulur ---------- */
function rampa(O) {
  const { W } = O, S0 = 134, a = O.aci(S0), e0 = W.edges(S0)[0], yer = O.yol(S0, e0 - 1.2), ev = O.yikim('evyik', yer, a + PI / 2), kab = new THREE.BoxGeometry(9, 8, 8).translate(0, 4, 0), en = O.engel(yer, 4.6, 4.1, a + PI / 2, 0, 8), tank = yolArac(O, 'panzer4', {}), TS = 184, at = [1.8, 5, 8.2], R = O.yol(196, 1), Tk = 8.2; O.kendi.push(kab); const vk = O.kati(ev.g, kab, 'rock'); tank.git(TS + 24, 1.5); O.sinir = S0 - 13; let dT = 2, dal = 0, sT = 0; const hed = O.yol(S0 + 2, e0 + .3, 3);
  const namlu = s => O.yol(s - 4.4, 1.5, 1.9);
  return {
    olay: { ev: { sure: Tk + ev.sure + .6, an: [[.1, () => msg('Panzer evi hedef aldı: yaklaşma!', 3)], ...at.map((t, i) => [t, () => { const h = A.copy(hed).add(C.set(rand(-1, 1), [2.4, .2, -1][i], rand(-1, 1))).clone(); topAt(O, namlu(tank.s), h, i < 2 ? 1.3 : 2.2, i < 2 ? {} : { hasar: 200, r: 6 }); O.toz(h, 16, 1.8, 0xa8785c); O.sars(h, 1); if (i == 2) { O.kaldir(O.sol, vk); O.kaldir(O.col, en); sfx.cokme(yer); } }]), [Tk + 1.8, () => { const p = O.yol(S0, e0 + 5); sfx.cokme(p); sfx.carpma(p); O.sars(p, 1.6); for (const s of [-4, 0, 4]) O.toz(O.yol(S0 + s, e0 + 4, .6), 16, 2.2, 0x9a7864); const c = W.path.project(camera.position.x, camera.position.z, O.S.s, {}); if (!O.S.icerde && Math.abs(c.s - S0) < 7 && c.l < 2) hurt(200); }]],
      kare: (t, dt) => { tank.git(TS + 24 * (1 - yum(t / 4)) + 0, 1.5, 0, t < 4 ? dt : 0); const u = t - Tk; if (u > 0) ev.oyna(u); if (dt && u > 0 && u < 5 && (sT -= dt) < 0) { sT = .05; O.toz(O.yol(S0 + rand(-6, 6), e0 + rand(-6, 7), rand(0, 3)), 1, 2.2, 0x9a7864); } },
      son: hemen => { if (hemen) { O.kaldir(O.sol, vk); O.kaldir(O.col, en); } tank.git(TS, 1.5); ev.oyna(99); O.enkaz(ev, a + PI / 2); O.sinir = TS - 12; O.yolAgi(); O.ates(O.yol(S0 - 2, e0 - 3, 1.2), { k: 1.6, r: 2, duman: 2.4 }); O.ates(O.yol(S0 + 3, e0 + 1, .8), { k: 1, r: 1.2 }); shadowDirty(); } },
    tanksavar: { sure: 3, an: [[.2, () => { const p = A.copy(tank.g.position).setY(tank.g.position.y + 1.4).clone(); topAt(O, O.yol(60, 0, 2), p, 2, { hasar: 200, r: 6 }); sfx.carpma(p); O.kivilcim(p, 80, 13); msg('6 librelik top tankı vurdu!', 2.8); }], [1.4, () => O.patla(A.copy(tank.g.position).setY(tank.g.position.y + 2).clone(), 1.5)]], son: () => { O.sinir = null; O.yolAgi(); O.ates(new V3(0, 2, -.6), { ust: tank.g, k: 1.6, r: .9, duman: 2.4 }); shadowDirty(); } } },
    adim: [
      { t: 'git', ad: 'Ara sokaktan bulvara çık', s: 104, yer: O.yol(108, 2), duyur: 'Köprübaşına ulaş: Frost’un taburu orada' },
      { t: 'bekle', ad: 'Ev yıkılıyor: geri dur', olay: 'ev', yer: O.yol(S0, e0, 3), dy: 3, kayit: kayit(O, 102), bas: O => O.baslat('ev') },
      { t: 'git', ad: 'Enkazın sağından dolan', duyur: 'Yol enkazla kapandı: sağdaki yan yoldan geç', s: S0 + 14, yer: O.yol(S0 + 16, 5), kayit: kayit(O, 112, 5) },
      { t: 'bekle', ad: 'Tanksavar ateşi', olay: 'tanksavar', yer: tank.g.position, dy: 3, bas: O => O.baslat('tanksavar') },
      { t: 'savun', ad: 'Köprü rampasını savun', duyur: 'Rampaya yerleş: Alman karşı saldırısı geliyor', sure: 36, r: 12, yer: R, kayit: kayit(O, 176, -3), kare: (O, dt) => { if ((dT -= dt) < 0) { dT = 5; O.S.squad.dalga(dal++ % 2 ? 222 : 160); } if (Math.random() < dt * .3) { const p = O.yol(196 + rand(-22, 22), (Math.random() < .5 ? -1 : 1) * rand(9, 15), .3); O.patla(p, 1); } }, son: () => msg('Rampa dayandı. Eve gir!', 3) },
    ],
  };
}
/** rampa evi: yaralılar için ateşkes */
function ateskes(O) {
  const p = bos(O, 1, 6.5, 5), g = nesne2(O, 5); O.koy(g, O.ic(1, 6.5, 7.05), O.B.a + PI); O.isikla(g); g.visible = false; let sar = 2, on = false;
  O.her = dt => { const q = O.S.squad; if (!O.S.icerde) return; if (on && q.baris && P.fire) { q.baris = false; on = false; msg('Ateş ettin: ateşkes bozuldu!', 3); } if (!on && !O.bitti('sus') && (sar -= dt) < 0) { sar = rand(3, 6); const h = O.ic(rand(-14, 14), rand(1, 7), rand(12, 20)); O.patla(h, 1); O.sars(h, .8); } };
  return { olay: { sus: { sure: 3.5, bas: () => { on = true; O.S.squad.baris = true; }, an: [[.3, () => msg('Silahlar sustu: yaralılar için ateşkes. Ateş etme!', 3.6)]] } },
    adim: [
      { t: 'isle', ad: 'Üst pencereye beyaz çarşaf as', duyur: 'Mahzen yaralı dolu. Üst katın penceresine beyaz çarşaf as', yazi: 'Çarşafı as', tut: 2.4, nokta: [{ p, r: 2.6, dy: 1.5, yap: () => { g.visible = true; } }] },
      { t: 'bekle', ad: 'Ateşkes başlıyor', olay: 'sus', yer: p, dy: 1.6, bas: O => O.baslat('sus') },
    ] };
}
export const dis = [utrecht, meydan, rampa], ic = [evler, okul, ateskes];
