/* Berlin'in canlı olayları ve görevleri. Tarihte olanlar: barikatlara gömülen tanklar, pencerelere asılan beyaz çarşaflar, tünellere sığınan siviller, Stadtmitte'deki vagonda
   kurulan tümen karargâhı, Landwehr Kanalı'nın altındaki tavanın patlatılması ve tünelleri basan su (kimin, tam ne zaman patlattığı ve kayıp sayısı tartışmalı).
   Kurgu olanlar: çöken yaya köprüsü ve elektrik kablosu, tüneldeki uzun çatışma, su perdesi, sudan son anda kaçış */
import * as THREE from 'three';
import { P } from '../state.js';
import { camera, shadowDirty } from '../scene.js';
import { sfx } from '../audio.js';
import { msg, hurt } from '../game.js';
import { particle } from '../effects.js';
import { rand, clamp } from '../utils.js';
import { yum, kayit, yuz, perde, bos, yolBos, esya, nesne2, sarsinti, bogul, yolArac, topAt, suYol, dusen } from './ortak_olay.js';

const V3 = THREE.Vector3, PI = Math.PI, A = new V3(), C = new V3();
/** kırık borudan ya da çatlaktan fışkıran su */
const fiskir = (p, yon, k = 1) => { for (let i = 0; i < 2; i++) particle(p, { color: 0xa8b8bc, size: .32 * k, grow: 1.1 * k, life: rand(.45, .9), a: .5, vx: yon.x * rand(2, 5) * k + rand(-1, 1), vy: rand(-.5, 2.4), vz: yon.z * rand(2, 5) * k + rand(-1, 1), g: 9, drag: .4 }); };

/* ---------- 1. Friedrichstraße: barikata gömülü tank ---------- */
function friedrich(O) {
  const { W } = O, S0 = 129, [e0, e1] = W.edges(S0), pr = perde(O, S0, e0 - .5, e1 + .5, [e0 - 1, .6], { h: 2.3, mat: 'ftugla' }), tank = yolArac(O, 'panzer4', { hx: 1.6, hz: 3.4 }), TL = 4, tp = O.yol(S0 - 1.4, TL), fp = yolBos(O, 84, -8), f = esya(O, 1, fp, { ry: O.aci(84) + .3 }), at = O.yol(104, -3), fz = nesne2(O, 1), bas0 = new V3(), hed = O.yol(S0 - 2.4, TL, 1.3); tank.git(S0 - 1.4, TL, .12); fz.visible = false; O.sinir = S0 - 1; let tT = 3, sus = false; const a = O.aci(S0 - 1.4) + .12, namlu = new V3(Math.sin(a) * 4.4, 1.9, Math.cos(a) * 4.4).add(tp);
  O.her = dt => { if (sus || O.S.icerde || (tT -= dt) > 0) return; tT = rand(4.5, 6.5); if (O.S.s < 24 || O.S.s > S0) return; const h = O.yol(clamp(O.S.s + rand(-6, 9), 14, S0 - 14), rand(-9, 9), .3), d = Math.hypot(h.x - camera.position.x, h.z - camera.position.z); topAt(O, namlu, h, .9); if (d < 3) hurt(12); };
  return {
    olay: { faust: { sure: 3.2, bas: hemen => { sus = true; if (hemen) return; bas0.copy(camera.position); fz.visible = true; sfx.boom(bas0); O.toz(A.copy(bas0).setY(bas0.y - .3), 8, .7, 0xb0aca4); P.shake = .5; },
      an: [[.42, () => { fz.visible = false; O.patla(hed, 2.2, { hasar: 260, r: 7 }); sfx.carpma(hed); O.kivilcim(hed, 90, 14); msg('Tank vuruldu, barikat yarıldı!', 2.8); }], [1.3, () => { O.patla(A.copy(hed).setY(hed.y + 1), 1.5); O.sars(hed, 1); }]],
      kare: t => { const k = clamp(t / .42, 0, 1); if (k < 1) { fz.position.lerpVectors(bas0, hed, k); fz.lookAt(hed); fz.updateMatrixWorld(true); } pr.kare(clamp((t - .5) / .8, 0, 1), 2.4); const e = yum((t - .42) / .5); O.koy(tank.g, A.set(tp.x, tp.y - .1 * e, tp.z), a + .16 * e, 0, -.06 * e); },
      son: () => { fz.visible = false; pr.kare(9, 2.4); pr.son(); for (const q of tank.m) O.tasi(q); O.sinir = null; O.yolAgi(); O.ates(new V3(0, 2, -.4), { ust: tank.g, k: 1.6, r: .9, duman: 2.4 }); O.ates(new V3(.3, 1.6, -2.4), { ust: tank.g, k: 1.1, r: .8, duman: 1.6 }); shadowDirty(); } } },
    adim: [
      { t: 'isle', ad: 'Terk edilmiş Panzerfaust’u al', duyur: 'Barikata gömülü bir tank sokağı kesiyor. Panzerfaust bul!', yazi: 'Panzerfaust’u al', tut: .9, nokta: [{ p: fp, dy: .9, yap: () => f.al() }] },
      { t: 'isle', ad: 'Tanka ateş et', duyur: 'Yan yola yaklaş ve tankı vur', yazi: 'Nişan al ve ateşle', tut: 1.3, kayit: kayit(O, 88, -4), ses: p => sfx.pin?.(p), nokta: [{ p: at, r: 3, dy: 1.2 }] },
      { t: 'bekle', ad: 'Barikat yıkılıyor', olay: 'faust', yer: hed.clone(), dy: 1.6, bas: O => O.baslat('faust') },
    ],
  };
}
/** yıkık apartman: bodrumda siviller var, beyaz çarşaf asılınca topçu ateşi kesilir */
function apartman(O) {
  const p = bos(O, -4, 3.3, -3), c = esya(O, 5, p, { ry: O.B.a, sandik: false }), w = bos(O, 3.4, 6.5, 7), bay = nesne2(O, 5), sar = sarsinti(O, 4.5); c.e.scale.set(.42, .1, .42); c.e.position.y += .02; c.e.updateMatrixWorld(true); O.koy(bay, O.ic(3.35, 6.5, 8.55), O.B.a + PI); O.isikla(bay); bay.visible = false; let sus = false; O.her = dt => { if (O.S.icerde && !sus) sar(dt); };
  return { olay: {}, adim: [
    { t: 'isle', ad: 'Beyaz çarşafı al', duyur: 'Bodrumda siviller saklanıyor. Birinci katta beyaz bir çarşaf bul', yazi: 'Çarşafı al', tut: 1, nokta: [{ p, dy: .4, yap: () => c.al() }] },
    { t: 'isle', ad: 'Çarşafı pencereye as', duyur: 'İkinci katın sokak penceresine as ki topçu burayı dövmesin', yazi: 'Çarşafı as', tut: 2.2, nokta: [{ p: w, r: 2.6, dy: 1.5, yap: hemen => { sus = true; bay.visible = true; if (!hemen) msg('Topçu ateşi kesildi. Bodrumdan hat çukuruna in', 3.4); } }] },
  ] };
}

