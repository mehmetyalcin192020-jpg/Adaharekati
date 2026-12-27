/* Görüş ışını: "arada bir şey var mı" sorusuna hızlı yanıt. Her geometri için ilk kullanımda bir kutu ağacı kurulur; ilk çarpmada durulur */
import * as THREE from 'three';

const TREES = new WeakMap(), INFO = new WeakMap(), LEAF = 6, GET = ['getX', 'getY', 'getZ'], stack = new Int32Array(64), V = new THREE.Vector3(), W = new THREE.Vector3();

/** düğüm: 6 sayılık kutu + [ilk üçgen ya da sağ çocuk, üçgen sayısı (0: dal)]; sol çocuk hep bir sonraki düğüm */
function* insa(geo) {
  const P = geo.attributes.position, I = geo.index?.array, n = (I ? I.length : P.count) / 3 | 0, plain = !P.isInterleavedBufferAttribute && P.array instanceof Float32Array, A = plain ? P.array : Float32Array.from({ length: P.count * 3 }, (_, i) => P[GET[i % 3]](i / 3 | 0));
  const B = new Float32Array(n * 6), C = new Float32Array(n * 3), ord = new Uint32Array(n);
  for (let t = 0; t < n; t++) { if (t % 8000 == 7999) yield; ord[t] = t; const i = (I ? I[t * 3] : t * 3) * 3, j = (I ? I[t * 3 + 1] : t * 3 + 1) * 3, k = (I ? I[t * 3 + 2] : t * 3 + 2) * 3; for (let x = 0; x < 3; x++) { const a = A[i + x], b = A[j + x], c = A[k + x]; B[t * 6 + x] = a < b ? a < c ? a : c : b < c ? b : c; B[t * 6 + 3 + x] = a > b ? a > c ? a : c : b > c ? b : c; C[t * 3 + x] = a + b + c; } }
  const box = new Float32Array(n * 12 + 6), meta = new Uint32Array(n * 4 + 2); let N = 0;
  const node = function* (a, b) {
    const id = N++, o = id * 6; let x0 = 1e9, y0 = 1e9, z0 = 1e9, x1 = -1e9, y1 = -1e9, z1 = -1e9, u0 = 1e9, v0 = 1e9, w0 = 1e9, u1 = -1e9, v1 = -1e9, w1 = -1e9;
    for (let i = a; i < b; i++) { const t = ord[i] * 6, c = ord[i] * 3, u = C[c], v = C[c + 1], w = C[c + 2]; if (B[t] < x0) x0 = B[t]; if (B[t + 1] < y0) y0 = B[t + 1]; if (B[t + 2] < z0) z0 = B[t + 2]; if (B[t + 3] > x1) x1 = B[t + 3]; if (B[t + 4] > y1) y1 = B[t + 4]; if (B[t + 5] > z1) z1 = B[t + 5]; if (u < u0) u0 = u; if (u > u1) u1 = u; if (v < v0) v0 = v; if (v > v1) v1 = v; if (w < w0) w0 = w; if (w > w1) w1 = w; }
    box[o] = x0; box[o + 1] = y0; box[o + 2] = z0; box[o + 3] = x1; box[o + 4] = y1; box[o + 5] = z1; meta[id * 2] = a; meta[id * 2 + 1] = b - a; if (b - a <= LEAF) return;
    u1 -= u0; v1 -= v0; w1 -= w0; const x = u1 > v1 ? u1 > w1 ? 0 : 2 : v1 > w1 ? 1 : 2, m = a + b >> 1; if ((x ? x == 1 ? v1 : w1 : u1) <= 0) return;
    let l = a, r = b - 1; while (l < r) { const p = C[ord[l + r >> 1] * 3 + x]; let i = l, j = r; while (i <= j) { while (C[ord[i] * 3 + x] < p) i++; while (C[ord[j] * 3 + x] > p) j--; if (i <= j) { const q = ord[i]; ord[i++] = ord[j]; ord[j--] = q; } } if (m <= j) r = j; else if (m >= i) l = i; else break; } // ortanca: tam sıralamaya gerek yok
    meta[id * 2 + 1] = 0; if (b - a > 1500) { yield; yield* node(a, m); meta[id * 2] = N; yield* node(m, b); } else { dal(a, m); meta[id * 2] = N; dal(m, b); }
  };
  const dal = (a, b) => { node(a, b).next(); }; // küçük dal: içinde bekleme yok, tek solukta biter
  if (n) yield* node(0, n); yield; const tri = new Float32Array(n * 9); for (let q = 0; q < n; q++) for (let v = 0; v < 3; v++) { const t = ord[q] * 3 + v, i = (I ? I[t] : t) * 3, o = q * 9 + v * 3; tri[o] = A[i]; tri[o + 1] = A[i + 1]; tri[o + 2] = A[i + 2]; } return { box: box.slice(0, N * 6), meta: meta.slice(0, N * 2), tri, n };
}
const build = g => { const i = insa(g); let r; do r = i.next(); while (!r.done); return r.value; };
const tree = g => { let T = TREES.get(g); if (!T) TREES.set(g, T = build(g)); return T; };
/** ağaçlar yükleme sırasında kurulur: oyunda ilk atışta ya da ilk bakışta takılma olmaz */
export const prime = list => { for (const o of list) { tree(o.geometry); info(o); } };
/** aynı iş, kareye bölünmüş */
export function* hazirBvh(o) { const g = o.geometry; if (!TREES.has(g)) TREES.set(g, yield* insa(g)); info(o); }
function info(o) {
  let f = INFO.get(o); if (f) return f; const g = o.geometry; g.boundingSphere ?? g.computeBoundingSphere(); const s = g.boundingSphere.clone().applyMatrix4(o.matrixWorld), m = o.matrixWorld; INFO.set(o, f = { x: s.center.x, y: s.center.y, z: s.center.z, r: s.radius * s.radius, inv: m.clone().invert(), two: o.material.side == THREE.DoubleSide, flip: m.determinant() < 0 }); return f;
}
/** taşınan nesnenin yeni yeri okunsun */
export const tazele = o => INFO.delete(o);
/** o + d * t (0 < t < 1) doğru parçası ağaçtaki bir üçgeni kesiyor mu; two: arka yüzler de sayılır */
function hit({ box, meta, tri, n }, ox, oy, oz, dx, dy, dz, two) {
  if (!n) return false; let sp = 0; stack[sp++] = 0; const ix = 1 / dx, iy = 1 / dy, iz = 1 / dz;
  while (sp) {
    const k = stack[--sp], b = k * 6; let a0 = (box[b] - ox) * ix, a1 = (box[b + 3] - ox) * ix, lo = Math.min(a0, a1), hi = Math.max(a0, a1); a0 = (box[b + 1] - oy) * iy; a1 = (box[b + 4] - oy) * iy; lo = Math.max(lo, Math.min(a0, a1)); hi = Math.min(hi, Math.max(a0, a1)); a0 = (box[b + 2] - oz) * iz; a1 = (box[b + 5] - oz) * iz; lo = Math.max(lo, Math.min(a0, a1)); hi = Math.min(hi, Math.max(a0, a1));
    if (hi < lo - 1e-6 || hi < 0 || lo > 1) continue; const c = meta[k * 2 + 1]; if (!c) { stack[sp++] = meta[k * 2]; stack[sp++] = k + 1; continue; }
    for (let i = meta[k * 2] * 9, e = i + c * 9; i < e; i += 9) {
      const x = tri[i], y = tri[i + 1], z = tri[i + 2], ux = tri[i + 3] - x, uy = tri[i + 4] - y, uz = tri[i + 5] - z, vx = tri[i + 6] - x, vy = tri[i + 7] - y, vz = tri[i + 8] - z, px = dy * vz - dz * vy, py = dz * vx - dx * vz, pz = dx * vy - dy * vx, det = ux * px + uy * py + uz * pz; if (two ? det == 0 : det <= 0) continue;
      const f = 1 / det, tx = ox - x, ty = oy - y, tz = oz - z, u = (tx * px + ty * py + tz * pz) * f; if (u < 0 || u > 1) continue; const qx = ty * uz - tz * uy, qy = tz * ux - tx * uz, qz = tx * uy - ty * ux, v = (dx * qx + dy * qy + dz * qz) * f; if (v < 0 || u + v > 1) continue; const t = (vx * qx + vy * qy + vz * qz) * f; if (t >= 0 && t <= 1) return true;
    }
  }
  return false;
}
/** from ile to arasında, durağan nesnelerden biri var mı */
export function blocked(list, from, to) {
  const dx = to.x - from.x, dy = to.y - from.y, dz = to.z - from.z, L2 = dx * dx + dy * dy + dz * dz || 1e-9;
  for (const o of list) {
    const f = info(o);
    const x = f.x - from.x, y = f.y - from.y, z = f.z - from.z, t = Math.max(0, Math.min(1, (x * dx + y * dy + z * dz) / L2)), a = x - dx * t, b = y - dy * t, c = z - dz * t; if (a * a + b * b + c * c > f.r) continue;
    const T = tree(o.geometry); V.copy(from).applyMatrix4(f.inv); W.copy(to).applyMatrix4(f.inv).sub(V); if (hit(T, V.x, V.y, V.z, W.x, W.y, W.z, f.two || f.flip)) return true;
  }
  return false;
}

