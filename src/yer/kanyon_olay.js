/* Kasserine'in canlı olayları ve görevleri. Tarihte olanlar: vakit olmadığı için gömülmeden yola saçılan mayınlar ve 19 Şubat'ta mayın tarlasında kalan beş tank, cephanesi biten Fransız bataryasının toplarını kullanılmaz hâle getirip çekilmesi,
   20 Şubat öğleden sonra tankların geçidi yarması, kopan telefon hatları, 22 Şubat'ta Tala önünde ateş açan Irwin'in 48 topu, 24–25 Şubat'ta geçidin geri alınması.
   Kurgu olanlar: uçurum köprüsü ve uçurulması, maden galerileri, yolu kapatan kaya çökmesi, karakolun savunulması */
import * as THREE from 'three';
import { G, P } from '../state.js';
import { camera, shadowDirty } from '../scene.js';
import { sfx } from '../audio.js';
import { msg, hurt } from '../game.js';
import { dress } from '../world.js';
import { particle } from '../effects.js';
import { rand, clamp } from '../utils.js';
import { yum, kayit, bos, yolBos, nesne2, koy3, koy4, dizi, esya, kablo, sarsinti, yolArac, topAt } from './ortak_olay.js';
/** kömürleşmiş kopya. clone() gölgelendirici ekini taşımaz: dress olmadan oyunun ortasında yeni program derlenir ve kir, ıslaklık kaybolur */
const yanik = (O, m) => { const y = m.clone(); y.color.multiplyScalar(.35); O.kendi.push(y); return dress(y); };

const V3 = THREE.Vector3, PI = Math.PI, A = new V3(), C = new V3(), KUM = 0xb09468;
const nerede = O => O.W.path.project(camera.position.x, camera.position.z, O.S.s, {});