/* ---------- 2. Açık hat çukuru: yaya köprüsü çöker, kopan kablo yolu keser ---------- */
function cukur(O) {
  const { W } = O, S0 = 118, [e0, e1] = W.edges(S0), en = e1 - e0 + .4, kop = new THREE.Group(), a = O.aci(S0), K0 = O.yol(S0, e0 - .1, 5.1); O.g.add(kop);
  O.kutu('pas', [[en, .55, .3, en / 2, 0, -.95, 0, 0xffffff], [en, .55, .3, en / 2, 0, .95, 0, 0xffffff], ...[...Array(9)].map((_, i) => [.16, .3, 1.7, (i + .5) * en / 9, .1, 0, 0, 0xffffff]), ...[-1, 1].flatMap(g => [...Array(9)].map((_, i) => [.07, 1.05, .07, (i + .5) * en / 9, .55, g * .98, 0, 0xffffff])), [en, .06, .06, en / 2, 1.58, -.98, 0, 0xffffff], [en, .06, .06, en / 2, 1.58, .98, 0, 0xffffff]], { ust: kop });
  O.kutu('tahta', [...Array(Math.ceil(en / .42))].map((_, i) => [.38, .07, 1.86, .2 + i * .42, .56, 0, rand(-.03, .03), [0xb09a78, 0x98866a, 0xa8906c][i % 3]]), { ust: kop }); O.koy(kop, K0, a); const TH = Math.asin(5 / en), m = [], son = t => { const u = clamp(t / 1.25, 0, 1), th = TH * (u < 1 ? u * u : 1) - (t > 1.25 ? .03 * Math.exp(-(t - 1.25) * 4) * Math.abs(Math.sin((t - 1.25) * 11)) : 0); kop.rotation.set(0, a, -th, 'YXZ'); kop.position.y = K0.y - .1 * u; kop.updateMatrixWorld(true); };
  /* kopan elektrik kablosu: duvardan sarkar, ucu su birikintisinde kıvılcım saçar */
  const kab = new THREE.Group(); O.g.add(kab); { const u = O.yol(S0 + 1.5, e0 + .2, 4.6), v = O.yol(S0 + .4, -3.6, .06), n = 14, L = []; for (let i = 0; i < n; i++) { const f = i / (n - 1), y = u.y + (v.y - u.y) * Math.min(1, f * 1.5) + (f > .66 ? 0 : -Math.sin(f * 4.7) * .3), g = i ? L.at(-1) : null; L.push(new V3(u.x + (v.x - u.x) * f, Math.max(v.y, y), u.z + (v.z - u.z) * f + Math.sin(f * 9) * .12)); void g; } const q = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(L), 40, .035, 6); O.kendi.push(q); const c = new THREE.Mesh(q, W.mat('duz', { tint: 0x1c1a18 })); kab.add(c); } kab.visible = false; const uc = O.yol(S0 + .4, -3.6, .1), par = O.lamba(A.copy(uc).setY(uc.y + .15).clone(), { c: 0xa0c8ff, boy: 2.4, on: false }); let canli = false, kT = 0;
  const ps = 100, pano = O.nesne(1, O.yol(ps, e1 - .35), yuz(O, ps, 1)); O.isikla(pano); O.engel(O.yol(ps, e1 - .3), .45, .25, yuz(O, ps, 1), 0, 2); O.kati(pano.children[0]); O.sinir = S0 - 2.4;
  O.her = dt => { if (!canli) return; if ((kT -= dt) < 0) { kT = rand(.06, .5); par.on = !par.on; if (par.on) { O.kivilcim(uc, 9, 4); if (uc.distanceTo(camera.position) < 22) sfx.kivil?.(uc); } } };
  return {
    olay: { kopru: { sure: 5, an: [[.1, () => { const p = O.yol(S0 + 2, e1 + 1, 5); sfx.inilti(p, 1.4, 1); }], [.9, () => { const p = O.yol(S0, e1 - 1.4, 5); O.patla(p, 2, { hasar: 200, r: 5 }); sfx.carpma(p); O.toz(p, 20, 1.8); msg('Yaya köprüsü çöküyor!', 2.6); }], [2.2, () => { const p = O.yol(S0, 4, .3); sfx.cokme(p); sfx.inilti(p, 2.4, 1.2); O.sars(p, 1.4); for (const l of [2, 4, 6]) { O.toz(O.yol(S0, l), 8, 1.3); O.kivilcim(O.yol(S0, l, .4), 12, 7); } kab.visible = true; canli = true; if (!O.S.icerde && Math.abs(O.S.s - S0) < 3) hurt(60); }], [3.4, () => msg('Kopan kablo akım taşıyor: elektriği kes', 3)]], kare: t => son(t - .95),
      son: () => { son(9); kab.visible = true; canli = !O.kesik; for (const q of kop.children) m.push(O.kati(q)); O.engelAg(kop, .3, 1.75, .8); shadowDirty(); } } },
    adim: [
      { t: 'git', ad: 'Hat çukuru boyunca ilerle', s: 94, yer: O.yol(97, 0), duyur: 'Hat çukuruna indin. Güneye, Stadtmitte’ye ilerle' },
      { t: 'bekle', ad: 'Yaya köprüsü vuruldu: geri dur', olay: 'kopru', yer: O.yol(S0, 0, 3), dy: 1, bas: O => O.baslat('kopru') },
      { t: 'isle', ad: 'Hattın elektriğini kes', duyur: 'Kopan kablo geçidi kesiyor: duvardaki panoyu bul', yazi: 'Şalteri indir', tut: 1.8, kayit: kayit(O, 92), nokta: [{ p: O.yol(ps, e1 - .8), r: 2.4, dy: 1.3, yap: hemen => { O.kesik = true; canli = false; par.on = false; O.sinir = null; O.yolAgi(); if (!hemen) { O.kivilcim(A.copy(pano.position).setY(pano.position.y + 1.4), 40, 5); msg('Akım kesildi: köprünün altından geç', 3); } } }] },
      { t: 'git', ad: 'Çöken köprünün altından geç', s: S0 + 6, yer: O.yol(S0 + 8, -4) },
    ],
  };
}
/** Stadtmitte: vagondaki karargâhın evrakı ve telsizi, ardından kanalın altından gelen patlama */
function stadtmitte(O) {
  const p = bos(O, 5, -6.8, -2), h = esya(O, 3, p, { ry: O.B.a + .2 }), t = bos(O, -4, -3.4, -2), g = O.nesne(4, t, O.B.a + .3), sar = sarsinti(O, 1.6, 3.2); O.isikla(g); O.engel(t, .4, .5, O.B.a + .3, 0, .9); O.kati(g.children[0]); const l = O.lamba(A.copy(t).setY(t.y + 1.05).clone(), { c: 0xffc060, boy: .35, yan: 6 });
  const yer = [[-3, -6.8, 3], [3, -6.8, -6], [-6, -6.8, -9]].map(q => bos(O, ...q)), d = dusen(O, 'bduvar', yer, 3, { ara: 1.1, n: 4 });
  return { olay: { patlama: { sure: 7, an: [[.4, () => { const q = O.ic(0, -7, -40); sfx.boom(q); sfx.carpma(q); P.shake = 1.4; }], [1.4, () => { sfx.cokme(O.ic(0, -7, -30)); msg('Kanalın altındaki tünel tavanı havaya uçtu!', 3.4); }], [4.6, () => { sfx.su(O.ic(0, -6.8, -12), 3, 2); msg('Güneyden su sesi geliyor…', 3); }]], kare: (t, dt) => { d.kare(t - 1, dt); if (dt && O.S.icerde && t < 4) sar(dt); } } },
    adim: [
      { t: 'isle', ad: 'Karargâhın telsizini sustur', duyur: 'Tümen karargâhı bu istasyonda: ara kattaki telsizi sustur', yazi: 'Telsizi parçala', tut: 1.6, nokta: [{ p: t, r: 2.4, dy: 1.1, yap: hemen => { l.on = false; if (!hemen) O.kivilcim(A.copy(t).setY(t.y + 1), 40, 5); } }] },
      { t: 'isle', ad: 'Karargâh evrakını al', duyur: 'Perondaki evrakı bul', yazi: 'Evrakı al', tut: 1.4, nokta: [{ p, dy: .9, yap: () => h.al() }] },
      { t: 'bekle', ad: 'Yer sarsılıyor', olay: 'patlama', yer: O.ic(0, -6.8, -12), dy: 2, bas: O => O.baslat('patlama') },
    ] };
}

