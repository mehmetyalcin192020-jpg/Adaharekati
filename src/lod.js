// Uzak kopyalar: çok üçgenli türlerin sade hâlleri (yükleme sırasında bir kez hesaplanır)
import * as THREE from 'three';

import { reduce } from './sade.js';
import { run } from './havuz.js';

const memo = new WeakMap();
const GET = ['getX', 'getY', 'getZ', 'getW'];
function copy(g, pick) {
  const o = new THREE.BufferGeometry();
  for (const n in g.attributes) { const a = g.attributes[n], w = a.itemSize, d = new Float32Array(pick.length * w), A = a.isInterleavedBufferAttribute || a.normalized ? null : a.array; for (let i = 0, k = 0; i < pick.length; i++) for (let c = 0, q = pick[i] * w; c < w; c++) d[k++] = A ? A[q + c] : a[GET[c]](pick[i]); o.setAttribute(n, new THREE.BufferAttribute(d, w)); }
  return o;
}
const flat = a => { if (!a) return null; const n = a.count, o = new Float64Array(n * 3); for (let i = 0; i < n; i++) { o[i * 3] = a.getX(i); o[i * 3 + 1] = a.getY(i); o[i * 3 + 2] = a.getZ(i); } return o; };
const data = g => { g.boundingSphere ?? g.computeBoundingSphere(); return { p: flat(g.attributes.position), n: flat(g.attributes.normal), i: Uint32Array.from(g.index.array), r: g.boundingSphere.radius }; };
/** ağın parmak izi: önceden hesaplanan sonuç yalnızca aynı ağda kullanılır */
const mark = g => { const P = g.attributes.position, I = g.index.array, A = P.isInterleavedBufferAttribute ? P.data.array : P.array; let h = I.length ^ P.count; for (let i = 0; i < I.length; i++) h = Math.imul(h ^ I[i], 16777619); for (let i = 0; i < P.count; i += 3) h = Math.imul(h ^ (P.getX(i) * 1e5 | 0) ^ (P.getZ(i) * 1e5 | 0), 16777619); return h ^ A.length; };
const jobs = new Set();
/** sade kopyaları yardımcı iş parçacıklarında önceden hesaplatır; sonuç ağın kopyalarına da geçer (userData ortaktır) */
export function ahead(g, fracs) {
  const u = g.userData, m = u.sade ??= {}, todo = fracs.filter(f => !m[f]); if (!g.index || !todo.length || basamaklar(g).length > 1) return; const id = mark(g), d = data(g);
  for (const f of todo) { m[f] = {}; const j = run('sade', g.uuid + f, d, f).then(r => { m[f] = { id, r }; }, () => {}).finally(() => jobs.delete(j)); jobs.add(j); }
}
/** başlatılan hesaplar bitti */
export const settled = () => Promise.all(jobs);
/** g'nin yaklaşık frac oranında üçgenli kopyası; userData.err: yüzey sapması, userData.thin: yaprakları seyreltilmiş */
export function simple(g, frac) {
  let m = memo.get(g); if (!m) memo.set(g, m = {}); if (m[frac]) return m[frac]; g.boundingSphere ?? g.computeBoundingSphere(); const q = g.userData.sade?.[frac], r = q?.r && q.id == mark(g) ? q.r : reduce(data(g), frac); let o;
  if (r.thin) { const at = new Int32Array(g.attributes.position.count).fill(-1), pick = [], ix = Array.from(r.idx, v => at[v] < 0 ? at[v] = pick.push(v) - 1 : at[v]); o = copy(g, pick); const P = o.attributes.position.array; pick.forEach((v, i) => { for (let k = 0; k < 3; k++) P[i * 3 + k] = r.pos[v * 3 + k]; }); o.setIndex(ix); o.userData.thin = true; }
  else { const at = new Int32Array(g.attributes.position.count).fill(-1), pick = [], ix = Array.from(r.idx, v => at[v] < 0 ? at[v] = pick.push(v) - 1 : at[v]); o = copy(g, pick); o.setIndex(ix); o.userData.err = r.err; }
  o.boundingSphere = g.boundingSphere; return m[frac] = o;
}

/* ---------- hazır basamaklar ---------- */
/* Ağır modellerin sade hâlleri dosyada hazır gelir (blender/basamak.mjs): köşeler aynıdır, yalnız üçgen listesi değişir. Her basamağın yanındaki sayı, farkının görünmediği
   en küçük metre/piksel oranıdır (blender/basamak_olc.mjs ölçer); ekranda bundan küçük duran nesne o basamakla çizilir. Dürbünle büyüyünce kendiliğinden ayrıntılı hâline döner */