/* ---------- 1. Geçidin ağzı: mayınlar, susturulan toplar, yarma ---------- */
function agiz(O) {
  O.agda = true; const { W } = O, MS = 60, sira = [-6, 0, 6].map((l, i) => { const p = yolBos(O, MS - 4, l), g = dizi(O, 2, Array.from({ length: 12 }, (_, k) => [rand(-2.1, 2.1), -.02, (k - 5.5) * .62 + rand(-.2, .2), rand(0, 6)])); O.koy(g, O.yol(MS + 3, l, .02), O.aci(MS)); O.isikla(g); g.visible = false; return { p, g, l }; });
  const san = koy3(O, 7, O.yol(MS - 6, 2.6), O.aci(MS) + .4, [.46, .28, .4]); void san;
  /* Fransız bataryası: iki 75'lik */
  const tp = [[98, -8.4, .1], [106, 8.2, -.12]].map(([s, l, y]) => { const g = O.model('toplar', { dilim: 0 }), a = O.aci(s) + PI + y, p = O.yol(s, l); O.koy(g, p, a, 0); O.isikla(g); O.kati(g.children[0]); O.engel(p, .85, .5, a, 0, 1.4); O.engel(new V3(p.x - Math.sin(a) * 1.7, p.y, p.z - Math.cos(a) * 1.7), .2, 1, a, 0, .7); const b = A.set(l > 0 ? -.9 : .9, 0, -1.5).applyMatrix4(g.matrixWorld).clone(), q = W.path.project(b.x, b.z, s, {}); return { g, p: yolBos(O, q.s, q.l), k: A.set(0, 1.05, -.75).applyMatrix4(g.matrixWorld).clone(), a, bozuk: false }; });
  const tk = [0, 1].map(() => { const t = yolArac(O, 'panzer4', { s: 226 }); t.git(226, 0); t.g.visible = false; t.c.y1 = -99; return t; }), S1 = MS + 5, T1 = 15, sp = yolBos(O, 116, 9.6), kaya = O.model('torba', {}); O.koy(kaya, O.yol(118.2, 9.6), O.aci(118)); O.isikla(kaya); O.engel(O.yol(118.2, 9.6), 1.3, .5, O.aci(118), 0, 1); O.kati(kaya.children[0], null, 'sand');
  const poz = (t, dt) => { const u = clamp(t / T1, 0, 1), a = tk[0], b = tk[1], w = clamp((t - T1) / 1.2, 0, 1); a.git(226 - (226 - S1) * u, -1.4 + Math.sin(u * 7) * .5, .7 * yum(w), t < T1 ? dt : 0); a.g.rotation.z = .1 * yum(w); a.g.updateMatrixWorld(true); for (const q of a.m) O.tasi(q); const s2 = 226 - (t - 3.4) * 10.6, l2 = 2.6 + 2.6 * yum((90 - s2) / 14); b.git(clamp(s2, 4, 226), l2, 0, t > 3.4 && s2 > 4 ? dt : 0); b.g.visible = t > 3 && s2 > 6; b.c.y1 = b.g.visible ? b.c.y1 : -99; if (dt) { if (t < T1) a.ez(3.4); if (b.g.visible) b.ez(3.4); } };
  let aT = 0;
  return {
    olay: { yarma: { sure: 26, bas: hemen => { for (const t of tk) t.g.visible = true; if (!hemen) { sfx.duduk(O.yol(200, 0)); msg('Saat 16.30: bütün gücüyle geliyor. Tankların yolundan çekil!', 3.4); } },
      an: [...[1.2, 2.6, 4, 5.4, 7].map((t, i) => [t, () => { const q = tk[i % 2]; if (!q.g.visible) return; const n = A.set(0, 1.95, 4.4).applyMatrix4(q.g.matrixWorld).clone(), h = O.yol(q.s - rand(26, 44), (i % 2 ? 1 : -1) * rand(8, 12), .3); topAt(O, n, h, 1.3, { hasar: 40, r: 3 }); O.toz(h, 8, 1.4, KUM); }]),
        [T1, () => { const p = O.yol(S1 - 2, -1.4, .3); O.patla(p, 2.3); O.toz(p, 22, 2, KUM); O.kivilcim(p, 40, 12); O.sars(p, 1.6); sfx.carpma(p); sira[0].g.visible = sira[1].g.visible = false; msg('Öndeki tank mayına bastı!', 2.6); }], [T1 + 1.6, () => { const p = O.yol(S1, -1.4, 2); O.patla(p, 1.7); O.ates(p, { k: 1.8, r: 1.1, duman: 2.6 }); }], [19.4, () => msg('Ötekiler enkazın yanından geçti: geçit yarıldı!', 3.4)]],
      kare: (t, dt) => { poz(t, dt); if (dt && (aT -= dt) < 0) { aT = rand(.9, 1.8); const p = O.yol(rand(80, 200), (Math.random() < .5 ? -1 : 1) * rand(10, 20), .3); O.patla(p, .9); O.toz(p, 5, 1.2, KUM); } },
      son: hemen => { poz(26, 0); tk[1].g.visible = false; tk[1].c.y1 = -99; for (const q of tk[1].m) O.kaldir(O.sol, q); sira[0].g.visible = sira[1].g.visible = false; tk[0].g.traverse(m => { if (!m.isMesh) return; m.material = yanik(O, m.material); }); if (hemen) O.ates(O.yol(S1, -1.4, 2), { k: 1.8, r: 1.1, duman: 2.6 }); O.yolAgi(); shadowDirty(); if (!hemen) msg('Peşlerinden piyade geliyor: köy evine çekil', 3); } } },
    adim: [
      { t: 'isle', ad: 'Mayınları yola saç', duyur: 'Gömecek kazma da vakit de yok: üç sıra mayını yola saç', yazi: 'Mayınları dök', tut: 1.7, nokta: sira.map(q => ({ p: q.p, r: 2.4, dy: .7, yap: () => { q.g.visible = true; } })) },
      { t: 'isle', ad: 'Fransız toplarını kullanılmaz hâle getir', duyur: 'Fransız bataryasının cephanesi bitti: iki 75’liği düşmana bırakma', yazi: 'Kamayı sök', tut: 2, kayit: kayit(O, MS + 14, 3), nokta: tp.map(q => ({ p: q.p, r: 2.5, dy: 1.2, yap: hemen => { if (!hemen) { O.patla(q.k, .5); O.kivilcim(q.k, 26, 7); } O.ates(q.k, { k: .35, r: .1, hiz: .5, duman: 1.6 }); } })) },
      { t: 'git', ad: 'Torbaların arkasına geç', duyur: 'Motor sesleri geliyor: yolun sağındaki torbaların arkasına geç', yer: sp, r: 2.4, kayit: kayit(O, 108, 3) },
      { t: 'bekle', ad: 'Tanklar geçidi yarıyor', olay: 'yarma', yer: O.yol(117, 9.6, 1), dy: 1.4, kayit: kayit(O, 115, 9.4), bas: O => O.baslat('yarma') },
    ],
  };
}
/** Kerpiç ev: köprü için dinamit ve kurşun madeninin krokisi */
function ev(O) {
  const N = [[-4, -2.5, 2.4], [4, .1, -4], [3.4, 3, 4]].map(q => bos(O, ...q)), g = N.map((p, i) => koy4(O, 8, p, O.B.a + [.3, -.6, 1.4][i])), k = bos(O, -2, 3, -4), h = esya(O, 3, k, { ry: O.B.a }), sar = sarsinti(O, 5, 2.8); O.her = dt => { if (O.S.icerde) sar(dt); };
  return { olay: {}, adim: [
    { t: 'isle', ad: 'Evdeki dinamiti topla', duyur: 'Madenciler dinamitlerini burada saklarmış: üç sandığı bul, köprü için gerekecek', yazi: 'Dinamiti al', tut: 1.3, nokta: N.map((p, i) => ({ p, r: 2.3, dy: .6, yap: () => { g[i].visible = false; } })) },
    { t: 'isle', ad: 'Maden krokisini al', duyur: 'Üst kattaki masada galerilerin krokisi olmalı', yazi: 'Krokiyi al', tut: 1.4, nokta: [{ p: k, r: 2.3, dy: .8, yap: () => h.al() }] },
  ] };
}

