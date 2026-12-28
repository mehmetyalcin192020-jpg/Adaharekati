/* Anzio'nun canlı olayları ve görevleri. Tarihte olanlar: kurutulmuş bataklıkta tulumbalar durunca siperleri basan su, gözetleme yeri olarak kullanılan taş çiftlik evleri (podere),
   günde yirmi bin mermiyi bulan müttefik topçusu, yumuşak zeminde saplanıp kalan Goliath'lar, çamur yüzünden yoldan çıkamayan Alman tankları, alınıp elde tutulamayan Aprilia binaları.
   Kurgu olanlar: siperdeki su kapakları, Podere 47'nin yerleşimi, ahırdaki Goliath deposu, kuledeki direniş */
import * as THREE from 'three';
import { P } from '../state.js';
import { camera, shadowDirty } from '../scene.js';
import { sfx } from '../audio.js';
import { msg, hurt } from '../game.js';
import { particle } from '../effects.js';
import { rand, clamp } from '../utils.js';
import { yum, kayit, bos, yolBos, nesne2, esya, koy3, nesne3, golet, sarsinti, yolArac, topAt, suYol, dusen } from './ortak_olay.js';

const V3 = THREE.Vector3, PI = Math.PI, A = new V3(), C = new V3(), CAMUR = 0x6a5a46;
const nerede = O => O.W.path.project(camera.position.x, camera.position.z, O.S.s, {});
const fiskir = (p, vx, vz, k = 1) => particle(p, { color: 0x8a8070, size: .34 * k, grow: 1.2 * k, life: rand(.5, .9), a: .5, vx: vx + rand(-1, 1), vy: rand(-.4, 1.6), vz: vz + rand(-1, 1), g: 9, drag: .4 });

