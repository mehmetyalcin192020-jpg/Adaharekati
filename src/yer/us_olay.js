/* Sidi Haneish'in canlı olayları ve görevleri. Tarihte olanlar: farları sönük on sekiz cipin dolunayda yürüyüşü, pist ışıklarının inen bir bombardıman uçağı için birden yanması, Stirling'in yeşil işaret fişeği,
   V düzeninde akın, uçakların sırayla tutuşması, Mayne'in bir uçağın motoruna elle bomba koyması, Lewes bombası (yağ, patlayıcı ve termit), şafaktan önce küçük gruplar hâlinde çekilme.
   Kurgu olanlar: ana kapı, hangarda bomba hazırlama, bomba deposu, yakıt sahasından tek ciple kaçış ve uçuş kulesi */
import * as THREE from 'three';
import { G, P } from '../state.js';
import { camera, shadowDirty } from '../scene.js';
import { sfx } from '../audio.js';
import { msg, hurt } from '../game.js';
import { particle } from '../effects.js';
import { rand, clamp } from '../utils.js';
import { yum, kayit, bos, yolBos, nesne2, nesne4, koy3, koy4, dizi, golet, sarsinti, yolArac, topAt, parcala, yakar } from './ortak_olay.js';

const V3 = THREE.Vector3, PI = Math.PI, A = new V3(), C = new V3(), KUM = 0x8a7c66;
const nerede = O => O.W.path.project(camera.position.x, camera.position.z, O.S.s, {});
/** parça seçiciler: 0 gövde, 1 sağ kanat, 2 sol kanat, 3 kuyruk, 4 burun */
const av = (x, y, z) => z < -2 ? 3 : Math.abs(x) > .95 && y < 2.2 ? (x > 0 ? 1 : 2) : z > 1.7 ? 4 : 0, nk = (x, y, z) => z < -3.6 ? 3 : Math.abs(x) > 2.3 ? (x > 0 ? 1 : 2) : z > 5.2 ? 4 : 0;
const AV = [{ v: [.2, 2.4, 0], son: [.06, .1, .14] }, { v: [3, 6, -.6], son: [.05, .5, PI - .08], tur: [0, 0] }, { v: [-2.2, 4.6, 1], son: [.08, -.4, .12], tur: [1, 0] }, { v: [.8, 5, -3.2], son: [.3, .9, .5], tur: [0, 0] }, { v: [.3, 3.4, 4.2], son: [.5, -.6, .2], tur: [1, 0] }];
const NK = [{ v: [0, 2, 0], son: [.05, .04, .08] }, { v: [3.4, 7.4, 2], son: [.04, .32, PI - .06] }, { v: [-2.6, 5, -1.4], son: [.06, -.2, .1] }, { v: [1.6, 6, -4.4], son: [.12, .7, .35] }, { v: [.6, 5, 5], son: [.5, .5, .1], tur: [1, 0] }];