/* ---------- 2. Uçurum köprüsü: üstünde tankla uçurulur ---------- */
function kopru(O) {
  O.agda = true; const { W } = O, UC = 112, Y0 = W.base(UC) + .16, a = O.aci(UC), yer = O.yol(UC, 0); yer.y = Y0 - 15; const kr = O.yikim('kopruyik', yer, a), tab = new THREE.BoxGeometry(3.6, .3, 34).translate(0, 14.84, 0); O.kendi.push(tab); const vk = O.kati(kr.g, tab, 'wood'), mesh = [-1.95, 1.95].map(x => { const L = Array.from({ length: 9 }, (_, i) => { const p = O.yol(UC - 17 + i * 34 / 8, x); p.y = Y0 + 3 - 1.5 * Math.sin(i / 8 * PI); return p; }); return kablo(O, L, .045, 0x3a332a); });
  for (const s of [UC - 17.4, UC + 17.4]) { const d = O.kutu('tahta', [-1, 1].map(g => [.34, 3.9, .34, g * 1.95, 0, 0, 0, 0xa08a6a])); O.koy(d, O.yol(s, 0, -.4), a); O.isikla(d); O.kati(d, null, 'wood'); for (const g of [-1, 1]) O.engel(O.yol(s, g * 1.95), .17, .17, a, 0, 3); }
  const dn = [[UC - 6, -1.2], [UC + 6, 1.2]].map(([s, l]) => { const p = O.yol(s, l); p.y = Y0 + .04; const g = koy4(O, 8, p, a + PI / 2); g.visible = false; const lb = O.lamba(p.clone().add(new V3(0, .4, 0)), { boy: .45, yan: 12, on: false }), q = O.yol(s, l * .45); q.y = Y0 + .04; return { g, p, lb, q }; });
  const MSN = 137, ML = 2.5, mn = yolBos(O, MSN, ML), man = koy4(O, 1, O.yol(MSN - .8, ML + .3), O.aci(MSN) + PI), tb = O.model('torba', {}), tk = yolArac(O, 'panzer4', { s: 58 }); O.koy(tb, O.yol(MSN - 1.9, ML + .3), O.aci(MSN)); O.isikla(tb); O.engel(O.yol(MSN - 1.9, ML + .3), 1.3, .5, O.aci(MSN), 0, 1); O.kati(tb.children[0], null, 'sand'); tk.git(58, 0, PI); tk.g.visible = false; tk.c.y1 = -99; const kab = kablo(O, [[UC + 6, 1.9], [UC + 14, 1.7], [UC + 19, 2.4], [MSN - 3, 1.2], [MSN - .9, ML - .2]].map(([s, l]) => { const p = O.yol(s, l, .03); if (s < UC + 17) p.y = Y0 + .05; return p; }), .014); kab.visible = false;
  const T = 11, yt = s => s > UC - 21 && s < UC + 21 ? Y0 + .04 : null, sur = (t, dt) => { const s = 58 + (UC - 1 - 58) * yum(t / T * .96 + .02), y = yt(s); tk.git(s, 0, PI, t < T ? dt : 0); if (y != null) { const u = yum((s - UC + 21) / 4); tk.g.position.y = tk.g.position.y * (1 - u) + y * u; tk.g.rotation.x *= 1 - u; tk.g.updateMatrixWorld(true); tk.c.y0 = tk.g.position.y; tk.c.y1 = tk.c.y0 + 2.4; for (const q of tk.m) O.tasi(q); } };
  const dus = t => { const u = Math.max(0, t - .35), y = 4.9 * u * u, D = 14.4, k = Math.min(1, y / D), s = UC - 1 + 2.4 * k, p = O.yol(s, 0); O.koy(tk.g, C.set(p.x, Y0 + .04 - Math.min(D, y), p.z), a + PI + .3 * k, .75 * yum(k * 1.1), .42 * yum(k)); };
  let nT = 2.4; O.gozle = false; const cikar = hemen => { const i = W.decks.findIndex(d => d.kopru); if (i >= 0) W.decks.splice(i, 1); O.kaldir(O.sol, vk); for (const e of G.enemies) if (!e.dead && !hemen) { const q = W.path.project(e.g.position.x, e.g.position.z, UC, {}); if (q.s > UC - 17 && q.s < UC + 17) O.patla(A.copy(e.g.position).clone(), .3, { hasar: 900, r: 2 }); } O.S.kirli = true; };
  if (!W.decks.some(d => d.kopru)) W.decks.push({ s0: UC - 17, s1: UC + 17, l0: -1.8, l1: 1.8, abs: Y0 + .04, kopru: true });
  O.her = dt => {
    if (O.S.icerde) return; const c = nerede(O); if (c.s > UC - 16 && c.s < UC + 16 && P.y < Y0 - 5) hurt(1e4);
    if (O.gozle && (nT -= dt) < 0) { nT = rand(2.6, 3.6); const n = A.set(0, 1.95, 4.4).applyMatrix4(tk.g.matrixWorld).clone(), h = c.s > UC + 18 ? O.yol(clamp(c.s + rand(-5, 3), UC + 20, 230), c.l + (Math.random() < .5 ? -1 : 1) * rand(3, 5), .3) : O.yol(UC + 24, 4, 1); topAt(O, n, h, 1.1, { hasar: 26, r: 3 }); O.toz(h, 6, 1.2, KUM); }
  };
  return {
    olay: {
      gelis: { sure: T + .4, bas: hemen => { tk.g.visible = true; if (!hemen) { msg('Panzer dar boğazdan çıktı: köprüye giriyor!', 3); sfx.makine(tk.g.position, 3); } }, an: [[T - .6, () => { sfx.inilti(O.yol(UC, 0), 2, 1); msg('Tam köprünün ortasında: kola bas!', 2.6); }]], kare: sur, son: () => { sur(T, 0); } },
      kopru: { sure: 7.5, bas: hemen => { O.gozle = false; if (!hemen) sfx.pin?.(); }, an: [[.35, () => { cikar(); for (const q of dn) { q.g.visible = q.lb.on = false; O.patla(q.p, 2.2, { hasar: 200, r: 7 }); O.toz(q.p, 18, 2, KUM); } const p = O.yol(UC, 0); p.y = Y0; O.patla(p, 2.6); O.kivilcim(p, 60, 14); sfx.carpma(p); sfx.cokme(p); O.sars(p, 1.7); for (const m of mesh) m.visible = false; }], [1, () => { sfx.inilti(tk.g.position, 2.4, 1.3); }], [2.05, () => { const p = O.yol(UC + 1, 0); p.y = Y0 - 14; O.patla(p, 2.4); O.toz(p, 30, 3, KUM); sfx.carpma(p); O.sars(p, 1.4); O.ates(p.clone().setY(p.y + 1.2), { k: 2.4, r: 2, duman: 3 }); }], [3.4, () => msg('Köprü yok, tank uçurumda: geçidin bu kolu kapandı!', 3.4)]],
        kare: (t, dt) => { kr.oyna(t - .35); dus(t); }, son: hemen => { if (hemen) { cikar(true); for (const q of dn) q.g.visible = q.lb.on = false; for (const m of mesh) m.visible = false; const p = O.yol(UC + 1, 0); p.y = Y0 - 12.8; O.ates(p, { k: 2.4, r: 2, duman: 3 }); } tk.g.visible = true; tk.c.y1 = -99; kr.oyna(99); dus(9); O.agBas = UC + 22; O.engel(O.yol(UC + 18.4, 0), 3, .3, a, -.5, 2.2); O.yolAgi(); shadowDirty(); } },
    },
    adim: [
      { t: 'isle', ad: 'Köprüye dinamit bağla', duyur: 'Dinamiti köprünün iki ayağına bağla. Aşağıya bakma!', yazi: 'Dinamiti bağla', tut: 1.9, nokta: dn.map(q => ({ p: q.q, r: 2.2, dy: .7, yap: () => { q.g.visible = q.lb.on = true; if (dn.every(k => k.g.visible)) kab.visible = true; } })) },
      { t: 'git', ad: 'Karşıya geç, manyetoya ulaş', duyur: 'Kabloyu çek, karşıya geç: manyeto torbaların arkasında', yer: mn, r: 3, kayit: kayit(O, UC + 21) },
      { t: 'bekle', ad: 'Tankın köprüye girmesini bekle', olay: 'gelis', yer: O.yol(UC + 14, 0, 2), dy: 2, kayit: kayit(O, MSN + 1, ML - 1), bas: O => O.baslat('gelis') },
      { t: 'isle', ad: 'Manyetonun koluna bas', duyur: 'Tank ateş açtı: siperden ayrılma, kola bas!', yazi: 'Kola bas', tut: 1, kayit: kayit(O, MSN + 1, ML - 1), bas: () => { O.gozle = true; nT = 1.6; }, nokta: [{ p: mn, r: 2.6, dy: .9, kare: q => { man.position.y = O.W.h(MSN - .8, ML + .3) - .02 * q; man.updateMatrixWorld(true); } }] },
      { t: 'bekle', ad: 'Köprü uçuyor', olay: 'kopru', yer: O.yol(UC, 0, 2), dy: 1, bas: O => O.baslat('kopru') },
    ],
  };
}
/** Kurşun madeni: araba barikatı yarar, galeri dinamitle kapatılır */
function maden(O) {
  const X = 6.65, Z0 = -2.4, ar = O.model('araba2', { yerel: 1 }), a = O.B.a, T = 2.9, yol = t => { const u = clamp(t / T, 0, 1), z = Z0 - (10.5 + Z0) * u * u, y = z > -5.2 ? .1 : z > -9 ? .1 - 3.2 * (-5.2 - z) / 3.8 : -3.1; return [z, y, z < -5.2 && z > -9 ? -.70 : 0]; }, sur = t => { const [z, y, r] = yol(t); O.koy(ar, O.ic(X, y + .04, z), a + PI / 2, 0, r); }; sur(0); O.isikla(ar); const en = O.engel(O.ic(X, .1, Z0), .6, 1.05, a, 0, 1.6), it = bos(O, X - .1, .1, -.6);
  const BZ = -9.75, br = Array.from({ length: 6 }, (_, i) => { const g = O.kutu('tahta', [[2.4, .24, .09, 0, 0, 0, 0, [0xa08a68, 0x8a7656, 0xb09a78][i % 3]]]), p = O.ic(X + .05, -3.05 + i * .33, BZ + (i % 2) * .1), z = rand(-.12, .12); O.koy(g, p, a, 0, z); O.isikla(g); return { g, p, z, v: [rand(-2.4, -.6), rand(1, 3.4), rand(-3, -1)], w: rand(-3, 3) }; }), be = O.engel(O.ic(X, -3.1, BZ), 1.25, .22, a, 0, 2.2), kir = t => { for (const q of br) { const u = Math.max(0, t), y = q.p.y + q.v[1] * u - 4.9 * u * u, y1 = O.B.y - 3.04; O.koy(q.g, C.set(q.p.x + (Math.cos(a) * q.v[0] + Math.sin(a) * q.v[2]) * Math.min(u, .7), Math.max(y1, y), q.p.z + (-Math.sin(a) * q.v[0] + Math.cos(a) * q.v[2]) * Math.min(u, .7)), a + q.w * Math.min(u, .7), PI / 2 * yum(u / .6), q.z); } };
  const N = [[-3, -3.1, -4], [2.5, -6.3, 3]].map(q => bos(O, ...q)), d = N.map((p, i) => { const g = koy4(O, 8, A.copy(p).add(C.set(Math.cos(a) * .55, 0, -Math.sin(a) * .55)).clone(), a + i * 1.8), l = O.lamba(A.copy(g.position).setY(g.position.y + .45).clone(), { boy: .5, yan: 12, on: false }); g.visible = false; return { g, l }; }), sar = sarsinti(O, 2.6, 2.8);
  return {
    olay: { araba: { sure: T + 1.2, bas: hemen => { O.kaldir(O.col, en); if (!hemen) { sfx.makine(ar.position, 1.4); msg('Araba rampadan iniyor!', 1.8); } }, an: [[1.4, () => sfx.inilti(ar.position, 1.4, 1)], [T * .955, () => { sfx.carpma(ar.position); O.toz(O.ic(X, -2.4, BZ), 14, 1, 0x9a8a70); O.sars(ar.position, 1); O.patla(O.ic(X, -2.6, BZ), .3, { hasar: 300, r: 2.4 }); O.kaldir(O.col, be); }]], kare: t => { sur(t); kir(t - T * .955); }, son: hemen => { if (hemen) O.kaldir(O.col, be); sur(T); O.koy(ar, O.ic(X + .5, -3.04, -10.75), a + PI / 2 + .1, 0, 0); kir(3); if (!hemen) msg('Barikat dağıldı: alt galeriye in', 2.4); } },
      fitil: { sure: 42, an: [[13, () => { sfx.cokme(N[0]); msg('Destekler çatırdıyor!', 2); }]], kare: (t, dt) => { if (dt && O.S.icerde && t > 3) sar(dt * (1 + t / 18)); } } },
    adim: [
      { t: 'isle', ad: 'Maden arabasını rampadan aşağı it', duyur: 'Aşağıya inen rampayı barikatla kapatmışlar: yüklü arabayı üstüne sür', yazi: 'Arabayı it', tut: 1.8, nokta: [{ p: it, r: 2.5, dy: 1.1, kare: q => { if (!O.olay.araba.t) O.koy(ar, O.ic(X, .14, Z0 - .12 * q), a + PI / 2); } }] },
      { t: 'bekle', ad: 'Araba barikata çarpıyor', olay: 'araba', yer: O.ic(X, 0, -4), dy: 1.4, bas: O => O.baslat('araba') },
      { t: 'isle', ad: 'Galeri direklerine dinamit bağla', duyur: 'Galeriler geçidin arkasına çıkıyor: iki kattaki direklere dinamit bağla', yazi: 'Dinamiti bağla', tut: 1.8, nokta: N.map((p, i) => ({ p, r: 2.3, dy: .7, yap: () => { d[i].g.visible = d[i].l.on = true; } })) },
      { t: 'kac', ad: 'Alt galeriden vadiye çık', duyur: 'Fitil yanıyor: 40 saniyede alt galeriden vadiye çık!', sure: 40, olay: ['fitil'], bas: O => O.baslat('fitil'), patla: O => { for (const p of N) O.patla(A.copy(p).clone(), 2.6); } },
    ],
  };
}