const bas = new WeakMap(), kutu = new THREE.Vector3();
const sira = a => new THREE.BufferAttribute(a, 1); // her ağa ayrı ekran kartı belleği: biri silinince öteki bozulmaz
/** @returns {[{e: metre/piksel, g: ağ}]} 0. basamak ağın kendisi */
export function basamaklar(g) {
  let L = bas.get(g); if (L) return L; const u = g.userData.bas; L = [{ e: 0, g }];
  if (u && g.index?.count == u.n && g.attributes.position.count == u.v) for (const [e, a] of u.L) { const o = new THREE.BufferGeometry(); o.attributes = g.attributes; o.setIndex(sira(a)); o.boundingSphere = g.boundingSphere; o.boundingBox = g.boundingBox; o.userData = {}; L.push({ e, g: o }); }
  bas.set(g, L); if (L.length > 1) { const at = () => { g.removeEventListener('dispose', at); for (let i = 1; i < L.length; i++) L[i].g.dispose(); bas.delete(g); }; g.addEventListener('dispose', at); } return L;
}
/** birlikte çizilen ağların ortak basamakları: [{e, g: [ağ...]}]. Hiçbirinin hazır basamağı yoksa null */
export function ortak(G) {
  const T = G.map(basamaklar), E = [...new Set(T.flatMap(L => L.map(q => q.e)))].sort((a, b) => a - b); if (E.length < 2) return null; const say = g => g.index?.count ?? g.attributes.position.count, L = [];
  for (const e of E) { const g = T.map(l => l.findLast(q => q.e <= e).g), n = g.reduce((a, q) => a + say(q), 0), son = L.at(-1); if (son && n > son.n * .8) continue; if (L.length > 1 && e < son.e * 1.25) L.pop(); L.push({ e, g, n }); } return L;
}
/** yarı köşegen: ölçüm, uzaklığı nesnenin öne gelen yüzünden sayar */
export const yaricap = g => { g.boundingBox ?? g.computeBoundingBox(); return g.boundingBox.getSize(kutu).length() / 2; };
/** @param q nesnenin olduğu yerde bir pikselin kaç metre ettiği (ölçek 1 için) */
export const kac = (L, q) => { let i = L.length - 1; while (i > 0 && L[i].e > q) i--; return i; };
/** iki ağın hazır basamaklarını, köşeleri art arda dizilmiş ortak ağa taşır */
export function birlesik(o, a, b) {
  const L = ortak([a, b]); if (!L) return o; const k = a.attributes.position.count, T = o.index.array.constructor; o.userData.bas = { n: o.index.count, v: o.attributes.position.count, L: L.slice(1).map(({ e, g: [x, y] }) => { const p = x.index.array, q = y.index.array, r = new T(p.length + q.length); r.set(p); for (let i = 0; i < q.length; i++) r[p.length + i] = q[i] + k; return [e, r]; }) }; return o;
}
/* Tek tek duran ağlar (askerler, silahlar, olay araçları): basamak yalnız çizim süresince takılır, oyunun geri kalanı hep tam ağı görür */
const canli = new Map(), yer = new THREE.Vector3();
/** @param uz verilirse uzaklık hep bu kadardır (m): eldeki silah ve kollar */
export function kademe(o, uz) { o.traverse(m => { if (m.isMesh && basamaklar(m.geometry).length > 1) canli.set(m, { g: null, uz }); }); return o; }
export function birak(o) { o.traverse(m => canli.delete(m)); }
/** çizimden önce: her ağ uzaklığına uygun basamağını takar @param px 1 m uzakta metre başına piksel */
export function tak(cam, px) {
  const c = cam.matrixWorld.elements; for (const [m, q] of canli) {
    if (q.g != m.geometry) { const g = q.g = m.geometry; q.L = basamaklar(g); q.r = yaricap(g); q.c = g.boundingBox.getCenter(new THREE.Vector3()); }
    const e = m.matrixWorld.elements, z = q.z = Math.hypot(e[0], e[1], e[2]) || 1; let d = q.uz; if (d == null) { yer.copy(q.c).applyMatrix4(m.matrixWorld); d = Math.hypot(yer.x - c[12], yer.y - c[13], yer.z - c[14]) / z - q.r * .8; }
    q.i = kac(q.L, d / px); m.geometry = q.L[q.i].g;
  }
}
/** gölge haritasında bir piksel hep aynı büyüklüktedir. @param st piksel (m) */
export function golgeTak(st) { for (const [m, q] of canli) if (q.i != null && m.castShadow) m.geometry = q.L[Math.max(q.i, kac(q.L, st / q.z))].g; }
export function golgeCikar() { for (const [m, q] of canli) if (q.i != null) m.geometry = q.L[q.i].g; }
export function cikar() { for (const [m, q] of canli) if (q.g) { m.geometry = q.g; q.i = null; } }

/** iki uzaklık basamağı arasında noktasal geçiş. aF: 0 kapalı, + sönen, - beliren kopya */
export function faded(mat) {
  if (mat.userData.faded) return; mat.userData.faded = true; const f = mat.onBeforeCompile, key = mat.customProgramCacheKey.bind(mat); mat.onBeforeCompile = (s, r) => {
    f?.call(mat, s, r); s.vertexShader = 'attribute float aF;varying float vF;\n' + s.vertexShader.replace('#include <begin_vertex>', 'vF=aF;\n#include <begin_vertex>'); if (!s.vertexShader.includes('vF=aF')) s.vertexShader = s.vertexShader.replace('void main() {', 'void main() {\nvF=aF;');
    s.fragmentShader = 'varying float vF;\n' + s.fragmentShader.replace('#include <clipping_planes_fragment>', 'if(vF!=0.){float n=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));if(vF>0.?n>vF:n<=-vF)discard;}');
  }; mat.customProgramCacheKey = () => key() + 'f'; mat.needsUpdate = true;
}
