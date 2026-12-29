/* Canlı sahne: mekânda gerçek zamanda gelişen olaylar. Durağan dünya (World, Ana) bir kez kurulur; burada yalnızca hareket eden,
   yanan, yıkılan ve el sürülen nesneler durur. Mekân dosyası (yer/*.js) nesneleri kurar ve olayların zaman çizelgesini verir.
   Olayın kare(t) işlevi yalnızca zamana bağlıdır: ölünce ya da kayıt noktasında sahne yeniden kurulup olay sonuna sarılabilir */
import * as THREE from 'three';
import { models, tex } from './assets.js';
import { dress, floats, mtx, boxG, halo, HITM } from './world.js';
import { casting, shadowDirty, camera } from './scene.js';
import { particle, spray, boom, tracer } from './effects.js';
import { blast } from './tubes.js';
import { sfx } from './audio.js';
import { tazele } from './bvh.js';
import { YolNav } from './squad.js';
import { rand } from './utils.js';
import { kademe, birak } from './lod.js';
import { G, P } from './state.js';

const V3 = THREE.Vector3, M4 = THREE.Matrix4, F32 = THREE.Float32BufferAttribute, A = new V3(), C = new V3(), Qa = new THREE.Quaternion(), Qb = new THREE.Quaternion(), Ma = new M4(), BIR = new V3(1, 1, 1), UST = new V3(0, 1, 0), D1 = new V3();
const coz = s => { const b = atob(s), o = new Uint8Array(b.length); for (let i = 0; i < o.length; i++) o[i] = b.charCodeAt(i); return o.buffer; };
const HALE = 28; // aynı anda parlayan ateş ve lamba sayısı

export class Sahne {
  /** @param S hikâye  @param W dış alan  @param B bina (verilirse yerel eksenler binanınki)  @param kur (O) => { olay, adim, ... } */
  constructor(S, W, B, kur) { this.S = S; this.W = W; this.B = B; this.tanim = kur; this.ana = B ?? W; this.kur(); }
  kur() {
    this.g = new THREE.Group(); this.sol = []; this.col = []; this.ates_ = []; this.akan = []; this.sinir = null; this.sular = []; this.t = 0; this.kendi = []; this.kad = []; this.lambalar = []; this.agEk = null;
    this.hale = halo(Array.from({ length: HALE }, () => ({ x: 0, y: -999, z: 0, hue: new THREE.Color(0), glow: 0 }))); this.hale.userData.ek = true; this.g.add(this.hale); Object.assign(this, { olay: {}, adim: [] }, this.tanim(this)); this.g.updateMatrixWorld(true); this.ana.group.add(this.g); this.basladi = false; this.S.kirli = true; if (this.agda) this.yolAgi(); /* sahnenin duran engelleri de yol ağında */ shadowDirty();
  }
  /** ilk hâline döner */
  yenile() { this.ana.group.remove(this.g); this.at(); this.kur(); this.ana.group.updateMatrixWorld(true); }
  at() { this.kad.forEach(birak); for (const g of this.kendi) g.dispose(); this.hale.geometry.dispose(); this.hale.material.dispose(); }

  /* ---------- yer ---------- */
  /** yol boyunca s, eksenden l uzaklıktaki nokta; y: zeminden yükseklik */
  yol(s, l, y = 0) { const p = this.W.path.at(s, l, {}); return new V3(p.x, this.W.h(s, l) + y, p.z); }
  aci(s) { return this.W.path.at(s, 0, {}).a; }
  /** binanın içindeki nokta */
  ic(x, y, z) { const p = this.B.world(x, z); return new V3(p.x, this.B.y + y, p.z); }

