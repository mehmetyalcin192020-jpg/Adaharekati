/* Ardenler'in canlı olayları ve görevleri. Tarihte olanlar: tilki çukurlarının üstünü kütükle örtmek, ağaç tepelerinde patlayan mermiler ve devrilen ağaçlar, 23 Aralık'ta paraşütle atılan ilaç ve cephane,
   Bastogne köylülerinin kar kıyafeti için verdiği çarşaflar, kiliselere ve mahzenlere taşınan yaralılar, 13 Ocak'ta Foy'a yapılan taarruz ve Speirs'in köyün içinden I Bölüğüne koşusu, yakıtsız kalan Alman tankları.
   Kurgu olanlar: donmuş göl ve buza gömülen tank, kulenin devrildiği an, yakıt deposu çiftliği. Oyun aralık ve ocak günlerini birleştirir */
import * as THREE from 'three';
import { P } from '../state.js';
import { camera, shadowDirty } from '../scene.js';
import { sfx } from '../audio.js';
import { msg, hurt } from '../game.js';
import { particle } from '../effects.js';
import { rand, clamp } from '../utils.js';
import { yum, kayit, yuz, bos, yolBos, nesne2, nesne3, esya, koy3, golet, sarsinti, yolArac, topAt } from './ortak_olay.js';

const V3 = THREE.Vector3, PI = Math.PI, A = new V3(), C = new V3(), KAR = 0xe4eaf2;
const nerede = O => O.W.path.project(camera.position.x, camera.position.z, O.S.s, {});

