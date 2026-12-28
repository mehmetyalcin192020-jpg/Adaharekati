/* Ana binalar: iki dış alanı birbirine bağlayan çok katlı yapılar. Modeli, engelleri, kapıları ve katlar arası yol bulma ağı burada kurulur.
   Yerel eksenler: +z girişe (oyuncunun geldiği yöne), -z çıkışa bakar */
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { scene, camera, casting, shadowDirty } from './scene.js';
import { models, tex } from './assets.js';
import { World, boxG, floats, duzUV, halo, HITM, V3 } from './world.js';
import { cast, hazirBvh } from './bvh.js';
import { clamp } from './utils.js';
import { P } from './state.js';
import { dustRing } from './effects.js';
import { sfx } from './audio.js';
import { Nav, NB } from './nav.js';

const F32 = THREE.Float32BufferAttribute, DOWN = new V3(0, -1, 0), A = new V3(), Q = {};
const KAPI = { ahsap: ['tahta', 0x8a7458], celik: ['duz', 0x59614f], telkapi: ['duz', 0x5a5c52], kepenk: ['oluklu', 0x8a8c84], agir: ['tahta', 0x6c5442] }; // malzeme ve renk

const GOLGE = new THREE.MeshBasicMaterial();
export class Ana {
  /** @param ad model adı  @param W dış alan (malzemelerini kullanır)  @param o { x, y, z, a }: binanın yeri */
  constructor(ad, W, o) {
    this.ad = ad; this.W = W; this.L = W.L; Object.assign(this, o); this.c = Math.cos(o.a); this.n = Math.sin(o.a); this.root = models[ad].children.find(q => q.userData.ana) ?? models[ad]; const u = this.u = this.root.userData; this.group = new THREE.Group(); this.sol = []; this.col = []; this.lamps = []; this.lampy = W.lampy; this.oda = []; this.kapi = {};
    this.m = new THREE.Matrix4().makeRotationY(o.a).setPosition(o.x, o.y, o.z); this.R = Math.hypot(u.w, u.d) / 2 + 2; this.dip = o.y + u.dip;
    this.ayak = { x: o.x, z: o.z, c: this.c, n: this.n, g: u.govde, w: Math.max(...u.govde.map(g => g[1])) - Math.min(...u.govde.map(g => g[0])), z0: Math.min(...u.govde.map(g => g[2])), z1: Math.max(...u.govde.map(g => g[3])), x0: Math.min(...u.govde.map(g => g[0])), x1: Math.max(...u.govde.map(g => g[1])) };
  }
  local(x, z, o = Q) { const dx = x - this.x, dz = z - this.z; o.x = dx * this.c - dz * this.n; o.z = dx * this.n + dz * this.c; return o; }
  world(x, z, o = {}) { o.x = this.x + x * this.c + z * this.n; o.z = this.z - x * this.n + z * this.c; return o; }
  /** nokta binanın oturduğu alanda mı; m: dışa pay */
  icinde(x, z, m = 0) { const q = this.local(x, z); return this.u.govde.some(g => q.x > g[0] - m && q.x < g[1] + m && q.z > g[2] - m && q.z < g[3] + m); }
  /** (x, z)'de y yüksekliğindeki ayağın altındaki döşeme */
  kot(x, z, y) { const q = this.local(x, z); let b = -1e9; y -= this.y; for (const p of this.u.plaka) { if (q.x < p[1] || q.x > p[2] || q.z < p[3] || q.z > p[4]) continue; const h = p[7] ? p[5] + (p[6] - p[5]) * (q.z - p[3]) / (p[4] - p[3]) : p[5] + (p[6] - p[5]) * (q.x - p[1]) / (p[2] - p[1]); if (h <= y + .7 && h > b) b = h; } return b < -1e8 ? this.dip : b + this.y; }
  dim() { return 1; }
  light(x, y, z) { return World.prototype.light.call(this, x, y, z, 0); }
  /** adım adım kurar (her adımda yield: kare takılmasın) */
  *kur() {
    const { u, m, W } = this; for (const [x, y, z, c, R, k, glow] of u.lamps) { const p = this.world(x, z), hue = new THREE.Color(c); this.lamps.push({ s: 0, x: p.x, y: this.y + y, z: p.z, c: hue.clone().multiplyScalar(k * (this.L.lampK ?? 1)), r: R, glow, hue }); }
    for (const [x, z, hx, hz, y0, y1, ry] of u.col) this.engel(x, z, hx, hz, ry, y0, y1);
    const T = models[this.ad].userData.isik, bin = new Map();
    const parts = []; this.root.traverse(o => { if (o.isMesh) parts.push(o); });
    for (const o of parts) {
      const n = o.material.name; let g = floats(o.geometry); if (n.startsWith('hit_')) { this.solid(g, m, n.slice(4)); yield; continue; }
      const es = n.endsWith('_es'), b = n.replace('_es', '').replace('_ic', ''), ic = n.includes('_ic'), lm = o.geometry.attributes._isik && b != 'isik' ? { lm: 1, ad: this.ad } : {}; g = g.clone();
      if (lm.lm) { const p = o.geometry.attributes.uv1, v = o.geometry.attributes._isik, N = p.count, a = new Float32Array(N * 2), c = new Float32Array(N * 4); for (let i = 0; i < N; i++) { const x = p.getX(i); a[i * 2] = x > .9995 ? 2 : x / 2; a[i * 2 + 1] = p.getY(i); c.set([v.getX(i), v.getY(i), v.getZ(i), v.getW(i)], i * 4); } g.setAttribute('lu', new F32(a, 2)); g.setAttribute('li', new F32(c, 4)); }
      const mat = b == 'isik' ? W.glow : W.mat(b, this.L.snow && (ic || b == 'cuval') ? { ic: 1, ...lm } : lm); if (mat.map) g = duzUV(g); g.applyMatrix4(m); if (b != 'isik') { const t = 1 / (mat.userData.tile ?? 1), U = g.attributes.uv; for (let i = 0; i < U.count; i++) U.setXY(i, U.getX(i) * t, U.getY(i) * t); }
      yield; if (this.lampy || g.attributes.lu) { const P = g.attributes.position, a = new Float32Array(P.count * 3), c = new Float32Array(P.count * 3); for (let i = 0; i < P.count; i++) { const r = this.light(P.getX(i), P.getY(i), P.getZ(i)); a.set(r.subarray(0, 3), i * 3); c.set(r.subarray(3, 6), i * 3); if (i % 4000 == 3999) yield; } g.setAttribute('aL', new F32(a, 3)); g.setAttribute('aD', new F32(c, 3)); }
      const key = mat.uuid + (es ? 'e' : ic ? 'i' : ''); if (!bin.has(key)) bin.set(key, { mat, es, ic, l: [] }); bin.get(key).l.push(g); yield;
    }
    for (const { mat, es, ic, l } of bin.values()) { const g = l.length > 1 ? mergeGeometries(l) : l[0], q = new THREE.Mesh(g, mat); g.computeBoundingSphere(); if (!es && !(ic && !this.L.acik)) casting(q); q.receiveShadow = true; q.userData.oda = es || ic; if (es) this.oda.push(q); this.group.add(q); yield; }
    { /* duvar, döşeme ve dam güneşi keser: yalnızca gölge haritasına çizilen sade kabuk */
      const l = this.sol.map(({ o }) => { const g = new THREE.BufferGeometry(), q = o.geometry; g.setAttribute('position', q.attributes.position.clone()); const n = q.attributes.position.count; g.setIndex(q.index ? [...q.index.array] : Array.from({ length: n }, (_, i) => i)); return g.applyMatrix4(o.matrix); }); yield;
      if (l.length) { const q = casting(new THREE.Mesh(mergeGeometries(l), GOLGE)); q.layers.disable(0); this.group.add(q); } yield;
    }
    if (this.lamps.length) this.group.add(this.halos = halo(this.lamps));
    for (const k of u.kapi) this.kapi[k.ad] = new Kapi(this, k);
    for (const e of this.sol) { yield* hazirBvh(e.o); yield; } this.nav = new KatNav(this); yield* this.nav.kur();
    this.group.updateMatrixWorld(true); this.group.matrixWorldAutoUpdate = false;
  }
  engel(x, z, hx, hz, ry, y0, y1) { const p = this.world(x, z), a = this.a + ry, c = { x: p.x, z: p.z, r: Math.min(hx, hz), hx, hz, c: Math.cos(a), n: Math.sin(a), y0: this.y + y0, y1: this.y + y1, tall: y1, s: 0 }; this.col.push(c); return c; }
  solid(geo, m, surf) { const o = new THREE.Mesh(geo, HITM); o.matrixAutoUpdate = false; o.matrix.copy(m); o.matrixWorld.copy(m); o.userData = { surf, crown: null }; geo.boundingSphere ?? geo.computeBoundingSphere(); const e = { s: 0, r: geo.boundingSphere.radius, o }; this.sol.push(e); return e; }
  /** kameraya göre: döşeme yalnızca yakındayken çizilir */
  update(cam) { const d = Math.hypot(cam.x - this.x, cam.z - this.z); for (const o of this.oda) o.visible = d < this.R + 32; if (this.halos) this.halos.visible = d < this.R + 60; for (const k in this.kapi) this.kapi[k].update(); this.yakin = d; }
  /** geride kaldı: içi, engelleri ve yol ağı bellekten atılır, yalnızca dış kabuğu kalır */
  kabuk() { if (this.sahne) { this.group.remove(this.sahne.g); this.sahne.at(); this.sahne = null; } /* görev eşyalarının dokuları bölgeyle atılır */ for (const o of [...this.group.children]) if (o.userData.oda) { o.geometry.dispose(); this.group.remove(o); } this.oda = []; if (this.halos) { this.group.remove(this.halos); this.halos.geometry.dispose(); this.halos.material.dispose(); this.halos = null; } this.nav = null; this.lamps = []; shadowDirty(); }
  dispose() { scene.remove(this.group); this.group.traverse(o => { o.geometry?.dispose(); if (o.isPoints) o.material.dispose(); }); this.sol = []; this.col = []; this.nav = null; shadowDirty(); }
}