  /* ---------- nesneler ---------- */
  /** paketteki model; dilim: [x0, x1] birden çok nesne taşıyan dosyadan biri (x0 + 5 merkeze alınır). o: lamba (köşelere pişecek ek ışık), yerel: kir deseni nesneyle gider */
  model(ad, o = {}) {
    const g = new THREE.Group(); models[ad].updateMatrixWorld(true); models[ad].traverse(q => {
      if (!q.isMesh) return; const key = `sahne:${ad}:${+!!o.yerel}`; let mat = this.W.mats.get(key); if (!mat) { mat = q.material.clone(); mat.roughness = Math.max(mat.roughness, .55); mat.userData = { ...mat.userData, yerel: !!o.yerel, bina: ad }; if (o.renk != null) mat.color.multiply(new THREE.Color(o.renk)); dress(mat); this.W.mats.set(key, mat); }
      let geo = q.geometry; if (o.dilim != null) { geo = klon(geo); const P = geo.attributes.position, I = geo.index.array, x0 = o.dilim * 10 - 5, ix = []; for (let i = 0; i < I.length; i += 3) { const x = P.getX(I[i]); if (x > x0 && x < x0 + 10) ix.push(I[i], I[i + 1], I[i + 2]); } geo.setIndex(ix); geo.translate(-o.dilim * 10, 0, 0); { /* yalnızca bu dilimin köşeleri: ötekiler küreyi büyütmesin */ const b = new THREE.Box3(); for (const i of ix) b.expandByPoint(C.fromBufferAttribute(P, i)); geo.boundingSphere = b.getBoundingSphere(new THREE.Sphere()); } this.kendi.push(geo); }
      const m = new THREE.Mesh(geo, mat); m.receiveShadow = true; if (o.kop) { m.geometry = klon(m.geometry); this.kendi.push(m.geometry); } if (o.golge !== false) casting(m); g.add(m);
    }); this.g.add(g); this.kad.push(g); return kademe(g);
  }
  /** gorev modelindeki nesne: 0 çanta, 1 pano, 2 valf, 3 makas kolu, 4 telsiz */
  nesne(no, p, ry = 0) { return this.koy(this.model('gorev', { dilim: no, golge: !!no }), p, ry); }
  /** yerleştirilince görünen patlayıcı çantası ve yanıp sönen fünyesi */
  canta(p, ry = 0) { const g = this.nesne(0, p, ry), l = this.lamba(new V3(p.x, p.y + .52, p.z), { on: false, yan: 14, boy: .5 }); g.visible = false; return { g, l, tak: () => { g.visible = true; l.on = true; }, kalk: () => { g.visible = false; l.on = false; } }; }
  /** ışıldak huzmesi: bak(hedef) ile döner */
  huzme(p) { const k = this.W.kinds.get('huzme').parts[0], m = new THREE.Mesh(k.geo, k.mat), l = this.lamba(p, { c: 0xdfe9ff, boy: 5 }); l.renk.multiplyScalar(2.4); m.position.copy(p); m.renderOrder = 4; this.g.add(m); return { m, l, bak: h => { m.quaternion.setFromUnitVectors(UST, A.copy(h).sub(p).normalize()); m.updateMatrixWorld(); }, kapat: () => { m.visible = false; l.on = false; } }; }
  /** kutulardan tek ağ. l: [[genişlik, yükseklik, boy, x, y, z, ry, renk]], taban y'de */
  kutu(mat, l, o = {}) {
    const m = this.W.mat(mat), t = 1 / (m.userData.tile ?? 1), P = [], N = [], U = [], K = [], ix = []; for (const [w, h, d, x, y, z, ry = 0, renk = 0xffffff, rx = 0, rz = 0] of l) {
      const q = boxG(w, h, d).translate(0, h / 2, 0).applyMatrix4(mtx(x, y, z, ry, 1, rx, rz)), b = P.length / 3, c = new THREE.Color(renk), kay = rand(0, 1); P.push(...q.attributes.position.array); N.push(...q.attributes.normal.array); for (let i = 0; i < q.attributes.uv.count; i++) { U.push(q.attributes.uv.getX(i) * t + kay, q.attributes.uv.getY(i) * t); K.push(c.r, c.g, c.b); } for (const i of q.index.array) ix.push(b + i); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new F32(P, 3)); g.setAttribute('normal', new F32(N, 3)); g.setAttribute('uv', new F32(U, 2)); g.setAttribute('color', new F32(K, 3)); g.setIndex(ix); this.kendi.push(g);
    const q = new THREE.Mesh(g, m); q.receiveShadow = true; if (o.golge !== false) casting(q); (o.ust ?? this.g).add(q); return q;
  }
  koy(o, p, ry = 0, rx = 0, rz = 0) { o.position.copy(p); o.rotation.set(rx, ry, rz, 'YXZ'); o.updateMatrixWorld(true); return o; }
  /** nesnenin köşelerine durduğu yerdeki lambaların (ve ek listenin) ışığını pişirir */
  isikla(o, ek = []) { o.updateMatrixWorld(true); const L = [...this.ana.lamps, ...ek].map(q => ({ ...q, s: 0 })); o.traverse(m => { if (!m.isMesh || m.isPoints) return; const g = klon(m.geometry), P = g.attributes.position, a = new Float32Array(P.count * 3), b = new Float32Array(P.count * 3); for (let i = 0; i < P.count; i++) { A.fromBufferAttribute(P, i).applyMatrix4(m.matrixWorld); const r = this.W.light(A.x, A.y, A.z, 0, L); a.set(r.subarray(0, 3), i * 3); b.set(r.subarray(3, 6), i * 3); } g.setAttribute('aL', new F32(a, 3)); g.setAttribute('aD', new F32(b, 3)); m.geometry = g; this.kendi.push(g); }); this.W.li = 0; return o; }