/* ---------- 1. Birinci siper hattı: su basan siper, topçu ateşiyle yıkılan çiftlik evi ---------- */
function siperler(O) {
  O.agda = true; const { W } = O, su = suYol(O, 7, 107, -3.7, 3.7, { renk: 0x2c2418, dalga: .1, yansi: .1 }); let sv = 0, hed = 0, sT = 0; const git = v => { sv = v; su.git(v); };
  const TS = 20, tp = O.yol(TS, -1.75), tl = koy3(O, 1, tp, O.aci(TS) + PI / 2, [.65, .35, .9]), tk = yolBos(O, TS, -.4);
  /* siperin yan duvarındaki tahta su kapakları */
  const kp = [[56, 1], [98, -1]].map(([s, g]) => { const e = W.edges(s), l = (g > 0 ? e[1] : e[0]) - g * .28, a = O.aci(s) - g * PI / 2, u = new THREE.Group(), p = O.yol(s, l); O.g.add(u); O.kutu('tahta', [[.14, 1.7, .16, -.66, 0, 0, 0, 0x8a7656], [.14, 1.7, .16, .66, 0, 0, 0, 0x8a7656], [1.5, .14, .18, 0, 1.6, 0, 0, 0x8a7656]], { ust: u }); const k = O.kutu('tahta', [[1.18, .8, .07, 0, 0, .03, 0, 0xb09a78], [.1, 1.3, .06, 0, .1, .08, 0, 0x9a8462]], { ust: u }); const d = O.kutu('duz', [[1.16, .8, .02, 0, 0, -.03, 0, 0x0a0806]], { ust: u, golge: false }); void d; O.koy(u, p, a); O.isikla(u); return { k, p, u, y: 0, h: 0, yer: yolBos(O, s, g * 1.4), v: [Math.sin(a), Math.cos(a)] }; });
  /* suda yüzen sandık ve tahtalar */
  const yz = [[30, 1.2, 0], [48, -1.3, 1], [66, .6, 0], [88, -1, 1]].map(([s, l, t], i) => { const g = O.kutu('tahta', t ? [[1.7, .06, .24, 0, 0, 0, 0, 0xa08a68]] : [[.62, .34, .42, 0, -.14, 0, 0, 0xb09a78], [.66, .04, .46, 0, .2, 0, 0, 0x8a7656]]); g.visible = false; return { g, s, l, i }; });
  /* çiftlik evi */
  const S0 = 144, a = O.aci(S0), e0 = W.edges(S0)[0], yer = O.yol(S0, e0 - 2.2), ev = O.yikim('ciftyik', yer, a + PI / 2), kab = new THREE.BoxGeometry(10.4, 7, 8).translate(0, 3.5, 0), en = O.engel(yer, 5.3, 4.1, a + PI / 2, 0, 7); O.kendi.push(kab); const vk = O.kati(ev.g, kab, 'rock'), Tk = 5.4, hd = O.yol(S0, e0 + 1.6, 3); yer.y = W.h(S0, e0 - 2.2); const tel = koy3(O, 4, O.yol(114, 6), O.aci(114) + .4, [.3, .3, .4]), dp = yolBos(O, 114, 4.8), mg = O.yol(S0 - 3, e0 + 1.8, 4.5); let mT = 3; O.sinir = null;
  O.her = dt => {
    if (O.S.icerde) return; const c = nerede(O); if (sv != hed && O.olay.sel?.bitti) git(sv + clamp(hed - sv, -dt * .16, dt * .16)); O.t2 = (O.t2 ?? 0) + dt;
    for (const q of yz) { q.g.visible = sv > .16; if (!q.g.visible) continue; const p = O.yol(q.s + Math.sin(O.t2 * .13 + q.i) * 1.5, q.l); O.koy(q.g, A.set(p.x, su.y - .04 + .03 * Math.sin(O.t2 * 1.4 + q.i * 2), p.z), q.i + Math.sin(O.t2 * .2 + q.i) * .6, .05 * Math.sin(O.t2 * 1.1 + q.i), .06 * Math.sin(O.t2 * .9)); }
    if (sv > .1 && (sT -= dt) < 0) { sT = 1.3; sfx.su(O.yol(clamp(c.s + 6, 8, 106), 0), 1.4, .5); } for (const q of kp) { q.y += clamp(q.h - q.y, -dt, dt); q.k.position.y = q.y; q.k.updateMatrixWorld(true); if (q.h && sv > .16) for (let i = 0; i < 2; i++) O.kopuk(A.set(q.p.x + q.v[0] * .4, su.y, q.p.z + q.v[1] * .4), 1, .3, .8); }
    if (O.gozcu && c.s > 112 && c.s < 166 && (mT -= dt) < 0) { mT = rand(2.6, 4); const h = A.copy(camera.position).add(C.set(rand(-1, 1), rand(-1, .2), rand(-1, 1))).clone(); for (let i = 0; i < 4; i++) setTimeout(() => O.iz(mg, h.clone().add(C.set(rand(-.5, .5), rand(-.4, .4), rand(-.5, .5)).clone()), 0xffe090, 400), i * 90); sfx.enemyShot?.(mg); if (!P.low && Math.random() < .5) hurt(7); }
  };
  return {
    olay: {
      sel: { sure: 15, bas: hemen => { hed = .82; if (!hemen) msg('Tulumba boğuldu! Kanalın seti vuruluyor…', 3); }, an: [[1.6, () => { const p = O.yol(9, 4.4, 1.6); O.patla(p, 1.9); O.toz(p, 14, 1.4, CAMUR); sfx.su(p, 4, 2); O.sars(p, 1.2); msg('Set yarıldı: bataklığın suyu sipere doluyor!', 3.2); }]],
        kare: (t, dt) => { git(.82 * yum((t - 2) / 13)); if (dt && t > 1.8) { const p = O.yol(9, 3.4, 1.5), q = O.aci(9) - PI / 2; for (let i = 0; i < 2; i++) fiskir(p, Math.sin(q) * 5, Math.cos(q) * 5, 1.3); } } },
      ev: { sure: Tk + ev.sure + .4, an: [[.3, () => { sfx.mors(); msg('“Hedef Podere 47. Mermiler yolda!”', 2.6); }], ...[2.2, 3.2, 4.1].map((t, i) => [t, () => { const h = O.yol(S0 + [9, -8, 3][i], e0 + [3, -5, -1][i], .3); O.iz(A.copy(h).add(C.set(30, 90, 40)).clone(), h, 0xffc890, 320); O.patla(h, 1.8); O.toz(h, 14, 1.7, CAMUR); }]), ...[0, .87, 1.73].map((t, i) => [Tk + t, () => { const h = O.yol(S0 + [-4, 0, 3.4][i], e0 - 1.6, 4 - i * .5); O.patla(h, 2.1, i ? {} : { hasar: 260, r: 7 }); O.toz(h, 18, 2, 0xa09684); O.kivilcim(h, 30, 10); sfx.cokme(h); O.sars(h, 1.5); if (!i) { O.kaldir(O.sol, vk); O.kaldir(O.col, en); O.gozcu = false; } }]), [Tk + 2.6, () => { const p = O.yol(S0, e0 + 5); sfx.carpma(p); for (const s of [-5, 0, 5]) O.toz(O.yol(S0 + s, e0 + 4, .5), 16, 2.2, 0xa09684); O.sars(p, 1.5); const c = nerede(O); if (!O.S.icerde && Math.abs(c.s - S0) < 7 && c.l < 2) hurt(200); }]],
        kare: t => { if (t > Tk) ev.oyna(t - Tk); }, son: hemen => { O.gozcu = false; if (hemen) { O.kaldir(O.sol, vk); O.kaldir(O.col, en); } ev.oyna(99); O.enkaz(ev, a + PI / 2); O.yolAgi(); O.ates(O.yol(S0 + 2, e0 - 3, 1), { k: 1.5, r: 1.8, duman: 2.4 }); O.ates(O.yol(S0 - 3, e0 + 1, .7), { k: .9, r: 1 }); shadowDirty(); if (!hemen) msg('Gözcü sustu. Enkazın sağından geç', 3); } },
    },
    adim: [
      { t: 'isle', ad: 'Siperin tulumbasını çalıştır', duyur: 'Siper su alıyor: girişteki tulumbayı çalıştır', yazi: 'Kolu bas', tut: 2.6, ses: p => { sfx.kur(p); sfx.su(p, 2, .8); }, nokta: [{ p: tk, r: 2.2, dy: 1.2, kare: q => { tl.position.y = tp.y + .02 * Math.sin(q * 40); tl.updateMatrixWorld(true); } }] },
      { t: 'bekle', ad: 'Siperi su basıyor', olay: 'sel', yer: O.yol(28, 0), dy: 1.4, bas: O => O.baslat('sel') },
      { t: 'isle', ad: 'Su kapaklarını kaldır', duyur: 'Siper duvarındaki iki tahta kapağı kaldır, su boşalsın', yazi: 'Kapağı kaldır', tut: 2.2, kayit: kayit(O, 28), ses: p => { sfx.kur(p); sfx.su(p, 2.4, 1.2); }, nokta: kp.map((q, i) => ({ p: q.yer, r: 2.2, dy: 1.2, yap: hemen => { q.h = .8; hed = hed > .6 ? .42 : .1; if (hemen) { q.y = .8; git(hed); } } })) },
      { t: 'isle', ad: 'Sahra telefonundan topçu iste', duyur: 'Çiftlik evindeki Alman gözcüsü yolu görüyor. Siperin çıkışındaki telefondan topçu iste', yazi: 'Ateş iste', tut: 2.4, ses: () => sfx.mors(), kayit: kayit(O, 104), bas: () => { O.gozcu = true; }, nokta: [{ p: dp, r: 2.4, dy: .9 }] },
      { t: 'bekle', ad: 'Topçu ateşi: evden uzak dur', olay: 'ev', yer: hd, dy: 3, kayit: kayit(O, 113, 3), bas: O => { O.gozcu = true; O.baslat('ev'); } },
    ],
  };
}
/** Podere 47: üst katta gözetleme, mahzenden önce son istek */
function podere(O) {
  const N = [[-3.6, 3.5, 5], [1.2, 3.5, -6.4]].map(q => bos(O, ...q)), g = N.map((p, i) => koy3(O, 6, A.copy(p).add(C.set(Math.sin(O.B.a + (i ? PI : 0)) * .7, 0, Math.cos(O.B.a + (i ? PI : 0)) * .7)).clone(), O.B.a + (i ? PI : 0), [.2, .2, 1.2])), t = bos(O, -3, .1, -1.6), m = koy3(O, 4, t, O.B.a + .4, [.3, .3, .4]), sar = sarsinti(O, 1.2, 3); void m; void g;
  return { olay: { baraj: { sure: 8, an: [[.2, () => msg('Köprübaşının bütün topları ateşte', 3)], ...Array.from({ length: 9 }, (_, i) => [1 + i * .7, () => { const p = O.ic(rand(-34, 34), 1, (i % 2 ? 1 : -1) * rand(26, 46)); O.patla(p, 2); O.toz(p, 8, 1.6, CAMUR); }])], kare: (t, dt) => { if (dt && O.S.icerde) sar(dt); }, son: hemen => { if (!hemen) msg('Karşı batarya sustu. Mahzenden çık', 3); } } },
    adim: [
      { t: 'isle', ad: 'Makaslı dürbünle bataryaları işaretle', duyur: 'Alman gözcüler dürbünlerini bırakmış: üst kattaki iki pencereden bataryaları işaretle', yazi: 'Yönü işaretle', tut: 2, nokta: N.map(p => ({ p, r: 2.4, dy: 1.7 })) },
      { t: 'isle', ad: 'Koordinatları telefonla bildir', duyur: 'Giriş kattaki telefona in ve iki yönü bildir', yazi: 'Bildir', tut: 2, ses: () => sfx.mors(), nokta: [{ p: t, r: 2.3, dy: .9 }] },
      { t: 'bekle', ad: 'Baraj ateşi', olay: 'baraj', yer: O.ic(0, 2, -7), dy: 2, bas: O => O.baslat('baraj') },
    ] };
}