/* ---------- 3. Hatab vadisi: kopan hat, 48 topun ateşi, çöken yamaç ---------- */
function vadi(O) {
  O.agda = true; const { W } = O, S0 = 146, a = O.aci(S0), e0 = W.edges(S0)[0], yer = O.yol(S0, e0 + 8.2), ym = O.yikim('yamacyik', yer, a, { kaya: 0xa89880 }), y2 = O.yikim('yamacyik', O.yol(S0 + 5, e0 + 11.8).setY(yer.y), a + .16, { kaya: 0xa89880 }); ym.g.visible = y2.g.visible = false; const ys = O.kati(ym.g, new THREE.BoxGeometry(5, 10, 21).translate(-10.5, 5, 0), 'rock');
  /* telefon hattı: iki yerde kopuk */
  const KP = [34, 72], ly = s => 7.2 + 1.2 * Math.sin(s * .09), hat = (s0, s1) => kablo(O, Array.from({ length: Math.max(3, Math.round((s1 - s0) / 5)) }, (_, i, r) => { const n = Math.max(2, Math.round((s1 - s0) / 5) - 1), s = s0 + (s1 - s0) * i / n; return O.yol(s, ly(s), .03); }), .014); hat(8, KP[0] - 1.6); hat(KP[0] + 1.6, KP[1] - 1.6); hat(KP[1] + 1.6, 102.4);
  const kp = KP.map(s => { const g = kablo(O, [[-1.7, 0], [-.6, .1], [0, .24], [.6, .1], [1.7, 0]].map(([d, y]) => O.yol(s + d, ly(s + d), .03 + y)), .018); g.visible = false; const l = O.lamba(O.yol(s, ly(s), .2), { c: 0x9fd0ff, boy: .5, yan: 23 }), c = O.kutu('tahta', [[.05, 1.1, .05, 0, 0, 0, 0, 0xc8b890, .06, .05], [.32, .2, .02, 0, .85, .03, 0, 0xb03020]]); O.koy(c, O.yol(s, ly(s) + .9), O.aci(s)); O.isikla(c); return { g, l, p: yolBos(O, s, ly(s) - .5), s }; });
  const TS = 104, tp = yolBos(O, TS, 6), tel = koy3(O, 4, O.yol(TS + .6, 7), O.aci(TS) + .4, [.3, .3, .4]); void tel; const drb = koy3(O, 6, O.yol(TS + 2.4, 5.4), O.aci(TS) + PI, [.2, .2, 1.2]); void drb;
  const tk = [[-2.4, S0 - 2, 0], [2.2, 166, 1.8], [-4.4, 176, 3.4]].map(([l, s1, g]) => { const t = yolArac(O, 'panzer4', { s: 232 }); t.git(232, l); t.g.visible = false; t.c.y1 = -99; return { t, l, s1, g, y: false }; }), T1 = 8.6, Tk = 11.4; let kT = 0; O.sinir = null;
  const poz = (t, dt) => { for (const q of tk) { const u = clamp((t - q.g) / T1, 0, 1), s = 232 - (232 - q.s1) * (1 - (1 - u) * (1 - u) * .35 - .65 * (1 - u)); q.t.git(s, q.l + Math.sin(u * 5) * .6 * (1 - u), q.y ? .2 : 0, !q.y && u > 0 && u < 1 ? dt : 0); if (q.y) { q.t.g.rotation.z = .07; q.t.g.updateMatrixWorld(true); } } };
  const yak = (q, hemen) => { q.y = true; const p = A.copy(q.t.g.position).setY(q.t.g.position.y + 1.6).clone(); if (!hemen) { O.patla(p, 2); O.kivilcim(p, 40, 11); O.toz(p, 14, 1.8, KUM); O.sars(p, 1); } O.ates(p, { k: 1.7, r: 1, duman: 2.6 }); q.t.g.traverse(m => { if (!m.isMesh) return; m.material = yanik(O, m.material); }); };
  return {
    olay: { baraj: { sure: Tk + ym.sure + .6, bas: hemen => { for (const q of tk) q.t.g.visible = true; O.sinir = S0 - 16; if (!hemen) { sfx.mors(); msg('“Kırk sekiz top hazır. Ateş!”', 3); } },
      an: [...Array.from({ length: 16 }, (_, i) => [2.6 + i * .52, () => { const p = O.yol(S0 + rand(-4, 60), rand(-13, 13), .3); O.iz(A.copy(p).add(C.set(-40, 90, 60)).clone(), p, 0xffd8a0, 330); O.patla(p, 1.4); O.toz(p, 9, 1.6, KUM); }]), [7.2, () => yak(tk[2])], [9.2, () => yak(tk[1])],
        ...[0, .35, .7].map((d, i) => [Tk + d, () => { const p = O.yol(S0 + [-4, 3, 0][i], e0 - 1, 5 + i * 1.6); O.iz(A.copy(p).add(C.set(-40, 90, 60)).clone(), p, 0xffd8a0, 330); O.patla(p, 2.4); O.toz(p, 20, 2.4, KUM); O.sars(p, 1.6); for (let k = 0; k < 16; k++) O.toz(O.yol(S0 + rand(-10, 11), e0 + rand(-3, 3), rand(.5, 9)), 3, 4.2, 0xa8937a); if (!i) { sfx.carpma(p); O.kaldir(O.sol, ys); msg('Yamaç kopuyor: geri çekil!', 2.6); } else sfx.cokme(p); }]), [Tk + 1.8, () => { for (const l of [-9, -4, 1]) O.toz(O.yol(S0 + rand(-5, 5), l, .6), 18, 2.6, KUM); const p = O.yol(S0, -4); sfx.cokme(p); O.sars(p, 1.8); yak(tk[0]); }], [Tk + 5, () => msg('Kayalar yolu kapattı. Sağından, kaya dibinden geç', 3.4)]],
      kare: (t, dt) => { poz(t, dt); ym.oyna(t - Tk); y2.oyna(t - Tk + .1); ym.g.visible = t > Tk + .22; y2.g.visible = t > Tk + .75; if (dt && t > Tk + .4 && t < Tk + 5 && (kT -= dt) < 0) { kT = .12; const p = O.yol(S0 + rand(-9, 9), rand(-12, 6), rand(.2, 2)); O.toz(p, 2, 1.8, KUM); const c = nerede(O); if (!O.S.icerde && c.s > S0 - 11 && c.s < S0 + 11 && c.l < 7) hurt(60); } },
      son: hemen => { if (hemen) { O.kaldir(O.sol, ys); for (const q of tk) yak(q, true); poz(99, 0); } ym.g.visible = y2.g.visible = true; ym.oyna(99); y2.oyna(99); O.enkaz(ym, a); O.enkaz(y2, a + .16); O.sinir = null; O.yolAgi(); shadowDirty(); } } },
    adim: [
      { t: 'isle', ad: 'Kopan telefon hattını bağla', duyur: 'Tala’ya giden hat iki yerden kopmuş: yerdeki kabloyu izle, uçları bağla', yazi: 'Hattı bağla', tut: 2, ses: p => { sfx.kur(p); sfx.kivil?.(p); }, nokta: kp.map(q => ({ p: q.p, r: 2.4, dy: .6, yap: () => { q.g.visible = true; q.l.on = false; } })) },
      { t: 'isle', ad: 'Irwin’in topçusundan ateş iste', duyur: 'Hat çalışıyor: Irwin’in kırk sekiz topu Tala’da mevzilendi. Koordinatı ver', yazi: 'Koordinat ver', tut: 2.4, ses: () => sfx.mors(), kayit: kayit(O, KP[1] + 6, 4), nokta: [{ p: tp, r: 2.5, dy: .9 }] },
      { t: 'bekle', ad: 'Kırk sekiz topun ateşi', olay: 'baraj', yer: O.yol(TS + 6, 6, 2), dy: 2, kayit: kayit(O, TS - 2, 5), bas: O => O.baslat('baraj') },
      { t: 'git', ad: 'Kaya yığınının sağından geç', s: S0 + 16, yer: O.yol(S0 + 18, 10), kayit: kayit(O, TS + 8, 7) },
    ],
  };
}
/** Tala karakolu: pencereler torbalanır, son hat tutulur */
function karakol(O) {
  const N = [[-4.5, 3.5, 6], [4.5, 3.5, 6], [6, 3.5, -5]].map(q => bos(O, ...q)), t = N.map((p, i) => { const r = O.B.a + (i == 2 ? PI / 2 : 0), g = O.model('torba', { golge: false }), q = A.copy(p).add(C.set(i == 2 ? .9 : 0, 0, i == 2 ? 0 : .9).applyAxisAngle(new V3(0, 1, 0), O.B.a)).clone(); O.koy(g, q, r); g.scale.set(.62, .9, .8); g.updateMatrixWorld(true); O.isikla(g); g.visible = false; return g; }), or = bos(O, 0, 3.5, 3); let dT = 1.5, sT = 2;
  return { olay: {}, adim: [
    { t: 'isle', ad: 'Pencereleri kum torbasıyla kapat', duyur: 'Tala düşerse yol Cezayir’e açılır: ikinci katın pencerelerine torba yığ', yazi: 'Torbaları yığ', tut: 1.7, nokta: N.map((p, i) => ({ p, r: 2.3, dy: .9, yap: () => { t[i].visible = true; O.toz(t[i].position, 3, .5, KUM); } })) },
    { t: 'savun', ad: 'Karakolu tut', duyur: 'Son hat burası: takviye yetişene kadar ikinci katı tut', sure: 28, r: 9.5, yer: or, kayit: { x: or.x, z: or.z, y: or.y, a: O.B.a }, kare: (O, dt) => { if ((dT -= dt) < 0) { dT = 6; const q = O.S.squad; q.dalga(q.ilerleme()); } if ((sT -= dt) < 0) { sT = rand(3, 5.5); const p = O.ic(rand(-14, 14), 1, rand(13, 20)); O.patla(p, 1.1); O.toz(p, 5, 1.4, KUM); } }, son: () => msg('Rommel çekiliyor: Kasserine’e giden yol açık!', 3.6) },
  ] };
}

export const dis = [agiz, kopru, vadi], ic = [ev, maden, karakol];