  /* ---------- vuruş yüzeyi ve engel ---------- */
  /** ağın kendisi (ya da geo) kurşunu keser, üstünde yürünür */
  kati(o, geo, surf = 'metal') { o.updateMatrixWorld(true); const q = new THREE.Mesh(geo ?? o.geometry, HITM); q.matrixAutoUpdate = q.matrixWorldAutoUpdate = false; q.matrixWorld.copy(o.matrixWorld); q.userData = { surf, crown: null }; q.bag = o; this.sol.push(q); this.S.kirli = true; return q; }
  /** taşınan nesnenin vuruş yüzeyini yeni yerine alır */
  tasi(q) { q.matrixWorld.copy(q.bag.matrixWorld); tazele(q); }
  /** dik kutu engel: merkez dünya noktası p, yarı boylar, açı, yükseklik */
  engel(p, hx, hz, ry, y0, y1) { const c = { x: p.x, z: p.z, r: Math.min(hx, hz), hx, hz, c: Math.cos(ry), n: Math.sin(ry), y0: p.y + y0, y1: p.y + y1, tall: y1, s: 0 }; this.col.push(c); this.S.kirli = true; return c; }
  kaldir(l, q) { const i = l.indexOf(q); if (i >= 0) l.splice(i, 1); this.S.kirli = true; }
  /** ağın yerden y0..y1 arasındaki parçalarını k metrelik engellere çevirir (devrilmiş vinç, raydan çıkmış lokomotif) */
  engelAg(o, y0 = .35, y1 = 1.8, k = .7) {
    o.updateMatrixWorld(true); const hu = new Map(); o.traverse(m => { if (!m.isMesh) return; const I = m.geometry.index.array, N = m.geometry.attributes.position; for (let i = 0; i < I.length; i += 3) for (const [u, v] of [[0, 0], [.5, 0], [0, .5], [.5, .5], [1, 0], [0, 1]]) { C.fromBufferAttribute(N, I[i]).multiplyScalar(1 - u - v); C.addScaledVector(D1.fromBufferAttribute(N, I[i + 1]), u).addScaledVector(D1.fromBufferAttribute(N, I[i + 2]), v).applyMatrix4(m.matrixWorld); const z = this.W.ground(C.x, C.z), y = C.y - z; if (y < y0 || y > y1) continue; const a = Math.round(C.x / k), b = Math.round(C.z / k), n = a + ',' + b, h = hu.get(n) ?? { a, b, z, t: 0 }; h.t = Math.max(h.t, y); hu.set(n, h); } });
    for (const h of hu.values()) this.engel(A.set(h.a * k, h.z, h.b * k), k / 2, k / 2, 0, 0, h.t);
  }
  /** patlama. k: boy; hasar verilirse çevredekileri yaralar; r: yarıçap */
  patla(p, k = 1, o = {}) {
    const q = p.clone(), n = Math.round(6 * k); if (o.hasar) blast(q.x, q.y, q.z, o.hasar, o.r ?? 6); else { boom(q); sfx.boom(q); }
    for (let i = 0; i < n; i++) { D1.set(rand(-1, 1), rand(.1, 1), rand(-1, 1)).multiplyScalar(k * 1.2).add(q); particle(D1, { color: 0xff7a20, hdr: 4.5, size: 1.6 * k, grow: 3 * k, life: rand(.5, 1.1), a: .85, vy: rand(2, 5) * k, vx: rand(-3, 3) * k, vz: rand(-3, 3) * k, drag: 2.5 }); particle(D1, { color: 0x201c19, size: 2 * k, grow: 1.8 * k, life: rand(3, 6), a: .5, vy: rand(1.5, 4) * k, vx: rand(-1.6, 1.6) * k, vz: rand(-1.6, 1.6) * k, drag: .7 }); }
    spray(q, UST, Math.round(26 * k), .9, 9 + 5 * k, { color: 0xffa040, hdr: 4, size: .09, life: 1.4, kind: 2, g: 9, drag: .4 }); const d = q.distanceTo(camera.position); P.shake = Math.max(P.shake, Math.min(1.4, 14 * k / (d + 6)));
  }
  /** izli mermi */
  iz(a, b, renk = 0x9dffa0, hiz = 190) { tracer(a, b, renk, hiz, 9, .05); }
  /** kırılan sac ve tahta: p çevresinde kıvılcım, toz */
  kivilcim(p, n = 14, v = 9) { spray(p, UST, n, 1.4, v, { color: 0xffb050, hdr: 5, size: .07, life: .9, kind: 2, g: 10, drag: .5 }); }
  toz(p, n = 8, k = 1, renk = 0x8a8278) { for (let i = 0; i < n; i++) { D1.set(rand(-2, 2) * k, rand(0, 1.4) * k, rand(-2, 2) * k).add(p); particle(D1, { color: renk, size: 1.4 * k, grow: 1.5 * k, life: rand(1.8, 4), a: .42, vy: rand(.4, 1.6), vx: rand(-2, 2) * k, vz: rand(-2, 2) * k, drag: 1.1 }); } }
  /** su köpüğü */
  kopuk(p, n = 4, k = 1, v = 2) { for (let i = 0; i < n; i++) { D1.set(rand(-1, 1) * k, 0, rand(-1, 1) * k).add(p); particle(D1, { color: 0xc8d6dc, size: 1.1 * k, grow: 1.6 * k, life: rand(.7, 1.5), a: .4, vy: rand(.3, 1) * v, vx: rand(-1, 1) * v, vz: rand(-1, 1) * v, g: 3, drag: 1 }); } }
  /** sarsıntı: uzaklıkla azalır */
  sars(p, k = 1) { P.shake = Math.max(P.shake, Math.min(1.5, k * 60 / (p.distanceTo(camera.position) + 40))); }
  /** dış alanın yol ağını yeni engellerle yeniden kurar; agBas: geri dönüş kapandıysa ağın başladığı yer (kareye bölünmüş) */
yolAgi() {
    if (this.B) return; const W = this.W, ek = [...this.col, ...(this.agEk ?? [])].map(c => { let hs = 0, e = 1e9; for (let s = 0; s <= W.len; s += 6) { const q = W.path.at(s, 0, D1), r = (q.x - c.x) ** 2 + (q.z - c.z) ** 2; if (r < e) { e = r; hs = s; } } const p = W.path.project(c.x, c.z, hs, {}); return { ...c, s: p.s, tall: c.y1 - W.h(p.s, p.l) }; }), n = new YolNav({ __proto__: W, agBas: this.agBas, col: [...W.col, ...ek] }, this.S);
    this.S.sirala(function* () { yield* n.kur(); for (const k of ['free', 'top', 'dk', 'yy', 'ok', 'que', 'cov', 'rm', 'dist', 'fc', 'sayi']) W.nav[k] = n[k]; }());
  }

