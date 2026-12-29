/* Saint-Nazaire'in canlı olayları ve görevleri. Tarihte olanlar: Campbeltown'ın 01.34'te havuz kapağına bindirmesi, nehirde yanan motorlu
   botlar, pompa ve sarma binalarının sabote edilmesi, toplanma, öğle vakti patlayan gemi ve havuza dolan su.
   Kurgu olanlar: yük gemisinin batırılması, istasyondaki lokomotif, üsteki telsiz (oyun bağlantısı için) */
import * as THREE from 'three';
import { Sahne } from '../olay.js';
import { G, P } from '../state.js';
import { scene, camera, setMood, shadowDirty } from '../scene.js';
import { sea } from '../sea.js';
import { sfx } from '../audio.js';
import { msg, hurt } from '../game.js';
import { particle, setLit } from '../effects.js';
import { rand, clamp } from '../utils.js';
import { yum, kayit, yuz, perde } from './ortak_olay.js';

const V3 = THREE.Vector3, PI = Math.PI, SU = -.55, A = new V3(), C = new V3();
/* ---------- gemi: ön yarısı ve kıçı ---------- */
function campbeltown(O) {
  const g = new THREE.Group(), o = { yerel: 1, golge: false, renk: 0x8a8f92 }, on = O.model('gemi', { ...o, kop: true }), bas = O.model('gemibas', o), kic = O.model('gemikic', o); g.add(on, bas, kic); O.g.add(g); const M = [];
  on.traverse(m => { if (!m.isMesh) return; const q = m.geometry, z = q.attributes.position, I = q.index.array, a = [], b = []; for (let i = 0; i < I.length; i += 3) (Math.max(z.getZ(I[i]), z.getZ(I[i + 1]), z.getZ(I[i + 2])) < 18.6 ? a : b).push(I[i], I[i + 1], I[i + 2]); q.setIndex([...a, ...b]); M.push([q, a.length]); });
  /** 0: burun sağlam, 1: ezilmiş. Sağlam burun kısalır, yarı yolda yırtılmış olanla yer değişir (kıvılcım ve toz altında) */
  const ez = k => { const e = k >= .5; for (const [q, n] of M) q.setDrawRange(0, e ? Infinity : n); bas.visible = !e; bas.scale.set(1 + k * .14, 1, 1 - k * .55); bas.position.z = 17.6 * k * .55; bas.updateMatrixWorld(true); }; ez(0);
  return { g, on, kic, ez, y: SU, rx: 0, rz: 0, koy(x, z, ry) { O.koy(g, A.set(x, this.y, z), ry, this.rx, this.rz); } };
}
/** nehirdeki motorlu bot: s, l yerinde, ry pruvasının yola göre yönü */
function bot(O, s, l, ry) {
  const g = O.model('mlbot', { yerel: 1, golge: false, renk: 0x9a9ea0 }), p = O.yol(s, l), a = O.aci(s) + PI + ry; p.y = SU; O.koy(g, p, a); const y = { g, p, a, ates: [], yag: [] };
  y.yak = () => { y.ates.push(O.ates(new V3(0, 1.7, -5), { ust: g, k: 1.5, r: 1.5, hiz: 1.1, min: SU - .1 }), O.ates(new V3(0, 2.6, 2.4), { ust: g, k: 1.1, r: 1, min: SU - .1 })); for (const [x, z, r] of [[6, -3, 3], [-5, 5, 3.6], [2, -15, 4]]) y.yag.push(O.ates(new V3(p.x + x, SU + .05, p.z + z), { k: .8, r, hiz: .9, duman: .7 })); };
  y.kare = (t, yon = 1) => { const k = yum(t / 44), d = yum((t - 4) / 40); O.koy(g, A.set(p.x, SU + Math.sin(O.t * 1.1 + s) * .06 * (1 - k) - 3.6 * d, p.z), a, -.17 * d, yon * (.1 * k + .42 * d)); };
  return y;
}