let bt, bn = 0; // bulunan en yakın çarpma: 0..1 arası konum, üçgenin sırası
/** en yakın çarpma (THREE.Raycaster ile aynı kurallar: tek yüzlü malzemenin arkası sayılmaz) */
function near({ box, meta, tri, n }, ox, oy, oz, dx, dy, dz, two) {
  let sp = 0, got = false; if (n) stack[sp++] = 0; const ix = 1 / dx, iy = 1 / dy, iz = 1 / dz;
  while (sp) {
    const k = stack[--sp], b = k * 6; let a0 = (box[b] - ox) * ix, a1 = (box[b + 3] - ox) * ix, lo = Math.min(a0, a1), hi = Math.max(a0, a1); a0 = (box[b + 1] - oy) * iy; a1 = (box[b + 4] - oy) * iy; lo = Math.max(lo, Math.min(a0, a1)); hi = Math.min(hi, Math.max(a0, a1)); a0 = (box[b + 2] - oz) * iz; a1 = (box[b + 5] - oz) * iz; lo = Math.max(lo, Math.min(a0, a1)); hi = Math.min(hi, Math.max(a0, a1));
    if (hi < lo - 1e-6 || hi < 0 || lo > bt) continue; const c = meta[k * 2 + 1]; if (!c) { stack[sp++] = meta[k * 2]; stack[sp++] = k + 1; continue; }
    for (let i = meta[k * 2] * 9, e = i + c * 9; i < e; i += 9) {
      const x = tri[i], y = tri[i + 1], z = tri[i + 2], ux = tri[i + 3] - x, uy = tri[i + 4] - y, uz = tri[i + 5] - z, vx = tri[i + 6] - x, vy = tri[i + 7] - y, vz = tri[i + 8] - z, px = dy * vz - dz * vy, py = dz * vx - dx * vz, pz = dx * vy - dy * vx, det = ux * px + uy * py + uz * pz; if (two ? det == 0 : det <= 0) continue;
      const f = 1 / det, tx = ox - x, ty = oy - y, tz = oz - z, u = (tx * px + ty * py + tz * pz) * f; if (u < 0 || u > 1) continue; const qx = ty * uz - tz * uy, qy = tz * ux - tx * uz, qz = tx * uy - ty * ux, v = (dx * qx + dy * qy + dz * qz) * f; if (v < 0 || u + v > 1) continue; const t = (vx * qx + vy * qy + vz * qz) * f; if (t >= 0 && t <= bt) { bt = t; bn = i; got = true; }
    }
  }
  return got;
}
const E1 = new THREE.Vector3(), E2 = new THREE.Vector3();
/** ışının (yön birim boyda) durağan listede ilk çarptığı yer: { point, distance, face: { normal }, object } ya da undefined. ok: nesne süzgeci */
export function cast(list, from, dir, far, ok) {
  let hitO, hitI = 0; bt = 1; const dx = dir.x * far, dy = dir.y * far, dz = dir.z * far, L2 = dx * dx + dy * dy + dz * dz || 1e-9;
  for (const o of list) {
    if (ok && !ok(o)) continue; const f = info(o), x = f.x - from.x, y = f.y - from.y, z = f.z - from.z, t = Math.max(0, Math.min(bt, (x * dx + y * dy + z * dz) / L2)), a = x - dx * t, b = y - dy * t, c = z - dz * t; if (a * a + b * b + c * c > f.r) continue;
    V.copy(from).applyMatrix4(f.inv); W.set(from.x + dx, from.y + dy, from.z + dz).applyMatrix4(f.inv).sub(V); if (near(tree(o.geometry), V.x, V.y, V.z, W.x, W.y, W.z, f.two)) { hitO = o; hitI = bn; }
  }
  if (!hitO) return; const T = tree(hitO.geometry).tri; V.fromArray(T, hitI); E1.fromArray(T, hitI + 3).sub(V); E2.fromArray(T, hitI + 6).sub(V); return { distance: bt * Math.sqrt(L2), point: new THREE.Vector3(from.x + dx * bt, from.y + dy * bt, from.z + dz * bt), face: { normal: new THREE.Vector3().crossVectors(E1, E2).normalize() }, object: hitO };
}