/* ---------- 2. Tarafsız bölge: mayınlar ve çamura saplanan Goliath ---------- */
function tarafsiz(O) {
  O.agda = true; const { W } = O, may = [[24, -3], [46, 4], [70, -2]].map(([s, l]) => { const p = yolBos(O, s, l), g = nesne2(O, 2); O.koy(g, A.copy(p).setY(p.y - .05).clone(), rand(0, 6), .06, .05); g.scale.setScalar(1.35); g.updateMatrixWorld(true); O.isikla(g); const b = O.kutu('tahta', [[.05, .8, .05, .5, 0, 0, 0, 0xc8b890, .1, .08]]); O.koy(b, p, 0); return { p, g }; });
  const gl = nesne3(O, 0, { golge: true, yerel: 1 }), GS = 108, T = 13, ml = golet(O, GS - .6, .2, 4.4, 3.4, { renk: 0x8a745a, doku: 'camur', puruz: .3, opak: 1, yansi: .3, y: .05 }), yol = t => { const u = clamp(t / T, 0, 1); return [152 - (152 - GS) * u, Math.sin(u * 9) * 2.6 * (1 - u) + .2]; }, kp = yolBos(O, GS + 3.6, -.4); ml.git(1); let kab = null, sT = 0, kT = 0;
  const yer = (t, dt) => { const [s, l] = yol(t), [s2, l2] = yol(t + .2), p = O.yol(s, l), q = O.yol(s2 - .01, l2), b = yum((t - T + .5) / 1.6), h = W.floor(p.x, p.z), on = O.yol(s - .7, l), ar = O.yol(s + .7, l); O.koy(gl, A.set(p.x, h - .22 * b, p.z).clone(), t < T ? Math.atan2(q.x - p.x, q.z - p.z) : O.aci(GS) + .2, Math.atan2(W.floor(ar.x, ar.z) - W.floor(on.x, on.z), 1.4) + .16 * b, .2 * b); if (dt && (sT -= dt) < 0) { sT = .3; sfx.makine(gl.position, .7); O.toz(O.yol(s + .8, l, .1), 2, .4, CAMUR); } if (dt && t > T - .5 && Math.random() < dt * 30) particle(C.copy(gl.position).add(A.set(rand(-.3, .3), .3, rand(-.3, .3))), { color: 0x4a3c2c, size: .1, life: .9, a: 1, vx: rand(-2, 2), vy: rand(2, 5), vz: rand(-2, 2), g: 9 }); };
  const kablola = () => { if (kab) return; const L = []; for (let i = 0; i <= 16; i++) { const [s, l] = yol(T * (1 - i / 16)), p = O.yol(s + .9, l); L.push(new V3(p.x, W.floor(p.x, p.z) + .04, p.z)); } const g = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(L), 90, .016, 5); O.kendi.push(g); kab = new THREE.Mesh(g, W.mat('duz', { tint: 0x14120f })); O.g.add(kab); }; yer(0); gl.visible = false;
  let eng = null;
  return {
    olay: { goliath: { sure: T + 2.4, bas: hemen => { gl.visible = true; if (!hemen) msg('Goliath! Kabloyla yönetilen paletli mayın üstüne geliyor', 3.4); }, an: [[T - .2, () => msg('Çamura saplandı! Patlatılmadan önce kablosunu kes', 3.4)]], kare: yer, son: () => { yer(99); kablola(); O.kati(gl.children[0]); eng = O.engel(gl.position, .45, .8, O.aci(GS) + .2, 0, .5); } } },
    adim: [
      { t: 'isle', ad: 'Mayınları etkisiz hâle getir', duyur: 'Tarafsız bölge mayınlı: çubukla işaretli üç mayını sök', yazi: 'Fünyeyi sök', tut: 1.7, nokta: may.map(q => ({ p: q.p, r: 2.2, dy: .5, yap: hemen => { q.g.rotation.x = .5; q.g.position.y += .06; q.g.updateMatrixWorld(true); if (!hemen) O.kivilcim(q.p, 5, 1.4); } })) },
      { t: 'git', ad: 'Çukurların arasından ilerle', s: 88, yer: O.yol(90, 0), kayit: kayit(O, 66) },
      { t: 'bekle', ad: 'Goliath geliyor: uzak dur', olay: 'goliath', yer: gl.position, dy: 1, bas: O => O.baslat('goliath') },
      { t: 'isle', ad: 'Goliath’ın kumanda kablosunu kes', duyur: 'Arkasından çıkan kabloyu bul ve kes!', yazi: 'Kabloyu kes', tut: 1.8, kayit: kayit(O, 86), kare: (O, dt) => { if ((kT += dt) > 40) { kT = -1e9; O.patla(gl.position, 2.6, { hasar: 260, r: 9 }); sfx.carpma(gl.position); O.toz(gl.position, 26, 2.2, CAMUR); gl.visible = false; kab.visible = false; O.kaldir(O.col, eng); msg('Goliath patlatıldı! Yol açık', 2.8); for (const n of O.S.zincir.adim.nokta) n.bitti = true; } }, nokta: [{ p: kp, r: 2.3, dy: .6, yap: hemen => { if (!hemen) { O.kivilcim(kp, 12, 3); msg('Kablo koptu: 60 kiloluk yük artık patlatılamaz', 3); } } }] },
      { t: 'git', ad: 'Ahıra ulaş', s: 170, yer: O.yol(172, 2), kayit: kayit(O, 112, 1) },
    ],
  };
}
/** Ahır: yedek Goliath'lar */
function ahir(O) {
  const N = [[-4, .1, -5], [4, .1, 1]].map(q => bos(O, ...q)), g = N.map((p, i) => koy3(O, 0, p, O.B.a + [.4, 2.4][i], [.45, .75, .55])), c = g.map((q, i) => O.canta(A.copy(N[i]).setY(N[i].y + .53).clone(), O.B.a + i)), k = bos(O, 0, 3.5, 4), m = koy3(O, 4, k, O.B.a, [.3, .3, .4]), ses = sarsinti(O, 3, 3); void m; void ses;
  const d = dusen(O, 'tahta', [[-3, .1, -4], [3, .1, 2], [0, .1, -1]].map(q => bos(O, ...q)), 3, { n: 6, k: 1.2, ara: .2 });
  return { olay: { ambar: { sure: 9, bas: hemen => { if (!hemen) msg('Fitil 5 saniye: üst kata, samanlık kapısına çık!', 3); }, an: [[5, () => { for (const [i, q] of g.entries()) { q.visible = false; c[i].kalk(); O.patla(A.copy(N[i]).setY(N[i].y + .5).clone(), 1.7, { hasar: 260, r: 5.5 }); O.toz(N[i], 18, 1.5, 0x8a7a60); } sfx.carpma(N[0]); O.sars(N[0], 1.5); }]], kare: (t, dt) => d.kare(t - 5.1, dt), son: hemen => { for (const [i, q] of g.entries()) { q.visible = false; c[i].kalk(); O.ates(N[i], { k: .8, r: .7 }); } if (!hemen) msg('Goliath deposu yok edildi', 2.6); } } },
    adim: [
      { t: 'isle', ad: 'Goliath’lara patlayıcı koy', duyur: 'Ahır Goliath deposu olarak kullanılıyor: ikisine de patlayıcı yerleştir', yazi: 'Patlayıcıyı kur', tut: 1.8, nokta: N.map((p, i) => ({ p, r: 2.4, dy: .9, yap: hemen => { if (!hemen) c[i].tak(); } })) },
      { t: 'isle', ad: 'Kumanda hattını kes', duyur: 'Samanlıktaki kumanda telefonunu sustur, patlamadan önce yukarı çık', yazi: 'Hattı kes', tut: 1.4, nokta: [{ p: k, r: 2.3, dy: .8, yap: hemen => { if (!hemen) O.kivilcim(k, 10, 3); } }] },
      { t: 'bekle', ad: 'Patlama geliyor: samanlıkta kal', olay: 'ambar', yer: k, dy: 1.6, bas: O => O.baslat('ambar') },
    ] };
}