/* ---------- 1. Normandie havuzu ---------- */
function havuz(O) {
  const { W } = O, gemi = campbeltown(O), L = -23, SON = 150, T = 20;
  const yer = S => { const b = W.path.at(S + 24, L, {}), k = W.path.at(S - 70, L, {}), d = Math.hypot(b.x - k.x, b.z - k.z), x = (b.x - k.x) / d, z = (b.z - k.z) / d; return { x: b.x - x * 24, z: b.z - z * 24, dx: x, dz: z, ry: Math.atan2(x, z) }; };
  const son = yer(SON), burun = new V3(), hedefG = new V3(), kare = t => {
    const S = t < T ? SON - 6.1 - 10 * (T - t) : SON - 6.1 * (1 - clamp((t - T) / 1.2, 0, 1)) ** 2, q = yer(S), v = yum((t - T) / 1.6), dal = 1 - v; gemi.y = SU + v * 1.05 + Math.sin(t * .9) * .07 * dal; gemi.rx = -.035 * v + Math.sin(t * .8) * .006 * dal; gemi.rz = .025 * v + Math.sin(t * .6) * .012 * dal; gemi.koy(q.x, q.z, q.ry); burun.set(q.x + q.dx * 27, 4, q.z + q.dz * 27); hedefG.set(q.x + q.dx * 8, 6, q.z + q.dz * 8); return q;
  }; kare(0); gemi.g.visible = false;
  { /* havuz kapağı ve yanındaki beton ayak */ const g = new THREE.Group(); O.g.add(g); O.kutu('sac', [[23, 9, 5, 0, -6, 27, 0, 0x6b6a62]], { ust: g, golge: false }); O.kutu('pas', [...Array(9)].map((_, k) => [.3, 8.6, .3, (k - 4) * 2.4, -6, 24.4, 0, 0xffffff]), { ust: g, golge: false }); O.kutu('beton', [[34, 10, 10, 28, -7.6, 27, 0, 0xa8a49a], [10, 9.4, 46, 17, -7.6, 53, 0, 0xa8a49a]], { ust: g, golge: false }); O.koy(g, A.set(son.x, 0, son.z), son.ry); }
  const b1 = bot(O, 34, -33, .2), b2 = bot(O, 74, -50, -.5), b3 = bot(O, 128, -58, .9); b3.yak(); b3.kare(13);
  const batir = (b, yon) => ({ sure: 46, kare: t => b.kare(t, yon), bas: hemen => { b.yak(); if (hemen) return; O.patla(A.copy(b.p).setY(2), 1.5); }, an: [[1.4, () => O.patla(A.copy(b.p).setY(1.6), 1)], [3, () => sfx.inilti(b.p, 3)], [17, () => { O.patla(A.copy(b.p).setY(.6), 1.2); sfx.inilti(b.p, 3); }]], son: () => { for (const q of b.ates) q.on = false; for (const q of b.yag) { q.k = .55; q.r *= 1.2; } } });

  /* ışıldaklar: biri panodan sönebilir */
  const h1 = O.huzme(O.yol(96, W.edges(96)[1] + 9, 1.9)), h2 = O.huzme(O.yol(207, W.edges(207)[1] + 12, 8)), hed = new V3(); let sonuk = false;
  const pano = O.nesne(1, O.yol(52, 10.55), yuz(O, 52, 1)); O.engel(O.yol(52, 10.6), .45, .25, yuz(O, 52, 1), 0, 2); O.kati(pano.children[0]);

  /* 88'lik: nehre ateş eder */
  const TS = 214, top = O.model('flak88', {}), tp = O.yol(TS, 2.6), ta = O.aci(TS) - PI / 2; O.koy(top, tp, ta); top.children.forEach(m => O.kati(m)); O.engel(tp, 1.5, 1.7, ta, 0, 1.6); const namlu = new V3(-Math.cos(O.aci(TS)) * 3.4, 1.9, Math.sin(O.aci(TS)) * 3.4).add(tp), canta = O.canta(O.yol(TS - 1.9, 3.4), .4); let susturuldu = false, topT = 3, izT = 0, izN = 0;

  /* vinç: sarsıntıyla rıhtımın üstüne devrilir, bomu yere değince katlanır */
  const VS = 194, VL = 13.6, vinc = O.model('vinc2', { yerel: 1, kop: true }), va = O.aci(VS) - PI / 2, vp = O.yol(VS, VL), bag = new THREE.Group(); O.g.add(bag); bag.add(vinc); vinc.position.set(0, 0, -4.2); O.koy(bag, vp, va); const vm = []; vinc.traverse(m => { if (m.isMesh) vm.push([m, m.geometry.attributes.position.array.slice()]); });
  const devir = t => { const u = clamp(t / 2.9, 0, 1), th = 1.43 * (u < 1 ? u ** 2.7 : 1) + (t > 2.9 ? -.03 * Math.exp(-(t - 2.9) * 3) * Math.abs(Math.sin((t - 2.9) * 8)) : 0); bag.rotation.set(th, va, 0, 'YXZ'); bag.updateMatrixWorld(true); const f = Math.max(0, th - 1.17) * 1.18; if (f || devir.f) { devir.f = f; const c = Math.cos(f), n = Math.sin(f); for (const [m, p] of vm) { const q = m.geometry.attributes.position; for (let i = 0; i < p.length; i += 3) { const y = p[i + 1] - 9.6, z = p[i + 2] - 1.7; if (z > .12 && y > z * .5 - .2 || p[i + 2] > 5) { q.array[i + 1] = 9.6 + y * c + z * n; q.array[i + 2] = 1.7 + z * c - y * n; } } q.needsUpdate = true; } } };
  const vincYere = () => { for (const [m] of vm) { m.geometry.computeBoundingSphere(); O.kati(m); } O.engelAg(bag); O.yolAgi(); O.sinir = null; shadowDirty(); };
  O.sinir = 172;

  O.her = dt => {
    const h = gemi.g.visible ? hedefG : hed.set(b1.p.x + Math.sin(O.t * .35) * 26, 0, b1.p.z + Math.cos(O.t * .27) * 22); h1.bak(h); h2.bak(gemi.g.visible ? hedefG : A.set(b3.p.x + Math.sin(O.t * .3) * 20, 0, b3.p.z)); if ((izT -= dt) < 0) { izT = rand(.09, .22) * (gemi.g.visible && !O.bitti('carpma') ? 1 : 3.4); const g = gemi.g.visible ? hedefG : [b1, b2, b3][izN++ % 3].p; if (Math.random() < .7) { const s = [70, 120, 175, 225][Math.random() * 4 | 0]; O.iz(O.yol(s, W.edges(s)[1] + 16, rand(5, 11)), C.set(g.x + rand(-12, 12), rand(0, 7), g.z + rand(-12, 12))); } else O.iz(C.set(g.x, 4, g.z), O.yol(rand(80, 220), W.edges(150)[1] + 14, rand(4, 14)), 0xff6a50); }
    if (!susturuldu && (topT -= dt) < 0) { topT = rand(3.4, 4.8); const g = (gemi.g.visible ? hedefG : b2.p), d = namlu.distanceTo(camera.position); O.iz(namlu, C.set(g.x + rand(-6, 6), rand(0, 5), g.z + rand(-6, 6)), 0xffe0a0, 320); for (let i = 0; i < 6; i++) particle(namlu, { color: 0xffb050, hdr: 5, size: 1.1, grow: 4, life: .16, a: .8, vx: rand(-3, 3), vy: rand(-1, 2), vz: rand(-3, 3) }); sfx.enemyShot(namlu, 'tufek'); sfx.boom(namlu); if (d < 40) P.shake = Math.max(P.shake, .25); O.kopuk(C.setY(SU), 6, 1.5, 5); }
  };
  let mT = 0, dT = 0;
  return {
    olay: {
      bot1: batir(b1, 1), bot2: batir(b2, -1),
      carpma: { sure: T + 7, bas: () => { gemi.g.visible = true; },
        an: [[.2, () => { sfx.duduk(burun); msg('Campbeltown havuz kapağına geliyor!', 3); }], [9, () => sfx.duduk(burun)], [T, () => { sfx.carpma(burun); O.sars(burun, 1.6); O.kivilcim(burun, 90, 14); O.patla(burun, 1.1); }], [T + .5, () => { sfx.inilti(burun, 4, 1.3); O.kivilcim(burun, 60, 10); O.toz(burun, 26, 2.2, 0x6a6660); }], [T + 1.1, () => { O.kivilcim(burun, 40, 8); O.sars(burun, 1); }], [T + 1.7, () => { sfx.inilti(vp, 3, 1.2); msg('Vinç devriliyor!', 2.4); }], [T + 4.6, () => { const p = O.yol(VS, 1); sfx.carpma(p); O.sars(p, 1.5); for (const l of [9, 4, 0, -5, -9]) { O.toz(O.yol(VS, l), 9, 1.3); O.kivilcim(O.yol(VS, l, .4), 16, 7); } if (Math.abs(O.S.s - VS) < 6 && !O.S.icerde) hurt(90); }]],
        kare: (t, dt) => { const q = kare(t); if (t > T) gemi.ez(clamp((t - T) / 1.1, 0, 1)); if (t > T + 1.7) devir(t - T - 1.7); if (!dt) return; if ((mT -= dt) < 0 && t < T) { mT = .85; sfx.makine(burun); } if ((dT -= dt) < 0 && t < T + .8) { dT = .05; for (const s of [-1, 1]) { O.kopuk(C.set(q.x + q.dx * 29 + s * 1.5 * q.dz, SU, q.z + q.dz * 29 - s * 1.5 * q.dx), 1, 1.2, 3.4); O.kopuk(C.set(q.x + q.dx * 6 + s * 5 * q.dz, SU, q.z + q.dz * 6 - s * 5 * q.dx), 1, .9, 1.4); } O.kopuk(C.set(q.x - q.dx * 71, SU, q.z - q.dz * 71), 2, 1.8, 2.4); } if (Math.random() < dt * 5 && t < T + 3) { const k = rand(-50, 20); O.kivilcim(C.set(q.x + q.dx * k + 4.6 * q.dz, rand(1, 6), q.z + q.dz * k - 4.6 * q.dx), 6, 6); } },
        son: () => { gemi.ez(1); devir(9); vincYere(); for (const [x, y, z, k] of [[1.5, 4.4, 17, 1.5], [-1.4, 4.8, 6, 1.2], [.6, 5, -12, 1.3], [-1.6, 3.4, -40, 1]]) O.ates(new V3(x, y, z), { ust: gemi.g, k, r: 1 }); } },
      top: { sure: 5.6, bas: () => { canta.tak(); }, an: [[4.5, () => { susturuldu = true; O.patla(A.copy(tp).setY(tp.y + 1), 1.6, { hasar: 260, r: 9 }); sfx.carpma(tp); }]], kare: t => { const k = yum((t - 4.5) / .7); if (k) O.koy(top, A.copy(tp).setY(tp.y + .1 * k), ta + .3 * k, .1 * k, .32 * k); }, son: () => { susturuldu = true; canta.kalk(); O.ates(new V3(0, 1, 0), { ust: top, k: 1, r: .7 }); O.sol.filter(q => q.bag?.parent == top).forEach(q => O.tasi(q)); shadowDirty(); } },
    },
    adim: [
      { t: 'git', ad: 'Rıhtım boyunca ilerle', duyur: 'Rıhtıma çıktın. Botlar nehirde yanıyor!', s: 40, yer: O.yol(42, 2), olay: ['bot1'], bas: O => O.baslat('bot1') },
      { t: 'isle', ad: 'Işıldağın elektriğini kes', yazi: 'Şalteri indir', tut: 1.8, nokta: [{ p: O.yol(52, 10.3, 1.2), dy: .9, yap: hemen => { sonuk = true; h1.kapat(); if (!hemen) { O.kivilcim(O.yol(52, 10.2, 1.5), 40, 5); sfx.kuruldu(pano.position); msg('Işıldak söndü', 2); } } }] },
      { t: 'git', ad: 'Normandie havuzuna ilerle', s: 88, yer: O.yol(96, 0), olay: ['bot2'], bas: O => O.baslat('bot2') },
      { t: 'bekle', ad: 'Campbeltown kapağa çarpıyor: rıhtımı tut', olay: 'carpma', yer: burun, dy: 9, bas: O => O.baslat('carpma') },
      { t: 'isle', ad: '88’lik topa patlayıcı yerleştir', duyur: 'Yol vinçle kapandı: altından geç, topu sustur', yazi: 'Patlayıcıyı yerleştir', tut: 2.2, kayit: kayit(O, 160), nokta: [{ p: O.yol(TS - 1.9, 3.4, .2), r: 2.6 }] },
      { t: 'bekle', ad: 'Uzaklaş: fünye yanıyor', olay: 'top', yer: A.copy(tp).clone(), dy: 2, bas: O => O.baslat('top') },
    ],
  };
}

