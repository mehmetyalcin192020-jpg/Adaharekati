/* Omaha'nın canlı olayları ve görevleri. Tarihte olanlar: ilk dalgada vurulup batan çıkarma araçları, bangalor borularıyla açılan tel engeller, öğleden sonra
   Vierville vadisini döven donanma topları ve vadinin ağzını kapatan beton duvarın patlatılması, yamaçtan yapılan tırmanış.
   Kurgu olanlar: damdaki 88'lik, komuta sığınağındaki mayın haritası ve çöken tünel, üstteki bataryaya yapılan baskın */
import * as THREE from 'three';
import { G, P } from '../state.js';
import { camera, shadowDirty } from '../scene.js';
import { sfx } from '../audio.js';
import { msg, hurt } from '../game.js';
import { particle } from '../effects.js';
import { rand, clamp } from '../utils.js';
import { yum, kayit, yuz, perde, bos, yolBos, dizi, esya, nesne2, dusen, sarsinti, topAt } from './ortak_olay.js';

const V3 = THREE.Vector3, PI = Math.PI, SU = -.55, A = new V3(), C = new V3();
/** sırtlardan kumsala inen izli mermiler ve denizde sütunlar */
const ates = (O, s0, s1, sol = -14) => { const { W } = O; let iT = 0, sT = 2; return dt => { if (O.S.icerde) return; if ((iT -= dt) < 0) { iT = rand(.12, .34); const s = rand(s0, s1), n = O.yol(s, W.edges(s)[1] + rand(12, 24), rand(1, 4)); for (let i = 0; i < 2; i++) O.iz(n, O.yol(s + rand(-26, 26), rand(sol - 26, sol), rand(0, 1.4)), 0xffc060); } if ((sT -= dt) < 0) { sT = rand(3, 6.5); const p = O.yol(clamp(O.S.s + rand(-10, 60), s0, s1), rand(sol - 40, sol - 14)); p.y = SU; O.kopuk(p, 16, 1.4, 9); sfx.boom(p); } }; };