/* ---------- 1. Bois Jacques: ağaçlarda patlayan mermiler ---------- */
function orman(O) {
  O.agda = true; const { W } = O, FS = 39, FL = 2.4, a = O.aci(FS), f = O.yol(FS, FL), c0 = yolBos(O, FS, FL);
  /* tilki çukuru: iki yanı kütük ve torba, üstü sonradan kütükle örtülür */
  const yan = O.kutu('tahta', [...[-1, 1].flatMap(g => [0, .3, .6, .9, 1.2, 1.5].map((y, i) => [.3, .3, 3.2, g * 1.55 + (i % 2) * .05, y, 0, .02 * g * (i % 3), [0x9a8468, 0x8a765c, 0xa89070][i % 3]])), [.34, .34, .34, 0, 0, 0, 0, 0x7a684e]].slice(0, 12)); O.koy(yan, f, a); O.isikla(yan); O.kati(yan, null, 'wood'); for (const g of [-1, 1]) O.engel(O.yol(FS, FL + g * 1.55), .2, 1.6, a, 0, 1.8); const kar = O.kutu('kar', [[.5, .16, 3.3, -1.55, 1.78, 0, 0, 0xffffff], [.5, .16, 3.3, 1.55, 1.78, 0, 0, 0xffffff]]); O.koy(kar, f, a); O.isikla(kar);
  const cat = [0, 1].map(k => { const g = O.kutu('tahta', Array.from({ length: 5 }, (_, i) => [3.7, .27, .28, rand(-.08, .08), 1.84, (k ? -1.5 : .1) + i * .31, rand(-.03, .03), [0xa08a6c, 0x8c785c, 0xb09878][i % 3]])); O.koy(g, f, a); O.isikla(g); g.visible = false; return g; }), yig = [[FS - 3.4, 5.4], [FS + 3.6, 5]].map(([s, l], i) => { const p = yolBos(O, s, l - 1), g = O.kutu('tahta', Array.from({ length: 6 }, (_, j) => [2.6, .27, .28, rand(-.1, .1), (j / 3 | 0) * .27, (j % 3) * .3 - .3, 0, [0xa08a6c, 0x8c785c, 0xb09878][j % 3]])); O.koy(g, O.yol(s, l), O.aci(s) + [.2, -.3][i]); O.isikla(g); return { p, g }; });
  /* devrilecek çamlar: [s, l, yönü (0: sağa, PI: sola), boy, model, patlama anı] */
  const ag = [[66, -8.2, .25, 1.15, 1, 3], [73, 8.6, PI + .3, 1.2, 2, 4.4], [78, -8.6, -.2, 1.25, 2, 5.6], [86, 8.2, PI - .25, 1.1, 1, 6.8], [90, -7.6, .1, 1.05, 1, 8]].map(([s, l, y, sc, m, t]) => { const g = O.model('cam' + m, {}), p = O.yol(s, l), h = new THREE.Box3().setFromObject(g).max.y * sc, an = O.aci(s) + PI / 2 + y, k = O.kutu('tahta', Array.from({ length: 7 }, (_, i) => [.12, rand(.35, .95), .1, Math.cos(i * .9) * .15, 0, Math.sin(i * .9) * .15, i * .9, 0xe0c8a0, rand(-.16, .16), rand(-.16, .16)])); g.scale.setScalar(sc); O.koy(k, p, 0); k.visible = false; O.koy(g, p, an); const e = O.engel(p, .35, .35, 0, 0, 4); return { g, p, h, an, k, s, l, t, e, u: 0 }; });
  const dev = (q, t) => { const u = clamp((t - q.t - .25) / 2.1, 0, 1), y = u * u * (1 - .0) - (u >= 1 ? .03 * Math.exp(-(t - q.t - 2.35) * 3) * Math.abs(Math.sin((t - q.t) * 6)) : 0); q.k.visible = u > 0; O.koy(q.g, A.set(q.p.x, q.p.y + .45 * Math.min(1, u * 3), q.p.z), q.an, y * (PI / 2 - .06), 0); };
  for (const q of ag) dev(q, 0);
  /* paraşütle inen ilaç */
  const il = [[118, -6], [166, 5.4]].map(([s, l], i) => { const p = yolBos(O, s, l), g = koy3(O, 3, p, O.aci(s) + [.4, -.8][i], [.37, .24, .4]), c = nesne2(O, 8); O.koy(c, O.yol(s + 2.6, l + (i ? 1.8 : -1.8), .02), i * 2); c.scale.set(1.05, .07, 1.05); c.updateMatrixWorld(true); for (const m of c.children) m.material.side = THREE.DoubleSide; O.isikla(c); return { p, g }; });
  let cT = 0; const icerde = () => { const c = nerede(O); return Math.abs(c.s - FS) < 1.9 && Math.abs(c.l - FL) < 1.6; };
  return {
    olay: { agac: { sure: 12.4, bas: hemen => { if (!hemen) msg('Topçu ateşi! Çukura gir, ağaç tepelerinde patlıyor!', 3.4); },
      an: [...[1, 1.8, 2.4].map(t => [t, () => { const p = O.yol(rand(48, 60), rand(-12, 12), rand(9, 13)); O.patla(p, 1.3); O.kivilcim(p, 40, 12); }]), ...ag.flatMap(q => [[q.t, () => { const p = new V3(q.p.x, q.p.y + q.h * .55, q.p.z); O.patla(p, 1.6); for (let i = 0; i < 40; i++) particle(A.set(p.x + rand(-1, 1), p.y + rand(-1, 1), p.z + rand(-1, 1)), { color: 0xd8b888, size: rand(.04, .1), life: rand(.8, 1.6), a: 1, vx: rand(-9, 9), vy: rand(-6, 6), vz: rand(-9, 9), g: 9 }); O.toz(p, 14, 1.8, KAR); O.kaldir(O.col, q.e); O.sars(p, .9); if (!icerde() && !O.S.icerde && nerede(O).s > 20) { hurt(22); msg('Kıymıklar! Çukurda kal!', 1.6); } }], [q.t + 2.3, () => { for (const k of [.2, .5, .8]) O.toz(A.set(q.p.x + Math.sin(q.an) * q.h * k, q.p.y + .4, q.p.z + Math.cos(q.an) * q.h * k).clone(), 9, 1.7, KAR); sfx.cokme(q.p); O.sars(q.p, .8); const c = nerede(O); if (!O.S.icerde && c.s > 62 && c.s < 94) hurt(200); }]]), [11.6, () => msg('Devrilen çamlar yolu kapattı: sağdaki yan yoldan geç', 3.4)]],
      kare: (t, dt) => { for (const q of ag) dev(q, t); if (dt && (cT -= dt) < 0) { cT = 1.2; sfx.boom(O.yol(rand(20, 110), rand(-40, 40), 8)); } },
      son: () => { for (const q of ag) { dev(q, 99); O.kaldir(O.col, q.e); const L = q.h * .86, n = 5; for (let i = 0; i < n; i++) { const k = (i + .5) / n * L; O.engel(A.set(q.p.x + Math.sin(q.an) * k, q.p.y, q.p.z + Math.cos(q.an) * k).clone(), 1.5 - i * .16, L / n / 2, q.an, 0, 1.9); } } O.yolAgi(); shadowDirty(); } } },
    adim: [
      { t: 'isle', ad: 'Tilki çukurunun üstünü kütükle ört', duyur: 'Almanlar ağaç tepelerini dövüyor: iki kütük yığınını çukurun üstüne taşı', yazi: 'Kütükleri taşı', tut: 2, nokta: yig.map((q, i) => ({ p: q.p, r: 2.4, dy: 1, yap: hemen => { q.g.visible = false; cat[i].visible = true; if (!hemen) O.toz(f, 6, .8, KAR); } })) },
      { t: 'git', ad: 'Çukura gir', yer: c0, r: 1.5, kayit: kayit(O, 30, 0) },
      { t: 'bekle', ad: 'Topçu ateşi: çukurda kal', olay: 'agac', yer: c0, dy: 1, bas: O => O.baslat('agac') },
      { t: 'isle', ad: 'Paraşütle atılan ilacı topla', duyur: 'Bastogne’da ilaç kalmadı. Dün atılan iki sandık ormanda: bul', yazi: 'İlacı al', tut: 1.5, kayit: kayit(O, 44, 5), nokta: il.map(q => ({ p: q.p, r: 2.4, dy: .9, yap: hemen => { q.g.children[0].scale.setScalar(1); if (!hemen) { O.S.ikmal(); msg('Sargı ve morfin alındı', 1.8); } } })) },
    ],
  };
}
/** Foy köy evi: çarşaflar ve mahzendeki telsiz */
function koyevi(O) {
  const N = [[-4, 3.3, 4], [4, 3.3, -4], [-3, .1, -5]].map(q => bos(O, ...q)), c = N.map(p => { const g = esya(O, 5, p, { ry: O.B.a, sandik: false }); g.e.scale.set(.42, .1, .42); g.e.position.y += .02; g.e.updateMatrixWorld(true); return g; }), t = bos(O, 3, -2.7, 0), g = O.nesne(4, t, O.B.a - .4); O.isikla(g); O.engel(t, .5, .4, O.B.a - .4, 0, .9); O.kati(g.children[0]);
  return { olay: {}, adim: [
    { t: 'isle', ad: 'Kar kıyafeti için çarşaf topla', duyur: 'Askerler kar üstünde hedef oluyor. Köylüler çarşaflarını veriyor: üçünü topla', yazi: 'Çarşafı al', tut: 1.1, nokta: N.map((p, i) => ({ p, r: 2.2, dy: .4, yap: () => c[i].al() })) },
    { t: 'isle', ad: 'Mahzendeki telsizden Bastogne’u ara', duyur: 'Mahzene in, ilacın yolda olduğunu bildir', yazi: 'Çağrı yap', tut: 2.2, ses: () => sfx.mors(), nokta: [{ p: t, r: 2.5, dy: 1.1, yap: hemen => { if (!hemen) msg('Teslim çağrısına cevap: “Nuts!” Kuşatma yarılacak', 3.4); } }] },
  ] };
}