/* ---------- kapılar ---------- */
let kirmizi, yesil, isikG;
/** Açılıp kapanan geçit. t: 0 kapalı, 1 açık */
class Kapi {
  constructor(B, k) {
    this.B = B; Object.assign(this, k); this.t0 = k.t; const p = B.world(k.x, k.z); this.x = p.x; this.z = p.z; this.y = B.y + k.y; this.lx = k.x; this.lz = k.z; this.t = 0; this.hedef = 0; const g = this.g = new THREE.Group(); g.position.set(p.x, this.y, p.z); g.rotation.y = B.a + k.ry; this.leaf = [];
    const [m, c] = KAPI[k.tip] ?? KAPI.ahsap, mat = B.W.mat(tex[`z_${m}_renk`] || m == 'duz' ? m : 'duz', B.L.snow ? { ic: 1 } : {}), t = 1 / (mat.userData.tile ?? 1), w = k.w, h = k.h, box = (sz, pos, col = c, rz = 0) => { const q = boxG(...sz), U = q.attributes.uv, C = new THREE.Color(col), n = q.attributes.position.count, a = new Float32Array(n * 3); for (let i = 0; i < U.count; i++) { U.setXY(i, U.getX(i) * t, U.getY(i) * t); a.set([C.r, C.g, C.b], i * 3); } q.setAttribute('color', new F32(a, 3)); q.setAttribute('aL', new F32(new Float32Array(n * 3), 3)); q.setAttribute('aD', new F32(new Float32Array(n * 3), 3)); if (rz) q.rotateZ(rz); return q.translate(...pos); };
    const add = (l, x) => { const o = new THREE.Mesh(mergeGeometries(l), mat); o.position.x = x; o.castShadow = o.receiveShadow = true; g.add(o); this.leaf.push(o); return o; }, koyu = 0x34322e;
    if (k.tip == 'kepenk') add([box([w, h, .06], [0, h / 2, 0]), box([w, .12, .1], [0, .06, 0], koyu)], 0);
    else for (const s of [-1, 1]) { const W2 = w / 2 - .01, x = -s * W2 / 2, L = []; if (k.tip == 'telkapi') { for (const y of [.08, h * .5, h - .05]) L.push(box([W2, .06, .06], [x, y, 0])); for (let i = 0; i <= 7; i++) L.push(box([.035, h, .035], [-s * (i / 7 * (W2 - .06) + .03), h / 2, 0])); L.push(box([Math.hypot(W2, h) * .96, .04, .04], [x, h / 2, .03], c, s * Math.atan2(h, W2))); }
      else { L.push(box([W2, h, .07], [x, h / 2, 0])); for (const y of [.3, h * .55, h - .3]) L.push(box([W2 - .12, .13, .05], [x, y, .05], k.tip == 'celik' ? 0x484f41 : koyu), box([W2 - .12, .13, .05], [x, y, -.05], k.tip == 'celik' ? 0x484f41 : koyu)); L.push(box([.05, .22, .16], [-s * (W2 - .16), 1.05, 0], koyu)); }
      add(L, s * w / 2).userData.s = s; }
    /* üstündeki lamba: kırmızı kilitli, yeşil açık */
    kirmizi ??= new THREE.MeshBasicMaterial({ color: new THREE.Color(5, .35, .15), fog: false }); yesil ??= new THREE.MeshBasicMaterial({ color: new THREE.Color(.5, 4.2, 1.1), fog: false }); isikG ??= new THREE.CylinderGeometry(.075, .095, .16, 12);
    this.lamba = [-1, 1].map(s => { const o = new THREE.Mesh(isikG, kirmizi); o.position.set(0, h + .3, s * (k.t + .12)); if (k.tip == 'telkapi') o.position.set(s * (w / 2 + .1), h + .1, 0); g.add(o); return o; });
    this.col = B.engel(k.x, k.z, w / 2 + .1, .16, k.ry, k.y - .2, k.y + h); const u = new THREE.BoxGeometry(w + .1, h, .14).translate(0, h / 2, 0); g.updateMatrixWorld(true); this.sol = B.solid(u, g.matrixWorld.clone(), k.tip == 'ahsap' || k.tip == 'agir' ? 'wood' : 'metal'); if (k.tip == 'telkapi') B.sol.splice(B.sol.indexOf(this.sol), 1); B.group.add(g);
  }
  /** @param t 1 aç, 0 kapat  @param hemen canlandırmadan */
  git(t, hemen) { if (this.hedef == t && !hemen) return false; this.hedef = t; if (hemen) this.t = t; const { B, col, sol } = this, i = B.col.indexOf(col), j = B.sol.indexOf(sol); if (t && i >= 0) B.col.splice(i, 1); if (!t && i < 0) B.col.push(col); if (this.tip != 'telkapi') { if (t && j >= 0) B.sol.splice(j, 1); if (!t && j < 0) B.sol.push(sol); } B.kirli = true; this.ciz(); return true; }
  /** geçit molozla kapanır */
  cok() {
    this.git(0, true); const { w, h } = this, mat = this.B.W.mat(tex.z_beton_renk ? 'beton' : 'duz', this.B.L.snow ? { ic: 1 } : {}), t = 1 / (mat.userData.tile ?? 1), l = []; for (const o of this.leaf) o.visible = false; for (const o of this.lamba) o.visible = false;
    for (let i = 0; i < 34; i++) { const y = (i / 34) ** 1.2 * h, r = 1 - y / h * .5, q = boxG(.35 + Math.random() * .7, .25 + Math.random() * .4, .35 + Math.random() * .6), U = q.attributes.uv, n = q.attributes.position.count, c = .55 + Math.random() * .4; for (let j = 0; j < U.count; j++) U.setXY(j, U.getX(j) * t, U.getY(j) * t); q.setAttribute('color', new F32(new Float32Array(n * 3).fill(c), 3)); for (const a of ['aL', 'aD']) q.setAttribute(a, new F32(new Float32Array(n * 3), 3)); l.push(q.rotateX(Math.random() * 3).rotateY(Math.random() * 3).translate((Math.random() - .5) * (w + .7), y, (Math.random() - .5) * 1.5 * r)); }
    const o = this.enkaz = new THREE.Mesh(mergeGeometries(l), mat); o.castShadow = o.receiveShadow = true; o.position.y = 2.6; this.dus = 0; this.g.add(o); this.t = 0; for (const s of [-.6, .6]) dustRing(this.x + s, this.z, 20, 2.6); sfx.boom(this.g.position); P.shake = Math.max(P.shake, .5);
  }
  isik(on) { for (const l of this.lamba) l.material = on ? yesil : kirmizi; }
  update(dt = .016) { if (this.enkaz && this.enkaz.position.y > 0) { this.dus += dt * 14; this.enkaz.position.y = Math.max(0, this.enkaz.position.y - this.dus * dt); this.enkaz.updateMatrixWorld(true); if (!this.enkaz.position.y) shadowDirty(); } if (this.t == this.hedef) return; this.t += clamp(this.hedef - this.t, -dt * 2.2, dt * 1.4); this.ciz(); }
  ciz() { const e = this.t * this.t * (3 - 2 * this.t); for (const o of this.leaf) { if (this.tip == 'kepenk') { o.position.y = e * (this.h - .15); o.scale.y = 1 - e * .82; } else o.rotation.y = o.userData.s * e * 1.75; o.updateMatrixWorld(true); } this.g.updateMatrixWorld(true); if (this.t == this.hedef) shadowDirty(); }
}