/* ---------- 2. Pompa binası ---------- */
function pompa(O) {
  const P3 = [[-4.4, 5, -5.65], [4.4, 5, 5.65], [4.4, -5.4, 5.65]], cn = P3.map(([, z, x]) => O.canta(O.ic(x, -7, z), PI / 2)), su = O.su(-9.65, 9.65, -10.65, 10.65, -7); let sT = 0, bog = 0;
  return {
    olay: { su: { sure: 70, an: [[.1, () => { for (const [x, z] of P3) { const p = O.ic(x, -5, z); O.kivilcim(p, 30, 6); sfx.inilti(p, 2.4); } O.sars(O.ic(0, -7, 0), .9); msg('Borular patladı: su basıyor!', 3); }], [24, () => { sfx.inilti(O.ic(0, -3, 0), 3); P.shake = .4; }], [48, () => { sfx.inilti(O.ic(0, -3, 0), 3); P.shake = .5; }]],
      kare: (t, dt) => { su.git(O.B.y - 7 + 6.5 * Math.min(1, t / 62)); if (!dt) return; const c = camera.position; for (const [x, z] of P3) { const p = O.ic(x, Math.max(-5.2, su.y - O.B.y), z); if (p.distanceTo(c) < 26) for (let i = 0; i < 2; i++) particle(p, { color: 0xb8ccd2, size: .35, grow: 1.1, life: rand(.5, .9), a: .5, vx: rand(-4, 4), vy: rand(1, 5), vz: rand(-4, 4), g: 9, drag: .4 }); } if ((sT -= dt) < 0) { sT = .9; sfx.su(O.ic(4.4, -5, 0), 1.3); }
        if (O.S.icerde && O.derin(c.x, c.z, P.y - 1.7) > 1.62) { if ((bog -= dt) < 0) { bog = .8; hurt(16); msg('Boğuluyorsun: yukarı çık!', 1); } } } } },
    adim: [
      { t: 'isle', ad: 'Pompalara patlayıcı yerleştir', duyur: 'En alt kattaki üç pompayı bul ve patlayıcı yerleştir', yazi: 'Patlayıcıyı yerleştir', tut: 2, nokta: P3.map(([, z, x], i) => ({ p: O.ic(x, -7, z), r: 2.2, dy: .7, yap: () => cn[i].tak() })) },
      { t: 'kac', ad: 'Bina patlamadan çık', duyur: 'Fünyeler kuruldu: 70 saniyede binadan çık!', sure: 70, olay: ['su'], kayit: { ...O.ic(6, -7, 1), a: O.B.a, y: O.B.y - 7 }, bas: O => { O.baslat('su'); O.S.bolgeSonu = () => O.S.W.sahne?.baslat('pompa'); }, patla: O => O.patla(O.ic(0, -5, 0), 2) },
    ],
  };
}