/* ---------- 2. Foy: açık tarla, koşu, devrilen çan kulesi ---------- */
function foy(O) {
  O.agda = true; const { W } = O, S0 = 186, e0 = W.edges(S0)[0], a = O.aci(S0), ry = a + PI / 2 - .3, yer = O.yol(S0, e0 - 2.6); yer.y = W.h(S0, e0 - 2.6); const kl = O.yikim('kuleyik', yer, ry, { kiremit: 0x8a929c }), en = O.engel(yer, 2.5, 2.5, ry, 0, 13), kab = new THREE.BoxGeometry(4.8, 13, 4.8).translate(0, 6.5, 0); O.kendi.push(kab); const vk = O.kati(kl.g, kab, 'rock'), T0 = 5.6;
  /* çan: çan katının döşemesiyle birlikte düşer */
  const cn = nesne3(O, 5, { golge: true, yerel: 1 }), Y0 = 9.75; let di = 0; { let b = 1e9; const h = new V3(0, 8.78, 0).applyMatrix4(kl.g.matrixWorld), n = kl.agir.length; for (let i = 0; i < n; i++) { const d = kl.yeri(i, 0, C).distanceTo(h); if (d < b) { b = d; di = i; } } } const d0 = kl.yeri(di, 0, new V3()), can = t => { const p = kl.yeri(di, Math.max(0, t), C), dx = Math.hypot(p.x - d0.x, p.z - d0.z), th = Math.min(1.75, Math.asin(Math.min(1, dx / 9)) * 1.12), yd = Math.max(W.h(S0, 0) + .5, p.y + (Y0 - 8.78) * Math.cos(th)); O.koy(cn, A.set(p.x + Math.sin(ry) * .97 * Math.sin(th), yd, p.z + Math.cos(ry) * .97 * Math.sin(th)).clone(), ry, th, 0); }; can(0); O.isikla(cn);
  const mg = new V3(0, 10.4, 2.3).applyMatrix4(kl.g.matrixWorld), sh = yolArac(O, 'sherman', { s: 116 }), shc = sh.c.y1; sh.git(116, 5, PI); sh.g.visible = false; sh.c.y1 = -99; let ates = true, mT = 5, sis = 0, sT = 0; O.sinir = S0 - 24;
  const DS = 14, dp = yolBos(O, DS, -4), kutu = koy3(O, 7, O.yol(DS + .4, -5.2), O.aci(DS) + .3, [.46, .28, .4]); void kutu; const BS = 124, bp = yolBos(O, BS, -5.6), tel = koy3(O, 4, O.yol(BS + .8, -6.6), O.aci(BS), [.3, .3, .4]); void tel;
  O.her = dt => {
    if (O.S.icerde) return; const c = nerede(O); if (sis > 0 && (sis -= dt, sT -= dt) < 0) { sT = .09; for (let i = 0; i < 3; i++) { const s = rand(34, 108), l = rand(-14, 14); particle(O.yol(s, l, rand(.4, 2.2)), { color: 0xdfe4ea, size: 3.2, grow: 2.4, life: rand(4, 6), a: .3, vx: rand(-.4, .4), vy: rand(.05, .3), vz: rand(-.4, .4), drag: .2 }); } }
    if (ates && c.s > 40 && c.s < S0 - 14 && (mT -= dt) < 0) { mT = rand(2.4, 3.6) * (sis > 0 ? 1.8 : 1); sfx.enemyShot?.(mg); for (let i = 0; i < 5; i++) O.iz(mg, A.copy(camera.position).add(C.set(rand(-2, 2), rand(-1.4, .6), rand(-2, 2))).clone(), 0xffe090, 380); if (!P.low && sis <= 0 && Math.random() < .55) hurt(8); }
  };
  return {
    olay: { kule: { sure: T0 + kl.sure + .5, bas: hemen => { sh.g.visible = true; sh.c.y1 = shc; if (!hemen) msg('Sherman yetişti: kuledeki yuvayı hedef alıyor', 3); }, an: [[3.6, () => { const h = A.copy(yer).setY(yer.y + 8.4).addScaledVector(C.set(Math.sin(ry), 0, Math.cos(ry)), 2.4).clone(); topAt(O, O.yol(sh.s + 4.6, 5, 2.1), h, 1.5); O.toz(h, 14, 1.6, 0xb0a898); O.sars(h, .8); sfx.can(cn.position); ates = false; }], [T0, () => { const h = A.copy(yer).setY(yer.y + 1).addScaledVector(C.set(Math.sin(ry), 0, Math.cos(ry)), 2.4).clone(); topAt(O, O.yol(sh.s + 4.6, 5, 2.1), h, 2.2, { hasar: 200, r: 6 }); O.toz(h, 22, 2, 0xb0a898); O.kivilcim(h, 40, 11); O.sars(h, 1.3); O.kaldir(O.sol, vk); O.kaldir(O.col, en); msg('Kule devriliyor: geri dur!', 2.8); }], [T0 + 1.4, () => { sfx.inilti(yer, 2, .8); sfx.can(cn.position, 1.3); }], [T0 + 3, () => { const d = [Math.sin(ry), Math.cos(ry)]; for (const k of [4, 9, 14, 19]) { const p = new V3(yer.x + d[0] * k, yer.y + .5, yer.z + d[1] * k); O.toz(p, 20, 2.4, k > 12 ? KAR : 0xb0a898); if (k == 14) { sfx.carpma(p); sfx.cokme(p); sfx.can(p, 1.4); O.sars(p, 1.8); } } const c = nerede(O); if (!O.S.icerde && Math.abs(c.s - S0) < 9 && c.l < 7) hurt(200); }], [T0 + 5, () => msg('Kilise kulesi yolu kapattı: sağından geç', 3.2)]],
      kare: (t, dt) => { sh.git(116 + 24 * yum(t / 3.2), 5, PI, t < 3.2 ? dt : 0); if (dt && t < 3.2) sh.ez(3); const u = t - T0; if (u > 0) { kl.oyna(u); can(u); } }, son: hemen => { ates = false; sh.git(140, 5, PI); if (hemen) { O.kaldir(O.sol, vk); O.kaldir(O.col, en); } kl.oyna(99); can(99); O.enkaz(kl, ry); O.sinir = null; O.yolAgi(); shadowDirty(); } } },
    adim: [
      { t: 'isle', ad: 'Sis bombalarını at', duyur: 'Foy’a giden tarla açık ve karla kaplı: önce sis perdesi kur', yazi: 'Sis bombası at', tut: 1.3, ses: p => sfx.pin?.(p), nokta: [{ p: dp, r: 2.4, dy: .9, yap: hemen => { sis = hemen ? 0 : 45; if (!hemen) { sfx.toss?.(); msg('Sis çöküyor: durma, koş!', 2.6); } } }] },
      { t: 'git', ad: 'I Bölüğüne kadar koş', duyur: 'Speirs gibi: Almanların arasından geç, I Bölüğüne ulaş', s: BS - 8, yer: O.yol(BS - 6, -3), kayit: kayit(O, 16, -2) },
      { t: 'isle', ad: 'I Bölüğüne emri ilet', duyur: 'I Bölüğünün telefonunda emri ilet: iki yandan girilecek', yazi: 'Emri ilet', tut: 2, ses: () => sfx.mors(), kayit: kayit(O, BS - 10, -3), nokta: [{ p: bp, r: 2.5, dy: .9 }] },
      { t: 'bekle', ad: 'Kulenin altından uzak dur', olay: 'kule', yer: O.yol(S0 - 10, 0, 6), dy: 2, kayit: kayit(O, BS + 2, -3), bas: O => O.baslat('kule') },
      { t: 'git', ad: 'Yıkılan kulenin sağından kiliseye geç', s: S0 + 12, yer: O.yol(S0 + 14, 5), kayit: kayit(O, 158, 4) },
    ],
  };
}
/** Foy kilisesi: yaralılara ilaç */
function kilise(O) {
  const N = [[-3, .1, 5], [3, .1, 2], [-3, .1, -3], [3, .1, -6]].map(q => bos(O, ...q)), g = N.map((p, i) => koy3(O, 2, A.copy(p).add(C.set(.9 * (i % 2 ? 1 : -1) * Math.cos(O.B.a), 0, -.9 * (i % 2 ? 1 : -1) * Math.sin(O.B.a))).clone(), O.B.a + rand(-.15, .15), [.32, 1.1, .35])), s = N.map((p, i) => { const q = koy3(O, 3, A.copy(g[i].position).add(C.set(Math.sin(O.B.a) * 1.7, 0, Math.cos(O.B.a) * 1.7)).clone(), O.B.a + i); q.scale.setScalar(.8); q.visible = false; q.updateMatrixWorld(true); return q; }), m = N.map(p => O.lamba(A.copy(p).setY(p.y + .5).clone(), { c: 0xffb060, boy: .5 })), sar = sarsinti(O, 5, 4); void m; O.her = dt => { if (O.S.icerde) sar(dt); };
  return { olay: {}, adim: [
    { t: 'isle', ad: 'Yaralılara ilaç ulaştır', duyur: 'Kilise revire dönmüş, ilaç yok: dört sedyeye sargı ve morfin bırak', yazi: 'İlacı bırak', tut: 1.6, nokta: N.map((p, i) => ({ p, r: 2.4, dy: .8, yap: () => { s[i].visible = true; } })) },
  ] };
}