/* ---------- katlar arası yol ağı ---------- */
const D = .4;
export class KatNav extends Nav {
  constructor(B) { super(); this.B = B; this.D = D; this.ic = true; const f = B.ayak; this.x0 = f.x0; this.z1 = f.z1; this.M = Math.ceil((f.x1 - f.x0) / D) + 1; this.N = Math.ceil((f.z1 - f.z0) / D) + 1; this.kat = Math.max(...B.u.plaka.map(p => p[0])) + 1; this.P = this.N * this.M; this.T = this.P * this.kat; }
  /** a: girişten çıkışa, k: soldan sağa, L: kat */
  *kur() {
    const { B, N, M, P, T, kat } = this, free = this.free = new Uint8Array(T), top = this.top = new Uint8Array(T), yy = this.yy = new Float32Array(T).fill(NaN), rampa = new Uint8Array(T);
    for (const p of B.u.plaka) { const [L, x0, x1, z0, z1, h0, h1, e] = p; for (let a = Math.max(0, Math.ceil((this.z1 - z1) / D - .01)); a <= Math.min(N - 1, (this.z1 - z0) / D + .01); a++) for (let k = Math.max(0, Math.ceil((x0 - this.x0) / D - .01)); k <= Math.min(M - 1, (x1 - this.x0) / D + .01); k++) { const x = this.x0 + k * D, z = this.z1 - a * D, j = L * P + a * M + k, egim = h0 != h1; if (rampa[j] && !egim) continue; yy[j] = egim ? e ? h0 + (h1 - h0) * clamp((z - z0) / (z1 - z0), 0, 1) : h0 + (h1 - h0) * clamp((x - x0) / (x1 - x0), 0, 1) : h0; free[j] = 1; if (egim) rampa[j] = 1; } }
    yield;
    for (const [cx, cz, hx, hz, y0, y1, ry] of B.u.col) {
      const R = Math.hypot(hx, hz) + .5, C = Math.cos(ry), S = Math.sin(ry); for (let a = Math.max(0, Math.floor((this.z1 - cz - R) / D)); a <= Math.min(N - 1, (this.z1 - cz + R) / D + 1); a++) for (let k = Math.max(0, Math.floor((cx - R - this.x0) / D)); k <= Math.min(M - 1, (cx + R - this.x0) / D + 1); k++) {
        const x = this.x0 + k * D - cx, z = this.z1 - a * D - cz, d = Math.hypot(Math.max(0, Math.abs(x * C - z * S) - hx), Math.max(0, Math.abs(x * S + z * C) - hz)); if (d > .44) continue;
        for (let L = 0; L < kat; L++) { const j = L * P + a * M + k, y = yy[j]; if (y !== y || y0 > y + 1.7 || y1 < y + .32) continue; if (d < (rampa[j] ? .26 : .42)) free[j] = 0; if (d < .25 && y0 < y + .6) top[j] = Math.max(top[j], Math.min(250, (y1 - y) * 50)); }
      }
    }
    yield; const g = B.u.kapi.find(k => k.ad == 'giris'), c = B.u.kapi.find(k => k.ad == 'cikis'); // girişten yürüyerek varılan hücreler
    const que = this.que = new Int32Array(T), seen = this.ok = new Uint8Array(T), uz = this.uzak = new Int16Array(T).fill(-1); const bas = this.bul(g.x, g.z - .9, g.y); let n = 0; if (bas >= 0) { seen[bas] = 1; uz[bas] = 0; que[n++] = bas; }
    for (let h = 0; h < n; h++) { const j = que[h], q = j % P, a = q / M | 0, k = q % M; for (const [x, y] of NB) { const o = this.go(j, a, k, x, y); if (o >= 0 && !seen[o]) { seen[o] = 1; uz[o] = uz[j] + 1; que[n++] = o; } } if (h % 6000 == 5999) yield; }
    this.sayi = n; this.giris = bas; this.cikis = this.bul(c.x, c.z + .9, c.y, true); this.boy = this.cikis >= 0 ? uz[this.cikis] * D : 0; this.dist = new Int16Array(T).fill(-1); this.fc = -1;
    /* siper: yanında bel ya da baş boyu engel */
    const cov = this.cov = new Uint8Array(T); for (let i = 0; i < n; i++) { const j = que[i], q = j % P, a = q / M | 0, k = q % M; let t = 0; for (const [x, y] of NB) for (let r = 1; r < 3; r++) { const u = a + x * r, v = k + y * r; if (u >= 0 && v >= 0 && u < N && v < M) t = Math.max(t, top[j - q + u * M + v]); } cov[j] = t > 80 ? 2 : t > 36 ? 1 : 0; }
    this.hucre = que.slice(0, n);
  }
  /** (x, z, y) yerel noktasına en yakın boş hücre; ok: yalnızca varılabilenler */
  bul(x, z, y, ok) { const a0 = Math.round((this.z1 - z) / D), k0 = Math.round((x - this.x0) / D); let b = -1, bd = 1e9; for (let L = 0; L < this.kat; L++) for (let a = Math.max(0, a0 - 7); a <= Math.min(this.N - 1, a0 + 7); a++) for (let k = Math.max(0, k0 - 7); k <= Math.min(this.M - 1, k0 + 7); k++) { const j = L * this.P + a * this.M + k; if (!this.free[j] || ok && !this.ok[j]) continue; const d = (a - a0) ** 2 + (k - k0) ** 2 + ((this.yy[j] - y) * 4) ** 2; if (d < bd) { bd = d; b = j; } } return b; }
  go(j, a, k, x, y) {
    const A = a + x, B = k + y, { N, M, P, free, yy } = this; if (A < 0 || B < 0 || A >= N || B >= M) return -1; const h = yy[j], q = A * M + B; let o = -1, bd = x && y ? .5 : .42; for (let i = q; i < this.T; i += P) if (free[i]) { const d = Math.abs(yy[i] - h); if (d < bd) { bd = d; o = i; } } if (o < 0 || !(x && y)) return o;
    return this.go(j, a, k, x, 0) < 0 || this.go(j, a, k, 0, y) < 0 ? -1 : o;
  }
  at(x, z, y) { const q = this.B.local(x, z); return this.bul(q.x, q.z, y - this.B.y, true); }
  cellOf(e) { const p = e.g.position; return this.at(p.x, p.z, p.y); }
  /** oyuncu dışarıdaysa ızgaranın dışına taşan yer */
  oyuncu() { const c = camera.position, q = this.B.local(c.x, c.z), ic = this.B.icinde(c.x, c.z, -.2), j = ic ? this.at(c.x, c.z, c.y - 1.6) : this.giris; return { j, a: Math.round((this.z1 - q.z) / D), k: Math.round((q.x - this.x0) / D), ic }; }
  xz(j, o) { const q = j % this.P, p = this.B.world(this.x0 + (q % this.M) * D, this.z1 - (q / this.M | 0) * D); o.x = p.x; o.z = p.z; o.y = this.B.y + this.yy[j]; return o; }
  near(j) { return j; }
  yer(j) { const o = this.xz(j, {}); o.s = 0; o.l = 0; o.j = j; return o; }
  init(e, at) { Object.assign(e, { at: { s: 0, l: 0 }, yT: 0, fy: at.y }); e.g.position.y = at.y; }
  isikla(e) { e.body.light(this.B, e.g.position, 0); }
  settle(e, dt) {
    const p = e.g.position; if ((e.yT -= dt) < 0) { e.yT = .06; e.fy = Math.max(this.B.kot(p.x, p.z, p.y), cast(this.B.yer ??= this.B.sol.map(s => s.o), A.set(p.x, p.y + .5, p.z), DOWN, 1.1)?.point.y ?? -1e9); if ((e.lT = (e.lT ?? 0) + 1) % 2) this.isikla(e); }
    p.y += clamp(e.fy - p.y, -7 * dt, 5 * dt);
  }
  /** binanın dışına itilmesin */
  clamp(pos, rad) { const B = this.B, f = B.ayak, q = B.local(pos.x, pos.z), x = clamp(q.x, f.x0 + rad, f.x1 - rad), z = clamp(q.z, f.z0 + rad, f.z1 - rad); if (x == q.x && z == q.z) return; const p = B.world(x, z); pos.x = p.x; pos.z = p.z; }
}