/* ---------- 3. Penhoët: toplanma ve sarma binası ---------- */
function tersane(O) {
  const { W } = O, S0 = 140, a = O.aci(S0), ev = O.yikim('vincev', O.yol(S0, 9.2), a - PI / 2), pr = perde(O, S0, W.edges(S0)[0] - .5, 5, [-9.4, 5]), sag = perde(O, S0, 13.2, W.edges(S0)[1] + 1, [99, 99]), engel = O.engel(O.yol(S0, 9.2), 5.5, 4, a - PI / 2, 0, 8.4); O.sinir = S0 - .6;
  const kabuk = new THREE.BoxGeometry(11, 8.6, 8).translate(0, 4.3, 0); O.kendi.push(kabuk); const vk = O.kati(ev.g, kabuk, 'rock'), cn = [O.canta(O.yol(S0 - 5.9, 6.6), a), O.canta(O.yol(S0 - 5.9, 11.4), a)], TT = O.yol(62, 0); let dT = 2, dal = 0;
  return {
    olay: {
      pompa: { sure: 6, an: [[1.6, () => patlat(0)], [2.1, () => patlat(1)], [2.7, () => patlat(2)], [3.4, () => { patlat(3); msg('Pompa istasyonu yok edildi', 3); }]] },
      vinc: { sure: 5 + ev.sure, bas: () => cn.forEach(q => q.tak()), an: [[4.6, () => { for (const q of cn) { O.patla(A.copy(q.g.position).setY(1), 1.8, { hasar: 300, r: 10 }); q.kalk(); } }], [5, () => { sfx.cokme(O.yol(S0, 6)); O.kaldir(O.sol, vk); O.kaldir(O.col, engel); }], [6.4, () => { O.sars(O.yol(S0, 5), 1.4); sfx.cokme(O.yol(S0, 2)); if (!O.S.icerde && Math.abs(O.S.s - S0) < 7) hurt(200); }], [8, () => O.sars(O.yol(S0, 3), .6)]],
        kare: (t, dt) => { const u = t - 4.8; if (u <= 0) return; ev.oyna(u); pr.kare(clamp((u - .3) / 1.3, 0, 1), 1.2); if (dt && u < 4.4 && Math.random() < dt * 26) O.toz(O.yol(S0 + rand(-6, 6), rand(-4, 12), rand(0, 3)), 2, 1.7); },
        son: hemen => { if (hemen) { O.kaldir(O.sol, vk); O.kaldir(O.col, engel); } cn.forEach(q => q.kalk()); ev.oyna(99); pr.kare(9, 1.2); pr.son(); O.enkaz(ev, a - PI / 2); O.sinir = null; O.yolAgi(); O.ates(O.yol(S0 + 2, 8, .8), { k: 1.2, r: 1.4 }); O.ates(O.yol(S0 - 3, 11, 1), { k: .9, r: 1 }); shadowDirty(); } },
    },
    adim: [
      { t: 'git', ad: 'Toplanma noktasına ulaş', s: 54, yer: TT, duyur: 'Yük sahasını geç, toplanma noktasına ulaş' },
      { t: 'savun', ad: 'Toplanma noktasını savun', duyur: 'Dönüş yolu kapandı: komandolar toplanana kadar dayan', sure: 40, r: 11, yer: TT, kayit: kayit(O, 56), kare: (O, dt) => { if ((dT -= dt) < 0) { dT = 5; if (O.S.squad.dalga(dal++ % 2 ? 96 : 24)) sfx.duduk?.(O.yol(100, 10)); } } },
      { t: 'isle', ad: 'Sarma binasına patlayıcı yerleştir', duyur: 'Yolu beton perde kesiyor: vinç binasını üstüne devir', yazi: 'Patlayıcıyı yerleştir', tut: 2.2, kayit: kayit(O, 74), nokta: cn.map(q => ({ p: q.g.position.clone(), r: 2.3, dy: .7, yap: hemen => { if (!hemen) q.g.visible = true; } })) },
      { t: 'bekle', ad: 'Uzaklaş: bina yıkılacak', duyur: 'Fünye yanıyor, geri çekil!', olay: 'vinc', yer: O.yol(S0, 6), dy: 5, bas: O => O.baslat('vinc') },
    ],
  };
  /** arkada kalan pompa binasının patlaması */
  function patlat(i) { const p = O.yol(-3 - i * 4, [2, -6, 7, 0][i], 1.5 + i); O.patla(p, 1.7); O.toz(p, 14, 1.8); if (!i) { sfx.cokme(p); O.sars(p, 1.5); } if (i == 3) { O.ates(O.yol(-4, 3, 4), { k: 1.6, r: 2 }); O.ates(O.yol(-6, -5, 5), { k: 1.3, r: 2 }); } }
}