/* ---------- 1. Dog Green: batan çıkarma aracı, tel engel ---------- */
function dogGreen(O) {
  const { W } = O, bot = O.model('lcvp', { yerel: 1, golge: false }), BS = 32, HL = -23, T = 9, a = O.aci(BS) + PI / 2, bp = O.yol(BS, HL), alev = [], TS = 141, [e0, e1] = W.edges(TS); bp.y = SU;
  const kare = t => { const u = clamp(t / T, 0, 1), l = HL - 62 * (1 - u) ** 1.15, p = W.path.at(BS, l, {}), k = yum((t - T) / 6), d = yum((t - T - 2.5) / 19), dal = Math.sin(t * 1.5) * .05 * (1 - d); O.koy(bot, A.set(p.x, SU - .5 + dal - 1.05 * d, p.z), a + .34 * k, .05 * (1 - k) * Math.sin(t * 2) + .15 * d, .1 * k + .5 * d); }; kare(0); bot.visible = false;
  const tup = [[70, -6], [92, 6], [113, -4]].map(([s, l]) => esya(O, 0, yolBos(O, s, l), { ry: O.aci(s) + .4 }));
  /* yolu boydan boya kesen tel: iki yanı kalır, ortası havaya uçar */
  const kat = (l0, l1) => { const r = [], n = Math.ceil((l1 - l0) / 2.9); for (let i = 0; i < n; i++) for (const z of [-.75, .75]) r.push([l0 + (i + .5) * (l1 - l0) / n, 0, z + rand(-.1, .1), rand(-.05, .05)]); for (let i = 0; i < n; i++) r.push([l0 + (i + .5) * (l1 - l0) / n, .72, rand(-.1, .1), rand(-.05, .05)]); return r; }, G0 = 3.1, ta = O.aci(TS), tp = O.yol(TS, 0), yan = [[e0 - 5, -G0], [G0, e1 + 1]].map(([x, y]) => { const g = dizi(O, 6, kat(x, y), { golge: true }); O.koy(g, tp, ta); const m = (x + y) / 2; O.engel(O.yol(TS, m), (y - x) / 2, 1, ta, 0, 1.5); return g; });
  const orta = [[-1.5, -6, 9, 4], [1.5, 5, 11, 7]].map(([x, vx, vy, vz]) => { const g = dizi(O, 6, [[0, 0, -.75], [0, 0, .75], [0, .72, 0]], { golge: true }), p = O.yol(TS, x); O.koy(g, p, ta); return { g, p, vx, vy, vz, w: rand(-3, 3) }; }), boru = nesne2(O, 0, { golge: true }); boru.scale.z = 2; O.koy(boru, O.yol(TS - .6, 0, .06), ta); boru.visible = false; O.sinir = TS - 1.7;
  O.her = ates(O, 24, 170);
  return {
    olay: {
      bot: { sure: T + 24, bas: () => { bot.visible = true; }, kare: (t, dt) => { kare(t); if (!dt) return; if (t < T) { if (Math.random() < dt * 16) O.kopuk(C.set(bot.position.x, SU, bot.position.z), 1, 1.8, 3); if ((bot.m = (bot.m ?? 0) - dt) < 0) { bot.m = .5; sfx.makine(bot.position, .8); } } else if (Math.random() < dt * 9) O.kopuk(C.set(bot.position.x + rand(-4, 4), SU, bot.position.z + rand(-4, 4)), 1, 1.2, 1.6); },
        an: [[3, () => sutun(-5, -8)], [5, () => sutun(5, -6)], [T, () => { O.patla(C.set(bp.x, 1, bp.z), 1.7); O.kopuk(C.set(bp.x, SU, bp.z), 24, 2.4, 11); O.kivilcim(C.set(bp.x, 1.4, bp.z), 60, 12); sfx.carpma(bp); alev.push(O.ates(new V3(0, .9, -2.6), { ust: bot, k: 2.2, r: 1.5, hiz: 1.3, duman: 3.4, min: SU - .2 }), O.ates(new V3(0, .8, 1.2), { ust: bot, k: 1, r: 1, min: SU - .2 })); msg('Çıkarma aracı vuruldu!', 2.6); }], [T + 5, () => sfx.inilti(bp, 3, 1.2)], [T + 13, () => { sfx.inilti(bp, 3, 1.2); O.patla(C.set(bp.x, .3, bp.z), .9); }]],
        son: hemen => { if (hemen) alev.push(O.ates(new V3(0, .9, -2.6), { ust: bot, k: 1.2, r: 1.1, min: SU - .2 })); for (const [x, z] of [[4, 5], [-5, 2]]) O.ates(C.set(bp.x + x, SU + .05, bp.z + z), { k: .6, r: 2.6, hiz: .8, duman: .7 }); } },
      tel: { sure: 8, bas: hemen => { boru.visible = true; if (!hemen) msg('Fünye yanıyor: geri çekil!', 2.4); }, an: [[4.6, () => { const p = O.yol(TS, 0, .5); O.patla(p, 1.9, { hasar: 260, r: 7 }); sfx.carpma(p); O.toz(p, 34, 2.2, 0xb8a888); O.kivilcim(p, 50, 13); }]],
        kare: t => { const u = t - 4.6; if (u <= 0) return; boru.visible = false; for (const q of orta) { const y = q.vy * u - 6 * u * u, z = Math.max(0, y), k = Math.min(u, q.vy / 6); O.koy(q.g, A.set(q.p.x + (Math.cos(ta) * q.vx - Math.sin(ta) * q.vz) * k, q.p.y + z + .1, q.p.z + (-Math.sin(ta) * q.vx - Math.cos(ta) * q.vz) * k), ta + q.w * k * .5, q.w * k, 0); q.g.position.y = Math.max(q.g.position.y, W.h(TS, q.vx) - .1); } },
        son: () => { for (const q of orta) q.g.visible = false; boru.visible = false; O.sinir = null; O.yolAgi(); O.ates(O.yol(TS + .4, 2.6, .1), { k: .5, r: .5 }); shadowDirty(); } },
    },
    adim: [
      { t: 'git', ad: 'Kıyı engellerinin arkasına koş', duyur: 'Rampa indi: engellerin arasından ilerle!', s: 20, yer: O.yol(24, 0), olay: ['bot'], bas: O => O.baslat('bot') },
      { t: 'isle', ad: 'Bangalor borularını topla', duyur: 'Tel engeli açmak için üç bangalor borusu bul', yazi: 'Boruyu al', tut: .9, nokta: tup.map(q => ({ p: q.p, dy: .9, yap: () => q.al() })) },
      { t: 'isle', ad: 'Boruları telin altına sür', duyur: 'Üç boru tamam: tel engele git', yazi: 'Boruları sür, fünyeyi yak', tut: 2.6, kayit: kayit(O, 118), nokta: [{ p: O.yol(TS - 2.6, 0), r: 2.8, dy: .8 }] },
      { t: 'bekle', ad: 'Uzaklaş: fünye yanıyor', olay: 'tel', yer: O.yol(TS, 0), dy: 1.4, bas: O => O.baslat('tel') },
    ],
  };
  function sutun(ds, dl) { const p = O.yol(BS + ds, HL + dl); p.y = SU; O.kopuk(p, 26, 1.7, 11); sfx.boom(p); O.sars(p, .5); }
}
/** WN 71: dama çıkıp denizi döven 88'liğin kamasını termitle eritmek */
function kazamat(O) {
  const x = -4.4, z = .7, y = 6.6, top = O.model('flak88', {}), p = O.ic(x, y, z), a = O.B.a - PI / 2, kp = O.ic(x + 2.5, y, z), t = nesne2(O, 7), hp = O.ic(x + .75, y + 1.62, z), l = O.lamba(hp, { c: 0xfff0d0, boy: 2.6, on: false, yan: 40 }); O.koy(top, p, a); top.children.forEach(m => O.kati(m)); O.engel(p, 1.5, 1.8, a, 0, 1.6); O.koy(t, hp, 0, 0, .3); t.visible = false; let sus = false, tT = 3; const n = O.ic(x - 3.7, y + 1.9, z);
  O.her = dt => { if (sus || (tT -= dt) > 0) return; tT = rand(4, 5.5); const b = O.ic(x - rand(60, 110), 0, z + rand(-40, 40)); b.y = SU; topAt(O, n, b, .8); O.kopuk(b, 20, 1.6, 10); if (n.distanceTo(camera.position) < 14) P.shake = Math.max(P.shake, .3); };
  return { olay: { kama: { sure: 5, bas: () => { sus = true; t.visible = l.on = true; }, kare: (u, dt) => { if (dt && u < 4.6) for (let i = 0; i < 3; i++) particle(hp, { color: 0xfff0c0, hdr: 6, size: .09, life: rand(.4, .9), kind: 2, vx: rand(-3, 3), vy: rand(0, 4), vz: rand(-3, 3), g: 9 }); O.koy(top, p, a, .05 * yum((u - 2) / 2)); }, son: () => { t.visible = l.on = false; O.ates(new V3(0, 1.5, -.75), { ust: top, k: .35, r: .15, duman: 2 }); } } },
    adim: [
      { t: 'isle', ad: 'Damdaki 88’liğin kamasını erit', duyur: 'Damdaki top hâlâ kumsalı dövüyor: yukarı çık', yazi: 'Termit bombasını kamaya koy', tut: 2.2, ses: q => sfx.pin?.(q), nokta: [{ p: kp, r: 2.4, dy: 1.3 }] },
      { t: 'bekle', ad: 'Termit yanıyor', olay: 'kama', yer: kp, dy: 1.4, bas: O => O.baslat('kama') },
    ] };
}