  /* ---------- yıkılan yapı ---------- */
  /** blender/vincev.py gibi benzetimi önceden hesaplanmış yapı. Bütün parçalar tek ağda durur, her birini bir kemik taşır */
  yikim(ad, yer, ry, tint = {}) {
    const g = new THREE.Group(), src = models[ad]; let u = null; src.traverse(o => { if (o.userData.kare) u = o.userData; }); const n = u.n, p = new Uint16Array(coz(u.p)), q = new Int16Array(coz(u.q)), k = [0, 1, 2].map(i => (u.hi[i] - u.lo[i]) / 65535), sk = new THREE.Skeleton(Array.from({ length: n }, () => new THREE.Bone())); sk.computeBoneTexture(); sk.update = () => {};
    src.traverse(o => { if (!o.isMesh) return; const mn = o.name.split('_')[1], mat = this.W.mat(mn, tint[mn] ? { tint: tint[mn] } : {}), t = 1 / (mat.userData.tile ?? 1), geo = klon(o.geometry), U = geo.attributes.uv; for (let i = 0; i < U.count; i++) U.setXY(i, U.getX(i) * t, U.getY(i) * t); const m = new THREE.SkinnedMesh(geo, mat); m.bindMode = 'detached'; m.bind(sk, new M4()); m.bindMatrixInverse.identity(); m.frustumCulled = false; m.receiveShadow = true; casting(m); g.add(m); this.kendi.push(geo); });
    this.koy(g, yer, ry); this.g.add(g); this.isikla(g); const T0 = Array.from({ length: n }, (_, i) => this.poz(u, p, q, k, i, 0, new M4()).invert()), son = (u.kare - 1) * u.adim; for (let i = 0; i < n; i++) Ma.identity().toArray(sk.boneMatrices, i * 16); sk.boneTexture.needsUpdate = true;
    return { g, sure: son, kutu: u.kutu, agir: u.agir, oyna: t => { const f = Math.min(u.kare - 1.001, Math.max(0, t / u.adim)), a = f | 0, w = f - a; for (let i = 0; i < n; i++) { this.poz(u, p, q, k, i, a, Ma, w).multiply(T0[i]).toArray(sk.boneMatrices, i * 16); } sk.boneTexture.needsUpdate = true; },
      /** yıkım başlamadan önce ilk n parçayı yapının ekseninde kaydırır (rayda yürüyen vinç) */
      it: (n, x, y, z) => { Ma.identity().setPosition(x, y, z); for (let i = 0; i < n; i++) Ma.toArray(sk.boneMatrices, i * 16); sk.boneTexture.needsUpdate = true; },
      /** t anında i. parçanın dünyadaki yeri */
      yeri: (i, t, o) => { const a = Math.min(u.kare - 1, t / u.adim | 0) * n + i; return o.set(u.lo[0] + p[a * 3] * k[0], u.lo[1] + p[a * 3 + 1] * k[1], u.lo[2] + p[a * 3 + 2] * k[2]).applyMatrix4(g.matrixWorld); } };
  }
  poz(u, p, q, k, i, f, m, w = 0) { const a = f * u.n + i, b = Math.min(u.kare - 1, f + 1) * u.n + i; A.set(u.lo[0] + p[a * 3] * k[0], u.lo[1] + p[a * 3 + 1] * k[1], u.lo[2] + p[a * 3 + 2] * k[2]); Qa.set(q[a * 4], q[a * 4 + 1], q[a * 4 + 2], q[a * 4 + 3]); if (w) { C.set(u.lo[0] + p[b * 3] * k[0], u.lo[1] + p[b * 3 + 1] * k[1], u.lo[2] + p[b * 3 + 2] * k[2]); A.lerp(C, w); Qa.slerp(Qb.set(q[b * 4], q[b * 4 + 1], q[b * 4 + 2], q[b * 4 + 3]), w); } return m.compose(A, Qa.normalize(), BIR); }
  /** durmuş enkaz: kurşun ve ayak için kutular, yürümeyi kesen iri parçalar */
  enkaz(y, ry) {
    const l = y.kutu.filter(b => b[4] - b[1] > .06), P = []; for (const [x0, y0, z0, x1, y1, z1] of l) { const q = new THREE.BoxGeometry(x1 - x0, y1 - y0, z1 - z0).translate((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2).toNonIndexed(); P.push(...q.attributes.position.array); } const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new F32(P, 3)); this.kendi.push(geo); this.kati(y.g, geo, 'rock');
    for (const [x0, y0, z0, x1, y1, z1] of l) if (y1 > .62 && y0 < 1.5) { A.set((x0 + x1) / 2, 0, (z0 + z1) / 2).applyMatrix4(y.g.matrixWorld); this.engel(A, (x1 - x0) / 2 * .86, (z1 - z0) / 2 * .86, ry, y0, y1); }
  }