/* ---------- 4. Yük gemisi: valfler, su, yatan gemi ---------- */
function yukGemisi(O) {
  for (const c of O.B.col) if (c.hx > 5 && Math.abs(c.y0 - O.B.y) < .01 && Math.abs(O.B.local(c.x, c.z, {}).z + 3) < .1) c.y0 += .25; // makine dairesine inen merdivenin üstündeki bölme başa takılmasın
  const N = [[5.35, 8, 1], [-5.35, 3, -1], [5.35, -10, 1]], vf = N.map(([x, z, y]) => { const g = O.nesne(2, O.ic(x, -3, z), O.B.a + PI / 2); O.isikla(g); O.engel(O.ic(x, -3, z), .32, 1.05, O.B.a, 0, 1.2); O.kati(g.children[0]); return g; }), su = O.su(-5.9, 5.9, -12.9, 12.9, -3); let acik = 0, sT = 0, bog = 0;
  const cevir = (i, p) => { vf[i].children[0].rotation.y = 0; if (Math.random() < .3) O.kivilcim(O.ic(N[i][0], -1.85, N[i][1]), 1, 2); };
  O.her = dt => { if (!acik) return; const c = camera.position; for (let i = 0; i < 3; i++) if (fis[i] && O.S.icerde) { const p = O.ic(N[i][0] - N[i][2] * .3, Math.max(-2.6, su.y - O.B.y), N[i][1]); if (p.distanceTo(c) < 22) for (let k = 0; k < 2; k++) { const v = O.B.a + (N[i][2] > 0 ? PI : 0); particle(p, { color: 0xb8ccd2, size: .3, grow: 1, life: rand(.4, .8), a: .5, vx: Math.cos(v) * rand(2, 6) + rand(-1, 1), vy: rand(0, 3), vz: -Math.sin(v) * rand(2, 6) + rand(-1, 1), g: 9, drag: .4 }); } } if ((sT -= dt) < 0) { sT = 1; sfx.su(O.ic(0, -2, 0), 1.4); } }; const fis = [0, 0, 0];
  return {
    olay: { batis: { sure: 60, bas: () => { acik = 3; }, an: [[.5, () => { sfx.inilti(O.ic(0, 0, 0), 4, 1.3); O.sars(O.ic(0, 0, 0), .8); msg('Gemi yan yatıyor!', 3); }], [18, () => { sfx.inilti(O.ic(0, 0, 0), 4, 1.3); P.shake = .5; }], [36, () => { sfx.inilti(O.ic(0, 0, 0), 4, 1.4); P.shake = .6; }]],
      kare: (t, dt) => { const k = Math.min(1, t / 60); su.git(O.B.y - 2.75 + 3.9 * k); const c = camera.position; if (O.S.icerde) O.S.egim = .15 * yum(t / 40) * Math.cos(P.yaw - O.B.a) + Math.sin(t * .7) * .008; if (dt && O.S.icerde && O.derin(c.x, c.z, P.y - 1.7) > 1.62 && (bog -= dt) < 0) { bog = .8; hurt(16); msg('Boğuluyorsun: yukarı çık!', 1); } } } },
    adim: [
      { t: 'isle', ad: 'Deniz valflerini aç', duyur: 'Makine dairesindeki üç deniz valfini aç, gemiyi havuza oturt', yazi: 'Valfi çevir', tut: 2.6, ses: p => { sfx.kur(p); sfx.inilti(p, 1.6, .5); }, nokta: N.map(([x, z, y], i) => ({ p: O.ic(x - y * .5, -3, z), r: 2.1, dy: 1.3, yap: hemen => { fis[i] = 1; acik++; if (!hemen) { su.git(O.B.y - 2.95 + acik * .06); sfx.su(vf[i].position, 2); } } })) },
      { t: 'kac', ad: 'Gemi batıyor: güverteye çık', duyur: 'Su yükseliyor: 60 saniyede gemiden çık!', sure: 60, olay: ['batis'], kayit: { ...O.ic(0, -3, 5), y: O.B.y - 3, a: O.B.a }, bas: O => { O.baslat('batis'); const B = O.B; O.S.bolgeSonu = () => O.S.W.sahne?.gemiBatir?.(B); } },
    ],
  };
}