/* ---------- 2. Vierville yokuşu: donanma topları sığınağı çökertir ---------- */
function vierville(O) {
  const { W } = O, S0 = 112, a = O.aci(S0), [e0, e1] = W.edges(S0), yer = O.yol(S0, e1 + 2.4), sg = O.yikim('siginakyik', yer, a - PI / 2, { beton: 0xa39c8c, tas: 0xb0a898 }), pr = perde(O, S0, e0 - 1, e1 - .4, [-4.6, 9], { h: 2.9 }), kabuk = new THREE.BoxGeometry(10, 4, 7.5).translate(0, 2, 0), en = O.engel(yer, 5, 3.75, a - PI / 2, 0, 4); O.kendi.push(kabuk); const vk = O.kati(sg.g, kabuk, 'rock'), tp = yolBos(O, 52, -3.5), _ = O.agda = true, tel = O.nesne(4, tp, O.aci(52) + .5); O.isikla(tel); O.engel(tp, .4, .5, O.aci(52) + .5, 0, .9); O.kati(tel.children[0]); O.sinir = S0 - 1; let dT = 3, mT = 0, sT = 0;
  const namlu = O.yol(S0, e1 - 2, 1.6), T = [2.6, 4.4, 5.6, 7.2];
  O.her = dt => { if (O.S.icerde || O.bitti('salvo')) return; if ((mT -= dt) < 0 && O.S.s < S0 - 4 && O.S.s > 18) { mT = rand(1.6, 3); const h = O.yol(clamp(O.S.s + rand(-3, 14), 20, S0 - 12), rand(-5, 5), .2); for (let i = 0; i < 6; i++) O.iz(A.copy(namlu).setY(namlu.y + rand(-.1, .1)), C.set(h.x + rand(-1.4, 1.4), h.y + rand(0, .6), h.z + rand(-1.4, 1.4)), 0xffc060); sfx.enemyShot(namlu, 'mg'); } };
  const mermi = (s, l, k, o) => { const p = O.yol(s, l, .5); topAt(O, O.yol(s - 90, -120, 60), p, k, o); O.toz(p, 14, 1.7, 0xa89c88); O.sars(p, 1.1); };
  return {
    olay: { salvo: { sure: 7.2 + sg.sure + .4, an: [[.1, () => { msg('Muhripler ateş açtı: yere yat!', 3); sfx.inilti(O.yol(S0, -20, 30), 2.4, 1); }], [T[0], () => mermi(S0 + 16, e1 + 9, 1.8)], [T[1], () => mermi(S0 - 6, e1 + 9, 1.8)], [T[2], () => mermi(S0 + 12, e0 - 8, 1.7)], [T[3], () => { mermi(S0, e1 + 1, 2.8, { hasar: 300, r: 9 }); sfx.cokme(yer); O.kaldir(O.sol, vk); O.kaldir(O.col, en); msg('Sığınak çöktü, duvar yarıldı', 3); if (!O.S.icerde && Math.abs(O.S.s - S0) < 6) hurt(60); }], [T[3] + 1.6, () => { sfx.cokme(yer); O.sars(yer, .9); }]],
      kare: (t, dt) => { const u = t - T[3]; if (u <= 0) return; sg.oyna(u); pr.kare(clamp(u / .8, 0, 1), 2.2); if (dt && u < 3 && (sT -= dt) < 0) { sT = .06; O.toz(O.yol(S0 + rand(-6, 6), rand(-3, e1 + 3), rand(0, 2)), 1, 2, 0xa89c88); } },
      son: hemen => { if (hemen) { O.kaldir(O.sol, vk); O.kaldir(O.col, en); } sg.oyna(99); pr.kare(9, 2.2); pr.son(); O.enkaz(sg, a - PI / 2); O.sinir = null; O.yolAgi(); O.ates(O.yol(S0 - 2, e1 - .5, .9), { k: 1.3, r: 1.4, duman: 2.4 }); O.ates(O.yol(S0 + 5, 4, .3), { k: .6, r: .8 }); shadowDirty(); } } },
    adim: [
      { t: 'isle', ad: 'Bırakılmış telsizle muhriplere seslen', duyur: 'Vadinin ağzını beton duvar ve bir sığınak tutuyor. Telsizi bul!', yazi: 'Koordinatı bildir', tut: 3, ses: () => sfx.mors(), nokta: [{ p: tp.clone(), r: 2.4, dy: 1.1 }] },
      { t: 'savun', ad: 'Donanma nişan alana kadar dayan', duyur: 'Mesaj ulaştı: atış başlayana kadar yerini koru', sure: 24, r: 10, yer: tp.clone(), kayit: kayit(O, 48), kare: (O, dt) => { if ((dT -= dt) < 0) { dT = 5; O.S.squad.dalga(O.S.s + 26); } } },
      { t: 'bekle', ad: 'Donanma ateşi: yarığın açılmasını bekle', olay: 'salvo', yer: O.yol(S0, 3), dy: 3, bas: O => O.baslat('salvo') },
      { t: 'git', ad: 'Enkazın solundan köye geç', duyur: 'Yol açıldı: enkazı geç, köye gir', s: S0 + 12, yer: O.yol(S0 + 14, -2), kayit: kayit(O, 90) },
    ],
  };
}
/** komuta sığınağı: mayın haritası, sonra çöken tünelden kaçış */
function komuta(O) {
  const p = bos(O, 3, 3.3, 3), h = esya(O, 3, p, { ry: O.B.a + .3 }), sar = sarsinti(O, 3.2), yer = [[-3, .1, -1.5], [2, .1, -5], [6.6, -3.3, -1], [2.5, -3.3, 3], [-2, -3.3, -1], [-5, -3.3, -5]].map(q => bos(O, ...q)), d = dusen(O, 'beton', yer, 2.6, { ara: 1.5, n: 5 });
  return { olay: { cok: { sure: 35, an: [[.1, () => { msg('Donanma ateşi sığınağa düşüyor: tavan çöküyor!', 3); O.sars(p, 1); sfx.cokme(p); }]], kare: (t, dt) => { d.kare(t, dt); if (dt && O.S.icerde) sar(dt); } } },
    adim: [
      { t: 'isle', ad: 'Mayın haritasını bul', duyur: 'Üst kattaki harita masasını bul', yazi: 'Haritayı al', tut: 1.6, nokta: [{ p, dy: .9, yap: () => h.al() }] },
      { t: 'kac', ad: 'Sığınak çöküyor: tünelden çık', duyur: 'Harita sende. 35 saniyede alt kattaki tünelden çık!', sure: 35, olay: ['cok'], kayit: { x: p.x, z: p.z, y: p.y, a: O.B.a }, bas: O => O.baslat('cok'), patla: O => O.patla(O.ic(0, 1, 0), 2) },
    ] };
}

