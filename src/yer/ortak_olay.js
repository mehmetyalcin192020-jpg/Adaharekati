/* Mekânların canlı olaylarında ortak parçalar */
import * as THREE from 'three';
import { G, P } from '../state.js';
import { camera } from '../scene.js';
import { sfx } from '../audio.js';
import { msg, hurt } from '../game.js';
import { particle } from '../effects.js';
import { casting } from '../scene.js';
import { dress } from '../world.js';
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
  const g = O.model(o.ad ?? 'gorev2', { dilim: no, golge: false, ...o }); for (const m of g.children) { const q = m.geometry, I = [...q.index.array], kul = [...new Set(I)], ye = new Map(kul.map((v, i) => [v, i])), K = {}, ix = [], M = new THREE.Matrix4(), n3 = new THREE.Matrix3(); for (const k of ['position', 'normal', 'uv']) K[k] = []; yer.forEach(([x, y, z, ry = 0, rx = 0, rz = 0], c) => { M.makeRotationFromEuler(new THREE.Euler(rx, ry, rz, 'YXZ')).setPosition(x, y, z); n3.setFromMatrix4(M); for (const v of kul) { A.fromBufferAttribute(q.attributes.position, v).applyMatrix4(M); K.position.push(A.x, A.y, A.z); A.fromBufferAttribute(q.attributes.normal, v).applyMatrix3(n3); K.normal.push(A.x, A.y, A.z); K.uv.push(q.attributes.uv.getX(v), q.attributes.uv.getY(v)); } for (const v of I) ix.push(ye.get(v) + c * kul.length); });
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
/** gorev3 nesnesi: 0 Goliath, 1 tulumba, 2 sedye, 3 ilaç sandığı, 4 kablo makarası ve telefon, 5 çan, 6 makaslı dürbün, 7 cephane sandığı, 8 yakıt bidonları */
export const nesne3 = (O, no, o = {}) => O.model('gorev3', { dilim: no, golge: false, ...o });
/** yere konan gorev3 nesnesi: ışığı pişmiş, istenirse engelli (hx, hz, h) */
export function koy3(O, no, p, ry = 0, eng) { const g = nesne3(O, no, { golge: !!eng }); O.koy(g, p, ry); O.isikla(g); if (eng) { O.engel(p, eng[0], eng[1], ry, 0, eng[2]); O.kati(g.children[0]); } return g; }
/** verilen noktalardan geçen kablo */
export function kablo(O, L, r = .02, renk = 0x1c1a18) { const g = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(L), L.length * 6, r, 5); O.kendi.push(g); const m = new THREE.Mesh(g, O.W.mat('duz', { tint: renk })); O.g.add(m); O.isikla(m); return m; }
/** zemine yayılan sıvı (petrol, çamurlu su). git(u): 0..1; ic(x, z): nokta içinde mi */
export function golet(O, s0, l0, rs, rl, o = {}) {
  const n = 40, k = 5, P0 = new Float32Array((n * k + 1) * 3), ix = [], f = Array.from({ length: n }, (_, i) => 1 + .16 * Math.sin(i / n * PI * 2 * 3 + 1) + .1 * Math.sin(i / n * PI * 2 * 7 + 2)); for (let j = 0; j < k; j++) for (let i = 0; i < n; i++) { const a = 1 + j * n + i, b = 1 + j * n + (i + 1) % n; if (!j) ix.push(0, b, a); else ix.push(a - n, b, a, a - n, b - n, b); }
  const g = new THREE.BufferGeometry(), at = new THREE.Float32BufferAttribute(P0, 3), N = new Float32Array(P0.length); for (let i = 1; i < N.length; i += 3) N[i] = 1; g.setAttribute('position', at); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); const K = new Float32Array((n * k + 1) * 4).fill(1), U = new THREE.Float32BufferAttribute((n * k + 1) * 2, 2), dm = o.doku ? O.W.mat(o.doku) : null, dt = 1 / (dm?.userData.tile ?? 1); for (let i = 0; i <= n * k; i++) K[i * 4 + 3] = i > n * (k - 1) ? 0 : 1; g.setAttribute('color', new THREE.BufferAttribute(K, 4)); g.setAttribute('uv', U); g.setIndex(ix); const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: o.renk ?? 0x0b0806, roughness: o.puruz ?? .07, metalness: 0, transparent: true, opacity: o.opak ?? .93, envMapIntensity: o.yansi ?? .5, side: THREE.DoubleSide, vertexColors: true, map: dm?.map ?? null, normalMap: dm?.normalMap ?? null, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 })); m.receiveShadow = true; m.frustumCulled = false; m.visible = false; O.g.add(m); O.kendi.push(g, m.material);
  const G0 = { m, u: 0, git: u => { G0.u = u; m.visible = u > .01; for (let i = 0; i <= n * k; i++) { const j = i ? Math.floor((i - 1) / n) + 1 : 0, q = i ? (i - 1) % n : 0, r = j / k * u * f[q], t = q / n * PI * 2, s = s0 + Math.cos(t) * r * rs, l = l0 + Math.sin(t) * r * rl, w = O.W.path.at(s, l, A); U.setXY(i, w.x * dt, w.z * dt); at.setXYZ(i, w.x, O.W.h(s, l) + (o.y ?? .035), w.z); } U.needsUpdate = at.needsUpdate = true; }, ic: (x, z) => { const p = O.W.path.project(x, z, s0, {}), a = (p.s - s0) / rs, b = (p.l - l0) / rl; return a * a + b * b < u2(G0.u); } }; const u2 = u => u * u * .92; return G0;
}

