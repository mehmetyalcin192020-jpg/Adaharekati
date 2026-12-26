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
  const u = g.userData, m = u.sade ??= {}, todo = fracs.filter(f => !m[f]); if (!g.index || !todo.length) return; const id = mark(g), d = data(g);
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
/** iki uzaklık basamağı arasında noktasal geçiş. aF: 0 kapalı, + sönen, - beliren kopya */
export function faded(mat) {
  if (mat.userData.faded) return; mat.userData.faded = true; const f = mat.onBeforeCompile, key = mat.customProgramCacheKey.bind(mat); mat.onBeforeCompile = (s, r) => {
    f?.call(mat, s, r); s.vertexShader = 'attribute float aF;varying float vF;\n' + s.vertexShader.replace('#include <begin_vertex>', 'vF=aF;\n#include <begin_vertex>'); if (!s.vertexShader.includes('vF=aF')) s.vertexShader = s.vertexShader.replace('void main() {', 'void main() {\nvF=aF;');
    s.fragmentShader = 'varying float vF;\n' + s.fragmentShader.replace('#include <clipping_planes_fragment>', 'if(vF!=0.){float n=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));if(vF>0.?n>vF:n<=-vF)discard;}');
  }; mat.customProgramCacheKey = () => key() + 'f'; mat.needsUpdate = true;
}