  /* ---------- ateş, duman, su, ışık ---------- */
  /** yanan yer. ust: bağlı olduğu nesne, p: (nesneye göre) yeri, k: boy, r: yayıldığı yarıçap */
  ates(p, o = {}) { const a = { p: p.clone(), k: 1, r: .5, hiz: 1, duman: 1, w: 0, on: true, ...o }; this.ates_.push(a); return a; }
  /** sabit parlayan nokta (lamba, işaret); renk doğrusal */
  lamba(p, o = {}) { const l = { p, renk: new THREE.Color(o.c ?? 0xff3018), boy: o.boy ?? .6, on: true, ...o }; this.lambalar.push(l); return l; }
  /** yükselen su: x0..x1, z0..z1 (binanın yerel ekseni) */
  su(x0, x1, z0, z1, y, o = {}) {
    const g = new THREE.PlaneGeometry(x1 - x0, z1 - z0, 1, 1).rotateX(-Math.PI / 2), U = g.attributes.uv; for (let i = 0; i < U.count; i++) U.setXY(i, U.getX(i) * (x1 - x0) / 3.2, U.getY(i) * (z1 - z0) / 3.2); const nm = tex.dalga_normal ?? null; // denizin dokusu: kaydırması yalnızca burada kullanılır
    const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: o.renk ?? 0x0c1a1c, roughness: .16, metalness: 0, transparent: true, opacity: .86, normalMap: nm, normalScale: new THREE.Vector2(o.dalga ?? .22, o.dalga ?? .22), envMapIntensity: o.yansi ?? .16 })); m.renderOrder = 1; this.g.add(m); const p = this.B ? this.ic((x0 + x1) / 2, y, (z0 + z1) / 2) : A.set((x0 + x1) / 2, y, (z0 + z1) / 2); this.koy(m, p, this.B?.a ?? 0); m.visible = false; this.kendi.push(g, m.material);
    const s = { m, nm, y: p.y, taban: p.y, alan: [x0, x1, z0, z1] }; this.sular.push(s); s.git = v => { s.y = v; m.position.y = v; m.visible = v > s.taban + .01; m.updateMatrixWorld(true); }; return s;
  }
  /** (x, z)'de y yüksekliğindeki ayağın üstündeki su derinliği */
  derin(x, z, y) { let d = 0; for (const s of this.sular) { if (!s.m.visible) continue; if (s.kap) { if (s.kap(x, z)) d = Math.max(d, s.y - y); continue; } const q = this.B ? this.B.local(x, z, {}) : { x, z }, a = s.alan; if (q.x > a[0] && q.x < a[1] && q.z > a[2] && q.z < a[3]) d = Math.max(d, s.y - y); } return d; }

  /* ---------- olaylar ---------- */
  /** @returns olay zaten başladıysa false */
  baslat(ad) { const o = this.olay[ad]; if (!o || o.t != null) return false; this.basladi = true; o.t = 0; o.n = 0; o.bas?.(); this.akan.push(o); return true; }
  /** olayı oynatmadan son hâline getirir */
  hemen(ad) { const o = this.olay[ad]; if (!o || o.bitti) return; o.t = o.sure; o.bitti = true; this.akan = this.akan.filter(q => q != o); this.basladi = true; o.bas?.(true); o.kare?.(o.sure, 0); o.son?.(true); this.g.updateMatrixWorld(true); }
  bitti(ad) { return !!this.olay[ad]?.bitti; }
  /** oyun sürerken */
  tick(dt) {
    this.her?.(dt); for (const o of this.akan) { o.t += dt; while (o.an && o.n < o.an.length && o.an[o.n][0] <= o.t) o.an[o.n++][1](o.t); o.kare?.(Math.min(o.t, o.sure), dt); if (o.t >= o.sure) { o.bitti = true; o.son?.(false); shadowDirty(); } } if (this.akan.some(o => o.bitti)) this.akan = this.akan.filter(o => !o.bitti);
  }
  /** görüntü: ateş, hale, su dalgası (duraklatınca durur) */
  update(dt) {
    if (!dt) return; this.t += dt; const H = this.hale.geometry.attributes, c = camera.position; let n = 0; const nokta = (p, r, gg, b, s) => { if (n >= HALE) return; H.position.setXYZ(n, p.x, p.y, p.z); H.color.setXYZ(n, r, gg, b); H.sz.setX(n++, s); };
    for (const a of this.ates_) {
      if (!a.on) continue; A.copy(a.p); if (a.ust) A.applyMatrix4(a.ust.matrixWorld); if (a.min != null && A.y < a.min) continue; const d = A.distanceTo(c); if (d > 190) continue; const f = .72 + .18 * Math.sin(this.t * 11 + a.p.x * 7) + .14 * Math.sin(this.t * 23.7 + a.p.z * 5); nokta(C.copy(A).setY(A.y + a.k * .7), 1.5 * f, .55 * f, .14 * f, (a.k * 3.4 + a.r * 1.3) * f);
      a.w += dt * a.hiz * (d > 90 ? 7 : 13); const x = A.x, y = A.y, z = A.z; while (a.w > 1) { a.w--; const t = rand(0, 6.283), r = a.r * Math.sqrt(Math.random()); C.set(x + Math.cos(t) * r, y + rand(0, .25), z + Math.sin(t) * r); particle(C, { color: Math.random() < .3 ? 0xffb040 : 0xff6a18, hdr: 3.6, size: .5 * a.k * rand(.7, 1.3), grow: .5 * a.k, life: rand(.45, .8), a: .62, vy: rand(1.4, 2.6) * Math.sqrt(a.k), vx: rand(-.3, .3), vz: rand(-.3, .3), drag: .6 }); if (a.duman && Math.random() < .3 * a.duman) { C.y += a.k * 1.1; particle(C, { color: 0x1c1917, size: .9 * a.k, grow: 1.3 * a.k, life: rand(2.4, 4.2), a: .34, vy: rand(1.5, 2.6), vx: .5, vz: rand(-.2, .3), drag: .25 }); } if (Math.random() < .12) particle(C, { color: 0xffa040, hdr: 3, size: .035, life: rand(.8, 1.6), kind: 2, vy: rand(2, 4), vx: rand(-.8, .8), vz: rand(-.8, .8), g: -.6 }); }
    }
    for (const l of this.lambalar) if (l.on) { const f = l.yan ? (Math.sin(this.t * l.yan) > 0 ? 1 : .12) : 1; nokta(l.ust ? A.copy(l.p).applyMatrix4(l.ust.matrixWorld) : l.p, l.renk.r * f, l.renk.g * f, l.renk.b * f, l.boy); }
    for (let i = n; i < (this.haleN ?? 0); i++) H.sz.setX(i, 0); this.haleN = n; H.position.needsUpdate = H.color.needsUpdate = H.sz.needsUpdate = true;
    for (const s of this.sular) if (s.nm) s.nm.offset.set(this.t * .05, this.t * .034);
  }
}
/** değiştirilebilir kopya: sıkıştırılmış köşeler açılır, kemik sıraları korunur */
function klon(g) { const n = floats(g).clone(); for (const k of ['skinIndex', 'skinWeight', 'aL', 'aD']) if (g.attributes[k]) n.setAttribute(k, g.attributes[k]); return n; }
