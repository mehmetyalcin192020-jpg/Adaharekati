/* Hikâye mekânlarının yapı takımı: siperler, binalar, çitler, raylar, tüneller. Hepsi (s, l) koordinatlarında çalışır */
import * as THREE from 'three';
import { boxG, join, mtx, dress, DS, lerp, sm, fbm, noise, plantKinds, shadeG, gained, TILE, hash } from './world.js';
import { models } from './assets.js';
import { LOW } from './scene.js';
import { rockKinds } from './island.js';

const V2 = THREE.Vector2, PI = Math.PI;
const scaleUV = (g, k) => { const u = g.attributes.uv; for (let i = 0; i < u.count; i++) u.setXY(i, u.getX(i) * k, u.getY(i) * k); return g; };
const post = (r, h, n = 7) => new THREE.CylinderGeometry(r * .85, r, h, n).translate(0, h / 2, 0);

export function makeKit(W) {
  const { rr, pick, rnd } = W, P = (k, s, l, o) => W.put(k, s, l, o), T = (n, o) => W.mat(n, o), im = (n, o = {}) => { const m0 = dress(new THREE.MeshStandardMaterial({ map: T(n).map, normalMap: T(n).normalMap, roughness: T(n).roughness, metalness: T(n).metalness, vertexColors: true, ...o }), true); gained(m0.color, n); return m0; };
  const has = n => W.L.models.includes(n);
  /* Blender parçaları (parca.gltf.json): görünüş oradan, engel ve vuruş yüzeyi buradaki yalın biçimden gelir */
  const mats = new Map(), tas = W.L.stoneC, pmat = (n, own) => { if (n == 'buz') return own; if (!mats.has(n)) { const m = im(n, n == 'duz' ? { metalness: .25, roughness: .6 } : n == 'tas' && tas ? { color: tas } : {}); m.color.multiplyScalar(1.275); mats.set(n, m); } return mats.get(n); };
  const parca = (n, sw = {}, own) => { const o = models.parca?.getObjectByName(n), a = []; o?.traverse(q => { if (q.isMesh) { const k = q.material.name; a.push({ geo: olcek(q.geometry, TILE[k] ?? 1), mat: pmat(sw[k] ?? k, own) }); } }); return a; };
  const ALIAS = [[/^ampul$/, 'ampul'], [/^ampul/, 'isik'], [/^pisti/, 'pisti'], [/^moloz_/, 'moloz']];
  const kind = (n, f) => W.kind(n, () => {
    const r = f(), a = ALIAS.find(q => q[0].test(n))?.[1] ?? n, q = parca(a, a == 'moloz' ? { tugla: n.slice(6) } : a == 'travers' && r.beton ? { tahta: 'beton' } : {}, r.parts[0].mat); if (!q.length) return r;
    const box = r.box ?? r.parts.reduce((b, p) => (p.geo.computeBoundingBox(), b.union(p.geo.boundingBox)), new THREE.Box3()), kal = r.parts.filter(p => p.mat.isMeshBasicMaterial || p.mat.alphaMap); // parlayan yüzeyler ve tel örgü kalır
    for (const p of kal) if (!p.geo.index) p.geo.setIndex([...Array(p.geo.attributes.position.count).keys()]); return { ...r, box, hit: r.hit ?? r.parts.map(p => ({ geo: p.geo })), parts: [...q, ...kal], uzak: models.parca.getObjectByName(a + '_u') && parca(a + '_u') };
  });
  /** yalnızca görünüş taşıyan parça */
  const koy = (n, m, s, o = {}) => { W.kind(n, () => ({ parts: parca(n), far: 130, blob: false, surf: 'metal', ...o.kind })); W.place(n, m, s, o); }, S3 = (x, y, z) => new THREE.Matrix4().makeScale(x, y, z);
  plantKinds(W); rockKinds(W, dress);
  /* paketteki modellerin huyları */
  const D = { torba: { far: 170, shrink: .96 }, bariyer: { far: 170 }, bariyer2: { far: 170 }, lastik: { far: 60 }, bidon: { far: 45, col: false }, cop: { far: 60, col: .3 }, sandik3: { far: 70 }, pano: { far: 90, metal: .3 }, kaktus: { far: 200, col: .35 }, cam1: { far: 230, col: .35, blob: false }, cam2: { far: 230, col: .35, blob: false }, olu_cam: { far: 230, col: .3, blob: false, cut: .4 }, lamba: { far: 160, col: .2, blob: false }, makara: { far: 120 }, su_kulesi: { far: 260, col: false }, silo: { far: 260, col: 3.1 }, vinc: { far: 400, col: false }, kule: { far: 260, col: false }, ucak2: { far: 260, col: false }, ucak1: { far: 220, col: 1.6 }, hangar: { far: 300, col: false }, cikarma: { far: 300, col: false }, yikik1: { far: 260, shrink: .85 }, yikik3: { far: 220, shrink: .85 }, tapinak1: { far: 240, shrink: .8 }, tapinak2: { far: 240, shrink: .8 }, konteyner2: { far: 200, col: false, blob: false }, cadir: { far: 160, shrink: .6 }, kayalik1: { far: 260, surf: 'rock', col: false, blob: false }, kayalik2: { far: 260, surf: 'rock', col: false, blob: false }, kayalik3: { far: 300, surf: 'rock', col: false, blob: false }, kayalik4: { far: 300, surf: 'rock', col: false, blob: false }, kumtasi: { far: 200, surf: 'rock' }, heykel: { far: 200, surf: 'rock' } };
  for (const n of W.L.models) if (D[n]) W.model(n, { surf: /torba|kum/.test(n) ? 'sand' : /tank|kamyon|araba|otobus|vagon1|konteyner|metro|vinc|forklift|silo|ucak|hangar|lokomotif|su_|cikarma|lamba|pano|bidon/.test(n) ? 'metal' : 'wood', ...D[n] }); else W.model(n, { far: 220, surf: /yikik|siginak/.test(n) ? 'rock' : /tank|kamyon|araba|otobus|vagon|metro|forklift|lokomotif/.test(n) ? 'metal' : 'wood' });

  // Telefonda iki parçadan biri çizilmez; yine de konup geri alınır ki rastgele sıra ve yerleşim her cihazda aynı kalsın
  let az = 0; const putAz = (k, s, l, o) => { const I = W.kinds.get(k)?.items, n = I?.length; P(k, s, l, o); if (LOW && I && I.length > n && az++ & 1) I.pop(); };
  const kasa = () => { W.kind('kasa', () => ({ parts: parca('kasa'), far: 130, blob: false })); return 'kasa'; };
  const K = {
    koy,
    T: THREE, pipe: (...a) => W.pipe(...a),
    /* ---------- alçak siperler ---------- */
    /** kum torbası sırası, uzunluğu n torba duvarı */
    torba(s, l, ry = 0, n = 1, o = {}) { const L = 2.56; for (let i = 0; i < n; i++) { const d = (i - (n - 1) / 2) * L; P('torba', s - Math.sin(-ry) * d * -1, l + Math.cos(ry) * d, { ry: ry + rr(-.03, .03) + (rnd() < .5 ? PI : 0), y: -.04, sc: [1, rr(.94, 1.06), 1], ...o }); } },
    /** U biçiminde torba yuvası; açık ağzı geriye (oyuncunun geldiği yöne) bakar */
    yuva(s, l, ry = 0, o = {}) { const c = Math.cos(ry), n = Math.sin(ry), at = (x, z, r) => P('torba', s + z * c + x * n, l + x * c - z * n, { ry: ry + r, y: -.04, ...o }); at(-1.28, .1, 0); at(1.28, .1, PI); at(-2.35, -1.45, PI / 2); at(2.35, -1.45, PI / 2); },
    sandik(s, l, ry = rr(0, 6)) {
      const q = rnd(), at = (n, x, y, z, r, sc) => { const c = Math.cos(ry), k = Math.sin(ry); P(n, s - (-x * k + z * c), l + x * c + z * k, { ry: ry + r, y, sc, solid: true }); };
      if (q < .4) { at('sandik1', -.05, 0, .4, PI / 2, 1.42); at('sandik1', .06, 0, -.38, PI / 2, 1.42); at('sandik1', 0, .64, 0, PI / 2 + rr(-.4, .4), 1.42); } else if (q < .75) { at('sandik2', 0, 0, .3, 0, 1.75); at('sandik2', .05, 0, -.52, .1, 1.75); at('sandik2', -.05, .54, -.1, -.25, 1.75); } else { at('sandik1', 0, 0, 0, 0, 1.9); at('sandik2', 1.1, 0, .1, 1.4, 1.5); }
    },
    varil(s, l, n = 3) { const a = rr(0, 6); for (let i = 0; i < n; i++) P('varil', s + (n > 1 ? Math.sin(a + i * 6.28 / n) * .42 : 0), l + (n > 1 ? Math.cos(a + i * 6.28 / n) * .42 : 0), { ry: rr(0, 6), sc: 1.08 }); },
    beton(s, l, ry = 0, n = 1) { const m = has('bariyer') ? 'bariyer' : 'bariyer2'; for (let i = 0; i < n; i++) { const d = (i - (n - 1) / 2) * 1.6; P(m, s + Math.sin(ry) * d, l + Math.cos(ry) * d, { ry: ry + rr(-.05, .05) }); } },
    /** tanksavar demir haçı */
    kirpi(s, l, sc = 1) {
      kind('kirpi', () => { const I = () => join([[boxG(.2, 2.3, .03), mtx(0, 0, .09)], [boxG(.2, 2.3, .03), mtx(0, 0, -.09)], [boxG(.03, 2.3, .18), mtx(0, 0, 0)]]), g = join([[I(), mtx(0, .78, 0, 0, 1, .9, 0)], [I(), mtx(0, .78, 0, 2.09, 1, .9, 0)], [I(), mtx(0, .78, 0, 4.19, 1, .9, 0)]]); return { parts: [{ geo: scaleUV(g, .4), mat: im('pas', { color: 0x86705f }) }], far: 150, surf: 'metal', col: .7 }; }); P('kirpi', s, l, { ry: rr(0, 6), sc, y: -.08 });
    },
    /** dikenli tel bobini, 3 m */
    tel(s, l, ry = 0, n = 1) {
      kind('tel', () => {
        const p = [], N = 9 * 14; for (let i = 0; i <= N; i++) { const a = i / 14 * 6.283, r = .42 + .05 * Math.sin(i * 1.7); p.push(new THREE.Vector3(-1.6 + i / N * 3.2, .44 + Math.sin(a) * r, Math.cos(a) * r)); } const c = new THREE.CatmullRomCurve3(p), g = new THREE.TubeGeometry(c, N, .011, 3), b = []; for (let i = 0; i < N; i += 2) b.push([new THREE.TetrahedronGeometry(.045), mtx(p[i].x, p[i].y, p[i].z, i)]);
        const x = [[g], ...b, ...[-1.5, 0, 1.5].map(x => [post(.03, 1.05), mtx(x, 0, 0)])]; return { parts: [{ geo: join(x), mat: dress(new THREE.MeshStandardMaterial({ color: 0x5c5349, metalness: .6, roughness: .6, vertexColors: true }), true) }], far: 75, surf: 'metal', blob: false, box: new THREE.Box3(new THREE.Vector3(-1.6, 0, -.35), new THREE.Vector3(1.6, .9, .35)), hit: [] };
      }); for (let i = 0; i < n; i++) { const d = (i - (n - 1) / 2) * 3; P('tel', s + Math.sin(ry) * d, l + Math.cos(ry) * d, { ry, sc: [1, rr(.9, 1.1), 1] }); }
    },
    /** tomruk yığını */
    tomruk(s, l, ry = 0, n = 3) { kind('tomruk', () => ({ parts: [{ geo: shadeG(scaleUV(new THREE.CylinderGeometry(.21, .23, 3.6, 9).rotateZ(PI / 2), 1.4), x => Math.abs(x) > 1.78 ? 1.35 : 1), mat: im('tahta') }], far: 130, col: 'box' })); for (let j = 0; j < n; j++) for (let i = 0; i < n - j; i++) { const d = (i - (n - j - 1) / 2) * .44; P('tomruk', s + Math.cos(ry) * d, l - Math.sin(ry) * d, { ry: ry + rr(-.03, .03), y: .2 + j * .38 }); } },
    /** kırık duvar parçası */
    kirik(s, l, ry = 0, len = 3.4, h = 1.7, m = 'tugla') { W.wall(m, s, l, ry, len, h, { ruin: .75, t: .34, step: .28 }); K.moloz(s, l, 1.3, 5); W.blob(s, l, len / 2 + .5, .8, W.path.at(s, l).a + ry, .8); },
    /** tuğla ve beton moloz */
    moloz(s, l, r, n = 14, m = 'tugla') {
      kind('moloz_' + m, () => { const a = []; for (let i = 0; i < 7; i++) a.push([boxG(rr(.14, .34), rr(.08, .16), rr(.1, .22)), mtx(rr(-.4, .4), rr(.02, .16), rr(-.4, .4), rr(0, 6), 1, rr(-.6, .6), rr(-.6, .6))]); return { parts: [{ geo: join(a), mat: im(m) }], far: 55, cast: false, col: false, solid: false, blob: false }; });
      for (let i = 0; i < n; i++) { const a = rr(0, 6.28), d = Math.sqrt(rnd()) * r; putAz('moloz_' + m, s + Math.sin(a) * d, l + Math.cos(a) * d, { ry: rr(0, 6), sc: rr(.6, 1.5) }); }
    },
    /** moloz tepesi: iri parçalar, üstüne çıkılabilir */
    yigin(s, l, r = 2, h = 1, m = 'tugla') { const g = new THREE.SphereGeometry(1, 14, 7, 0, PI * 2, 0, PI / 2), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), k = 1 + (fbm(x * 3 + s, z * 3 + l) - .5) * .7; p.setXYZ(i, x * k * r, p.getY(i) ** 1.4 * k * h - .04, z * k * r); } g.computeVertexNormals(); const u = g.attributes.uv; for (let i = 0; i < u.count; i++) u.setXY(i, p.getX(i) * 1.4, p.getZ(i) * 1.4); W.add(m, g, W.frame(s, l), s, { shade: .7 }); if (h > 1) W.col.push({ ...W.path.at(s, l, {}), r: r * .55, tall: h * .8, s }); K.moloz(s, l, r * 1.15, 12 * r, m); },
    /** kütük, taş, ağaç kökü gibi doğal siper */
    kutuk(s, l, ry = rr(0, 6), sc = 1) { P(has('kutuk2') ? 'kutuk2' : 'kutuk1', s, l, { ry, sc, y: -.05 }); },
    kaya(s, l, r = 1.4, o = {}) { P(pick(['kaya1', 'kaya2']), s, l, { ry: rr(0, 6), sc: [r, r * rr(.85, 1.25), r * rr(.85, 1.05)], y: -.27 * r, col: .9, tint: W.L.rockC, ...o }); },

    /* ---------- yüksek siperler ---------- */
    konteyner(s, l, ry = 0, o = {}) {
      const { n = 1, tint, len = 6 } = o; const ren = tint ?? pick([0xb9472f, 0x3f6ea0, 0x4d7a55, 0xb98a32, 0x8a8f94, 0x7d3f36]);
      kind('kont', () => { const a = [], w = 1.22, H = 2.6, rib = (L, h) => { const n = Math.round(L / .28), p = [], uv = [], ix = []; for (let i = 0; i <= n * 4; i++) { const u = i / 4, k = u % 1, z = k < .25 || k >= .75 ? 0 : -.045, x = (Math.floor(u) + [.0, .25, .45, .8][i % 4]) * L / n - L / 2; for (const y of [0, h]) { p.push(Math.min(L / 2, x), y, z); uv.push(x, y); } if (i) { const c = i * 2; ix.push(c - 2, c, c - 1, c - 1, c, c + 1); } } let g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(ix); g = g.toNonIndexed(); g.computeVertexNormals(); return g; };
        for (const r of [0, PI]) a.push([rib(5.8, 2.3), mtx(Math.cos(r) * 1.19, .15, 0, PI / 2 + r)]); a.push([rib(2.3, 2.3), mtx(0, .15, 2.98, 0)], [boxG(2.4, 2.4, .05), mtx(0, 1.3, -2.96)], [boxG(2.4, .06, 5.96), mtx(0, 2.55, 0)], [boxG(2.4, .08, 5.96), mtx(0, .1, 0), .5]);
        for (const x of [-w, w]) { for (const z of [-2.98, 2.98]) a.push([boxG(.13, H, .13), mtx(x * .98, H / 2, z), .9]); for (const y of [.09, H - .07]) a.push([boxG(.1, .16, 5.9), mtx(x * .985, y, 0), .92]); } for (const z of [-2.98, 2.98]) for (const y of [.09, H - .07]) a.push([boxG(2.4, .16, .1), mtx(0, y, z), .92]); for (const x of [-.75, -.3, .3, .75]) a.push([post(.022, 2.3, 5), mtx(x, .15, -3.02), 1.2]);
        return { lod: false, parts: [{ geo: join(a), mat: im('oluklu', { side: DS }) }], far: 260, surf: 'metal', shrink: 1, box: new THREE.Box3(new THREE.Vector3(-1.25, 0, -3.03), new THREE.Vector3(1.25, 2.6, 3.03)), hit: [{ geo: new THREE.BoxGeometry(2.5, 2.6, 6.06).translate(0, 1.3, 0) }] };
      }); for (let i = 0; i < n; i++) P('kont', s, l + (i ? rr(-.12, .12) : 0), { ry: ry + (i ? rr(-.05, .05) : 0), y: i * 2.6, sc: [1, 1, len / 6.06], tint: i ? pick([0xb9472f, 0x3f6ea0, 0x4d7a55, 0xb98a32, 0x8a8f94]) : ren, blobK: 1 });
    },
    /* ---------- çit, direk, lamba ---------- */
    cit(s0, s1, l, o = {}) {
      kind('cit', () => { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'); x.strokeStyle = '#fff'; x.lineWidth = 5; x.beginPath(); for (const d of [-64, 0, 64]) { x.moveTo(d, 0); x.lineTo(d + 64, 64); x.moveTo(d + 64, 0); x.lineTo(d, 64); } x.stroke(); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4;
        const g = new THREE.PlaneGeometry(3, 2.3).translate(0, 1.2, 0), u = g.attributes.uv; for (let i = 0; i < 4; i++) u.setXY(i, u.getX(i) * 18, u.getY(i) * 14); const f = join([[g]]), m = dress(new THREE.MeshStandardMaterial({ alphaMap: t, transparent: false, alphaTest: .32, side: DS, color: 0x9aa09f, metalness: .5, roughness: .5, vertexColors: true }), true), fr = join([[post(.04, 2.75), mtx(-1.5, 0, 0)], [new THREE.CylinderGeometry(.025, .025, 3, 6).rotateZ(PI / 2), mtx(0, 2.36, 0)], [new THREE.CylinderGeometry(.02, .02, 3, 5).rotateZ(PI / 2), mtx(0, .08, 0)], ...[2.5, 2.62, 2.74].map(y => [new THREE.CylinderGeometry(.008, .008, 3, 3).rotateZ(PI / 2), mtx(0, y, 0)])]);
        return { parts: [{ geo: fr, mat: dress(new THREE.MeshStandardMaterial({ color: 0x7c8483, metalness: .55, roughness: .5, vertexColors: true }), true) }, { geo: f, mat: m }], far: 130, surf: 'metal', blob: false, hit: [], box: new THREE.Box3(new THREE.Vector3(-1.5, 0, -.08), new THREE.Vector3(1.5, 2.7, .08)) }; });
      const f = typeof l == 'function' ? l : () => l; for (let s = s0 + 1.5; s < s1; s += 2.98) { const d = Math.atan2(f(s + 1.4) - f(s - 1.4), 2.8); if (o.gap && rnd() < o.gap) continue; P('cit', s, f(s), { ry: PI / 2 - d, rx: o.lean ? rr(-o.lean, o.lean) : 0 }); }
    },
    /** çit gibi ama ahşap kazık ve yatay tahta */
    ahsapCit(s0, s1, l) { kind('acit', () => ({ parts: [{ geo: scaleUV(join([[boxG(.13, 1.35, .13), mtx(-1.4, .62, 0)], [boxG(2.9, .15, .05), mtx(0, .5, .08)], [boxG(2.9, .15, .05), mtx(0, .98, .08, 0, 1, 0, .03)]]), .5), mat: im('tahta') }], far: 90, blob: false })); const f = typeof l == 'function' ? l : () => l; for (let s = s0 + 1.4; s < s1; s += 2.85) if (rnd() > .14) P('acit', s, f(s), { ry: PI / 2 + Math.atan2(f(s - 1.4) - f(s + 1.4), 2.8), rz: rr(-.04, .04) }); },
    /** tel direkleri ve sarkan hatlar */
    elektrik(s0, s1, l, d = 34) { kind('direk', () => ({ parts: [{ geo: scaleUV(join([[post(.15, 8.4)], [boxG(2.2, .14, .12), mtx(0, 7.7, 0)], ...[-1, -.4, .4, 1].map(x => [post(.05, .2, 6), mtx(x, 7.77, 0), 2])]), .5), mat: im('tahta') }], far: 230, col: .2, blob: false })); const f = typeof l == 'function' ? l : () => l; let q = null; for (let s = s0; s < s1; s += d) { P('direk', s, f(s), { rz: rr(-.05, .05), rx: rr(-.03, .03) }); if (q != null) for (const x of [-1, 1]) K.kablo(W.pos(q, f(q) + x, 7.95), W.pos(s, f(s) + x, 7.95), (q + s) / 2, 1.1); q = s; } },
    kablo(a, b, s, sag = .8, r = .018) { const n = 9, p = []; for (let i = 0; i <= n; i++) { const t = i / n, v = a.clone().lerp(b, t); v.y -= sag * 4 * t * (1 - t); p.push(v); } W.add(cable(), new THREE.TubeGeometry(new THREE.CatmullRomCurve3(p), n * 2, r, 4), null, s, { solid: false, uv: false, cast: false, shade: 1 }); },
    /** sokak lambası; on: ışık veriyor mu */
    lamba(s, l, sg = 1, on = true, o = {}) { P('lamba', s, l, { ry: sg > 0 ? PI / 2 : -PI / 2, tint: o.tint }); if (on) W.lamp(s, l - sg * .1, 4.35, { r: 15, k: 11, glow: 1.6, ...o }); },
    /** direk üstünde projektör */
    projektor(s, l, sg = 1, o = {}) { kind('proj', () => ({ parts: [{ geo: join([[post(.11, 7.6)], [boxG(1.5, .1, .1), mtx(0, 7.5, 0)], ...[-.55, 0, .55].map(x => [boxG(.42, .34, .16), mtx(x, 7.45, .12, 0, 1, .55, 0), .8])]), mat: dress(new THREE.MeshStandardMaterial({ color: 0x6d7370, metalness: .5, roughness: .55, vertexColors: true }), true) }, { geo: join([-.55, 0, .55].map(x => [new THREE.PlaneGeometry(.36, .28), mtx(x, 7.41, .215, 0, 1, .55, 0)])), mat: glow(o.c ?? 0xeef4ff, 7) }], far: 260, col: .2, surf: 'metal', blob: false })); P('proj', s, l, { ry: -sg * PI / 2, shade: 1 }); W.lamp(s, l - sg * .6, 7.2, { c: 0xdfe8ff, r: 26, k: 26, glow: 3.4, ...o }); },
    /* ---------- demiryolu ---------- */
    ray(s0, s1, l = 0, o = {}) {
      for (const g of [-.72, .72]) W.sweep('pas', [[l + g - .035, .1], [l + g - .035, .26], [l + g + .035, .26], [l + g + .035, .1]], s0, s1, { hard: true, col: false, mat: { tint: 0xb0a498, metalness: .45, roughness: .4 }, step: 4, solid: false, ...o });
      kind('travers', () => ({ parts: [{ geo: scaleUV(join([[boxG(2.5, .16, .26).translate(0, .06, 0)]]), .45), mat: im(o.wood === false ? 'beton' : 'tahta') }], beton: o.wood === false, far: 95, cast: false, col: false, solid: false, blob: false })); const L = typeof l == 'function' ? l : () => l; for (let s = s0; s < s1; s += .78) P('travers', s, L(s), { ry: rr(-.02, .02) });
    },
    /* ---------- binalar ---------- */
    /** pencereli kat duvarı için boşluklar */
    pencere(len, fl, fh, o = {}) { const { w = 1.1, h0 = .95, h1 = 2.35, gap = 2.6, door } = o, n = Math.max(1, Math.floor(len / gap)), a = []; for (let f = 0; f < fl; f++) for (let i = 0; i < n; i++) { const x = (i - (n - 1) / 2) * len / n; if (!f && door != null && Math.abs(x - door) < 1.3) continue; a.push([x, w, f * fh + h0, f * fh + h1]); } if (door != null) a.push([door, o.dw ?? 1.5, 0, o.dh ?? 2.3]); return a; },
    /** Dörtgen bina kabuğu: eni (l) w, boyu (s) d. ruin kırıklık; roof: 'duz' | 'cati' | null; kapı: 'on','arka','sol','sag' kenarlarından geçiş */
    bina(s, l, w, d, fl = 2, o = {}) { const cephe = [];
      const { m = 'siva', fh = 3.1, ruin = 0, roof = 'duz', kapi = {}, tint, t = .34, win = {}, rm = 'kiremit' } = o, H = fl * fh + .35, op = (len, k) => K.pencere(len, fl, fh, { ...win, door: kapi[k] }), Y = Math.min(W.h(s, l - w / 2), W.h(s, l + w / 2)) - .04, q = { ruin, t, tint, mat: o.mat, abs: Y };
      if (W.hits(s, l, w, d)) return; const kapak = (M, x, S) => { cephe.push(M); if (x == null) return; const c = pick([0xd8a888, 0xa8c0b4, 0xd8c0a0]); W.add('tahta', boxG((win.dw ?? 1.5) + .1, 2.32, .09).translate(x, 1.16, 0), M, S, { as: '-', surf: 'wood' }); if (M) koy('kapi', M.clone().multiply(mtx(x, 0, -t / 2 + .1, PI, [(win.dw ?? 1.5) / 1.5, 1, 1])), S, { tint: c, kind: { far: 110, cast: false } }); }; // girilmeyen binanın kapısı kapalı
      kapak(W.wall(m, s - d / 2, l, 0, w, H, { ...q, open: op(w, 'on') }), null); kapak(W.wall(m, s + d / 2, l, PI, w, H, { ...q, open: op(w, 'arka') }), null); kapak(W.wall(m, s, l - w / 2, PI / 2, d, H, { ...q, open: op(d, 'sol') }), kapi.sol, s); kapak(W.wall(m, s, l + w / 2, -PI / 2, d, H, { ...q, open: op(d, 'sag') }), kapi.sag, s);
      if (ruin < .55) for (let f = 1; f < fl + (roof == 'duz' ? 1 : 0); f++) { const cut = ruin ? rr(.35, .8) : 1; W.box('beton', s + d * (1 - cut) / 2, l, [w - .1, .22, d * cut - .1], { abs: Y + f * fh - .1, col: false, tint: 0xb8b0a4 }); }
      W.box('beton', s, l, [w - .2, .06, d - .2], { abs: Y - .02, col: false, tint: 0xa89f90 });
      if (roof == 'cati') K.cati(s, l, w + .7, d + .7, Y + H, w * .32, rm); if (roof == 'duz' && !ruin) for (const [a, b, x, z] of [[0, d / 2, w + .5, .24], [0, -d / 2, w + .5, .24], [w / 2, 0, .24, d + .5], [-w / 2, 0, .24, d + .5]]) W.box('beton', s + b, l + a, [x, .45, z], { abs: Y + H - .1, col: false, tint: 0xc9c2b4 });
      if (!ruin) { // pencere doğraması ve baca
        const v = hash(Math.round(s), Math.round(l)), pk = v < .55 ? 'penk' : 'pen', c = [0xffffff, 0xd8e4dc, 0xe8d8c0, 0xc8d4dc][v * 40 & 3];
        for (const M of cephe) for (const [x, W0, y0, y1] of M?.holes ?? []) if (y0 > .1) koy(pk, M.clone().multiply(mtx(x, y0, -t / 2 + .08, PI, [W0 / 1.1, (y1 - y0) / 1.4, 1])), s, { tint: c, kind: { far: 150, cast: false } });
        if (fl > 1 || roof == 'cati') koy('baca', W.frame(s + d * .22, l + w * .16, { abs: Y + H + (roof == 'cati' ? w * .32 * .66 : 0) }), s, { kind: { far: 170 } });
      }
      if (ruin) K.moloz(s, l, Math.max(w, d) * .55, w * d * .22, m == 'siva' ? 'tugla' : m);
    },
    /** beşik çatı: mahya s yönünde */
    cati(s, l, w, d, y, h, m = 'kiremit') { const g = new THREE.BufferGeometry(), a = w / 2, b = d / 2, L = Math.hypot(a, h), p = [-a, 0, b, 0, h, b, 0, h, -b, -a, 0, -b, a, 0, -b, 0, h, -b, 0, h, b, a, 0, b], u = [0, 0, 0, L, d, L, d, 0, 0, 0, 0, L, d, L, d, 0]; g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(u, 2)); g.setIndex([0, 1, 2, 0, 2, 3, 4, 5, 6, 4, 6, 7].reverse()); g.computeVertexNormals(); const N = g.attributes.normal; if (N.getY(0) < 0) { g.setIndex([0, 1, 2, 0, 2, 3, 4, 5, 6, 4, 6, 7]); g.computeVertexNormals(); } W.add(W.mat(m, { side: DS }), g, W.frame(s, l, { abs: y }), s, { surf: 'rock' }); const tri = new THREE.Shape([new V2(-a + .3, 0), new V2(a - .3, 0), new V2(0, h - .15)]); for (const z of [b - .5, -b + .5]) W.add('siva', new THREE.ExtrudeGeometry(tri, { depth: .2, bevelEnabled: false }), W.frame(s, l, { abs: y }).multiply(mtx(0, 0, z - .1)), s, {}); },
    /** betonarme sığınak: içinden geçilir, önünde ve arkasında kapı, yanlarda mazgal */
    siginak(s, l, w = 7, d = 7, o = {}) { W.hold(s - d / 2 - 2.4, s + d / 2 + 2.4, l - w / 2 + .6, l + w / 2 - .6);
      const H = 2.9, m = o.m ?? 'bduvar', T0 = .55, k = o.kapi ?? 0; W.wall(m, s - d / 2, l, 0, w, H, { t: T0, open: [[-k, 1.7, 0, 2.2]] }); W.wall(m, s + d / 2, l, 0, w, H, { t: T0, open: [[k, 1.7, 0, 2.2]] }); for (const g of [-1, 1]) W.wall(m, s, l + g * w / 2, PI / 2, d, H, { t: T0, open: [[-d / 4, 1.8, 1.15, 1.5], [d / 4, 1.8, 1.15, 1.5]] });
      W.box(m, s, l, [w + 1, .6, d + 1], { y: H - .02, col: false }); W.box('beton', s, l, [w - .4, .06, d - .4], { y: 0, col: false }); if (W.lampy) K.ampul(s, l, 2.75); for (const g of [-1, 1]) W.box(m, s - d / 2 - .1, l + g * w / 2, [.8, H + .3, .9], { col: false, tint: 0xd8d4ca });
    },
    /** çıplak ampul */
    ampul(s, l, y, o = {}) { kind('ampul', () => ({ parts: [{ geo: join([[new THREE.SphereGeometry(.06, 8, 6)]]), mat: glow(o.c ?? 0xffd9a0, 9) }], far: 120, cast: false, col: false, solid: false, blob: false })); P('ampul', s, l, { y, shade: 1 }); W.lamp(s, l, y - .1, { r: 11, k: 8, glow: .9, ...o }); },
    /** ahşap iskele ya da köprü: tabla y yüksekliğinde, iki ucunda rampa */
    kopru(s0, s1, l, w, y, o = {}) { for (const s of [s0, s1]) W.hold(s - 3.5, s + 3.5, l - w / 2, l + w / 2);
      const n = Math.max(1, Math.round((s1 - s0) / 4)), hs = s => o.abs ?? W.h((s0 + s1) / 2, l); const Y0 = o.abs ?? W.base((s0 + s1) / 2) + y; W.decks.push({ s0, s1, l0: l - w / 2, l1: l + w / 2, abs: Y0 + .04 });
      kind('kalas', () => ({ parts: [{ geo: scaleUV(join([-1.7, -1.36, -1.02, -.68, -.34, 0, .34, .68, 1.02, 1.36, 1.7].map(z => [boxG(1, .07, .31), mtx(0, rr(-.012, .012), z, 0, 1, 0, 0), rr(.8, 1.15)])), .5), mat: im('tahta') }], far: 130, col: false, blob: false, hit: [{ geo: new THREE.BoxGeometry(1, .08, 4) }] }));
      for (let i = 0; i < n; i++) { const s = lerp(s0, s1, (i + .5) / n), k = (s1 - s0) / n / 3.75; P('kalas', s, l, { abs: Y0, sc: [w, 1, k] }); for (const g of [-1, 1]) { W.box('tahta', s, l + g * (w / 2 - .15), [.2, .26, (s1 - s0) / n + .1], { abs: Y0 - .3, col: false, solid: false }); if (o.rail !== false) { W.box('tahta', s, l + g * (w / 2 - .06), [.08, .1, (s1 - s0) / n + .05], { abs: Y0 + .95, col: false, solid: false }); W.box('tahta', s, l + g * (w / 2 - .06), [.12, 1.05, .12], { abs: Y0, solid: false, col: false }); const q = W.path.at(s, l + g * (w / 2)); W.block(q.x, q.z, .06, (s1 - s0) / n / 2, q.a, Y0 + 1 - W.h(s, l + g * w / 2), s); } if (o.legs !== false) { const hy = W.h(s, l + g * (w / 2 - .2)); if (Y0 - hy > .5) W.box('tahta', s, l + g * (w / 2 - .2), [.24, Y0 - hy + .4, .24], { abs: hy - .5, col: false, solid: false }); } } }
      for (const [s, g] of [[s0, -1], [s1, 1]]) { const gh = W.h(s + g * 2.4, l), dy = Y0 - gh; if (dy > .06) { const len = Math.max(2.4, dy * 2.6), hy = W.h(s + g * len, l), D = Math.hypot(len, Y0 - hy); W.box('tahta', s + g * len / 2, l, [w, .09, D], { abs: (Y0 + hy) / 2 - .05, rx: g * Math.atan2(Y0 - hy, len) * -1 * -1, col: false }); } }
    },
    /** yükselen basamaklar; h yüksekliğe len metrede çıkar */
    merdiven(s0, len, l, w, h, m = 'beton') { const n = Math.ceil(Math.abs(h) / .24); for (let i = 0; i < n; i++) { const k = h > 0 ? (i + 1) / n : 1 - i / n; W.box(m, s0 + (i + .5) * len / n, l, [w, Math.abs(h) * k, len / n + .01], { col: false }); } },
    /** iki yanı kapalı geçit kapısı (kontrol noktası) */
    bariyerKapi(s, l, w) { for (const g of [-1, 1]) { W.box('bduvar', s, l + g * (w / 2 + .5), [1, 1.15, 1], { blob: true }); } W.box('pas', s, l - w / 2 - .4, [.16, .16, 1.4], { y: 1.1, col: false, as: '-' }); koy('kol', W.frame(s, l - w / 2, { y: 1.15 }).multiply(S3(w / 9, 1, 1)), s, { kind: { far: 170 } }); const m = W.mat('sac', { tint: 0xffffff, map: null, normalMap: null, metalness: .1, roughness: .5 }); for (let i = 0; i < 8; i++) W.box(m, s + .1, l - w / 2 + (i + .5) * w / 9 * .55, [w / 9, .12, .1], { y: 1.2 + (i + .5) * w / 9 * .72, rz: Math.atan2(.72, .55), col: false, solid: false, as: '-' }); },

    /** ahşap sandal; su üstünde (float) ya da kıyıda yan yatmış */
    tekne(s, l, ry = PI / 2 + rr(-.3, .3), y = 0, float = false) {
      kind('tekne', () => { const g = new THREE.BufferGeometry(), p = [], u = [], ix = [], N = 14, M = 8; for (let i = 0; i <= N; i++) { const t = i / N, z = (t - .5) * 5.4, w = .86 * Math.pow(Math.max(0, 1 - Math.pow(Math.max(0, t * 1.12 - .12), 3.2)), .75) * (.8 + .2 * sm(0, .25, t)), top = .72 + .42 * t ** 3, bot = .34 * Math.max(0, t - .6) ** 1.2; for (let j = 0; j <= M; j++) { const a = (j / M - .5) * 2, k = Math.sign(a) * Math.pow(Math.abs(a), .62); p.push(k * w, lerp(bot, top, Math.pow(Math.abs(a), 2.2)), -z); u.push(z, j * .28); if (i && j) { const c = i * (M + 1) + j, d = c - M - 1; ix.push(d - 1, d, c - 1, d, c, c - 1); } } } g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(u, 2)); g.setIndex(ix); g.computeVertexNormals();
        return { parts: [{ geo: scaleUV(join([[g], [boxG(1.6, .05, .3), mtx(0, .55, .9)], [boxG(1.55, .05, .3), mtx(0, .55, -.5)], [boxG(1.68, .76, .07), mtx(0, .38, 2.66)]]), .5), mat: im('tahta', { side: DS }) }], far: 170, shrink: .85 }; });
      const c = pick([0x9fc0c4, 0xd9cdb4, 0xb0573f, 0x8fa27c]); float ? P('tekne', s, l, { abs: -.62 - .25, ry, tint: c, col: false, blob: false }) : P('tekne', s, l, { ry, y, rz: rr(.16, .3) * (rnd() < .5 ? 1 : -1), tint: c, sc: 1.05 });
    },
    /** sahra topu: kalkan, namlu, iki tekerlek */
    top(s, l, ry = 0) {
      kind('top', () => { const w = new THREE.CylinderGeometry(.55, .55, .16, 18).rotateZ(PI / 2), a = [[w, mtx(-.85, .55, 0), .55], [w, mtx(.85, .55, 0), .55], [boxG(1.7, .14, .14), mtx(0, .55, 0)], [new THREE.CylinderGeometry(.09, .13, 3.1, 10).rotateX(PI / 2), mtx(0, 1.22, -1.9, 0, 1, .13)], [new THREE.CylinderGeometry(.15, .15, .34, 10).rotateX(PI / 2), mtx(0, 1.43, -3.45, 0, 1, .13)], [boxG(.4, .42, 1.3), mtx(0, 1, .1, 0, 1, .13)], [boxG(1.05, 1.15, .05), mtx(-.72, 1.05, -.42, 0, 1, -.16)], [boxG(1.05, 1.15, .05), mtx(.72, 1.05, -.42, 0, 1, -.16)], [boxG(2.4, .3, .05), mtx(0, .42, -.32, 0, 1, .2)]]; for (const g of [-1, 1]) a.push([boxG(.14, .16, 3.3), mtx(g * .75, .33, 1.9, g * .3, 1, -.13)]); return { parts: [{ geo: scaleUV(join(a), .5), mat: im('duz', { color: 0x7d8264 }) }], far: 170, surf: 'metal', col: 1.1 }; });
      P('top', s, l, { ry }); K.torba(s + 1.7, l, ry, 1);
    },

    /* ---------- salon, tünel, peron ---------- */
    /** Uzun salon: yan duvarlarda pencere şeridi, çatı, kolon ve kirişler. o: H yükseklik, m duvar, cati çatı malzemesi, rise mahya, kapi [ön, arka] kapı yeri, win [alt, üst] */
    salon(s0, s1, l0, l1, o = {}) { { const c = (l0 + l1) / 2, k = o.kapi ?? [0, 0], q = (o.dw ?? 4) / 2 + .4; for (const [s, x] of [[s0, k[0]], [s1, k[1]]]) W.hold(s - 3.2, s + 3.2, c + x - q, c + x + q); }
      const { H = 6.5, m = 'ftugla', cati = 'oluklu', rise = 1.6, win = [3, 4.8], kapi = [0, 0], dw = 4, dh = 3.4, ara = 6, kolon = 'pas', tint } = o, c = (l0 + l1) / 2, w = l1 - l0, dm = { mat: { side: DS } };
      for (const l of [l0, l1]) { for (const [y0, y1] of win ? [[-.3, win[0]], [win[1], H]] : [[-.3, H]]) W.sweep(m, [[l, y0], [l, (y0 + y1) / 2], [l, y1]], s0, s1, { ...dm, flat: true, tint }); if (win) for (let s = s0 + 1.5; s < s1; s += 1.5) W.box('pas', s, l, [.07, win[1] - win[0], .07], { abs: W.base(s) + win[0], col: false, solid: false, tint: 0x6a6660 }); }
      W.sweep(cati, [[l0 - .5, H - .02], [lerp(l0, c, .5), H + rise * .5], [c, H + rise], [lerp(l1, c, .5), H + rise * .5], [l1 + .5, H - .02]], s0 - .4, s1 + .4, { ...dm, surf: 'metal', hard: true, tint: o.catiT ?? 0x9a9792 });
      for (const [s, k] of [[s0, kapi[0]], [s1, kapi[1]]]) { W.wall(m, s, c, 0, w, H, { abs: W.base(s) - .05, t: .36, open: [[k, dw, 0, dh], ...(w > 12 ? [[-w * .36, 1.6, win?.[0] ?? 3, win?.[1] ?? 4.6], [w * .36, 1.6, win?.[0] ?? 3, win?.[1] ?? 4.6]] : [])], tint }); if (rise) W.add(m, new THREE.ExtrudeGeometry(new THREE.Shape([new V2(-w / 2, 0), new V2(w / 2, 0), new V2(0, rise)]), { depth: .3, bevelEnabled: false }), W.frame(s, c, { abs: W.base(s) + H - .06 }).multiply(mtx(0, 0, -.15)), s, { tint }); }
      for (let s = s0 + ara / 2; s < s1; s += ara) { const y = W.base(s); for (const l of [l0 + .18, l1 - .18]) W.box(kolon, s, l, [.3, H, .3], { abs: y, col: false, tint: 0x8d857c }); W.box(kolon, s, c, [w, .28, .2], { abs: y + H - .28, col: false, tint: 0x8d857c }); if (rise) { W.box(kolon, s, c, [.12, rise, .12], { abs: y + H, col: false, solid: false }); for (const g of [-1, 1]) W.box(kolon, s, c + g * w / 4, [Math.hypot(w / 2, rise), .16, .14], { abs: y + H + rise / 2 - .14, rz: -g * Math.atan2(rise, w / 2), col: false, solid: false }); } }
      if (o.zemin !== false) W.sweep('beton', [[l0, .05], [c, .05], [l1, .05]], s0, s1, { flat: true, tint: o.zeminT ?? 0xa8a49c, extra: {} , surf: 'rock' });
    },
    /** Kemerli tünel: iç yüzü w genişlikte, H yükseklikte. o: m malzeme, yan düz duvar yüksekliği, kaburga aralığı */
    tunel(s0, s1, w, H, o = {}) {
      const { m = 'bduvar', yan = H * .5, kab = 6, tint, c = 0, n = 10 } = o, p = (r = 0) => { const a = [[c - w / 2 - r, -.4], [c - w / 2 - r, yan]]; for (let i = 1; i < n; i++) { const t = i / n * PI; a.push([c - Math.cos(t) * (w / 2 + r), yan + Math.sin(t) * (H - yan + r)]); } a.push([c + w / 2 + r, yan], [c + w / 2 + r, -.4]); return a; };
      W.sweep(m, o.wob ? s => p().map(([l, y], i) => { const k = (fbm(s * .4 + i * 3, i * 1.7) - .5) * o.wob; return [l + Math.sign(l - c || .1) * k, y + (y > yan ? k : 0)]; }) : p(), s0, s1, { mat: { side: DS }, tint, flat: true, step: o.wob ? 1 : 2 }); if (kab) for (let s = s0 + kab / 2; s < s1; s += kab) W.sweep(o.km ?? m, p(-.16), s - .18, s + .18, { mat: { side: DS }, step: .36, flat: true, tint: o.kt ?? 0xb0aaa0, solid: false });
    },
    /** tünel ağzı: kayanın önünde taş ya da beton cephe ve tünelin üstünü örten tepe */
    agiz(s0, s1, w, H, W2 = 34, Y = 15, m = 'kaya', fm = 'bduvar') {
      for (const [s, g] of [[s0, 1], [s1, -1]]) { const S = new THREE.Shape(), b = w / 2, yan = H * .5; S.moveTo(-W2 / 2, -1); S.lineTo(-b, -1); S.lineTo(-b, yan); for (let i = 1; i < 10; i++) { const t = i / 10 * PI; S.lineTo(-Math.cos(t) * b, yan + Math.sin(t) * (H - yan)); } S.lineTo(b, yan); S.lineTo(b, -1); S.lineTo(W2 / 2, -1); for (let i = 0; i <= 12; i++) { const x = W2 / 2 - i / 12 * W2; S.lineTo(x, Y * (.8 + .35 * fbm(x * .16 + s, 3)) * (.75 + .25 * Math.cos(x / W2 * PI))); } W.add(m, new THREE.ExtrudeGeometry(S, { depth: 1, bevelEnabled: false }), W.frame(s, 0, { abs: W.base(s) }).multiply(mtx(0, 0, g > 0 ? -.5 : -.5)), s, {});
        const f = new THREE.Shape(), k = b + .9; f.moveTo(-k, -.5); f.lineTo(-b, -.5); f.lineTo(-b, yan); for (let i = 1; i < 10; i++) { const t = i / 10 * PI; f.lineTo(-Math.cos(t) * b, yan + Math.sin(t) * (H - yan)); } f.lineTo(b, yan); f.lineTo(b, -.5); f.lineTo(k, -.5); f.lineTo(k, H + .8); f.lineTo(-k, H + .8); W.add(fm, new THREE.ExtrudeGeometry(f, { depth: 1.5, bevelEnabled: false }), W.frame(s, 0, { abs: W.base(s) }).multiply(mtx(0, 0, -.75)), s, {}); }
      W.sweep(m, s => Array.from({ length: 9 }, (_, i) => { const x = (i / 8 - .5) * W2; return [x, Y * (.8 + .5 * (fbm(x * .16 + s * .1, s * .06) - .1)) * (.72 + .28 * Math.cos(x / W2 * PI))]; }), s0, s1, { mat: { side: DS }, step: 3, solid: false, flat: true });
    },
    /** yükseltilmiş peron; boşa bakan uzun kenarı engeldir (zıplayınca çıkılır), uçlarında basamak */
    peron(s0, s1, l0, l1, h = .8, o = {}) {
      const m = o.m ?? 'beton', y = o.y ?? 0; W.sweep(m, [[l0, 0], [l0, h], [(l0 + l1) / 2, h], [l1, h], [l1, 0]], s0, s1, { hard: true, flat: true, surf: 'rock', tint: o.tint, mat: { side: DS } }); W.decks.push({ s0, s1, l0, l1, h });
      const line = W.mat('beton', { tint: 0xe0b23a }); for (const [l, g] of [[l0, 1], [l1, -1]]) if ((g > 0 ? o.sol : o.sag) !== false) { W.sweep(line, [[l + g * .5, h + .012], [l + g * .75, h + .012]], s0, s1, { flip: g > 0, solid: false, flat: true }); for (let s = s0 + 1.5; s < s1; s += 3) { const p = W.path.at(s, l + g * .2); W.block(p.x, p.z, .2, 1.55, p.a, h - .001, s); } }
      for (const [s, g] of [[s0, -1], [s1, 1]]) { const n = Math.ceil(h / .2), w = l1 - l0; for (let i = 0; i < n; i++) W.box(m, s + g * (i + .5) * .34, (l0 + l1) / 2, [w, h * (1 - (i + 1) / (n + 1)), .35], { col: false, tint: o.tint }); }
    },
    /** eğimli bölümde basamaklar (taban yüksekliği değişen yer) */
    basamak(s0, s1, l0, l1, m = 'beton', o = {}) { const y0 = W.base(s0), y1 = W.base(s1), n = Math.max(1, Math.round(Math.abs(y1 - y0) / .22)); for (let i = 0; i < n; i++) { const a = lerp(s0, s1, i / n), b = lerp(s0, s1, (i + 1) / n), t = Math.max(W.base(a), W.base(b)); W.box(m, (a + b) / 2, (l0 + l1) / 2, [l1 - l0, .9, b - a + .02], { abs: t - .86, col: false, ...o }); } },
    /** tavandan sarkan lamba */
    asma(s, l, H, o = {}) { P('lamba2', s, l, { abs: W.base(s) + H - 1.42, col: false, blob: false, shade: 1, lit: true }); K.isik(s, l, H - 1.3, o); },
    /** parlayan ampul + ışık (tabandan y yükseklikte) */
    isik(s, l, y, o = {}) { const n = 'ampul' + (o.c ?? 0xffd9a0); kind(n, () => ({ parts: [{ geo: join([[new THREE.SphereGeometry(.085, 8, 6)]]), mat: glow(o.c ?? 0xffd9a0, 8) }], far: 150, cast: false, col: false, solid: false, blob: false })); const Y = W.base(s) + y; P(n, s, l, { abs: Y, shade: 1, lit: true }); W.lamp(s, l, 0, { c: 0xffd2a0, r: 14, k: 11, glow: 1.2, ...o, abs: Y - .12 }); },
    /** uzun floresan armatür */
    floresan(s, l, y, o = {}) { kind('flor', () => ({ parts: [{ geo: join([[boxG(.1, .06, 1.5)]]), mat: glow(o.c ?? 0xe8f4ff, 5) }, { geo: join([[boxG(.22, .06, 1.6), mtx(0, .06, 0)]]), mat: im('sac') }], far: 120, cast: false, col: false, solid: false, blob: false })); const Y = W.base(s) + y; P('flor', s, l, { abs: Y, shade: 1, lit: true }); W.lamp(s, l, 0, { c: 0xdcebff, r: 13, k: 10, glow: .8, ...o, abs: Y - .15 }); },
    /** taş sütun; kırık olabilir */
    sutun(s, l, h = 5, r = .55) {
      kind('sutun', () => { const g = new THREE.CylinderGeometry(.92, 1, 1, 14, 1, true).translate(0, .5, 0); return { parts: [{ geo: scaleUV(join([[g]]), 2), mat: im('tas', { color: W.L.stoneC ?? 0xffffff }) }], far: 200, surf: 'rock', col: 1.05 }; }); kind('blokt', () => ({ parts: [{ geo: scaleUV(boxG(1, 1, 1).translate(0, .5, 0), .5), mat: im('tas', { color: W.L.stoneC ?? 0xffffff }) }], far: 170, surf: 'rock', col: false }));
      P('blokt', s, l, { sc: [r * 3, .4, r * 3], blobK: 1 }); let y = .4; const n = Math.ceil((h - .8) / 1.1); for (let i = 0; i < n; i++) { P('sutun', s, l, { y, sc: [r * rr(.95, 1.03), (h - .8) / n, r], ry: rr(0, 6), blob: false, col: i ? false : r * 1.05 / r }); y += (h - .8) / n; } if (h > 4) P('blokt', s, l, { y, sc: [r * 2.8, .4, r * 2.8], blob: false }); else P('blokt', s, l, { y: y - .1, sc: [r * 1.4, .3, r * 1.5], ry: 1, rx: .3, blob: false });
    },
    /** taş blok (yıkıntı) */
    blok(s, l, x = 1.6, y = 1.1, z = 1, ry = rr(0, 6)) { kind('blokk', () => { const g = boxG(1, 1, 1, 3, 3, 3).translate(0, .5, 0), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const e = [p.getX(i) * 2, p.getY(i) * 2 - 1, p.getZ(i) * 2], k = 1 - .05 * Math.max(0, Math.abs(e[0]) + Math.abs(e[1]) + Math.abs(e[2]) - 2); p.setXYZ(i, p.getX(i) * k, p.getY(i) * k, p.getZ(i) * k); } g.computeVertexNormals(); return { parts: [{ geo: scaleUV(join([[g]]), .6), mat: im('tas', { color: W.L.stoneC ?? 0xffffff }) }], far: 170, surf: 'rock', shrink: 1 }; }); P('blokk', s, l, { sc: [x, y, z], ry, y: -.06 }); },
    /** taş kemer kapı */
    kemer(s, l, w, h, o = {}) { W.hold(s - 2.2, s + 2.2, l - w / 2, l + w / 2); const S = new THREE.Shape(), b = w / 2, k = b + (o.k ?? 1.2), T = h + (o.ust ?? 1.4); S.moveTo(-k, -.3); S.lineTo(-b, -.3); S.lineTo(-b, h - b * .8); for (let i = 1; i < 12; i++) { const t = i / 12 * PI; S.lineTo(-Math.cos(t) * b, h - b * .8 + Math.sin(t) * b * .8); } S.lineTo(b, h - b * .8); S.lineTo(b, -.3); S.lineTo(k, -.3); S.lineTo(k, T); if (o.kirik) { S.lineTo(k * .4, T + .5); S.lineTo(k * .1, T - .4); S.lineTo(-k * .5, T + .2); } S.lineTo(-k, T); const D = o.d ?? 1.2; W.add(o.m ?? 'tas', new THREE.ExtrudeGeometry(S, { depth: D, bevelEnabled: false }), W.frame(s, l, o).multiply(mtx(0, 0, -D / 2)), s, { tint: o.tint }); const p0 = W.path.at(s, l).a + (o.ry ?? 0); for (const g of [-1, 1]) { const q = W.path.at(s, l + g * (b + k) / 2); W.block(q.x, q.z, (k - b) / 2, D / 2, p0, T, s); } },
    /** meşale */
    mesale(s, l, y = 2.2, o = {}) { kind('mesale', () => ({ parts: [{ geo: scaleUV(join([[new THREE.CylinderGeometry(.05, .03, .8, 6)]]), .5), mat: im('tahta') }], far: 90, col: false, solid: false, blob: false })); P('mesale', s, l, { y: y - .4, rz: (l > 0 ? 1 : -1) * .25 }); const c = 0xff9a3c; kind('alev', () => ({ parts: [{ geo: join([[new THREE.ConeGeometry(.09, .32, 7)]]), mat: glow(c, 7) }], far: 150, cast: false, col: false, solid: false, blob: false })); P('alev', s, l - Math.sign(l) * .1, { y: y + .12, shade: 1, lit: true }); W.lamp(s, l - Math.sign(l) * .2, y + .2, { c, r: 13, k: 12, glow: 1.5, ...o }); },
    /** tahta zemin ızgarası (siper içi yürüme yolu) */
    izgara(s0, s1, l = 0) { kind('izgara', () => ({ parts: [{ geo: scaleUV(join([[boxG(.09, .07, 2), mtx(-.45, .03, 0)], [boxG(.09, .07, 2), mtx(.45, .03, 0)], ...Array.from({ length: 9 }, (_, i) => [boxG(1.15, .035, .15), mtx(0, .085, -.9 + i * .225, rr(-.04, .04)), rr(.75, 1.15)])]), .5), mat: im('tahta') }], far: 70, cast: false, col: false, solid: false, blob: false })); for (let s = s0; s < s1; s += 2.03) if (rnd() > .06) P('izgara', s, l + rr(-.08, .08), { ry: rr(-.04, .04) }); },
    /** siperin iki yanına kaplama (tahta ya da oluklu sac), dikme ve üstüne kum torbası */
    kaplama(a, b, m = 'tahta', o = {}) {
      const h = o.h ?? 1.8; for (const g of [0, 1]) { const q = g ? 1 : -1, f = s => W.edges(s)[g] + q * .02; W.sweep(m, s => { const l = f(s); return [[l, -.2], [l + q * .1, h]]; }, a, b, { surf: m == 'tahta' ? 'wood' : 'metal', step: 1, swap: m == 'oluklu', tint: o.tint, mat: { side: DS } }); for (let s = a + 1; s < b; s += 2.2) W.box('tahta', s, f(s) - q * .06, [.13, h + .15, .13], { col: false, surf: 'wood' }); if (o.torba !== false) for (let s = a + 1.3; s < b - 1; s += 2.6) W.put('torba', s, f(s) + q * .85, { ry: PI / 2 + rr(-.1, .1), abs: W.base(s) + h - .15 + rr(-.1, .1), col: false, blob: false }); }
    },
    /** boru köprüsü: yolun üstünden geçen taşıyıcı ve borular */
    boruhat(s0, s1, l, y = 4.6, o = {}) { for (const [d, r, t] of [[-.7, .24, 0x8b8f8c], [0, .34, 0xa9774b], [.75, .2, 0x7f8a7a]]) K.pipe('duz', l + d, y + r, r, s0, s1, { tint: o.tint ?? t, surf: 'metal' }); for (let s = s0 + 2; s < s1; s += 8) { W.box('pas', s, l, [2.4, .2, .24], { y: y - .2, col: false }); for (const g of [-1, 1]) W.box('pas', s, l + g * 1.05, [.2, y, .2], {}); } },
    /** depo rafı */
    raf(s, l, len = 6, h = 4.2, ry = 0) { const c = Math.cos(ry), n = Math.sin(ry); for (const y of [.12, 1.5, 2.9]) W.box('sac', s, l, [1.1, .1, len], { y, ry, col: false, as: '-' }); koy('raf', W.frame(s, l, { ry }).multiply(S3(1, h / 4.2, len / 6)), s, { kind: { far: 110 } }); for (const a of [-1, 1]) for (const b of [-1, 0, 1]) W.box('sac', s + b * (len / 2 - .1) * c, l + a * .52, [.1, h, .1], { col: false, as: '-' }); for (const y of [.22, 1.6, 3]) for (let d = -len / 2 + .8; d < len / 2 - .4; d += 1.25) if (rnd() < .8) { const S = rr(.75, 1.05); W.box('tahta', s + d, l + rr(-.08, .08), [S, S * rr(.7, 1), S], { y, col: false, ry: rr(-.1, .1), shade: rr(.75, 1.2), as: kasa() }); } const p = W.path.at(s, l); W.block(p.x, p.z, .55, len / 2, p.a + ry, h, s); W.blob(s, l, 1, len / 2 + .4, p.a + ry, .9); },
    /** makine bloğu: gövde, silindir, boru ve pano */
    makine(s, l, ry = 0, o = {}) {
      kind('makine', () => ({ parts: [{ geo: scaleUV(join([[boxG(2, 1.2, 3), mtx(0, .6, 0), [.55, .75, .68]], [boxG(1.5, .9, 1.3), mtx(0, 1.6, .7), [.6, .8, .72]], [new THREE.CylinderGeometry(.55, .55, 1.6, 16).rotateZ(PI / 2), mtx(0, 1.55, -.8), [.8, .78, .7]], [new THREE.CylinderGeometry(.62, .62, .12, 16).rotateZ(PI / 2), mtx(-.6, 1.55, -.8), .7], [new THREE.CylinderGeometry(.62, .62, .12, 16).rotateZ(PI / 2), mtx(.6, 1.55, -.8), .7], [new THREE.CylinderGeometry(.12, .12, 2.4, 9), mtx(.6, 2.6, .9), .8], [boxG(2.2, .14, 3.2), mtx(0, .07, 0), .5], [boxG(.1, .7, .5), mtx(-1.04, .9, .5), [1.1, .8, .3]]]), .5), mat: im('duz') }], far: 150, surf: 'metal', shrink: .98 })); P('makine', s, l, { ry, ...o });
    },
    /** kum, kömür ya da çakıl yığını */
    kume(s, l, r, h, m = 'cakilz', tint) { const g = new THREE.SphereGeometry(1, 20, 8, 0, PI * 2, 0, PI / 2), p = g.attributes.position, u = g.attributes.uv; for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i), d = Math.hypot(x, z), k = 1 + (fbm(x * 2 + s, z * 2) - .5) * .3; p.setXYZ(i, x * r * k, (1 - d) * h * (1.1 - .1 * d) * k - .05, z * r * k); u.setXY(i, x * r, z * r); } g.computeVertexNormals(); W.add(m, g, W.frame(s, l), s, { tint, mat: {} }); W.col.push({ ...W.path.at(s, l, {}), r: r * .72, tall: h * .6, s }); },
    /** ateşli varil */
    atesli(s, l) { P('varil', s, l, { sc: 1.08, tint: 0x6b5a50 }); kind('koz', () => ({ parts: [{ geo: join([[new THREE.ConeGeometry(.2, .5, 7)], [new THREE.ConeGeometry(.12, .42, 6), mtx(.12, .05, .08)]]), mat: glow(0xff8a30, 6) }], far: 150, cast: false, col: false, solid: false, blob: false })); P('koz', s, l, { y: 1.12, shade: 1, lit: true }); W.lamp(s, l, 1.35, { c: 0xff8a3a, r: 12, k: 12, glow: 1.8 }); },
    /** beton ya da tuğla fabrika bacası */
    baca(s, l, h = 26, r = 1.5, m = 'ftugla') { const g = new THREE.CylinderGeometry(r * .62, r, h, 18, 6).translate(0, h / 2, 0), u = g.attributes.uv; for (let i = 0; i < u.count; i++) u.setXY(i, u.getX(i) * 6.28 * r, u.getY(i) * h); W.add(m, g, W.frame(s, l, { y: -.3 }), s, {}); for (const y of [h * .97, h * .9]) W.add('bduvar', new THREE.TorusGeometry(r * .68, .13, 6, 18).rotateX(PI / 2), W.frame(s, l, { y }), s, {}); W.col.push({ ...W.path.at(s, l, {}), r, tall: h, s }); },
    /** yakıt tankı: yatay ya da dikey silindir */
    tankd(s, l, r = 3, h = 5, tint = 0xd8d4c8) { const g = new THREE.CylinderGeometry(r, r, h, 26, 1).translate(0, h / 2, 0), u = g.attributes.uv; for (let i = 0; i < u.count; i++) u.setXY(i, u.getX(i) * 6.28 * r, u.getY(i) * h); W.add('duz', g, W.frame(s, l), s, { as: '-', surf: 'metal' }); koy('tankd', W.frame(s, l).multiply(S3(r / 3.5, h / 6, r / 3.5)), s, { tint, kind: { far: 260 } }); for (const y of [.1, h - .1, h * .5]) W.add('duz', new THREE.TorusGeometry(r + .02, .06, 5, 26).rotateX(PI / 2), W.frame(s, l, { y }), s, { as: '-', solid: false }); W.col.push({ ...W.path.at(s, l, {}), r, tall: h, s }); W.blob(s, l, r + .8, r + .8, 0, 1); },
    /** uçak pisti ışığı */
    pistisik(s, l, c = 0x4fa8ff) { const n = 'pisti' + c; kind(n, () => ({ parts: [{ geo: join([[new THREE.SphereGeometry(.09, 8, 6), mtx(0, .22, 0)]]), mat: glow(c, 9) }], far: 260, cast: false, col: false, solid: false, blob: false })); P(n, s, l, { shade: 1, lit: true }); W.lamp(s, l, .3, { c, r: 6, k: 4, glow: .9 }); },
    /** saman balyaları */
    saman(s, l) { kind('balya', () => ({ parts: [{ geo: scaleUV(join([[boxG(1.5, .75, .8).translate(0, .375, 0)]]), 1), mat: im('cuval', { color: 0xd9b96a }) }], far: 110, surf: 'sand', shrink: 1 })); const r = rr(-.2, .2); P('balya', s, l - .78, { ry: r }); P('balya', s, l + .78, { ry: r }); P('balya', s + .1, l + rr(-.3, .3), { ry: r, y: .74 }); },
    glow, makara(s, l) { P('makara', s, l, { ry: rr(0, 6), sc: .95 }); },
    /** boru yığını */
    boruyigin(s, l) { kind('borular', () => { const a = [], c = new THREE.CylinderGeometry(.24, .24, 3.4, 12, 1, true).rotateZ(PI / 2), d = new THREE.CylinderGeometry(.2, .2, 3.4, 12, 1, true).rotateZ(PI / 2); for (const [x, y] of [[-.75, .24], [-.25, .24], [.25, .24], [.75, .24], [-.5, .67], [0, .67], [.5, .67], [-.25, 1.1], [.25, 1.1]]) a.push([c, mtx(rr(-.12, .12), y, x), rr(.75, 1.15)], [d, mtx(0, y, x), .45]); return { parts: [{ geo: scaleUV(join(a), .8), mat: im('pas', { side: DS }) }], far: 120, surf: 'metal', shrink: 1 }; }); P('borular', s, l, { ry: rr(-.1, .1) }); },
    /** boru düğümü ve vana çarkı */
    vana(s, l) { kind('vana', () => ({ parts: [{ geo: scaleUV(join([[new THREE.CylinderGeometry(.3, .3, 3.2, 14).rotateZ(PI / 2), mtx(0, .75, 0), [.75, .55, .4]], [new THREE.CylinderGeometry(.4, .4, .16, 14).rotateZ(PI / 2), mtx(-.7, .75, 0), .6], [new THREE.CylinderGeometry(.4, .4, .16, 14).rotateZ(PI / 2), mtx(.7, .75, 0), .6], [new THREE.CylinderGeometry(.3, .3, .8, 14), mtx(-1.6, .4, 0), [.75, .55, .4]], [new THREE.CylinderGeometry(.3, .3, .8, 14), mtx(1.6, .4, 0), [.75, .55, .4]], [new THREE.CylinderGeometry(.08, .08, .6, 8), mtx(0, 1.2, 0), .6], [new THREE.TorusGeometry(.34, .04, 6, 18).rotateX(PI / 2), mtx(0, 1.5, 0), [1.4, .25, .2]], [boxG(3.4, .3, .5), mtx(0, .15, 0), .7]]), .6), mat: im('duz') }], far: 110, surf: 'metal', shrink: 1 })); P('vana', s, l, { ry: rr(-.2, .2) }); },
    /** yolun üstünden geçen doğal kaya kemeri */
    kayakemer(s, w, h, m = 'kaya') { const n = 22, p = []; for (let i = 0; i <= n; i++) { const t = i / n * PI; p.push(new THREE.Vector3(-Math.cos(t) * (w / 2 + 2.6), Math.sin(t) ** .8 * h, Math.sin(i * 1.3) * .5)); } const g = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(p), 40, 1, 12), P0 = g.attributes.position, N = g.attributes.normal, u = g.attributes.uv; for (let i = 0; i < P0.count; i++) { const x = P0.getX(i), y = P0.getY(i), z = P0.getZ(i), k = 1.1 + 1.6 * fbm(x * .3 + s, y * .3 + z * .4) + 1.3 * Math.abs(x) / (w / 2 + 3); P0.setXYZ(i, x + N.getX(i) * k, y + N.getY(i) * k * .8, z + N.getZ(i) * k * 1.3); u.setXY(i, P0.getX(i) * 1.2 + P0.getZ(i), P0.getY(i) * 1.2); } g.computeVertexNormals(); W.add(m, g, W.frame(s, 0, { abs: W.base(s) - .6 }), s, { tint: W.L.kemerC ?? 0xf0b8a0 }); },
    /** mazgallı kare kale kulesi */
    kule4(s, l, h, tint, m = 'siva') { W.box(m, s, l, [4.6, h, 4.6], { tint, y: -.4 }); W.box(m, s, l, [5.4, .7, 5.4], { y: h - .4, col: false, tint }); for (const x of [-2.2, 0, 2.2]) for (const z of [-2.2, 0, 2.2]) if (x || z) W.box(m, s + z, l + x, [.9, .9, .9], { y: h + .3, col: false, tint }); },
    /** dalgakıran kaya parçası */
    tasparca(s, l, o) { P(pick(['kaya1', 'kaya2']), s, l, { ...o, sc: o.sc * .85, tint: 0xb8b4ac, col: false, blob: false }); },
    /** tünel ile daha dar bölüm arasındaki alın duvarı */
    kapak(s, w, H, g) { const n = W.zones[W.zoneAt(s + (g > 0 ? -3 : 3))], e = s < 5 || s > W.len - 5 ? 0 : Math.min(6.8, n.w[0] + n.w[1] + .3), h = Math.min(H - 1.2, e < 5 ? 3.1 : 4.6), S = new THREE.Shape(); S.moveTo(-w / 2 - .2, -.5); if (e) { S.lineTo(-e / 2, -.5); S.lineTo(-e / 2, h); S.lineTo(e / 2, h); S.lineTo(e / 2, -.5); } S.lineTo(w / 2 + .2, -.5); S.lineTo(w / 2 + .2, H + .3); S.lineTo(-w / 2 - .2, H + .3); W.add('bduvar', new THREE.ExtrudeGeometry(S, { depth: .5, bevelEnabled: false }), W.frame(s, 0, { abs: W.base(s) }).multiply(mtx(0, 0, -.25)), s, {}); if (e) for (const d of [-1, 1]) { const q = (w / 2 + e / 2) / 2, p = W.path.at(s, d * q); W.block(p.x, p.z, (w - e) / 4, .25, p.a, H, s); } },
    /** buz sarkıtı */
    sarkit(s, l, y) { kind('sarkit', () => { const a = []; for (let i = 0; i < 7; i++) { const h = rr(.5, 1.6); a.push([new THREE.ConeGeometry(rr(.05, .12), h, 6).rotateX(PI), mtx(rr(-.8, .8), -h / 2, rr(-.25, .25))]); } return { parts: [{ geo: join(a), mat: dress(new THREE.MeshStandardMaterial({ color: 0xb8d4e4, roughness: .12, vertexColors: true }), true) }], far: 70, col: false, solid: false, blob: false }; }); P('sarkit', s, l, { y: Math.max(1.8, y - Math.max(0, W.h(s, l) - W.base(s))), ry: PI / 2 }); },
    /** buz bloğu */
    buzblok(s, l) { kind('buz', () => ({ parts: [{ geo: join([[boxG(2.6, 1.3, 1.1, 2, 2, 2), mtx(0, .5, 0, .1, 1, .1, .06)], [boxG(1.4, 1.7, 1), mtx(1, .5, .5, .8, 1, .2)]]), mat: dress(new THREE.MeshStandardMaterial({ color: 0x9cc4d8, roughness: .1, vertexColors: true }), true) }], far: 130, surf: 'rock' })); P('buz', s, l, { ry: rr(-.4, .4) }); },
    /** çanak radar */
    radar(s, l, k = 1) { kind('radar', () => { const d = new THREE.SphereGeometry(3, 24, 10, 0, PI * 2, 0, .95), a = [[post(.3, 4.2, 10), null, .8], [boxG(3.4, 1.2, 3.4), mtx(0, .6, 0), .9], [d, mtx(0, 4.4, 2.2, 0, 1, -1.05), 1.1], [new THREE.CylinderGeometry(.05, .05, 2.4, 6), mtx(0, 5.6, -.9, 0, 1, -1.05), .7]]; return { parts: [{ geo: scaleUV(join(a), .5), mat: im('duz', { side: DS, color: 0xd8dcd8 }) }], far: 260, surf: 'metal', col: 1.8 }; }); P('radar', s, l, { sc: k, ry: rr(0, 6) }); },
    /** boyalı zemin şeridi */
    serit(s0, s1, l, c, w = .2) { const m = W.mat('beton', { tint: c, map: null, normalMap: null, polygonOffset: true, polygonOffsetFactor: -1 }); W.sweep(m, [[l - w / 2, .07], [l + w / 2, .07]], s0, s1, { flip: true, solid: false, cast: false }); },
    /** uçak bombası sehpası */
    bombalar(s, l) { kind('ucakb', () => { const a = [[boxG(2.6, .16, 1.5), mtx(0, .08, 0), .6]]; for (const [y, z] of [[.42, -.45], [.42, 0], [.42, .45], [.8, -.22], [.8, .22]]) a.push([new THREE.CapsuleGeometry(.2, 1.4, 4, 10).rotateZ(PI / 2), mtx(0, y, z), [.75, .85, .6]], [boxG(.3, .46, .03), mtx(-.95, y, z), .6], [boxG(.3, .03, .46), mtx(-.95, y, z), .6], [new THREE.CylinderGeometry(.203, .203, .1, 12).rotateZ(PI / 2), mtx(.4, y, z), [1.6, 1.3, .2]]); return { parts: [{ geo: scaleUV(join(a), .6), mat: im('duz') }], far: 120, surf: 'metal', shrink: 1 }; }); P('ucakb', s, l, { ry: rr(-.2, .2) }); },
    /** ahşap kasa yığını */
    kutular(s, l, n = 5, S = 1.15) { for (let i = 0; i < n; i++) { const k = S * rr(.8, 1.05), up = i >= n - 1 && n > 2; W.box('tahta', s + (up ? 0 : (i % 2 - .5) * S * 1.1), l + (up ? 0 : ((i >> 1) - (n - 2) / 4) * S * 1.1), [k, k, k], { y: up ? S * .97 : 0, ry: rr(-.12, .12), shade: rr(.75, 1.2), blob: !up, as: kasa() }); } },
    /* ---------- doğa ---------- */
    palmiye(s, l, sc = rr(.85, 1.2)) { P('palm' + (rnd() * 4 | 0), s, l, { sc, ry: rr(0, 6) }); W.blob(s, l, 1.5, 1.5, 0, .45); if (W.zoneVeg !== 0) K.ot(s, l, 1.3, 3); },
    ot(s, l, r, n, c) { for (let i = 0; i < n; i++) { const a = rr(0, 6.28), d = Math.sqrt(rnd()) * r; putAz('ot' + (rnd() * 4 | 0), s + Math.sin(a) * d, l + Math.cos(a) * d, { ry: rr(0, 6), sc: rr(.55, 1.2), y: -.03, tint: c ?? W.L.tuft ?? 0xb3cc4a, shade: rr(.72, 1.15) }); } },
    agac(s, l, sc = rr(1.3, 2.4)) { P('agac' + (rnd() * 3 | 0), s, l, { ry: rr(0, 6), sc, y: -.03 }); W.blob(s, l, 1.3, 1.3, 0, .4); },
    bitki(s, l, n = 1, r = .8) { for (let i = 0; i < n; i++) P(rnd() < .5 ? 'bitki' + (rnd() * 3 | 0) : 'egrelti' + (rnd() * 3 | 0), s + rr(-r, r), l + rr(-r, r), { ry: rr(0, 6), sc: rr(.8, 1.7) }); },
    cali(s, l, sc = rr(.6, 1.2)) { P('cali' + (rnd() * 3 | 0), s, l, { ry: rr(0, 6), sc, tint: W.L.shrubC ?? 0xd9d2a0 }); },
    /** koridorun dışını kaplayan yığınlar; f(s, l, o) her metrede d olasılıkla */
    kenar(s0, s1, d, f, a = 1, b = 26, pw = 1.6) { for (let s = s0; s < s1; s += 1 / d) for (const g of [-1, 1]) { const o = a + (b - a) * rnd() ** pw, S = s + rr(-.5, .5) / d, e = W.edges(S); f(S, g < 0 ? e[0] - o : e[1] + o, o, g); } },
    /** koridorun içine serpme */
    icine(s0, s1, d, f, m = .8) { for (let s = s0; s < s1; s += 1 / d) { const S = s + rr(-.5, .5) / d, e = W.edges(S), l = rr(e[0] + m, e[1] - m); f(S, l, Math.min(l - e[0], e[1] - l)); } },
    /**
     * Siper dizisi: her d metrede bir sıra. Sağ, sol ve orta şaşırtmalı durur; bir yanda en az 2,2 m geçit kalır.
     * @param f [(s, l, ry, g) => siper koyan işlevler]; g: hangi yanda (-1, 0, 1)
     */
    siperler(s0, s1, d, f, o = {}) {
      let g = rnd() < .5 ? -1 : 1, i = 0; for (let s = s0 + d * .5; s < s1; s += d * rr(.85, 1.15)) { const [a, b] = W.edges(s), w = b - a, c = (a + b) / 2; g = i % 3 == 2 && w > 9 ? 0 : -g || (rnd() < .5 ? -1 : 1); if (w < 5) { i++; continue; } const l = g ? c + g * w * rr(.2, .3) : c + rr(-.8, .8); pick(f)(s, l, rr(-.18, .18), g); if (w > 15 && rnd() < (o.cift ?? .7)) pick(f)(s + rr(-2, 3), c - (g || 1) * w * rr(.26, .36), rr(-.25, .25), -g); i++; }
    },
  };
  for (const n of ['siginak', 'salon', 'kopru', 'kemer', 'bariyerKapi', 'peron', 'tunel', 'agiz', 'kapak']) { const f = K[n]; K[n] = (...a) => { W.own++; try { return f(...a); } finally { W.own--; } }; }
  return K;
}
/** doku döşemesi metreye göre ölçeklenmiş kopya */
const OL = new WeakMap(), olcek = (g, t) => { if (OL.has(g)) return OL.get(g); const n = g.clone(), u = n.attributes.uv, a = new Float32Array(u.count * 2); for (let i = 0; i < u.count; i++) { a[i * 2] = u.getX(i) / t; a[i * 2 + 1] = u.getY(i) / t; } n.setAttribute('uv', new THREE.BufferAttribute(a, 2)); n.computeBoundingSphere(); OL.set(g, n); return n; };
let cb; const cable = () => { cb ??= Object.assign(new THREE.MeshStandardMaterial({ color: 0x15130f, roughness: .8, vertexColors: true }), {}); cb.userData.tile = 1; cb.userData.shared = true; return cb; };
const gm = new Map(); /** kendinden parlayan yüzey (parlama eşiğini aşar) */
export function glow(c, k = 6) { const key = c + '|' + k; if (!gm.has(key)) { const m = new THREE.MeshBasicMaterial({ fog: true, vertexColors: true }); m.color.set(c).multiplyScalar(k); m.userData.shared = true; gm.set(key, m); } return gm.get(key); }