/* ---------- 3. Donmuş göl: buz kırılır, tank batar ---------- */
function gol(O) {
  O.agda = true; const { W } = O, S0 = 64, a = O.aci(S0), BY = .2, cn = [[S0 - 5, -3.2], [S0 + 4, 3.4]].map(([s, l]) => { const p = O.yol(s, l, .17), c = O.canta(p, O.aci(s)); return { ...c, p, s, l }; }), tank = yolArac(O, 'panzer4', { s: 150 }), T = 9.5, su = golet(O, S0, 0, 8.6, 6.6, { renk: 0x04090c, puruz: .12, opak: 1, yansi: .16, y: BY });
  tank.git(150, 0); tank.g.visible = false; tank.c.y1 = -99; const buz = O.W.mat('kar', { map: null, normalMap: null, tint: 0x8fb4c8, roughness: .12, metalness: 0, envMapIntensity: 1.3 });
  /* kırılan buz levhaları */
  const lv = Array.from({ length: 15 }, (_, i) => { const t = i / 15 * PI * 2 + rand(-.1, .1), dis = i % 3 != 2, r = dis ? rand(.82, .98) : rand(.3, .6), g = O.kutu(buz, [[rand(1.8, 3), .3, rand(1.4, 2.4), 0, -.24, 0, rand(-.5, .5), 0xffffff], [rand(1.4, 2.4), .06, rand(1.1, 1.8), 0, .05, 0, rand(-.5, .5), 0xf4faff]]); g.visible = false; const p = O.yol(S0 + Math.cos(t) * r * 8.6, Math.sin(t) * r * 6.6, BY); return { g, p, dis, ry: -t + a, e: dis ? rand(.18, .5) : rand(-.1, .1), f: rand(0, 6), dy: dis ? rand(.02, .16) : -.12 }; });
  const oyna = t => { const k = yum((t - T) / .5); su.git(k); for (const q of lv) { q.g.visible = t > T; const b = Math.exp(-Math.max(0, t - T) * .5), w = Math.sin((t - T) * 3 + q.f) * .3 * b; O.koy(q.g, A.set(q.p.x, q.p.y + q.dy + .5 * b * Math.sin((t - T) * 2.6 + q.f), q.p.z), q.ry, q.e * k + w * .4, w * .5); } };
  const poz = (t, dt) => { const u = clamp(t / T, 0, 1), b = clamp((t - T) / 6.5, 0, 1), s = 150 - (150 - S0) * u; tank.git(s, Math.sin(u * 5) * .6 * (1 - u), .12 * yum(b * 3), t < T ? dt : 0); if (b > 0) { tank.g.position.y -= .4 * yum(b * 4) + 3.4 * b * b; tank.g.rotation.x += -.62 * yum(b * 1.6); tank.g.rotation.z += .2 * yum(b * 2); tank.g.updateMatrixWorld(true); for (const q of tank.m) O.tasi(q); } if (dt && t < T) tank.ez(); };
  const VS = 200, vp = yolBos(O, VS, 3), h = esya(O, 3, vp, { ry: O.aci(VS) }); let sT = 0, bT = 0; O.sinir = null;
  O.her = dt => { if (O.S.icerde || !su.u) return; const c = camera.position; if ((bT -= dt) < 0 && su.ic(c.x, c.z)) { bT = .5; hurt(18); msg('Buzlu su! Kenara çık!', 1); } };
  return {
    olay: { buz: { sure: T + 7, bas: hemen => { tank.g.visible = true; if (!hemen) msg('Panzer buzun üstünden geliyor: kenara çekil!', 3.2); }, an: [[T - 1.6, () => { sfx.inilti(O.yol(S0, 0), 1.4, .8); msg('Buz çatlıyor…', 1.6); }], [T, () => { for (const q of cn) { q.kalk(); O.patla(q.p, 1.9, { hasar: 200, r: 6 }); O.kopuk(q.p, 26, 2.4, 9); O.toz(q.p, 16, 2, KAR); } const p = O.yol(S0, 0); sfx.carpma(p); sfx.su(p, 4, 2.4); O.sars(p, 1.7); }], [T + .8, () => msg('Buz kırıldı: tank batıyor!', 3)], [T + 3, () => { sfx.su(O.yol(S0, 0), 3, 2); sfx.inilti(O.yol(S0, 0), 2.4, 1); }]],
      kare: (t, dt) => { poz(t, dt); oyna(t); if (dt && t > T && (sT -= dt) < 0) { sT = .1; O.kopuk(O.yol(S0 + rand(-3.5, 3.5), rand(-2, 2), .3), 2, 1, 2.4); } }, son: () => { for (const q of cn) q.kalk(); tank.g.visible = false; tank.c.y1 = -99; for (const q of tank.m) O.kaldir(O.sol, q); oyna(99); for (const q of lv) if (q.dis) O.kati(q.g, null, 'rock'); for (const [ds, r] of [[-5.4, 3.6], [-1.8, 5.6], [1.8, 5.6], [5.4, 3.6]]) O.engel(O.yol(S0 + ds, 0), r, 1.8, a, -.2, 1.1); O.yolAgi(); shadowDirty(); } } },
    adim: [
      { t: 'isle', ad: 'Buza patlayıcı yerleştir', duyur: 'Göl donmuş, Panzer buradan geçecek: buza iki patlayıcı yerleştir', yazi: 'Patlayıcıyı kur', tut: 1.9, nokta: cn.map(q => ({ p: q.p, r: 2.3, dy: .7, yap: hemen => { if (!hemen) q.tak(); } })) },
      { t: 'bekle', ad: 'Panzer yaklaşıyor: buzdan uzaklaş', olay: 'buz', yer: O.yol(S0, 0, 1), dy: 1.4, kayit: kayit(O, 40, 9), bas: O => O.baslat('buz') },
      { t: 'git', ad: 'Kırılan buzun kenarından dolan', duyur: 'Deliğin çevresinden dolanıp kontrol noktasına ulaş', s: 112, yer: O.yol(114, 0), kayit: kayit(O, 44, 10) },
      { t: 'isle', ad: 'Kontrol noktasındaki evrakı al', duyur: 'Almanlar Amerikan üniforması giyen birlikler kullanıyor: parola listesini bul', yazi: 'Listeyi al', tut: 1.5, kayit: kayit(O, 150), nokta: [{ p: vp, r: 2.4, dy: .9, yap: () => h.al() }] },
    ],
  };
}
/** Yakıt deposu: bidonlar devrilir, depo ateşe verilir */
function depo(O) {
  const N = [[-4, -2.7, 5], [4, .1, -5], [-4, 3.3, 3]].map(q => bos(O, ...q)), g = N.map((p, i) => koy3(O, 8, A.copy(p).add(C.set(.5, 0, 0)).clone(), O.B.a + i * 2, [.42, .24, .5])), f = N.map((p, i) => [O.ates(A.copy(p).setY(p.y + .05).clone(), { k: .9, r: .8, on: false }), O.ates(A.copy(p).add(C.set(rand(-1.4, 1.4), .05, rand(-1.4, 1.4))).clone(), { k: .7, r: .7, on: false }), i]), l = N.map(p => O.lamba(A.copy(p).setY(p.y + .8).clone(), { c: 0xff8030, boy: 5, on: false })); let bT = 0;
  O.her = dt => { if (!O.S.icerde || !O.olay.yangin.t) return; const c = camera.position; if ((bT -= dt) < 0) { bT = .6; for (const q of f) if (q[0].on && Math.hypot(q[0].p.x - c.x, q[0].p.z - c.z) < 1.3 && Math.abs(q[0].p.y - P.y + 1.7) < 1.4) { hurt(12); msg('Alevlerden uzaklaş!', .9); } } };
  return { olay: { yangin: { sure: 40, bas: () => { for (const [i, q] of f.entries()) { q[0].on = q[1].on = true; l[i].on = true; } }, an: [[.2, () => { O.patla(A.copy(N[1]).setY(N[1].y + .5).clone(), .9); }], [9, () => O.patla(A.copy(N[0]).setY(N[0].y + .6).clone(), 1.6)], [20, () => O.patla(A.copy(N[1]).setY(N[1].y + .6).clone(), 1.8)]], kare: t => { for (const q of f) { q[0].k = .9 + t * .04; q[0].r = .8 + t * .03; q[1].k = .7 + t * .03; } } } },
    adim: [
      { t: 'isle', ad: 'Yakıt bidonlarını devir', duyur: 'Panzerler yakıtsız: burası son depoları. Üç kattaki bidonları devir', yazi: 'Bidonları devir', tut: 1.5, ses: p => { sfx.kur(p); sfx.su(p, 1.6, .7); }, nokta: N.map((p, i) => ({ p, r: 2.4, dy: .8, yap: () => { g[i].rotation.z = 1.45; g[i].position.y += .1; g[i].updateMatrixWorld(true); } })) },
      { t: 'kac', ad: 'Depo yanıyor: samanlık kapısına koş', duyur: 'Yakıt tutuştu: 40 saniyede samanlık kapısına ulaş!', sure: 40, olay: ['yangin'], bas: O => O.baslat('yangin'), patla: O => { for (const p of N) O.patla(A.copy(p).clone(), 2.4); } },
    ] };
}

export const dis = [orman, foy, gol], ic = [koyevi, kilise, depo];