/* ---------- 1. Çöl yaklaşması: sönük farlar, tel, ışıldak, kapıya akın ---------- */
function akin(O) {
  O.agda = true; const { W } = O, B0 = 161, TS = 86;
  /* üç cip: önce durur, sonra V düzeninde kapıya sürer */
  const J = [[20, 3, 3.6, 0], [28, -3.2, -4, .9], [12, -2.8, 0, 1.7]].map(([s, l, l2, g], i) => { const c = yolArac(O, 'cip', { s, hx: .95, hz: 1.9, renk: 0xd8cba8 }), y = PI + [.25, -.2, .06][i]; c.git(s, l, y); O.isikla(c.g); const p = yolBos(O, s + 1.6, l + (l > 0 ? -1.9 : 1.9)), f = [-1, 1].map(k => O.lamba(new V3(k * .52, .86, 1.72), { c: 0xffe2a8, boy: 1, ust: c.g })); return { c, s, l, l2, g, y, p, f, i }; });
  const ort = J.map(q => { const u = O.kutu('cuval', [[1.5, .34, .05, 0, .70, 1.80, 0, 0x9a8a68]], { ust: q.c.g }); u.visible = false; return u; });
  /* dikenli tel: iki parça kesilince ortası açılır */
  const e = W.edges(TS), ta = O.aci(TS), tp = O.yol(TS, 0), kat = (a, b) => { const r = [], n = Math.ceil((b - a) / 2.9); for (let i = 0; i < n; i++) for (const [y, z] of [[0, -.4], [0, .4], [.7, 0]]) r.push([a + (i + .5) * (b - a) / n, y, z, rand(-.05, .05)]); return r; };
  for (const [a, b] of [[e[0] - 5, -3], [3, e[1] + 5]]) { const g = dizi(O, 6, kat(a, b), { golge: true }); O.koy(g, tp, ta); O.isikla(g); O.engel(O.yol(TS, (a + b) / 2), (b - a) / 2, .7, ta, 0, 1.5); }
  const tel = [-1.5, 1.5].map((x, i) => { const g = dizi(O, 6, [[0, 0, -.4], [0, 0, .4], [0, .7, 0]], { golge: true }), p = O.yol(TS, x); O.koy(g, p, ta); O.isikla(g); return { g, p, x, t: -1, n: yolBos(O, TS - 1.5, x), e: O.engel(p, 1.5, .7, ta, 0, 1.5), i }; }), mk = koy4(O, 9, O.yol(TS - 2, 0, .02), ta + 1); O.sinir = TS - .9;
  /* ışıldaklar ve yerdeki lekeleri */
  const lk = new THREE.CircleGeometry(3, 28).rotateX(-PI / 2), rk = new Float32Array(lk.attributes.position.count * 3).fill(.04); rk.fill(.55, 0, 3); lk.setAttribute('color', new THREE.BufferAttribute(rk, 3)); O.kendi.push(lk); const lm = new THREE.MeshBasicMaterial({ color: 0xcfe0ff, vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, polygonOffset: true, polygonOffsetFactor: -3 }); O.kendi.push(lm);
  const hz = [[B0 - 6, 11.5, 0], [B0 - 6, -11.5, 2.4]].map(([s, l, f]) => { const p = O.yol(s, l, 9.3), h = O.huzme(p), d = new THREE.Mesh(lk, lm); d.renderOrder = 3; O.g.add(d); return { h, d, f, s: 0, l: 0 }; }); let acikT = 1, hT = 0, uy = 0;
  /* inen uçak ve bariyer kolu */
  const uc = O.model('ju52', { yerel: 1 }); uc.visible = false; const kp = O.yol(B0, -5, 1.15), kol = O.kutu('sac', Array.from({ length: 10 }, (_, i) => [1, .13, .13, .5 + i, 0, 0, 0, i % 2 ? 0xb02a1c : 0xd8d4c8])); const ta1 = O.aci(B0); let fisek = 0; O.koy(kol, kp, ta1); O.isikla(kol); const ke = O.engel(O.yol(B0, 0), 5, .15, ta1, 0, 1.4); const T0 = 5.2, uY = t => [70 + t * 30, -7 + t * .5, Math.max(1.2, 26 - t * 3.1)];
  const isik = Array.from({ length: 10 }, (_, i) => { const s = 170 + (i >> 1) * 13; return O.lamba(O.yol(s, (i % 2 ? 1 : -1) * (W.edges(s)[1] - 1), .4), { c: i > 7 ? 0x50ff90 : 0xffffff, boy: 1.4, on: false }); });
  const poz = (t, dt) => { for (const q of J) { const u = clamp((t - T0 - q.g) / 6.2, 0, 1), s0 = t > .5 ? 98 - q.g * 6 : q.s, S1 = 212 - q.g * 7; const v = s0 + (S1 - s0) * yum(u * .92 + .04), l = (t > .5 ? q.l2 : q.l) + (u > .7 ? (q.l2 > 0 ? 1 : -1) * 4.6 * yum((u - .7) / .3) : 0); q.c.git(v, l, t > .5 ? PI : q.y, u > 0 && u < 1 ? dt : 0); if (dt && u > 0 && u < 1) for (const d of G.enemies) if (!d.dead && d.g.position.distanceTo(q.c.g.position) < 2.6) O.patla(A.copy(d.g.position).setY(d.g.position.y + .4), .15, { hasar: 400, r: 1.2 }); } };
  O.her = dt => {
    if (O.S.icerde) return; for (const q of tel) if (q.t >= 0 && q.t < 2) { q.t += dt; const u = Math.min(1, q.t / .7), k = q.i ? 1 : -1; O.koy(q.g, A.set(q.p.x + Math.cos(ta0) * k * 1.6 * u, q.p.y + .3 * Math.sin(u * PI), q.p.z - Math.sin(ta0) * k * 1.6 * u), ta0 + k * .9 * u); }
    if (!acikT) return; uy += dt; const c = nerede(O); let goz = false; for (const q of hz) { q.s = 118 + 17 * Math.sin(uy * .42 + q.f); q.l = 7.5 * Math.sin(uy * .67 + q.f * 1.7); const p = O.yol(q.s, q.l, .06); q.h.bak(p); O.koy(q.d, p, 0); if (Math.hypot(p.x - camera.position.x, p.z - camera.position.z) < 2.9) goz = true; }
    if (c.s > 92 && c.s < 146) { if (goz) { hT += dt; if (hT > .5) { hT = -.7; hurt(P.low ? 5 : 11); msg('Işıldağa yakalandın: gölgeye geç!', 1.2); const n = O.yol(B0 - 6, 11.5, 8.6); for (let i = 0; i < 4; i++) O.iz(n, A.copy(camera.position).add(C.set(rand(-1, 1), rand(-1.5, 0), rand(-1, 1))).clone(), 0xffe090, 360); sfx.enemyShot?.(n); } } else hT = Math.max(0, hT - dt); }
  }; const ta0 = O.aci(TS);
  return {
    olay: { akin: { sure: 15, bas: hemen => { acikT = 0; for (const q of hz) { q.h.kapat(); q.d.visible = false; } for (const l of isik) l.on = true; uc.visible = !hemen; if (!hemen) { msg('Pist ışıkları yandı! İnen bir uçak için…', 3); sfx.inilti(O.yol(90, 0, 24), 5, 1.2); } },
      an: [[2.4, () => sfx.makine(uc.position, 2)], [4.6, () => { const p = O.yol(100, 0, 2); for (let i = 0; i < 30; i++) particle(A.set(p.x, p.y + 1 + i * .55, p.z), { color: 0x50ff70, hdr: 4, size: .22, life: 1 + i * .04, a: .8 }); fisek = 9; sfx.toss?.(); msg('Yeşil fişek: hücum! Ciplerin arkasında kal', 3); }], [T0 + 3.1, () => { const p = O.yol(B0, 1, 1); O.kivilcim(p, 40, 11); sfx.carpma(p); O.sars(p, 1); O.toz(p, 10, 1.4, KUM); O.kaldir(O.col, ke); }], ...[6.6, 7.4, 8.1, 9, 9.7, 10.6].map((t, i) => [t, () => { const q = J[i % 3].c.g; for (let k = 0; k < 9; k++) { A.set(rand(-.3, .3), 1.5, 1.4).applyMatrix4(q.matrixWorld); O.iz(A.clone(), O.yol(Math.min(238, J[i % 3].c.s + 40), rand(-14, 14), rand(.5, 5)), 0xff9a50, 260 + k * 12); } sfx.enemyShot?.(q.position); }]), [9.4, () => { const p = O.yol(198, 12.5, 1.2); O.patla(p, 2); O.toz(p, 12, 1.6, KUM); }], [11, () => { const p = O.yol(176, -13, 1.2); O.patla(p, 1.6); }]],
      kare: (t, dt) => { const [s, l, y] = uY(t), p = O.yol(clamp(s, 0, 239), l), b = O.W.base(120); O.koy(uc, A.set(p.x, b + y, p.z), O.aci(clamp(s, 0, 239)) + PI, .05, .04 * Math.sin(t)); uc.visible = dt > 0 && s < 236; poz(t, dt); const u = clamp((t - T0 - 3.1) / 1.3, 0, 1); O.koy(kol, C.copy(kp).add(A.set(Math.cos(ta1) * 3 * u - Math.sin(ta1) * 6 * u, 2.4 * Math.sin(u * PI) - 1.0 * u, -Math.sin(ta1) * 3 * u - Math.cos(ta1) * 6 * u)), ta1 + 2.2 * u, u * 6, .3 * Math.sin(u * PI)); if (fisek > 0 && dt) { fisek -= dt; const q = O.yol(104, 2, 34 - (9 - fisek) * 1.6); particle(q, { color: 0x60ff80, hdr: 6, size: 1.1, life: .12, a: .9 }); particle(q, { color: 0x305038, size: .5, grow: .8, life: 1.6, a: .3, vy: 1 }); } },
      son: hemen => { uc.visible = false; if (hemen) O.kaldir(O.col, ke); O.sinir = null; O.ates(O.yol(198, 13, .3), { k: 1.6, r: 1.6, duman: 2 }); O.yolAgi(); shadowDirty(); if (!hemen) msg('Kapı kırıldı. Bakım hangarına gir!', 3); } } },
    adim: [
      { t: 'isle', ad: 'Ciplerin farlarını ört', duyur: 'Seksen kilometreyi farsız geldik. Üsse yaklaşmadan üç cipin farlarını bezle ört', yazi: 'Farları ört', tut: 1.2, nokta: J.map((q, i) => ({ p: q.p, r: 2.3, dy: .8, yap: () => { for (const f of q.f) f.on = false; ort[i].visible = true; } })) },
      { t: 'isle', ad: 'Dikenli teli kes', duyur: 'Cipler ardından gelecek: çevre telini makasla kes', yazi: 'Teli kes', tut: 2, kayit: kayit(O, 34), ses: p => { sfx.kur(p); sfx.kivil?.(p); }, nokta: tel.map(q => ({ p: q.n, r: 2.1, dy: .9, yap: hemen => { q.t = hemen ? 1.9 : 0; O.kaldir(O.col, q.e); mk.visible = false; if (tel.every(k => k.t >= 0)) { O.sinir = B0 - 13; O.yolAgi(); } } })) },
      { t: 'git', ad: 'Işıldaklara yakalanmadan kapıya sokul', duyur: 'İki ışıldak yolu tarıyor: ışığın dışında kal', s: B0 - 17, yer: O.yol(B0 - 15, 6.5), kayit: kayit(O, TS + 4) },
      { t: 'bekle', ad: 'Akın başlıyor: yolun kenarında kal', olay: 'akin', yer: O.yol(B0 - 12, 8.5), dy: 1.4, kayit: kayit(O, B0 - 18, 7.5), bas: O => { O.sinir = B0 - 9; O.baslat('akin'); } },
    ],
  };
}
/** Bakım hangarı: Lewes bombasının üç malzemesi ve hazırlanması */
function hangar(O) {
  const N = [[-6, .1, 6], [6.5, .1, 1.5], [-6.5, .1, -2]].map(q => bos(O, ...q)), kt = [], g = [koy4(O, 8, N[0], O.B.a + .4), (() => { const q = nesne2(O, 7); O.koy(q, N[1], O.B.a + .8); O.isikla(q); return q; })(), koy3(O, 8, N[2], O.B.a - .5)]; void kt;
  const t = bos(O, 4, .1, -6), masa = O.kutu('tahta', [[1.9, .07, .8, 0, .82, 0, 0, 0xa08a68], ...[[-.85, -.3], [.85, -.3], [-.85, .3], [.85, .3]].map(([x, z]) => [.09, .82, .09, x, 0, z, 0, 0x7a684e])]); O.koy(masa, t, O.B.a); O.isikla(masa); O.kati(masa, null, 'wood'); O.engel(t, .95, .4, O.B.a, 0, .88); const b = [-.6, -.2, .2, .6].map(x => { const q = koy4(O, 0, A.set(x, .86, rand(-.1, .1)).applyMatrix4(masa.matrixWorld).clone(), O.B.a + rand(0, 6)); q.visible = false; return q; }), l = O.lamba(A.set(0, 2.1, 0).applyMatrix4(masa.matrixWorld).clone(), { c: 0xffc070, boy: .7 }); void l;
  return { olay: {}, adim: [
    { t: 'isle', ad: 'Lewes bombası için malzeme topla', duyur: 'Tek bir küçük torba hem patlamalı hem yakmalı: dinamit, termit ve motor yağı bul', yazi: 'Malzemeyi al', tut: 1.3, nokta: N.map((p, i) => ({ p, r: 2.3, dy: .6, yap: () => { g[i].visible = false; } })) },
    { t: 'isle', ad: 'Tezgâhta bombaları hazırla', duyur: 'Tezgâhta karışımı torbalara doldur, kalem fünyeleri tak', yazi: 'Bombaları hazırla', tut: 3.4, nokta: [{ p: t, r: 2.5, dy: 1.2, kare: q => b.forEach((k, i) => { k.visible = q > (i + .6) / 4.4; }), yap: () => { for (const k of b) k.visible = true; } }] },
  ] };
}