/* ---------- 5. Yük istasyonu: lokomotif barikatı yarar ---------- */
function istasyon(O) {
  const { W } = O, BS = 116, L0 = 56, loko = O.model('buharli', { yerel: 1, golge: false }), pr = perde(O, BS, W.edges(BS)[0] - .5, W.edges(BS)[1] + .5, [-4.3, 6.2], { h: 2.8 }), kol = O.nesne(3, O.yol(48, 2.9), O.aci(48)); O.isikla(kol); O.engel(O.yol(48, 2.9), .4, .3, O.aci(48), 0, 1.3); O.kati(kol.children[0]); O.sinir = BS - .7;
  const kat = O.kutu('tahta', [[2.6, 1.1, 1.2, -3, 0, -1.4, .1, 0xb09a78], [2.4, 1, 1.2, 1.2, 0, -1.6, -.2, 0xa8906c], [1.4, 1, 1.2, 4.2, 0, -1.3, .3, 0xb8a080]].map(q => { q[5] = -q[5]; return q; })); O.koy(kat, O.yol(BS, 0), O.aci(BS));
  const yer = (S, l = 0, rz = 0, dy = 0) => { const p = O.yol(S, l, .16), q = W.path.at(S - 7, l * .3, {}), r = W.path.at(S + 4, l * 1.3, {}); return O.koy(loko, p.setY(p.y + dy), Math.atan2(r.x - q.x, r.z - q.z), 0, rz); }, m = loko.children.map(q => O.kati(q)), c0 = [O.engel(O.yol(L0 - 3, 0), 1.6, 8, O.aci(L0), 0, 3)], T = 8.2; yer(L0); let bT = 0, tT = 0, ez = false;
  const kare = t => { const S = t < T ? L0 + 55 * (t / T) ** 2 : 111 + 11.5 * (1 - (1 - clamp((t - T) / 1.5, 0, 1)) ** 2), k = yum((t - T) / 1.4); yer(S, 3.4 * k, -.2 * k, .1 * k); return S; };
  const K = O.S, kp = O.yol(W.len - .9, 1.7), cn = O.canta(kp, O.aci(W.len)); let gemiT = -1, gb = null;
  O.her = dt => { if (gb && gemiT >= 0 && gemiT < 26) { gemiT += dt; const k = yum(gemiT / 24), g = gb.group, a = gb.a; const M = new THREE.Matrix4().makeTranslation(gb.x, gb.y - 1.9 * k, gb.z).multiply(new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(0, a, -.17 * k, 'YXZ'))).multiply(new THREE.Matrix4().makeRotationY(-a)).multiply(new THREE.Matrix4().makeTranslation(-gb.x, -gb.y, -gb.z)); for (const q of g.children) { q.matrixAutoUpdate = false; q.matrix.copy(M); } g.updateMatrixWorld(true); if (Math.random() < dt * 8) O.kopuk(C.set(gb.x + rand(-8, 8), gb.y - .4, gb.z + rand(-14, 14)), 2, 1.4, 2.4); if (gemiT >= 26) shadowDirty(); } };
  return {
    /** arkada kalan yük gemisi yan yatarak oturur */
    gemiBatir: B => { gb = B; gemiT = 0; sfx.inilti({ x: B.x, y: 0, z: B.z }, 5, 1.5); msg('Yük gemisi havuza oturuyor', 3); },
    olay: {
      loko: { sure: T + 3, an: [[.1, () => { sfx.duduk(loko.position); msg('Lokomotif yürüdü: raydan çekil!', 2.6); }], [T + .1, () => { const p = O.yol(BS, 0, 1); sfx.carpma(p); O.sars(p, 1.5); O.patla(p, .9); O.toz(p, 24, 2); O.kivilcim(p, 70, 13); }], [T + .7, () => { sfx.inilti(loko.position, 3, 1.4); O.toz(O.yol(BS + 5, 2), 16, 1.6); }]],
        kare: (t, dt) => { const S = kare(t); if (t > T) { pr.kare(clamp((t - T) / .5, 0, 1), 5); const k = clamp((t - T) / .5, 0, 1); kat.visible = k < .25; } if (!dt) return; for (const q of m) O.tasi(q); if (c0) { const p = O.yol(S - 3, 0); c0[0].x = p.x; c0[0].z = p.z; c0[0].c = Math.cos(O.aci(S - 3)); c0[0].n = Math.sin(O.aci(S - 3)); } if ((bT -= dt) < 0) { bT = .12; O.toz(O.yol(S + 3, 0, 4.3), 1, 1, 0xb8b8b4); if (Math.random() < .5) O.kivilcim(O.yol(S, rand(-1, 1), .3), 3, 3); } if ((tT -= dt) < 0) { tT = Math.max(.2, .7 - t * .06); sfx.makine(loko.position, 1.2); }
          const c = W.path.project(camera.position.x, camera.position.z, O.S.s, {}); if (!ez && t > .8 && t < T + 1 && Math.abs(c.l) < 1.7 && c.s > S - 10 && c.s < S + 5.2) { ez = true; hurt(200); } for (const e of G.enemies) if (!e.dead && e.at && Math.abs(e.at.l) < 1.8 && Math.abs(e.at.s - S) < 5) O.patla(A.copy(e.g.position).setY(e.g.position.y + .5), .2, { hasar: 400, r: 1.5 }); },
        son: () => { kare(99); pr.kare(9, 5); kat.visible = false; pr.son(); O.kaldir(O.col, c0[0]); for (const q of m) O.tasi(q); O.engelAg(loko); O.sinir = null; O.yolAgi(); O.ates(new V3(0, 3.4, 2), { ust: loko, k: 1.1, r: .6 }); shadowDirty(); } },
      kapi: { sure: 4.6, bas: () => cn.tak(), an: [[4, () => { O.patla(A.copy(kp).setY(kp.y + 1), 1.4, { hasar: 260, r: 8 }); sfx.carpma(kp); }]], son: () => cn.kalk() },
    },
    adim: [
      { t: 'git', ad: 'Ray makasına ulaş', s: 40, yer: O.yol(46, 2), duyur: 'İstasyonu geç: yol barikatla kapalı' },
      { t: 'isle', ad: 'Ray makasını çevir', yazi: 'Kolu çek', tut: 1.8, nokta: [{ p: O.yol(48, 2.7, .4), r: 2.3, dy: 1 }], duyur: 'Makası çevir, lokomotifi barikata yolla' },
      { t: 'bekle', ad: 'Lokomotif barikata gidiyor: raydan çekil', olay: 'loko', yer: loko.position, dy: 5, bas: O => O.baslat('loko') },
      { t: 'git', ad: 'Denizaltı üssüne ulaş', s: W.len - 26, yer: O.yol(W.len - 20, 0), kayit: kayit(O, 100, -3) },
      { t: 'isle', ad: 'Demir kapıyı patlat', yazi: 'Patlayıcıyı yerleştir', tut: 2, nokta: [{ p: kp.clone(), r: 2.4, dy: .8 }] },
      { t: 'bekle', ad: 'Kapıdan uzaklaş', olay: 'kapi', yer: kp.clone(), dy: 1.4, bas: O => O.baslat('kapi') },
    ],
  };
}

/* ---------- 6. Denizaltı üssü: telsiz ---------- */
function us(O) {
  const x = -8.75, z = 8, g = O.nesne(4, O.ic(x, 4, z), O.B.a + PI / 2); O.isikla(g); O.engel(O.ic(x, 4, z), .4, .68, O.B.a, 0, 1.2); O.kati(g.children[0]); const l = O.lamba(O.ic(x + .2, 5.0, z - .1), { c: 0xffc060, boy: .35 }); let T = 0, dT = 1, mT = 0;
  return { olay: {}, adim: [
    { t: 'isle', ad: 'Alman telsizini bul', duyur: 'Üst kattaki telsizi bul, Londra’ya haber ver', yazi: 'Mesajı gönder', tut: 3.4, ses: () => sfx.mors(), nokta: [{ p: O.ic(x + .7, 4, z), r: 2.2, dy: 1.2 }] },
    { t: 'savun', ad: 'Mesaj gidene kadar odayı savun', sure: 22, r: 8, yer: O.ic(x + 3, 4, z - 1), bas: () => { l.yan = 11; }, son: () => { l.yan = 0; msg('Mesaj ulaştı. Dama çık!', 3); }, kare: (O, dt) => { if ((mT -= dt) < 0) { mT = 1.3; sfx.mors(); } if ((dT -= dt) < 0) { dT = 6; const S = O.S, g = S.squad; g.dalga(g.ilerleme()); } } },
  ] };
}