/* ---------- 3. Güney tüneli: su basar, tavan çöker ---------- */
function guney(O) {
  const { W } = O, su = suYol(O, 0, W.len + 1, -9.2, 9.2, { renk: 0x1a201c, dalga: .12, yansi: .1 }), GS = 78, S0 = 110, a = O.aci(S0), bog = bogul(O), sar = sarsinti(O, 7, 4.2);
  /* su perdesi: çarkla yukarı kalkan çelik kapak */
  const kap = new THREE.Group(); O.g.add(kap); O.kutu('sac', [[7, 4.9, .22, 0, 0, 0, 0, 0x7c7a70]], { ust: kap }); O.kutu('pas', [...[-2.8, -1.4, 0, 1.4, 2.8].map(x => [.2, 4.9, .16, x, 0, .18, 0, 0xffffff]), ...[.5, 2, 3.5].map(y => [6.8, .22, .14, 0, y, .2, 0, 0xffffff])], { ust: kap }); const gp = O.yol(GS, 0); O.koy(kap, gp, O.aci(GS)); O.isikla(kap); const gc = O.engel(gp, 3.6, .3, O.aci(GS), 0, 4.8), gk = O.kati(kap.children[0]), VS = GS - 6, vf = O.nesne(2, O.yol(VS, 3.05), yuz(O, VS, 1)), vp = O.yol(VS, 2.3); O.isikla(vf); O.engel(O.yol(VS, 3.05), .3, .8, O.aci(VS), 0, 1.2); O.kati(vf.children[0]); O.sinir = GS - .8;
  /* çöken tavan: üstünde sokak çukuru, sağda servis geçidinin duvarı */
  const tv = O.yikim('tavanyik', O.yol(S0, 0), a), cuk = O.kutu('camur', [[1.2, 12, 14, -6.05, 2.4, 0, 0, 0x8a7a66], [1.2, 12, 14, 6.05, 2.4, 0, 0, 0x8a7a66]]), dv = O.kutu('ftugla', [[.24, 2.4, 12, 3.12, 0, 0, 0, 0xb0a498], [.34, .12, 12, 3.12, 2.4, 0, 0, 0xc0b8a8]]); O.koy(cuk, O.yol(S0, 0), a); /* tünelin kesilen iki ucu: kemerin üstünü örten toprak yüz */ { const s = new THREE.Shape([[-6.6, 0], [-5.4, 0], [-5.4, 2.8], ...[...Array(11)].map((_, i) => { const t = (i + .5) / 11 * PI; return [-Math.cos(t) * 5.4, 2.8 + Math.sin(t) * 3.55]; }), [5.4, 2.8], [5.4, 0], [6.6, 0], [6.6, 14.4], [-6.6, 14.4]].map(q => new THREE.Vector2(...q))), m = W.mat('camur'), t = 1 / (m.userData.tile ?? 1); for (const z of [-6.05, 6.05]) { const g = new THREE.ShapeGeometry(s), n = g.attributes.position.count, U = g.attributes.uv; for (let i = 0; i < n; i++) U.setXY(i, U.getX(i) * t, U.getY(i) * t); g.setAttribute('color', new THREE.Float32BufferAttribute(new Float32Array(n * 3).fill(.5), 3)); O.kendi.push(g); const q = new THREE.Mesh(g, m); q.receiveShadow = true; O.g.add(q); O.koy(q, new V3(0, 0, z).applyEuler(new THREE.Euler(0, a, 0)).add(O.yol(S0, 0)), a + (z > 0 ? PI : 0)); } } O.koy(dv, O.yol(S0, 0), a); O.isikla(dv); O.kati(dv); O.engel(O.yol(S0, 3.12), .16, 6, a, 0, 2.5);
  let sv = 0, sT = 0; const git = v => { sv = v; su.git(v); }; const agiz = O.yol(3, 0, 2.6);
  O.her = dt => { if (O.S.icerde || !O.olay.su?.t) return; sar(dt); bog(dt); const c = camera.position; if ((sT -= dt) < 0) { sT = 1.1; sfx.su(O.yol(clamp(O.S.s - 14, 0, 240), 0), 1.2, 1); } if (sv > .05 && Math.random() < dt * 14) O.kopuk(C.set(c.x + rand(-7, 7), su.y, c.z + rand(-7, 7)), 1, .7, .8); if (O.S.s < 40) fiskir(agiz, { x: -Math.sin(O.aci(3)), z: -Math.cos(O.aci(3)) }, 1.4); };
  return {
    olay: {
      su: { sure: 90, bas: hemen => { if (!hemen) { msg('Kanalın suyu tünele doluyor!', 3); sfx.su(agiz, 3, 2); } }, kare: t => { if (!O.olay.kac?.t) git(.62 * Math.min(1, t / 90)); } },
      perde: { sure: 4, bas: hemen => { if (!hemen) { sfx.inilti(gp, 3, 1.2); msg('Su perdesi kalkıyor', 2.4); } }, kare: t => { O.koy(kap, A.set(gp.x, gp.y + 3.9 * yum(t / 3.6), gp.z), O.aci(GS)); }, son: () => { O.koy(kap, A.set(gp.x, gp.y + 3.9, gp.z), O.aci(GS)); O.kaldir(O.col, gc); O.tasi(gk); O.sinir = S0 - 9; O.yolAgi(); shadowDirty(); } },
      tavan: { sure: tv.sure + 1.6, an: [[.1, () => { const p = O.yol(S0, 0, 5); sfx.boom(p); sfx.inilti(p, 2, 1.2); O.sars(p, 1); msg('Tavan çatlıyor: geri dur!', 2.6); for (let i = 0; i < 5; i++) O.toz(O.yol(S0 + rand(-5, 5), rand(-4, 3), 4.4), 3, .8, 0x9a8c78); }], [1.6, () => sfx.cokme(O.yol(S0, 0))], [2.6, () => { const p = O.yol(S0, -1); sfx.carpma(p); sfx.cokme(p); O.sars(p, 1.7); for (const s of [-5, 0, 5]) O.toz(O.yol(S0 + s, -1, .6), 16, 2, 0x8a7a66); O.kopuk(O.yol(S0 - 6, 0, .5), 16, 2, 5); if (!O.S.icerde && Math.abs(O.S.s - S0) < 6 && W.path.project(camera.position.x, camera.position.z, O.S.s, {}).l < 3.2) hurt(200); }]],
        kare: (t, dt) => { const u = t - 1.6; if (u > 0) tv.oyna(u); if (dt && u > 0 && u < 4 && Math.random() < dt * 20) O.toz(O.yol(S0 + rand(-6, 6), rand(-5, 2.6), rand(0, 2)), 2, 1.6, 0x8a7a66); },
        son: () => { tv.oyna(99); O.enkaz(tv, a); O.sinir = null; O.yolAgi(); O.ates(O.yol(S0 - 2, -2.4, 1.6), { k: .8, r: .8 }); shadowDirty(); } },
      kac: { sure: 60, bas: () => { O.bas0 = sv; }, kare: t => git((O.bas0 ?? .6) + 1.35 * Math.min(1, t / 38)) },
    },
    adim: [
      { t: 'git', ad: 'Güney tüneline gir', s: 10, yer: O.yol(14, 0), duyur: 'Tünele gir, güneye ilerle', olay: ['su'], bas: O => O.baslat('su') },
      { t: 'isle', ad: 'Su perdesinin çarkını çevir', duyur: 'Çelik perde tüneli kapatmış: çarkı bul, su yükselmeden kaldır', yazi: 'Çarkı çevir', tut: 2.8, ses: p => { sfx.kur(p); sfx.inilti(p, 1.6, .5); }, nokta: [{ p: vp, r: 2.2, dy: 1.3 }] },
      { t: 'bekle', ad: 'Perde kalkıyor', olay: 'perde', yer: O.yol(GS, 0), dy: 2, bas: O => O.baslat('perde') },
      { t: 'git', ad: 'Çatlayan bölüme ilerle', s: S0 - 14, yer: O.yol(S0 - 12, 1.5), kayit: kayit(O, 84) },
      { t: 'bekle', ad: 'Tavan çöküyor: geri dur', olay: 'tavan', yer: O.yol(S0, 0), dy: 3, bas: O => O.baslat('tavan') },
      { t: 'kac', ad: 'Su yükseliyor: çıkış binasına koş', duyur: 'Sağdaki servis geçidinden geç: 40 saniyede çıkışa ulaş!', sure: 40, olay: ['kac'], kayit: kayit(O, S0 - 15, 1.5), bas: O => O.baslat('kac') },
    ],
  };
}
/** çıkış binası: su kat kat yükselir */
function cikis(O) {
  const su = O.su(-8.4, 8.4, -8.9, 8.9, .1, { renk: 0x1a201c, dalga: .12, yansi: .1 }), bog = bogul(O), v = bos(O, 6, .1, -4), g = O.nesne(2, v, O.B.a + PI / 2), sar = sarsinti(O, 5); O.isikla(g); O.engel(v, .3, .9, O.B.a, 0, 1.2); O.kati(g.children[0]); let sT = 0; const ag = O.ic(0, 1.9, 8.4); O.her = dt => { if (!O.S.icerde || !O.olay.su?.t) return; bog(dt); sar(dt); if ((sT -= dt) < 0) { sT = 1; sfx.su(O.ic(0, Math.min(P.y - 1.7 - O.B.y, su.y - O.B.y), 0), 1.2, 1); } if (P.y < O.B.y + 4) fiskir(ag, { x: Math.sin(O.B.a) * -1, z: -Math.cos(O.B.a) }, 1.2); };
  const Y = O.B.y + .1; return {
    olay: { su: { sure: 60, kare: t => { if (!O.olay.kac?.t) su.git(Y + .9 * Math.min(1, t / 60)); } }, kac: { sure: 60, bas: () => { O.b0 = su.y - Y; }, kare: t => { su.git(Y + (O.b0 ?? .5) + 6.4 * Math.min(1, t / 34)); } } },
    adim: [
      { t: 'isle', ad: 'Tahliye çarkını çevir', duyur: 'Su bina boşluğundan yükseliyor: tahliye çarkını bul, zaman kazan', yazi: 'Çarkı çevir', tut: 2.6, olay: ['su'], bas: O => O.baslat('su'), ses: p => { sfx.kur(p); sfx.inilti(p, 1.4, .5); }, nokta: [{ p: v, r: 2.4, dy: 1.3 }] },
      { t: 'kac', ad: 'Su yükseliyor: dama çık', duyur: 'Çark koptu, su hızlandı! 35 saniyede dama çık', sure: 35, olay: ['kac'], kayit: { x: v.x, z: v.z, y: v.y, a: O.B.a }, bas: O => O.baslat('kac') },
    ] };
}
export const dis = [friedrich, cukur, guney], ic = [apartman, stadtmitte, cikis];