/* ---------- 2. Apron: uçaklara konan bombalar sırayla patlar ---------- */
function apron(O) {
  O.agda = true; const { W } = O, S0 = 128, U = [['bf109', 36, -9.5, 1.9, 2.7], ['bf109', 70, -10, 2, 2.7], ['bf109', 100, 8.5, -1.2, 2.7], ['ju52', 156, -6.5, PI / 2 + .12, 3.4]].map(([ad, s, l, r, d], i) => {
    const p = O.yol(s, l), ry = O.aci(s) + r, b = ad == 'ju52', u = parcala(O, ad, p, ry, b ? nk : av, b ? NK : AV), k = u.sag.children.map(m => O.kati(m)), col = []; const n0 = O.col.length; O.engelAg(u.sag, .5, 1.8, .8); col.push(...O.col.slice(n0));
    const ko = b ? [1.6, 1.2, 6.4] : [.75, 1.6, 1.4], bp = A.set(...ko).applyMatrix4(u.sag.matrixWorld).clone(), bm = koy4(O, 0, bp, ry), lb = O.lamba(bp.clone().add(new V3(0, .2, 0)), { boy: .5, yan: 12, on: false }); bm.visible = false; const n = yolBos(O, s - (b ? 9 : 2.6), b ? 4.5 : l + (l > 0 ? -2.6 : 2.6)); return { ad, s, l, u, k, col, bm, lb, n, b, i, at: [] };
  });
  { const q = U[3], w = A.set(4.6, 0, 7.6).applyMatrix4(q.u.sag.matrixWorld), pr = W.path.project(w.x, w.z, q.s, {}); q.n = yolBos(O, pr.s, pr.l); }
  const sira = [0, 1, 2, 3], T = [3, 5, 7, 10], SS = 126, siper = yolBos(O, SS, 9), tb = O.model('torba', {}); O.koy(tb, O.yol(SS + 2.2, 9), O.aci(SS)); O.isikla(tb); O.engel(O.yol(SS + 2.2, 9), 1.3, .5, O.aci(SS), 0, 1); O.kati(tb.children[0], null, 'sand'); O.sinir = null;
  const at = []; const yk = yakar(O, at, 1.7); O.her = dt => yk(dt);
  const boz = q => { for (const k of q.k) O.kaldir(O.sol, k); for (const c of q.col) O.kaldir(O.col, c); q.bm.visible = q.lb.on = false; };
  return {
    olay: { zincir: { sure: 15.5, bas: hemen => { if (!hemen) msg('Kalem fünyeler eriyor: yere yat!', 2.6); },
      an: U.flatMap((q, i) => [[T[i], () => { boz(q); const p = A.copy(q.u.p).setY(q.u.p.y + 1.4).clone(); O.patla(p, q.b ? 3 : 1.9, { hasar: 260, r: q.b ? 9 : 6 }); O.toz(p, q.b ? 26 : 12, 2, KUM); O.kivilcim(p, 40, 12); O.sars(p, q.b ? 1.7 : .8); if (q.b) { sfx.carpma(p); msg('Nakliye uçağı havaya uçtu: parçalar yola saçılıyor!', 3); } }], [T[i] + .5, () => { const p = A.copy(q.u.p).setY(q.u.p.y + .6).clone(); q.at = [O.ates(p, { k: q.b ? 2.6 : 1.6, r: q.b ? 2.6 : 1.3, duman: 2.2 })]; at.push(...q.at); }], [T[i] + 1.4, () => sfx.cokme(q.u.p)]]),
      kare: t => { U.forEach((q, i) => q.u.kare(t - T[i])); },
      son: hemen => { for (const q of U) { if (hemen) boz(q); q.u.kare(99); q.u.son(); if (!q.at.length) { q.at = [O.ates(A.copy(q.u.p).setY(q.u.p.y + .6).clone(), { k: q.b ? 2.6 : 1.6, r: q.b ? 2.6 : 1.3, duman: 2.2 })]; at.push(...q.at); } } O.ates(O.yol(160, 6, .4), { k: 1.1, r: 1 }); O.sinir = null; O.yolAgi(); shadowDirty(); if (!hemen) msg('Dört uçak yanıyor. Enkazın arasından depo ağzına', 3.2); } } },
    adim: [
      { t: 'isle', ad: 'Uçaklara Lewes bombası koy', duyur: 'Cephane bitiyor: Mayne gibi elle koy. Dört uçağın kanat köküne ve motoruna birer bomba', yazi: 'Bombayı yerleştir', tut: 1.7, nokta: U.map(q => ({ p: q.n, r: q.b ? 2.6 : 2.4, dy: 1.5, yap: () => { q.bm.visible = q.lb.on = true; } })) },
      { t: 'git', ad: 'Torbaların arkasına geç', duyur: 'Fünyeler çalışıyor: pistin sağındaki torbaların arkasına geç', yer: siper, r: 2.2, kayit: kayit(O, SS - 3, 8), bas: () => { O.sinir = S0 + 40; } },
      { t: 'bekle', ad: 'Uçaklar sırayla patlıyor', olay: 'zincir', yer: O.yol(SS + 1, 9, 1), dy: 1.4, kayit: kayit(O, SS - 1, 9), bas: O => { O.sinir = SS + 1.4; O.baslat('zincir'); } },
    ],
  };
}
/** Yer altı deposu: uçak bombaları arasına saatli bombalar */
function depo(O) {
  const N = [[4, .1, 4], [-3, -3.2, 0], [3, -6.5, -4]].map(q => bos(O, ...q)), b = N.map((p, i) => { const s = koy4(O, 8, A.copy(p).add(C.set(Math.cos(O.B.a) * .6, 0, -Math.sin(O.B.a) * .6)).clone(), O.B.a + i, [.31, .18, .24]), q = koy4(O, 0, A.copy(s.position).setY(s.position.y + .2).clone(), i), l = O.lamba(A.copy(s.position).setY(s.position.y + .5).clone(), { boy: .5, yan: 12, on: false }); q.visible = false; return { q, l }; }), sar = sarsinti(O, 3, 2.9);
  return { olay: { fitil: { sure: 46, an: [[16, () => { sfx.cokme(N[0]); msg('Üst kat çöküyor!', 2); }]], kare: (t, dt) => { if (dt && O.S.icerde && t > 4) sar(dt * (1 + t / 20)); } } },
    adim: [
      { t: 'isle', ad: 'Bomba istiflerine saatli bomba koy', duyur: 'Uçaklar yandı, sıra bombalarında: üç kata birer Lewes bombası bırak', yazi: 'Bombayı yerleştir', tut: 1.7, nokta: N.map((p, i) => ({ p, r: 2.3, dy: .7, yap: () => { b[i].q.visible = b[i].l.on = true; } })) },
      { t: 'kac', ad: 'Arka rampadan çık', duyur: 'Kırk beş saniyen var: arka rampadan çık!', sure: 45, olay: ['fitil'], bas: O => O.baslat('fitil'), patla: O => { for (const p of N) O.patla(A.copy(p).clone(), 2.6); } },
    ] };
}