/* ---------- kapanış: aynı gün, öğle ---------- */
/** Havuz kapağına sıkışmış geminin patlaması, kapağın yok oluşu ve havuza dolan su */
export function film(S, bitir) {
  const L = S.L, W = S.W, grup = new THREE.Group(), kam = camera.position.clone(), X0 = 3000, bak = new V3(), gizli = []; grup.position.set(X0, 0, 0); scene.add(grup); for (const g of [...S.gruplar, sea, ...camera.children.filter(c => !c.isLight)]) { /* ışık gizlenmez: ışık sayısı değişirse bütün gölgelendiriciler yeniden derlenir */ gizli.push([g, g.visible]); g.visible = false; }
  const sahte = Object.create(W, { group: { value: grup } }); let gemi, su, sel, yirtik, kapak = [];
  const O = new Sahne(S, sahte, null, O => {
    O.koy = (o, p, ry = 0, rx = 0, rz = 0) => { o.position.copy(p); o.rotation.set(rx, ry, rz, 'YXZ'); o.updateMatrixWorld(true); return o; };
    /* z yönü: gemi +z'ye (havuza) bakar. Havuz z 0..150, x -17..17; nehir z < 0 */
    O.kutu('beton', [[600, 12, 700, -317, -11, 346, 0, 0xa8a498], [600, 12, 700, 317, -11, 346, 0, 0xa8a498], [34, 1, 190, 0, -10.6, 68, 0, 0x8c887e], [34, 12, 540, 0, -11, 426, 0, 0xa8a498], [9, .12, 170, -23, 1, 80, 0, 0x8c8880], [9, .12, 170, 23, 1, 80, 0, 0x8c8880]]); O.kutu('bduvar', [-1, 1].flatMap(g => [0, 1, 2, 3].map(k => [1.4, 10.6 - k * 2.4, 160, g * (16.4 - k * 1.1), -9.9, 82, 0, 0xa8a498]))); O.kutu('beton', [[30, 11, 14, -32, -10.4, -10, 0, 0xa8a49a], [30, 11, 14, 32, -10.4, -10, 0, 0xa8a49a]]);
    { /* liman binaları: tuğla gövde, saçaklı dam, pencere sıraları */ const ev = [[16, 9, 26, -42, 34], [14, 7, 20, 42, 58], [22, 8, 18, -48, 92], [18, 11, 24, 44, 112], [26, 8, 14, 4, 186]], r = (() => { let s = 7; return () => (s = (s * 16807) % 2147483647) / 2147483647; })(); for (let i = 0; i < 46; i++) { const x = (r() < .5 ? -1 : 1) * (72 + r() * 170); ev.push([14 + r() * 18, 6 + r() * 9, 14 + r() * 22, x, 20 + r() * 330]); } const T = [], D = [], C1 = [], P1 = []; ev.forEach(([w, h, d, x, z], i) => { const c = [0x9a8f88, 0xb0a498, 0x8c8078, 0xa89c90][i % 4]; T.push([w, h, d, x, 1, z, 0, c]); D.push([w + 1, .5, d + 1, x, 1 + h, z, 0, 0x767c78]); D.push([w * .5, 1.1, d * .8, x, 1.5 + h, z, 0, 0x6c726e]); for (let y = 2.4; y < h - 1.4; y += 3.1) { for (let u = -w / 2 + 2; u < w / 2 - 1; u += 3) for (const g of [-1, 1]) { C1.push([1.3, 1.6, .12, x + u, y, z + g * d / 2, 0, 0x2a3034]); P1.push([1.7, .16, .3, x + u, y - .16, z + g * d / 2, 0, 0xb0aca0]); } for (let u = -d / 2 + 2; u < d / 2 - 1; u += 3) for (const g of [-1, 1]) { C1.push([.12, 1.6, 1.3, x + g * w / 2, y, z + u, 0, 0x2a3034]); P1.push([.3, .16, 1.7, x + g * w / 2, y - .16, z + u, 0, 0xb0aca0]); } } }); O.kutu('ftugla', T); O.kutu('oluklu', D); O.kutu('sac', C1, { golge: false }); O.kutu('beton', P1, { golge: false }); }
    for (const [x, z, a] of [[25, 24, PI / 2], [-25, 70, -PI / 2], [25, 96, PI / 2]]) O.koy(O.model('vinc2', { yerel: 1 }), A.set(x, 1, z).clone(), -a);
    kapak = [...Array(6)].map((_, i) => { const m = O.kutu('sac', [[5.6, 10.6, 5, 0, -5.3, 0, 0, 0x7a7870]]); O.koy(m, new V3(-14 + i * 5.6, -4.6, 1)); return { m, x: -14 + i * 5.6, v: new V3((i - 2.5) * 3.4, rand(14, 24), rand(14, 34)), w: rand(-3, 3) }; });
    gemi = campbeltown(O); gemi.ez(1); gemi.y = .5; gemi.rx = -.035; gemi.koy(1.5, -27, .06); O.ates(new V3(1, 5, 6), { ust: gemi.g, k: .5, r: .5, hiz: .5, duman: 3 });
    const neh = O.su(-620, 620, -620, -3.6, SU, { renk: 0x263a34, dalga: .5, yansi: .9 }); neh.m.visible = true; neh.m.material.opacity = 1; su = O.su(-17, 17, 9, 160, -9.4, { renk: 0x2a3c34, dalga: .5, yansi: .8 }); su.m.visible = true; su.m.material.opacity = .94;
    /* kapağın yerinden havuza boşalan eğik su */ sel = O.su(-17, 17, -3.6, 9, SU, { renk: 0x5a6e66, dalga: .9, yansi: .7 }); sel.m.material.opacity = .96; sel.m.visible = false; { const p = sel.m.geometry.attributes.position; sel.egil = y => { for (let i = 0; i < 4; i++) if (p.getZ(i) > 0) p.setY(i, y - SU); p.needsUpdate = true; sel.m.geometry.computeVertexNormals(); }; }
    /* kopan yerdeki yırtık perde ve yangın */ yirtik = new THREE.Group(); gemi.g.add(yirtik); O.kutu('pas', [[9, 5.4, .3, 0, -2.4, -24.6, 0, 0x4a3c34], [3, 1.6, 2.6, -2.4, 2.4, -23.6, .3, 0x3c3430, .5, .3], [2.4, .2, 3.4, 2.2, 2.9, -22.9, -.2, 0x3c3430, -.4], [1.8, 2.6, .2, 3.4, 0, -23.6, .8, 0x3c3430, .3]], { ust: yirtik }); yirtik.visible = false; return {};
  });
  grup.updateMatrixWorld(true); setMood(L.id, { ...L, sky: 'kargok', skyGain: 1.15, skyTint: [1, 1.01, 1.04], haze: [.56, .6, .63], sun: 0xfff0dc, int: 2.1, hemi: 1.2, hemiC: [.8, .88, 1], fog: [60, 430], exp: 1, vig: .3, env: 1, bloom: .2, el: 42 }); setLit([1.5, 1.5, 1.5]); document.body.classList.add('film'); msg('Aynı gün, öğle', 4); shadowDirty();
  let t = 0, kT = 0, sT = 0, oldu = false, bitti = false; const w = (x, y, z) => new V3(X0 + x, y, z), PAT = 5.2, SURE = 21;
  const gec = e => { if (t > 1.2 && e.code != 'Escape' && e.code != 'KeyP' && e.target?.id != 'bPause' && G.state == 'play') son(); }; addEventListener('keydown', gec); addEventListener('pointerdown', gec, true);
  function son() { if (bitti) return; bitti = true; bitir(); }
  const cek = (p, h, k = .5) => { camera.position.lerpVectors(p[0], p[1], k); camera.lookAt(bak.lerpVectors(h[0], h[1], k)); };
  const F = { grup, at() { removeEventListener('keydown', gec); removeEventListener('pointerdown', gec, true); O.at(); scene.remove(grup); for (const [g, v] of gizli) g.visible = v; document.body.classList.remove('film'); camera.position.copy(kam); setMood(L.id, L); setLit(L.dust); shadowDirty(); },
    kare(dt) {
      if (G.state != 'play' || bitti) dt = 0; t += dt; O.update(dt);
      if (t >= PAT && !oldu) { oldu = true; const p = w(1, 3, -6); sfx.carpma(p); sfx.boom(p); sfx.cokme(p); for (let i = 0; i < 9; i++) O.patla(w(rand(-7, 7), rand(1, 9), rand(-16, 6)), rand(2.2, 3.6)); O.toz(p, 50, 5, 0x6a665e); O.kopuk(w(0, 0, -8), 50, 6, 16); P.shake = 1.5; gemi.on.visible = false; yirtik.visible = true; sel.m.visible = true; O.ates(new V3(0, 3.4, -26), { ust: gemi.g, k: 1.4, r: 2, duman: 2 }); msg('Campbeltown patlıyor', 3); O.ates_[0].on = false; }
      const u = t - PAT; if (u > 0) { if (dt && u < 1.5) for (let i = 0; i < 5; i++) { const q = w(rand(-9, 9), rand(0, 16) * (.4 + u), rand(-20, 8)); const c = Math.random(); particle(q, { color: c < .5 ? 0xff5a10 : c < .85 ? 0xffa040 : 0xffe0a0, hdr: c < .5 ? 2.4 : c < .85 ? 4.5 : 7, size: rand(3, 8), grow: 7, life: rand(.5, 1), a: .85, vy: rand(6, 16), vx: rand(-8, 8), vz: rand(-8, 8), drag: 1.6 }); particle(q, { color: 0x4a443e, size: rand(5, 8), grow: 5, life: rand(5, 8), a: .55, vy: rand(5, 13), vx: rand(-4, 4), vz: rand(-4, 4), drag: .5 }); } if (dt && u < 7 && Math.random() < dt * 14) particle(w(rand(-6, 6), 2, rand(-10, 2)), { color: 0x3e3a36, size: 5, grow: 4, life: 5, a: .4, vy: rand(4, 8), vx: 1.2, drag: .2 }); for (const q of kapak) O.koy(q.m, A.set(q.x + q.v.x * u, Math.max(-9, -4.6 + q.v.y * u - 9.8 * u * u), 1 + q.v.z * Math.min(u, 2.2)), q.w * u, q.w * Math.min(u, 2.2), 0); const d = yum((u - .8) / 11); su.git(-9.4 + 8.4 * d); sel.egil(su.y); const k = yum((u - 2.4) / 9); gemi.y = SU - 1.6 * d; gemi.rx = .05 * d; gemi.rz = .16 * d; gemi.koy(1.5 + 3 * k, -27 + 98 * k, .06 + .16 * k);
        if ((kT -= dt) < 0 && dt) { kT = .04; const on = clamp((u - .5) * 17, 2, 150), g = clamp(1.4 - u / 12, .2, 1); for (let i = 0; i < 4; i++) O.kopuk(w(rand(-15, 15), su.y + .4, on + rand(-7, 2)), 2, 2.2 * g + .4, 5 * g); for (let i = 0; i < 3; i++) O.kopuk(w(rand(-14, 14), Math.max(su.y, -5) + .3, rand(-2, 12)), 2, 2.4 * g + .3, 6 * g); } if ((sT -= dt) < 0 && dt) { sT = .8; sfx.su(w(0, 0, 10), 1.4, 3); } if (u > 6.5 && u - dt <= 6.5) msg('Kapak yok oldu, deniz kuru havuza doluyor', 4); if (u > 11 && u - dt <= 11) msg('Havuz savaşın sonuna kadar kullanılamadı', 4.5); }
      if (t < PAT + 1.6) cek([w(-46, 15, -58), w(-36, 12, -46)], [w(0, 4, -12), w(0, 3, -4)], yum(t / (PAT + 1.6))); else if (t < 13.4) cek([w(-21, 9, 26), w(-23, 12, 44)], [w(3, -4, 2), w(3, -3, 26)], yum((t - PAT - 1.6) / 6.6)); else cek([w(34, 30, 128), w(44, 42, 150)], [w(0, -4, 40), w(0, -2, 20)], yum((t - 13.4) / 8));
      if (P.shake > 0) { camera.position.x += rand(-1, 1) * P.shake * .25; camera.position.y += rand(-1, 1) * P.shake * .25; } camera.updateMatrixWorld(); if (t >= SURE) son();
    } }; return F;
}
export const dis = [havuz, tersane, istasyon], ic = [pompa, yukGemisi, us];
