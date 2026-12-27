/* Mekânların canlı olaylarında ortak parçalar */
import * as THREE from 'three';
import { G, P } from '../state.js';
import { camera } from '../scene.js';
import { sfx } from '../audio.js';
import { msg, hurt } from '../game.js';
import { particle } from '../effects.js';
import { rand, clamp } from '../utils.js';

const V3 = THREE.Vector3, PI = Math.PI, A = new V3(), C = new V3();
export const yum = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
/** yol üstündeki kayıt noktası */
export const kayit = (O, s, l = 0) => { const p = O.W.path.at(s, l, {}); return { x: p.x, z: p.z, a: p.a, s }; };
/** önünde durulunca yola dönük nesne: soldaki +x'e, sağdaki -x'e bakar */
export const yuz = (O, s, yan) => O.aci(s) - yan * PI / 2;
/** yolu kesen beton perde. kir: [l0, l1] arasındaki parçalar yıkılabilir */
export function perde(O, s, l0, l1, kir, o = {}) {
  const a = O.aci(s), en = 2.05, n = Math.round((l1 - l0) / en), l = []; for (let i = 0; i < n; i++) { const m = l0 + (i + .5) * (l1 - l0) / n, g = new THREE.Group(), w = (l1 - l0) / n, h = o.h ?? 3.4, p = O.yol(s, m); O.g.add(g); const q = O.kutu(o.mat ?? 'bduvar', [[w - .02, h, .34, 0, 0, 0, 0, 0xc0bcb0], [w, .16, .46, 0, h, 0, 0, 0xa8a498]], { ust: g }); O.koy(g, p, a); l.push({ g, p, m, w, h, k: O.kati(q), c: O.engel(p, w / 2, .2, a, 0, h), kir: m > kir[0] && m < kir[1], v: rand(.8, 1.2), d: rand(-.25, .25) }); }
  return { l, /** u: 0 dik, 1 yatık; ileri doğru devrilir, dl: her parçanın ek kayması */ kare: (u, git = 0) => { for (const q of l) if (q.kir) { const k = clamp(u * q.v, 0, 1), y = k * k; O.koy(q.g, A.set(q.p.x - Math.sin(a) * git * y, q.p.y + .02, q.p.z - Math.cos(a) * git * y), a + q.d * y, -PI / 2 * y * .985, 0); } }, son: () => { for (const q of l) if (q.kir) { O.kaldir(O.col, q.c); O.tasi(q.k); } } };
}
/** binada (x, y, z) çevresinde yürüyerek varılabilen boş yer (dünya) */
export function bos(O, x, y, z) { const N = O.B.nav, j = N.bul(x, z, y, true), q = N.yer(j < 0 ? N.giris : j); return new V3(q.x, q.y, q.z); }
/** dışarıda (s, l) çevresinde ayak basılabilen boş yer */
export function yolBos(O, s, l) { const N = O.W.nav, h = O.W.path.at(s, l, {}), q = {}; let b = -1, e = 1e9; for (let j = 0; j < N.P; j++) if (N.ok[j]) { N.xz(j, q); const r = (q.x - h.x) ** 2 + (q.z - h.z) ** 2; if (r < e) { e = r; b = j; } } if (b < 0) return O.yol(s, l); N.xz(b, q); return new V3(q.x, O.W.floor(q.x, q.z), q.z); }
/** gorev2 nesnesi: 0 bangalor, 1 panzerfaust, 2 mayın, 3 evrak, 4 ikmal kabı, 5 beyaz çarşaf, 6 dikenli tel, 7 termit, 8 paraşüt */
export const nesne2 = (O, no, o = {}) => O.model('gorev2', { dilim: no, golge: false, ...o });
/** aynı nesnenin çok kopyası tek ağda. yer: [[x, y, z, ry, rx, rz]] nesne ekseninde */
export function dizi(O, no, yer, o = {}) {
  const g = nesne2(O, no, o); for (const m of g.children) { const q = m.geometry, I = [...q.index.array], kul = [...new Set(I)], ye = new Map(kul.map((v, i) => [v, i])), K = {}, ix = [], M = new THREE.Matrix4(), n3 = new THREE.Matrix3(); for (const k of ['position', 'normal', 'uv']) K[k] = []; yer.forEach(([x, y, z, ry = 0, rx = 0, rz = 0], c) => { M.makeRotationFromEuler(new THREE.Euler(rx, ry, rz, 'YXZ')).setPosition(x, y, z); n3.setFromMatrix4(M); for (const v of kul) { A.fromBufferAttribute(q.attributes.position, v).applyMatrix4(M); K.position.push(A.x, A.y, A.z); A.fromBufferAttribute(q.attributes.normal, v).applyMatrix3(n3); K.normal.push(A.x, A.y, A.z); K.uv.push(q.attributes.uv.getX(v), q.attributes.uv.getY(v)); } for (const v of I) ix.push(ye.get(v) + c * kul.length); });
    const b = new THREE.BufferGeometry(); for (const k in K) b.setAttribute(k, new THREE.Float32BufferAttribute(K[k], k == 'uv' ? 2 : 3)); b.setIndex(ix); b.computeBoundingSphere(); m.geometry = b; O.kendi.push(b); } return g;
}
/** alınınca kaybolan eşya. no: gorev2 dilimi; sandık üstünde durur */
export function esya(O, no, p, o = {}) {
  const g = new THREE.Group(), s = o.sandik !== false; O.g.add(g); if (s) { O.kutu('tahta', [[.9, .42, .6, 0, 0, 0, 0, 0xb09a78], [.94, .05, .64, 0, .4, 0, 0, 0x8a7656]], { ust: g }); O.engel(p, .4, .28, o.ry ?? 0, 0, .46); } O.koy(g, p, o.ry ?? 0); if (s) O.isikla(g); const e = nesne2(O, no); O.koy(e, A.set(p.x, p.y + (s ? .46 : .01), p.z).clone(), (o.ry ?? 0) + (o.don ?? PI / 2)); O.isikla(e); return { g, e, p, al: () => { e.visible = false; } };
}
/** su başı geçince boğar. her: sn'de bir can */
export function bogul(O) { let b = 0; return dt => { const c = camera.position; if (O.derin(c.x, c.z, P.y - 1.7) > 1.62) { if ((b -= dt) < 0) { b = .8; hurt(16); msg('Boğuluyorsun: yukarı çık!', 1); } } else b = Math.min(b, .4); }; }
/** oyuncunun çevresinde tavandan dökülen toz ve sıva; ara: iki sarsıntı arası (sn) */
export function sarsinti(O, ara = 6, h = 2.7) { let t = 1.5; return dt => { if ((t -= dt) > 0) return; t = ara * rand(.7, 1.3); const c = camera.position; sfx.boom({ x: c.x + rand(-30, 30), y: c.y + 14, z: c.z + rand(-30, 30) }); P.shake = Math.max(P.shake, rand(.25, .5)); for (let i = 0; i < 5; i++) { A.set(c.x + rand(-3.5, 3.5), P.y - 1.7 + h, c.z + rand(-3.5, 3.5)); for (let k = 0; k < 5; k++) particle(C.set(A.x + rand(-.3, .3), A.y, A.z + rand(-.3, .3)), { color: 0x9a9184, size: k ? .3 : .07, grow: k ? .8 : 0, life: rand(.7, 1.6), a: k ? .34 : 1, vy: -rand(.4, 2), g: 5, drag: .5 }); } }; }
/** yolda yürüyen araç: yer(s) -> [l, yalpa]. Vuruş yüzeyi ve engel birlikte gider */
export function yolArac(O, ad, o = {}) {
  const g = O.model(ad, { yerel: 1, golge: false, renk: o.renk }), m = g.children.map(q => O.kati(q)), c = O.engel(O.yol(o.s ?? 0, 0), o.hx ?? 1.6, o.hz ?? 3.4, 0, 0, 2.4); let sT = 0;
  return { g, c, m, s: 0, /** yon: burnunun yola göre açısı (0: oyuncuya bakar) */ git(s, l = 0, yon = 0, dt = 0) {
    this.s = s; const p = O.yol(s, l), a = O.aci(s) + yon, on = O.W.h(s - 2, l), ar = O.W.h(s + 2, l); O.koy(g, p, a, Math.atan2(ar - on, 4) * Math.cos(yon)); c.x = p.x; c.z = p.z; c.c = Math.cos(a); c.n = Math.sin(a); c.y0 = p.y; c.y1 = p.y + 2.4; for (const q of m) O.tasi(q);
    if (dt && (sT -= dt) < 0) { sT = .34; sfx.makine(g.position, 1.1); O.toz(O.yol(s + 3, l, .2), 2, .7); }
  }, ez(L = 3.6) { const c2 = camera.position; if (!O.S.icerde && Math.hypot(g.position.x - c2.x, g.position.z - c2.z) < L) hurt(200); for (const e of G.enemies) if (!e.dead && e.g.position.distanceTo(g.position) < L - .6) O.patla(A.copy(e.g.position).setY(e.g.position.y + .4), .15, { hasar: 400, r: 1.2 }); } };
}
/** namlu alevi, izli mermi ve düştüğü yerde patlama */
export function topAt(O, n, h, k = 1.2, o = {}) { O.iz(n, h, 0xffe0a0, 330); for (let i = 0; i < 8; i++) particle(n, { color: 0xffb050, hdr: 5, size: 1.2, grow: 5, life: .16, a: .8, vx: rand(-3, 3), vy: rand(-1, 2), vz: rand(-3, 3) }); O.toz(n, 3, .8, 0x9a948a); sfx.boom(n); O.patla(h, k, o); O.toz(h, 8, 1.3); }
/** yol boyunca kıvrılan su yüzeyi: s0..s1, l0..l1. git(y): zeminden yükseklik */
export function suYol(O, s0, s1, l0, l1, o = {}) {
  const s = O.su(0, 1, 0, 1, 0, o), n = Math.ceil((s1 - s0) / 3), P0 = [], N = [], U = [], ix = []; for (let i = 0; i <= n; i++) { const q = s0 + (s1 - s0) * i / n; for (const l of [l0, l1]) { const p = O.W.path.at(q, l, {}); P0.push(p.x, 0, p.z); N.push(0, 1, 0); U.push(l / 3.2, q / 3.2); } if (i < n) ix.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2); }
  const g = s.m.geometry, F = THREE.Float32BufferAttribute; g.setAttribute('position', new F(P0, 3)); g.setAttribute('normal', new F(N, 3)); g.setAttribute('uv', new F(U, 2)); g.setIndex(ix); g.computeBoundingSphere(); s.m.material.side = THREE.DoubleSide; s.m.position.set(0, 0, 0); const y0 = O.W.base(s0); s.taban = y0; s.git = v => { s.y = y0 + v; s.m.position.y = s.y; s.m.visible = v > .01; s.m.updateMatrixWorld(true); }; s.kap = (x, z) => { const p = O.W.path.project(x, z, O.S.s, {}); return p.s > s0 && p.s < s1 && p.l > l0 && p.l < l1; }; s.git(0); return s;
}
/** tavandan ya da cepheden düşen parçalar: yer: [[x, y, z]] dünya, h: düştüğü yükseklik. kare(t) */
export function dusen(O, mat, yer, h, o = {}) {
  const l = yer.map((p, i) => { const g = O.kutu(mat, Array.from({ length: o.n ?? 4 }, () => [rand(.25, .9) * (o.k ?? 1), rand(.12, .3) * (o.k ?? 1), rand(.25, .8) * (o.k ?? 1), rand(-.8, .8), rand(0, .12), rand(-.8, .8), rand(0, 6), 0xb8b2a6, rand(-.2, .2), rand(-.2, .2)])); g.visible = false; return { g, p, a: rand(0, 6), t: i * (o.ara ?? 1), w: rand(-2, 2), yer: false }; }), sur = Math.sqrt(2 * h / 9.8);
  return { l, sure: l.length * (o.ara ?? 1) + sur, kare: (t, dt) => { for (const q of l) { const u = t - q.t; if (u < 0) { q.g.visible = false; continue; } const k = Math.min(u, sur), y = h - 4.9 * k * k, r = 1 - k / sur; q.g.visible = true; O.koy(q.g, A.set(q.p.x, q.p.y + Math.max(0, y), q.p.z), q.a, q.w * r * .6, q.w * r * .4); if (u >= sur && !q.yer) { q.yer = true; if (dt) { O.toz(C.set(q.p.x, q.p.y + .2, q.p.z), 7, .7, 0x9a9184); sfx.cokme(q.p); O.sars(q.p, .5); const c = camera.position; if (Math.hypot(c.x - q.p.x, c.z - q.p.z) < 1.1 && Math.abs(P.y - 1.7 - q.p.y) < 1.5) hurt(25); } } } } };
}