/* ---------- 3. Yakıt sahası: ciple kaçış ---------- */
function kacis(O) {
  const { W } = O, S1 = 196, cp = yolArac(O, 'cip', { s: 13, hx: .95, hz: 1.9, renk: 0xd8cba8 }), bp = yolBos(O, 12, -1.6); let s = 13, l = 1.6, hiz = 0, sur = false, vT = 0, yy = 0, sT = 0, onceki = null; cp.git(s, l, PI); O.isikla(cp.g);
  /* patlayan yakıt tankı: gövde, kapak, yola yayılan yanan yakıt */
  const TS = 60, tl = W.edges(TS)[0] - 3.4, tp = O.yol(TS, tl), R = 4.2, H = 6, sac = W.mat('sac', { tint: 0x8a948c }), yanik = W.mat('sac', { tint: 0x2c2826, side: THREE.DoubleSide }), silin = (r1, h, c) => { const g = new THREE.CylinderGeometry(r1, r1, h, 30, 6, !c).translate(0, h / 2, 0), P0 = g.attributes.position, K = new Float32Array(P0.count * 3).fill(1); for (let i = 0; i < K.length; i += 3) { const y = P0.getY(i / 3) / h; K[i] = K[i + 1] = K[i + 2] = .75 + .25 * y; } g.setAttribute('color', new THREE.BufferAttribute(K, 3)); O.kendi.push(g); return g; };
  const gv = new THREE.Mesh(silin(R, H), sac), kp = new THREE.Mesh(silin(R + .06, .22, true), sac), ez = silin(R, H), E0 = ez.attributes.position; for (let i = 0; i < E0.count; i++) { const x = E0.getX(i), y = E0.getY(i), z = E0.getZ(i), a = Math.atan2(z, x), k = y / H, yr = 1 + k * k * (.28 * Math.sin(a * 5) + .14 * Math.sin(a * 11 + 1)); E0.setXYZ(i, x * yr, y * (.72 + .3 * Math.sin(a * 3 + 1) * k), z * yr); } ez.computeVertexNormals(); const gz = new THREE.Mesh(ez, yanik); gz.visible = false; for (const m of [gv, kp, gz]) { O.g.add(m); m.castShadow = m.receiveShadow = true; O.koy(m, tp, 0); O.isikla(m); } O.koy(kp, A.copy(tp).setY(tp.y + H).clone(), 0); O.kati(gv); O.engel(tp, R * .8, R * .8, 0, 0, H);
  const gl = golet(O, TS + 4, -5.2, 9, 5.6, { renk: 0x080604, puruz: .4, yansi: .08 }), YN = [[TS + 1, -7], [TS + 5, -3], [TS + 9, -5.4], [TS + 4, -.8], [TS - 2, -4.2], [TS + 11, -2]].map(([a, b]) => O.ates(O.yol(a, b, .1), { k: 1.3, r: 1.5, duman: 1.2, on: false })); YN.forEach(a => { a.yak = 2; });
  /* yola çıkan kamyon ve bekleyen panzer */
  const km = yolArac(O, 'kamyon', { s: 112, hx: 1.3, hz: 3.4, renk: 0xe8d8ac }), KS = 114, kY = t => { const u = yum(t / 2.6); return [KS, 15 - 11.6 * u]; }; km.git(KS, 15, -PI / 2); const pz = yolArac(O, 'panzer4', { s: 172, renk: 0xe8dcae }); pz.git(172, -5.2, .25); O.isikla(pz.g); let pT = 2, kT = -1; const kA = O.ates(O.yol(KS, 3.4, 1.4), { k: 1.6, r: 1.4, duman: 2, on: false }); kA.yak = 0;
  const bin = () => { P.yaw = O.aci(s); P.pitch = 0; sur = true; P.low = false; yy = O.aci(s); onceki = null; sfx.makine(cp.g.position, 2); }, in_ = () => { sur = false; hiz = 0; const q = yolBos(O, s + .5, l > 0 ? l - 2.4 : l + 2.4); camera.position.x = q.x; camera.position.z = q.z; P.y = q.y + 1.7; P.vy = 0; P.air = false; O.S.kirli = true; };
  const yk = yakar(O, YN);
  const carp = (d, m) => { hiz = 3; hurt(d); sfx.carpma(cp.g.position); P.shake = Math.max(P.shake, .9); O.kivilcim(cp.g.position, 20, 7); if (m) msg(m, 1.4); };
  O.her = dt => {
    if (O.S.icerde) return; yk(dt); if (!sur) return;
    const K = G.keys, x = clamp((K.KeyD ? 1 : 0) - (K.KeyA ? 1 : 0) + G.move.x, -1, 1), z = clamp((K.KeyW ? 1 : 0) - (K.KeyS ? 1 : 0) - G.move.y, -1, 1), son = s > S1 - 14, he = son ? Math.max(1.5, (S1 - s) * .8) : 9 + z * 3.4; hiz += clamp(he - hiz, -9 * dt, 5 * dt); s = Math.min(S1, s + hiz * dt); vT += clamp(x * 6.5 - vT, -16 * dt, 16 * dt); l += vT * dt; const [e0, e1] = W.edges(s); if (l < e0 + 1.6 || l > e1 - 1.6) { l = clamp(l, e0 + 1.6, e1 - 1.6); vT *= -.3; }
    /* sert engeller: kamyon, panzer, duran siperler */
    const p = O.yol(s, l); for (const [q, r] of [[km, 3], [pz, 3]]) { const d = Math.hypot(q.g.position.x - p.x, q.g.position.z - p.z); if (d < r) { const b = W.path.project(q.g.position.x, q.g.position.z, s, {}); l = b.l + (l >= b.l ? 1 : -1) * (r + .1); vT = 0; if (hiz > 3.2) carp(14, 'Çarptın: yolu gözle!'); } }
    for (const c of W.col) { if (c.y1 != null && c.y1 < p.y + .5 || c.tall < .5) continue; const dx = p.x - c.x, dz = p.z - c.z, r = c.hx ? Math.hypot(Math.max(0, Math.abs(dx * c.c - dz * c.n) - c.hx), Math.max(0, Math.abs(dx * c.n + dz * c.c) - c.hz)) : Math.hypot(dx, dz) - c.r; if (r < 1) { const b = W.path.project(c.x, c.z, s, {}); l += (l >= b.l ? 1 : -1) * 1.4 * Math.min(1, dt * 12); if (hiz > 4) carp(5); } }
    cp.git(s, l, PI - vT * .07, dt); cp.g.rotation.z = -vT * .012; cp.g.rotation.x += .012 * Math.sin(s * 1.9) * Math.min(1, hiz / 6); cp.g.updateMatrixWorld(true);
    A.set(.36, 1.62, -.32).applyMatrix4(cp.g.matrixWorld); camera.position.x = A.x; camera.position.z = A.z; P.y = A.y + .04 * Math.sin(s * 2.3); P.vy = 0; P.air = false; P.jet = 0; P.taps = 0; P.low = false; const a = O.aci(s) - vT * .03; if (onceki != null) P.yaw += Math.atan2(Math.sin(a - onceki), Math.cos(a - onceki)); onceki = a; O.S.s = s;
    if ((sT -= dt) < 0) { sT = .1; const q = A.set(rand(-.6, .6), .2, -1.6).applyMatrix4(cp.g.matrixWorld); particle(q, { color: KUM, size: .7, grow: 1.6, life: rand(.8, 1.6), a: .32, vy: rand(.3, 1.2), vx: rand(-.6, .6), vz: rand(-.6, .6), drag: 1 }); }
    for (const e of G.enemies) if (!e.dead && e.g.position.distanceTo(cp.g.position) < 2.2) { O.patla(C.copy(e.g.position).setY(e.g.position.y + .4), .12, { hasar: 400, r: 1.1 }); hiz *= .8; }
    if (s > TS - 34) O.baslat('tank'); if (s > KS - 34) O.baslat('kamyon'); if (s > 110 && s < 170 && (pT -= dt) < 0) { pT = 2.1; const n = A.set(0, 1.95, 4.4).applyMatrix4(pz.g.matrixWorld).clone(), h = O.yol(s + rand(7, 12), l + rand(-4, 4), .2); topAt(O, n, h, 1.2, { hasar: 30, r: 3 }); O.toz(h, 6, 1.2, KUM); }
   
  };
  const son = () => { s = S1; l = 5.5; cp.git(s, l, PI + .3); };
  return {
    olay: {
      tank: { sure: 9, an: [[.1, () => { const p = A.copy(tp).setY(tp.y + 4).clone(); O.patla(p, 3.2); O.patla(O.yol(TS, tl + 4, 1), 1.8); O.toz(p, 20, 2.4, 0x2a2624); O.sars(p, 1.6); sfx.carpma(p); gv.visible = false; gz.visible = true; for (const a of YN) a.on = true; O.ates(A.copy(tp).setY(tp.y + 2).clone(), { k: 3.4, r: 3, duman: 2.6 }); msg('Yakıt tankı patladı: sağdan geç!', 2.2); }]], kare: t => { gl.git(yum(t / 2.4)); const u = Math.min(t, 3.1), y = H + 17 * u - 5.6 * u * u; O.koy(kp, C.copy(tp).add(A.set(Math.cos(O.aci(TS)) * -3.4 * u, Math.max(.2, y), Math.sin(O.aci(TS)) * 3.4 * u)), 0, u * 5.1, u * 2); if (t >= 3.1) O.koy(kp, C.setY(tp.y + .4), 0, .12, .08); }, son: () => { gv.visible = false; gz.visible = true; for (const a of YN) a.on = true; gl.git(1); } },
      kamyon: { sure: 5, bas: hemen => { if (!hemen) msg('Kamyon yolu kesiyor: soldan geç!', 2); }, an: [[2.7, () => { O.patla(O.yol(KS, 3.4, 1.4), 1.8); kA.on = true; }]], kare: (t, dt) => { const [a, b] = kY(t); km.git(a, b, -PI / 2, t < 2.6 ? dt : 0); }, son: () => { kA.on = true; } },
    },
    adim: [
      { t: 'isle', ad: 'Cipin direksiyonuna geç', duyur: 'Yeşil fişek! Geri çekiliyoruz: cipin direksiyonuna geç', yazi: 'Cipe bin', tut: 1.1, nokta: [{ p: bp, r: 2.6, dy: 1.2, yap: hemen => { if (!hemen) bin(); } }] },
      { t: 'git', ad: 'Ciple kuleye kadar sür', duyur: !G.desk ? 'Sol çubukla sür, sağ elle ateş et: alevlerden ve engellerden kaç' : 'A ve D ile direksiyon, W ve S ile hız, fareyle ateş: alevlerden ve engellerden kaç', yer: { x: 1e6, y: 0, z: 1e6 }, get s() { return S1 - 1; }, kayit: kayit(O, 9, -1), bas: () => { if (!sur) { s = 13; l = 1.6; bin(); } }, hemen: son, son: () => { if (sur) { in_(); msg('Kule önünde indin: içeri gir', 2.6); } } },
    ],
  };
}
/** Uçuş kulesi: telsiz susturulur, çatıdan dönüş işareti verilir */
function kule(O) {
  const t = bos(O, -1.5, 6.7, 4.6), tl = O.nesne(4, t, O.B.a + .5); O.isikla(tl); O.engel(t, .5, .4, O.B.a + .5, 0, .9); O.kati(tl.children[0]); const p = bos(O, -2.5, 9.9, 0), f = koy4(O, 4, p, O.B.a + .6), l = O.lamba(new V3(), { c: 0x60ff80, boy: 6, on: false }), kv = O.ates(A.copy(t).setY(t.y + .5).clone(), { k: .4, r: .2, on: false, hiz: .6 });
  return { olay: { isaret: { sure: 5.5, bas: hemen => { l.on = !hemen; if (!hemen) { sfx.toss?.(); O.kivilcim(p, 12, 5); } }, kare: (u, dt) => { const y = u < 1.5 ? 34 * yum(u / 1.7) : 33 - (u - 1.5) * 2.4; l.p.set(p.x + u * .7, p.y + 1.5 + y, p.z + u * .4); if (dt) for (let i = 0; i < 2; i++) particle(A.copy(l.p), { color: i ? 0x2c4a34 : 0x70ff90, hdr: i ? 1 : 5, size: i ? .7 : .5, grow: 1, life: i ? 2 : .25, a: i ? .3 : .9, vy: i ? .5 : -1 }); }, son: hemen => { l.on = false; if (!hemen) msg('Cipler üçer beşer çöle dağılıyor: damdan in ve katıl!', 3.4); } } },
    adim: [
      { t: 'isle', ad: 'Kulenin telsizini parçala', duyur: 'Stukaları çağıramasınlar: üçüncü kattaki telsizi parçala', yazi: 'Telsizi parçala', tut: 2, ses: q => { sfx.kur(q); sfx.kivil?.(q); }, nokta: [{ p: t, r: 2.4, dy: 1.1, kare: () => { if (Math.random() < .2) O.kivilcim(A.copy(t).setY(t.y + .7).clone(), 4, 3); }, yap: hemen => { kv.on = true; if (!hemen) O.patla(A.copy(t).setY(t.y + .5).clone(), .35); } }] },
      { t: 'isle', ad: 'Damdan yeşil fişeği at', duyur: 'Şafağa iki buçuk saat var: dama çık, dönüş işaretini ver', yazi: 'Fişeği at', tut: 1.6, ses: q => sfx.pin?.(q), nokta: [{ p, r: 2.4, dy: .7 }] },
      { t: 'bekle', ad: 'Dönüş işareti', olay: 'isaret', yer: p, dy: 2, bas: O => O.baslat('isaret') },
    ] };
}

export const dis = [akin, apron, kacis], ic = [hangar, depo, kule];