/* ---------- 3. Batarya sahası (kurgu): zincirleme patlama, devrilen gözetleme kulesi ---------- */
function batarya(O) {
  const { W } = O, TP = [[106, 4.5], [142, -5]], KS = 184, _ = O.agda = true, toplar = TP.map(([s, l]) => { const p = yolBos(O, s, l), g = O.model('flak88', {}), a = O.aci(s) - PI / 2; O.koy(g, p, a); g.children.forEach(m => O.kati(m)); O.engel(p, 1.5, 1.8, a, 0, 1.6); return { g, p, a, s, l: W.path.project(p.x, p.z, s, {}).l }; });
  const cp = yolBos(O, 168, 5.5), yig = O.kutu('tahta', [[1.5, .6, .8, 0, 0, 0, 0, 0xb09a78], [1.5, .6, .8, 1.7, 0, .1, .1, 0xa8906c], [1.5, .6, .8, 0, 0, 1, 0, 0xb8a080], [1.5, .6, .8, 1.6, 0, 1.1, -.1, 0xb09a78], [1.5, .6, .8, .7, .6, .5, .05, 0xa8906c], [1.2, .5, .8, .8, 1.2, .5, .3, 0xb8a080]]); O.koy(yig, cp, O.aci(168)); const ye = O.engel(cp, 1.8, 1.1, O.aci(168), 0, 1.5); O.kati(yig);
  /* kule: patlamanın itişiyle yolun üstüne devrilir */
  const [e0] = W.edges(KS), kule = O.model('kule', { yerel: 1, renk: 0x8c7a66 }), kb = new THREE.Group(), ka = O.aci(KS) + PI / 2, kp = O.yol(KS, e0 + 6); O.g.add(kb); kb.add(kule); kule.position.set(0, 0, -1.9); O.koy(kb, kp, ka); const ke = O.engel(kp, 1.8, 1.9, ka, 0, 3), pr = perde(O, KS, e0 - 3, W.edges(KS)[1] + 3, [-9.5, 7], { h: 2.5 }); O.sinir = KS - 1; const devir = t => { const u = clamp(t / 2.5, 0, 1), th = 1.5 * (u < 1 ? u ** 2.6 : 1) - (t > 2.5 ? .035 * Math.exp(-(t - 2.5) * 3) * Math.abs(Math.sin((t - 2.5) * 8)) : 0); kb.rotation.set(th, ka, 0, 'YXZ'); kb.updateMatrixWorld(true); };
  const NK = [...toplar.map(q => W.path.at(q.s - 2.2, q.l, {})).map(q => new V3(q.x, W.floor(q.x, q.z), q.z)), yolBos(O, 165.6, 5)], tr = NK.map((p, i) => { const g = nesne2(O, 7); O.koy(g, i < 2 ? A.copy(toplar[i].p).setY(toplar[i].p.y + 1.55).clone() : A.copy(cp).setY(cp.y + .62).clone(), 0); g.visible = false; return g; }), vur = [0, 0]; let tT = 2;
  O.her = dt => { if (O.S.icerde || O.bitti('zincir') || O.olay.zincir?.t > 2 || (tT -= dt) > 0) return; tT = rand(3.2, 5); const i = Math.random() < .5 ? 0 : 1, q = toplar[i]; if (vur[i]) return; const n = O.yol(q.s, q.l - 3.6, 1.9), h = O.yol(q.s + rand(-30, 30), q.l - 90, 4); O.iz(n, h, 0xffe0a0, 320); O.toz(n, 4, .9, 0x9a948a); for (let k = 0; k < 6; k++) particle(n, { color: 0xffb050, hdr: 5, size: 1.1, grow: 4, life: .16, a: .8, vx: rand(-3, 3), vy: rand(-1, 2), vz: rand(-3, 3) }); sfx.boom(n); };
  const topY = (i, k) => { const q = toplar[i]; O.koy(q.g, A.copy(q.p).setY(q.p.y + .1 * k), q.a + .35 * k, .12 * k, (i ? -.34 : .34) * k); };
  return {
    olay: { zincir: { sure: 11, bas: hemen => { if (!hemen) msg('Termitler tutuştu: cephanelikten uzaklaş!', 3); }, an: [[2.4, () => { O.patla(A.copy(toplar[0].p).setY(toplar[0].p.y + 1), 1.6, { hasar: 260, r: 8 }); sfx.carpma(toplar[0].p); }], [3.6, () => { O.patla(A.copy(toplar[1].p).setY(toplar[1].p.y + 1), 1.6, { hasar: 260, r: 8 }); sfx.carpma(toplar[1].p); }], [5, () => { const p = A.copy(cp).setY(cp.y + 1).clone(); O.patla(p, 3, { hasar: 320, r: 11 }); sfx.carpma(p); O.sars(p, 1.6); O.toz(p, 40, 3, 0x7a7064); O.kivilcim(p, 90, 16); }], ...[5.4, 5.8, 6.1, 6.7].map(t => [t, () => O.patla(C.set(cp.x + rand(-4, 4), cp.y + rand(.5, 2), cp.z + rand(-4, 4)), 1.1)]), [5.9, () => { msg('Gözetleme kulesi devriliyor!', 2.6); sfx.inilti(kp, 3, 1.3); }], [8, () => { const p = O.yol(KS, 1); sfx.carpma(p); O.sars(p, 1.3); for (const l of [-5, -2, 1, 4]) O.toz(O.yol(KS, l), 9, 1.4); if (!O.S.icerde && Math.abs(O.S.s - KS) < 4) hurt(80); }]],
      kare: t => { topY(0, yum((t - 2.4) / .6)); topY(1, yum((t - 3.6) / .6)); yig.visible = t < 5; devir(t - 5.5); pr.kare(clamp((t - 7.5) / .7, 0, 1), 1.4); tr.forEach((g, i) => { g.visible = t < [2.4, 3.6, 5][i]; }); },
      son: () => { yig.visible = false; O.kaldir(O.col, ye); O.sol.filter(q => q.bag == yig).forEach(q => O.kaldir(O.sol, q)); toplar.forEach((q, i) => { topY(i, 1); O.ates(new V3(0, 1, 0), { ust: q.g, k: .9, r: .7 }); }); O.sol.filter(q => toplar.some(t => t.g == q.bag?.parent)).forEach(q => O.tasi(q)); devir(9); pr.kare(9, 1.4); pr.son(); O.kaldir(O.col, ke); kb.traverse(m => m.isMesh && O.kati(m)); O.engelAg(kb, .5, 1.7); O.sinir = null; O.yolAgi(); O.ates(A.copy(cp).setY(cp.y + .1).clone(), { k: 1.6, r: 1.8, duman: 2 }); shadowDirty(); } } },
    adim: [
      { t: 'isle', ad: 'Topları ve cephaneyi termitle', duyur: 'İki top ve bir cephane yığını: hangi sırayla istersen termitle', yazi: 'Termiti yerleştir', tut: 1.9, ses: q => sfx.pin?.(q), nokta: NK.map((p, i) => ({ p, r: 2.5, dy: 1.2, yap: hemen => { vur[i] = 1; tr[i].visible = true; if (!hemen) O.kivilcim(tr[i].position, 24, 5); } })) },
      { t: 'bekle', ad: 'Cephanelik havaya uçuyor', olay: 'zincir', yer: O.yol(KS, 0), dy: 4, kayit: kayit(O, 154), bas: O => O.baslat('zincir') },
      { t: 'git', ad: 'Devrilen kuleyi aş', duyur: 'Kule duvarı yardı: açıklıktan geç', s: KS + 9, yer: O.yol(KS + 11, 0) },
    ],
  };
}
/** ateş idare kulesi: telefon santralini kes, işaret fişeği at */
function kule(O) {
  const p = bos(O, 0, -3, -2), g = O.nesne(1, p, O.B.a), f = bos(O, 0, 6.5, 2), gz = new V3(), fis = O.lamba(gz, { c: 0x60ff70, boy: 4, on: false }); O.isikla(g); O.engel(p, .45, .25, O.B.a, 0, 1.9); O.kati(g.children[0]); let sus = 0, dT = 1;
  return { olay: { fisek: { sure: 9, bas: () => { fis.on = true; sfx.toss?.(); }, kare: (t, dt) => { gz.copy(O.ic(0, 9.7 + 30 * (1 - Math.exp(-t * 1.6)) - t * 1.2, 16)); if (dt && Math.random() < dt * 20) particle(gz, { color: 0x80ff90, hdr: 3, size: .5, grow: .6, life: 1.6, a: .5, vy: -1 }); }, an: [[2.5, () => msg('Gemiler yeşil fişeği gördü: ateşi ileri kaydırıyorlar', 3)], ...[4, 5.2, 6].map(t => [t, () => { const q = O.ic(rand(-40, 40), 1, -rand(50, 90)); O.patla(q, 2.4); }])], son: () => { fis.on = false; } } },
    adim: [
      { t: 'isle', ad: 'Bodrumdaki santrali kes', duyur: 'Bataryanın telefon santrali bodrumda: hattı kes', yazi: 'Kabloları kes', tut: 2, nokta: [{ p, r: 2.4, dy: 1.3, yap: hemen => { sus = 1; if (!hemen) { O.kivilcim(A.copy(p).setY(p.y + 1.4), 40, 5); msg('Hat kesildi: batarya sağır kaldı', 2.4); } } }] },
      { t: 'isle', ad: 'Üst kattan işaret fişeği at', duyur: 'Gemiler burayı dövmesin: üst kattan yeşil fişek at', yazi: 'Fişeği at', tut: 1.2, nokta: [{ p: f, r: 2.6, dy: 1.3 }] },
      { t: 'savun', ad: 'İşaret görülene kadar katı tut', sure: 16, r: 8, yer: f, olay: ['fisek'], bas: O => O.baslat('fisek'), kare: (O, dt) => { if ((dT -= dt) < 0) { dT = 6; const q = O.S.squad; q.dalga(q.ilerleme()); } } },
    ] };
}
export const dis = [dogGreen, vierville, batarya], ic = [kazamat, komuta, kule];