/** gorev4 nesnesi: 0 Lewes bombası, 1 kollu manyeto, 2 mermer kitabe, 3 yağ kandili, 4 işaret tabancası, 5 yatık yakıt varili, 6 tuzak teli, 7 el yazması, 8 dinamit sandığı, 9 tel makası */
export const nesne4 = (O, no, o = {}) => O.model('gorev4', { dilim: no, golge: false, ...o });
/** yere konan gorev4 nesnesi, koy3 gibi */
export function koy4(O, no, p, ry = 0, eng) { const g = nesne4(O, no, { golge: !!eng }); O.koy(g, p, ry); O.isikla(g); if (eng) { O.engel(p, eng[0], eng[1], ry, 0, eng[2]); O.kati(g.children[0]); } return g; }
/** Paketteki modeli patlayınca dağılan parçalara böler. sec(x, y, z): üçgenin düştüğü parça; L: her parça { v: ilk hız, son: [rx, ry, rz] duruş açısı, tur: havadaki tam dönüş, bat }.
    kare(t) yalnızca zamana bağlıdır; yanmış yüzey patlamayla açılır */
export function parcala(O, ad, p, ry, sec, L, o = {}) {
  const sag = O.model(ad, { yerel: 1, renk: o.renk }); O.koy(sag, p, ry, o.rx ?? 0, 0); O.isikla(sag); const y0 = p.y, P1 = L.map(() => ({ g: new THREE.Group(), m: [], b: new THREE.Box3(), N: [] }));
  for (const m of sag.children) {
    const I = m.geometry.index.array, V = m.geometry.attributes.position, T = L.map(() => []); for (let i = 0; i < I.length; i += 3) { let x = 0, y = 0, z = 0; for (let k = 0; k < 3; k++) { x += V.getX(I[i + k]) / 3; y += V.getY(I[i + k]) / 3; z += V.getZ(I[i + k]) / 3; } T[sec(x, y, z)].push(I[i], I[i + 1], I[i + 2]); }
    const key = `sahne:${ad}:yanik`; let mt = O.W.mats.get(key); if (!mt) { mt = m.material.clone(); mt.color.multiplyScalar(.26); mt.roughness = 1; mt.metalness = Math.min(.25, mt.metalness); mt.envMapIntensity = .4; mt.side = THREE.DoubleSide; mt.userData = { ...m.material.userData }; dress(mt); O.W.mats.set(key, mt); }
    T.forEach((ix, k) => { if (!ix.length) return; const g = new THREE.BufferGeometry(); for (const a in m.geometry.attributes) g.setAttribute(a, m.geometry.attributes[a]); g.setIndex(ix); const q = P1[k]; for (let i = 0; i < ix.length; i += 3) q.b.expandByPoint(A.fromBufferAttribute(V, ix[i])); for (let i = 0; i < ix.length; i += 33) q.N.push(new V3().fromBufferAttribute(V, ix[i])); g.boundingSphere = q.b.getBoundingSphere(new THREE.Sphere()); O.kendi.push(g); const h = new THREE.Mesh(g, mt); h.receiveShadow = true; casting(h); q.g.add(h); q.m.push(h); });
  }
  const E = new THREE.Euler(0, 0, 0, 'YXZ'); P1.forEach((q, k) => { const l = L[k]; q.c = q.b.getCenter(new V3()); for (const m of q.m) m.position.copy(q.c).negate(); q.g.visible = false; O.g.add(q.g); E.set(...l.son); let y = 1e9; for (const n of q.N) y = Math.min(y, C.copy(n).sub(q.c).applyEuler(E).y); q.y = -y - (l.bat ?? .06); const g = 9.8, h = q.c.y - q.y; q.tl = Math.max(.35, (l.v[1] + Math.sqrt(Math.max(.1, l.v[1] * l.v[1] + 2 * g * h))) / g); });
  const cs = Math.cos(ry), sn = Math.sin(ry); let yer = null;
  return { sag, P: P1, p, /** patladıktan t sn sonra; t < 0: sağlam */ kare(t) { const v = t >= 0; sag.visible = !v; P1.forEach((q, k) => { q.g.visible = v; if (!v) return; const l = L[k], u = Math.min(t, q.tl), w = Math.max(0, t - q.tl), kay = .22 * (1 - Math.exp(-3 * w)), x = q.c.x + l.v[0] * (u + kay), z = q.c.z + l.v[2] * (u + kay), f = u / q.tl, e = f * (2 - f), sek = Math.exp(-5 * w) * Math.sin(Math.min(1, w * 2.6) * PI) * .12, wx = p.x + x * cs + z * sn, wz = p.z - x * sn + z * cs; yer = O.W.ground(wx, wz); const yb = yer + q.y, yy = y0 + q.c.y + l.v[1] * u - 4.9 * u * u; O.koy(q.g, C.set(wx, w > 0 ? yb + sek * 2 : Math.max(yb, yy + (yer - y0) * f), wz), ry + l.son[1] * e, (l.son[0] + (l.tur?.[0] ?? 0) * PI * 2) * e + sek, (l.son[2] + (l.tur?.[1] ?? 0) * PI * 2) * e); }); },
    /** durmuş parçalar kurşunu ve yolu keser */ son() { for (const q of P1) { for (const m of q.m) O.kati(m); if (q.y > .1) O.engelAg(q.g, .4, 1.8, .8); } } };
}
/** yerdeki yanan sıvı ya da kalıntı: noktaların çevresinde ayak basanı yakar */
export function yakar(O, L, r = 1.4) { let t = 0; return dt => { if ((t -= dt) > 0 || O.S.icerde != !!O.B) return; const c = camera.position; for (const a of L) if (a.on && Math.hypot(a.p.x - c.x, a.p.z - c.z) < (a.yak ?? r) && Math.abs(P.y - 1.7 - a.p.y) < 1.4) { t = .5; hurt(9); msg('Alevlerden uzaklaş!', .9); return; } }; }
/** yan yatmış ya da ayakta duran nesneyi bir ucundan devirme eğrisi: 0..1 */
export const devril = (t, T) => { const u = clamp(t / T, 0, 1); return u < 1 ? u * u * u : 1 - .035 * Math.exp(-(t - T) * 4) * Math.abs(Math.sin((t - T) * 9)); };