/* ---------- 3. Alman siperleri: mühimmat ve bataklığa kayan tank ---------- */
function alman(O) {
  O.agda = true; const { W } = O, N = [38, 96].map((s, i) => { const l = i ? 1.7 : -1.7, p = yolBos(O, s, l * .5), g = koy3(O, 7, O.yol(s, l), O.aci(s) + PI / 2 * (i ? -1 : 1), [.46, .28, .45]), g2 = koy3(O, 7, O.yol(s + 1.1, l), O.aci(s) + PI / 2 * (i ? -1 : 1) + .2, [.46, .28, .45]), c = O.canta(O.yol(s + .5, l * .8, .36), O.aci(s)); return { p, g, g2, c, s }; });
  const tank = yolArac(O, 'panzer4', { s: 206 }), cy = tank.c.y1, T = 8, BS = 164, BL = 4.6, ml = golet(O, BS, BL, 7.5, 4.2, { renk: 0x8a745a, doku: 'camur', puruz: .3, opak: 1, yansi: .3, y: .05 }), tp = yolBos(O, BS + 1.6, BL - 2.7); ml.git(1); tank.git(206, 0); tank.g.visible = false; tank.c.y1 = -99; let aT = 3, sus = true;
  const poz = (t, dt) => { const u = Math.min(1, t / T), k = yum((t - T * .72) / (T * .4)), b = yum((t - T) / 3); tank.git(206 - (206 - BS) * u, .4 + (BL - .4) * k, .34 * k * (1 - .4 * b), t < T ? dt : 0); tank.g.position.y -= .52 * b; tank.g.rotation.z += -.13 * b; tank.g.rotation.x += .07 * b; tank.g.updateMatrixWorld(true); for (const q of tank.m) O.tasi(q); if (dt && t < T) tank.ez(); if (dt && t > T - .4 && t < T + 4) for (const g of [-1, 1]) for (let i = 0; i < 2; i++) { C.set(g * 1.4, .5, -3.2).applyMatrix4(tank.g.matrixWorld); particle(C, { color: 0x4a3c2c, size: .16, life: 1, a: 1, vx: rand(-2, 2), vy: rand(3, 7), vz: rand(-2, 2), g: 10 }); } };
  O.her = dt => { if (sus || O.S.icerde || (aT -= dt) > 0) return; aT = rand(3.6, 5); const c = nerede(O), n = C.set(0, 1.9, 4.6).applyMatrix4(tank.g.matrixWorld).clone(); if (c.s < 112 || c.s > BS - 4) return; const h = O.yol(clamp(c.s + rand(-3, 6), 114, BS - 9), clamp(c.l + rand(-4, 4), -9, 9), .4); topAt(O, n, h, 1); if (h.distanceTo(camera.position) < 3) hurt(12); };
  return {
    olay: {
      cephane: { sure: 5.4, bas: hemen => { if (!hemen) msg('Fitiller yanıyor: siperden çık!', 2.6); }, an: N.map((q, i) => [3.4 + i * .7, () => { const p = O.yol(q.s, 0, .5); O.patla(p, 2, { hasar: 240, r: 6 }); O.toz(p, 20, 1.8, CAMUR); O.kivilcim(p, 60, 11); sfx.carpma(p); O.sars(p, 1.3); }]), kare: t => { N.forEach((q, i) => { if (t > 3.4 + i * .7) { q.g.visible = q.g2.visible = false; q.c.kalk(); } }); }, son: () => { for (const q of N) O.ates(O.yol(q.s, 1.6, .1), { k: .8, r: .6 }); } },
      batak: { sure: T + 4, bas: hemen => { tank.g.visible = true; if (!hemen) msg('Panzer yaklaşıyor!', 2.4); }, an: [[T - .6, () => { sfx.inilti(tank.g.position, 2, 1); msg('Yoldan çıktı: bataklığa saplanıyor!', 3); }], [T + 2.4, () => msg('Topu hâlâ çalışıyor. Yanından dolan ve termit koy', 3.4)]], kare: poz, son: () => { poz(99, 0); tank.c.y1 = cy; sus = false; O.yolAgi(); shadowDirty(); } },
      termit: { sure: 4.5, bas: () => { sus = true; }, an: [[1.4, () => { sfx.su(tank.g.position, 2.4, 1); O.kivilcim(C.set(0, 1.7, -2.6).applyMatrix4(tank.g.matrixWorld).clone(), 90, 6); }], [3.2, () => { const p = C.copy(tank.g.position).setY(tank.g.position.y + 1.9).clone(); O.patla(p, 2.2, { hasar: 200, r: 6 }); sfx.carpma(p); O.sars(p, 1.3); msg('Tank yanıyor. Aprilia’nın yolu açık', 3); }]], kare: (t, dt) => { if (dt && t < 3.2 && t > .8) for (let i = 0; i < 3; i++) particle(C.set(rand(-.2, .2), 1.75, -2.6 + rand(-.2, .2)).applyMatrix4(tank.g.matrixWorld), { color: 0xfff0c0, hdr: 6, size: .12, life: .7, kind: 2, vx: rand(-3, 3), vy: rand(2, 6), vz: rand(-3, 3), g: 9 }); }, son: () => { sus = true; O.ates(new V3(0, 1.8, -2), { ust: tank.g, k: 1.7, r: .9, duman: 2.8 }); O.ates(new V3(.2, 2.3, 0), { ust: tank.g, k: 1.1, r: .5, duman: 1.4 }); } },
    },
    adim: [
      { t: 'isle', ad: 'Siperdeki mühimmata fitil bağla', duyur: 'Alman siperinde iki mühimmat yığını var: fitilleri bağla', yazi: 'Fitili bağla', tut: 1.8, nokta: N.map(q => ({ p: q.p, r: 2.2, dy: .9, yap: hemen => { if (!hemen) q.c.tak(); } })) },
      { t: 'git', ad: 'Siperden çık', s: 116, yer: O.yol(119, 0), kayit: kayit(O, 92) },
      { t: 'bekle', ad: 'Mühimmat patlıyor', olay: 'cephane', yer: O.yol(130, 0), dy: 1, bas: O => O.baslat('cephane') },
      { t: 'bekle', ad: 'Panzer geliyor: siper al', olay: 'batak', yer: O.yol(BS, BL, 2), dy: 2, kayit: kayit(O, 119), bas: O => O.baslat('batak') },
      { t: 'isle', ad: 'Saplanan tankın motoruna termit koy', duyur: 'Tank çamurda kaldı: yanından dolan, motor kapağına termit bırak', yazi: 'Termiti koy', tut: 1.7, kayit: kayit(O, 122, -5), nokta: [{ p: tp, r: 2.9, dy: 1.6 }] },
      { t: 'bekle', ad: 'Termit yanıyor: uzaklaş', olay: 'termit', yer: O.yol(BS + 22, 0, 1), dy: 2, bas: O => O.baslat('termit') },
    ],
  };
}
/** Aprilia kulesi: haber verilir, kule tutulur, sonra damdan çekilinir */
function aprilia(O) {
  const t = bos(O, -3, 3.5, -3), g = O.nesne(4, t, O.B.a + .4), k = bos(O, 1, 6.9, 0), sar = sarsinti(O, 2.2, 3); O.isikla(g); O.engel(t, .5, .4, O.B.a + .4, 0, .9); O.kati(g.children[0]); let dT = 1;
  return { olay: {}, adim: [
    { t: 'isle', ad: 'Binaların alındığını bildir', duyur: 'Aprilia’nın kulesindesin: ikinci kattaki telsizden haber ver', yazi: 'Çağrı yap', tut: 2.2, ses: () => sfx.mors(), nokta: [{ p: t, r: 2.5, dy: 1.1 }] },
    { t: 'savun', ad: 'Üçüncü katı tut', duyur: 'Karşı taarruz başladı: takviye için zaman kazan', sure: 22, r: 7, yer: k, kayit: { x: t.x, z: t.z, y: t.y, a: O.B.a }, kare: (O, dt) => { sar(dt); if ((dT -= dt) < 0) { dT = 6; const q = O.S.squad; q.dalga(q.ilerleme()); } }, son: () => msg('Binalar elde tutulamayacak: damdan geri çekil', 3.6) },
  ] };
}

export const dis = [siperler, tarafsiz, alman], ic = [podere, ahir, aprilia];
